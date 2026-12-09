"""Launch and reconcile one serial A10 block of the 1,024-token replication."""
import argparse
from datetime import datetime, timezone
import math
from pathlib import Path
import shutil
import sys
import time
import zipfile

if __name__ == "__main__":
    sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport
from game_memory import model_runtime as runtime
from worker import replay_writers, replay_readers, reader_cases, summarize

ROOT=Path(__file__).resolve().parent
PACKET=ROOT/"packet"
HANDOFF=ROOT/"handoff"
FROZEN=ROOT/"runtime"
STARTUP=600
SHUTDOWN=120
CAP=28800


def now():
    return datetime.now(timezone.utc)


def files(root):
    return {str(p.relative_to(root)):io.sha(p) for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts}


def freeze():
    study=io.read(PACKET/"manifest.json")
    index=io.read(HANDOFF/"handoff/budget-1024.json")
    worker=FROZEN/"worker"
    worker.mkdir(parents=True,exist_ok=False)
    (worker/"game_memory").mkdir()
    for path in Path("game_memory").glob("*.py"):
        shutil.copyfile(path,worker/"game_memory"/path.name)
    for name in ("manifest.json","public.json"):
        shutil.copyfile(PACKET/name,worker/name)
    for name in ("writer","reader"):
        shutil.copyfile(HANDOFF/index[f"{name}_adapter"],worker/f"{name}.safetensors")
        if io.sha(worker/f"{name}.safetensors")!=study["adapters"][name]:
            raise io.AuditError("copied checkpoint differs from frozen checkpoint")
    shutil.copyfile(ROOT/"worker.py",worker/"replication_worker.py")
    run=dict(plan_sha256=io.sha(PACKET/"manifest.json"), max_seconds=CAP, gpu="A10", region="eu-west",
             startup_seconds=STARTUP, shutdown_seconds=SHUTDOWN, retries=0, workers=1,
             cache_volume="memory-research-cache", results_volume="memory-research-results",
             local_sdk_site_packages="/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages",
             parent_image=transport.PARENT, source_files=files(worker), launcher_sha256=io.sha(__file__))
    io.save(FROZEN/"plan.json",run)


def authority():
    plan=io.read(FROZEN/"plan.json")
    approval=io.read(FROZEN/"authority.json")
    if (approval["runtime_plan_sha256"]!=io.sha(FROZEN/"plan.json") or approval["approved_seconds"]!=CAP
            or not approval["instruction"].strip() or plan["max_seconds"]!=CAP
            or plan["plan_sha256"]!=io.sha(PACKET/"manifest.json") or plan["launcher_sha256"]!=io.sha(__file__)
            or plan["source_files"]!=files(FROZEN/"worker")):
        raise io.AuditError("authorization or frozen runtime differs")
    return plan


def location(number):
    return ROOT/(f"qasper-1024-heldout-v1-block-{number:02d}" if number>=0 else "qasper-1024-heldout-v1-calibration")


def block_settings(number):
    plan=authority()
    study=io.read(PACKET/"manifest.json")
    if not -1<=number<len(study["blocks"]):
        raise io.AuditError("unexpected block index")
    previous=[location(i) for i in range(-1,number)]
    if number>=0 and not (location(-1)/"calibration-verified.json").exists():
        raise io.AuditError("original reader calibration has not passed")
    used=0
    for p in previous:
        r=io.read(p/"allocation.json")
        if (not r["complete"] or not r["cap_respected"] or not (p/"audited.json").exists()):
            raise io.AuditError("prior allocation or raw block is unresolved")
        used+=r["seconds"]
    left=math.floor(CAP-used)
    if number<0:
        reserve=1200
    else:
        remaining=sum(b["source_chunks"] for b in study["blocks"][number:])
        reserve=math.floor(left*study["blocks"][number]["source_chunks"]/remaining)
    if reserve>left or reserve<=STARTUP+SHUTDOWN+90:
        raise io.AuditError("remaining authorization cannot cover the next block")
    root=location(number)
    return root,dict(**plan, block=number if number>=0 else None, run_id=root.name,
                     allocation_cap=reserve, worker_timeout=reserve-STARTUP-SHUTDOWN,
                     prior_seconds=used,authority_sha256=io.sha(FROZEN/"authority.json"))


