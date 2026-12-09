"""Writer swap on the fixed 1,024-token evaluation: the selected on-policy writer, Liam's reader.

The 1,024-token held-out replication (artifacts/qasper-1024-heldout-replication) ran
Liam's writer and reader adapters over 27 papers in three blocks. This study reruns
the same frozen worker packet (code, prompts, papers, questions, reader adapter,
decoding limits) and changes only writer.safetensors to the DPO writer chosen on the
validation papers (writer-rl-v1/train-dpo, epoch 2). None of the 27 papers is in the
writer's training or validation cohort. Holding the reader fixed isolates the writer;
that reader was trained on Liam's writer's notebooks, so any mismatch favors Liam.

Questions reach only the reader stage of the frozen worker; gold aliases stay in the
local scoring packet and are read only by `score`.
"""
from pathlib import Path
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent
REPLICATION = HERE.parent/"qasper-1024-heldout-replication"
WORK = HERE/"writer-swap-v1"
WRITER = HERE/"writer-rl-v1"/"train-dpo"/"run"/"raw"
STARTUP, BLOCK_SECONDS, SHUTDOWN = 300, 6000, 60


def run(packet, out, commit):
    """Modal entry: one replication block with the swapped writer, sealed like the other writer jobs."""
    import os
    import time
    import traceback
    import zipfile
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    from game_memory import evaluation_io as io
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))
    try:
        if not Path(io.__file__).is_relative_to(packet):
            raise ImportError("base image shadowed the frozen replication modules")
        plan = io.read(packet/"plan.json")
        if any(io.sha(packet/n) != h for n, h in plan["payload_sha256"].items()):
            raise io.AuditError("payload bytes changed")
        authority = io.read(packet/"authority.json")
        if authority["plan_sha256"] != io.sha(packet/"plan.json") or authority["aggregate_seconds"] != plan["allocation_seconds"]:
            raise io.AuditError("launch authority does not match the frozen plan")
        outcome["block"] = plan["block"]
        from replication_worker import worker
        worker(packet, out/"work", plan["block"], began+plan["execution_seconds"]-90, commit)
        outcome["complete"] = True
    except BaseException as trouble:
        outcome["error"] = dict(type=type(trouble).__name__, reason=str(trouble))
        (out/"error.txt").write_text(traceback.format_exc())
    finally:
        io.save(out/"outcome.json", dict(outcome, worker_seconds=time.monotonic()-began))
        with zipfile.ZipFile(out/"bundle.zip", "x", zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(out.iterdir()):
                if path.is_file() and path.name != "bundle.zip":
                    bundle.write(path, path.name)
        commit()
    return io.sha(out/"bundle.zip")


def freeze(authorization, work=None, reader_path=None, study="qasper-1024-writer-swap-v1"):
    """One packet per replication block: the frozen worker with the writer (and optionally reader) replaced."""
    work = WORK if work is None else Path(work)
    sys.path[:0] = [str(HERE), str(Path.cwd())]
    from game_memory import evaluation_io as io
    import writer_rl as rl
    import writer_train as wt
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    run_dir = WRITER.parent
    wt.collected(run_dir)
    selection = io.read(WRITER/"selection.json")
    if selection["chosen_epoch"] != rl.select(io.read(WRITER/"history.json"))["epoch"] or \
            io.sha(WRITER/selection["adapter"]) != selection["adapter_sha256"]:
        raise io.AuditError("selected writer adapter differs from its run")
    frozen = REPLICATION/"runtime"/"worker"
    original = io.read(frozen/"manifest.json")
    manifest_papers = {p for b in original["blocks"] for p in b["papers"]}
    package = io.read(wt.PACKAGE/"manifest.json")
    if manifest_papers & (set(package["train_papers"]) | set(package["validation_papers"])):
        raise io.AuditError("an evaluation paper is in the writer's training cohort")
    plans = []
    for block in range(len(original["blocks"])):
        body = work/f"block-{block}"/"packet"
        shutil.copytree(frozen, body, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(WRITER/selection["adapter"], body/"writer.safetensors")
        adapters = dict(original["adapters"], writer=selection["adapter_sha256"])
        if reader_path is not None:
            shutil.copy2(reader_path, body/"reader.safetensors")
            adapters["reader"] = io.sha(reader_path)
        manifest = dict(original, study=study, adapters=adapters)
        (body/"manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True)+"\n")
        shutil.copy2(Path(__file__), body/"writer_swap.py")
        plans.append(rl._seal(body, dict(study=study, scope="writer-swap-eval", block=block,
            papers=original["blocks"][block]["papers"], writer_adapter_sha256=selection["adapter_sha256"],
            writer_run=str(run_dir.relative_to(HERE)), writer_epoch=selection["chosen_epoch"],
            reader_adapter_sha256=adapters["reader"], liam_writer_adapter_sha256=original["adapters"]["writer"],
            liam_reader_adapter_sha256=original["adapters"]["reader"],
            replication_manifest_sha256=io.sha(frozen/"manifest.json"), source_adapter_sha256=None),
            authorization, STARTUP+BLOCK_SECONDS+SHUTDOWN))
    print(f"Frozen {len(plans)} swap blocks over {len(manifest_papers)} evaluation papers, "
          f"{STARTUP+BLOCK_SECONDS+SHUTDOWN} A10 seconds cap each.")
    return plans


def score(work=None):
    """Replay every swapped block with the frozen code, grade against the local aliases, pair with Liam's run."""
    work = WORK if work is None else Path(work)
    packet = work/"block-0"/"packet"
    sys.path[:0] = [str(packet), str(REPLICATION)]
    for module in tuple(sys.modules):
        if module == "game_memory" or module.startswith("game_memory."):
            del sys.modules[module]
    from collections import defaultdict
    from game_memory import evaluation_io as io, longbench_qasper as q, model_runtime as runtime
    from game_memory import qasper_reader_budget_report as reporting
    from replication_worker import replay_writers, reader_cases, replay_readers, FORMATS
    if not Path(io.__file__).is_relative_to(packet):
        raise ImportError("scoring must use the frozen replication modules")
    tok = runtime.cached_tokenizer(REPLICATION/"handoff"/"model-snapshot"/runtime.REVISION)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    public = io.read(packet/"public.json")
    scoring = io.read(REPLICATION/"packet"/"scoring.json")
    ours, writers, notes = {}, [], {}
    for block in range(3):
        root = work/f"block-{block}"
        study = io.read(root/"packet"/"manifest.json")
        raw = root/"run"/"raw"
        if not io.read(raw/"outcome.json")["complete"]:
            raise io.AuditError(f"block {block} did not complete")
        states, rows = replay_writers(public, study, block, raw/"work"/"units", tok, count=count)
        writers.extend(rows)
        notes.update({f"{p}/{f}": s for (p, f), s in states.items()})
        cases = list(reader_cases(public, study, block, states))
        for key, row in replay_readers(cases, public["template"], tok, study["adapters"]["reader"],
                                       raw/"work"/"reader.jsonl").items():
            ours[key] = row
    liam = {(r["paper"], r["id"], r["format"]): r for r in io.read(REPLICATION/"results.json")["fresh_predictions"]}
    liam_writers = io.read(REPLICATION/"results.json")["writer_updates"]
    cells = defaultdict(list)
    for pid, group in scoring["fresh"].items():
        for row in group:
            for fmt in FORMATS:
                key = (pid, row["id"], fmt)
                f1 = {name: 100.*q.grade(preds[key]["prediction"], row["aliases"])["f1"]
                      for name, preds in (("swap", ours), ("liam", liam))}
                abstain = {name: q.normalize_answer(preds[key]["prediction"]) == "unanswerable"
                           for name, preds in (("swap", ours), ("liam", liam))}
                cells[row["group"], fmt].append((pid, dict(swap=f1["swap"], liam=f1["liam"],
                    difference=f1["swap"]-f1["liam"], swap_abstained=abstain["swap"], liam_abstained=abstain["liam"])))
    metrics = {}
    for (group, fmt), rows in sorted(cells.items()):
        by_paper = defaultdict(list)
        for pid, cell in rows:
            by_paper[pid].append({k: cell[k] for k in ("swap", "liam", "difference")})
        strata = {pid: public["papers"][pid]["stratum"] for pid in by_paper}
        metrics[f"{group}/{fmt}"] = dict(questions=len(rows), papers=len(by_paper),
            swap_abstentions=sum(c["swap_abstained"] for _, c in rows),
            liam_abstentions=sum(c["liam_abstained"] for _, c in rows),
            estimates=reporting.intervals(by_paper, strata))

    def writer_stats(rows):
        out = {}
        for fmt in FORMATS:
            r = [x for x in rows if x["format"] == fmt]
            out[fmt] = dict(updates=len(r), fallbacks=sum(x["fallback"] for x in r), calls=sum(x["attempts"] for x in r),
                            output_tokens=sum(x["output_tokens"] for x in r),
                            generation_seconds=round(sum(x["generation_seconds"] for x in r), 1))
        return out
    result = dict(metrics=metrics, writers=dict(swap=writer_stats(writers), liam=writer_stats(liam_writers)),
                  predictions=[dict(r, paper=k[0], id=k[1], format=k[2]) for k, r in sorted(ours.items())],
                  writer_updates=writers, final_notebooks=notes,
                  allocation_seconds=sum(io.read(work/f"block-{b}"/"run"/"allocation.json")["seconds"] for b in range(3)))
    io.save(work/"results.json", result)
    for name, m in metrics.items():
        e = m["estimates"]
        print(name, m["questions"], {k: round(v["estimate_pp"], 2) for k, v in e.items()},
              "diff95", [round(e["difference"]["lower95_pp"], 2), round(e["difference"]["upper95_pp"], 2)],
              "abstain swap/liam", m["swap_abstentions"], m["liam_abstentions"])
    print(json.dumps(result["writers"], indent=1))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "freeze":
        freeze(sys.argv[2])
    elif sys.argv[1:] == ["score"]:
        score()
    elif len(sys.argv) == 4 and sys.argv[1] == "freeze-pair":
        # The selected writer with its matched reader (writer_pair.py), pair against Liam's pair.
        freeze(sys.argv[2], work=HERE/"pair-eval-v1", reader_path=Path(sys.argv[3]), study="qasper-1024-pair-v1")
    elif sys.argv[1:] == ["score-pair"]:
        score(HERE/"pair-eval-v1")
    else:
        sys.exit("usage: writer_swap.py freeze AUTHORIZATION|score")
