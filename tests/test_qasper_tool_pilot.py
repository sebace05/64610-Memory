"""Offline integration for the fixed same-article v3 pilot; no stock inference."""
from copy import deepcopy
import json

import pytest

from game_memory import qasper_tool_pilot as pilot
from game_memory import longbench_qasper_modal as transport
from game_memory import checked_paper_memory as writer
from game_memory.components import Generation
from test_qasper_budget_pilot import data_fixture


def fixture():
    original, _ = data_fixture()
    original["tokenizer_files"] = {"fixture": "not-real-assets"}
    data = pilot.build_data(original)
    data["manifest_sha256"] = "offline-fixture"
    return original, data


class Model:
    metadata = dict(is_fake=True)

    def __init__(self, *, malformed=False, fail_at=None):
        self.calls = []
        self.malformed, self.fail_at = malformed, fail_at

    def count_tokens(self, text):
        return len(text)

    def generate(self, messages, *, purpose):
        self.calls.append((messages, purpose))
        if len(self.calls) == self.fail_at:
            raise RuntimeError("underlying failed generation")
        text = "fact" if purpose == "reader" else ('{"fact":"source"}' if "JSON object" in messages[0].content else "source")
        if purpose != "reader" and not self.malformed:
            text = writer.CALL_PREFIX + text
        return Generation(text, 20, len(text), .01)


def test_same_sources_and_questions_only_two_new_2048_arms():
    original, data = fixture()
    assert data["questions"] == original["questions"]
    for key, group in data["contexts"].items():
        assert group["chunks"] == original["contexts"][key]["chunks"]
        assert group["context"] == original["contexts"][key]["context"]
    assert all(j["budget"] == 2048 and j.get("format", j.get("condition")) in ("prose", "json") for j in data["jobs"])
    assert pilot.LIMITS.writer_output_tokens == 10240 and pilot.LIMITS.context_tokens == 65536
    assert transport.study_for(data) is pilot
    changed = deepcopy(data)
    changed["settings"]["budgets"] = [4096]
    with pytest.raises(pilot.io.AuditError, match="settings"):
        pilot.validate(changed)
    changed = deepcopy(data)
    changed["questions"][0]["answers"] = ["gold"]
    with pytest.raises(pilot.io.AuditError, match="isolation"):
        pilot.validate(changed)


@pytest.mark.parametrize("malformed", [False, True])
def test_durable_execution_audit_and_zero_call_resume(tmp_path, malformed):
    _, data = fixture()
    model = Model(malformed=malformed)
    status = pilot.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:model)
    assert status["complete"]
    summaries, writes, responses = pilot.audit(data, tmp_path/"units", real=False, count=len)
    n = sum(j["kind"] == "writer" for j in data["jobs"])
    assert len(summaries) == n+32 and len(responses) == n*(3 if malformed else 1)+32
    assert all(("memory_fallback:previous_valid_memory" in w["update_events"]) == malformed for w in writes)
    for messages, purpose in model.calls:
        if purpose != "reader":
            assert data["settings"]["writer_prompt"] in messages[0].content
            assert "gold" not in str(messages)
    resumed = Model()
    status = pilot.run_shard(data, tmp_path/"resume", units_root=tmp_path/"units", loader=lambda _:resumed)
    assert status["reused_units"] == n+32 and not resumed.calls


def test_failed_request_remains_unknown_and_is_not_replayed(tmp_path):
    _, data = fixture()
    model = Model(fail_at=2)
    with pytest.raises(RuntimeError, match="underlying failed generation"):
        pilot.run_shard(data, tmp_path/"run", units_root=tmp_path/"units", loader=lambda _:model)
    assert not json.loads((tmp_path/"run/status.json").read_text())["complete"]
    resumed = Model()
    with pytest.raises((pilot.io.AuditError, FileNotFoundError)):
        pilot.run_shard(data, tmp_path/"resume", units_root=tmp_path/"units", loader=lambda _:resumed)
    assert not resumed.calls


def test_report_includes_full_chains_checks_and_fixed_question_denominators(tmp_path, monkeypatch):
    _, data = fixture()
    _, selection = data_fixture()
    units = tmp_path/"units"
    pilot.run_shard(data, tmp_path/"run", units_root=units, loader=lambda _:Model())
    audited = pilot.audit(data, units, real=False, count=len)
    package = tmp_path/"prepared"
    package.mkdir()
    pilot.io.save(package/"sample.json", selection)
    baseline = dict(summaries=audited[0], writes=audited[1])
    pilot.io.save(package/"baseline.json", baseline)
    monkeypatch.setattr(pilot, "verify", lambda _:({}, data))
    monkeypatch.setattr(pilot, "audit", lambda *args,**kwargs:audited)
    class Tokenizer:
        def encode(self, text, **kwargs): return list(text)
    monkeypatch.setattr(pilot.runtime, "cached_tokenizer", lambda _:Tokenizer())
    result = pilot.report(package, units, tmp_path/"report", "unused")
    assert len(result["chains"]) == 16 and len(result["questions"]) == 64
    assert all(row["final_tokens"] <= 2048 for row in result["chains"])
    for fmt in ("prose", "json"):
        assert result["formats"][fmt]["valid_protocol_calls"] == result["formats"][fmt]["updates"]
        assert result["formats"][fmt]["metrics"]["v3"] == result["formats"][fmt]["metrics"]["v2"]
    baseline["summaries"] = baseline["summaries"][:-1]
    (package/"baseline.json").write_text(json.dumps(baseline))
    with pytest.raises(pilot.io.AuditError, match="incomplete scored"):
        pilot.report(package, units, tmp_path/"bad-report", "unused")
