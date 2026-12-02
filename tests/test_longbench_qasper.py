"""Offline software fixtures; no inference or downloads."""
import ast
from collections import Counter
import json
from pathlib import Path
import re
import string

import pytest

from game_memory import longbench_qasper as q
from game_memory.components import Generation

UPSTREAM = Path("data/longbench-qasper-memory-a10-v1/upstream")


def test_pinned_release_counts_and_all_optional_metadata_retained():
    rows, groups = q.load_release(UPSTREAM.parent/"qasper.jsonl")
    assert len(rows) == 200 and len(groups) == 148
    assert sum(len(g["row_indices"]) for g in groups.values()) == 200
    assert all("all_classes" in r for r in rows)


def test_reader_preserves_upstream_body_and_adds_shared_completeness():
    template = q.reader_template(UPSTREAM/"dataset2prompt.json")
    assert template == json.loads((UPSTREAM/"dataset2prompt.json").read_text())["qasper"]
    for context in ('Article text.', '{"datasets":["A","B"]}', "Notebook notes.", ""):
        messages = q.reader_messages(template, context, "Which datasets? {literal}")
        assert len(messages) == 1 and messages[0].role == "user"
        assert messages[0].content == (q.paper.READER_COMPLETENESS_INSTRUCTION + "\n\n"
                                      + template.format(context=context, input="Which datasets? {literal}"))


def writer_payload(messages):
    user = messages[1].content
    previous, chunk = user.split("\n\nPrevious notebook:\n", 1)[1].split("\n\nNew article chunk:\n", 1)
    return dict(previous_memory=previous,
                chunk=chunk.removesuffix("\n\nCall check_notebook with the complete replacement notebook."),
                memory_token_limit=int(user.splitlines()[0].split()[2]))


@pytest.mark.parametrize("budget", [2048, 4096])
def test_notebook_allowance_does_not_change_source_chunks_in_preflight(monkeypatch, budget):
    # Controlled character tokens test wiring, not Qwen capability. No inference.
    class CharacterTokenizer:
        def encode(self, text, **kwargs):
            return list(text)

        def apply_chat_template(self, messages, **kwargs):
            return "\n".join(message["content"] for message in messages)

    text = "A" * 2300
    rows = [dict(_id="Q0", context=text, input="Question?")]
    monkeypatch.setattr(q, "load_release", lambda _: (rows, {"context": dict(context=text, row_indices=[0])}))
    monkeypatch.setattr(q, "BUDGET", budget)
    result = q.preflight("unused", "Article: {context}\nQuestion: {input}", CharacterTokenizer())
    group = result["contexts"]["context"]
    assert group["chunks"] == ["A" * 2048, "A" * 252]
    assert "".join(group["chunks"]) == text
    assert group["tail"]["tokens"] == min(budget, len(text))
    assert result["writer_updates"] == 4


@pytest.mark.parametrize("prediction,answer", [
    ("The red fox.", "red fox"), ("red red fox", "red fox fox"),
    ("", ""), ("unanswerable", "unanswerable"), ("yes", "no"),
    ("Answer: 1,500 kg [2]", "1500 kg"), ("first\nsecond", "second"),
    ("The café — 12.", "café — 12"),
])
def test_scorer_matches_pinned_upstream_functions(prediction, answer):
    tree = ast.parse((UPSTREAM/"metrics.py").read_text())
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in {"normalize_answer", "f1_score", "qa_f1_score"}]
    scope = dict(re=re, string=string, Counter=Counter)
    exec(compile(ast.Module(body=functions, type_ignores=[]), "upstream-fixture", "exec"), scope)
    assert q.normalize_answer(prediction) == scope["normalize_answer"](prediction)
    assert q.qa_f1_score(prediction, answer) == scope["qa_f1_score"](prediction, answer)


def test_alias_max_no_cleanup_and_empty_predictions_are_scored():
    assert q.grade("unanswerable", ["17", "unanswerable"])["f1"] == 1
    assert q.grade("", ["17"])["f1"] == 0
    assert q.grade("Answer: yes", ["yes"])["f1"] < 1
    assert q.grade("first\nsecond", ["second"])["f1"] == pytest.approx(2/3)


@pytest.mark.parametrize("text", ["汉字🙂café "*40, "x"*100, "a\n\nb\n", "short"])
def test_recent_text_is_unicode_safe_contiguous_suffix_filled_at_boundary(text):
    count = lambda s: len(s.encode("utf-8"))
    tail = q.recent_tail(text, count, 19)
    assert text[tail["start"]:] == tail["text"]
    assert tail["tokens"] <= 19
    if tail["start"]:
        assert count(text[tail["start"]-1:]) > 19


