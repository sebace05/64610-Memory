"""Software fixtures only: no tokenizer downloads, GPU, or real model calls."""
from dataclasses import asdict
import json
import math
from pathlib import Path
import re

import pytest

from game_memory import paper_calibration as pc
from game_memory.components import Generation


@pytest.mark.parametrize("text,limit", [
    ("A paragraph.\n\nAnother paragraph.\n", 20),
    ("汉字 🙂 café\n\n" * 40, 17),
    ("x" * 101, 13),
    (" \n\n \nword\n\n", 3),
])
def test_chunks_preserve_every_character_and_obey_limit(text, limit):
    pieces = pc.chunks(text, limit, len)
    assert "".join(pieces) == text
    assert all(0 < len(x) <= limit for x in pieces)


def test_paragraph_boundaries_are_preferred_when_units_fit():
    text = "Alpha.\n\nBeta.\n\nGamma."
    assert pc.chunks(text, 16, len) == ["Alpha.\n\nBeta.\n\n", "Gamma."]


def test_unrepresentable_character_fails_instead_of_dropping_text():
    with pytest.raises(ValueError, match="Unicode character"):
        pc.chunks("🙂", 1, lambda s: 2 * len(s))


def sample(identity="S00"):
    paragraphs = [dict(section="Method", text="Alpha has 17 orbits. " + "filler " * 800),
                  dict(section="Results", text="Beta has 56 orbits. Gamma has 300 orbits. " + "filler " * 800)]
    result = dict(paper_id=identity, qasper_id="synthetic-only", title="Fixture title",
                  abstract="Software verification", paragraphs=paragraphs,
                  source_tokens=3000, questions=[
                      dict(question_id=f"Q{i}", question=f"How many orbits for {name}?",
                           aliases=[value], evidence_text=paragraphs[p]["text"], evidence_index=p)
                      for i, (name, value, p) in enumerate((("Alpha", "17", 0), ("Beta", "56", 1),
                                                          ("Gamma", "300", 1)))])
    result["schedule"] = pc.schedule(result, lambda s: math.ceil(len(s) / 4))
    result["request_ceiling"] = 9 + sum(x["request_ceiling"] for x in result["schedule"])
    return result


def test_only_middle_paper_gets_the_four_fixed_configurations():
    assert len(sample("S00")["schedule"]) == 2
    assert len(sample("S02")["schedule"]) == 2
    grid = sample("S01")["schedule"]
    assert len(grid) == 8
    assert {(x["allowance"], x["chunk_limit"]) for x in grid} == {
        (2048, 1024), (2048, 2048), (4096, 1024), (4096, 2048)}


def test_setup_selection_excludes_source_overlap_and_deduplicates_test_contexts():
    pool = [dict(title=f"Title {i}", abstract="", qasper_id=str(i),
                 paragraphs=[dict(section="S", text="word " * (50 + i))]) for i in range(4)]
    test = [{"id": str(i), "context": "Source Title 0 " + "extra " * 20} for i in range(4)]
    result = pc.setup_selection(pool, test, len)
    assert result["distinct_test_contexts"] == 1
    assert result["overlap_exclusions"] == ["0"]
    assert {x["qasper_id"] for x in result["papers"]} == {"1", "2", "3"}
    assert result["test_predictions"] == 0


def test_diagnostic_scoring_supports_partial_overlap_and_abstention():
    assert pc.grade("The red fox.", ["red fox"])["f1"] == 1
    assert pc.grade("red", ["red fox"])["f1"] == pytest.approx(2 / 3)
    assert pc.grade("unanswerable", ["17"])["f1"] == 0
    assert pc.grade("", ["17"])["empty"]


class FixtureModel:
    metadata = dict(is_fake=True, model_id="synthetic-calibration-only")

    def __init__(self, fail_at=None):
        self.calls = []
        self.fail_at = fail_at

    def count_tokens(self, text):
        return math.ceil(len(text) / 4)

    def generate(self, messages, *, purpose):
        self.calls.append((messages, purpose))
        if len(self.calls) == self.fail_at:
            raise RuntimeError("fixture inference failed")
        if purpose != "action":
            payload = json.loads(messages[1].content)
            facts = list(dict.fromkeys(re.findall(r"\b[A-Z][a-z]+ has \d+ orbits\.",
                         payload["previous_memory"] + " " + payload["chunk"])))
            text = json.dumps({"facts": facts}) if "JSON object" in messages[0].content else " ".join(facts)
        else:
            context, question = messages[1].content.split("\n\nQuestion:\n")
            name = question.split()[-1].rstrip("?")
            found = re.search(rf"{name} has (\d+) orbits", context)
            text = found[1] if found else "unanswerable"
        return Generation(text, 20, self.count_tokens(text), .01)


def test_pipeline_audits_generated_notes_and_hides_future_questions(tmp_path):
    item, model = sample(), FixtureModel()
    out = tmp_path / "run"
    pc.run(item, out, loader=lambda _: model)
    report = pc.report(out)
    assert report["requests"] == report["responses"] == len(model.calls)
    assert len(report["rows"]) == 5
    assert all(x["correct"] == 3 for x in report["rows"] if x["condition"] != "no_context")
    assert next(x for x in report["rows"] if x["condition"] == "no_context")["correct"] == 0
    for messages, purpose in model.calls:
        if purpose != "action":
            payload = json.loads(messages[1].content)
            assert set(payload) == {"previous_memory", "chunk", "memory_token_limit"}
            assert all(q["question"] not in str([asdict(m) for m in messages]) for q in item["questions"])


def test_infrastructure_error_preserves_original_failure_and_partial_requests(tmp_path):
    out = tmp_path / "failed"
    with pytest.raises(RuntimeError, match="fixture inference failed"):
        pc.run(sample(), out, loader=lambda _: FixtureModel(fail_at=11))
    status = json.loads((out / "status.json").read_text())
    assert not status["complete"] and status["delegated_calls"] == 11
    assert (out / "references/completion.json").is_file()
    assert not (out / "prose-b2048-c2048/completion.json").exists()
    with pytest.raises(pc.mp.AuditError, match="incomplete"):
        pc.report(out)


def test_request_ceiling_does_not_silently_continue(tmp_path):
    item, out, model = sample(), tmp_path / "limited", FixtureModel()
    item["request_ceiling"] = 1
    with pytest.raises(pc.mp.StageTimeout, match="ceiling"):
        pc.run(item, out, loader=lambda _: model)
    assert len(model.calls) == 1


def test_wrong_gpu_is_recorded_and_rejected_before_loading_weights(tmp_path, monkeypatch):
    from game_memory import transformers_model as tm
    monkeypatch.setattr(pc.transport, "runtime_and_cache", lambda *args:
                        ({"runtime": {"gpu": "NVIDIA A10"}}, {}))
    def forbidden(*args):
        raise AssertionError("weights must not load on a rejected GPU")
    monkeypatch.setattr(tm, "TransformersModel", forbidden)
    with pytest.raises(RuntimeError, match="got 'NVIDIA A10'"):
        pc.load_model(tmp_path)
    assert json.loads((tmp_path / "runtime-cache.json").read_text())["runtime"]["gpu"] == "NVIDIA A10"


def test_completion_hash_detects_modified_saved_notebook(tmp_path):
    out = tmp_path / "tampered"
    pc.run(sample(), out, loader=lambda _: FixtureModel())
    target = out / "prose-b2048-c2048/writes.jsonl"
    target.write_text(target.read_text().replace("17 orbits", "99 orbits"))
    with pytest.raises(pc.mp.AuditError):
        pc.report(out)
