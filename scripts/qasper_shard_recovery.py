"""Resolve a complete study without repeating successful or unknown inference."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys
import tempfile
import time
import zipfile

from game_memory import evaluation_io as io
from scripts import qasper_writer_reliability as study


def prepared_retry(original,attempt,shards):
    packet=original/"packet"; parent=io.read(original/"plan.json")
    old=study.verify(packet,parent["manifest_sha256"])
    attempt.mkdir(exist_ok=False)
    target=attempt/"packet";target.mkdir()
    shutil.copytree(packet/"source",target/"source")
    for k,idx in enumerate(shards):
        shutil.copyfile(packet/f"shard-{idx:02d}.json",target/f"shard-{k:02d}.json")
    shutil.copyfile(original/"labels.json",attempt/"labels.json")
    m={**old,"shards":len(shards),"retry_shards":shards,"original_manifest":parent["manifest_sha256"],
       "files":{str(p.relative_to(target)):io.sha(p) for p in sorted(target.rglob("*")) if p.is_file()}}
    io.save(target/"manifest.json",m)
    io.save(attempt/"plan.json",{**parent,"run_id":attempt.name,"manifest_sha256":io.sha(target/"manifest.json")})


def classify(attempt, ids):
    outcomes=io.read(attempt/"outcomes.json")
    receipt=io.read(attempt/"raw/collection-receipt.json")["files"]
    if not any(io.read(p)["tasks"]==0 for p in attempt.glob("shutdown-*/verified.json")):
        raise io.AuditError("original allocation must be stopped")
    success={}; retry=[]
    for item in outcomes:
        n=item["shard"];name=f"{n:02d}";raw=attempt/"raw"/name
        for file in raw.iterdir():
            if io.sha(file)!=receipt[name+"/"+file.name]:raise io.AuditError("corrupt collection")
        status=io.read(raw/"status.json")
        if item.get("success") and status["complete"] and (raw/"units.zip").is_file():
            success[ids[n]]=raw
        elif (not status["complete"] and status["delegated_calls"]==0 and not status["completed_units"]
              and not (raw/"model.json").exists() and "actual NVIDIA A10" in status.get("error","")
              and io.read(raw/"runtime-cache.json")["runtime"]["gpu"]=="NVIDIA A10G"):
            retry.append(ids[n])
        else:
            raise io.AuditError("unresolved outcome; no automated repeat: "+str(item))
    if len(success)+len(retry)!=len(ids):raise io.AuditError("incomplete shard outcomes")
    return success,retry


def ensure(original):
    if (original/"resolved.json").is_file():return
    while not (original/"raw/collection-receipt.json").exists():time.sleep(4)
    ids=list(range(io.read(original/"packet/manifest.json")["shards"]))
    good,remaining=classify(original,ids); attempts=[original]
    for generation in range(1,12):
        if not remaining:break
        attempt=original.parent/(original.name+f"-place{generation}")
        if not attempt.exists():prepared_retry(original,attempt,remaining)
        if not (attempt/"reservation.json").exists():study.launch(attempt)
        if not (attempt/"raw/collection-receipt.json").exists():
            collect_export(attempt)
        recovered,remaining=classify(attempt,remaining)
        good.update(recovered);attempts.append(attempt)
    if remaining:raise io.AuditError(f"no A10 for {remaining} after documented replacements")
    if set(good)!=set(ids):raise io.AuditError("missing logical shards")
    if len(attempts)>1:
        view=original/"verified";raw=view/"raw";raw.mkdir(parents=True,exist_ok=True)
        for name in ("packet","labels.json","plan.json"):
            link=view/name
            if not link.exists():link.symlink_to((original/name).resolve())
        shutdown=next(attempts[-1].glob("shutdown-*/verified.json")).parent
        if not (view/shutdown.name).exists():(view/shutdown.name).symlink_to(shutdown.resolve())
        for idx,directory in good.items():
            link=raw/f"{idx:02d}"
            if not link.exists():link.symlink_to(directory.resolve())
        io.save(raw/"collection-receipt.json",dict(files={f"{idx:02d}/"+f.name:io.sha(f)
                for idx,directory in good.items() for f in directory.iterdir() if f.is_file()}))
    io.save(original/"resolved.json",dict(logical_shards=len(ids),attempts=[p.name for p in attempts],
        raw_shards={i:str(p) for i,p in sorted(good.items())},zero_generation_placement_rejections=sum(
         len([r for r in io.read(a/"outcomes.json") if "error" in r]) for a in attempts)))
    print("Resolved",original.name,len(ids),"shards",len(attempts),"allocations",flush=True)


def effective(root):
    return root/"verified" if (root/"verified/raw/collection-receipt.json").exists() else root


def finish_complete_export(root):
    """Recover a lost end-of-list acknowledgement after every successful shard was downloaded."""
    raw=root/"raw";out=root/"outcomes.json"
    if not out.is_file() or not raw.is_dir() or (raw/"collection-receipt.json").exists():return False
    outcomes=io.read(out)
    if not outcomes or not all(v.get("success") for v in outcomes):return False
    if not any(io.read(f)["tasks"]==0 for f in root.glob("shutdown-*/verified.json")):return False
    spec=io.read(root/"packet/manifest.json")
    if len(outcomes)!=spec["shards"]:return False
    for i in range(spec["shards"]):
        path=raw/f"{i:02d}"
        if not path.is_dir() or {p.name for p in path.iterdir()}!={"units.zip","model.json","runtime-cache.json","status.json"}:return False
        jobs=io.read(root/"packet"/f"shard-{i:02d}.json")["jobs"]
        status=io.read(path/"status.json")
        if not status["complete"] or status["completed_units"]!=[j["unit_id"] for j in jobs]:return False
        io.read(path/"model.json");io.read(path/"runtime-cache.json")
        with zipfile.ZipFile(path/"units.zip") as z:
            if z.testzip() is not None:return False
            if len(z.namelist())!=5*len(jobs):return False
            for j in jobs:
                prefix="units/"+j["unit_id"]+"/"; checks=json.loads(z.read(prefix+"completion.json"))["files"]
                expected={"events.jsonl","assessments.jsonl","writes.jsonl","summary.json"}
                if set(checks)!=expected or any(sha256(z.read(prefix+k)).hexdigest()!=v for k,v in checks.items()):return False
    io.save(raw/"collection-receipt.json",dict(namespace=root.name+"/export",recovery="Confirmed original return codes, zero runners, all exports, ZIP CRCs and per-unit completion digests locally.",
        files={str(f.relative_to(raw)):io.sha(f) for f in sorted(raw.rglob("*")) if f.is_file()}))
    return True


def download_export(root,plan):
    """Collect immutable exports in parallel; retain any interrupted download separately."""
    raw=root/"raw";raw.mkdir(exist_ok=True)
    volume=study.runtime.sdk(plan).Volume.from_name(plan["results_volume"],create_if_missing=False)
    ns=root.name+"/export"
    entries=[e for e in volume.iterdir(ns,recursive=True) if e.type.name=="FILE"]
    if not entries:raise io.AuditError("no exported evidence")
    def copy(entry):
        rel=Path(entry.path).relative_to(ns)
        if ".." in rel.parts:raise io.AuditError("unsafe path")
        dst=raw/rel;dst.parent.mkdir(exist_ok=True,parents=True)
        if dst.is_file() and dst.stat().st_size==entry.size:return
        work=root/"download-attempts";work.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=work,delete=False) as stream:
            for b in volume.read_file(entry.path):stream.write(b)
            tmp=Path(stream.name)
        if tmp.stat().st_size!=entry.size:raise io.AuditError("incomplete transfer")
        if dst.exists():dst.rename(work/(rel.parent.name+"-"+dst.name+"-partial"))
        tmp.rename(dst)
    with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(copy,entries))
    files={str(f.relative_to(raw)):io.sha(f) for f in sorted(raw.rglob("*")) if f.is_file()}
    if set(files)!={str(Path(e.path).relative_to(ns)) for e in entries}:raise io.AuditError("export inventory differs")
    io.save(raw/"collection-receipt.json",dict(namespace=ns,files=files))


def collect_export(root):
    """Preserve complete exports; zero-call pre-weight rejections have no model traces to fetch."""
    modal=study.runtime.sdk(io.read(root/"plan.json"))
    manifest=io.read(root/"packet/manifest.json")
    def observe(index):
        call=modal.FunctionCall.from_id(io.read(root/f"call-{index:02d}.json")["call_id"])
        try:
            if call.get()!=index:raise io.AuditError("wrong shard response")
        except Exception as exc:
            for _ in range(30):
                graph=call.get_call_graph()
                if graph and graph[0].status.name in ("SUCCESS","FAILURE","TERMINATED","TIMEOUT"):break
                time.sleep(1)
            else:raise
            return dict(shard=index,error=repr(exc))
        return dict(shard=index,success=True)
    if not (root/"outcomes.json").exists():
        with ThreadPoolExecutor(max_workers=manifest["shards"]) as pool:
            outcomes=list(pool.map(observe,range(manifest["shards"])))
        io.save(root/"outcomes.json",outcomes)
    if not any(io.read(f)["tasks"]==0 for f in root.glob("shutdown-*/verified.json")):
        study.transport.shutdown_verified(root)
    plan=io.read(root/"plan.json")
    if not finish_complete_export(root):download_export(root,plan)
    try:classify(root,list(range(manifest["shards"])))
    except Exception:
        study.transport.collect_namespace(plan,root.name+"/work",root/"failed-work")
        raise


def run_stage(root):
    if (root/"resolved.json").exists():return
    if not (root/"reservation.json").exists():study.launch(root)
    if not (root/"raw/collection-receipt.json").exists():collect_export(root)
    ensure(root)


def recover_unregistered(root, app_id):
    """Re-launch only if the original app stopped before registering any function."""
    plan=io.read(root/"plan.json"); sdk=study.runtime.sdk(plan)
    record=root/"failed-launch-verification.json"
    if (root/"app-reference.json").exists() or list(root.glob("call-*.json")):
        raise io.AuditError("registered app or function call exists")
    app=sdk.App.lookup(app_id); info=app.info(refresh=True)
    state=info.lifecycle.state.value
    if info.app_id!=app_id or state!="stopped" or info.functions or info.servers:
        raise io.AuditError("cannot establish zero calls on initial allocation")
    volume=sdk.Volume.from_name(plan["results_volume"],create_if_missing=False)
    for prefix in ("work","export"):
        try: entries=list(volume.iterdir(root.name+"/"+prefix,recursive=True))
        except sdk.exception.NotFoundError:entries=[]
        if entries:raise io.AuditError("remote work exists")
    proof=dict(app_id=app_id,state=state,functions=0,runners=0,calls=0,
               stopped_utc=info.lifecycle.stopped_at.isoformat(),verified_utc=study.now())
    io.save(record,proof)
    study.launch(root,reservation_name="reservation-after-unregistered-app.json")
    run_stage(root)


if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=len(sys.argv)-1) as pool:
        list(pool.map(ensure,map(Path,sys.argv[1:])))
