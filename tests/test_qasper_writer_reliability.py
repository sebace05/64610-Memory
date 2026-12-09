import json

import pytest

from game_memory import checked_paper_memory as v4
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_writer_retention as r
from game_memory.components import MemoryContext
from scripts import analyze_writer_retention as analysis
from scripts import qasper_writer_reliability as study
from test_checked_paper_memory import ScriptedModel


@pytest.mark.parametrize("fmt", ["prose","json"])
@pytest.mark.parametrize("version", [r.DROP_COMPACT, r.DROP_SHORTER])
def test_wording_experiment_changes_only_one_system_instruction(fmt, version):
    previous = "a compact fact sheet" if fmt == "prose" else '{"term":"compact fact sheet"}'
    chunk = "Prefer a shorter notebook when it covers the evidence."
    writer = q.writer_for({"settings":{"writer_prompt":version}}, fmt)
    baseline = v4.AUTO_WRITERS[fmt]()
    system, user = baseline._messages(previous, chunk, 2048)
    new_system, new_user = writer._messages(previous, chunk, 2048)
    before, after = r.EDITS[version]
    assert new_system.content == system.content.replace(before, after, 1)
    assert new_user == user
    assert writer.metadata["prompt_version"] == version
    assert writer.metadata["max_repairs"] == baseline.metadata["max_repairs"]


@pytest.mark.parametrize(("fmt","previous","patch","expected"), [
    ("prose", "- A used 17 sites.  \n- Study B used 9.",
     {"add":["Study C used 2.","Study C used 2."]}, "- A used 17 sites.  \n- Study B used 9.\n- Study C used 2."),
    ("json", ' {"b": {"n":9},"a":"A used 17 sites."} ',
     {"add":{"c":"Study C used 2."}}, '{"a":"A used 17 sites.","b":{"n":9},"c":"Study C used 2."}'),
])
def test_unmentioned_facts_survive_if_the_exact_merge_fits(fmt, previous, patch, expected):
    model = ScriptedModel([json.dumps(patch)])
    writer = r.writer_for(fmt, r.GUARDED)
    result = writer.update(previous,"Study C used 2.",MemoryContext(len(expected)),model)
    assert result.memory == expected
    assert "guard:merged" in result.events and "guard:overflow" not in result.events
    assert len(model.calls) == 1


def test_corrections_require_existing_target_and_current_source():
    previous = '{"sites":"Study A used 17 sites.","other":"Study B used nine."}'
    chunk = "Correction: Study A used 18 sites."
    correction = dict(target="sites", replacement="Study A used 18 sites.", source_quote=chunk)
    valid = {"correct":[correction]}
    bad = {"correct":[{**correction,"source_quote":"It had 18."}]}
    model = ScriptedModel([json.dumps({"add":{"sites":"18"}}), json.dumps(bad), json.dumps(valid)])
    result = r.writer_for("json",r.GUARDED).update(previous,chunk,MemoryContext(160),model)
    assert json.loads(result.memory) == {"sites":"Study A used 18 sites.","other":"Study B used nine."}
    assert "existing key" in model.calls[1][0][-1].content
    assert "verbatim" in model.calls[2][0][-1].content
    assert "guard:overflow" not in result.events


def test_only_exact_overflow_unlocks_full_replacement_and_fallback_keeps_previous():
    writer = r.writer_for("prose",r.GUARDED)
    previous = "- 17 sites"
    patch = json.dumps({"add":["30 new sites "+"x"*65]})
    model = ScriptedModel([patch, '{"add":["another patch"]}', "- 17 old sites, 30 new sites"])
    result = writer.update(previous,"30 new sites",MemoryContext(35),model)
    assert result.memory == "- 17 old sites, 30 new sites"
    assert result.events.count("guard:overflow") == 1
    assert "guard:compressed" in result.events
    malformed = ScriptedModel(["a complete replacement"]*3)
    failed = writer.update(previous,"new facts",MemoryContext(35),malformed)
    assert failed.memory == previous and failed.events[-1]=="memory_fallback:previous_valid_memory"
    assert "guard:overflow" not in failed.events