def test_duplicate_ids_and_missing_labels_fail(tmp_path):
    row = dict(_id="one", context="article", input="question", answers=["gold"])
    path = tmp_path/"rows.jsonl"
    path.write_text(json.dumps(row)+"\n"+json.dumps(row))
    with pytest.raises(ValueError, match="duplicate"):
        q.load_release(path, real=False)
    row["answers"] = []
    path.write_text(json.dumps(row))
    with pytest.raises(ValueError, match="accepted answers"):
        q.load_release(path, real=False)


def fixture_data():
    contexts = {"first": dict(context="Alpha has 17 orbits.\n\nBeta has 56 orbits.",
        chunks=["Alpha has 17 orbits.\n\n", "Beta has 56 orbits."], row_indices=[0, 1],
        tail=dict(text="Beta has 56 orbits.")),
        "second": dict(context="Gamma has 300 orbits.", chunks=["Gamma has 300 orbits."],
                       row_indices=[2], tail=dict(text="Gamma has 300 orbits."))}
    questions = [dict(id=f"Q{i}", input=f"How many orbits for {name}?", context_key=key)
                 for i, (name, key) in enumerate((("Alpha", "first"), ("Beta", "first"), ("Gamma", "second")))]
    return dict(version=q.VERSION, settings=q.settings(), namespace=q.VERSION+"/fixture-only", manifest_sha256="frozen-fixture", contexts=contexts,
        questions=questions, template="Article: {context}\nQuestion: {input}",
        jobs=q.jobs_from_preflight(dict(contexts=contexts), questions))


class FixtureModel:
    metadata = dict(is_fake=True)

    def __init__(self, fail_at=None, reject=False):
        self.calls, self.fail_at, self.reject = [], fail_at, reject

    def count_tokens(self, text):
        return len(text)

    def generate(self, messages, *, purpose):
        self.calls.append((messages, purpose))
        if len(self.calls) == self.fail_at:
            raise RuntimeError("underlying fixture failure")
        if purpose == "reader":
            text = "17"
        elif self.reject:
            text = "x"*2049
        else:
            payload = writer_payload(messages)
            facts = payload["previous_memory"]+" "+payload["chunk"]
            text = json.dumps(dict(facts=facts)) if "JSON object" in messages[0].content else facts
        if purpose != "reader":
            text = q.checked_paper.CALL_PREFIX + text
        return Generation(text, 20, len(text), .01)


def test_runner_no_question_label_leakage_reset_and_shared_notebooks(tmp_path):
    data, model = fixture_data(), FixtureModel()
    status = q.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:model)
    assert status["complete"]
    assert len(model.calls) == 6+15
    writer_inputs = []
    for messages, purpose in model.calls:
        if purpose != "reader":
            payload = writer_payload(messages)
            assert set(payload) == {"previous_memory", "chunk", "memory_token_limit"}
            assert "How many orbits" not in str(messages)
            assert "gold" not in str(messages)
            assert q.checked_paper.WRITER_PROMPT_VERSION in messages[0].content
            assert "at most 2048 total Qwen tokens" in messages[0].content
            writer_inputs.append(payload)
    assert writer_inputs[0]["previous_memory"] == ""
    assert writer_inputs[2]["previous_memory"] == "{}"
    assert writer_inputs[4]["previous_memory"] == ""
    assert "Alpha" not in writer_inputs[4]["chunk"]
    prose_readers = [messages[0].content for messages, purpose in model.calls if purpose == "reader"]
    assert prose_readers[0].split("\nQuestion:")[0] == prose_readers[5].split("\nQuestion:")[0]
    # Full replay verifies and reuses every finished unit, making zero new calls.
    resumed = FixtureModel()
    status = q.run_shard(data, tmp_path/"resume", units_root=tmp_path/"units", loader=lambda _:resumed)
    assert status["reused_units"] == 21 and not resumed.calls


def test_v1_repair_text_is_rejected_even_when_trace_hashes_are_resealed(tmp_path):
    data = fixture_data()
    units = tmp_path/"units"
    q.run_shard(data, tmp_path/"run", units_root=units, loader=lambda _:FixtureModel(reject=True))
    path = units/"w-first-prose-000"
    events = q.io._jsonl(path/"events.jsonl")
    repair = next(event for event in events if event["event"] == "model_request" and event["purpose"] == "memory_repair")
    repair["messages"][-1]["content"] = "Candidate rejected. Return the replacement memory."
    (path/"events.jsonl").write_text("\n".join(json.dumps(event) for event in events)+"\n")
    completion = q.io.read(path/"completion.json")
    completion["files"]["events.jsonl"] = q.io.sha(path/"events.jsonl")
    (path/"completion.json").write_text(json.dumps(completion))
    with pytest.raises(q.io.AuditError, match="repair routing"):
        q.audit_coverage(data, units, real=False)


