"""Freeze the reader-budget experiment and check its split, checkout and execution authority."""
import argparse
from collections import Counter
from dataclasses import asdict
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime

from game_memory import checked_paper_memory as checked, evaluation_io as io, longbench_qasper as q
from game_memory import model_runtime as runtime, qasper_pilot_sample as sample, qasper_reader_sft as sft
from scripts import qasper_all_questions as prior, qasper_fresh_confirmation as fresh
from scripts import qasper_notebook_diagnosis as diagnosis, qasper_reader_rows as reader_rows
from scripts import qasper_reader_smoke as smoke, qasper_source_copy_experiment as copy_study
from scripts import qasper_writer_preference_prepare as previous, qasper_writer_reliability as study


ROOT = Path("artifacts/qasper-reader-budget-v1")
PLAN = ROOT / "plan"
TRAIN = ROOT / "training"
TRAIN_RUN = ROOT / "qasper-reader-budget-v1-training-r01"
BUDGETS = [2048, 4096, 8192]
VERSION = "qasper-reader-budget-v1"
PHASE_SECONDS = {"training": 1800, "evaluation": 84600}
BASELINE_PACKET = "a9ca51177ef866b76aeb57bff07299a687df06b223d75ab3b9a0c7a6941b17fb"


def checkout_drift():
    start = io.read(ROOT / "starting-checkout.json")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    status = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"])
    current = {s[3:]: s[:2] for s in status.decode().split("\0") if s}
    previous_status = {s[3:]: s[:2] for s in start["status"]}
    owned = set(start["owned"])
    drift = [p for p in sorted(set(current) | set(previous_status)) if p not in owned and
             (current.get(p) != previous_status.get(p) or not Path(p).is_file()
              or io.sha(p) != start["dirty_sha256"].get(p))]
    if head != start["head"]:
        drift.append("HEAD")
    stats = {str(p): [p.stat().st_size, p.stat().st_mtime_ns] for p in Path("artifacts").rglob("*")
             if ROOT not in p.parents and p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}
    old = start["existing_artifact_stats"]
    reviewed = io.read(ROOT / "artifact-stat-review.json")["files"]
    for p in sorted(set(stats) | set(old)):
        if stats.get(p) == old.get(p):
            continue
        if p in reviewed and stats.get(p) == reviewed[p]["observed"] and io.sha(p) == reviewed[p]["observed_sha256"]:
            continue
        drift.append(p)
    if drift:
        raise io.AuditError("Checkout changes outside declared ownership require review: " + repr(drift[:50]))


def assert_disjoint(training, papers, questions, evaluation_bodies=None):
    train_sources = {r["source_sha256"] for r in training.values()}
    train_questions = {qid for r in training.values() for qid in r["qids"]}
    sources = [r["source_sha256"] for r in papers.values()]
    qids = [r["id"] for records in questions.values() for r in records]
    if (not training or not papers or set(papers) != set(questions) or set(training) & set(papers)
            or train_sources.intersection(sources) or train_questions.intersection(qids)
            or len(sources) != len(set(sources)) or len(qids) != len(set(qids))):
        raise io.AuditError("paper, source or question overlap or incomplete split")
    if evaluation_bodies is not None and (set(evaluation_bodies) != set(papers)
            or len(set(evaluation_bodies.values())) != len(papers)
            or {r["scrolls_body_sha256"] for r in training.values()}.intersection(evaluation_bodies.values())):
        raise io.AuditError("normalized SCROLLS paper identity overlaps or is missing")


