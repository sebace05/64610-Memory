"""Freeze and run only the approved offset checkpoint on one Modal A10."""
from datetime import datetime, timezone
from math import ceil
from pathlib import Path
import os
import shutil
import sys
import time

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper_modal as transport, model_runtime as runtime
from offset_checkpoint import FULL, HARD, SOFT

ROOT=Path(__file__).resolve().parent
WORK=ROOT/"offset-checkpoint"
SDK="/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages"
CAP=2700
STARTUP=300
EXECUTION=2340
TEACHER=io.read(ROOT/"teacher-plan.json")["proposed_teacher"]
# The quote variant replaces model-written offsets with CPU-derived ones after
# the offset checkpoint failed review; it decodes greedily with one call per update.
VARIANTS=dict(
    offset=dict(work=WORK,scope="offset-teacher-checkpoint-only",study="qasper-teacher-offset-checkpoint-v1",
                step="offset_checkpoint",teacher=TEACHER,calls_per_update=2),
    quote=dict(work=ROOT/"quote-checkpoint",scope="quote-teacher-checkpoint-only",
               study="qasper-teacher-quote-checkpoint-v2",step="quote_checkpoint",
               teacher=dict(TEACHER,temperature=0,top_p=None,top_k=None,do_sample=False),
               calls_per_update=1,smoke_tokens=FULL))
QUOTE_ROSTER=["1703.09684","1709.05404","1909.02635"]
# v3 after the quote-v2 review: unranked valid facts are appended, number words
# match digits, a versioned prompt caps new claims, and the generation cap is
# raised because one v2 response stopped at 2,048 tokens mid-JSON.
VARIANTS["quote3"]=dict(VARIANTS["quote"],work=ROOT/"quote-checkpoint-v3",scope="quote-v3-teacher-checkpoint-only",
                        study="qasper-teacher-quote-checkpoint-v3",teacher=dict(VARIANTS["quote"]["teacher"],max_new_tokens=4096))
DATA=ROOT/"teacher-data-v3"
# Writer SFT on the packaged teacher data: its own worker, stock base weights.
# v1 (writer-sft-v1, writer-sft-v1-heldout) is collected; these point at v2.
# The writer jobs bake runtime.ENV into the image: huggingface_hub fixes its cache
# root at import, so the evaluation loader cannot switch HF_HOME later.
VARIANTS["writer"]=dict(work=ROOT/"writer-sft-v2",worker="writer_train",env="runtime")
VARIANTS["writer-heldout"]=dict(work=ROOT/"writer-sft-v2-heldout",worker="writer_train",entry="run_heldout",env="runtime")
VARIANTS["writer-v1e2-heldout"]=dict(work=ROOT/"writer-sft-v1e2-heldout",worker="writer_train",entry="run_heldout",env="runtime")
# On-policy writer sampling shards and training arms (writer_rl.py).
for _k in range(1,7):
    VARIANTS[f"rl-sample{_k}"]=dict(work=ROOT/"writer-rl-v1"/f"sample-{_k}",worker="writer_rl",entry="run_sample",env="runtime")
for _arm in ("rft","dpo"):
    VARIANTS[f"rl-{_arm}"]=dict(work=ROOT/"writer-rl-v1"/f"train-{_arm}",worker="writer_rl",entry="run_train",env="runtime")
for _k in range(1,7):  # QA round from the DPO writer (writer_rl.py build_qa).
    VARIANTS[f"rl-qa-sample{_k}"]=dict(work=ROOT/"writer-rl-qa"/f"sample-{_k}",worker="writer_rl",entry="run_sample",env="runtime")
for _arm in ("rft","dpo"):
    VARIANTS[f"rl-qa-{_arm}"]=dict(work=ROOT/"writer-rl-qa"/f"train-{_arm}",worker="writer_rl",entry="run_train",env="runtime")
for _k in range(1,4):  # Mixed round: stock drafts at DPO-writer states, then DPO (writer_rl.py).
    VARIANTS[f"rl-mix-states{_k}"]=dict(work=ROOT/"writer-rl-mix"/f"states-{_k}",worker="writer_rl",entry="run_states",env="runtime")
