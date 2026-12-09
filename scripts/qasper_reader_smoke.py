"""Freeze, run, and verify one bounded QASPER reader LoRA wiring test."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper_modal as transport
from game_memory import model_runtime as runtime
from game_memory import qasper_reader_training as training
from scripts import qasper_reader_rows as data


def inventory(root):
    return {str(p.relative_to(root)): io.sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def verify_receipt(raw, remote):
    actual = inventory(raw)
    actual.pop("collection-receipt.json", None)
    if actual != remote or actual != io.read(raw / "collection-receipt.json")["files"]:
        raise io.AuditError("remote and local artifact digests differ")


def collect_verified(root, sdk, plan, remote):
    """Resume a download after interruption without sending another training job."""
    raw = root / "raw"
    raw.mkdir(exist_ok=True)
    ns = root.name + "/smoke"
    volume = sdk.Volume.from_name(plan["results_volume"], create_if_missing=False)
    for name, expected in remote.items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise io.AuditError("unsafe remote artifact path")
        dest = raw / path
        if dest.is_file():
            if io.sha(dest) != expected:
                raise io.AuditError("existing downloaded artifact differs: " + name)
            continue
        dest.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            partial = Path(tmp) / "download"
            with partial.open("xb") as f:
                for block in volume.read_file(ns + "/" + name):
                    f.write(block)
            if io.sha(partial) != expected:
                raise io.AuditError("incomplete artifact transfer: " + name)
            partial.rename(dest)
    if not (raw / "collection-receipt.json").exists():
        io.save(raw / "collection-receipt.json", dict(namespace=ns, files=remote))
    verify_receipt(raw, remote)


def prepare(root):
    data.export(verify=True)
    root.mkdir(parents=True, exist_ok=False)
    packet = root / "packet"
    shutil.copytree(data.BATCH, packet / "batch")
    shutil.copytree("game_memory", packet / "source/game_memory", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (packet / "requirements").mkdir()
    for name in ("requirements.txt", "requirements-model.txt", "requirements-reader-training.txt"):
        shutil.copyfile(name, packet / "requirements" / name)
    shutil.copyfile(data.sft.TEMPLATE_FILE, packet / "dataset2prompt.json")
    shutil.copyfile(__file__, root / "launcher.py")
    previous = io.read(data.run.PRIOR / "plan.json")
    io.save(root / "plan.json", dict(run_id=root.name, protocol=training.PROTOCOL, files=inventory(packet),
            launcher_sha256=io.sha(root / "launcher.py"), region="eu-west", gpu="A10", timeout=1800,
            **{k: previous[k] for k in ("local_sdk_site_packages", "cache_volume", "results_volume")}))


def launch(root, plan, sdk):
    packet = root / "packet"
    if inventory(packet) != plan["files"] or plan["protocol"] != training.PROTOCOL:
        raise io.AuditError("training packet differs")
    results = sdk.Volume.from_name(plan["results_volume"], create_if_missing=False)
    cache = sdk.Volume.from_name(plan["cache_volume"], create_if_missing=False)
    image = (sdk.Image.from_id(transport.PARENT)
             .add_local_dir(packet / "requirements", "/opt/reader-deps", copy=True)
             .run_commands("/opt/memory/.venv/bin/python -m pip install --disable-pip-version-check -r /opt/reader-deps/requirements-reader-training.txt")
             .env({**runtime.ENV, "VIRTUAL_ENV": "/opt/memory/.venv",
                   "PATH": "/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
             .add_local_dir(packet, "/opt/reader-packet", copy=True))
    app = sdk.App(root.name)

    @app.function(image=image, gpu=plan["gpu"], region=plan["region"], memory=32768, cpu=4,
                  volumes={"/cache": cache.read_only(), "/results": results}, startup_timeout=600,
                  timeout=plan["timeout"], retries=0, max_containers=1, single_use_containers=True,
                  serialized=True, include_source=False)
    def worker(name, expected_files):
        from pathlib import Path
        import sys
        import traceback
        sys.path[:0] = ["/opt/reader-packet/source", "/opt/memory/.venv/lib/python3.12/site-packages"]
        from game_memory import evaluation_io as worker_io
        from game_memory import qasper_reader_training as trainer
        packet_dir = Path("/opt/reader-packet")
        out = Path("/results") / name / "smoke"
        out.mkdir(parents=True, exist_ok=False)
        try:
            if any(worker_io.sha(packet_dir / p) != h for p, h in expected_files.items()):
                raise ValueError("uploaded training packet changed")
            trainer.execute(packet_dir, out, results.commit)
            return {str(p.relative_to(out)): worker_io.sha(p) for p in out.rglob("*") if p.is_file()}
        except Exception:
            worker_io.save(out / "failure.json", dict(traceback=traceback.format_exc()))
            raise
        finally:
            results.commit()

    io.save(root / "reservation.json", dict(utc=data.study.now(), gpu_limit=1, training_timeout=plan["timeout"],
                                            plan_sha256=io.sha(root / "plan.json")))
    with sdk.enable_output(), app.run(detach=True):
        io.save(root / "app-reference.json", dict(app_id=app.app_id))
        call = worker.spawn(root.name, plan["files"])
        io.save(root / "call.json", dict(call_id=call.object_id))


def verify(root):
    """Verify downloaded bytes, all predictions, and metrics independently of the GPU pass flag."""
    import math
    from safetensors import safe_open
    raw = root / "raw"
    plan = io.read(root / "plan.json")
    if (io.sha(root / "plan.json") != io.read(root / "reservation.json")["plan_sha256"]
            or inventory(root / "packet") != plan["files"] or io.sha(root / "launcher.py") != plan["launcher_sha256"]):
        raise io.AuditError("launch identity or training packet changed")
    verify_receipt(raw, io.read(root / "remote-hashes.json"))
    if not any(io.read(p)["tasks"] == 0 for p in root.glob("shutdown-*/verified.json")):
        raise io.AuditError("missing zero-runner receipt")
    rows = io._jsonl(root / "packet/batch/rows.jsonl")
    ids = {r["id"] for r in rows}
    stock, saved, loaded = (io.read(raw / name) for name in ("stock.json","before-reload.json","reloaded.json"))
    result = io.read(raw / "verification.json")
    if not ids or any(set(r) != ids for r in (stock, saved, loaded)):
        raise io.AuditError("prediction coverage differs")
    for row in rows:
        key = row["id"]
        for r in (stock[key], saved[key], loaded[key]):
            if (r["input_tokens"] != row["prompt_tokens"] or r["target_tokens"] != row["target_tokens"]
                    or r["target"] != row["target"] or r["split"] != row["split"] or not math.isfinite(r["nll"])
                    or len(r["ids"]) != r["output_tokens"] or r["exact"] != (r["text"].strip() == row["target"])):
                raise io.AuditError("prediction accounting or grading differs")
        if (saved[key]["ids"] != loaded[key]["ids"] or saved[key]["text"] != loaded[key]["text"]
                or abs(saved[key]["nll"] - loaded[key]["nll"]) > plan["protocol"]["reload_nll_tolerance"]):
            raise io.AuditError("round trip changed reader behavior")
    train_ids = {r["id"] for r in rows if r["split"] == "train"}
    epochs = [io.read(p)["steps"] for p in sorted(raw.glob("epoch-*.json"))]
    if not epochs or any(len(e) != len(train_ids) or {s["id"] for s in e} != train_ids for e in epochs):
        raise io.AuditError("actual optimizer examples differ from training fold")
    flat = [s for epoch in epochs for s in epoch]
    if (not all(math.isfinite(s["loss"]) and math.isfinite(s["gradient_norm"]) for s in flat)
            or not any(s["context_tokens"] == data.q.BUDGET and s["gradient_norm"] > 0 for s in flat)):
        raise io.AuditError("missing finite updates at the full notebook budget")
    state = io.read(raw / "training.json")
    if (len(flat) != state["steps"] or len(epochs) != state["epochs"] or state["frozen_before"] != state["frozen_after"]
            or result["reload_base_sha256"] != state["frozen_before"]):
        raise io.AuditError("optimizer or frozen weights disagree")
    for name, preds in (("stock", stock), ("reload", loaded)):
        for fold in ("train","validation"):
            actual = training.metrics({k:v for k,v in preds.items() if v["split"] == fold})
            if actual != result["metrics"][name][fold]:
                raise io.AuditError("published metrics differ from per-row predictions")
    if not training.learned({k: loaded[k] for k in train_ids}, result["metrics"]["stock"]["train"]["nll"]):
        raise io.AuditError("tiny-set learning gate failed")
    weights = raw / "adapter/adapter_model.safetensors"
    with safe_open(str(weights), framework="numpy") as tensors:
        if (not tensors.keys() or any(".lora_" not in k for k in tensors.keys())
                or not any(tensors.get_tensor(k).any() for k in tensors.keys() if ".lora_B." in k)):
            raise io.AuditError("trained LoRA tensors missing")
    if not result["passed"] or not all(result["gates"].values()) or io.sha(weights) != result["adapter_sha256"]:
        raise io.AuditError("incomplete reader verification")
    print("Verified", len(rows), "reload predictions,", len(flat), "updates, adapter", io.sha(weights))


def package(root):
    """Deliver standard PEFT files with the reviewed rows, blind worksheet and measured outcomes."""
    verify(root)
    data.export(verify=True, review_sheet=True)
    packet = root / "packet"
    if io.sha(packet / "batch/rows.jsonl") != io.sha(data.BATCH / "rows.jsonl"):
        raise io.AuditError("reviewed rows differ from rows actually trained")
    files = {"cohort/selection.json":data.SELECTION, "cohort/split.json":data.SPLIT,
             "review/cases.json":data.REVIEWS, "review/blind.jsonl":data.ROOT/"human-review/blind.jsonl",
             "review/key.jsonl":data.ROOT/"human-review/key.jsonl", "run/plan.json":root/"plan.json",
             "run/remote-hashes.json":root/"remote-hashes.json"}
    for p in sorted((packet/"batch").iterdir()):
        files["batch/" + p.name] = p
    for p in sorted((root/"raw").rglob("*")):
        if p.is_file():
            name = p.relative_to(root/"raw").as_posix()
            files[name if name.startswith("adapter/") else "run/"+name] = p
    checks = {name: io.sha(p) for name, p in files.items()}
    dest = root.parent / (root.name + ".zip")
    if not dest.exists():
        with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            candidate = Path(tmp) / "bundle.zip"
            with zipfile.ZipFile(candidate, "x", compression=zipfile.ZIP_DEFLATED) as z:
                for name, p in files.items():
                    z.write(p, name)
                z.writestr("SHA256SUMS.json", json.dumps(checks, indent=2, sort_keys=True))
            candidate.rename(dest)
    import hashlib
    with zipfile.ZipFile(dest) as z:
        if (sorted(z.namelist()) != sorted([*checks, "SHA256SUMS.json"])
                or json.loads(z.read("SHA256SUMS.json")) != checks
                or any(hashlib.sha256(z.read(name)).hexdigest() != h for name, h in checks.items())):
            raise io.AuditError("portable bundle differs from verified local files")
    print(dest, io.sha(dest))


def run_smoke(root):
    plan = io.read(root / "plan.json")
    sdk = runtime.sdk(plan)
    if not (root / "reservation.json").exists():
        launch(root, plan, sdk)
    call = sdk.FunctionCall.from_id(io.read(root / "call.json")["call_id"])
    failure = None
    if not (root / "remote-hashes.json").exists():
        try:
            receipt = call.get()
        except Exception as exc:
            graph = call.get_call_graph()
            if not graph or graph[0].status.name not in {"FAILURE","TERMINATED","TIMEOUT"}:
                raise
            failure = exc
        else:
            io.save(root / "remote-hashes.json", receipt)
    if not any(root.glob("shutdown-*/verified.json")):
        transport.shutdown_verified(root)
    if failure is not None:
        if not (root / "raw/collection-receipt.json").exists():
            transport.collect_namespace(plan, root.name + "/smoke", root / "raw")
        raise failure
    collect_verified(root, sdk, plan, io.read(root / "remote-hashes.json"))
    verify(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run", "verify", "package"])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    {"prepare": prepare, "run": run_smoke, "verify": verify, "package": package}[args.action](args.root)