def prepare_cohort():
    dest = ROOT / "cohort"
    if dest.exists():
        raise FileExistsError(dest)
    history = previous.PREPARATION
    if io.sha(history / "manifest.json") != BASELINE_PACKET:
        raise io.AuditError("earlier writer pilot inventory differs")
    origin = io.read(history / "manifest.json")
    if any(io.sha(history / n) != h for n, h in origin["files"].items()):
        raise io.AuditError("earlier writer pilot inputs changed")
    if any(io.sha(p) != h for p, h in origin["historical_inputs"].items()):
        raise io.AuditError("historical cohort exclusions changed")
    if any(io.sha(study.TOKENIZER / n) != h for n, h in sft.TOKENIZER_HASHES.items()):
        raise io.AuditError("unexpected tokenizer")
    excluded = set(io.read(history / "writer-inputs.json")) | set(origin["additional_identity_exclusions"])
    for path in (fresh.F, copy_study.SELECTION, reader_rows.SELECTION):
        excluded.update(io.read(path)["papers"])
    reserved = io.read(reader_rows.RESERVED)
    if io.sha(reader_rows.RESERVED) != previous.RESERVED_SHA256:
        raise io.AuditError("protected ID inventory changed")
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp) / "cohort"
        stage.mkdir()
        fresh.select(stage / "selection.json", additional_papers=sorted(excluded), per_stratum=16,
                     order_prefix=VERSION)
        selected = io.read(stage / "selection.json")["papers"]
        reader_rows.check_reserved_bodies(selected, reserved, reader_rows.SCROLLS)
        native = sample.load_training(prior.TRAINING)
        protected = {qid for ids in reserved["papers"].values() for qid in ids}
        prior_pool = io.read(study.STUDY / "private-sample.json")
        excluded.update(set(prior_pool["eligible_pool"]) | set(prior_pool["overlap_checks"]["excluded_ids"])
                        | set(sample.EXCLUDED))
        protected.update(r["question_id"] for pid in excluded if pid in native for r in native[pid]["qas"])
        if set(selected) & excluded:
            raise io.AuditError("previously exposed paper")
        papers, qids = previous.branch_inputs(native, selected, protected, study.token_counter())
        questions = {}
        for pid, ordered in qids.items():
            by_id = {r["question_id"]: r for r in native[pid]["qas"]}
            questions[pid] = [dict(id=i, question=by_id[i]["question"], aliases=diagnosis.reference_answers(by_id[i])[0])
                              for i in ordered]
        io.save(stage / "papers.json", papers)
        io.save(stage / "questions.json", questions)
        stage.rename(dest)


def source_inventory():
    paths = sorted({*Path("game_memory").glob("*.py"), *Path("scripts").glob("*.py"),
                    *Path(".").glob("requirements*.txt")})
    return {str(p): io.sha(p) for p in paths}


