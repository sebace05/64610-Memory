"""Synthetic token counters and receipts verify wiring, never Qwen or GPU capability."""
import copy
import json
import math
from pathlib import Path
import shutil

import pytest

from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport


class FixtureTokenizer:
    def encode(self, text, **kwargs):
        return [0] * math.ceil(len(text) / 8)

    def apply_chat_template(self, messages, **kwargs):
        return "\n".join(m["content"] for m in messages)


@pytest.fixture(scope="module")
def prepared(tmp_path_factory):
    path = tmp_path_factory.mktemp("synthetic-tokenizer-not-research") / "prepared"
    source = Path("data/longbench-qasper-memory-a10-v1")
    q.prepare(source/"qasper.jsonl", source/"upstream/dataset2prompt.json", path, FixtureTokenizer())
    return path


def test_preparation_uses_current_prompts_and_keeps_labels_out_of_questions(prepared):
    manifest, data = q.verify_package(prepared, source=Path.cwd())
    assert manifest["gates"]["passed"] is False
    assert manifest["settings"]["writer_prompt"] == q.checked_paper.WRITER_PROMPT_VERSION
    assert manifest["settings"]["writer_max_tool_calls"] == 3
    assert manifest["settings"]["reader_prompt"] == q.READER_VERSION
    assert len(data["questions"]) == 200 and len(data["contexts"]) == 148
    assert all(set(question) == {"id", "input", "context_key"} for question in data["questions"])
    assert all("answers" not in job and "gold" not in job for job in data["jobs"])
    for group in data["contexts"].values():
        assert "".join(group["chunks"]) == group["context"]
        assert all(len(FixtureTokenizer().encode(chunk)) <= q.CHUNK for chunk in group["chunks"])
    with pytest.raises(FileExistsError):
        q.prepare(prepared/"qasper.jsonl", prepared/"dataset2prompt.json", prepared, FixtureTokenizer())


@pytest.mark.parametrize("change", ["version", "settings", "namespace"])
def test_old_or_mismatched_protocol_fails_before_loader(prepared, tmp_path, change):
    _, data = q.verify_package(prepared)
    data = copy.deepcopy(data)
    if change == "version":
        data["version"] = "longbench-qasper-memory-a10-v1"
    elif change == "settings":
        data["settings"]["writer_prompt"] = "paper-memory-v1/writer-v1"
    else:
        data["namespace"] = "old-study/units"
    with pytest.raises(q.io.AuditError):
        q.run_shard(data, tmp_path/"run", loader=lambda _:pytest.fail("loader reached stale protocol"))
    assert not (tmp_path/"run").exists()


def test_missing_new_authority_fails_before_weights(prepared, tmp_path):
    _, data = q.verify_package(prepared)
    with pytest.raises(ValueError, match="authorization"):
        q.run_shard(data, tmp_path/"run")
    assert not (tmp_path/"run").exists()


def receipt_files(tmp_path):
    # These are software fixtures, not actual passed development gates or spending authority.
    values = dict(
        gates=dict(passed=True, settings_sha256=q.io.digest(q.settings()), fixture=True),
        estimate=dict(writer_seconds_per_update=10., reader_seconds_per_call=1.,
                      save_seconds_per_unit=1., allocation_overhead_seconds=100., projected_gpu_seconds=10000.),
        authority=dict(instruction="Synthetic fixture: no execution authorization", total_gpu_seconds=20000,
                       development_gpu_seconds=1000))
    paths = {}
    for name, value in values.items():
        paths[name] = tmp_path/(name+".json")
        paths[name].write_text(json.dumps(value))
    return paths