@pytest.mark.parametrize("version", [r.DROP_COMPACT, r.GUARDED, r.INDEPENDENT_EDITS])
def test_seeded_replay_runs_and_audits_normal_durable_units(tmp_path, version):
    old = "- The pair is English-to-Japanese."
    group = dict(previous=old, chunks=["Corpus B has 21 samples."],context="Corpus B has 21 samples.",tails={})
    job = dict(kind="writer",context_key="k",format="prose",chunk_index=0,unit_id="one")
    data = dict(stage=study.REPLAY,settings={"writer_prompt":version},contexts={"k":group},
                jobs=[job],namespace="test",manifest_sha256="immutable-fixture",questions=[])
    drafts = [old+"\n- Corpus B has 21 samples."] if version==r.DROP_COMPACT else ['{"add":["Corpus B has 21 samples."]}']
    model = ScriptedModel(drafts)
    model.metadata = {"is_fake":True}
    units = tmp_path / "units"
    status = q._run_shard(data,tmp_path/"worker",commit=lambda:None,loader=lambda _:model,
        deadline=float("inf"),clock=lambda:1.,units_root=units,limits=study.replication.LIMITS)
    assert status["complete"] and status["delegated_calls"] == 1
    _, writes, _ = q._audit_coverage(data,units,real=False,count=len,limits=study.replication.LIMITS)
    assert writes[0]["previous_state"] == old
    assert writes[0]["state"] == old+"\n- Corpus B has 21 samples."
    assert len(model.calls) == 1
    assert all("Corpus B" in msgs[1].content for msgs,_ in model.calls)
    if version == r.GUARDED:
        with pytest.raises(io.AuditError, match="guarded prompt"):
            r.replay_guard(r.writer_for("prose",version),old,group["context"],2048,
                [{"purpose":"memory","messages":[]}], [dict(text=drafts[0],input_tokens=0,output_tokens=0,elapsed_seconds=0)],len)


def test_replay_measures_new_facts_and_treats_language_pair_as_one_relation():
    label = dict(article="a",format="prose",index=2,old=["x"],new=["y"],sentinel=True,
        aliases={"x":["English-Japanese"],"y":["corpus B"]},baseline="Corpus B",baseline_fallback=False)
    row = dict(context_key="k",format="prose",chunk_index=0,state="English-to-Japanese",
        previous_state="English-Japanese",update_events=[])
    metrics,_ = analysis.replay_results({"k":label}, [row])
    assert metrics["arms"]["candidate"]["language_pair_captured"] == 1
    assert metrics["arms"]["candidate"]["old_captured"] == 0
    assert metrics["arms"]["candidate"]["new_captured"] == 0
    assert metrics["arms"]["v4"]["new_captured"] == 1
    assert not metrics["passes_wording_screen"]
    assert not analysis.language_pair('{"src":"English","other":"Japanese"}',"json")


def test_invalid_correction_cannot_discard_valid_additions_or_overwrite_prior_fields():
    prior = '{"sites":true,"units":"km"}'
    draft = {"add":{"sites":1, "splits":{"train":800,"test":200}},
             "correct":[{"target":"units","replacement":"miles","source_quote":"made up"}]}
    writer = r.writer_for("json",r.INDEPENDENT_EDITS)
    model = ScriptedModel([json.dumps(draft)])
    result = writer.update(prior,"800 training and 200 test cases", MemoryContext(200), model)
    assert result.memory == '{"sites":true,"splits":{"test":200,"train":800},"units":"km"}'
    review = json.loads(next(e.split(":",1)[1] for e in result.events if e.startswith("guard_edit_review:")))
    assert len(review["rejected"]) == 2 and review["added"] == 1 and review["accepted_targets"] == []
    assert writer._messages(prior,"chunk",2048) == r.writer_for("json",r.GUARDED)._messages(prior,"chunk",2048)
    invalid = ScriptedModel([json.dumps({"correct":draft["correct"]})]*3)
    assert writer.update(prior,"800 training",MemoryContext(200),invalid).events[-1] == "memory_fallback:previous_valid_memory"


