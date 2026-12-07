"""Reader v2 must use true no-answer cases and hash-bound note reviews."""

import json
import pytest

from game_memory import evaluation_io as io
from game_memory import qasper_new_writer_notes as notes
from game_memory import qasper_reader_finetune as base_reader
from game_memory import qasper_reader_new_writer as reader


def test_development_source_loads_with_frozen_hash(tmp_path, monkeypatch):
    path = tmp_path/"development.json"
    io.save(path, {"paper":{"title":"Example"}})
    monkeypatch.setattr(base_reader, "DEV_SHA", io.sha(path))
    assert reader.source_articles(path, {"source_sha256":io.sha(path)}) == {
        "paper":{"title":"Example"}}
    with pytest.raises(io.AuditError, match="frozen"):
        reader.source_articles(path, {"source_sha256":"other"})


def test_end_to_end_uses_original_questions_for_both_note_formats():
    inputs = [{"article_id":"paper"}]
    indexed = {("paper",fmt):{"note":fmt,"note_sha256":fmt+"-hash"}
               for fmt in ("prose","json")}
    references = {"paper":{"answerable":[{"question_id":"a",
        "question":"Which model?", "answers":["TransE BIBREF3"]}],
        "unanswerable":[{"question_id":"u", "question":"How many layers?"}]}}
    cases = reader.original_cases(inputs, indexed, references)
    assert len(cases) == 4
    assert {(x["format"],x["question_id"]) for x in cases} == {
        ("prose","a"),("prose","u"),("json","a"),("json","u")}
    assert all("TransE" in x["aliases"] for x in cases
               if x["original_kind"] == "answerable")
    assert all(x["aliases"] == ["unanswerable"] for x in cases
               if x["original_kind"] == "unanswerable")