def freeze():
    if PLAN.exists():
        raise FileExistsError(PLAN)
    checkout_drift()
    train_manifest = io.read(TRAIN / "batch/manifest.json")
    training = train_manifest["papers"]
    cohort = ROOT / "cohort"
    papers = io.read(cohort / "papers.json")
    questions = io.read(cohort / "questions.json")
    from scripts.qasper_reader_budget_training import check_development_bodies
    body_ids = check_development_bodies({p:dict(qids=[r["id"] for r in qs]) for p,qs in questions.items()},
                                        io.read(reader_rows.RESERVED),reader_rows.SCROLLS)
    assert_disjoint(training, papers, questions, body_ids)
    power_file = ROOT / "analysis/historical-power.json"
    power = io.read(power_file)
    if len(papers) != power["proposed_papers"] or Counter(r["stratum"] for r in papers.values()) != {
            f"{lo}-{hi}": 16 for lo, hi, _ in sample.STRATA}:
        raise io.AuditError("paper count or strata differ from power plan")
    all_q = sum(map(len, questions.values()))
    weights = [len(qs) for qs in questions.values()]
    effective_n = all_q ** 2 / sum(w*w for w in weights)
    diagnostic = []
    for lo, hi, _ in sample.STRATA:
        members = (pid for pid, r in papers.items() if r["stratum"] == f"{lo}-{hi}")
        diagnostic.extend(sorted(members, key=lambda p:q.text_sha(VERSION + "/diagnostic/" + p))[:2])
    chunks = sum(len(p["chunks"]) for p in papers.values())
    updates = len(BUDGETS)*2*chunks
    eval_qa = len(BUDGETS)*3*2*all_q
    accounting_file = Path("artifacts/qasper-source-copy-v1/audits/qasper-sourcecopy-v4-r01.json")
    accounting = io.read(accounting_file)["units"]
    release_file = Path("artifacts/qasper-release-v4/attempt-20261201T2110Z/report/secondary-metrics.json")
    release_calls = io.read(release_file)["generation_by_arm"]
    # 447 source chunks across 148 release articles, written in both formats.
    attempts_per_update = sum(release_calls[k+"/writer"]["calls"] for k in ("prose","json")) / 894
    nominal = train_manifest["planned_generation_calls"] + updates + eval_qa
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp) / "plan"
        stage.mkdir()
        for name in ("papers.json", "questions.json"):
            shutil.copyfile(cohort / name, stage / name)
        template = q.reader_template(sft.TEMPLATE_FILE)
        sources = source_inventory()
        with zipfile.ZipFile(stage/"source.zip","x",zipfile.ZIP_DEFLATED) as z:
            for name in sources:
                z.write(name)
        io.save(stage / "plan.json", dict(version=VERSION, model=runtime.MODEL_ID, model_revision=runtime.REVISION,
            gpu=q.GPU, dtype="float16", seed=0, do_sample=False, num_beams=1, region="eu-west",
            parent_image=smoke.transport.PARENT,
            reader=q.READER_VERSION, reader_template=template, writer=checked.AUTO_PROMPT_VERSION,
            writer_checker="check-notebook-v1", writer_attempts=3, chunk_tokens=q.CHUNK,
            writer_cap=10240, reader_cap=128, context_tokens=65536, budgets=BUDGETS,
            template_sha256=q.CONFIG_SHA, tokenizer_sha256=sft.TOKENIZER_HASHES,
            prompt_examples_sha256={f"{fmt}-{b}":io.digest([asdict(m) for m in
                checked.AUTO_WRITERS[fmt]()._messages("{previous}", "{chunk}", b)])
                for fmt in ("prose","json") for b in BUDGETS},
            primary="tuned (prose - JSON) at 8192 minus (prose - JSON) at 2048, question-average alias-max token F1 points",
            bootstrap=dict(unit="paper", strata="source length", paired=True, resamples=10000, seed=0),
            diagnostic_rule="Two papers per stratum, one question per paper by prespecified salted SHA-256; mask arm, budget and answer before rating every state.",
            power_source_sha256=io.sha(power_file), meaningful_f1_points=power["threshold_pp"],
            effective_papers_equal_variance_sensitivity=effective_n,
            approximate_mde_weighted_sensitivity_pp=power["approximate_mde_at_48_pp"]*math.sqrt(48/effective_n),
            evaluation_papers=sorted(papers), training_papers=sorted(training), training_protocol=train_manifest["protocol"],
            evaluation_body_sha256=body_ids,
            training_manifest_sha256=io.sha(TRAIN / "batch/manifest.json"), training_files=smoke.inventory(TRAIN),
            diagnostic_papers=diagnostic, diagnostic_qids={pid:[min(questions[pid],key=lambda r:q.text_sha(
                VERSION+"/diagnostic-question/"+r["id"]))["id"]] for pid in diagnostic},
            source_longer_than_budget={str(b):sum(p["source_tokens"]>b for p in papers.values()) for b in BUDGETS},
            files={n:io.sha(stage/n) for n in ("papers.json","questions.json","source.zip")}, source_files=sources,
            checkout_review_sha256=io.sha(ROOT/"artifact-stat-review.json"),
            total_gpu_seconds=sum(PHASE_SECONDS.values()), training_gpu_seconds=PHASE_SECONDS["training"],
            evaluation_gpu_seconds=PHASE_SECONDS["evaluation"], aggregate_authorized_seconds_at_freeze=0,
            counts=dict(papers=len(papers), questions=all_q, source_chunks=chunks, writer_updates=updates,
                        writer_call_ceiling=3*updates, reader_answers=eval_qa,
                        training_generation_calls=train_manifest["planned_generation_calls"],
                        optimizer_steps=train_manifest["planned_optimizer_steps"],
                        generations_without_repairs=nominal, max_generations=nominal+2*updates,
                        projected_generations_at_historical_v4_repair_rate=round(nominal+updates*(attempts_per_update-1))),
            timing_basis=dict(a10_reference_sha256=io.sha(accounting_file), release_repair_reference_sha256=io.sha(release_file),
                              reference_allocation="24h proposed owner ceiling. Actual hardware fit, high-budget throughput and quota unverified.",
                              smaller_budget_unit_hours_extrapolated=sum(n*accounting[k]["end_to_end_seconds"]/accounting[k]["units"]
                                  for n,k in ((updates,"writer"),(eval_qa,"reader")))/3600,
                              note="Single-budget prose historical means exclude startup/shutdown. Longer writer drafts, retries and slower persistence may exhaust cap.")))
        stage.rename(PLAN)
    return verify_plan(PLAN)


