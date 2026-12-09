"""QA dev check for writer selection, disjoint from the fixed 1,024-token evaluation.

The DPO writer chosen by teacher-fact recall on the six validation papers lost F1 on
the fixed evaluation with Liam's reader (JSON 13.5 vs 19.4): it used about half the
notebook budget, and teacher-fact recall never rewarded extra source detail. Writers
are now compared by reader F1 on a dev cohort: the next clean QASPER training papers
in the cohort's own rank order, excluding the writer cohort and both evaluation sets.

Each candidate writes greedy chains over the dev papers (first drafts batched; an
update whose first draft is rejected goes through the runtime checked writer, with
feedback retries, as in the evaluation; a draft that repeats a 24-token span is
treated as over budget, since in the evaluation it runs to the 10,240-token cap).
Liam's reader, held fixed, then answers every dev question on each final notebook.
Questions reach only the reader; aliases stay in the local scoring file.
"""
from pathlib import Path
import os
import re
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path.cwd()))  # Local CLI only; a sealed packet copy comes first.
from game_memory import evaluation_io as io
from game_memory import checked_paper_memory as checked, paper_memory as paper
from game_memory import qasper_reader_finetune as reader
from game_memory.components import Generation, MemoryContext
from offset_checkpoint import FORMATS, HARD
import writer_rl as rl
import writer_train as wt

ROOT = wt.ROOT
WORK = ROOT/"writer-dev-v1"
DEV_PAPERS = 32
RETRY_TOKENS = 1280
REPLICATION = ROOT.parent/"qasper-1024-heldout-replication"
LIAM_READER = REPLICATION/"runtime"/"worker"/"reader.safetensors"
LIAM_WRITER = REPLICATION/"runtime"/"worker"/"writer.safetensors"
CANDIDATES = {
    "liam-writer": LIAM_WRITER,
    "dpo-v1e2": ROOT/"writer-rl-v1"/"train-dpo"/"run"/"raw"/"epoch-2.safetensors",
    "stock": None,
    "stock-rft": ROOT/"writer-rl-stock"/"train-rft"/"run"/"raw"/"epoch-1.safetensors",
    "stock-dpo": ROOT/"writer-rl-stock"/"train-dpo"/"run"/"raw"/"epoch-2.safetensors",
    # QA-reward round from the DPO writer, selected here by dev F1.
    "qa-dpo-e1": ROOT/"writer-rl-qa"/"train-dpo"/"run"/"raw"/"epoch-1.safetensors",
    "qa-dpo-e2": ROOT/"writer-rl-qa"/"train-dpo"/"run"/"raw"/"epoch-2.safetensors",
    "qa-rft-e1": ROOT/"writer-rl-qa"/"train-rft"/"run"/"raw"/"epoch-1.safetensors",
    "qa-rft-e2": ROOT/"writer-rl-qa"/"train-rft"/"run"/"raw"/"epoch-2.safetensors",
}
STARTUP, DEV_SECONDS, SHUTDOWN = 300, 7200, 60


