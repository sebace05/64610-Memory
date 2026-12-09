"""Report the complete, audited held-out comparison without further inference."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory.qasper_reader_budget_report import intervals
from scripts.analyze_qasper_replication import rescore_upstream

ROOT = Path(__file__).resolve().parent
FORMATS = ("prose", "json")


def verify():
    packet = ROOT/"packet"
    study = io.read(packet/"manifest.json")
    public = io.read(packet/"public.json")
    result=io.read(ROOT/"results.json")
    rubric=io.read(packet/"scoring.json")["fresh"]
    expected={(p,r["id"],fmt) for p,rows in rubric.items() for r in rows for fmt in FORMATS}
    preds={(r["paper"],r["id"],r["format"]):r for r in result["fresh_predictions"]}
    if len(preds)!=len(result["fresh_predictions"]) or set(preds)!=expected:
        raise io.AuditError("fresh response matrix is incomplete")
    scores,gold={},{}
    abstention=Counter()
    false_abstention=Counter()
    wins=Counter()
    grouped=defaultdict(lambda: defaultdict(list))
    for pid,rows in rubric.items():
        for row in rows:
            key=row["id"]
            gold[key]={"answers":row["aliases"]}
            scores[key]={}
            for fmt in FORMATS:
                prediction=preds[pid,key,fmt]["prediction"]
                score=q.grade(prediction,row["aliases"])
                scores[key][fmt]=dict(prediction=prediction,**score)
                abstained=q.normalize_answer(prediction)=="unanswerable"
                if row["group"]=="abstention":
                    abstention[fmt]+=abstained
                if row["group"]=="primary":
                    false_abstention[fmt]+=abstained
            values={fmt:100*scores[key][fmt]["f1"] for fmt in FORMATS}
            gap=values["json"]-values["prose"]
            grouped[row["group"]][pid].append(dict(**values,difference=gap))
            if row["group"]=="primary":
                wins["tie" if abs(gap)<1e-12 else "json" if gap>0 else "prose"]+=1
    upstream=rescore_upstream(scores,gold)
    if upstream["predictions"]!=study["fresh_reader_calls"]:
        raise io.AuditError("score replay coverage differs")
    metrics={}
    for group,by_paper in grouped.items():
        strata={pid:public["papers"][pid]["stratum"] for pid in by_paper}
        metrics[group]=dict(papers=len(by_paper),questions=sum(map(len,by_paper.values())),
                            estimates=intervals(by_paper,strata))
    if metrics!=result["metrics"]:
        raise io.AuditError("reported aggregates differ from score replay")
    updates=result["writer_updates"]
    if len(updates)!=study["writer_updates"] or any(r["tokens"]>1024 for r in updates):
        raise io.AuditError("writer chain coverage or hard cap differs")
    final={(r["paper"],r["format"]):r["tokens"] for r in updates}
    if len(final)!=2*study["retained"]:
        raise io.AuditError("missing final notebook")
    usage={}
    for fmt in FORMATS:
        this=[r for r in updates if r["format"]==fmt]
        readouts=[r for r in preds.values() if r["format"]==fmt]
        usage[fmt]=dict(
            median_final_tokens=median(v for (_,f),v in final.items() if f==fmt),
            max_final_tokens=max(v for (_,f),v in final.items() if f==fmt),
            mean_final_tokens=mean(v for (_,f),v in final.items() if f==fmt),
            fallbacks=sum(r["fallback"] for r in this), updates=len(this),
            writer_calls=sum(r["attempts"] for r in this),
            writer_input_tokens=sum(r["input_tokens"] for r in this),
            writer_output_tokens=sum(r["output_tokens"] for r in this),
            reader_input_tokens=sum(r["input_tokens"] for r in readouts),
            reader_output_tokens=sum(r["output_tokens"] for r in readouts),
            writer_unit_seconds=sum(r["unit_seconds"] for r in this),
            writer_generation_seconds=sum(r["generation_seconds"] for r in this),
            reader_generation_seconds=sum(r["generation_seconds"] for r in readouts),
        )
    io.save(ROOT/"independent-verification.json",
            dict(upstream=upstream,primary_question_wins=wins,abstentions=abstention,
                 false_abstentions=false_abstention,usage=usage,
                 results_sha256=io.sha(ROOT/"results.json")))


if __name__=="__main__":
    verify()