VARIANTS["rl-mix-dpo"]=dict(work=ROOT/"writer-rl-mix"/"train-dpo",worker="writer_rl",entry="run_train",env="runtime")
for _src,_dir in (("rl","writer-rl-v1"),("rl-stock","writer-rl-stock")):  # Held-out chains per arm.
    for _arm in ("rft","dpo"):
        VARIANTS[f"{_src}-heldout-{_arm}"]=dict(work=ROOT/_dir/f"heldout-{_arm}",worker="writer_train",entry="run_heldout",env="runtime")
for _c in ("liam-writer","dpo-v1e2","stock","stock-rft","stock-dpo","qa-dpo-e1","qa-dpo-e2","qa-rft-e1","qa-rft-e2"):  # QA dev check (writer_dev.py).
    VARIANTS[f"dev-{_c}"]=dict(work=ROOT/"writer-dev-v1"/_c,worker="writer_dev",entry="run_dev",env="runtime")
VARIANTS["pair-notes"]=dict(work=ROOT/"writer-pair-v1"/"notes",worker="writer_dev",entry="run_dev",env="runtime")
VARIANTS["pair-train"]=dict(work=ROOT/"writer-pair-v1"/"train",worker="writer_pair",entry="run_train",env="runtime")
VARIANTS["pair-dev-reader"]=dict(work=ROOT/"writer-pair-v1"/"dev-reader",worker="writer_pair",entry="run_reader",env="runtime")
for _b in range(3):  # Writer swap on the fixed 1,024-token evaluation (writer_swap.py).
    VARIANTS[f"swap{_b}"]=dict(work=ROOT/"writer-swap-v1"/f"block-{_b}",worker="writer_swap",env="runtime")
    VARIANTS[f"pair{_b}"]=dict(work=ROOT/"pair-eval-v1"/f"block-{_b}",worker="writer_swap",env="runtime")
for _k in range(1,7):  # The same recipe from stock weights.
    VARIANTS[f"rl-stock-sample{_k}"]=dict(work=ROOT/"writer-rl-stock"/f"sample-{_k}",worker="writer_rl",entry="run_sample",env="runtime")
for _arm in ("rft","dpo"):
    VARIANTS[f"rl-stock-{_arm}"]=dict(work=ROOT/"writer-rl-stock"/f"train-{_arm}",worker="writer_rl",entry="run_train",env="runtime")
DATA_BATCHES=4
SECONDS_PER_UPDATE=120


def data_rosters():
    """All 56 frozen cohort papers, balanced by update count across batches."""
    papers=io.read(ROOT/"cohort.json")["papers"]
    batches=[[] for _ in range(DATA_BATCHES)]
    for pid in sorted(papers,key=lambda p:(-len(papers[p]["chunks"]),papers[p]["split"],p)):
        min(batches,key=lambda b:sum(len(papers[x]["chunks"]) for x in b)).append(pid)
    return [(sorted(b),sum(len(papers[x]["chunks"]) for x in b)) for b in batches]


for _k,(_roster,_updates) in enumerate(data_rosters(),1):
    VARIANTS[f"data{_k}"]=dict(VARIANTS["quote3"],work=DATA/f"batch-{_k}",scope="quote-v3-teacher-data",
        study="qasper-teacher-quote-data-v3.1",prompt=VARIANTS["quote3"]["work"]/"prompt.txt",
        roster=_roster,updates=_updates,checkpoint=False,
        cap=STARTUP+300+SECONDS_PER_UPDATE*_updates+60)
STUDENT_TOKENIZER=ROOT.parent/"qasper-1024-heldout-replication"/"handoff"/"model-snapshot"/runtime.REVISION/"tokenizer.json"


def now():
    return datetime.now(timezone.utc)


