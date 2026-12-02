"""Current notebook syntax, budget, failure, and accounting checks; no stock inference."""
import json
from dataclasses import replace
import pytest
from game_memory.components import Generation, MemoryContext
from game_memory.paper_memory import PaperProseMemory as ProseMemory, PaperJSONMemory as StructuredMemory
from game_memory.evaluation_io import _LoggedModel

STRATEGIES = (ProseMemory, StructuredMemory)
CONTEXT = MemoryContext(256)
OBSERVATION = "The dataset contains 17 papers."
NOTE = "The dataset contains 17 papers."

class ScriptedModel:
    """Every generation must consume an explicit response from the test."""

    def __init__(self, outputs, counter=len):
        self.outputs = iter(outputs)
        self.counter = counter
        self.calls = []
        self.counted = []

    @property
    def metadata(self):
        return {"implementation": "ScriptedModel", "is_fake": True,
                "tokenizer": "controlled_test_counter_not_qwen"}

    def count_tokens(self, text):
        self.counted.append(text)
        return self.counter(text)

    def generate(self, messages, *, purpose):
        self.calls.append((tuple(messages), purpose))
        text = next(self.outputs)  # An unexpected third call fails the test.
        if isinstance(text, Exception):
            raise text
        return Generation(text, sum(len(m.content) for m in messages), len(text), 0.25)


def state_with_note(memory, note=NOTE):
    if isinstance(memory, ProseMemory):
        return note
    obj = {"note": note}
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sized_candidate(memory, size):
    """Create a candidate whose complete rendering has exactly size characters."""
    overhead = len(memory.render(state_with_note(memory, "")))
    return state_with_note(memory, "x" * (size - overhead))


def update(memory, outputs, *, previous=None, context=CONTEXT, counter=len):
    model = ScriptedModel(outputs, counter)
    result = memory.update(memory.empty() if previous is None else previous,
                           OBSERVATION, context, model)
    return result, model


@pytest.mark.parametrize("factory,state,rendered", [
    (ProseMemory, "", ""),
    (StructuredMemory, "{}", "{}"),
])
def test_empty_states_are_deterministic_and_have_no_task_information(factory, state, rendered):
    memory = factory()
    assert memory.empty() == state == memory.empty()
    assert memory.render(state) == rendered == memory.render(state)
    metadata = memory.metadata
    assert metadata["strategy"] in {"prose", "structured"}
    assert metadata["is_fake"] is False and metadata["max_repairs"] == 1
    assert metadata["prompt_version"] and metadata["render_version"]
    json.dumps(metadata)


def test_prose_preserves_content_and_whitespace_verbatim():
    text = '  Remember “café”.\nUse "quoted" notes.\n'
    memory = ProseMemory()
    result, model = update(memory, [text], previous="Old notebook.")
    assert result.memory == memory.render(text) == text
    assert "Previous notebook:\nOld notebook.\n\nNew article chunk:" in model.calls[0][0][1].content


def test_empty_prose_is_a_valid_deliberate_update():
    result, model = update(ProseMemory(), [""], previous=NOTE)
    assert result.memory == "" and result.events == ("memory_accepted",)
    assert len(model.calls) == 1


def test_json_parses_nested_general_values_and_logs_canonical_formatting():
    raw = ' { "z": [1, true, null, {"b": 2, "a": 1}], "a": "café" }\n'
    expected = '{"a":"café","z":[1,true,null,{"a":1,"b":2}]}'
    memory = StructuredMemory()
    result, model = update(memory, [raw])
    assert result.memory == expected
    assert json.loads(result.memory) == json.loads(raw)
    assert result.events == ("memory_json_canonicalized", "memory_accepted")
    assert memory.render(raw) == memory.render(expected) == expected
    assert memory.render(memory.render(raw)) == expected
    assert model.counted[-1] == expected


def test_json_whitespace_inside_values_is_preserved_and_counted():
    raw = '{ "note": "  keep spaces\\n" }'
    expected = '{"note":"  keep spaces\\n"}'
    result, model = update(StructuredMemory(), [raw])
    assert result.memory == expected
    assert model.counted[-1] == expected


