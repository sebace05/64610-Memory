"""Freeze or run the two serial native-question blocks using the audited A10 runner."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean, median
import shutil
import sys

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory.qasper_reader_budget_report import intervals
from scripts.analyze_qasper_replication import rescore_upstream
from screen import ROOT, OLD, HANDOFF, VERSION

sys.path.insert(0,str(OLD.resolve()))
# The predecessor's runtime logic stays byte-identical. Only paths, study
# identity and aggregate cap change.
import modal_runner as engine

PACKET=ROOT/"packet"
FROZEN=ROOT/"runtime"
FORMATS=("prose","json")


def freeze():
    source_plan=io.read(OLD/"runtime/plan.json")
    if (source_plan["launcher_sha256"]!=io.sha(OLD/"modal_runner.py") or
            source_plan["source_files"]!=engine.files(OLD/"runtime/worker")):
        raise io.AuditError("verified predecessor runtime is unavailable")
    study=io.read(PACKET/"manifest.json")
    if any(io.sha(PACKET/n)!=sha for n,sha in study["packet_hashes"].items()):
        raise io.AuditError("native comparison packet differs")
    worker=FROZEN/"worker"
    worker.mkdir(parents=True,exist_ok=False)
    src=OLD/"runtime/worker"
    shutil.copytree(src/"game_memory",worker/"game_memory",ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("manifest.json","public.json"):
        shutil.copyfile(PACKET/name,worker/name)
    for name in ("writer.safetensors","reader.safetensors","replication_worker.py"):
        shutil.copyfile(src/name,worker/name)
    plan={**source_plan,"max_seconds":study["proposed_cap_seconds"],
          "plan_sha256":io.sha(PACKET/"manifest.json"),"source_files":engine.files(worker),
          "protocol_driver_sha256":io.sha(__file__),"namespace":VERSION}
    io.save(FROZEN/"plan.json",plan)
    print("Runtime plan SHA-256",io.sha(FROZEN/"plan.json"))


def setup():
    plan=io.read(FROZEN/"plan.json")
    if plan["protocol_driver_sha256"]!=io.sha(__file__) or plan["namespace"]!=VERSION:
        raise io.AuditError("approved launch or scoring workflow differs")
    engine.ROOT=ROOT
    engine.PACKET=PACKET
    engine.HANDOFF=HANDOFF
    engine.FROZEN=FROZEN
    engine.CAP=plan["max_seconds"]
    engine.location=lambda n: ROOT/(f"{VERSION}-calibration" if n<0 else f"{VERSION}-block-{n:02d}")
    return plan


def paired(scoring, public, predictions):
    expected={(p,row["id"],f) for p,rows in scoring["fresh"].items() for row in rows for f in FORMATS}
    by_id={(r["paper"],r["id"],r["format"]):r for r in predictions}
    if len(by_id)!=len(predictions) or set(by_id)!=expected:
        raise io.AuditError("missing or duplicate cells in native comparison")
    cells={}
    abstain=Counter()
    scored,gold={},{}
    for p,items in scoring["fresh"].items():
        if len(items)!=2 or {r["group"] for r in items}!={"explanation","numeric"}:
            raise io.AuditError("expected two distinct question types on every paper")
        metrics={}
        for row in items:
            group=row["group"]
            qid=row["id"]
            if qid in scored:
                raise io.AuditError("repeat question ID")
            scored[qid],gold[qid]={},dict(answers=row["aliases"])
            for f in FORMATS:
                prediction=by_id[p,qid,f]["prediction"]
                result=q.grade(prediction,row["aliases"])
                scored[qid][f]=dict(prediction=prediction,**result)
                metrics[f"{group}_{f}"]=100*result["f1"]
                abstain[f"{group}_{f}"]+=q.normalize_answer(prediction)=="unanswerable"
            metrics[group+"_gap"]=metrics[group+"_json"]-metrics[group+"_prose"]
        metrics["interaction"]=metrics["explanation_gap"]-metrics["numeric_gap"]
        cells[p]=[metrics]
    verification=rescore_upstream(scored,gold)
    if verification["predictions"]!=len(expected):
        raise io.AuditError("independent scoring coverage differs")
    strata={p:public["papers"][p]["stratum"] for p in cells}
    return dict(metrics=intervals(cells,strata),papers=len(cells),false_abstentions=abstain,
                independent_scoring=verification,paper_cells=cells)


def report():
    dataset=io.read(PACKET/"manifest.json")
    if any(io.sha(PACKET/n)!=sha for n,sha in dataset["packet_hashes"].items()):
        raise io.AuditError("dataset digest mismatch at scoring")
    base=ROOT/"results.json"
    if not base.exists():
        engine.report()
    raw=io.read(base)
    if len(raw["writer_updates"])!=dataset["writer_updates"] or any(
            row["tokens"]>1024 for row in raw["writer_updates"]):
        raise io.AuditError("notebook coverage or budget differs")
    review=paired(io.read(PACKET/"scoring.json"),io.read(PACKET/"public.json"),raw["fresh_predictions"])
    interaction=review["metrics"]["interaction"]
    manuscript=["# Native QASPER question-type comparison at 1,024 tokens","",
                f"The evaluation covered {review['papers']} papers with one original explanation and one original numeric question apiece.",
                "",
                "| Question type | Prose F1 | JSON F1 | JSON minus prose | Paired 95% interval |",
                "| --- | ---: | ---: | ---: | ---: |"]
    for g in ("explanation","numeric"):
        vals=review["metrics"]
        gap=vals[g+"_gap"]
        manuscript.append(f"| {g.title()} | {vals[g+'_prose']['estimate_pp']:.2f} | {vals[g+'_json']['estimate_pp']:.2f} | "
                          f"{gap['estimate_pp']:+.2f} | [{gap['lower95_pp']:+.2f}, {gap['upper95_pp']:+.2f}] |")
    manuscript.extend(["",
       f"The primary difference between the two gaps was **{interaction['estimate_pp']:+.2f} F1 points** "
       f"with a paired paper-resampled 95% interval of [{interaction['lower95_pp']:+.2f}, {interaction['upper95_pp']:+.2f}].",
       "",
       f"Total A10 allocation including calibration and shutdown was {raw['allocation_seconds']/3600:.2f} hours. "
       f"The independent scorer reproduced {review['independent_scoring']['predictions']} fresh F1 values.",
       "",
       "The result applies to papers with both native question types and source-supported answers. The smaller paper count limits precision."])
    review.update(allocation_seconds=raw["allocation_seconds"],results_sha256=io.sha(base))
    if not (ROOT/"question-type-results.json").exists():
        io.save(ROOT/"question-type-results.json",review)
    elif io.read(ROOT/"question-type-results.json")!=review:
        raise io.AuditError("existing comparison report is inconsistent")
    if not (ROOT/"report.md").exists():
        with (ROOT/"report.md").open("x") as f:
            f.write("\n".join(manuscript)+"\n")
    print("\n".join(manuscript),flush=True)


def run():
    engine.authority()
    study=io.read(PACKET/"manifest.json")
    for stage in range(-1,len(study["blocks"])):
        folder=engine.location(stage)
        if (folder/"audited.json").is_file():
            continue
        if not folder.exists():
            engine.launch(stage)
        if not (folder/"call-reference.json").is_file():
            raise io.AuditError("unresolved earlier submission; review before any further launch")
        if not (folder/"raw/outcome.json").is_file():
            engine.monitor(stage)
        engine.audit(stage)
    report()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("freeze","run","report"))
    args=parser.parse_args()
    if args.action=="freeze":
        freeze()
    else:
        setup()
        globals()[args.action]()