def test_actual_model_recounts_preflight_tokens_before_any_generation(tmp_path):
    data = fixture_data()
    class RealCounter(FixtureModel):
        metadata = dict(is_fake=False)
        def generate(self, *args, **kwargs):
            pytest.fail("mismatched preflight reached generation")
    data["contexts"]["first"]["source_tokens"] = 1
    with pytest.raises(q.io.AuditError, match="tokenizer count"):
        q.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:RealCounter())


def test_development_rebuilds_both_notebooks_instead_of_reusing_v1_notes():
    class Tokenizer:
        def encode(self, text, **kwargs):
            return [0] * ((len(text) + 7)//8)
        def apply_chat_template(self, messages, **kwargs):
            return "\n".join(message["content"] for message in messages)
    s02 = dict(title="Development article", abstract="Training only.",
               paragraphs=[dict(section="Methods", text="Alpha has 17 orbits.")],
               questions=[dict(question_id="training-question", question="How many orbits?")],
               notes=dict(prose="FORBIDDEN_OLD_NOTE", json="FORBIDDEN_OLD_NOTE"))
    training = {"long-train":dict(title="Separate fit article", abstract="Long fit.",
                full_text=[dict(section_name="Body", paragraphs=["source text "*6000])],
                qas=[dict(question_id="fit-question", question="What is described?")])}
    data = q.development_jobs(s02, training,
            dict(contexts={"test":dict(context="Different benchmark article")}, longest_full_reader_prompt=100),
            "Article: {context}\nQuestion: {input}", Tokenizer())
    q.validate_protocol(data)
    writers = [job for job in data["jobs"] if job["kind"] == "writer"]
    assert {job["format"] for job in writers} == {"prose", "json"}
    assert "FORBIDDEN_OLD_NOTE" not in json.dumps(data)
    assert data["jobs"][-1]["fit_only"] is True
    assert set(data["questions"][0]) == {"id", "input", "context_key"}


def test_partial_shard_can_resume_from_exact_bounded_memory(tmp_path):
    data, model = fixture_data(), FixtureModel()
    ticks = iter([0, 0, 1, 2, 3, 4])
    status = q.run_shard(data, tmp_path/"one", units_root=tmp_path/"units", loader=lambda _:model,
                         deadline=1, clock=lambda:next(ticks))
    assert not status["complete"] and len(model.calls) == 1
    resumed = FixtureModel()
    status = q.run_shard(data, tmp_path/"two", units_root=tmp_path/"units", loader=lambda _:resumed)
    assert status["complete"] and len(resumed.calls) == 20
    first = writer_payload(resumed.calls[0][0])
    assert "Alpha" in first["previous_memory"] and "Beta" in first["chunk"]


def test_rejected_updates_and_verbatim_repairs_fall_back_without_exclusion(tmp_path):
    data, model = fixture_data(), FixtureModel(reject=True)
    status = q.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:model)
    assert status["complete"] and len(model.calls) == 18+15
    for path in (tmp_path/"units").glob("w-*/writes.jsonl"):
        write = json.loads(path.read_text())
        assert write["state"] == write["previous_state"]
        assert write["update_events"][-1] == "memory_fallback:previous_valid_memory"


def test_failure_preserves_original_error_raw_request_and_refuses_replay(tmp_path):
    data, model = fixture_data(), FixtureModel(fail_at=2)
    with pytest.raises(RuntimeError, match="underlying fixture failure"):
        q.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:model)
    status = json.loads((tmp_path/"run/status.json").read_text())
    assert status["delegated_calls"] == 2 and not status["complete"]
    failed = tmp_path/"units/w-first-prose-001"
    assert "model_request" in (failed/"events.jsonl").read_text()
    resumed = FixtureModel()
    with pytest.raises((q.io.AuditError, FileNotFoundError)):
        q.run_shard(data, tmp_path/"resume", units_root=tmp_path/"units", loader=lambda _:resumed)
    assert not resumed.calls


def test_actual_wrong_gpu_rejected_before_weights(tmp_path, monkeypatch):
    from game_memory import transformers_model as tm
    monkeypatch.setattr(q.runtime, "runtime_and_cache", lambda *args:
                        ({"runtime":{"gpu":"NVIDIA A10G"}}, {"max_position_embeddings":32768}))
    def forbidden(*args):
        raise AssertionError("weights must not load")
    monkeypatch.setattr(tm, "TransformersModel", forbidden)
    with pytest.raises(RuntimeError, match="actual NVIDIA A10"):
        q.load_model(tmp_path)