@pytest.mark.parametrize("factory", (StructuredMemory,))
@pytest.mark.parametrize("number", (
    "9007199254740993.0", "1e-400", "0.10000000000000001",
))
def test_numeric_value_change_requests_repair_instead_of_corrupting_fact(factory, number):
    memory = factory()
    raw = f'{{"quantity":{number}}}'
    replacement = state_with_note(memory, f"Quantity {number}.")
    result, model = update(memory, [raw, replacement])
    assert result.memory == replacement
    assert number in memory.render(result.memory)
    assert result.events == ("memory_rejected:json_number_changed",
                             "memory_repair_accepted")
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair"]


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_equivalent_decimal_formatting_remains_valid(factory):
    memory = factory()
    raw = '{"quantity":1.2300}'
    result, _ = update(memory, [raw])
    assert "1.23" in memory.render(result.memory)
    assert "1.2300" not in memory.render(result.memory)


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_unrepresentable_json_number_accepts_valid_repair(factory):
    memory = factory()
    extreme = '{"n":1e-9999999999999999999}'
    replacement = state_with_note(memory, "Retain exact quantity as text")

    result, model = update(memory, [extreme, replacement])

    assert result.memory == replacement
    assert result.events == ("memory_rejected:json_number_unrepresentable",
                             "memory_repair_accepted")
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair"]


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_unrepresentable_json_number_then_bad_repair_retains_exact_previous(factory):
    memory = factory()
    extreme = '{"n":1e-9999999999999999999}'
    previous = state_with_note(memory, "Keep this earlier fact")

    result, model = update(memory, [extreme, "malformed repair"], previous=previous)

    assert result.memory == previous
    assert result.events == ("memory_rejected:json_number_unrepresentable",
                             "memory_repair_rejected:malformed_json",
                             "memory_fallback:previous_valid_memory")
    assert len(model.calls) == 2


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_unrepresentable_json_number_initialization_falls_back_to_empty(factory):
    memory = factory()
    extreme = '{"n":1e-9999999999999999999}'

    result, model = update(memory, [extreme, "malformed repair"])

    assert result.memory == memory.empty()
    assert result.events == ("memory_rejected:json_number_unrepresentable",
                             "memory_repair_rejected:malformed_json",
                             "memory_fallback:previous_valid_memory")
    assert len(model.calls) == 2


@pytest.mark.parametrize("factory", STRATEGIES)
def test_exactly_256_counted_tokens_is_accepted(factory):
    memory = factory()
    candidate = sized_candidate(memory, 256)
    result, model = update(memory, [candidate])
    assert result.memory == candidate
    assert len(memory.render(result.memory)) == 256
    assert len(model.calls) == 1


@pytest.mark.parametrize("factory", STRATEGIES)
def test_one_counted_token_over_budget_is_rejected_without_truncation(factory):
    memory = factory()
    candidate = sized_candidate(memory, 257)
    result, model = update(memory, [candidate, candidate])
    assert result.memory == memory.empty()
    assert result.events == ("memory_rejected:over_budget:257>256",
                             "memory_repair_rejected:over_budget:257>256",
                             "memory_fallback:previous_valid_memory")
    assert memory.render(candidate) in model.counted
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair"]


def test_json_punctuation_and_keys_count_not_just_values():
    memory = StructuredMemory()
    candidate = '{"long_key":"x"}'
    # The value alone fits, but the complete canonical JSON does not.
    result, model = update(memory, [candidate, candidate],
                           context=replace(CONTEXT, memory_token_limit=len(candidate) - 1))
    assert result.memory == memory.empty()
    assert candidate in model.counted
    assert result.events[0].startswith("memory_rejected:over_budget:")


@pytest.mark.parametrize("raw,reason", [
    ("", "malformed_json"),
    ('```json\n{}\n```', "malformed_json"),
    ('{"note":', "malformed_json"),
    ('{"note":1,}', "malformed_json"),
    ('{} {}', "malformed_json"),
    ('Explanation: {"note":"fact"}', "malformed_json"),
    ('{"note":"fact"} explanation', "malformed_json"),
    ('[]', "json_object_required"),
    ('null', "json_object_required"),
    ('"not an object"', "json_object_required"),
    ('{"x":1,"x":2}', "duplicate_json_key"),
    ('{"a":[{"x":1,"x":2}]}', "duplicate_json_key"),
    ('{"x":NaN}', "nonfinite_json_number"),
    ('{"x":Infinity}', "nonfinite_json_number"),
    ('{"x":-Infinity}', "nonfinite_json_number"),
    ('{"x":1e400}', "nonfinite_json_number"),
    ('{"x":"\\ud800"}', "invalid_unicode"),
])
def test_structured_rejects_invalid_syntax_without_semantic_repair(raw, reason):
    result, model = update(StructuredMemory(), [raw, "{}"])
    assert result.memory == "{}"
    assert result.events == (f"memory_rejected:{reason}", "memory_repair_accepted")
    assert len(model.calls) == 2


