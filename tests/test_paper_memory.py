"""Current notebook prompt and lossless chunking checks with synthetic token counters."""
import json
import math
import pytest
from game_memory import paper_memory as pm
from game_memory.components import Generation, MemoryContext

class FixtureModel:
    metadata = dict(is_fake=True, model_id="synthetic-paper-fixture")

    def __init__(self, *, bad_writes=(), fail_at=None):
        self.calls = []
        self.bad_writes = list(bad_writes)
        self.fail_at = fail_at

    def count_tokens(self, text):
        return math.ceil(len(text) / 4)

    def generate(self, messages, *, purpose):
        self.calls.append((messages, purpose))
        if len(self.calls) == self.fail_at:
            raise RuntimeError("synthetic transport interruption")
        if purpose != "action":
            user = messages[1].content
            if user.startswith("Notebook allowance:"):
                previous, chunk = user.split("\n\nPrevious notebook:\n", 1)[1].split(
                    "\n\nNew article chunk:\n", 1)
                payload = dict(previous_memory=previous, chunk=chunk.removesuffix(
                    "\n\nReturn the complete replacement notebook."))
            else:
                payload = json.loads(user)
            facts = " ".join(part for part in (payload["previous_memory"], payload["chunk"])
                             if "orbits" in part)
            # Keep just the supplied literal sentences, irrespective of question.
            import re
            facts = " ".join(dict.fromkeys(re.findall(r"\b[A-Z][a-z]+ has \d+ orbits\.", facts)))
            text = (json.dumps(dict(facts=facts)) if "JSON object" in messages[0].content else facts)
            if self.bad_writes:
                text = self.bad_writes.pop(0)
        else:
            import re
            user = messages[1].content
            entity = user.rsplit("Question:\n", 1)[1].split()[-1].rstrip("?")
            context = user.split("\n\nQuestion:\n", 1)[0]
            match = re.search(rf"{entity} has (\d+) orbits", context)
            text = match[1] if match else pm.ABSTAIN
            # Deliberate ordinary error; it must stay in the scored denominator.
            if entity == "Gamma" and "Title:" in context:
                text = "999"
        return Generation(text, 10, self.count_tokens(text), .01)


@pytest.mark.parametrize("fmt", ["prose", "json"])
@pytest.mark.parametrize("limit", [2048, 4096, 8192])
@pytest.mark.parametrize("repair_succeeds", [True, False])
def test_explicit_budget_writer_uses_actual_limit_and_retains_validation(fmt, limit, repair_succeeds):
    writer = pm.WRITERS[fmt]()
    previous = "Earlier facts." if fmt == "prose" else '{"facts":"Earlier facts."}'
    oversized = "x" * (4 * (limit + 1))
    valid = "Alpha has 17 orbits."
    if fmt == "json":
        oversized = json.dumps(dict(facts=oversized))
        valid = json.dumps(dict(facts=valid))
    model = FixtureModel(bad_writes=[oversized, valid if repair_succeeds else oversized])
    result = writer.update(previous, "new chunk", MemoryContext(limit), model)
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair"]
    for messages, _ in model.calls:
        assert f"at most {limit} total Qwen tokens" in messages[0].content
        assert messages[1].content == (
            f"Notebook allowance: {limit} Qwen tokens\n\nPrevious notebook:\n{previous}"
            "\n\nNew article chunk:\nnew chunk\n\nReturn the complete replacement notebook.")
        assert "forbidden action" not in str(messages)
    repair = model.calls[1][0][-1].content
    candidate_count = model.count_tokens(writer.render(oversized))
    assert f"uses {candidate_count} Qwen tokens" in repair
    assert f"by at least {candidate_count - limit} tokens" in repair
    assert "Do not repeat the rejected notebook unchanged" in repair
    assert writer.metadata["prompt_version"] == pm.WRITER_PROMPT_VERSION
    assert model.count_tokens(writer.render(result.memory)) <= limit
    assert any(event.startswith("memory_rejected:over_budget:") for event in result.events)
    if repair_succeeds:
        assert "17 orbits" in result.memory
        assert "memory_repair_accepted" in result.events
    else:
        assert result.memory == previous
        assert result.events[-1] == "memory_fallback:previous_valid_memory"


@pytest.mark.parametrize("fmt", ["prose", "json"])
def test_sectioned_writer_preserves_literal_evidence_and_excludes_other_state(fmt):
    previous = '  Previous "quoted" café facts.\nSecond line.\n'
    if fmt == "json":
        previous = '{"dataset":"café","quote":"exact words"}'
    chunk = 'Results:\nAccuracy was 91.2%.\nThe method is called "Example".\n'
    messages = pm.WRITERS[fmt]()._messages(
        previous, chunk, 4096)
    assert "sole article\nevidence available for answering factual questions" in messages[0].content
    assert "Do not replace it with a summary of\nonly the newest chunk" in messages[0].content
    assert f"Previous notebook:\n{previous}\n\nNew article chunk:\n{chunk}\n\n" in messages[1].content
    assert "forbidden action" not in str(messages)


@pytest.mark.parametrize("candidate,feedback", [
    ('{"facts":', "not valid JSON"),
    ('{"facts":"earlier","facts":"later"}', "Use each key only once within each object"),
])
def test_v2_json_repairs_explain_syntax_failures_with_same_evidence(candidate, feedback):
    writer = pm.PaperJSONMemory()
    model = FixtureModel(bad_writes=[candidate, '{"facts":"Alpha has 17 orbits."}'])
    result = writer.update("{}", "Alpha has 17 orbits.", MemoryContext(2048), model)
    assert "memory_repair_accepted" in result.events
    primary, repair = (messages for messages, _ in model.calls)
    assert repair[:2] == primary and repair[2].content == candidate
    assert feedback in repair[-1].content
    assert "at most 2048 total Qwen tokens" in repair[-1].content


@pytest.mark.parametrize("text,limit", [
    ("A paragraph.\n\nAnother paragraph.\n", 20),
    ("汉字 🙂 café\n\n" * 40, 17),
    ("x" * 101, 13),
    (" \n\n \nword\n\n", 3),
])
def test_chunks_preserve_every_character_and_obey_limit(text, limit):
    pieces = pm.chunk_text(text, limit, len)
    assert "".join(pieces) == text
    assert all(0 < len(x) <= limit for x in pieces)


def test_paragraph_boundaries_are_preferred_when_units_fit():
    text = "Alpha.\n\nBeta.\n\nGamma."
    assert pm.chunk_text(text, 16, len) == ["Alpha.\n\nBeta.\n\n", "Gamma."]


def test_unrepresentable_character_fails_instead_of_dropping_text():
    with pytest.raises(ValueError, match="Unicode character"):
        pm.chunk_text("🙂", 1, lambda s: 2 * len(s))
