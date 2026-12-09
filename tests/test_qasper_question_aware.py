import copy

import pytest

from game_memory import checked_paper_memory as baseline
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_question_aware as aware
from scripts import analyze_qasper_question_aware as analysis
from scripts import qasper_writer_reliability as study
from test_checked_paper_memory import ScriptedModel


@pytest.mark.parametrize("fmt", ["prose", "json"])
def test_complete_question_list_in_every_draft_and_independent_readers(fmt, tmp_path):
    questions = ["Which river?", "How many trips?", "Why cross?"]
    group = dict(context="Paper.", chunks=["Paper."], writer_questions=questions, tails={})
    data = dict(stage="all_questions_complete_chains_v1", settings={"writer_prompt":aware.ALL_VERSION},
        contexts={"p":group}, namespace="test", manifest_sha256="fixture", template="{context}\n{input}",
        questions=[dict(id=str(i), input=t, context_key="p") for i,t in enumerate(questions)])
    data["jobs"] = [dict(unit_id="w", kind="writer", context_key="p", format=fmt, chunk_index=0)]
    data["jobs"].extend(dict(unit_id=f"r{i}", kind="reader", condition=fmt, context_key="p",
                            id=str(i), question_index=i) for i in range(len(questions)))
    note = "River." if fmt == "prose" else '{"river":"A"}'
    model = ScriptedModel(["z"*2050, note, "A", "3", "To work"])
    model.metadata = {"is_fake": True}
    q._run_shard(data,tmp_path/"work",commit=lambda:None,loader=lambda _:model,deadline=float("inf"),
                 clock=lambda:1,units_root=tmp_path/"units",limits=study.replication.LIMITS)
    q._audit_coverage(data,tmp_path/"units",count=len,real=False,limits=study.replication.LIMITS)
    for messages, _ in model.calls[:2]:
        assert all(messages[1].content.count(text) == 1 for text in questions)
    for (messages, _), question in zip(model.calls[2:], questions, strict=True):
        assert messages == q.reader_messages(data["template"], note, question)
    with pytest.raises(ValueError):
        aware.all_questions_writer(fmt, [questions[0], questions[0]])


def test_assignment_is_reproducible_and_independent_of_input_order():
    work = [(paper, {"questions":[{"id":paper+i,"input":"Question "+i} for i in "ab"]}, None) for paper in "XYZ"]
    labels = {p:{"questions":{p+"a":{},p+"b":{}}} for p in "XYZ"}
    rev_work, rev_labels = copy.deepcopy(work[::-1]), copy.deepcopy(labels)
    for _, group, _ in rev_work:
        group["questions"].reverse()
    analysis.assign_questions(work, labels)
    analysis.assign_questions(rev_work, rev_labels)
    assert labels == rev_labels
    assert [row[1]["writer_question"] for row in work] == [row[1]["writer_question"] for row in reversed(rev_work)]
    work[0][1]["questions"].pop()
    with pytest.raises(io.AuditError, match="two distinct"):
        analysis.assign_questions(work, labels)


@pytest.mark.parametrize("fmt", ["prose","json"])
def test_known_question_survives_repair_and_readers_get_only_their_own_question(tmp_path,fmt):
    shown, hidden = "Which corpus was used?", "How many trials ran?"
    group = dict(chunks=["They used Alpha. ","Ten trials ran."], context="They used Alpha. Ten trials ran.",
                 writer_question=shown, tails={})
    data = dict(stage=study.CHAINS, settings={"writer_prompt":aware.VERSION}, contexts={"p":group},
                namespace="test",manifest_sha256="fixture",template="Paper: {context}\nQuestion: {input}",
                questions=[dict(id="a",context_key="p",input=shown),dict(id="b",context_key="p",input=hidden)],jobs=[])
    for i in range(2):
        data["jobs"].append(dict(unit_id="w"+str(i),kind="writer",format=fmt,context_key="p",chunk_index=i))
    for i,question in enumerate(data["questions"]):
        data["jobs"].append(dict(unit_id="r"+str(i),kind="reader",condition=fmt,context_key="p",id=question["id"],question_index=i))
    first, final = ("Alpha","Alpha. Ten.") if fmt=="prose" else ('{"corpus":"Alpha"}','{"corpus":"Alpha","trials":10}')
    model = ScriptedModel(["x"*2050,first,final,"Alpha","Ten"])
    model.metadata = {"is_fake":True}
    units = tmp_path/"units"
    q._run_shard(data,tmp_path/"work",commit=lambda:None,loader=lambda _:model,deadline=float("inf"),clock=lambda:1,
                 units_root=units,limits=study.replication.LIMITS)
    summaries, writes, _ = q._audit_coverage(data,units,count=len,real=False,limits=study.replication.LIMITS)
    assert writes[0]["repair_calls"]==1 and writes[1]["previous_state"]==first
    assert summaries[2]["answer"]=="Alpha" and summaries[3]["answer"]=="Ten"
    for msgs,purpose in model.calls[:3]:
        assert purpose in ("memory","memory_repair")
        assert msgs[1].content.startswith("Known reader question:\n"+shown+"\n\n")
        assert hidden not in "\n".join(m.content for m in msgs)
    for (msgs,purpose),question in zip(model.calls[3:], (shown,hidden), strict=True):
        assert purpose=="reader" and msgs==q.reader_messages(data["template"],final,question)
    assert "Known reader question" not in baseline.AUTO_WRITERS[fmt]()._messages("",group["chunks"][0],2048)[1].content
