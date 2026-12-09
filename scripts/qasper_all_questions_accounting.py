"""Replay raw prompts and accepted notebook chains and measure the completed diagnostic."""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from game_memory import evaluation_io as io
from game_memory import model_runtime as runtime
from scripts import qasper_grounded_review as gr
from scripts import qasper_shard_recovery as shards
from scripts import qasper_writer_reliability as study


def audit(root, tok):
    effective=shards.effective(root)
    manifest,summaries,writes,responses,timings,workers=study.audit(effective,tokenizer=tok)
    if len(timings)!=len(summaries):raise io.AuditError("missing unit time")
    ids={row["job"]["unit_id"]:row["job"] for row in summaries}
    usage=defaultdict(Counter)
    for row in responses:
        stats=usage[row["purpose"]]
        stats.update(calls=1,input_tokens=row["input_tokens"],output_tokens=row["output_tokens"],
                     generation_seconds=row["elapsed_seconds"])
    unit_times=defaultdict(Counter)
    for row in timings:
        stats=unit_times[ids[row["unit_id"]]["kind"]]
        stats.update(units=1,end_to_end_seconds=row["end_to_end_seconds"])
    info=io.read(root/"resolved.json");stops=[];begins=[]
    for attempt in info["attempts"]:
        d=root.parent/attempt
        begins.append(io.read(d/"reservation.json")["utc"])
        stops.extend(io.read(path)["service_stopped_utc"] for path in d.glob("shutdown-*/verified.json"))
    recorded=dict(stage=manifest["stage"],jobs=manifest["jobs"],physical=dict(usage),units=dict(unit_times),
        repairs=sum(v["repair_calls"] for v in writes),fallbacks=sum(any("memory_fallback" in x for x in v["update_events"]) for v in writes),
        accepted_steps=len(writes),stored_tokens_median=median([v["stored_tokens"] for v in writes]) if writes else None,
        stored_tokens_max=max([v["stored_tokens"] for v in writes],default=0),worker_seconds=sum(workers),
        start_utc=min(begins),stop_utc=max(stops),elapsed_seconds=(datetime.fromisoformat(max(stops))-datetime.fromisoformat(min(begins))).total_seconds(),
        placement_rejections=info["zero_generation_placement_rejections"],unregistered_stopped_apps=int((root/"failed-launch-verification.json").exists()),
        units_verified=len(summaries),independent_prompt_recounts=len(responses),revision=runtime.REVISION)
    return recorded


def available():
    dest=gr.ROOT/"audits";dest.mkdir(exist_ok=True);tok=runtime.cached_tokenizer(study.TOKENIZER)
    for root in sorted(gr.ROOT.glob("qasper-allq-*")):
        if "-place" in root.name or not (root/"resolved.json").is_file():continue
        out=dest/(root.name+".json")
        if out.exists():continue
        data=audit(root,tok);io.save(out,data)
        print(root.name,data["units_verified"],data["independent_prompt_recounts"],flush=True)


if __name__=="__main__":available()