def freeze(roster, updates, authorization, variant="offset"):
    """Select an explicitly approved immutable roster without opening validation data."""
    v=VARIANTS[variant]
    work=v["work"]
    cap=v.get("cap",CAP)
    cohort_path=ROOT/"cohort.json"
    original_plan=io.read(ROOT/"teacher-plan.json")
    if io.sha(cohort_path)!=original_plan["source_cohort_sha256"]:
        raise io.AuditError("frozen training cohort differs")
    c=io.read(cohort_path)["papers"]
    if v.get("checkpoint",True) and (len(roster)!=3 or any(c.get(p,{}).get("split")!="train" for p in roster)):
        raise io.AuditError("expected three distinct training papers")
    if len(set(roster))!=len(roster) or any(p not in c for p in roster):
        raise io.AuditError("roster must name distinct frozen cohort papers")
    source={pid:c[pid]["chunks"] for pid in roster}
    from game_memory.longbench_qasper import text_sha
    if (v.get("checkpoint",True) and updates not in (12,13)) or sum(map(len,source.values()))!=updates or any(
            text_sha("".join(chunks))!=c[p]["source_sha256"] for p,chunks in source.items()):
        raise io.AuditError("requested complete-chain roster differs")
    if not authorization:
        raise io.AuditError("freezing a launch packet requires an explicit authorization")
    body=work/"packet"
    body.mkdir()
    io.save(body/"source.json",source)
    shutil.copy2(v.get("prompt",work/"prompt.txt"),body/"prompt.txt")
    for name in dict.fromkeys(("offset_checkpoint.py","offset_worker.py",v["step"]+".py")):
        shutil.copy2(ROOT/name,body/name)
    code=body/"game_memory"
    code.mkdir()
    for f in Path("game_memory").glob("*.py"):
        shutil.copy2(f,code/f.name)
    hashes={str(f.relative_to(body)):io.sha(f) for f in sorted(body.rglob("*")) if f.is_file()}
    plan=dict(study=v["study"],scope=v["scope"],step_module=v["step"],roster=roster,updates=updates,
        max_calls=v["calls_per_update"]*updates,
        gpu="A10",concurrency=1,cap_seconds=cap,allocation_seconds=cap,startup_seconds=STARTUP,
        execution_seconds=cap-STARTUP-60,shutdown_seconds=60,retries=0,
        soft_tokens=SOFT,hard_tokens=HARD,full_sequence_tokens=FULL,teacher=v["teacher"],
        student=runtime.MODEL_ID,student_revision=runtime.REVISION,student_tokenizer_sha256=io.sha(STUDENT_TOKENIZER),
        cohort_sha256=io.sha(cohort_path),payload_sha256=hashes,
        local_sdk_site_packages=SDK,results_volume="memory-research-results",cache_volume="memory-research-cache",
        parent_image=transport.PARENT,region="eu-west",
        frozen_baselines={str(f.relative_to(ROOT)):io.sha(f) for f in
            [ROOT/"candidates/chains.json",ROOT/"retention-comparison-v1/balanced-chains.json"]})
    if "smoke_tokens" in v:
        plan["smoke_tokens"]=v["smoke_tokens"]
    io.save(body/"plan.json",plan)
    io.save(body/"authority.json",dict(scope=v["scope"],
        aggregate_seconds=cap,plan_sha256=io.sha(body/"plan.json"),instruction=authorization))
    print(f"Frozen {updates} updates, {plan['max_calls']} calls maximum, one backward pass, {cap} A10 seconds.")


def read_plan(body):
    plan=io.read(body/"plan.json")
    authority=io.read(body/"authority.json")
    if (authority["plan_sha256"]!=io.sha(body/"plan.json") or authority["aggregate_seconds"]!=plan["allocation_seconds"] or
        authority["scope"]!=plan.get("scope","offset-teacher-checkpoint-only") or not authority["instruction"] or
        plan["startup_seconds"]+plan["execution_seconds"]+plan["shutdown_seconds"]!=plan["allocation_seconds"] or
        plan["allocation_seconds"]+plan.get("previous_reservation_seconds",0)!=plan.get("cap_seconds",CAP) or
        plan["gpu"]!="A10" or plan["retries"]!=0 or plan["concurrency"]!=1 or
        any(io.sha(body/name)!=h for name,h in plan["payload_sha256"].items())):
        raise io.AuditError("authority, timeout or code differs from the sealed run")
    return body,plan


