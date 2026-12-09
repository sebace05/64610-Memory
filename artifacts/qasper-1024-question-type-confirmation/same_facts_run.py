"""Freeze, launch and audit the reader-only stage after the native-pair stage."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import shutil
import sys

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q, model_runtime as runtime
from game_memory.qasper_reader_budget_report import intervals
from scripts.analyze_qasper_replication import rescore_upstream
from check_same_facts import MECHANISM, PARENT, ROOT
from same_facts_worker import BUDGETS, FORMATS, check_roster, replay

sys.path.insert(0,str(PARENT.resolve()))
import modal_runner as engine

PACKET = MECHANISM/"frozen-excerpts-v1"
FROZEN = ROOT/"same-facts-runtime"
NATIVE = ROOT/"runtime"
NAMESPACE = "qasper-1024-same-facts-v1"
ALLOCATION = ROOT/NAMESPACE
CAP_SECONDS = 1800


def frozen_input():
    manifest = io.read(PACKET/"manifest.json")
    proof = io.read(ROOT/"same-facts-preflight.json")
    if (proof["packet_manifest_sha256"] != io.sha(PACKET/"manifest.json")
            or proof["cases"] != manifest["calls"]
            or proof["gpu_cap_seconds"] != manifest["requested_max_allocation_seconds"]
            or manifest["requested_max_allocation_seconds"] != CAP_SECONDS
            or any(io.sha(PACKET/name) != sha for name, sha in manifest["files"].items())):
        raise io.AuditError("same-facts freeze differs from the reviewed packet")
    return manifest


def freeze():
    manifest = frozen_input()
    native = io.read(NATIVE/"plan.json")
    if native["launcher_sha256"] != io.sha(PARENT/"modal_runner.py"):
        raise io.AuditError("predecessor A10 launcher changed")
    if native["source_files"] != engine.files(NATIVE/"worker"):
        raise io.AuditError("predecessor frozen sources changed")
    worker = FROZEN/"worker"
    worker.mkdir(parents=True, exist_ok=False)
    shutil.copytree(NATIVE/"worker/game_memory", worker/"game_memory",
                    ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("manifest.json","public.json"):
        shutil.copyfile(PACKET/name, worker/name)
    shutil.copyfile(NATIVE/"worker/reader.safetensors", worker/"reader.safetensors")
    shutil.copyfile(ROOT/"same_facts_worker.py", worker/"replication_worker.py")
    if io.sha(worker/"reader.safetensors") != manifest["reader_adapter_sha256"]:
        raise io.AuditError("reader adapter differs from frozen same-facts plan")
    plan = dict(native, max_seconds=CAP_SECONDS, namespace=NAMESPACE,
                plan_sha256=io.sha(PACKET/"manifest.json"), source_files=engine.files(worker),
                protocol_driver_sha256=io.sha(__file__), worker_source_sha256=io.sha(ROOT/"same_facts_worker.py"),
                predecessor_plan_sha256=io.sha(NATIVE/"plan.json"),
                input_proof_sha256=io.sha(ROOT/"same-facts-preflight.json"))
    io.save(FROZEN/"plan.json", plan)
    print("Same-facts runtime plan SHA-256", io.sha(FROZEN/"plan.json"))


def read_runtime():
    plan = io.read(FROZEN/"plan.json")
    expected = dict(max_seconds=CAP_SECONDS, namespace=NAMESPACE,
                    plan_sha256=io.sha(PACKET/"manifest.json"), source_files=engine.files(FROZEN/"worker"),
                    protocol_driver_sha256=io.sha(__file__), worker_source_sha256=io.sha(ROOT/"same_facts_worker.py"),
                    predecessor_plan_sha256=io.sha(NATIVE/"plan.json"),
                    launcher_sha256=io.sha(PARENT/"modal_runner.py"),
                    input_proof_sha256=io.sha(ROOT/"same-facts-preflight.json"))
    if any(plan[k] != v for k, v in expected.items()):
        raise io.AuditError("same-facts runtime differs from the frozen execution plan")
    return plan


def verify_predecessor():
    from screen import VERSION
    result = io.read(ROOT/"question-type-results.json")
    if result["results_sha256"] != io.sha(ROOT/"results.json"):
        raise io.AuditError("native result is not independently verified")
    study = io.read(ROOT/"packet/manifest.json")
    runs = [ROOT/f"{VERSION}-calibration", *(ROOT/f"{VERSION}-block-{i:02d}"
                      for i in range(len(study["blocks"])))]
    seconds = []
    for run in runs:
        proof_paths = list(run.glob("shutdown-*/verified.json"))
        if len(proof_paths) != 1:
            raise io.AuditError("native stage shutdown is not verified uniquely")
        proof = io.read(proof_paths[0])
        receipt = io.read(run/"allocation.json")
        if (proof["app_id"]!=io.read(run/"app-reference.json")["app_id"]
                or proof["state"]!="stopped" or proof["tasks"]!=0 or not receipt["complete"]
                or not receipt["cap_respected"] or not (run/"audited.json").exists()):
            raise io.AuditError("native stage is not complete and stopped")
        seconds.append(receipt["seconds"])
    total = sum(seconds)
    if abs(result["allocation_seconds"]-total)>1e-6 or total>io.read(NATIVE/"plan.json")["max_seconds"]:
        raise io.AuditError("native stage aggregate accounting differs")
    return total


def block_settings(number):
    plan = read_runtime()
    authority = FROZEN/"authority.json"
    approval = io.read(authority)
    if (number!=0 or approval["runtime_plan_sha256"]!=io.sha(FROZEN/"plan.json")
            or approval["approved_seconds"]!=CAP_SECONDS or not approval["instruction"].strip()):
        raise io.AuditError("explicit authorization required for the frozen reader-only stage")
    used = verify_predecessor()
    return ALLOCATION, dict(**plan, block=0, run_id=NAMESPACE, allocation_cap=CAP_SECONDS,
                 worker_timeout=CAP_SECONDS-engine.STARTUP-engine.SHUTDOWN, prior_seconds=used,
                 authority_sha256=io.sha(authority))


def summarize(public, references, predictions):
    expected = {(r["qid"],r["density"],r["format"]) for r in public["cases"]}
    if set(predictions) != expected or {qid for qid, _, _ in expected} != set(references):
        raise io.AuditError("same-facts scoring coverage differs")
    cells, scored, abstentions = defaultdict(list), {}, Counter()
    for qid, row in references.items():
        scores={}
        scored[qid]={}
        for density in BUDGETS:
            for fmt in FORMATS:
                item=predictions[qid,density,fmt]
                if item["paper"]!=row["paper"]:
                    raise io.AuditError("same-facts paper identity differs at scoring")
                arm=f"{density}/{fmt}"
                prediction=item["prediction"]
                result=q.grade(prediction,row["aliases"])
                scored[qid][arm]=dict(prediction=prediction,**result)
                scores[arm]=100*result["f1"]
                abstentions[arm]+=q.normalize_answer(prediction)=="unanswerable"
            scores[density+"_gap"]=scores[f"{density}/json"]-scores[f"{density}/prose"]
        scores["interaction"]=scores["compact_gap"]-scores["expanded_gap"]
        cells[row["paper"]].append(scores)
    verification = rescore_upstream(scored,{qid:dict(answers=r["aliases"]) for qid,r in references.items()})
    if verification["predictions"]!=len(expected):
        raise io.AuditError("independent same-facts score replay coverage differs")
    strata={r["paper"]:r["stratum"] for r in references.values()}
    return dict(metrics=intervals(cells,strata),false_abstentions=abstentions,
                independent_scoring=verification,questions=len(references),papers=len(cells))


def report():
    manifest = frozen_input()
    plan = read_runtime()
    allocation = io.read(ALLOCATION/"allocation.json")
    outcome = io.read(ALLOCATION/"raw/outcome.json")
    hardware = io.read(ALLOCATION/"raw/model.json")
    proof_paths = list(ALLOCATION.glob("shutdown-*/verified.json"))
    if len(proof_paths)!=1:
        raise io.AuditError("same-facts shutdown is not verified uniquely")
    shutdown = io.read(proof_paths[0])
    events = ALLOCATION/"raw/reader.jsonl"
    if (not outcome["complete"] or outcome["block"]!=0 or outcome["manifest_sha256"]!=plan["plan_sha256"]
        or outcome["reader_events_sha256"]!=io.sha(events) or hardware["gpu"]!=q.GPU
        or hardware["revision"]!=runtime.REVISION or not allocation["cap_respected"]
        or not allocation["complete"] or outcome["worker_seconds"]>allocation["seconds"]
        or shutdown["state"]!="stopped" or shutdown["tasks"]!=0
        or shutdown["app_id"]!=io.read(ALLOCATION/"app-reference.json")["app_id"]):
        raise io.AuditError("same-facts runtime checks failed")
    tokenizer = runtime.cached_tokenizer(PARENT/"handoff/model-snapshot"/runtime.REVISION)
    public = io.read(PACKET/"public.json")
    check_roster(public, manifest)
    predictions = replay(public,manifest,tokenizer,events)
    result = summarize(public,io.read(PACKET/"local-scoring.json"),predictions)
    used = verify_predecessor()+allocation["seconds"]
    if used>io.read(NATIVE/"plan.json")["max_seconds"]+CAP_SECONDS:
        raise io.AuditError("both stages exceeded authorized aggregate allocation")
    result.update(predictions=list(predictions.values()),allocation_seconds=allocation["seconds"],
                  aggregate_allocation_seconds=used,manifest_sha256=plan["plan_sha256"])
    out = ALLOCATION/"results.json"
    if not out.exists():
        io.save(out,result)
    elif io.read(out)!=result:
        raise io.AuditError("existing same-facts report is inconsistent")
    lines=["# Same source facts in prose and JSON","",
           f"The frozen reader answered {result['questions']} questions from {result['papers']} papers in all four conditions.",
           "",
           "| Rendering length | Prose F1 | JSON F1 | JSON minus prose | Paired 95% interval |",
           "| --- | ---: | ---: | ---: | ---: |"]
    metrics = result["metrics"]
    for d in BUDGETS:
        diff=metrics[d+"_gap"]
        lines.append(f"| {d.title()} | {metrics[d+'/prose']['estimate_pp']:.2f} | "
                     f"{metrics[d+'/json']['estimate_pp']:.2f} | {diff['estimate_pp']:+.2f} | "
                     f"[{diff['lower95_pp']:+.2f}, {diff['upper95_pp']:+.2f}] |")
    gap=metrics["interaction"]
    lines += ["",f"The compact-minus-expanded change in the JSON advantage was **{gap['estimate_pp']:+.2f} F1 points** "
                  f"with a paired 95% interval of [{gap['lower95_pp']:+.2f}, {gap['upper95_pp']:+.2f}].","",
              "Both formats presented the same source statements and fact order. Compact and expanded versions also differ in how they spell out source labels.",
              "",f"This reader-only stage used {allocation['seconds']/60:.2f} A10 allocation minutes. "
                 f"The scorer reproduced all {result['independent_scoring']['predictions']} scores."]
    if not (ALLOCATION/"report.md").exists():
        with (ALLOCATION/"report.md").open("x") as f:
            f.write("\n".join(lines)+"\n")
    print("\n".join(lines),flush=True)


def run():
    block_settings(0)
    engine.FROZEN = FROZEN
    engine.block_settings = block_settings
    engine.location = lambda _: ALLOCATION
    if not ALLOCATION.exists():
        engine.launch(0)
    if not (ALLOCATION/"call-reference.json").is_file():
        raise io.AuditError("earlier same-facts submission is unresolved")
    if not (ALLOCATION/"raw/outcome.json").exists():
        engine.monitor(0)
    report()


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("freeze","run","report"))
    globals()[parser.parse_args().action]()