def test_json_strings_preserve_escaped_quotes_braces_and_unicode_keys():
    memory = StructuredMemory()
    raw = '{"\\u03c0":"quote \\" and {braces}","emoji":"\\ud83d\\ude00"}'
    result, _ = update(memory, [raw])
    parsed = json.loads(result.memory)
    assert parsed == {"π": 'quote " and {braces}', "emoji": "😀"}
    assert result.memory == memory.render(raw)


@pytest.mark.parametrize("factory,raw", [
    (ProseMemory, "\ud800"),
])
def test_unpaired_unicode_in_prose_content_requests_repair(factory, raw):
    memory = factory()
    replacement = memory.empty()
    result, _ = update(memory, [raw, replacement])
    assert result.memory == replacement
    assert result.events == ("memory_rejected:invalid_unicode", "memory_repair_accepted")


def test_very_long_single_value_is_checked_as_complete_json():
    memory = StructuredMemory()
    raw = json.dumps({"note": "x" * 100_000})
    result, model = update(memory, [raw, "{}"])
    assert result.memory == "{}"
    assert result.events[0].startswith("memory_rejected:over_budget:")
    assert memory.render(raw) in model.counted


@pytest.mark.parametrize("factory", STRATEGIES)
def test_failed_repair_retains_exact_previous_valid_state_with_only_two_calls(factory):
    memory = factory()
    previous = state_with_note(memory, "Previously retained fact.")
    rejected = sized_candidate(memory, 257)
    result, model = update(memory, [rejected, rejected], previous=previous)
    assert result.memory == previous
    assert result.events[-1] == "memory_fallback:previous_valid_memory"
    assert len(model.calls) == 2


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_failed_malformed_initialization_falls_back_to_valid_empty_state(factory):
    memory = factory()
    result, model = update(memory, ["malformed", "still malformed"])
    assert result.memory == memory.empty()
    assert memory.render(result.memory) == memory.render(memory.empty())
    assert result.events[-1] == "memory_fallback:previous_valid_memory"
    assert len(model.calls) == 2


@pytest.mark.parametrize("factory", (StructuredMemory,))
def test_malformed_repair_retains_exact_nonempty_previous_state(factory):
    memory = factory()
    previous = state_with_note(memory, "Retained fact")
    result, model = update(memory, ["malformed", "still malformed"], previous=previous)
    assert result.memory == previous
    assert result.events == ("memory_rejected:malformed_json",
                             "memory_repair_rejected:malformed_json",
                             "memory_fallback:previous_valid_memory")
    assert len(model.calls) == 2


@pytest.mark.parametrize("factory", STRATEGIES)
def test_reused_strategy_starts_new_article_from_empty_state(factory):
    memory = factory()
    first, _ = update(memory, [state_with_note(memory, "ARTICLE_ONE_ONLY")])
    assert "ARTICLE_ONE_ONLY" in memory.render(first.memory)
    second, model = update(memory, [state_with_note(memory, "Second article")],
                           previous=memory.empty())
    assert "Second article" in memory.render(second.memory)
    assert "ARTICLE_ONE_ONLY" not in model.calls[0][0][1].content


@pytest.mark.parametrize("factory", STRATEGIES)
def test_strategy_keeps_no_factual_python_state(factory):
    memory = factory()
    state = state_with_note(memory)
    result, model = update(memory, [state])
    assert not hasattr(memory, "__dict__")
    with pytest.raises(AttributeError):
        memory.hidden_fact = "Must not persist"
    assert memory.render(result.memory) == factory().render(result.memory)
    # Only the rendered predecessor, never a hidden envelope, enters the writer.
    _, next_model = update(memory, [memory.empty()], previous=result.memory)
    assert next_model.calls[0][0][1].content == (
        f"Notebook allowance: {CONTEXT.memory_token_limit} Qwen tokens\n\n"
        f"Previous notebook:\n{memory.render(result.memory)}\n\n"
        f"New article chunk:\n{OBSERVATION}\n\nReturn the complete replacement notebook.")