def launch(resumed=False, variant="offset"):
    work=VARIANTS[variant]["work"]
    body,plan=read_plan(work/("packet-resumed" if resumed else "packet"))
    local=work/("run-resumed" if resumed else "run")
    local.mkdir()
    io.save(local/"plan.json",plan)
    modal=runtime.sdk(plan)
    results=modal.Volume.from_name(plan["results_volume"],create_if_missing=False)
    cache=modal.Volume.from_name(plan["cache_volume"],create_if_missing=False)
    name=f"qasper-teacher-{variant}-"+now().strftime("%Y%m%d-%H%M%S")
    worker=VARIANTS[variant].get("worker","offset_worker")
    app=modal.App(name)
    entry=VARIANTS[variant].get("entry","run")
    hub=dict(runtime.ENV) if VARIANTS[variant].get("env")=="runtime" else {
        "HF_HUB_OFFLINE":"0","TRANSFORMERS_OFFLINE":"0","HF_HUB_DISABLE_TELEMETRY":"1","HF_HOME":"/tmp/checkpoint-hf"}
    image=modal.Image.from_id(plan["parent_image"]).env({
        "VIRTUAL_ENV":"/opt/memory/.venv","PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin",**hub,
    }).add_local_dir(body,"/opt/qasper-offset",copy=True)

    @app.function(image=image,gpu="A10",region=plan["region"],cpu=4,memory=32768,
            timeout=plan["execution_seconds"],startup_timeout=plan["startup_seconds"], retries=0,min_containers=0,max_containers=1,
            single_use_containers=True,serialized=True,include_source=False,scaledown_window=2,
            volumes={"/cache":cache.read_only(),"/results":results})
    def execute(namespace):
        import sys
        from pathlib import Path
        sys.path[:0]=["/opt/qasper-offset","/opt/memory/.venv/lib/python3.12/site-packages"]
        for module in tuple(sys.modules):
            if module=="game_memory" or module.startswith("game_memory."):
                del sys.modules[module]
        from importlib import import_module
        run=getattr(import_module(worker),entry)
        return run(Path("/opt/qasper-offset"),Path("/results")/namespace,results.commit)

    # Reserve once before transport. Never resubmit from the monitor.
    io.save(local/"reservation.json",dict(start=now().isoformat(),cap=plan["allocation_seconds"],namespace=name))
    with modal.enable_output(),app.run(detach=True):
        io.save(local/"app-reference.json",dict(app_id=app.app_id))
        call=execute.spawn(name)
        io.save(local/"call-reference.json",dict(call_id=call.object_id,app_id=app.app_id))
    monitor(resumed,variant)


def monitor(resumed=False, variant="offset"):
    local=VARIANTS[variant]["work"]/("run-resumed" if resumed else "run")
    plan=io.read(local/"plan.json")
    reserved=io.read(local/"reservation.json")
    reference=io.read(local/"call-reference.json")
    modal=runtime.sdk(plan)
    call=modal.FunctionCall.from_id(reference["call_id"])
    start=datetime.fromisoformat(reserved["start"])
    cap=plan["allocation_seconds"]
    outcome_path=local/"call-outcome.json"
    while not outcome_path.exists():
        remaining=cap-(now()-start).total_seconds()
        if remaining<=60:
            io.save(outcome_path,dict(complete=False,error="shutdown boundary reached"))
            break
        try:
            result=call.get(timeout=min(25,remaining-60))
        except (TimeoutError,modal.exception.ConnectionError):
            print(f"Awaiting checkpoint results. {remaining:.0f} seconds left in the A10 reservation.",flush=True)
        except Exception as e:
            io.save(outcome_path,dict(complete=False,error=repr(e)))
        else:
            io.save(outcome_path,dict(complete=True,bundle_sha256=result))
    proof_paths=list(local.glob("shutdown-*/verified.json"))
    proof=io.read(proof_paths[0] if proof_paths else transport.shutdown_verified(local)/"verified.json")
    if proof["app_id"]!=reference["app_id"] or proof["state"]!="stopped" or proof["tasks"]!=0:
        raise io.AuditError("A10 shutdown proof differs from the checkpoint")
    if not (local/"allocation.json").exists():
        seconds=(datetime.fromisoformat(proof["service_stopped_utc"])-start).total_seconds()
        io.save(local/"allocation.json",dict(seconds=seconds,cap_respected=0<seconds<=cap,
                                             cap_seconds=cap,app_id=proof["app_id"]))
    raw=local/"raw"
    if not raw.exists():
        transport.collect_namespace(plan,reserved["namespace"],raw)
    outcome=io.read(outcome_path)
    if outcome["complete"] and io.sha(raw/"bundle.zip")!=outcome["bundle_sha256"]:
        raise io.AuditError("downloaded results differ from the worker checksum")
    if outcome["complete"]:
        from zipfile import ZipFile
        with ZipFile(raw/"bundle.zip") as bundle:
            expected={f.name for f in raw.iterdir() if f.is_file() and f.name not in ("bundle.zip","collection-receipt.json")}
            if bundle.namelist()!=sorted(expected) or any((raw/f).read_bytes()!=bundle.read(f) for f in expected):
                raise io.AuditError("downloaded unit receipts differ from the committed bundle")
    print("Collected original checkpoint and verified shutdown.",flush=True)
    if not outcome["complete"]:
        raise RuntimeError(outcome["error"])