def verify_plan(directory):
    directory = Path(directory)
    if directory.resolve() != PLAN.resolve():
        raise io.AuditError("unexpected study path")
    plan = io.read(directory / "plan.json")
    if (plan["version"] != VERSION or plan["budgets"] != BUDGETS or plan["model_revision"] != runtime.REVISION
            or io.sha(ROOT/"artifact-stat-review.json") != plan["checkout_review_sha256"]
            or io.sha(ROOT / "analysis/historical-power.json") != plan["power_source_sha256"]
            or source_inventory() != plan["source_files"] or smoke.inventory(TRAIN) != plan["training_files"]
            or any(io.sha(directory/n) != h for n,h in plan["files"].items())
            or any(io.sha(study.TOKENIZER/n) != h for n,h in plan["tokenizer_sha256"].items())):
        raise io.AuditError("frozen source, data, dependencies, scores or settings changed")
    train = io.read(TRAIN / "batch/manifest.json")
    papers = io.read(directory / "papers.json")
    assert_disjoint(train["papers"], papers, io.read(directory / "questions.json"),plan["evaluation_body_sha256"])
    if (plan["training_manifest_sha256"] != io.sha(TRAIN / "batch/manifest.json")
            or sorted(train["papers"]) != plan["training_papers"] or sorted(papers) != plan["evaluation_papers"]):
        raise io.AuditError("frozen training/evaluation roster mismatch")
    checkout_drift()
    return plan


def authority(directory, phase):
    plan = verify_plan(directory)
    approval = io.read(Path(directory).parent / "authority.json")
    if (approval["plan_sha256"] != io.sha(Path(directory)/"plan.json")
            or not isinstance(approval["instruction"], str) or not approval["instruction"].strip()):
        raise io.AuditError("owner authority missing or for a different frozen run")
    total = approval["total_gpu_seconds"]
    limits = [approval[k+"_gpu_seconds"] for k in PHASE_SECONDS]
    if (type(total) is not int or not 0 < total <= plan["total_gpu_seconds"] or
            any(type(v) is not int or not 0 <= v <= PHASE_SECONDS[k] for k,v in zip(PHASE_SECONDS,limits))
            or sum(limits)>total or phase not in PHASE_SECONDS or approval[phase+"_gpu_seconds"]<=0):
        raise io.AuditError("invalid allocated time or phase")
    return approval[phase+"_gpu_seconds"]