def test_freeze_preserves_payload_and_records_explicit_limits(prepared, tmp_path):
    paths = receipt_files(tmp_path)
    destination = tmp_path/"frozen"
    frozen = q.freeze(prepared, destination, paths["gates"], paths["estimate"], paths["authority"])
    manifest, data = q.verify_package(destination, source=Path.cwd())
    assert manifest == frozen
    assert data["resource_limits"] == dict(total_gpu_seconds=20000, development_gpu_seconds=1000)
    assert manifest["parent_manifest_sha256"] == q.io.read(prepared/"manifest.json")["manifest_sha256"]
    assert (destination/"qasper.jsonl").read_bytes() == (prepared/"qasper.jsonl").read_bytes()
    assert data["authorization"] == "Synthetic fixture: no execution authorization"
    assert data["is_fake"] is True
    with pytest.raises(ValueError, match="fixture packages"):
        q.run_shard(data, tmp_path/"forbidden-real-run")
    assert not (tmp_path/"forbidden-real-run").exists()


@pytest.mark.parametrize("failure", ["gates", "cost", "authority", "limits"])
def test_freeze_rejects_unreviewed_or_unfunded_packages_before_writing(prepared, tmp_path, failure):
    paths = receipt_files(tmp_path)
    name = "gates" if failure == "gates" else "estimate" if failure == "cost" else "authority"
    value = q.io.read(paths[name])
    if failure == "gates":
        value["settings_sha256"] = "stale"
    elif failure == "cost":
        value["projected_gpu_seconds"] = 999999
    elif failure == "authority":
        value["instruction"] = ""
    else:
        value["total_gpu_seconds"] = -1
    paths[name].write_text(json.dumps(value))
    with pytest.raises(ValueError):
        q.freeze(prepared, tmp_path/"frozen", paths["gates"], paths["estimate"], paths["authority"])
    assert not (tmp_path/"frozen").exists()


def test_resealed_old_prompt_settings_still_fail_current_protocol(prepared, tmp_path):
    destination = tmp_path/"copy"
    shutil.copytree(prepared, destination)
    manifest = q.io.read(destination/"manifest.json")
    manifest["settings"]["writer_prompt"] = "old"
    manifest.pop("manifest_sha256")
    manifest["manifest_sha256"] = q.io.digest(manifest)
    (destination/"manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(q.io.AuditError, match="settings"):
        q.verify_package(destination)


def test_resource_reservations_use_the_declared_ceiling_and_reject_other_ledgers(tmp_path):
    packet = tmp_path/"next"
    packet.mkdir()
    plan = dict(reservation_seconds=1500, study_manifest_sha256="current",
                resource_limits=dict(total_gpu_seconds=2000, development_gpu_seconds=500))
    q.io.save(packet/"plan.json", plan)
    with pytest.raises(RuntimeError, match="ceiling"):
        transport.reserve_budget(tmp_path, packet, development=True)
    transport.reserve_budget(tmp_path, packet, development=False)
    reservation = q.io.read(packet/"budget-reservation.json")
    assert reservation["ceilings"]["total_seconds"] == 2000
    other = tmp_path/"other"
    other.mkdir()
    q.io.save(other/"plan.json", dict(plan, study_manifest_sha256="different"))
    with pytest.raises(RuntimeError, match="different study"):
        transport.reserve_budget(tmp_path, other, development=False)


def test_modal_packets_pin_current_code_and_cannot_enlarge_authority(tmp_path):
    data = dict(version=q.VERSION, settings=q.settings(), namespace=q.VERSION+"/fixture",
                manifest_sha256="synthetic", authorization="Fixture: no real inference",
                resource_limits=dict(total_gpu_seconds=2000, development_gpu_seconds=500), is_fake=True)
    packet = tmp_path/"packet"
    transport.prepare(packet, "smoke", data)
    plan = transport.verify(packet, Path.cwd())
    files = q.io.read(packet/"manifest.json")["source_files"]
    assert "game_memory/evaluation_io.py" in files and "game_memory/model_runtime.py" in files
    assert not any("memory_probe" in name or "recovery" in name for name in files)
    with pytest.raises(ValueError, match="fixture packages"):
        transport.launch(packet)
    assert not (packet/"submission-reservation.json").exists()
    plan["resource_limits"]["total_gpu_seconds"] = 999999
    (packet/"plan.json").write_text(json.dumps(plan))
    with pytest.raises(ValueError, match="resource authority"):
        transport.verify(packet)
