"""Prepare, run, collect and audit one bounded, serial reader-budget evaluation."""
import argparse
from datetime import datetime, timezone
import math
from pathlib import Path
import shutil
import tempfile
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport
from game_memory import model_runtime as runtime
from game_memory import qasper_reader_budget as budget
from scripts import qasper_reader_smoke as smoke
from scripts import qasper_writer_reliability as previous

# Core computation runs in one single-use, serial A10 container.
STARTUP_SECONDS = 600
SHUTDOWN_SECONDS = 120
MAX_TIMEOUT = 86400


def same_file(path, value):
    if path.exists():
        if io.read(path) != value:
            raise io.AuditError(f"existing record differs: {path}")
    else:
        io.save(path, value)


def prepare(plan_dir):
    from scripts import qasper_reader_budget_plan as protocol
    plan = protocol.verify_plan(plan_dir)
    public = budget.public_inputs(plan, io.read(plan_dir / "papers.json"), io.read(plan_dir / "questions.json"),
                                  io.sha(plan_dir / "plan.json"), previous.token_counter())
    root = plan_dir.parent / "runner"
    (root / "packet").mkdir(parents=True, exist_ok=True)
    same_file(root / "packet/public.json", public)
    same_file(root / "preflight.json", budget.preflight(public, runtime.cached_tokenizer(previous.TOKENIZER)))
    return root


def checked_adapter(plan_dir, training_out):
    receipt = io.read(training_out / "verification.json")
    batch = plan_dir.parent / "training/batch/manifest.json"
    manifest = io.read(batch)
    plan = io.read(plan_dir / "plan.json")
    papers = io.read(plan_dir / "papers.json")
    questions = io.read(plan_dir / "questions.json")
    training = manifest["papers"]
    training_qids = {qid for p in training.values() for qid in p["qids"]}
    eval_qids = {r["id"] for rows in questions.values() for r in rows}
    if (set(training) != set(plan["training_papers"]) or set(training) & set(papers)
            or {p["source_sha256"] for p in training.values()} & {p["source_sha256"] for p in papers.values()}
            or training_qids & eval_qids):
        raise io.AuditError("training and evaluation cohorts overlap or the training fold differs")
    identity = io.sha(training_out / "adapter/adapter_model.safetensors")
    required = {"frozen_base", "reload_tokens", "reload_nll", "reload_frozen", "train_only", "fixed_schedule"}
    if (receipt["passed"] is not True or not required <= set(receipt["gates"])
            or not all(v is True for v in receipt["gates"].values()) or receipt["adapter_sha256"] != identity
            or receipt["adapter_config_sha256"] != io.sha(training_out / "adapter/adapter_config.json")
            or receipt["training_manifest_sha256"] != io.sha(batch)):
        raise io.AuditError("training and reload receipt does not certify this adapter and training batch")
    return identity


def freeze_runtime(plan_dir, training_out, maximum):
    from scripts import qasper_reader_budget_plan as protocol
    root = prepare(plan_dir)
    packet = root / "packet"
    if training_out.resolve() != (protocol.TRAIN_RUN / "raw").resolve():
        raise io.AuditError("verified training result directory required")
    adapter_sha = protocol.verify_training_result(plan_dir)
    training_allocation = io.read(protocol.TRAIN_RUN / "accounting.json")
    authority_path = plan_dir.parent / "authority.json"
    approved = io.read(authority_path)
    if (training_allocation["authority_sha256"] != io.sha(authority_path)
            or not 0 < training_allocation["allocation_seconds"] <= training_allocation["reserved_gpu_seconds"]
            or training_allocation["reserved_gpu_seconds"] != approved["training_gpu_seconds"]
            or training_allocation["allocation_seconds"] + maximum > approved["total_gpu_seconds"]):
        raise io.AuditError("training charge and requested evaluation exceed the shared grant")
    if type(maximum) is not int or not STARTUP_SECONDS + SHUTDOWN_SECONDS < maximum <= MAX_TIMEOUT:
        raise io.AuditError("approved phase allocation cannot cover bounded startup, execution and shutdown")
    requirements = ("requirements.txt", "requirements-model.txt", "requirements-reader-training.txt")
    files = {**{"source/game_memory/" + p.name: p for p in Path("game_memory").glob("*.py")},
             **{"requirements/" + name: Path(name) for name in requirements},
             **{"adapter/" + name: training_out / "adapter" / name
                for name in ("adapter_config.json", "adapter_model.safetensors")}}
    for name, src in files.items():
        dest = packet / name
        if not dest.exists():
            dest.parent.mkdir(exist_ok=True, parents=True)
            with dest.open("xb") as f, src.open("rb") as s:
                shutil.copyfileobj(s, f)
        if io.sha(dest) != io.sha(src):
            raise io.AuditError("runtime packet changed: " + name)
    inventory = smoke.inventory(packet)
    if set(inventory) != {"public.json", *files}:
        raise io.AuditError("unexpected file in evaluation packet")
    previous_plan = io.read(Path("artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/plan.json"))
    run = dict(version="qasper-reader-budget-v1", run_id="qasper-rb-" + io.sha(plan_dir / "plan.json")[:24],
               plan_sha256=io.sha(plan_dir / "plan.json"), adapter_sha256=adapter_sha,
               training_receipt_sha256=io.sha(training_out / "verification.json"), files=inventory,
               launcher_sha256=io.sha(__file__), approved_seconds=maximum,
               timeout=maximum-STARTUP_SECONDS-SHUTDOWN_SECONDS,
               authority_sha256=io.sha(authority_path), preflight_sha256=io.sha(root / "preflight.json"),
               training_accounting_sha256=io.sha(protocol.TRAIN_RUN / "accounting.json"),
               **{k: previous_plan[k] for k in ("region", "cache_volume", "results_volume", "local_sdk_site_packages")})
    same_file(root / "plan.json", run)
    return root, run