def verify_training_result(directory=PLAN):
    """Replay the fixed schedule and reload using downloaded predictions, receipts and weights."""
    verify_plan(directory)
    run = TRAIN_RUN
    raw = run / "raw"
    run_plan = io.read(run / "plan.json")
    if (run_plan["study_sha256"] != io.sha(Path(directory)/"plan.json")
            or io.read(run / "reservation.json")["run_sha256"] != io.sha(run / "plan.json")
            or not any(io.read(p)["tasks"] == 0 for p in run.glob("shutdown-*/verified.json"))):
        raise io.AuditError("training identity or confirmed shutdown missing")
    training_accounting(run)
    smoke.verify_receipt(raw, io.read(run / "remote-hashes.json"))
    from scripts.qasper_reader_budget_training import verify_result
    return verify_result(TRAIN, raw)["adapter_sha256"]


def training_accounting(run):
    from scripts.qasper_reader_budget_run import same_file
    reservation = io.read(run/"reservation.json")
    stop = next((io.read(p) for p in sorted(run.glob("shutdown-*/verified.json"))
                 if io.read(p)["tasks"] == 0), None)
    if stop is None:
        raise io.AuditError("training allocation is still outstanding")
    seconds = (datetime.fromisoformat(stop["service_stopped_utc"]) - datetime.fromisoformat(reservation["utc"])).total_seconds()
    cap = reservation["reserved_seconds"]
    receipt = dict(allocation_seconds=seconds,reserved_gpu_seconds=cap,
                   authority_sha256=io.read(run/"plan.json")["authority_sha256"],overrun=seconds>cap)
    same_file(run/"accounting.json",receipt)
    if not 0 < seconds <= cap:
        raise io.AuditError("training allocation outside the approved cap; receipt retained")
    return receipt