def test_memory_and_repair_usage_are_visible_to_existing_logged_model():
    records = []
    model = ScriptedModel(["malformed", '{"note":"fixed"}'])
    logged = _LoggedModel(model, lambda event, **data: records.append({"event": event, **data}),
                          lambda: 0)
    memory = StructuredMemory()
    result = memory.update(memory.empty(), OBSERVATION, CONTEXT, logged)
    assert result.memory == '{"note":"fixed"}'
    assert logged.by_purpose["memory"]["calls"] == 1
    assert logged.by_purpose["memory_repair"]["calls"] == 1
    responses = [r for r in records if r["event"] == "model_response"]
    assert logged.input_tokens == sum(r["input_tokens"] for r in responses)
    assert logged.output_tokens == sum(r["output_tokens"] for r in responses)
    assert logged.elapsed_seconds == 0.5
    assert [r["purpose"] for r in records if r["event"] == "model_request"] == [
        "memory", "memory_repair"]


@pytest.mark.parametrize("factory", STRATEGIES)
def test_supplied_counter_controls_acceptance_rather_than_builtin_length(factory):
    memory = factory()
    candidate = sized_candidate(memory, 100)
    result, _ = update(memory, [candidate], counter=lambda text: len(text) * 2)
    assert result.memory == candidate
    result, _ = update(memory, [candidate, candidate], counter=lambda text: len(text) * 3)
    assert result.memory == memory.empty()
    assert result.events[0] == "memory_rejected:over_budget:300>256"


@pytest.mark.parametrize("factory", STRATEGIES)
def test_model_errors_propagate_instead_of_becoming_memory_fallbacks(factory):
    memory = factory()
    model = ScriptedModel([TimeoutError("backend timeout")])
    with pytest.raises(TimeoutError, match="backend timeout"):
        memory.update(memory.empty(), OBSERVATION, CONTEXT, model)
    assert len(model.calls) == 1


def test_counter_errors_propagate_even_during_candidate_validation():
    def counter(text):
        if text == NOTE:
            raise RuntimeError("tokenizer unavailable")
        return len(text)
    memory = ProseMemory()
    model = ScriptedModel([NOTE], counter)
    with pytest.raises(RuntimeError, match="tokenizer unavailable"):
        memory.update(memory.empty(), OBSERVATION, CONTEXT, model)
    assert len(model.calls) == 1


@pytest.mark.parametrize("count", [-1, True, 1.5])
def test_invalid_counter_results_are_contract_errors(count):
    with pytest.raises(ValueError, match="invalid token count"):
        update(ProseMemory(), [NOTE], counter=lambda _: count)


@pytest.mark.parametrize("factory", STRATEGIES)
def test_oversized_predecessor_is_a_contract_error_before_generation(factory):
    memory = factory()
    model = ScriptedModel([])
    with pytest.raises(ValueError, match="over_budget"):
        memory.update(sized_candidate(memory, 257), OBSERVATION, CONTEXT, model)
    assert not model.calls


def test_allowance_too_small_for_empty_representation_is_explicit():
    model = ScriptedModel([])
    memory = StructuredMemory()
    with pytest.raises(ValueError, match="over_budget"):
        memory.update(memory.empty(), OBSERVATION,
                      replace(CONTEXT, memory_token_limit=1), model)
    assert not model.calls


def test_invalid_predecessor_is_not_silently_replaced_with_empty_state():
    model = ScriptedModel([])
    with pytest.raises(ValueError, match="malformed_json"):
        StructuredMemory().update("invalid previous state", OBSERVATION, CONTEXT, model)
    assert not model.calls


def test_model_error_during_repair_propagates_instead_of_falling_back():
    memory = StructuredMemory()
    model = ScriptedModel(["malformed", TimeoutError("repair timeout")])
    with pytest.raises(TimeoutError, match="repair timeout"):
        memory.update(memory.empty(), OBSERVATION, CONTEXT, model)
    assert [purpose for _, purpose in model.calls] == ["memory", "memory_repair"]


@pytest.mark.parametrize("factory", (ProseMemory, StructuredMemory))
def test_deliberate_empty_write_can_delete_previous_facts(factory):
    memory = factory()
    result, model = update(memory, [memory.empty()], previous=state_with_note(memory))
    assert result.memory == memory.empty()
    assert result.events == ("memory_accepted",)
    assert len(model.calls) == 1