def launch(root, run, sdk):
    packet = root / "packet"
    results = sdk.Volume.from_name(run["results_volume"], create_if_missing=False)
    cache = sdk.Volume.from_name(run["cache_volume"], create_if_missing=False)
    image = (sdk.Image.from_id(transport.PARENT)
             .add_local_dir(packet / "requirements", "/opt/reader-deps", copy=True)
             .run_commands("/opt/memory/.venv/bin/python -m pip install --disable-pip-version-check -r /opt/reader-deps/requirements-reader-training.txt")
             .env({**runtime.ENV, "VIRTUAL_ENV": "/opt/memory/.venv",
                   "PATH": "/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
             .add_local_dir(packet, "/opt/evaluation", copy=True))
    app = sdk.App(run["run_id"])

    @app.function(image=image, gpu="A10", region=run["region"], memory=32768, cpu=4, retries=0,
                  max_containers=1, single_use_containers=True, serialized=True, include_source=False,
                  startup_timeout=STARTUP_SECONDS, timeout=run["timeout"],
                  volumes={"/cache": cache.read_only(), "/results": results})
    def worker(settings):
        from pathlib import Path
        import sys
        import time
        import traceback
        import zipfile
        sys.path[:0] = ["/opt/evaluation/source", "/opt/memory/.venv/lib/python3.12/site-packages"]
        from game_memory import qasper_reader_budget as worker_budget
        from game_memory import evaluation_io as worker_io
        start = time.monotonic()
        packet = Path("/opt/evaluation")
        ns = Path("/results") / settings["run_id"]
        out = ns / "raw"
        out.mkdir(parents=True, exist_ok=False)
        try:
            if any(worker_io.sha(packet / n) != h for n, h in settings["files"].items()):
                raise ValueError("remote packet digest mismatch")
            worker_budget.execute(worker_io.read(packet / "public.json"), out, packet / "adapter",
                                  settings["adapter_sha256"], results.commit,
                                  start + settings["timeout"] - 120)
        except BaseException:
            worker_io.save(out / "failure.json", dict(traceback=traceback.format_exc(),
                                                       worker_seconds=time.monotonic()-start))
            results.commit()
            raise
        worker_io.save(out / "outcome.json", dict(complete=True, worker_seconds=time.monotonic()-start))
        results.commit()
        archive = ns / "units.zip"
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for p in sorted(out.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(out))
        results.commit()
        return dict(sha256=worker_io.sha(archive), bytes=archive.stat().st_size)

    # Exclusive durable creation occurs before any remote activation. A missing call ID stays unknown.
    io.save(root / "reservation.json", dict(utc=datetime.now(timezone.utc).isoformat(),
            reserved_seconds=run["approved_seconds"], run_plan_sha256=io.sha(root / "plan.json")))
    with sdk.enable_output(), app.run(detach=True):
        io.save(root / "app-reference.json", dict(app_id=app.app_id))
        call = worker.spawn(run)
        io.save(root / "call.json", dict(call_id=call.object_id))


def collect(root, run, sdk):
    remote = io.read(root / "remote-archive.json")
    dest = root / "units.zip"
    if not dest.exists():
        volume = sdk.Volume.from_name(run["results_volume"], create_if_missing=False)
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            partial = Path(tmp) / "units.zip"
            with partial.open("xb") as f:
                for block in volume.read_file(run["run_id"] + "/units.zip"):
                    f.write(block)
            if partial.stat().st_size != remote["bytes"] or io.sha(partial) != remote["sha256"]:
                raise io.AuditError("downloaded archive differs")
            partial.rename(dest)
    if io.sha(dest) != remote["sha256"]:
        raise io.AuditError("local raw archive changed")
    with zipfile.ZipFile(dest) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(Path(n).is_absolute() or ".." in Path(n).parts for n in names):
            raise io.AuditError("duplicate or unsafe archive member")
        raw = root / "raw"
        if not raw.exists():
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                local = Path(tmp) / "raw"
                z.extractall(local)
                local.rename(raw)
        # Reuse a previous extraction only if every raw byte is identical.
        import hashlib
        if smoke.inventory(raw) != {name: hashlib.sha256(z.read(name)).hexdigest() for name in names}:
            raise io.AuditError("local raw files differ from the verified worker archive")


def accounting(root, run, *, failed=False):
    reservation = io.read(root / "reservation.json")
    app = io.read(root / "app-reference.json")["app_id"]
    if (reservation["run_plan_sha256"] != io.sha(root / "plan.json")
            or reservation["reserved_seconds"] != run["approved_seconds"]):
        raise io.AuditError("allocation reservation changed")
    proofs = [io.read(p) for p in root.glob("shutdown-*/verified.json")]
    stopped = [datetime.fromisoformat(p["service_stopped_utc"]) for p in proofs if
               p["app_id"] == app and p["state"] == "stopped" and p["tasks"] == 0]
    if not stopped:
        raise io.AuditError("missing shutdown proof")
    elapsed = (min(stopped)-datetime.fromisoformat(reservation["utc"])).total_seconds()
    if failed:
        failure = root / "partial/failure.json"
        worker_seconds = io.read(failure)["worker_seconds"] if failure.exists() else None
    else:
        outcome = io.read(root / "raw/outcome.json")
        if outcome["complete"] is not True:
            raise io.AuditError("incomplete worker outcome")
        worker_seconds = outcome["worker_seconds"]
    if elapsed < 0 or (worker_seconds is not None and not 0 <= worker_seconds < float("inf")):
        raise io.AuditError("invalid allocation timing")
    charge = math.ceil(max(elapsed, worker_seconds or 0))
    same_file(root / "accounting.json", dict(allocation_seconds=charge, reserved_gpu_seconds=run["approved_seconds"],
              worker_seconds=worker_seconds, complete=not failed, shutdown_verified=True))
    if charge > run["approved_seconds"]:
        raise io.AuditError("measured allocation exceeded the authorized cap")
    return io.read(root / "accounting.json")


def verify(plan_dir):
    from scripts import qasper_reader_budget_plan as protocol
    root = prepare(plan_dir)
    run = io.read(root / "plan.json")
    if (run["files"] != smoke.inventory(root / "packet") or io.sha(__file__) != run["launcher_sha256"]
            or io.sha(plan_dir / "plan.json") != run["plan_sha256"]
            or io.sha(root / "preflight.json") != run["preflight_sha256"]
            or io.sha(protocol.TRAIN_RUN / "accounting.json") != run["training_accounting_sha256"]
            or run["authority_sha256"] != io.sha(plan_dir.parent / "authority.json")
            or io.sha(root / "packet/adapter/adapter_model.safetensors") != run["adapter_sha256"]):
        raise io.AuditError("frozen evaluation runtime or plan differs")
    if not (root / "units.zip").is_file():
        raise io.AuditError("missing downloaded raw archive")
    collect(root, run, None)
    public = io.read(root / "packet/public.json")
    tokenizer = runtime.cached_tokenizer(previous.TOKENIZER)
    report = budget.audit(public, root / "raw/units", run["adapter_sha256"],
                          lambda text: len(tokenizer.encode(text, add_special_tokens=False)), tokenizer)
    same_file(root / "evaluation.json", dict(**report, **accounting(root, run),
                                              public_sha256=run["files"]["public.json"]))
    return root / "evaluation.json"


def run_evaluation(plan_dir, training_out):
    from scripts import qasper_reader_budget_plan as protocol
    maximum = protocol.authority(plan_dir, "evaluation")
    root, run = freeze_runtime(plan_dir, training_out, maximum)
    sdk = runtime.sdk(run)
    if not (root / "reservation.json").exists():
        launch(root, run, sdk)
    if not (root / "call.json").exists():
        raise io.AuditError("reservation exists with unknown submission; reconcile before any further launch")
    failure = None
    if not (root / "remote-archive.json").exists():
        call = sdk.FunctionCall.from_id(io.read(root / "call.json")["call_id"])
        try:
            receipt = call.get()
        except Exception as error:
            graph = call.get_call_graph()
            if not graph or graph[0].status.name not in {"FAILURE", "TERMINATED", "TIMEOUT"}:
                raise
            failure = error
            same_file(root / "terminal-failure.json", dict(status=graph[0].status.name))
        else:
            same_file(root / "remote-archive.json", receipt)
    if not any(root.glob("shutdown-*/verified.json")):
        transport.shutdown_verified(root)
    if failure is not None:
        try:
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                if not (root / "partial").exists():
                    partial = Path(tmp) / "partial"
                    transport.collect_namespace(run, run["run_id"] + "/raw", partial)
                    partial.rename(root / "partial")
        except Exception as exc:
            failure.add_note(f"partial receipt collection failed: {exc!r}")
        try:
            accounting(root, run, failed=True)
        except Exception as exc:
            failure.add_note(f"failed allocation reconciliation: {exc!r}")
        raise failure
    collect(root, run, sdk)
    return verify(plan_dir)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["prepare", "run", "verify"])
    p.add_argument("plan_dir", type=Path)
    p.add_argument("training_output", type=Path, nargs="?")
    args = p.parse_args()
    if (args.action == "run") != (args.training_output is not None):
        p.error("only run requires TRAINING_OUTPUT")
    result = (run_evaluation(args.plan_dir, args.training_output) if args.action == "run"
              else prepare(args.plan_dir) if args.action == "prepare" else verify(args.plan_dir))
    print(result)
