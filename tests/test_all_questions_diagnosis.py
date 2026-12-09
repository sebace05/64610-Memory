import json

import pytest

from game_memory import evaluation_io as io
from scripts import qasper_grounded_review as review
from scripts import qasper_notebook_diagnosis as diagnosis


def test_shared_source_excerpts_preserve_order_and_fail_on_budget_overflow():
    text = "Alpha. Beta and Gamma. Delta."
    ranges = [(7, 22), (0, 6), (12, 18), (0, 6)]
    assert diagnosis.source_packet(text, ranges, len) == "Alpha.\n\nBeta and Gamma."
    with pytest.raises(io.AuditError, match="exceeds"):
        diagnosis.source_packet(text, ranges, len, budget=7)


def test_extractor_has_one_shared_budget_and_uses_source_words():
    paragraphs = ["The Falcon engine uses water. A Robin engine uses diesel.",
                  "The harbor is Bristol. A lighthouse marks the harbor."]
    questions = ["Which engine uses water?", "Where is the harbor?"]
    result = diagnosis.extract_memory(paragraphs, questions, len, budget=65)
    assert "Falcon" in result and "Bristol" in result and len(result) <= 65
    assert all(line in " ".join(paragraphs) for line in result.splitlines())


def test_ranker_keeps_whole_fields_and_reuses_note_when_no_terms_match():
    body = '{"bikes":{"trials":17},"cabin":"wood","solar":"blue"}'
    assert json.loads(review.ranked(body,"json","How many bike trials?")) == {"bikes":{"trials":17}}
    assert review.ranked(body,"json","Who sang?") == body
    assert review.ranked("river\ncanal","prose","Where is the river?") == "river"


def test_multispan_annotation_and_reader_abstention_are_separate_alternatives():
    refs, kind = diagnosis.reference_answers({"answers":[
        {"answer":{"unanswerable":False,"yes_no":None,"free_form_answer":"","extractive_spans":["north","south"]}},
        {"answer":{"unanswerable":True}}]})
    assert refs == ["north, south","unanswerable"] and kind=="multiple_spans/unanswerable"


def test_ambiguous_or_truncated_review_is_never_silently_padded():
    assert review.decode("1. S\n2. P\n3. I","SPI",3) == "SPI"
    with pytest.raises(ValueError):
        review.decode("S or I","SPI",1)


def test_interrupted_export_requires_complete_per_unit_digests(tmp_path):
    from hashlib import sha256
    from zipfile import ZipFile
    from scripts.qasper_shard_recovery import finish_complete_export

    raw=tmp_path/"raw"/"00"
    raw.mkdir(parents=True)
    (tmp_path/"packet").mkdir()
    (tmp_path/"shutdown-test").mkdir()
    io.save(tmp_path/"shutdown-test"/"verified.json",{"tasks":0})
    io.save(tmp_path/"outcomes.json",[{"shard":0,"success":True}])
    io.save(tmp_path/"packet"/"manifest.json",{"shards":1})
    io.save(tmp_path/"packet"/"shard-00.json",{"jobs":[{"unit_id":"q"}]})
    io.save(raw/"status.json",{"complete":True,"completed_units":["q"]})
    for name in ("model.json","runtime-cache.json"):
        io.save(raw/name,{})
    contents={"summary.json":b"{}","events.jsonl":b"","assessments.jsonl":b"","writes.jsonl":b""}
    hashes={k:sha256(v).hexdigest() for k,v in contents.items()}
    for consistent in (False,True):
        with ZipFile(raw/"units.zip","w") as z:
            for k,v in contents.items():
                z.writestr("units/q/"+k,v)
            expected=hashes if consistent else {**hashes,"summary.json":"0"*64}
            z.writestr("units/q/completion.json",json.dumps({"files":expected}))
        assert finish_complete_export(tmp_path)==consistent
        assert (tmp_path/"raw"/"collection-receipt.json").exists()==consistent


def test_literal_grading_respects_abstention_and_qualified_gold():
    from scripts.qasper_deterministic_grades import answer_override
    meta={"refs":["yes"],"source_status":"answerable","qualification":""}
    assert answer_override(" Unanswerable. ",meta)[0]=="A"
    assert answer_override("The table is absent. Therefore, the answer is unanswerable.",meta)[0]=="A"
    assert answer_override("No.",meta)[0]=="W"
    assert answer_override("Yes",meta)[0]=="C"
    assert answer_override("No, only three models were tested.",meta)==(None,None)
    assert answer_override("The term 'unanswerable' is an output class.",meta)==(None,None)
    assert answer_override("No",{**meta,"refs":["no","unanswerable"]})==(None,None)
    assert answer_override("Yes",{**meta,"qualification":"Alternative readings are possible."})==(None,None)
