"""Exact stored-text checks, including an opt-in pinned CPU tokenizer test."""
import hashlib
import os
from pathlib import Path

import pytest

from game_memory.notebook_check import check_notebook


@pytest.mark.parametrize("format,text,rendered", [
    ("prose", "  café 🙂 汉字\n\n- 17%\t", "  café 🙂 汉字\n\n- 17%\t"),
    ("json", ' { "z": [1, true, null], "a": "caf\\u00e9 🙂" }\n',
     '{"a":"café 🙂","z":[1,true,null]}'),
    ("prose", "", ""), ("json", "{}", "{}"),
])
def test_count_exact_reader_rendering_at_boundary(format, text, rendered):
    seen = []
    def count(value):
        seen.append(value)
        return len(value)
    limit = max(1, len(rendered))
    result = check_notebook(text, format=format, limit=limit, count_tokens=count)
    assert result.valid and result.state == rendered and seen == [rendered]
    assert result.stored_tokens == len(rendered)
    assert result.rendered_sha256 == hashlib.sha256(rendered.encode()).hexdigest()
    assert result.feedback()["remaining_tokens"] == limit - len(rendered)
    assert "state" not in result.feedback()
    if len(rendered) > 1:
        result = check_notebook(text, format=format, limit=len(rendered)-1, count_tokens=count)
        assert not result.valid and result.over_by == 1 and result.remaining_tokens == 0
        assert result.reason == f"over_budget:{len(rendered)}>{len(rendered)-1}"


@pytest.mark.parametrize("text,reason", [
    ('{"x":', "malformed_json"), ('[]', "json_object_required"),
    ('{"x":1,"x":2}', "duplicate_json_key"),
    ('{"x":{"a":1,"a":2}}', "duplicate_json_key"),
    ('{"x":NaN}', "nonfinite_json_number"), ('{"x":1e309}', "nonfinite_json_number"),
    ('{"x":1e-400}', "json_number_changed"),
    ('{"x":0.1234567890123456789}', "json_number_changed"),
    ('{"x":"\\ud800"}', "invalid_unicode"), (None, "memory_must_be_text"),
])
def test_syntax_failures_are_not_reported_as_size_measurements(text, reason):
    def must_not_count(_):
        pytest.fail("invalid JSON has no stored rendering to count")
    result = check_notebook(text, format="json", limit=2048, count_tokens=must_not_count)
    assert not result.valid and result.reason == reason
    assert result.state is result.stored_tokens is result.rendered_sha256 is None


@pytest.mark.parametrize("bad", [True, False, -1, 1.5, None, "3"])
def test_bad_counter_results_fail_visibly(bad):
    with pytest.raises(ValueError, match="invalid token count"):
        check_notebook("facts", format="prose", limit=2048, count_tokens=lambda _:bad)


def test_tokenizer_errors_propagate():
    def broken(_):
        raise RuntimeError("tokenizer unavailable")
    with pytest.raises(RuntimeError, match="tokenizer unavailable"):
        check_notebook("facts", format="prose", limit=2048, count_tokens=broken)


@pytest.mark.parametrize("limit", [True, 0, -1, 1.5, None])
def test_invalid_configuration_fails(limit):
    with pytest.raises(ValueError, match="positive integer"):
        check_notebook("facts", format="prose", limit=limit, count_tokens=len)


def test_unsupported_format_fails():
    with pytest.raises(ValueError, match="format"):
        check_notebook("facts", format="yaml", limit=2048, count_tokens=len)


def test_real_pinned_qwen_tokenizer_boundaries_and_rendering():
    path = os.environ.get("QASPER_TOKENIZER_PATH")
    if not path:
        pytest.skip("set QASPER_TOKENIZER_PATH for the pinned, local CPU tokenizer check")
    from transformers import AutoTokenizer
    from tokenizers import Tokenizer
    path = Path(path)
    assert hashlib.sha256((path/"tokenizer.json").read_bytes()).hexdigest() == (
        "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4")
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    independent = Tokenizer.from_file(str(path/"tokenizer.json"))
    count = lambda text:len(tok.encode(text, add_special_tokens=False))
    for format, text in (("prose", " Facts."*2048),
                         ("json", '{ "z": [1, true], "a": "café 🙂 汉字\\n17%" }')):
        rendered = text if format == "prose" else '{"a":"café 🙂 汉字\\n17%","z":[1,true]}'
        expected = len(independent.encode(rendered, add_special_tokens=False).ids)
        for limit in (expected-1, expected, expected+1):
            result = check_notebook(text, format=format, limit=limit, count_tokens=count)
            assert result.stored_tokens == expected and result.valid == (expected <= limit)
    # Known exact lengths, rather than character/token ratio approximations.
    for budget in (2048, 4096, 8192):
        text = " a"*budget
        assert count(text) == budget
        assert check_notebook(text, format="prose", limit=budget, count_tokens=count).valid
        result = check_notebook(text+" a", format="prose", limit=budget, count_tokens=count)
        assert not result.valid and result.stored_tokens == budget+1 and result.over_by == 1