def test_report_refuses_incomplete_and_detects_snapshot_tampering(tmp_path):
    data, model = fixture_data(), FixtureModel()
    units = tmp_path/"units"
    q.run_shard(data, tmp_path/"run", units_root=units, loader=lambda _:model)
    summaries, writes, responses = q.audit_coverage(data, units, real=False)
    assert len(summaries)==21 and len(writes)==6 and len(responses)==21
    data["jobs"].append(dict(kind="reader", unit_id="missing"))
    with pytest.raises(q.io.AuditError, match="coverage"):
        q.audit_coverage(data, units, real=False)
    data["jobs"].pop()
    target = units/"w-first-prose-000/summary.json"
    target.write_text(target.read_text().replace("Alpha", "forged"))
    with pytest.raises(q.io.AuditError):
        q.audit_coverage(data, units, real=False)


def test_bootstrap_keeps_whole_unequal_context_groups_and_is_paired():
    rows = [dict(prose=0., json=1.), dict(prose=0., json=1.), dict(prose=1., json=0.)]
    ci = q.bootstrap_difference(rows, ["same", "same", "other"])
    assert ci["lower"] == -100 and ci["upper"] == 100
    assert ci == q.bootstrap_difference(rows, ["same", "same", "other"])
    fixed = q.bootstrap_difference([dict(prose=.4, json=.4)]*4, ["one"]*4)
    assert fixed["lower"]==fixed["upper"]==0


def test_unknown_allocation_blocks_new_reservation(tmp_path):
    from game_memory import longbench_qasper_modal as modal
    prior, next_packet = tmp_path/"prior", tmp_path/"next"
    prior.mkdir(); next_packet.mkdir()
    q.io.save(prior/"budget-reservation.json", dict(development=True, reserved_seconds=7200, study_manifest_sha256="study"))
    q.io.save(next_packet/"plan.json", dict(reservation_seconds=7200, study_manifest_sha256="study", resource_limits=dict(total_gpu_seconds=172800, development_gpu_seconds=10800)))
    with pytest.raises(RuntimeError, match="unknown"):
        modal.reserve_budget(tmp_path, next_packet, development=False)
    assert not (next_packet/"budget-reservation.json").exists()


def test_aggregation_matches_upstream_qasper_without_first_line_cleanup():
    tree = ast.parse((UPSTREAM/"eval.py").read_text())
    scorer = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="scorer")
    scope = dict(dataset2metric={"qasper":q.qa_f1_score})
    exec(compile(ast.Module(body=[scorer],type_ignores=[]),"upstream-aggregation","exec"),scope)
    predictions = ["answer\nred fox", "", "unanswerable", "yes"]
    answers = [["red fox"], ["17"], ["unanswerable", "other"], ["no"]]
    actual = 100*sum(q.grade(p,a)["f1"] for p,a in zip(predictions,answers,strict=True))/4
    assert round(actual,2)==scope["scorer"]("qasper",predictions,answers,[])


def test_audited_report_exports_every_id_in_original_order(tmp_path):
    data = fixture_data()
    contexts = {}
    for old,group in data["contexts"].items():
        key=q.text_sha(group["context"])
        contexts[key]=dict(group,source_tokens=len(group["context"]))
        for row in data["questions"]:
            if row["context_key"]==old:row["context_key"]=key
    data["contexts"]=contexts
    data["jobs"]=q.jobs_from_preflight(dict(contexts=contexts),data["questions"])
    rows=[dict(_id=row['id'], input=row['input'],context=contexts[row['context_key']]['context'],
        answers=[answer],all_classes=[],length=123) for row,answer in zip(data['questions'],['17','56','300'],strict=True)]
    release=tmp_path/'release.jsonl'
    release.write_text('\n'.join(json.dumps(r) for r in rows))
    q.run_shard(data,tmp_path/'run',units_root=tmp_path/'units',loader=lambda _:FixtureModel())
    result=q.report(data,release,tmp_path/'units',tmp_path/'report',real=False)
    assert result['json_minus_prose_pp']==0 and result['calls']==21
    for condition in q.CONDITIONS:
        exported=[json.loads(l) for l in (tmp_path/'report'/condition/'qasper.jsonl').read_text().splitlines()]
        assert [r['_id'] for r in exported]==['Q0','Q1','Q2']
        assert len(exported)==3


