"""Offline checks for question isolation and complete fresh gate chains."""

import json

import pytest

from game_memory import evaluation_io as io
from game_memory import qasper_reader_gate_notebooks as gate
from game_memory.components import Generation


class FakeWriterModel:
    metadata = {"is_fake": True}

    def count_tokens(self, text):
        return len(text)

    def generate(self, messages, *, purpose):
        fmt = "prose" if "Use terse bullet notes." in messages[0].content else "json"
        answer = "- visible fact" if fmt == "prose" else '{"fact":"visible"}'
        return Generation(answer, 11, len(answer), .01)


def test_run_keeps_questions_out_of_writer_and_audits_every_chain(tmp_path, monkeypatch):
    cache, package, output = (tmp_path/name for name in ("cache", "package", "output"))
    cache.mkdir(); package.mkdir()
    (cache/"tokenizer.json").write_text("tokenizer")
    source = "First source. Second source."
    chunks = ["First source. ", "Second source."]
    io.save(package/"writer-inputs.json", [dict(article_id="paper", chunks=chunks,
        source_sha256=gate.q.text_sha(source), source_tokens=len(source))])
    io.save(package/"review-references.json", [dict(article_id="paper",
        source_sha256=gate.q.text_sha(source), question_id="q1",
        question="SECRET QUESTION", answers=["SECRET ANSWER"], evidence="Second source.")])
    manifest = dict(version=gate.VERSION, writer=gate.checked.AUTO_PROMPT_VERSION,
        article_ids=["paper"], input_sha256=io.sha(package/"writer-inputs.json"),
        reference_sha256=io.sha(package/"review-references.json"),
        tokenizer_sha256=io.sha(cache/"tokenizer.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(package/"manifest.json", manifest)
    authorization = tmp_path/"authorization.json"
    io.save(authorization, dict(scope=gate.VERSION, instruction="Run local fixture",
                                max_gpu_seconds=30))
    monkeypatch.setattr(gate.reader, "local_preflight", lambda cache: {
        "enough_free_memory_for_fit_check": True})
    monkeypatch.setattr(gate, "TransformersModel", lambda config: FakeWriterModel())
    report = gate.run(package, cache, output, authorization)
    assert report["writer_updates"] == 4
    for trace in (output/"units").glob("*/events.jsonl"):
        assert "SECRET QUESTION" not in trace.read_text()
        assert "SECRET ANSWER" not in trace.read_text()
    monkeypatch.setattr(gate.runtime, "cached_tokenizer", lambda cache: type("T", (), {
        "encode": lambda self, text, add_special_tokens=False: list(text)})())
    packet = tmp_path/"packet.jsonl"
    result = gate.review_packet(package, cache, output, packet)
    assert result["chains"] == 4
    rows = [json.loads(line) for line in packet.read_text().splitlines()]
    assert {row["format"] for row in rows} == {"prose", "json"}
    assert all(len(row["chain"]) == 2 for row in rows)
    (output/"units"/"paper-prose-001"/"summary.json").write_text("{}")
    with pytest.raises(io.AuditError, match="hash mismatch"):
        gate.review_packet(package, cache, output, tmp_path/"second-packet.jsonl")


def test_unreviewed_draft_removes_equivalent_numeric_fact(tmp_path, monkeypatch):
    packet = tmp_path/"packet.jsonl"
    rows = [dict(article_id="paper", question_id="q", format=fmt,
        source_sha256="source", question="How many sentences?",
        paper_answers_for_review_only=["1500 sentences"],
        evidence_paragraph_for_review_only="The corpus had 1500 sentences.",
        final_notebook=("- Classifier used 1,500 sentences.\n- Another fact."
                        if fmt == "prose" else
                        '{"training":{"classifier":"Used 1,500 sentences","other":"Another fact"}}'))
        for fmt in ("prose", "json")]
    packet.write_text("\n".join(json.dumps(row) for row in rows)+"\n")
    monkeypatch.setattr(gate.runtime, "cached_tokenizer", lambda cache: type("T", (), {
        "encode": lambda self, text, add_special_tokens=False: list(text)})())
    out = tmp_path/"draft.jsonl"
    gate.draft_pairs(packet, tmp_path, out)
    drafts = [json.loads(line) for line in out.read_text().splitlines()]
    assert all(draft["review_status"] == "unreviewed" for draft in drafts)
    assert all("1,500" not in draft["missing"] for draft in drafts)
    assert all("1500 sentences" in draft["sufficient"] for draft in drafts)
    assert '"other":"Another fact"' in drafts[1]["missing"]
