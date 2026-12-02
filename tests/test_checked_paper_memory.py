"""Scripted generations exercise real host tool routing, never model quality."""
import json

import pytest

from game_memory import checked_paper_memory as checked
from game_memory import paper_memory as paper
from game_memory import qasper_budget_pilot as pilot
from game_memory.components import Generation, MemoryContext


class ScriptedModel:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.calls = []

    def count_tokens(self, text):
        return len(text)  # Character-based test counter, not a Qwen approximation.

    def generate(self, messages, *, purpose):
        self.calls.append((messages, purpose))
        output = next(self.outputs)
        if isinstance(output, Exception):
            raise output
        return Generation(output, sum(len(m.content) for m in messages), len(output), .01)


@pytest.mark.parametrize("format", ["prose", "json"])
@pytest.mark.parametrize("budget", [2048, 4096, 8192])
def test_exact_check_feedback_drives_two_revisions_and_only_checked_text_is_saved(format, budget):
    writer = checked.WRITERS[format]()
    previous = "Earlier facts." if format == "prose" else '{"old":"Earlier facts."}'
    valid = "Alpha has 17 orbits." if format == "prose" else ' { "facts": "Alpha has 17 orbits." } '
    oversized = "x"*(budget+1)
    if format == "json":
        oversized = json.dumps({"facts":oversized})
    model = ScriptedModel([checked.CALL_PREFIX+oversized,
                           checked.CALL_PREFIX+oversized, checked.CALL_PREFIX+valid])
    result = writer.update(previous, "Alpha has 17 orbits.", MemoryContext(budget), model)
    assert result.memory == writer.render(valid)
    assert len(result.memory) <= budget and checked.CALL_PREFIX not in result.memory
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair", "memory_repair"]
    reports = [json.loads(e.removeprefix("notebook_check:")) for e in result.events
               if e.startswith("notebook_check:")]
    expected = len(writer.render(oversized))
    assert [r["valid"] for r in reports] == [False, False, True]
    assert reports[0]["stored_tokens"] == expected
    assert reports[0]["over_by"] == expected-budget
    assert reports[0]["limit_tokens"] == budget
    for messages, _ in model.calls[1:]:
        assert json.dumps(reports[0], sort_keys=True, ensure_ascii=False) in messages[-1].content
        assert messages[:2] == model.calls[0][0]
    assert result.events[-1] == "memory_repair_accepted"


@pytest.mark.parametrize("bad", ["plain notebook without a call", '{"valid":true,"stored_tokens":0}',
                                 "some commentary\ncheck_notebook\nnotebook"])
def test_plain_output_and_forged_tool_results_cannot_bypass_host_check(bad):
    writer = checked.CheckedPaperProseMemory()
    model = ScriptedModel([bad]*3)
    result = writer.update("previous", "new evidence", MemoryContext(2048), model)
    assert result.memory == "previous" and len(model.calls) == 3
    assert result.events[-1] == "memory_fallback:previous_valid_memory"
    assert all("check_notebook_call_required" in model.calls[i][0][-1].content for i in (1,2))


def test_malformed_json_feedback_then_exact_canonical_submission():
    writer = checked.CheckedPaperJSONMemory()
    model = ScriptedModel([checked.CALL_PREFIX+'{"x":',
                           checked.CALL_PREFIX+'{ "z": 17, "a": "café" }'])
    result = writer.update("{}", "café has 17 orbits.", MemoryContext(2048), model)
    assert result.memory == '{"a":"café","z":17}'
    assert "memory_repair_json_canonicalized" in result.events
    feedback = model.calls[-1][0][-1].content
    assert '"reason": "malformed_json"' in feedback and '"stored_tokens": null' in feedback


def test_repeated_failed_checks_preserve_exact_previous_state():
    previous = ' { "earlier": "17 orbits" } '
    model = ScriptedModel([checked.CALL_PREFIX+'{"x":1,"x":2}']*3)
    result = checked.CheckedPaperJSONMemory().update(previous, "chunk", MemoryContext(2048), model)
    assert result.memory == previous and len(model.calls) == checked.MAX_TOOL_CALLS


def test_infrastructure_failure_propagates_without_fallback():
    model = ScriptedModel([checked.CALL_PREFIX+"x"*2049, RuntimeError("transport failed")])
    with pytest.raises(RuntimeError, match="transport failed"):
        checked.CheckedPaperProseMemory().update("previous", "chunk", MemoryContext(2048), model)
    assert len(model.calls) == 2
    model = ScriptedModel([checked.CALL_PREFIX+"candidate"])
    model.count_tokens = lambda s: -1 if s == "candidate" else len(s)
    with pytest.raises(ValueError, match="invalid token count"):
        checked.CheckedPaperProseMemory().update("previous", "chunk", MemoryContext(2048), model)


def test_prompt_describes_actual_tool_and_excludes_incompatible_v2_return_instruction():
    writer = checked.CheckedPaperProseMemory()
    messages = writer._messages("previous", "new chunk", 4096)
    assert checked.WRITER_PROMPT_VERSION in messages[0].content
    assert "exact Qwen tokenizer" in messages[0].content
    assert "text-routed tool" in messages[0].content
    assert "3 tool-call attempts" in messages[0].content
    assert "Return only the replacement notebook" not in messages[0].content
    assert "Call check_notebook" in messages[1].content
    assert "previous" in messages[1].content and "new chunk" in messages[1].content
    assert writer.metadata["tool_version"] == checked.TOOL_VERSION
    assert writer.metadata["max_repairs"] == 2


def test_explicit_version_selection_keeps_completed_pilot_on_v2():
    assert pilot.settings()["writer_prompt"] == paper.WRITER_PROMPT_VERSION
    for format in ("prose", "json"):
        assert type(paper.writer_for(format, paper.WRITER_PROMPT_VERSION)) is paper.WRITERS[format]
        assert type(paper.writer_for(format, checked.WRITER_PROMPT_VERSION)) is checked.WRITERS[format]
    with pytest.raises(ValueError, match="unsupported writer"):
        paper.writer_for("prose", "invented-version")