def freeze_cohort(count=DEV_PAPERS, out=None, taken=()):
    """Next clean papers in the writer cohort's rank order; questions public, aliases local.

    `taken` names earlier cohort files whose papers are excluded too (the QA training papers
    come after the dev papers in the same order)."""
    import cohort as builder
    sys.path.insert(0, str(Path.cwd()))
    from scripts.qasper_notebook_diagnosis import reference_answers
    from game_memory import qasper_pilot_sample as sample
    frozen = dict(io.read(ROOT/"cohort.json")["papers"])
    for path in taken:
        frozen.update(io.read(path)["papers"])
    provisional, eligible, *_ = builder.eligible_papers()
    replication = {p for b in io.read(REPLICATION/"runtime"/"worker"/"manifest.json")["blocks"] for p in b["papers"]}
    seen = dict(titles=set(), bodies=set(), anchors=set(), qids=set())
    for pid in frozen:
        e = provisional[pid]
        seen["titles"].add(sample.normalized(e["title"]))
        seen["bodies"].add(e["normalized_source_sha256"])
        seen["anchors"].update(e["anchors"])
        seen["qids"].update(e["qids"])
    native = sample.load_training(builder.NATIVE)
    papers, scoring = {}, {}
    for pid in eligible:
        if len(papers) == count:
            break
        e = provisional[pid]
        if pid in frozen or pid in replication:
            continue
        if (sample.normalized(e["title"]) in seen["titles"] or e["normalized_source_sha256"] in seen["bodies"]
                or set(e["anchors"]) & seen["anchors"] or set(e["qids"]) & seen["qids"]):
            continue
        seen["titles"].add(sample.normalized(e["title"]))
        seen["bodies"].add(e["normalized_source_sha256"])
        seen["anchors"].update(e["anchors"])
        seen["qids"].update(e["qids"])
        questions, gold = [], []
        for x in native[pid]["qas"]:
            refs, kind = reference_answers(x)
            label = "abstention" if kind == "unanswerable" else "mixed" if "unanswerable" in kind.split("/") else "primary"
            if label == "primary":
                refs = list(dict.fromkeys(refs+[re.sub(r"\bBIBREF\d+\b", "", a).strip()
                                                for a in refs if re.search(r"\bBIBREF\d+\b", a)]))
            questions.append(dict(id=x["question_id"], input=x["question"]))
            gold.append(dict(id=x["question_id"], aliases=refs, group=label))
        papers[pid] = dict(chunks=e["chunks"], source_sha256=e["source_sha256"], questions=questions)
        scoring[pid] = gold
    if len(papers) != count:
        raise io.AuditError("not enough clean papers")
    out = Path(out) if out else WORK
    out.mkdir(exist_ok=False)
    name = "dev" if out == WORK else "extra"
    io.save(out/f"{name}-cohort.json", dict(papers=papers, rank_version=builder.VERSION,
        cohort_sha256=io.sha(ROOT/"cohort.json"), excluded_cohorts={str(t): io.sha(t) for t in taken}))
    io.save(out/f"{name}-scoring.json", scoring)
    counts = {g: sum(r["group"] == g for v in scoring.values() for r in v) for g in ("primary", "mixed", "abstention")}
    print(f"Dev cohort: {len(papers)} papers, questions {counts}.")


class Live:
    """Model handle for the runtime checked writer: first response cached, later ones generated."""
    def __init__(self, model, tok, device, first):
        self.model, self.tok, self.device, self.first, self.calls = model, tok, device, first, []
        self.count_tokens = lambda s: len(tok.encode(s, add_special_tokens=False))

    def _overlong(self, draft):
        # A looping draft runs to the cap in the evaluation; extend it past the budget so it is rejected.
        text = draft["text"]
        while draft["loop"] and self.count_tokens(text) <= HARD:
            text += "\n"+draft["text"]
        return text

    def generate(self, messages, *, purpose):
        if self.first is not None:
            draft, self.first = self.first, None
        else:
            ids = self.tok.apply_chat_template([dict(role=m.role, content=m.content) for m in messages],
                                               tokenize=True, add_generation_prompt=True)
            draft, = rl.drafts(self.model, self.tok, [list(ids)], sample=False, device=self.device, cap=RETRY_TOKENS)
        self.calls.append(dict(tokens=draft["tokens"], eos=draft["eos"], loop=draft["loop"]))
        return Generation(self._overlong(draft), 1, draft["tokens"], 0.)


