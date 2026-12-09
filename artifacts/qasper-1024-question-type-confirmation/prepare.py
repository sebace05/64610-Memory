"""Freeze the reviewed native QASPER question pairs for authorization."""
from collections import Counter
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory import model_runtime as runtime, paper_memory as memory
from game_memory import qasper_pilot_sample as sample
from scripts.qasper_notebook_diagnosis import reference_answers
from screen import ROOT, OLD, HANDOFF, NATIVE, VERSION

def prepare():
    queue_path = ROOT/"native-review-queue-v3.json"
    review_path = ROOT/"reviewed-pairs-v1.json"
    queue = io.read(queue_path)["candidates"]
    reviews = io.read(review_path)
    if not reviews or not set(reviews)<=set(queue):
        raise io.AuditError("no verified native pair roster")
    roster = {p:queue[p] for p in reviews}
    # SCROLLS development can contain repeated question rows for one body.
    # scout.py reconciles them by source fingerprint. Revalidate that here.
    from scout import reconcile_protection
    if reconcile_protection(roster):
        raise io.AuditError("selected paper overlaps the protected split or is ambiguous")
    if len({r["scrolls_body_sha256"] for r in roster.values()})!=len(roster):
        raise io.AuditError("duplicate protected source identity")
    dev_path = NATIVE.with_name("qasper-dev-v0.3.json")
    native = {"train":sample.load_training(NATIVE),"validation":io.read(dev_path)}
    tokenizer = runtime.cached_tokenizer(HANDOFF/"model-snapshot"/runtime.REVISION)

    def count(text):
        return len(tokenizer.encode(text, add_special_tokens=False))

    old_public=io.read(OLD/"packet/public.json")
    old_manifest=io.read(OLD/"packet/manifest.json")
    old_references=io.read(OLD/"packet/scoring.json")
    index=io.read(HANDOFF/"handoff/budget-1024.json")
    if set(roster)&set(old_public["papers"]):
        raise io.AuditError("already evaluated paper")
    for k,expected in old_manifest["adapters"].items():
        if io.sha(HANDOFF/index[k+"_adapter"])!=expected:
            raise io.AuditError("inconsistent adapter")
    chosen_ids=set()
    papers,questions,gold,proof={},{},{},{}
    for pid,(ep,np,explanation,numeric_anchor,mode) in sorted(reviews.items()):
        row=roster[pid]
        source,_=sample.render_article(native[row["split"]][pid])
        sha=q.text_sha(source)
        if not (sha not in {v["source_sha256"] for v in papers.values()} and numeric_anchor in source):
            raise io.AuditError("repeat source or numeric witness does not match "+pid)
        n=count(source)
        if not 1024<n<=16384:
            raise io.AuditError("unexpected source size "+pid)
        band="1025-4096" if n<=4096 else "4097-8192" if n<=8192 else "8193-16384"
        chunks=memory.chunk_text(source,2048,count)
        if "".join(chunks)!=source or any(count(c)>2048 for c in chunks):
            raise io.AuditError("source chunk identity or cap differs")
        papers[pid]=dict(chunks=chunks, source_sha256=sha, source_tokens=n, stratum=band)
        questions[pid],gold[pid]=[],[]
        for group,prefix in (("explanation",ep),("numeric",np)):
            fits=[r for r in row["candidates"] if r["id"].startswith(prefix)]
            if len(fits)!=1:
                raise io.AuditError("missing or ambiguous reviewed question "+pid)
            selected=fits[0]
            qid=selected["id"]
            official=[r for r in native[row["split"]][pid]["qas"] if r["question_id"]==qid]
            if (qid in chosen_ids or len(official)!=1 or official[0]["question"].strip()!=selected["question"].strip()
                    or reference_answers(official[0])[0]!=selected["aliases"]):
                raise io.AuditError(f"native scoring/question identity differs for {pid} and {qid}")
            chosen_ids.add(qid)
            questions[pid].append(dict(id=qid,input=official[0]["question"]))
            gold[pid].append(dict(id=qid,aliases=selected["aliases"],group=group))
        proof[pid]=dict(split=row["split"], rationale=explanation,
                        numeric_anchor=numeric_anchor, numeric_mode=mode, sc_body=row["scrolls_body_sha256"])

    blocks=[dict(papers=[],source_chunks=0) for _ in range(2)]
    for pid, paper in sorted(papers.items(),key=lambda r:(-len(r[1]["chunks"]),r[0])):
        block=min(blocks,key=lambda z:z["source_chunks"])
        block["papers"].append(pid)
        block["source_chunks"]+=len(paper["chunks"])
    for block in blocks:
        block["writer_updates"]=2*block["source_chunks"]
        block["fresh_reader_calls"]=4*len(block["papers"])
    updates=sum(b["writer_updates"] for b in blocks)
    reads=sum(b["fresh_reader_calls"] for b in blocks)
    calibration=len(old_public["calibration"])
    prior=sum(io.read(p)["seconds"] for p in OLD.glob("*block-*/allocation.json"))
    prior_chunks=sum(b["source_chunks"] for b in old_manifest["blocks"])
    estimate=prior/prior_chunks*(updates/2) + io.read(next(OLD.glob("*calibration/allocation.json")))["seconds"]
    cap=3600*math.ceil((1.65*estimate+720*len(blocks)+600)/3600)
    packet=ROOT/"packet"
    packet.mkdir(exist_ok=False)
    public={k:old_public[k] for k in ("revision","model","budget","template","calibration")}
    public.update(papers=papers,questions=questions)
    io.save(packet/"public.json",public)
    io.save(packet/"scoring.json",dict(fresh=gold,calibration=old_references["calibration"]))
    io.save(packet/"source-review.json",proof)
    study=dict(study=VERSION, writer_prompt=old_manifest["writer_prompt"],reader_prompt=old_manifest["reader_prompt"],
          decoding=old_manifest["decoding"],adapters=old_manifest["adapters"],gpu="NVIDIA A10",concurrency=1,
          writer_updates=updates,fresh_reader_calls=reads,calibration_reader_calls=calibration,
          max_generations=3*updates+reads+calibration,retained=len(papers),
          estimated_allocation_seconds=estimate,proposed_cap_seconds=cap,
          source_papers_by_split=Counter(r["split"] for r in proof.values()),
          source_length_strata=Counter(v["stratum"] for v in papers.values()),
          source_reviews_sha256=io.sha(review_path),queue_sha256=io.sha(queue_path),blocks=blocks,
          preparer_sha256=io.sha(__file__),cohort_sha256=io.digest({k:v["source_sha256"] for k,v in papers.items()}),
          packet_hashes={p.name:io.sha(p) for p in packet.iterdir()},
          primary="Paper-average (JSON minus prose token F1 on explanation) minus (JSON minus prose token F1 on numeric), in F1 points.",
          statistics=dict(bootstrap_unit="paper",strata="rendered source lengths",resamples=10000,seed=0,
                          interval_percent=95))
    io.save(packet/"manifest.json",study)
    print({k:study[k] for k in ("retained","writer_updates","fresh_reader_calls","max_generations","estimated_allocation_seconds","proposed_cap_seconds","source_length_strata","source_papers_by_split","blocks")})


if __name__=="__main__":
    prepare()