def test_partial_prose_patch_applies_a_quoted_correction_and_preserves_unmentioned_lines():
    prior = "- Source A reported 17.\n- Source B reported 8."
    chunk = "Correction for A: 18. Source C reported 12."
    patch = {"correct":[dict(target="- Source A reported 17.", replacement="A reported 18.", source_quote="Correction for A: 18."),
                        dict(target="Nonexistent",replacement="Another fact",source_quote=chunk)],
             "add":["Source C reported 12."]}
    result = r.writer_for("prose",r.INDEPENDENT_EDITS).update(prior,chunk,MemoryContext(150),ScriptedModel([json.dumps(patch)]))
    assert result.memory == "- A reported 18.\n- Source B reported 8.\n- Source C reported 12."
    write = dict(format="prose",previous_state=prior,state=result.memory,update_events=result.events)
    audit = analysis.guard_accounting(write,[{"text":json.dumps(patch)}])
    assert (audit["explicit_corrections"],audit["rejected_operations"],audit["untouched_entries_verified"]) == (1,1,1)


def test_additions_first_changes_instruction_and_keeps_independent_host_behavior():
    base, candidate = (r.writer_for("json",v) for v in (r.INDEPENDENT_EDITS,r.ADDITIONS_FIRST))
    prior, chunk = '{"method":"A"}', "A also used five sites."
    old_messages, new_messages = (writer._messages(prior,chunk,2048) for writer in (base,candidate))
    assert old_messages[1] == new_messages[1]
    assert new_messages[0].content.startswith(old_messages[0].content)
    patch = '{"add":{"sites":"five"},"correct":{"bad":"unverified"}}'
    results = [writer.update(prior,chunk,MemoryContext(100),ScriptedModel([patch])) for writer in (base,candidate)]
    assert results[0] == results[1]
    assert results[0].memory == '{"method":"A","sites":"five"}'


def test_independent_guard_audit_catches_a_silent_drop_and_unjustified_compression():
    write = dict(update_events=["guard:merged"], previous_state='{"a":"5 km","b":"7 sites"}',
                 state='{"b":"7 sites","c":"12 uses"}', format="json")
    response = [{"text":'{"add":{"c":"12 uses"}}'}]
    with pytest.raises(io.AuditError, match="unmentioned JSON"):
        analysis.guard_accounting(write, response)
    write["state"] = '{"a":"5 km","b":"7 sites","c":"12 uses"}'
    assert analysis.guard_accounting(write,response)["untouched_entries_verified"] == 2
    write["update_events"] = ["guard:compressed"]
    with pytest.raises(io.AuditError, match="measured overflow"):
        analysis.guard_accounting(write,response)


def test_full_article_writer_starts_empty_and_reader_receives_only_final_notes(tmp_path):
    key = "paper"
    chunk1, chunk2 = "A used five sites.", "B used six sites."
    data = dict(stage=study.CHAINS, settings={"writer_prompt":r.GUARDED}, namespace="fixture",
        manifest_sha256="full-fixture", contexts={key:dict(chunks=[chunk1,chunk2],context=chunk1+chunk2,tails={})},
        questions=[dict(id="q",context_key=key,input="How many sites did A use?")],
        template="Paper: {context}\nQuestion: {input}",jobs=[])
    outputs = []
    for fmt in ("prose","json"):
        for index,text in enumerate((chunk1,chunk2)):
            data["jobs"].append(dict(kind="writer",context_key=key,format=fmt,chunk_index=index,unit_id=fmt+str(index)))
            outputs.append(json.dumps({"add":[text] if fmt=="prose" else {f"site{index}":text}}))
        data["jobs"].append(dict(kind="reader",context_key=key,condition=fmt,id="q",question_index=0,unit_id=fmt+"read"))
        outputs.append("five")
    model = ScriptedModel(outputs)
    model.metadata = {"is_fake":True}
    units = tmp_path/"units"
    q._run_shard(data,tmp_path/"worker",commit=lambda:None,loader=lambda _:model,deadline=float("inf"),
                 clock=lambda:1.,units_root=units,limits=study.replication.LIMITS)
    summaries, writes, _ = q._audit_coverage(data,units,real=False,count=len,limits=study.replication.LIMITS)
    assert [w["previous_state"] for w in (writes[0],writes[2])] == ["","{}"]
    for summary in (summaries[2],summaries[5]):
        assert summary["answer"] == "five"
    for messages, purpose in model.calls:
        prompt = "\n".join(m.content for m in messages)
        if purpose == "reader":
            assert chunk1 in prompt and chunk2 in prompt
            assert "How many sites did A use?" in prompt
        else:
            assert "How many sites did A use?" not in prompt