def dev_chains(model, tok, papers, device, deadline, clock=time.monotonic):
    """Greedy chains: batched first drafts, checked-writer retries for rejected updates."""
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    writers = {f: paper.writer_for(f, checked.AUTO_PROMPT_VERSION) for f in FORMATS}
    keys = [(p, f) for p in sorted(papers) for f in FORMATS]
    state = {k: writers[k[1]].empty() for k in keys}
    updates = []
    for i in range(max(len(v["chunks"]) for v in papers.values())):
        if clock() >= deadline:
            raise TimeoutError("dev chains reached their time allowance")
        live = [k for k in keys if i < len(papers[k[0]]["chunks"])]
        prompts = [tok.encode(rl.fitmod._prompt(tok, writers[f], state[p, f], papers[p]["chunks"][i], HARD),
                              add_special_tokens=False) for p, f in live]
        first = rl.drafts(model, tok, prompts, sample=False, device=device)
        for (p, f), draft in zip(live, first):
            chunk, previous = papers[p]["chunks"][i], state[p, f]
            memory = rl.stored(f, previous, chunk, draft, count)
            calls = [dict(tokens=draft["tokens"], eos=draft["eos"], loop=draft["loop"])]
            if memory is None:
                handle = Live(model, tok, device, draft)
                result = writers[f].update(previous, chunk, MemoryContext(HARD), handle)
                memory, calls = result.memory, handle.calls
                # Same marker the replication audit uses; an update accepted after feedback is not a fallback.
                fallback = "memory_fallback:previous_valid_memory" in result.events
            else:
                fallback = False
            state[p, f] = memory
            updates.append(dict(paper=p, format=f, chunk_index=i, calls=calls, fallback=fallback,
                                stored_tokens=count(memory)))
    return state, updates


def zero_lora(model):
    import torch
    with torch.no_grad():
        for name, param in model.named_parameters():
            if name.endswith(".b"):
                param.zero_()


def run_dev(packet, out, commit):
    """Modal entry: one candidate writer's dev chains, then Liam's reader on every dev question."""
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        import torch
        model, tok, device, gpu = rl._model(packet, dict(plan, source_adapter_sha256=None), train=False)
        if plan["writer_adapter_sha256"] is None:
            zero_lora(model)
        else:
            if io.sha(packet/"writer.safetensors") != plan["writer_adapter_sha256"]:
                raise io.AuditError("candidate writer differs from the plan")
            reader.load_adapter(model, packet/"writer.safetensors")
        cohort = io.read(packet/"dev-cohort.json")["papers"]
        io.save(out/"entry.json", dict(device=gpu, candidate=plan["candidate"]))
        commit()
        notes, updates = dev_chains(model, tok, cohort, device, began+plan["execution_seconds"]-600)
        io.save(out/"notes.json", {f"{p}/{f}": s for (p, f), s in notes.items()})
        io.save(out/"writer-updates.json", updates)
        commit()
        if io.sha(packet/"reader.safetensors") != plan["reader_adapter_sha256"]:
            raise io.AuditError("reader differs from the plan")
        reader.load_adapter(model, packet/"reader.safetensors")
        model.eval()
        template = io.read(packet/"template.json")["template"]
        answers = []
        with torch.inference_mode():
            for pid, row in sorted(cohort.items()):
                for question in row["questions"]:
                    for fmt in FORMATS:
                        result = reader._generate(model, tok, template, dict(context=notes[pid, fmt],
                                                                             question=question["input"]))
                        answers.append(dict(paper=pid, id=question["id"], format=fmt, prediction=result["prediction"],
                                            input_tokens=result["input_tokens"], output_tokens=result["output_tokens"]))
        io.save(out/"answers.json", answers)

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def freeze(authorization, only=None):
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    public = io.read(REPLICATION/"runtime"/"worker"/"public.json")
    plans = {}
    for name, adapter in CANDIDATES.items():
        if only is not None and name not in only:
            continue
        body, _ = rl._body(WORK/name, source="stock")
        shutil.copy2(ROOT/"writer_dev.py", body/"writer_dev.py")
        shutil.copy2(WORK/"dev-cohort.json", body/"dev-cohort.json")
        shutil.copy2(LIAM_READER, body/"reader.safetensors")
        io.save(body/"template.json", dict(template=public["template"]))
        if adapter is not None:
            shutil.copy2(adapter, body/"writer.safetensors")
        plans[name] = rl._seal(body, dict(study="qasper-writer-dev-qa-v1", scope="writer-dev-qa", candidate=name,
            writer_adapter_sha256=io.sha(adapter) if adapter else None, reader_adapter_sha256=io.sha(LIAM_READER),
            reader="Liam's 1,024-token reader (fixed)", source_adapter_sha256=None,
            dev_cohort_sha256=io.sha(WORK/"dev-cohort.json")), authorization, STARTUP+DEV_SECONDS+SHUTDOWN)
    print(f"Frozen {len(plans)} dev candidates, {STARTUP+DEV_SECONDS+SHUTDOWN} A10 seconds cap each.")
    return plans


