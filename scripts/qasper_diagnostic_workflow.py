"""Complete the blinded evidence reviews before opening reader predictions in either cohort."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import time

from game_memory import evaluation_io as io
from scripts import qasper_grounded_review as gr
from scripts import qasper_fresh_confirmation as fresh
from scripts.qasper_shard_recovery import run_stage


def isolated_stage(root):
    # Each SDK launch uses a process-global output manager and app lifecycle.
    subprocess.run([sys.executable,"-m","scripts.qasper_diagnostic_workflow","stage",str(root)],check=True)


def wait_for(path):
    while not path.exists():time.sleep(3)


def cohort(is_fresh):
    suffix="fresh-" if is_fresh else ""
    writer,control=(fresh.FW,fresh.FC) if is_fresh else (gr.W,gr.C)
    blind=fresh.FB if is_fresh else None
    rank=gr.ROOT/f"qasper-allq-{suffix}ranked-r01"
    support=gr.ROOT/f"qasper-allq-{suffix}support-r01"
    answers=gr.ROOT/f"qasper-allq-{suffix}answers-r01"
    wait_for(writer/"resolved.json")
    if blind:wait_for(blind/"resolved.json")
    bundle=io.read(control/"evaluation-only.json") if is_fresh else gr.evidence_data()
    if not (rank/"plan.json").exists():gr.prepare_ranked(rank,writer,control,bundle,blind)
    if not (support/"plan.json").exists():gr.prepare_support(support,writer,bundle,blind)
    with ThreadPoolExecutor(max_workers=2) as pool:
        scored=pool.submit(isolated_stage,rank)
        isolated_stage(support)
        if not (support/"sealed.json").exists():
            try:gr.seal_support(support)
            except io.AuditError:
                if not (support/"malformed.json").exists():raise
                print("Manual evidence review needed",support,flush=True)
                wait_for(support/"reviewed-corrections.json");gr.seal_support(support)
        scored.result()
    wait_for(control/"resolved.json")
    extra=[rank]
    if not is_fresh:
        wait_for(gr.D/"resolved.json")
        extra.append(gr.D)
    if not (answers/"plan.json").exists():gr.prepare_answers(answers,writer,control,support,extra,bundle,blind)
    isolated_stage(answers)
    print("Finished semantic answer review",answers.name,flush=True)


if __name__=="__main__":
    if sys.argv[1:2]==["stage"]:
        from pathlib import Path
        run_stage(Path(sys.argv[2]))
    else:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(cohort,[False,True]))
