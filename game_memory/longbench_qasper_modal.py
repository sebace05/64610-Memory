"""Narrow Modal transport for the authorized, fixed A10 Qasper study.

Exclusive packets, reservations and outcomes are never replaced. No implicit
retries or replays. Only the explicitly requested command launches a worker.
"""
import argparse
import contextlib
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import traceback
import zipfile
import math

from . import evaluation_io as tr
from . import model_runtime as runtime

PARENT = "im-lpkpC3RDMdArh7s8umL14J"
SDK = os.environ.get("MODAL_SDK_SITE_PACKAGES", "")
TRANSPORT_VERSION = "longbench-qasper-a10-transport-v5"


def study_for(data):
    if data.get("version") == "longbench-qasper-release-checked-v4":
        from . import qasper_release_v4
        return qasper_release_v4
    if data.get("version") == "qasper-writer-replication-v1":
        from . import qasper_replication
        return qasper_replication
    if data.get("version") == "qasper-tool-pilot-v1":
        from . import qasper_tool_pilot
        return qasper_tool_pilot
    if data.get("version") == "qasper-v2-budget-pilot-v2":
        from . import qasper_budget_pilot
        return qasper_budget_pilot
    from . import longbench_qasper
    return longbench_qasper


def prepare(root, phase, data, *, resource_seconds=None):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    source = Path.cwd()
    files = [str(p) for p in sorted(Path("game_memory").glob("*.py"))]
    files += [str(p) for p in sorted(Path("tests").glob("test_*qasper*.py"))]
    files += ["requirements-model.txt", "README.md"]
    with zipfile.ZipFile(root/"source.zip", "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(source/name, name)
    tr.save(root/"data.json", data)
    manifest = dict(files={n:tr.sha(root/n) for n in ("source.zip", "data.json")},
                    source_files={n:tr.sha(source/n) for n in files})
    tr.save(root/"manifest.json", manifest)
    now = datetime.now(timezone.utc)
    sdk_path = SDK
    if os.environ.get("MODAL_TASK_ID"):
        import modal
        sdk_path = str(Path(modal.__file__).parent.parent)
    plan = dict(version=data["version"], transport_version=TRANSPORT_VERSION, phase=phase,
        run_id=data["version"]+"-"+phase+"-"+now.strftime("%Y%m%dT%H%M%SZ"),
        local_packet=str(root.resolve()), local_source=str(source),
        local_sdk_site_packages=sdk_path, parent_image=PARENT, gpu="A10", cloud=None, retries=0,
        startup_seconds=600, execution_seconds=600 if phase=="preflight" else 1200 if phase=="smoke" else 6480,
        reservation_seconds=0 if phase=="preflight" else 1920 if phase=="smoke" else 7200,
        manifest_sha256=tr.digest(manifest), prepared_utc=now.isoformat(),
        results_volume="memory-research-results", cache_volume="memory-research-cache",
        study_manifest_sha256=data.get("manifest_sha256"), resource_limits=data.get("resource_limits"),
        authorization=data.get("authorization", "No inference execution authorization supplied."))
    if resource_seconds is not None:
        if phase=="preflight" or not 1500 <= resource_seconds <= 7200:
            raise ValueError("invalid bounded GPU reservation")
        plan.update(reservation_seconds=resource_seconds, execution_seconds=resource_seconds-720)
    if data.get("version") in ("qasper-writer-replication-v1", "longbench-qasper-release-checked-v4"):
        plan["transport_version"] = "qasper-replication-transport-v2"
    if data.get("version") == "qasper-v2-budget-pilot-v2":
        plan["version"] = data["version"]
        plan["pilot_execution"] = data["pilot_execution"]
        plan["cloud"] = data["pilot_execution"].get("cloud")
        plan["execution_seconds"] = data["pilot_execution"]["execution_seconds"]
        plan["reservation_seconds"] = data["pilot_execution"]["reservation_seconds"]
    tr.save(root/"plan.json", plan)
    return plan


def verify(packet, source=None):
    packet = Path(packet)
    plan, manifest = tr.read(packet/"plan.json"), tr.read(packet/"manifest.json")
    if tr.digest(manifest) != plan["manifest_sha256"]:
        raise ValueError("manifest identity differs")
    if plan.get("version") not in ("longbench-qasper-memory-a10-v3", "qasper-v2-budget-pilot-v2", "qasper-tool-pilot-v1", "qasper-writer-replication-v1", "longbench-qasper-release-checked-v4"):
        raise ValueError("unsupported study")
    if any(plan[k]!=v for k,v in dict(gpu="A10",
            retries=0, parent_image=PARENT, startup_seconds=600).items()):
        raise ValueError("fixed transport settings differ")
    for name, sha in manifest["files"].items():
        if tr.sha(packet/name) != sha:
            raise ValueError("packet bytes differ: "+name)
    if plan["phase"] != "preflight":
        data = tr.read(packet/"data.json")
        study = study_for(data)
        (study.validate if hasattr(study, "validate") else study.validate_protocol)(data)
        if plan.get("version") != data["version"] or plan.get("pilot_execution") != data.get("pilot_execution"):
            raise ValueError("pilot execution authority differs")
        if (plan.get("study_manifest_sha256") != data.get("manifest_sha256")
                or plan.get("resource_limits") != data.get("resource_limits")
                or plan.get("authorization") != data.get("authorization")):
            raise ValueError("packet study/resource authority differs from its immutable payload")
    with zipfile.ZipFile(packet/"source.zip") as archive:
        if set(archive.namelist()) != set(manifest["source_files"]):
            raise ValueError("source inventory differs")
        import hashlib
        for name, sha in manifest["source_files"].items():
            if (Path(name).is_absolute() or ".." in Path(name).parts
                    or hashlib.sha256(archive.read(name)).hexdigest()!=sha):
                raise ValueError("unsafe/changed source")
            if source is not None and tr.sha(Path(source)/name)!=sha:
                raise ValueError("current source differs: "+name)
    return plan


def worker(invocation, results):
    packet = Path("/opt/qasper")
    plan = verify(packet)
    if invocation["plan_sha256"] != tr.digest(plan):
        raise ValueError("invocation differs")
    started = time.monotonic()
    output = Path("/results")/plan["run_id"]
    output.mkdir(exist_ok=False)
    outcome = dict(complete=False, exit_status=1, delegated_calls=0)
    original = None
    try:
        tr.save(output/"entry.json", dict(plan=plan, entered_utc=datetime.now(timezone.utc).isoformat(), task_id=os.environ.get("MODAL_TASK_ID"),
            region=os.environ.get("MODAL_REGION"), cloud_provider=os.environ.get("MODAL_CLOUD_PROVIDER")))
        results.commit()
        data = tr.read(packet/"data.json")
        study = study_for(data)
        if plan["phase"] == "preflight":
            from . import model_runtime as assets
            from . import transformers_model as tm
            os.environ.update(runtime.ENV)
            config = tm.TransformersConfig(revision=runtime.REVISION, device="cpu", dtype="float32")
            runtime_info = tm.runtime_metadata(config)
            if any(runtime_info[k]!=v for k,v in runtime.RUNTIME.items()):
                raise ValueError("pinned CPU tokenizer runtime differs")
            tr.save(output/"runtime.json", runtime_info)
            tokenizer = assets.cached_tokenizer(study.cached_model_path())
            release = output/"qasper.jsonl"
            with release.open("x") as f:
                f.write(data["release"])
            report = study.preflight(release, data["template"], tokenizer)
            tr.save(output/"preflight.json", report)
            if "development" in data:
                development = study.development_jobs(data["development"]["s02"],
                    data["development"]["training"], report, data["template"], tokenizer)
                tr.save(output/"development.json", development)
            outcome.update(complete=True, exit_status=0, total_chunks=report["total_chunks"],
                           maximum_calls=report["maximum_calls"],
                           longest_full_reader_prompt=report["longest_full_reader_prompt"])
        else:
            if data.get("version") in ("qasper-writer-replication-v1","longbench-qasper-release-checked-v4"):
                def deadline(job):
                    margin = 2700 if job["kind"] == "writer" else 90
                    return started + plan["execution_seconds"] - margin
            elif data.get("version") == "qasper-tool-pilot-v1":
                deadline = started + plan["execution_seconds"] - study.FINISH_MARGIN
            elif plan.get("pilot_execution", {}).get("unit_finish_margins"):
                margins = plan["pilot_execution"]["unit_finish_margins"]
                def deadline(job):
                    kind = "writer" if job["kind"] == "writer" else job.get("fit_purpose", "reader")
                    return started+plan["execution_seconds"]-margins[kind]
            else:
                deadline = started+(plan["execution_seconds"]-plan["pilot_execution"]["finish_margin_seconds"]
                    if "pilot_execution" in plan else min(5700, plan["execution_seconds"]-780))
            report = study.run_shard(data, output/"evaluation", commit=results.commit, deadline=deadline)
            outcome.update(report, evaluation_complete=report.get("evaluation_complete", report["complete"]), complete=True, exit_status=0)
    except BaseException as error:
        original = error
        outcome.update(error=repr(error), traceback=traceback.format_exc())
        status_path = output/"evaluation/status.json"
        if status_path.exists():
            outcome["evaluation_status"] = tr.read(status_path)
            outcome["delegated_calls"] = outcome["evaluation_status"]["delegated_calls"]
        raise
    finally:
        outcome["worker_seconds"] = time.monotonic()-started
        outcome["finished_utc"] = datetime.now(timezone.utc).isoformat()
        try:
            tr.save(output/"worker-outcome.json", outcome)
            results.commit()
        except BaseException as cleanup:
            if original is None:
                raise
            original.add_note(f"Persisting worker outcome also failed: {cleanup!r}")
    return outcome


def launch(packet, *, commit=lambda: None):
    packet = Path(packet)
    plan = verify(packet, Path.cwd())
    if plan["phase"] != "preflight":
        data = tr.read(packet/"data.json")
        study = study_for(data)
        (study.validate if hasattr(study, "validate") else study.validate_protocol)(data)
        if data.get("is_fake"):
            raise ValueError("fixture packages cannot launch real inference")
        if not data.get("authorization"):
            raise ValueError("new inference execution authorization required")
    if "pilot_execution" in plan:
        from .qasper_pilot_execution import verify_launch
        verify_launch(packet)
    # For GPU packets, the controller must first reserve against both ceilings.
    if plan["phase"] != "preflight" and not (packet/"budget-reservation.json").exists():
        raise ValueError("durable GPU reservation required")
    tr.save(packet/"submission-reservation.json", dict(plan_sha256=tr.digest(plan),
        launch_utc=datetime.now(timezone.utc).isoformat(), state="reserved; never resubmit"))
    commit()
    modal = runtime.sdk(plan)
    image = (modal.Image.from_id(PARENT).env({**runtime.ENV, "VIRTUAL_ENV":"/opt/memory/.venv",
        "PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
        .add_local_dir(packet, "/opt/qasper", copy=True))
    results = modal.Volume.from_name(plan["results_volume"], create_if_missing=False)
    cache = modal.Volume.from_name(plan["cache_volume"], create_if_missing=False)
    app = modal.App(plan["run_id"])
    @app.function(image=image, gpu=None if plan["phase"]=="preflight" else "A10", cloud=plan.get("cloud"), cpu=4,
        memory=32768, startup_timeout=600, timeout=plan["execution_seconds"], retries=0,
        min_containers=0, max_containers=1, max_inputs=1, scaledown_window=2,
        volumes={"/cache":cache.read_only(), "/results":results}, serialized=True, include_source=False)
    def execute(invocation):
        import sys
        import tempfile
        import zipfile
        from pathlib import Path
        sys.path.insert(0, "/opt/memory/.venv/lib/python3.12/site-packages")
        with tempfile.TemporaryDirectory(prefix="qasper-source-") as tmp:
            with zipfile.ZipFile("/opt/qasper/source.zip") as archive:
                archive.extractall(tmp)
            sys.path.insert(0, tmp)
            from game_memory import longbench_qasper_modal as runner
            runner.verify(Path("/opt/qasper"), Path(tmp))
            return runner.worker(invocation, results)
    with modal.enable_output(), app.run(detach=True):
        tr.save(packet/"app-reference.json", dict(app_id=app.app_id))
        tr.save(packet/"image-reference.json", dict(image_id=image.object_id))
        commit()
        call = execute.spawn(dict(plan_sha256=tr.digest(plan)))
        tr.save(packet/"call-reference.json", dict(call_id=call.object_id,
            function_id=execute.object_id, app_id=app.app_id))
        commit()


def collect(packet):
    packet = Path(packet)
    plan = verify(packet)
    attempt = Path(tempfile.mkdtemp(prefix="collection-", dir=packet))
    destination = attempt/"download"
    destination.mkdir()
    modal = runtime.sdk(plan)
    volume = modal.Volume.from_name(plan["results_volume"], create_if_missing=False)
    for entry in volume.iterdir(plan["run_id"], recursive=True):
        if entry.type.name != "FILE":
            continue
        relative = Path(entry.path).relative_to(plan["run_id"])
        if ".." in relative.parts:
            raise ValueError("unsafe download")
        target = destination/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as f:
            for block in volume.read_file(entry.path):
                f.write(block)
    tr.save(attempt/"receipt.json", dict(files={str(p.relative_to(destination)):tr.sha(p)
        for p in destination.rglob("*") if p.is_file()}))
    return destination


def reserve_budget(study_root, packet, *, development):
    """Fail closed on unknown allocations. Reconciliations require shutdown proof."""
    study_root, packet = Path(study_root), Path(packet)
    plan = tr.read(packet/"plan.json")
    limits = plan.get("resource_limits")
    if (not isinstance(limits, dict) or any(type(limits.get(key)) is not int or limits[key] <= 0
            for key in ("total_gpu_seconds", "development_gpu_seconds"))):
        raise ValueError("explicit authorized resource ceilings required")
    total, dev = 0, 0
    for reservation_path in study_root.glob("*/budget-reservation.json"):
        prior = reservation_path.parent
        reservation = tr.read(reservation_path)
        if reservation.get("study_manifest_sha256") != plan.get("study_manifest_sha256"):
            raise RuntimeError("GPU ledger belongs to a different study manifest")
        reconciled = prior/"budget-reconciled.json"
        if not reconciled.exists():
            raise RuntimeError("unreconciled/unknown GPU reservation: "+str(prior))
        record = tr.read(reconciled)
        if not list(prior.glob("shutdown-*/verified.json")):
            raise RuntimeError("prior App shutdown unverified")
        total += record["charged_seconds"]
        if reservation["development"]:
            dev += record["charged_seconds"]
    requested = plan["reservation_seconds"]
    if (total+requested > limits["total_gpu_seconds"]
            or development and dev+requested > limits["development_gpu_seconds"]):
        raise RuntimeError(f"GPU resource ceiling: used {total}s total/{dev}s development; requested {requested}s")
    tr.save(packet/"budget-reservation.json", dict(reserved_seconds=requested,
        used_total_seconds=total, used_development_seconds=dev, development=development,
        reserved_utc=datetime.now(timezone.utc).isoformat(), study_manifest_sha256=plan.get("study_manifest_sha256"),
        ceilings=dict(total_seconds=limits["total_gpu_seconds"], development_seconds=limits["development_gpu_seconds"])))


def reconcile_budget(packet, download):
    packet, download = Path(packet), Path(download)
    reservation = tr.read(packet/"budget-reservation.json")
    if not list(packet.glob("shutdown-*/verified.json")):
        raise RuntimeError("verify stopped App before releasing reservation")
    outcome = tr.read(download/"worker-outcome.json")
    start = datetime.fromisoformat(reservation["reserved_utc"])
    observed=[tr.read(p).get('observed_utc') for p in packet.glob('shutdown-*/verified.json')]
    observed=[datetime.fromisoformat(value) for value in observed if value]
    end=min(observed) if observed else datetime.now(timezone.utc)
    if tr.read(packet/"plan.json")["version"] in ("qasper-writer-replication-v1","longbench-qasper-release-checked-v4"):
        # A detached App can finish hours before a local controller reconnects.
        app_id = tr.read(packet/"app-reference.json")["app_id"]
        for proof_path in packet.glob("shutdown-*/verified.json"):
            proof = tr.read(proof_path)
            if (proof.get("app_id") == app_id and proof.get("state") == "stopped" and proof.get("tasks") == 0
                    and proof.get("service_stop_evidence") == "App.info(refresh=True).lifecycle.stopped_at"):
                stopped = datetime.fromisoformat(proof["service_stopped_utc"])
                if start <= stopped <= datetime.fromisoformat(proof["observed_utc"]):
                    end = min(end, stopped)
    elapsed = math.ceil((end-start).total_seconds())
    # Conservative upper bound includes image construction, queueing, startup,
    # inference, collection and cleanup. Never call an unknown allocation zero.
    charge = max(elapsed, math.ceil(outcome["worker_seconds"]))
    if charge > reservation["reserved_seconds"]:
        raise RuntimeError("allocation exceeded reservation; stop with preserved evidence")
    tr.save(packet/"budget-reconciled.json", dict(charged_seconds=charge,
        worker_seconds=outcome["worker_seconds"], development=reservation["development"],
        accounting="reservation-to-verified-shutdown wall time upper bound", outcome=outcome))
    return charge


def wait_collect_stop(packet, *, before_collect=lambda: None):
    """Observe one call; observer cancellation never cancels the GPU call."""
    packet = Path(packet)
    plan = tr.read(packet/"plan.json")
    modal = runtime.sdk(plan)
    reference = tr.read(packet/"call-reference.json")
    call = modal.FunctionCall.from_id(reference["call_id"])
    started = time.monotonic()
    error = None
    connection_errors = 0
    while True:
        try:
            outcome = call.get(timeout=45)
            tr.save(packet/"call-outcome.json", dict(result=outcome))
            break
        except TimeoutError:
            print(json.dumps(dict(phase=plan["phase"], elapsed_seconds=round(time.monotonic()-started),
                state="running; no resubmission")), flush=True)
            if time.monotonic()-started > plan["startup_seconds"]+plan["execution_seconds"]+30:
                error = RuntimeError("remote outcome unknown after hard limit")
                break
        except modal.exception.ConnectionError as exc:
            # A local loss of contact does not establish a remote failure.
            # Keep the saved call alive until its outcome or the hard boundary.
            # Never turn a transient DNS failure into an interrupted generation.
            folder = Path(tempfile.mkdtemp(prefix="connection-observation-", dir=packet))
            tr.save(folder/"error.json", dict(error=repr(exc), traceback=traceback.format_exc(),
                call_id=reference["call_id"], remote_outcome="unknown", inference_resubmitted=False,
                observed_utc=datetime.now(timezone.utc).isoformat()))
            connection_errors += 1
            print(json.dumps(dict(phase=plan["phase"], state="local connection error; retaining original remote call",
                connection_errors=connection_errors)), flush=True)
            if time.monotonic()-started > plan["startup_seconds"]+plan["execution_seconds"]+30:
                error = RuntimeError("remote outcome unknown at hard boundary after local connection errors")
                break
            time.sleep(2)
        except (KeyboardInterrupt, SystemExit) as exc:
            folder=Path(tempfile.mkdtemp(prefix='observer-interrupted-',dir=packet))
            tr.save(folder/'error.json',dict(error=repr(exc),traceback=traceback.format_exc(),
                call_id=reference['call_id'],remote_outcome='unknown',remote_call_retained=True,
                inference_resubmitted=False,observed_utc=datetime.now(timezone.utc).isoformat()))
            raise
        except Exception as exc:
            error = exc
            tr.save(packet/"call-error.json", dict(error=repr(exc), traceback=traceback.format_exc()))
            break
    # Stop/verify before collecting so a final worker receipt written during
    # shutdown is included. Preserve the original error if collection fails.
    try:
        shutdown_verified(packet)
        before_collect()
        download = collect(packet)
        if plan["phase"] != "preflight" and "pilot_execution" not in plan:
            reconcile_budget(packet, download)
    except BaseException as cleanup:
        if error is not None:
            error.add_note(f'Receipt collection/reconciliation also failed: {cleanup!r}')
            raise error from cleanup
        raise
    if error is not None:
        raise error
    return download


def shutdown_verified(packet):
    """SDK-only lifecycle and container proof, including inside Modal workers."""
    packet = Path(packet)
    plan=tr.read(packet/'plan.json')
    app_id=tr.read(packet/'app-reference.json')['app_id']
    modal=runtime.sdk(plan)
    app=modal.App.lookup(app_id)
    check=Path(tempfile.mkdtemp(prefix='shutdown-sdk-',dir=packet))
    app.stop()
    tr.save(check/'stop-acknowledged.json',dict(app_id=app_id,api='App.stop'))
    for attempt in range(30):
        info=app.info(refresh=True)
        state=getattr(info.lifecycle.state,'value',info.lifecycle.state)
        stats={}
        for name,identity in info.functions.items():
            current=modal.Function.from_id(identity).get_current_stats()
            stats[name]=dict(function_id=identity,num_total_runners=current.num_total_runners,
                num_running_inputs=current.num_running_inputs,backlog=current.backlog)
        snapshot=dict(app_id=info.app_id,state=state,functions=stats)
        tr.save(check/f'inventory-{attempt:02}.json',snapshot)
        if info.app_id==app_id and state=='stopped' and not info.servers and all(
                s['num_total_runners']==0 and s['num_running_inputs']==0 and s['backlog']==0 for s in stats.values()):
            tr.save(check/'verified.json',dict(app_id=app_id,state='stopped',tasks=0,
                observed_utc=datetime.now(timezone.utc).isoformat(),
                service_stopped_utc=info.lifecycle.stopped_at.isoformat(),
                service_stop_evidence='App.info(refresh=True).lifecycle.stopped_at',
                evidence='App.info(refresh=True) and Function.get_current_stats for every registered function'))
            return check
        time.sleep(2)
    raise RuntimeError('App zero-container shutdown still unverified; reservation retained')


def collect_namespace(plan, namespace, destination):
    """Read the study's durable unit tree, preserving exact receipts locally."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    volume = runtime.sdk(plan).Volume.from_name(plan["results_volume"], create_if_missing=False)
    for entry in volume.iterdir(namespace, recursive=True):
        if entry.type.name != "FILE":
            continue
        relative = Path(entry.path).relative_to(namespace)
        if ".." in relative.parts:
            raise ValueError("unsafe namespace collection")
        target = destination/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as f:
            for block in volume.read_file(entry.path):
                f.write(block)
    tr.save(destination/"collection-receipt.json", dict(namespace=namespace,
        files={str(p.relative_to(destination)):tr.sha(p) for p in destination.rglob("*") if p.is_file()}))
    return destination


def primary(study_root):
    """Run only the frozen primary workload, serially, under reconciled ceilings."""
    from . import longbench_qasper as study
    root = Path(study_root)
    frozen = root/"frozen"
    manifest, data = study.verify_package(frozen, source=Path.cwd())
    if data.get("is_fake"):
        raise ValueError("fixture packages cannot launch real inference")
    expected_hash = manifest["manifest_sha256"]
    if tr.digest({k:v for k,v in manifest.items() if k!="manifest_sha256"}) != expected_hash:
        raise ValueError("frozen manifest identity differs")
    for name, sha in manifest["source_files"].items():
        if tr.sha(name) != sha:
            raise ValueError("frozen source differs: "+name)
    for name, sha in manifest["files"].items():
        if tr.sha(frozen/name) != sha:
            raise ValueError("frozen payload differs: "+name)
    if not manifest["gates"]["passed"]:
        raise ValueError("preflight gates did not pass")
    data["manifest_sha256"] = expected_hash
    total_ceiling = manifest["resource_limits"]["total_gpu_seconds"]
    shard_index = 0
    last_plan = None
    while True:
        packet = root/f"primary-{shard_index:03}-a1"
        if packet.exists():
            raise RuntimeError("existing controller state; reconcile rather than restart or replay")
        charged = sum(tr.read(p)["charged_seconds"] for p in root.glob("*/budget-reconciled.json"))
        remaining = total_ceiling-charged
        if remaining < 1500:
            tr.save(root/f"resource-stop-{shard_index:03}.json", dict(charged_seconds=charged,
                remaining_seconds=remaining, reason="insufficient startup + safe atomic unit + cleanup capacity"))
            raise RuntimeError("resource ceiling prevents next bounded shard")
        download = None
        for attempt in range(1,4):
            for name, sha in manifest["source_files"].items():
                if tr.sha(name) != sha:
                    raise ValueError("frozen source changed before shard: "+name)
            packet = root/f"primary-{shard_index:03}-a{attempt}"
            plan = prepare(packet, f"primary-{shard_index:03}-a{attempt}", data,
                           resource_seconds=min(7200, remaining))
            last_plan = plan
            reserve_budget(root, packet, development=False)
            original = None
            try:
                with (packet/"controller.stdout").open("x") as out, (packet/"controller.stderr").open("x") as err:
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        launch(packet)
                        download = wait_collect_stop(packet)
                tr.save(packet/"controller-exit.json", dict(exit_status=0))
                break
            except BaseException as exc:
                original = exc
                tr.save(packet/"controller-exit.json", dict(exit_status=1, error=repr(exc), traceback=traceback.format_exc()))
                # wait_collect_stop handles known outcomes and explicit shutdown.
                # An interrupted observer/unknown submission must retain its child
                # and reservation; do not cancel or replay a potentially healthy call.
                collections = list(packet.glob("collection-*/download"))
                if len(collections)==1:
                    download = collections[0]
                # Only this specific, proved pre-weight hardware rejection can
                # receive another allocation. Started or unknown requests stop.
                runtime = download/"evaluation/runtime-cache.json" if download else None
                outcome = tr.read(download/"worker-outcome.json") if download and (download/"worker-outcome.json").exists() else {}
                wrong_gpu = (runtime is not None and runtime.exists()
                    and tr.read(runtime)["runtime"]["gpu"] != study.GPU
                    and outcome.get("delegated_calls") == 0
                    and not (download/"evaluation/model.json").exists()
                    and (packet/"budget-reconciled.json").exists())
                if not wrong_gpu or attempt==3:
                    raise
                tr.save(packet/"allocation-retry.json", dict(reason="proved wrong GPU before weights; zero delegated calls",
                    next_attempt=attempt+1, prior_outcome=outcome))
                charged = sum(tr.read(p)["charged_seconds"] for p in root.glob("*/budget-reconciled.json"))
                remaining = total_ceiling-charged
        outcome = tr.read(download/"worker-outcome.json")
        print(json.dumps(dict(shard=shard_index, completed_units=len(outcome["completed_units"]),
            reused_units=outcome["reused_units"], calls=outcome["delegated_calls"],
            evaluation_complete=outcome["evaluation_complete"])), flush=True)
        if outcome["evaluation_complete"]:
            break
        if not outcome["completed_units"]:
            raise RuntimeError("shard made no progress; stop rather than relaunch indefinitely")
        charged = sum(tr.read(p)["charged_seconds"] for p in root.glob("*/budget-reconciled.json"))
        writers_left = manifest["workload"]["writer_updates"]-outcome["covered_writer_updates"]
        readers_left = manifest["workload"]["reader_calls"]-outcome["covered_readers"]
        writer_rate = max(manifest["estimate"]["writer_seconds_per_update"],
            outcome["covered_writer_seconds"]/max(1,outcome["covered_writer_updates"]))
        reader_rate = max(manifest["estimate"]["reader_seconds_per_call"],
            outcome["covered_reader_seconds"]/max(1,outcome["covered_readers"]))
        remaining_generation = 1.25*(writers_left*writer_rate+readers_left*reader_rate)
        save_overhead = (writers_left+readers_left)*manifest["estimate"]["save_seconds_per_unit"]
        remaining_overhead = save_overhead+math.ceil((remaining_generation+save_overhead)/5700)*manifest["estimate"]["allocation_overhead_seconds"]
        projected = charged+remaining_generation+remaining_overhead
        tr.save(packet/"remaining-projection.json", dict(projected_total_seconds=projected,
            charged_seconds=charged, writers_left=writers_left, readers_left=readers_left,
            writer_seconds_per_update=writer_rate, reader_seconds_per_call=reader_rate,
            uncertainty_factor=1.25, remaining_overhead_seconds=remaining_overhead))
        if projected > total_ceiling:
            raise RuntimeError(f"updated resource projection exceeds ceiling by {math.ceil(projected-total_ceiling)} seconds")
        shard_index += 1
    collected = collect_namespace(last_plan, data["namespace"], root/"primary-collected")
    report = study.report(data, frozen/"qasper.jsonl", collected/"units", root/"report")
    usage = [tr.read(p) for p in root.glob("*/budget-reconciled.json")]
    tr.save(root/"primary-completion.json", dict(complete=True, manifest_sha256=expected_hash,
        report="report/audited-report.json", charged_seconds=sum(r["charged_seconds"] for r in usage),
        development_seconds=sum(r["charged_seconds"] for r in usage if r["development"]),
        all_owned_apps_verified_stopped=all(list(p.parent.glob("shutdown-*/verified.json")) for p in root.glob("*/budget-reservation.json")),
        primary_calls=report["calls"]))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("launch", "status", "collect", "shutdown", "primary"))
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    if args.action == "launch":
        launch(args.packet)
    elif args.action == "collect":
        print(collect(args.packet))
    elif args.action == "shutdown":
        shutdown_verified(args.packet)
    elif args.action == "primary":
        result = primary(args.packet)
        print(json.dumps(dict(metrics=result["metrics"], json_minus_prose_pp=result["json_minus_prose_pp"])))
    else:
        print(json.dumps(inspect_call(args.packet)))


def inspect_call(packet):
    packet = Path(packet)
    plan = tr.read(packet/'plan.json')
    modal = runtime.sdk(plan)
    reference = packet/'call-reference.json'
    if not reference.exists():
        raise RuntimeError('unknown submission acknowledgement; inspect saved App and run records; never resubmit')
    return modal.FunctionCall.from_id(tr.read(reference)['call_id']).get(timeout=0)


if __name__ == "__main__":
    main()
