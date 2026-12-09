from dataclasses import asdict
import json
from pathlib import Path
import shutil
import zipfile

import pytest

from scripts import qasper_reader_budget_training as pilot


def test_repeated_scrolls_answer_requires_same_development_body(tmp_path):
    archive = tmp_path / "data.zip"
    roster = {"p": {"qids": ["q"]}}
    def write_archive(bodies):
        with zipfile.ZipFile(archive, "w") as z:
            data = "".join(json.dumps(dict(id="q", input="question\n\n" + b)) + "\n" for b in bodies)
            z.writestr("qasper/train.jsonl", data)
            z.writestr("qasper/validation.jsonl", "")
    write_archive(["same paper", "SAME PAPER"])
    reserved = dict(archive_sha256=pilot.io.sha(archive), papers={})
    body = pilot.check_development_bodies(roster, reserved, archive)["p"]
    with pytest.raises(pilot.io.AuditError, match="reserved"):
        pilot.check_development_bodies(roster, {**reserved, "papers": {body: []}}, archive)
    write_archive(["same paper", "different paper"])
    with pytest.raises(pilot.io.AuditError, match="does not reconcile"):
        pilot.check_development_bodies(roster, dict(archive_sha256=pilot.io.sha(archive), papers={}), archive)


def test_smoke_and_budget_use_only_development_members(tmp_path, monkeypatch):
    archive = tmp_path / "qasper.zip"
    question = json.dumps(dict(id="q", input="question\n\nSame paper."))
    with zipfile.ZipFile(archive, "x") as z:
        z.writestr("qasper/train.jsonl", question)
        z.writestr("qasper/validation.jsonl", question)
        z.writestr("qasper/test.jsonl", "sealed")
    opened = []
    original_open = zipfile.ZipFile.open

    def development_only(z, member, *args, **kwargs):
        assert member in {"qasper/train.jsonl", "qasper/validation.jsonl"}
        opened.append(member)
        return original_open(z, member, *args, **kwargs)

    monkeypatch.setattr(zipfile.ZipFile, "open", development_only)
    roster = {"p": {"qids": ["q"]}}
    reserved = dict(archive_sha256=pilot.io.sha(archive), papers={})
    assert pilot.check_development_bodies(roster, reserved, archive) == {"p":pilot.q.text_sha("same paper")}
    with pytest.raises(pilot.io.AuditError, match="duplicate question"):
        pilot.smoke.check_reserved_bodies(roster, reserved, archive)
    assert opened == ["qasper/train.jsonl", "qasper/validation.jsonl"] * 2
    for check in (pilot.check_development_bodies, pilot.smoke.check_reserved_bodies):
        with pytest.raises(pilot.io.AuditError, match="SCROLLS archive"):
            check(roster, {**reserved, "archive_sha256":"wrong"}, archive)
    assert len(opened) == 4


def test_fixed_training_collection_checks_actual_reload_and_adapter(tmp_path):
    io, qt = pilot.io, pilot.q
    packet, out = tmp_path / "packet", tmp_path / "raw"
    (packet / "batch").mkdir(parents=True)
    (out / "adapter").mkdir(parents=True)
    shutil.copyfile(pilot.sft.TEMPLATE_FILE, packet / "dataset2prompt.json")
    template = qt.reader_template(packet / "dataset2prompt.json")
    row = dict(id="r", question="What?", context="Fact.", context_sha256=qt.text_sha("Fact."),
               split="train", prompt_tokens=23)
    (packet / "batch/rows.jsonl").write_text(json.dumps(row) + "\n")
    manifest = dict(protocol=pilot.training.FIXED_PROTOCOL, planned_generation_calls=3, planned_optimizer_steps=2,
                    rows_sha256=io.sha(packet / "batch/rows.jsonl"))
    io.save(packet / "batch/manifest.json", manifest)
    for stage, name in (("stock", "stock"), ("trained", "before-reload"), ("reloaded", "reloaded")):
        events = out / "calls" / stage
        events.mkdir(parents=True)
        key = qt.text_sha("r")
        messages = qt.reader_messages(template, row["context"], row["question"])
        io.save(events / (key + "-request.json"),
                dict(id="r", purpose="reader", messages=list(map(asdict, messages)), context_sha256=row["context_sha256"]))
        generation = dict(input_tokens=23, text="Fact")
        io.save(events / (key + "-response.json"), dict(id="r", ids=[84], output=generation))
        io.save(out / (name + ".json"), {"r": dict(**generation, nll=0.5, ids=[84])})
    for i in (1, 2):
        io.save(out / f"epoch-{i:02}.json", {"steps": [dict(id="r", loss=0.4, gradient_norm=0.35)]})
    io.save(out / "initial.json", dict(frozen_base_sha256="f"))
    io.save(out / "training.json", dict(frozen_before="f", frozen_after="f"))
    (out / "adapter/adapter_model.safetensors").write_bytes(b"test weights")
    io.save(out / "adapter/adapter_config.json", {})
    required = {"fixed_schedule", "reload_tokens", "reload_nll", "reload_frozen", "train_only", "frozen_base"}
    io.save(out / "verification.json", dict(passed=True, gates=dict.fromkeys(required, True),
            frozen_before="f", frozen_after="f", reload_base_sha256="f", token_mismatches=[],
            epochs=2, steps=2, reload_max_nll_drift=0.0,
            training_manifest_sha256=io.sha(packet / "batch/manifest.json"),
            adapter_sha256=io.sha(out / "adapter/adapter_model.safetensors"),
            adapter_config_sha256=io.sha(out / "adapter/adapter_config.json")))
    assert pilot.verify_result(packet, out)["passed"]
    (out / "adapter/adapter_model.safetensors").write_bytes(b"replaced")
    with pytest.raises(io.AuditError, match="adapter"):
        pilot.verify_result(packet, out)