def train_fixed(directory=PLAN):
    """Single-use owner-authorized allocation. Re-entering observes an existing call."""
    from . import qasper_reader_budget_run as runner
    cap = authority(directory, "training")
    config = verify_plan(directory)
    if cap <= runner.STARTUP_SECONDS + runner.SHUTDOWN_SECONDS:
        raise io.AuditError("training allocation cannot cover startup and shutdown")
    run = TRAIN_RUN
    run.mkdir(exist_ok=True)
    packet = run / "packet"
    if not packet.exists():
        with tempfile.TemporaryDirectory(dir=run) as tmp:
            stage = Path(tmp)/"packet"
            shutil.copytree(TRAIN, stage)
            shutil.copytree("game_memory", stage/"source/game_memory",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (stage/"requirements").mkdir()
            for name in ("requirements.txt","requirements-model.txt","requirements-reader-training.txt"):
                shutil.copyfile(name, stage/"requirements"/name)
            stage.rename(packet)
    expected = dict(config["training_files"])
    for name, digest in config["source_files"].items():
        if name.startswith("game_memory/"):
            expected["source/"+name] = digest
        elif name in ("requirements.txt","requirements-model.txt","requirements-reader-training.txt"):
            expected["requirements/"+name] = digest
    if smoke.inventory(packet) != expected:
        raise io.AuditError("training upload differs from frozen sources or batch")
    prior_plan = io.read(prior.PRIOR / "plan.json")
    settings = dict(study_sha256=io.sha(Path(directory)/"plan.json"), files=expected,
                    timeout=cap-runner.STARTUP_SECONDS-runner.SHUTDOWN_SECONDS,
                    authority_sha256=io.sha(ROOT/"authority.json"), region="eu-west",
                    **{k:prior_plan[k] for k in ("results_volume","cache_volume","local_sdk_site_packages")})
    runner.same_file(run/"plan.json",settings)
    sdk = runtime.sdk(settings)
    if not (run/"reservation.json").exists():
        from datetime import datetime, timezone
        results = sdk.Volume.from_name(settings["results_volume"], create_if_missing=False)
        cache = sdk.Volume.from_name(settings["cache_volume"], create_if_missing=False)
        image = (sdk.Image.from_id(smoke.transport.PARENT)
                 .add_local_dir(packet/"requirements", "/opt/reader-deps",copy=True)
                 .run_commands("/opt/memory/.venv/bin/python -m pip install --disable-pip-version-check -r /opt/reader-deps/requirements-reader-training.txt")
                 .env({**runtime.ENV,"VIRTUAL_ENV":"/opt/memory/.venv","PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
                 .add_local_dir(packet,"/opt/reader-packet",copy=True))
        app = sdk.App(run.name)

        @app.function(image=image, gpu="A10", region=settings["region"], memory=32768, cpu=4,
                      volumes={"/cache":cache.read_only(),"/results":results}, startup_timeout=runner.STARTUP_SECONDS,
                      timeout=settings["timeout"], retries=0, max_containers=1, single_use_containers=True,
                      serialized=True, include_source=False)
        def worker(name, hashes):
            from pathlib import Path
            import sys
            import traceback
            sys.path[:0] = ["/opt/reader-packet/source","/opt/memory/.venv/lib/python3.12/site-packages"]
            from game_memory import qasper_reader_training as trainer, evaluation_io as worker_io
            from game_memory import transformers_model as tm, model_runtime as remote_runtime
            packet_dir = Path("/opt/reader-packet")
            out = Path("/results") / name / "smoke"
            out.mkdir(parents=True,exist_ok=False)
            try:
                if any(worker_io.sha(packet_dir / p) != h for p,h in hashes.items()):
                    raise ValueError("uploaded reader-training inputs differ")
                if tm.runtime_metadata(tm.TransformersConfig(revision=remote_runtime.REVISION))["gpu"] != "NVIDIA A10":
                    raise RuntimeError("frozen A10 hardware required")
                trainer.execute_fixed(packet_dir,out,results.commit)
                return {str(p.relative_to(out)):worker_io.sha(p) for p in out.rglob("*") if p.is_file()}
            except Exception:
                worker_io.save(out/"failure.json",dict(traceback=traceback.format_exc()))
                raise
            finally:
                results.commit()

        io.save(run/"reservation.json",dict(utc=datetime.now(timezone.utc).isoformat(),reserved_seconds=cap,
                                            run_sha256=io.sha(run/"plan.json")))
        with sdk.enable_output(), app.run(detach=True):
            io.save(run/"app-reference.json",dict(app_id=app.app_id))
            call = worker.spawn(run.name,expected)
            io.save(run/"call.json",dict(call_id=call.object_id))
    if not (run/"call.json").is_file():
        raise io.AuditError("unknown reserved training allocation; reconcile before any new submission")
    if not (run/"remote-hashes.json").exists():
        call = sdk.FunctionCall.from_id(io.read(run/"call.json")["call_id"])
        try:
            receipt = call.get()
        except Exception as exc:
            graph = call.get_call_graph()
            if graph and graph[0].status.name in ("FAILURE","TERMINATED","TIMEOUT"):
                try:
                    smoke.transport.shutdown_verified(run)
                    if not (run/"failed-work").exists():
                        smoke.transport.collect_namespace(settings,run.name+"/smoke",run/"failed-work")
                    training_accounting(run)
                except Exception as recovery:
                    exc.add_note(f"Training failure reconciliation: {recovery!r}")
            raise
        io.save(run/"remote-hashes.json",receipt)
    if not any(run.glob("shutdown-*/verified.json")):
        smoke.transport.shutdown_verified(run)
    smoke.collect_verified(run,sdk,settings,io.read(run/"remote-hashes.json"))
    return verify_training_result(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("cohort","freeze","verify","drift","train","verify-training"))
    action = parser.parse_args().action
    result = {"cohort":prepare_cohort,"freeze":freeze,"verify":lambda:verify_plan(PLAN),"drift":checkout_drift,
              "train":train_fixed,"verify-training":verify_training_result}[action]()
    if isinstance(result,dict):
        print(json.dumps(result["counts"],indent=2))
    elif result:
        print(result)