def launch(number):
    root,plan=block_settings(number)
    root.mkdir(exist_ok=False)
    io.save(root/"plan.json",plan)
    s=runtime.sdk(plan)
    results=s.Volume.from_name(plan["results_volume"],create_if_missing=False)
    cache=s.Volume.from_name(plan["cache_volume"],create_if_missing=False)
    image=(s.Image.from_id(plan["parent_image"]).env({**runtime.ENV,
           "VIRTUAL_ENV":"/opt/memory/.venv","PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
           .add_local_dir(FROZEN/"worker","/opt/q1024",copy=True))
    app=s.App(plan["run_id"])

    @app.function(image=image,gpu="A10",region=plan["region"],cpu=4,memory=32768,
                  startup_timeout=STARTUP,timeout=plan["worker_timeout"],retries=0,
                  min_containers=0,max_containers=1,single_use_containers=True,
                  scaledown_window=2,serialized=True,include_source=False,
                  volumes={"/results":results,"/cache":cache.read_only()})
    def execute(settings):
        import sys
        import time
        import zipfile
        from pathlib import Path
        sys.path[:0]=["/opt/q1024","/opt/memory/.venv/lib/python3.12/site-packages"]
        for module in tuple(sys.modules):
            if module=="game_memory" or module.startswith("game_memory."):
                del sys.modules[module]
        from game_memory import evaluation_io as worker_io
        if not Path(worker_io.__file__).is_relative_to("/opt/q1024"):
            raise ImportError("base image shadowed frozen worker modules")
        from replication_worker import worker
        packet=Path("/opt/q1024")
        start=time.monotonic()
        if any(worker_io.sha(packet/n)!=h for n,h in settings["source_files"].items()):
            raise ValueError("submitted worker digest differs")
        out=Path("/results")/settings["run_id"]
        worker(packet,out/"raw",settings["block"],start+settings["worker_timeout"]-90,results.commit)
        with zipfile.ZipFile(out/"bundle.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
            for f in sorted((out/"raw").rglob("*")):
                if f.is_file():
                    archive.write(f,f.relative_to(out/"raw"))
        results.commit()
        return worker_io.sha(out/"bundle.zip")

    io.save(root/"reservation.json",dict(started_utc=now().isoformat(),allocation_cap=plan["allocation_cap"],
                                          plan_sha256=io.sha(root/"plan.json")))
    with s.enable_output(),app.run(detach=True):
        io.save(root/"app-reference.json",dict(app_id=app.app_id))
        call=execute.spawn(plan)
        io.save(root/"call-reference.json",dict(call_id=call.object_id,app_id=app.app_id))


def monitor(number):
    root=location(number)
    plan=io.read(root/"plan.json")
    s=runtime.sdk(plan)
    ref=io.read(root/"call-reference.json")
    call=s.FunctionCall.from_id(ref["call_id"])
    start=datetime.fromisoformat(io.read(root/"reservation.json")["started_utc"])
    outcome_path=root/"call-outcome.json"
    while not outcome_path.exists():
        remaining=plan["allocation_cap"]-(now()-start).total_seconds()
        if remaining<=65:
            io.save(outcome_path,dict(complete=False,error="allocation shutdown boundary reached"))
            break
        try:
            value=call.get(timeout=min(35,remaining-65))
        except (TimeoutError,s.exception.ConnectionError) as exc:
            if isinstance(exc,TimeoutError):
                graph=call.get_call_graph()
                if graph and graph[0].status.name in ("FAILURE","TERMINATED","TIMEOUT"):
                    io.save(outcome_path,dict(complete=False,error=repr(exc)))
            print(f"Awaiting original block {number}; {remaining:.0f} seconds in its reservation.",flush=True)
        except Exception as exc:
            io.save(outcome_path,dict(complete=False,error=repr(exc)))
        else:
            io.save(outcome_path,dict(complete=True,sha256=value))
    proof_files=list(root.glob("shutdown-*/verified.json"))
    proof=io.read(proof_files[0] if proof_files else transport.shutdown_verified(root)/"verified.json")
    if proof["app_id"]!=ref["app_id"] or proof["state"]!="stopped" or proof["tasks"]!=0:
        raise io.AuditError("verified shutdown belongs to a different allocation")
    outcome=io.read(outcome_path)
    elapsed=(datetime.fromisoformat(proof["service_stopped_utc"])-start).total_seconds()
    if elapsed<=0:
        raise io.AuditError("invalid GPU allocation duration")
    if not (root/"allocation.json").exists():
        io.save(root/"allocation.json",dict(seconds=elapsed,complete=outcome["complete"],
            cap_respected=elapsed<=plan["allocation_cap"],cap_seconds=plan["allocation_cap"]))
    if not outcome["complete"]:
        transport.collect_namespace(plan,root.name,root/"partial")
        raise RuntimeError(outcome["error"])
    volume=s.Volume.from_name(plan["results_volume"],create_if_missing=False)
    with (root/"bundle.zip").open("xb") as f:
        for chunk in volume.read_file(root.name+"/bundle.zip"):
            f.write(chunk)
    if io.sha(root/"bundle.zip")!=outcome["sha256"]:
        raise io.AuditError("downloaded ZIP differs from worker receipt")
    with zipfile.ZipFile(root/"bundle.zip") as z:
        if len(z.namelist())!=len(set(z.namelist())) or any(
                Path(n).is_absolute() or ".." in Path(n).parts for n in z.namelist()):
            raise io.AuditError("invalid result archive")
        z.extractall(root/"raw")


def audit(number):
    root=location(number)
    study=io.read(PACKET/"manifest.json")
    if any(io.sha(PACKET/n)!=h for n,h in study["packet_hashes"].items()):
        raise io.AuditError("scoring packet differs")
    public=io.read(PACKET/"public.json")
    raw=root/"raw"
    out=io.read(raw/"outcome.json")
    hardware=io.read(raw/"model.json")
    seconds=io.read(root/"allocation.json")
    if (not out["complete"] or out["plan_identity"]!=io.digest(study)
            or out["block"]!=(None if number<0 else number) or hardware["gpu"]!=q.GPU
            or hardware["revision"]!=public["revision"] or not seconds["complete"]
            or out["worker_seconds"]>seconds["seconds"] or not seconds["cap_respected"]
            or io.sha(raw/"reader.jsonl")!=out["reader_events_sha256"]):
        raise io.AuditError("raw bundle does not certify a complete original run")
    tok=runtime.cached_tokenizer(HANDOFF/"model-snapshot"/runtime.REVISION)
    writers=[]
    if number<0:
        cases=public["calibration"]
    else:
        states,writers=replay_writers(public,study,number,raw/"units",tok,
                                      count=lambda text:len(tok.encode(text,add_special_tokens=False)))
        cases=list(reader_cases(public,study,number,states))
    predictions=replay_readers(cases,public["template"],tok,study["adapters"]["reader"],raw/"reader.jsonl")
    if number<0:
        scoring=io.read(PACKET/"scoring.json")
        original={(r["article_id"],r["question_id"],r["format"]):r["prediction"] for r in scoring["calibration"]}
        mismatches=[k for k,r in predictions.items() if q.normalize_answer(r["prediction"])!=q.normalize_answer(original[k])]
        io.save(root/"calibration-comparison.json",dict(cases=len(original),mismatches=mismatches))
        if set(original)!=set(predictions) or mismatches:
            raise io.AuditError("original and Modal reader predictions differ; validation review required")
        io.save(root/"calibration-verified.json",dict(cases=len(original),normalized_predictions_matched=True))
    io.save(root/"audited.json",dict(predictions=list(predictions.values()),writers=writers))


def report():
    public=io.read(PACKET/"public.json")
    scoring=io.read(PACKET/"scoring.json")
    n=len(io.read(PACKET/"manifest.json")["blocks"])
    preds={}
    writers=[]
    for i in range(n):
        bundle=io.read(location(i)/"audited.json")
        writers.extend(bundle["writers"])
        for row in bundle["predictions"]:
            k=(row["paper"],row["id"],row["format"])
            if k in preds:
                raise io.AuditError("duplicate block comparison cell")
            preds[k]=row
    used=sum(io.read(location(i)/"allocation.json")["seconds"] for i in range(-1,n))
    if used>CAP:
        raise io.AuditError("aggregate allocation exceeded authority")
    io.save(ROOT/"results.json",dict(metrics=summarize(public,scoring,preds),allocation_seconds=used,
                                    fresh_predictions=list(preds.values()),writer_updates=writers))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("freeze","launch","monitor","audit","report"))
    p.add_argument("--block",type=int,default=-1)
    args=p.parse_args()
    if args.action in ("freeze","report"):
        globals()[args.action]()
    else:
        globals()[args.action](args.block)