def resume_pre_generation_stop():
    prior=WORK/"run"
    allocation=io.read(prior/"allocation.json")
    outcome=io.read(prior/"raw/outcome.json")
    proof=io.read(next(prior.glob("shutdown-*/verified.json")))
    if (not allocation["cap_respected"] or proof["state"]!="stopped" or proof["tasks"]!=0 or
            proof["app_id"]!=allocation["app_id"] or outcome["complete"] or outcome["teacher_attempts"]!=0 or
            any((prior/"raw").glob("attempt-*.json")) or any((prior/"raw").glob("unit-*.json"))):
        raise io.AuditError("resume requires proof the original call stopped before any generated update")
    original,plan=read_plan(WORK/"packet")
    body=WORK/"packet-resumed"
    body.mkdir()
    for name in plan["payload_sha256"]:
        destination=body/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(original/name,destination)
    shutil.copy2(ROOT/"offset_worker.py",body/"offset_worker.py")
    plan["payload_sha256"]["offset_worker.py"]=io.sha(body/"offset_worker.py")
    used=ceil(allocation["seconds"])
    plan.update(previous_reservation_seconds=used,allocation_seconds=CAP-used,
                execution_seconds=EXECUTION-used,prior_allocation_sha256=io.sha(prior/"allocation.json"))
    io.save(body/"plan.json",plan)
    io.save(body/"authority.json",dict(scope="offset-teacher-checkpoint-only",
        aggregate_seconds=plan["allocation_seconds"],plan_sha256=io.sha(body/"plan.json"),
        instruction="Continue the self-hosted teacher checkpoint using the remaining original 45-minute A10 reservation."))
    return launch(True)


if __name__=="__main__":
    if sys.argv[1:]==["launch"]:
        launch()
    elif sys.argv[1:]==["monitor"]:
        monitor()
    elif sys.argv[1:]==["resume"]:
        resume_pre_generation_stop()
    elif sys.argv[1:]==["monitor-resumed"]:
        monitor(True)
    elif len(sys.argv)==3 and sys.argv[1]=="quote-freeze":
        freeze(QUOTE_ROSTER,13,sys.argv[2],"quote")
    elif sys.argv[1:]==["quote-launch"]:
        launch(variant="quote")
    elif sys.argv[1:]==["quote-monitor"]:
        monitor(variant="quote")
    elif len(sys.argv)==3 and sys.argv[1]=="quote3-freeze":
        freeze(QUOTE_ROSTER,13,sys.argv[2],"quote3")
    elif sys.argv[1:]==["quote3-launch"]:
        launch(variant="quote3")
    elif sys.argv[1:]==["quote3-monitor"]:
        monitor(variant="quote3")
    elif len(sys.argv)==3 and sys.argv[1]=="data-freeze":
        for name in (f"data{k}" for k in range(1,DATA_BATCHES+1)):
            VARIANTS[name]["work"].mkdir(parents=True,exist_ok=True)
            freeze(VARIANTS[name]["roster"],VARIANTS[name]["updates"],sys.argv[2],name)
    elif sys.argv[1:] in (["writer-launch"],["writer-monitor"]):
        (launch if sys.argv[1]=="writer-launch" else monitor)(variant="writer")
    elif sys.argv[1:] in (["writer-heldout-launch"],["writer-heldout-monitor"]):
        (launch if sys.argv[1]=="writer-heldout-launch" else monitor)(variant="writer-heldout")
    elif len(sys.argv)==3 and sys.argv[1] in ("run-launch","run-monitor") and "worker" in VARIANTS.get(sys.argv[2],{}):
        (launch if sys.argv[1]=="run-launch" else monitor)(variant=sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1] in ("data-launch","data-monitor") and f"data{sys.argv[2]}" in VARIANTS:
        (launch if sys.argv[1]=="data-launch" else monitor)(variant=f"data{sys.argv[2]}")
    else:
        sys.exit("usage: offset_modal.py launch|monitor|resume|monitor-resumed|quote-freeze AUTHORIZATION|"
                 "quote-launch|quote-monitor|quote3-freeze AUTHORIZATION|quote3-launch|"
                 "data-freeze AUTHORIZATION|data-launch K|data-monitor K|writer-launch|writer-monitor|"
                 "run-launch VARIANT|run-monitor VARIANT")