def test_local_dns_failure_reobserves_saved_call_before_any_shutdown(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from game_memory import longbench_qasper_modal as transport
    class ConnectionLost(Exception):
        pass
    events=[]
    class Call:
        def get(self,timeout):
            events.append('get')
            if events.count('get')==1:
                raise ConnectionLost('DNS unavailable')
            return dict(complete=True,delegated_calls=16)
    call=Call()
    fake=SimpleNamespace(exception=SimpleNamespace(ConnectionError=ConnectionLost),
        FunctionCall=SimpleNamespace(from_id=lambda identity:call))
    q.io.save(tmp_path/'plan.json',dict(phase='preflight',startup_seconds=600,execution_seconds=600))
    q.io.save(tmp_path/'call-reference.json',dict(call_id='existing-only'))
    monkeypatch.setattr(transport.runtime,'sdk',lambda plan:fake)
    monkeypatch.setattr(transport.time,'sleep',lambda seconds:events.append('backoff'))
    monkeypatch.setattr(transport,'collect',lambda packet:events.append('collect') or tmp_path/'download')
    monkeypatch.setattr(transport,'shutdown_verified',lambda packet:events.append('shutdown'))
    assert transport.wait_collect_stop(tmp_path)==tmp_path/'download'
    assert events==['get','backoff','get','shutdown','collect']
    record=q.io.read(next(tmp_path.glob('connection-observation-*/error.json')))
    assert record['remote_outcome']=='unknown' and record['inference_resubmitted'] is False
    assert q.io.read(tmp_path/'call-outcome.json')['result']['delegated_calls']==16


def test_observer_interruption_preserves_remote_call_without_shutdown(tmp_path,monkeypatch):
    from types import SimpleNamespace as NS
    from game_memory import longbench_qasper_modal as transport
    calls=[]
    class Call:
        def get(self,timeout):
            calls.append('get');raise KeyboardInterrupt('observer only')
    fake=NS(exception=NS(ConnectionError=ConnectionError),
        FunctionCall=NS(from_id=lambda identity:Call()))
    q.io.save(tmp_path/'plan.json',dict(phase='continued',startup_seconds=600,execution_seconds=6480))
    q.io.save(tmp_path/'call-reference.json',dict(call_id='retained-call'))
    monkeypatch.setattr(transport.runtime,'sdk',lambda plan:fake)
    monkeypatch.setattr(transport,'collect',lambda packet:calls.append('collect'))
    monkeypatch.setattr(transport,'shutdown_verified',lambda packet:calls.append('shutdown'))
    with pytest.raises(KeyboardInterrupt,match='observer only'):
        transport.wait_collect_stop(tmp_path)
    assert calls==['get']
    record=q.io.read(next(tmp_path.glob('observer-interrupted-*/error.json')))
    assert record['call_id']=='retained-call' and record['remote_call_retained']
    assert record['remote_outcome']=='unknown' and not record['inference_resubmitted']


@pytest.mark.parametrize('cleanup_failure',['collection','shutdown'])
def test_remote_failure_receipt_is_collected_after_stop_and_original_error_survives(tmp_path,monkeypatch,cleanup_failure):
    from types import SimpleNamespace as NS
    from game_memory import longbench_qasper_modal as transport
    failure=RuntimeError('remote original error');calls=[]
    class Call:
        def get(self,timeout):raise failure
    fake=NS(exception=NS(ConnectionError=ConnectionError),FunctionCall=NS(from_id=lambda identity:Call()))
    q.io.save(tmp_path/'plan.json',dict(phase='continued',startup_seconds=600,execution_seconds=6480))
    q.io.save(tmp_path/'call-reference.json',dict(call_id='failed-call'))
    monkeypatch.setattr(transport.runtime,'sdk',lambda plan:fake)
    def stop(packet):
        calls.append('stop')
        if cleanup_failure=='shutdown':raise OSError('secondary stop observation failure')
        q.io.save(tmp_path/'worker-outcome.json',dict(error='remote original error'))
    def collect(packet):
        assert q.io.read(tmp_path/'worker-outcome.json')['error']=='remote original error'
        calls.append('collect');raise FileNotFoundError('secondary missing receipt')
    monkeypatch.setattr(transport,'shutdown_verified',stop)
    monkeypatch.setattr(transport,'collect',collect)
    with pytest.raises(RuntimeError,match='remote original error') as caught:
        transport.wait_collect_stop(tmp_path)
    assert caught.value is failure and isinstance(failure.__cause__,OSError)
    assert calls==(['stop','collect'] if cleanup_failure=='collection' else ['stop'])