@pytest.mark.parametrize("split", ["test", "train", "validation"])
def test_budget_package_changes_only_note_limit(tmp_path, split):
    base, cache = tmp_path/"base", tmp_path/"cache"
    base.mkdir(); cache.mkdir()
    io.save(cache/"tokenizer.json", {"tokens":[]})
    io.save(base/"writer-inputs.json", [{"article_id":"paper", "split":split,
        "chunks":["source"]}])
    io.save(base/"review-references.json", [{"article_id":"paper"}])
    manifest = dict(version=notes.VERSION, source_chunk_limit=2048,
        notebook_limit=2048, article_ids=["paper"],
        tokenizer_sha256=io.sha(cache/"tokenizer.json"),
        writer_inputs_sha256=io.sha(base/"writer-inputs.json"),
        review_references_sha256=io.sha(base/"review-references.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(base/"manifest.json", manifest)
    result = notes.prepare_budget(base, tmp_path/"smaller", 512, cache)
    frozen, inputs = notes.read_package(tmp_path/"smaller", cache)
    assert result["notebook_limit"] == frozen["notebook_limit"] == 512
    assert frozen["source_chunk_limit"] == 2048
    assert inputs[0]["chunks"] == ["source"]
    assert (base/"writer-inputs.json").read_bytes() == (
        tmp_path/"smaller"/"writer-inputs.json").read_bytes()
    wrong_version = {key: value for key, value in frozen.items()
                     if key != "manifest_sha256"}
    wrong_version["version"] = notes.VERSION
    wrong_version["manifest_sha256"] = io.digest(wrong_version)
    wrong = tmp_path/"wrong-version"
    wrong.mkdir()
    for name in ("writer-inputs.json", "review-references.json"):
        (wrong/name).write_bytes((tmp_path/"smaller"/name).read_bytes())
    io.save(wrong/"manifest.json", wrong_version)
    with pytest.raises(io.AuditError, match="package differs"):
        notes.read_package(wrong, cache)
    with pytest.raises(io.AuditError, match="frozen"):
        notes.prepare_budget(base, tmp_path/"not-smaller", 2048, cache)


def test_budget_notes_require_the_budget_trained_writer_version(tmp_path, monkeypatch):
    manifest = dict(version=notes.BUDGET_PACKAGE_VERSION,
                    manifest_sha256="budget-package")
    inputs = [dict(article_id="paper", split="test", source_sha256="source",
                   chunks=["chunk"])]
    monkeypatch.setattr(notes, "read_package", lambda package, cache:
                        (manifest, inputs))
    run = tmp_path/"run"
    run.mkdir()
    io.save(run/"run.json", dict(version=notes.BUDGET_ADAPTED_VERSION,
                                 package_sha256="budget-package"))
    with (run/"audited-final-notes.jsonl").open("x") as output:
        for fmt, note in (("prose", "- fact"), ("json", '{"fact":"yes"}')):
            output.write(json.dumps(dict(article_id="paper", format=fmt,
                split="test", source_sha256="source", note=note,
                note_sha256=reader.reader._hash(note), chain=[{"unit_id":"unit"}]))+"\n")
    io.save(run/"audited-report.json", dict(
        version=notes.BUDGET_ADAPTED_VERSION, complete=True, final_notes=2,
        final_notes_sha256=io.sha(run/"audited-final-notes.jsonl")))
    _, _, indexed = reader.read_notes(tmp_path, run, tmp_path)
    assert set(indexed) == {("paper", "prose"), ("paper", "json")}
    with pytest.raises(io.AuditError, match="audited run"):
        reader.read_notes(tmp_path, run, tmp_path,
                          writer_version=notes.STOCK_VERSION)


def test_reader_note_check_uses_its_declared_budget():
    note = "- " + "word " * 600
    count = lambda text: len(text.split())
    with pytest.raises(io.AuditError, match="over budget"):
        base_reader._checked_note(note, "prose", count, limit=512)
    base_reader._checked_note(note, "prose", count, limit=1024)


def test_budget_trained_reader_rejects_another_notebook_limit(monkeypatch):
    monkeypatch.setattr(base_reader, "read_package", lambda path:
        (dict(version=base_reader.BUDGET_VERSION, kind="mixed-validation",
              budget=512), [], []))
    monkeypatch.setattr(base_reader, "verify_package_tokenizer",
                        lambda manifest, cache: None)
    monkeypatch.setattr(base_reader, "read_authorization",
                        lambda path, scope: {})
    monkeypatch.setattr(reader, "read_notes", lambda *args, **kwargs:
        (dict(version=notes.BUDGET_PACKAGE_VERSION, notebook_limit=1024), [], {}))
    with pytest.raises(io.AuditError, match="budgets differ"):
        reader.end_to_end_test("reader", "test", "writer", "cache", "output",
                               "authorization", arm="stock")


def test_native_unanswerable_requires_all_original_annotations():
    article = {"qas": [
        {"question_id":"a", "question":"Unknown?", "answers":[
            {"answer":{"unanswerable":True}},
            {"answer":{"unanswerable":True}}]},
        {"question_id":"b", "question":"Mixed?", "answers":[
            {"answer":{"unanswerable":True}},
            {"answer":{"unanswerable":False}}]},
        {"question_id":"c", "question":"Unlabeled?", "answers":[]},
    ]}
    assert notes.native_unanswerable(article) == [
        {"question_id":"a", "question":"Unknown?"}]


def test_review_label_requires_exact_note_identity_and_answer_type():
    references = {"paper":{"answerable":[{"question_id":"q"}],
                            "unanswerable":[{"question_id":"u"}]}}
    indexed = {("paper","prose"):{"note_sha256":"frozen"}}
    label = dict(article_id="paper", question_id="q", format="prose",
                 note_sha256="frozen", supported_answer="42", reviewer="reviewer")
    assert reader.reviewed_labels([label], references, indexed) == {
        ("paper","q","prose"):"42"}
    with pytest.raises(io.AuditError, match="unbound"):
        reader.reviewed_labels([{**label,"note_sha256":"other"}], references, indexed)
    with pytest.raises(io.AuditError, match="duplicate"):
        reader.reviewed_labels([label,label], references, indexed)
    with pytest.raises(io.AuditError, match="text or null"):
        reader.reviewed_labels([{**label,"supported_answer":"unanswerable"}],
                               references, indexed)
    assert reader.reviewed_labels([{**label,"supported_answer":None}],
                                  references, indexed) == {("paper","q","prose"):None}
    negative = {**label,"question_id":"u","supported_answer":None}
    assert reader.reviewed_labels([negative], references, indexed) == {
        ("paper","u","prose"):None}
    with pytest.raises(io.AuditError, match="cannot become a positive"):
        reader.reviewed_labels([{**negative,"supported_answer":"invented"}],
                               references, indexed)


def test_reader_v2_package_and_gpu_scope_are_distinct(tmp_path):
    io.save(tmp_path/"examples.json", [])
    io.save(tmp_path/"gate.json", [])
    manifest = dict(version=base_reader.NEW_WRITER_VERSION,
        examples_sha256=io.sha(tmp_path/"examples.json"),
        gate_sha256=io.sha(tmp_path/"gate.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(tmp_path/"manifest.json", manifest)
    loaded, _, _ = base_reader.read_package(tmp_path)
    assert loaded["version"] == base_reader.NEW_WRITER_VERSION
    auth = tmp_path/"authorization.json"
    io.save(auth, dict(scope=base_reader.NEW_WRITER_VERSION,
        instruction="Run reader v2 on local GPU", max_gpu_seconds=10))
    base_reader.read_authorization(auth, base_reader.NEW_WRITER_VERSION)
    with pytest.raises(io.AuditError, match="authorization"):
        base_reader.read_authorization(auth, base_reader.VERSION)


def test_literal_answer_is_only_a_review_suggestion():
    assert reader.literal_candidate(["word2vec BIBREF0"],
        "The method uses word2vec for expansion.") == "word2vec"
    assert reader.literal_candidate(["word2vec"],
        "The method uses embeddings but omits the model name.") is None


def test_passage_anchor_keeps_new_validation_papers_out():
    current = [dict(article_id="train", question_id="same", source="passage",
                    split="train", label_kind="supported")]
    old = [dict(article_id="train", question_id="same", source="passage"),
           dict(article_id="heldout", question_id="q", source="passage"),
           dict(article_id="other", question_id="q", source="passage")]
    merged = reader.add_passage_anchor(current, old, {"heldout"})
    assert [(x["article_id"], x["question_id"]) for x in merged] == [
        ("train", "same"), ("other", "q")]
    assert merged[-1]["split"] == "train"