def score():
    from collections import defaultdict
    from game_memory import longbench_qasper as q
    from game_memory import qasper_reader_budget_report as reporting
    gold = io.read(WORK/"dev-scoring.json")
    results = {}
    for name in CANDIDATES:
        raw = WORK/name/"run"/"raw"
        if not (raw/"answers.json").exists():
            continue
        answers = {(a["paper"], a["id"], a["format"]): a for a in io.read(raw/"answers.json")}
        updates = io.read(raw/"writer-updates.json")
        notes = io.read(raw/"notes.json")
        count = lambda s: len(s.split())
        cells = defaultdict(lambda: defaultdict(list))
        for pid, rows in gold.items():
            for row in rows:
                for fmt in FORMATS:
                    pred = answers[pid, row["id"], fmt]["prediction"]
                    cells[row["group"]][pid].append({fmt: 100.*q.grade(pred, row["aliases"])["f1"]} |
                                                    {"abstained": float(q.normalize_answer(pred) == "unanswerable")})
        summary = {}
        for group, by_paper in cells.items():
            for fmt in FORMATS:
                rows = {p: [{"f1": r[fmt]} for r in v if fmt in r] for p, v in by_paper.items()}
                rows = {p: v for p, v in rows.items() if v}
                n = sum(map(len, rows.values()))
                if n:
                    summary[f"{group}/{fmt}"] = dict(questions=n, f1=sum(r["f1"] for v in rows.values() for r in v)/n)
        results[name] = dict(summary=summary,
            fallbacks={f: sum(u["fallback"] for u in updates if u["format"] == f) for f in FORMATS},
            loops=sum(c["loop"] for u in updates for c in u["calls"]), calls=sum(len(u["calls"]) for u in updates),
            median_final_tokens={f: sorted(u["stored_tokens"] for u in updates if u["format"] == f
                                           and u["chunk_index"] == max(x["chunk_index"] for x in updates
                                                                      if x["paper"] == u["paper"]))[len(gold)//2]
                                 for f in FORMATS})
    io.save(WORK/"results.json", results)
    for name, r in results.items():
        print(name, {k: (v["questions"], round(v["f1"], 2)) for k, v in sorted(r["summary"].items())},
              "fallbacks", r["fallbacks"], "loops", r["loops"], "calls", r["calls"], "median final tokens", r["median_final_tokens"])


if __name__ == "__main__":
    if sys.argv[1:] == ["cohort"]:
        freeze_cohort()
    elif len(sys.argv) == 3 and sys.argv[1] == "extra-cohort":
        # QA-reward training papers: after the dev papers, disjoint from the cohort, dev and evaluations.
        freeze_cohort(int(sys.argv[2]), ROOT/"writer-rl-qa", taken=(WORK/"dev-cohort.json",))
    elif len(sys.argv) == 3 and sys.argv[1] == "freeze":
        freeze(sys.argv[2], only={n for n in CANDIDATES if not n.startswith("qa-")})
    elif len(sys.argv) == 3 and sys.argv[1] == "freeze-qa":
        freeze(sys.argv[2], only={n for n in CANDIDATES if n.startswith("qa-")})
    elif sys.argv[1:] == ["score"]:
        score()
    else:
        sys.exit("usage: writer_dev.py cohort|freeze AUTHORIZATION|score")
