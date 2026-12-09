"""On-policy writer data and preference tuning from the selected SFT writer (v1 epoch 2).

SFT plateaued (writer-sft-v1, -v2): greedy drafts loop until the output cap, and from
the model's own previous notebooks the writer copies the notebook forward. Neither
occurs in the teacher's text, so imitation never sees them. Following rejection-
sampling fine-tuning and DPO on self-generated drafts (LongReward pairs, ReMemR1-
style step rewards):

1. sample: the writer runs its own greedy chains over the training papers, as the
   evaluation does without feedback retries (v1 repeated identical drafts after
   feedback); at each update it also draws K sampled drafts. One A10 job per shard.
2. score (CPU): a draft is valid when the runtime v4 checker accepts it on its own,
   it stopped with EOS (no repeated REPEAT-token span, within DRAFT_TOKENS), and it
   is not a verbatim copy when the teacher added facts at that chunk. Valid drafts
   rank by new-fact coverage plus previous-fact retention against the teacher's
   facts for that chunk (the package's content-word rule).
3. train: from the v1 epoch-2 adapter, arm "rft" fine-tunes on the best valid draft
   per update; arm "dpo" optimizes DPO (best valid draft vs a failed one, or a valid
   one at least MARGIN lower) plus NLL on the chosen draft. Every epoch, and the
   starting adapter, is checked on the writer's own greedy chains for the six
   validation papers; selection is fewest failed updates, then mean coverage and
   retention.

No QASPER question, answer or evidence field is read; teacher facts come from the
question-blind package.
"""
import json
import os
from pathlib import Path
import random
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path.cwd()))  # Local CLI only; a sealed packet copy comes first.
from game_memory import evaluation_io as io, model_runtime as runtime
from game_memory import checked_paper_memory as checked, paper_memory as paper
from game_memory import qasper_reader_finetune as reader, qasper_writer_finetune as fitmod
from game_memory.components import MemoryContext
from offset_checkpoint import FORMATS, FULL, HARD
import writer_train as wt

ROOT = wt.ROOT
WORK = ROOT/"writer-rl-v1"
VERSION = "qasper-writer-onpolicy-v1"
SOURCE = "v1-epoch-2"
# Starting writers and their work directories. Stock Qwen never looped in the draft checks;
# the loops came with SFT on teacher text, so the same recipe also runs from stock weights.
SOURCES = {"v1-epoch-2": WORK, "stock": ROOT/"writer-rl-stock", "dpo-v1e2": ROOT/"writer-rl-qa",
           "mix": ROOT/"writer-rl-mix"}
# The QA round starts from the selected DPO writer. Downstream, its notebooks were the easiest to answer from
# (dev F1 30-34 when the answer is present) but held the answer least often (JSON 39% vs Liam's 69%).
ADAPTERS = {"dpo-v1e2": WORK/"train-dpo"/"run"/"raw"/"epoch-2.safetensors"}
QA_WEIGHT = 2.
# Mixed round: the QA round found the DPO writer's own drafts too uniformly compact to explore answer-keeping
# notebooks, so stock Qwen is also sampled at the DPO writer's own chain states (same prompts, longer drafts).
LENGTH_WEIGHT = .5
SHARDS = 6
K = 3
TEMPERATURE, TOP_P, TOP_K = .7, .8, 20  # Qwen3-Instruct-2507 recommended sampling.
DRAFT_TOKENS = 1040  # A longer draft cannot be stored under the 1,024-token notebook.
REPEAT = 24  # A repeated 24-token span marks a loop; v1 loops repeated whole lines.
BATCH = 18
BATCH_TOKENS = 48000  # rows x (prompt + draft cap); 18 rows of ~3.5k-token prompts ran out of A10G memory.
MARGIN = .25
BETA, NLL_WEIGHT = .1, 1.
ARMS = dict(rft=dict(epochs=2, learning_rate=5e-5), dpo=dict(epochs=2, learning_rate=2e-5))
SEED = 0
STARTUP, SAMPLE_SECONDS, TRAIN_SECONDS, SHUTDOWN = 300, 9000, 12000, 60


# ---- generation ---------------------------------------------------------------

def repeat_stop(start, span=REPEAT):
    """Per-row stop once a generated span repeats; records the generated length at the hit."""
    import torch
    from transformers import StoppingCriteria

    class Repeats(StoppingCriteria):
        def __init__(self):
            self.seen, self.at = None, None

        def __call__(self, input_ids, scores, **kwargs):
            if self.seen is None:
                self.seen, self.at = [set() for _ in range(len(input_ids))], [None]*len(input_ids)
            made = input_ids.shape[1]-start
            if made >= span:
                for b, row in enumerate(input_ids[:, -span:].tolist()):
                    key = tuple(row)
                    if self.at[b] is None and key in self.seen[b]:
                        self.at[b] = made
                    self.seen[b].add(key)
            return torch.tensor([a is not None for a in self.at], device=input_ids.device)
    return Repeats()


def batches(prompts, cap, batch=BATCH, budget=BATCH_TOKENS):
    """Index groups of similar-length prompts within the row and token budgets."""
    order, groups = sorted(range(len(prompts)), key=lambda i: len(prompts[i])), []
    for i in order:
        if groups and len(groups[-1]) < batch and (len(groups[-1])+1)*(len(prompts[i])+cap) <= budget:
            groups[-1].append(i)
        else:
            groups.append([i])
    return groups


def drafts(model, tok, prompts, *, sample, device, batch=BATCH, cap=DRAFT_TOKENS):
    """One draft per prompt, stopped at EOS, a repeated span, or the draft cap."""
    import torch
    from transformers import StoppingCriteriaList
    settings = (dict(do_sample=True, temperature=TEMPERATURE, top_p=TOP_P, top_k=TOP_K) if sample else
                dict(do_sample=False, temperature=None, top_p=None, top_k=None))
    out, pad = [None]*len(prompts), tok.pad_token_id
    for index in batches(prompts, cap, batch):
        group = [prompts[i] for i in index]
        width = max(map(len, group))
        ids = torch.tensor([[pad]*(width-len(p))+p for p in group], device=device)
        mask = torch.tensor([[0]*(width-len(p))+[1]*len(p) for p in group], device=device)
        stop = repeat_stop(width)
        with torch.inference_mode():
            made = model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=cap, eos_token_id=wt.EOS,
                                  pad_token_id=pad, use_cache=True, stopping_criteria=StoppingCriteriaList([stop]),
                                  **settings)
        for b, seq in enumerate(made[:, width:].tolist()):
            end = next((k for k, t in enumerate(seq) if t in wt.EOS), None)
            hit = stop.at[b] if stop.at else None
            loop = hit is not None and (end is None or end >= hit)
            body = seq[:hit] if loop else seq if end is None else seq[:end]
            out[index[b]] = dict(text=tok.decode(body, skip_special_tokens=True), tokens=len(body),
                                 eos=not loop and end is not None, loop=loop, sampled=sample)
    return out


def stored(fmt, previous, chunk, draft, count):
    """The evaluation outcome of a draft: the stored notebook if the checker accepts it alone, else None."""
    if not draft["eos"]:
        return None  # In the evaluation a loop runs to the 10,240-token cap and is rejected.
    writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
    model = wt._Replay(draft["text"], count)
    result = writer.update(previous, chunk, MemoryContext(HARD), model)
    return result.memory if result.events[-1] == "memory_accepted" and model.requests == 1 else None


def resume_point(records, chunks, keys):
    """Chain states and next chunk index after complete chunk indices of an earlier run."""
    writers = {f: paper.writer_for(f, checked.AUTO_PROMPT_VERSION) for f in FORMATS}
    state, start = {key: writers[key[1]].empty() for key in keys}, 0
    while True:
        live = {key for key in keys if start < len(chunks[key[0]])}
        done = [r for r in records if r["chunk_index"] == start]
        if not live or {(r["paper"], r["format"]) for r in done} != live or len(done) != len(live):
            break
        for r in done:
            if r["previous"] != state[r["paper"], r["format"]]:
                raise io.AuditError("earlier records do not continue their own chains")
            state[r["paper"], r["format"]] = r["next_state"]
        start += 1
    if len(records) != sum(min(start, len(chunks[p])) for p, _ in keys):
        raise io.AuditError("earlier records hold a partial chunk index")
    return state, start


def run_chains(model, tok, chunks, keys, k, device, deadline, record, clock=time.monotonic, step_done=lambda: None,
               state=None, start=0):
    """Greedy own chains for (paper, format) keys; K extra sampled drafts at each update."""
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    writers = {f: paper.writer_for(f, checked.AUTO_PROMPT_VERSION) for f in FORMATS}
    state = dict(state) if state is not None else {key: writers[key[1]].empty() for key in keys}
    for i in range(start, max(len(chunks[p]) for p, _ in keys)):
        live = [key for key in keys if i < len(chunks[key[0]])]
        if clock() >= deadline:
            raise TimeoutError("chains reached their time allowance")
        prompts = [tok.encode(fitmod._prompt(tok, writers[f], state[p, f], chunks[p][i], HARD), add_special_tokens=False)
                   for p, f in live]
        greedy = drafts(model, tok, prompts, sample=False, device=device)
        extra = drafts(model, tok, [x for x in prompts for _ in range(k)], sample=True, device=device) if k else []
        for j, (p, f) in enumerate(live):
            previous = state[p, f]
            memory = stored(f, previous, chunks[p][i], greedy[j], count)
            state[p, f] = previous if memory is None else memory
            record(dict(paper=p, format=f, chunk_index=i, previous=previous, accepted=memory is not None,
                        next_state=state[p, f], drafts=[greedy[j]]+extra[j*k:(j+1)*k]))
        step_done()
    return state


# ---- scoring --------------------------------------------------------------------

def teacher_facts(chains, papers):
    """Per (paper, chunk): the teacher's newly added claims; per paper: its final notebook claims."""
    new, final = {}, {}
    for p in papers:
        for u in chains[p]:
            added = set(u["added"])
            new[p, u["index"]] = [f["claim"] for f in u["accepted"] if f["id"] in added]
        final[p] = [f["claim"] for f in chains[p][-1]["accepted"]]
    return new, final


def judge(record, draft, memory, teacher_new):
    """Step reward parts for one draft at one own-chain state."""
    fmt, previous = record["format"], record["previous"]
    old = wt.items(fmt, previous)
    added = teacher_new.get((record["paper"], record["chunk_index"]), [])  # QA-round extra papers have no teacher.
    copied = memory is not None and memory == previous and bool(added)
    kept = memory if memory is not None else previous
    coverage = wt._covered(added, wt.items(fmt, kept)-old)
    retention = wt._covered(old, wt.items(fmt, kept))
    valid = memory is not None and not copied
    return dict(valid=valid, accepted=memory is not None, copied=copied, loop=draft["loop"], eos=draft["eos"],
                coverage=coverage, retention=retention,
                score=(coverage if coverage is not None else 1.)+(retention if retention is not None else 1.))


def summarize(records, teacher_new, teacher_final, count):
    """Own-chain check: greedy outcome per update plus final-notebook recall of the teacher's final facts."""
    rows, finals = [], {}
    for r in records:
        g = r["drafts"][0]
        memory = r["next_state"] if r["accepted"] else None
        rows.append(dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"], tokens=g["tokens"],
                         **judge(r, g, memory, teacher_new)))
        finals[r["paper"], r["format"]] = r["next_state"]
    cov = [x["coverage"] for x in rows if x["coverage"] is not None]
    ret = [x["retention"] for x in rows if x["retention"] is not None]
    recall = [wt._covered(teacher_final[p], wt.items(f, s)) or 0. for (p, f), s in finals.items()]
    return dict(updates=len(rows), failures=sum(not x["valid"] for x in rows), loops=sum(x["loop"] for x in rows),
                no_eos=sum(not x["eos"] for x in rows), rejected=sum(x["eos"] and not x["accepted"] for x in rows),
                copied=sum(x["copied"] for x in rows), coverage=sum(cov)/len(cov) if cov else 0.,
                retention=sum(ret)/len(ret) if ret else 1., final_recall=sum(recall)/len(recall), final_tokens=sorted(count(s) for s in finals.values()),
                by_format={f: sum(not x["valid"] for x in rows if x["format"] == f) for f in FORMATS}), rows


def build(sample_runs, chains, count):
    """RFT rows and DPO pairs from scored own-chain drafts; every draft verdict is kept."""
    papers = sorted({r["paper"] for run in sample_runs for r in run})
    teacher_new, _ = teacher_facts(chains, papers)
    cohort = io.read(ROOT/"cohort.json")["papers"]
    rft, dpo, verdicts = [], [], []
    for run in sample_runs:
        for r in run:
            chunk = cohort[r["paper"]]["chunks"][r["chunk_index"]]
            scored = []
            for d in r["drafts"]:
                memory = stored(r["format"], r["previous"], chunk, d, count)
                scored.append((judge(r, d, memory, teacher_new), d))
            verdicts.append(dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"],
                                 drafts=[dict(v, sampled=d["sampled"], tokens=d["tokens"]) for v, d in scored]))
            valid = sorted((x for x in scored if x[0]["valid"]), key=lambda x: (-x[0]["score"], x[1]["tokens"]))
            if not valid:
                continue
            best = valid[0]
            common = dict(article_id=r["paper"], format=r["format"], chunk_index=r["chunk_index"],
                          previous=r["previous"], chunk=chunk)
            rft.append(dict(common, target=best[1]["text"], score=best[0]["score"]))
            failed = [x for x in scored if not x[0]["valid"]]
            worse = failed[0] if failed else next((x for x in reversed(valid) if best[0]["score"]-x[0]["score"] >= MARGIN), None)
            if worse is not None:
                dpo.append(dict(common, chosen=best[1]["text"], rejected=worse[1]["text"], rejected_eos=worse[1]["eos"],
                                chosen_score=best[0]["score"], rejected_kind=(
                                    "loop" if worse[0]["loop"] else "copy" if worse[0]["copied"] else
                                    "rejected" if not worse[0]["accepted"] else "lower")))
    return rft, dpo, verdicts


def qa_targets(papers):
    """Per paper, alias lists of answerable non-yes/no questions: reward only, never a writer input."""
    sys.path.insert(0, str(Path.cwd()))
    from scripts.qasper_notebook_diagnosis import reference_answers
    native = io.read(ROOT.parent/"paper-memory-v1"/"qasper-train-v0.3.json")
    targets = {}
    for p in papers:
        found = []
        for qa in native[p]["qas"]:
            refs, kind = reference_answers(qa)
            if {"unanswerable", "yes_no"} & set(kind.split("/")):
                continue
            refs = [r for r in refs if wt.content_words(r)]
            if refs:
                found.append(refs)
        targets[p] = found
    return targets


def holds(alias, text):
    """An answer counts as kept when half its content words are in the text, or it appears verbatim."""
    from game_memory import longbench_qasper as q
    words = wt.content_words(alias)
    return bool(words) and (len(words & wt.content_words(text))/len(words) >= .5
                            or q.normalize_answer(alias) in q.normalize_answer(text))


def answer_recall(targets, read_so_far, memory):
    """Share of answers already present in the source read so far that the stored notebook keeps."""
    seen = wt.content_words(read_so_far)
    available = [refs for refs in targets
                 if any(len(wt.content_words(a) & seen)/len(wt.content_words(a)) >= .8 for a in refs)]
    if not available:
        return None
    return sum(any(holds(a, memory) for a in refs) for refs in available)/len(available)


def build_qa(sample_runs, chains, count):
    """QA-round pairs: valid drafts ranked by QA_WEIGHT x answer recall plus teacher coverage and retention."""
    papers = sorted({r["paper"] for run in sample_runs for r in run})
    teacher_new, _ = teacher_facts(chains, [p for p in papers if p in chains])
    _, chunks = qa_papers()
    targets = qa_targets(papers)
    rft, dpo, verdicts = [], [], []
    for run in sample_runs:
        for r in run:
            chunk = chunks[r["paper"]][r["chunk_index"]]
            read = "".join(chunks[r["paper"]][:r["chunk_index"]+1])
            scored = []
            for d in r["drafts"]:
                memory = stored(r["format"], r["previous"], chunk, d, count)
                v = judge(r, d, memory, teacher_new)
                kept = memory if memory is not None else r["previous"]
                v["answer_recall"] = answer_recall(targets[r["paper"]], read, kept)
                v["score"] = QA_WEIGHT*(v["answer_recall"] or 0.)+v["score"]/2
                scored.append((v, d))
            verdicts.append(dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"],
                                 drafts=[dict(v, sampled=d["sampled"], tokens=d["tokens"]) for v, d in scored]))
            valid = sorted((x for x in scored if x[0]["valid"]), key=lambda x: (-x[0]["score"], x[1]["tokens"]))
            if not valid:
                continue
            best = valid[0]
            common = dict(article_id=r["paper"], format=r["format"], chunk_index=r["chunk_index"],
                          previous=r["previous"], chunk=chunk)
            rft.append(dict(common, target=best[1]["text"], score=best[0]["score"]))
            failed = [x for x in scored if not x[0]["valid"]]
            worse = failed[0] if failed else next((x for x in reversed(valid) if best[0]["score"]-x[0]["score"] >= MARGIN), None)
            if worse is not None:
                dpo.append(dict(common, chosen=best[1]["text"], rejected=worse[1]["text"], rejected_eos=worse[1]["eos"],
                                chosen_score=best[0]["score"], rejected_kind=(
                                    "loop" if worse[0]["loop"] else "copy" if worse[0]["copied"] else
                                    "rejected" if not worse[0]["accepted"] else "lower")))
    return rft, dpo, verdicts


def run_states(packet, out, commit):
    """Modal entry: stock drafts (greedy + K sampled) at given chain states; no chain progression."""
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    import torch
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        model, tok, device, gpu = _model(packet, plan, train=False)
        torch.manual_seed(SEED+plan["shard"])
        states = io.read(packet/"states.json")
        writers = {f: paper.writer_for(f, checked.AUTO_PROMPT_VERSION) for f in FORMATS}
        io.save(out/"entry.json", dict(device=gpu, shard=plan["shard"], states=len(states)))
        handle, record = _records_writer(out/"records.jsonl", commit)
        with handle:
            for s0 in range(0, len(states), 36):
                if time.monotonic() >= began+plan["execution_seconds"]-120:
                    raise TimeoutError("state sampling reached its time allowance")
                group = states[s0:s0+36]
                prompts = [tok.encode(fitmod._prompt(tok, writers[r["format"]], r["previous"], r["chunk"], HARD),
                                      add_special_tokens=False) for r in group]
                greedy = drafts(model, tok, prompts, sample=False, device=device)
                extra = drafts(model, tok, [x for x in prompts for _ in range(plan["k"])], sample=True, device=device)
                for j, r in enumerate(group):
                    record(dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"], previous=r["previous"],
                                drafts=[greedy[j]]+extra[j*plan["k"]:(j+1)*plan["k"]]))
                commit()

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def freeze_states(authorization, shards_n=3):
    """Stock sampling at every DPO-writer chain state from the QA round."""
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    _, chunks = qa_papers()
    states = [dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"], previous=r["previous"],
                   chunk=chunks[r["paper"]][r["chunk_index"]]) for run in collected_samples(SOURCES["dpo-v1e2"]) for r in run]
    plans = []
    for k in range(1, shards_n+1):
        body, sha = _body(SOURCES["mix"]/f"states-{k}", source="stock")
        io.save(body/"states.json", states[k-1::shards_n])
        plans.append(_seal(body, dict(study=VERSION+"-mix-states", scope="writer-mix-states", shard=k, k=K,
            sampling=dict(temperature=TEMPERATURE, top_p=TOP_P, top_k=TOP_K), draft_tokens=DRAFT_TOKENS,
            source_adapter="stock", source_adapter_sha256=None, states=len(states[k-1::shards_n]),
            states_from="writer-rl-qa sample runs"), authorization, STARTUP+SAMPLE_SECONDS+SHUTDOWN))
    print(f"Frozen stock sampling at {len(states)} DPO-writer states in {shards_n} shards.")
    return plans


def build_mixed(count):
    """DPO pairs at DPO-writer states: chosen = best valid draft from either policy (QA recall + teacher terms +
    budget use); rejected = a failed or clearly lower-scoring DPO-writer draft at the same state."""
    chains = io.read(wt.PACKAGE/"chains.json")
    own = {(r["paper"], r["format"], r["chunk_index"]): r for run in collected_samples(SOURCES["dpo-v1e2"]) for r in run}
    stock = {}
    for k in range(1, 4):
        run = SOURCES["mix"]/f"states-{k}"/"run"
        wt.collected(run)
        if not io.read(run/"raw"/"outcome.json")["complete"]:
            raise io.AuditError(f"stock state shard {k} did not complete")
        for r in io._jsonl(run/"raw"/"records.jsonl"):
            stock[r["paper"], r["format"], r["chunk_index"]] = r
    if set(stock) != set(own):
        raise io.AuditError("stock drafts do not cover the DPO-writer states")
    papers = sorted({k[0] for k in own})
    teacher_new, _ = teacher_facts(chains, [p for p in papers if p in chains])
    _, chunks = qa_papers()
    targets = qa_targets(papers)
    rows, verdicts = [], []
    for key, r in sorted(own.items()):
        if stock[key]["previous"] != r["previous"]:
            raise io.AuditError("stock and DPO drafts were drawn at different states")
        chunk = chunks[r["paper"]][r["chunk_index"]]
        read = "".join(chunks[r["paper"]][:r["chunk_index"]+1])
        scored = []
        for policy, d in [("dpo", d) for d in r["drafts"]]+[("stock", d) for d in stock[key]["drafts"]]:
            memory = stored(r["format"], r["previous"], chunk, d, count)
            v = judge(r, d, memory, teacher_new)
            kept = memory if memory is not None else r["previous"]
            v["answer_recall"] = answer_recall(targets[r["paper"]], read, kept)
            v["stored_tokens"] = count(kept)
            v["score"] = (QA_WEIGHT*(v["answer_recall"] or 0.)+v["score"]/2
                          + (LENGTH_WEIGHT*v["stored_tokens"]/HARD if v["valid"] else 0.))
            v["policy"] = policy
            scored.append((v, d))
        verdicts.append(dict(paper=r["paper"], format=r["format"], chunk_index=r["chunk_index"],
                             drafts=[dict(v, sampled=d["sampled"], tokens=d["tokens"]) for v, d in scored]))
        valid = sorted((x for x in scored if x[0]["valid"]), key=lambda x: -x[0]["score"])
        if not valid:
            continue
        best = valid[0]
        mine = [x for x in scored if x[0]["policy"] == "dpo"]
        failed = [x for x in mine if not x[0]["valid"]]
        worse = failed[0] if failed else min((x for x in mine if best[0]["score"]-x[0]["score"] >= MARGIN),
                                            key=lambda x: x[0]["score"], default=None)
        if worse is None or worse[1] is best[1]:
            continue
        rows.append(dict(article_id=r["paper"], format=r["format"], chunk_index=r["chunk_index"], previous=r["previous"],
                         chunk=chunk, chosen=best[1]["text"], rejected=worse[1]["text"], rejected_eos=worse[1]["eos"],
                         chosen_policy=best[0]["policy"], chosen_score=best[0]["score"], rejected_kind=(
                             "loop" if worse[0]["loop"] else "copy" if worse[0]["copied"] else
                             "rejected" if not worse[0]["accepted"] else "lower")))
    return rows, verdicts


def freeze_mixed(authorization):
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    import offset_modal
    manifest, _, _ = wt.load_package()
    chains = io.read(wt.PACKAGE/"chains.json")
    cohort = io.read(ROOT/"cohort.json")["papers"]
    tok = runtime.cached_tokenizer(offset_modal.STUDENT_TOKENIZER.parent)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    rows, verdicts = build_mixed(count)
    data = SOURCES["mix"]/"data"
    data.mkdir()
    io.save(data/"dpo.json", rows)
    io.save(data/"verdicts.json", verdicts)
    receipts = {n: io.sha(data/n) for n in ("dpo.json", "verdicts.json")}
    plan = train_packet(SOURCES["mix"]/"train-dpo", "dpo", rows, check_data(manifest, cohort, chains), receipts,
                        manifest, authorization, "dpo-v1e2")
    from collections import Counter
    print(f"{len(rows)} mixed DPO pairs; chosen from {dict(Counter(r['chosen_policy'] for r in rows))}; "
          f"rejected {dict(Counter(r['rejected_kind'] for r in rows))}.")
    return plan


# ---- training ---------------------------------------------------------------------

def sequence(tok, row, target, eos=True):
    """Prompt + target tokens with the prompt masked; EOS only when the draft ended with one."""
    writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
    prompt = tok.encode(fitmod._prompt(tok, writer, row["previous"], row["chunk"], HARD), add_special_tokens=False)
    answer = tok.encode(target, add_special_tokens=False)+([tok.eos_token_id] if eos else [])
    if len(prompt)+len(answer) > FULL:
        raise io.AuditError("sequence exceeds the training length")
    return reader.supervised_tokens(prompt, answer)


def logp(model, ids, labels, device):
    import torch
    with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
        nll, _ = wt.target_nll(model, ids, labels, device)
    return -nll.sum(), nll.mean()


def optimize(model, items, loss_fn, out, *, device, deadline, commit, epochs, learning_rate, check,
             accumulation=wt.ACCUMULATION, seed=SEED, clock=time.monotonic):
    """Shared LoRA loop: fixed epochs, overflow retries, per-epoch adapter and check, traced steps."""
    import torch
    from safetensors.torch import save_file
    params = [p for name, p in model.named_parameters() if p.requires_grad]
    if not params or any(not n.endswith((".a", ".b")) for n, p in model.named_parameters() if p.requires_grad):
        raise io.AuditError("base model weights are not frozen")
    optimizer = torch.optim.AdamW(params, lr=learning_rate, weight_decay=0)
    amp = device.type == "cuda"
    scaler = torch.amp.GradScaler(device.type, enabled=amp)
    history = [dict(epoch=0, check=check(0))]
    io.save(out/"epoch-0.json", history[0])
    commit()
    model.train()
    with (out/"train-events.jsonl").open("x", encoding="utf-8") as trace:
        for epoch in range(1, epochs+1):
            order = list(range(len(items)))
            random.Random(seed+epoch).shuffle(order)
            losses, steps, retries, started = [], 0, 0, clock()
            for start in range(0, len(order), accumulation):
                group = order[start:start+accumulation]
                for attempt in range(1, 17):
                    optimizer.zero_grad(set_to_none=True)
                    parts = []
                    for i in group:
                        if clock() >= deadline:
                            raise TimeoutError("training stage reached its time allowance")
                        loss, info = loss_fn(items[i])
                        if not torch.isfinite(loss):
                            raise FloatingPointError("nonfinite writer loss")
                        scaler.scale(loss/len(group)).backward()
                        parts.append(info)
                    scaler.unscale_(optimizer)
                    norm = torch.nn.utils.clip_grad_norm_(params, 1.)
                    old = scaler.get_scale()
                    scaler.step(optimizer)
                    scaler.update()
                    overflow = amp and scaler.get_scale() < old
                    wt._trace(trace, dict(event="optimizer_step", epoch=epoch, group_start=start, rows=group,
                        attempt=attempt, parts=parts, overflow=overflow, scale_before=old,
                        gradient_norm=float(norm) if torch.isfinite(norm) else None))
                    if overflow:
                        retries += 1
                        if attempt == 16:
                            raise FloatingPointError("writer gradient overflow persisted")
                        continue
                    if not torch.isfinite(norm):
                        raise FloatingPointError("nonfinite writer adapter gradient")
                    losses.extend(p["loss"] for p in parts)
                    steps += 1
                    break
            path = out/f"epoch-{epoch}.safetensors"
            save_file(reader._adapter_state(model), str(path))
            history.append(dict(epoch=epoch, train_loss=sum(losses)/len(losses), optimizer_steps=steps,
                                overflow_retries=retries, epoch_seconds=clock()-started,
                                adapter_sha256=io.sha(path), check=check(epoch)))
            io.save(out/f"epoch-{epoch}.json", history[-1])
            commit()
    io.save(out/"history.json", history)
    return history


def select(history):
    """Fewest failed own-chain updates, then mean coverage and retention; epoch 0 is the starting adapter."""
    return min(history, key=lambda h: (h["check"]["failures"], -(h["check"]["coverage"]+h["check"]["retention"])/2))


def arm_losses(arm, model, tok, rows, device):
    """Tokenized items and the per-item loss for one arm; DPO references come from the starting adapter."""
    import torch
    import torch.nn.functional as F
    if arm == "rft":
        items = [sequence(tok, r, r["target"]) for r in rows]

        def loss_fn(item):
            _, mean = logp(model, *item, device)
            return mean, dict(loss=float(mean.detach()))
        return items, loss_fn
    items = []
    model.eval()
    with torch.inference_mode():
        for r in rows:
            chosen, rejected = sequence(tok, r, r["chosen"]), sequence(tok, r, r["rejected"], r["rejected_eos"])
            items.append((chosen, rejected, float(logp(model, *chosen, device)[0]), float(logp(model, *rejected, device)[0])))
    model.train()

    def loss_fn(item):
        chosen, rejected, ref_c, ref_r = item
        pc, nll = logp(model, *chosen, device)
        pr, _ = logp(model, *rejected, device)
        margin = BETA*((pc-ref_c)-(pr-ref_r))
        loss = -F.logsigmoid(margin)+NLL_WEIGHT*nll
        return loss, dict(loss=float(loss.detach()), margin=float(margin.detach()), nll=float(nll.detach()))
    return items, loss_fn


# ---- Modal entry points -------------------------------------------------------------

def _model(packet, plan, *, train):
    import torch
    from transformers import AutoModelForCausalLM
    from game_memory import longbench_qasper as q
    gpu = torch.cuda.get_device_name()
    if gpu not in ("NVIDIA A10", "NVIDIA A10G"):
        raise io.AuditError("this stage requires the planned A10")
    snapshot = q.cached_model_path()
    if io.sha(snapshot/"tokenizer.json") != plan["student_tokenizer_sha256"]:
        raise io.AuditError("writer tokenizer differs from the frozen asset")
    tok = runtime.cached_tokenizer(snapshot)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")  # CPU only in the rehearsal.
    model = AutoModelForCausalLM.from_pretrained(str(snapshot), local_files_only=True, trust_remote_code=False,
        use_safetensors=True, dtype=torch.float16, attn_implementation="sdpa").to(device)
    if train:
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        model.config.use_cache = False
    reader.attach_lora(model)  # Zero-initialized B: stock outputs until an adapter is loaded or trained.
    if plan["source_adapter_sha256"] is not None:
        if io.sha(packet/"adapter.safetensors") != plan["source_adapter_sha256"]:
            raise io.AuditError("starting adapter differs from the plan")
        reader.load_adapter(model, packet/"adapter.safetensors")
    elif (packet/"adapter.safetensors").exists():
        raise io.AuditError("a stock-weight plan carries an adapter")
    model.eval()
    return model, tok, device, gpu


def _records_writer(path, commit):
    handle = path.open("x", encoding="utf-8")

    def record(row):
        wt._trace(handle, row)
    return handle, record


def run_sample(packet, out, commit):
    """Modal entry: own greedy chains plus K sampled drafts per update for one shard of training papers."""
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")  # Before the first allocation.
    import torch
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        model, tok, device, gpu = _model(packet, plan, train=False)
        torch.manual_seed(SEED+plan["shard"])
        chunks = io.read(packet/"chunks.json")
        io.save(out/"entry.json", dict(device=gpu, shard=plan["shard"], chains=len(plan["keys"])))
        commit()
        keys = [tuple(k) for k in plan["keys"]]
        prior = io._jsonl(packet/"prior-records.jsonl") if (packet/"prior-records.jsonl").exists() else []
        state, start = resume_point(prior, chunks, keys)
        handle, record = _records_writer(out/"records.jsonl", commit)
        with handle:
            for row in prior:  # Earlier complete chunk indices, verbatim; the plan names their run.
                record(row)
            commit()
            run_chains(model, tok, chunks, keys, plan["k"], device, began+plan["execution_seconds"]-120, record,
                       step_done=commit, state=state, start=start)

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def run_train(packet, out, commit):
    """Modal entry: one arm from the starting adapter, own-chain check per epoch, selection."""
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        model, tok, device, gpu = _model(packet, plan, train=True)
        rows, check_data = io.read(packet/"rows.json"), io.read(packet/"check.json")
        deadline = began+plan["execution_seconds"]-120
        count = lambda s: len(tok.encode(s, add_special_tokens=False))
        teacher_new = {(p, int(i)): v for p, i, v in check_data["teacher_new"]}
        keys = [tuple(k) for k in check_data["keys"]]

        def check(epoch):
            records = []
            model.eval()
            run_chains(model, tok, check_data["chunks"], keys, 0, device, deadline, records.append)
            model.train()
            summary, per_update = summarize(records, teacher_new, check_data["teacher_final"], count)
            io.save(out/f"check-epoch-{epoch}.json", dict(summary=summary, updates=per_update, records=records))
            return summary

        items, loss_fn = arm_losses(plan["arm"], model, tok, rows, device)
        io.save(out/"entry.json", dict(device=gpu, arm=plan["arm"], items=len(items)))
        commit()
        history = optimize(model, items, loss_fn, out, device=device, deadline=deadline, commit=commit,
                           epochs=plan["epochs"], learning_rate=plan["learning_rate"], check=check)
        best = select(history)
        io.save(out/"selection.json", dict(chosen_epoch=best["epoch"], check=best["check"], rule=select.__doc__,
            adapter=None if best["epoch"] == 0 else f"epoch-{best['epoch']}.safetensors",
            adapter_sha256=plan["source_adapter_sha256"] if best["epoch"] == 0 else best["adapter_sha256"]))

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


# ---- freezing -------------------------------------------------------------------------

def _seal(body, plan, authorization, cap):
    import offset_modal
    hashes = {str(f.relative_to(body)): io.sha(f) for f in sorted(body.rglob("*")) if f.is_file()}
    plan = dict(plan, base_model=runtime.MODEL_ID, base_revision=runtime.REVISION,
        student_tokenizer_sha256=io.sha(offset_modal.STUDENT_TOKENIZER), image_env="runtime.ENV",
        gpu="A10", concurrency=1, retries=0, cap_seconds=cap, allocation_seconds=cap, startup_seconds=STARTUP,
        execution_seconds=cap-STARTUP-SHUTDOWN, shutdown_seconds=SHUTDOWN, payload_sha256=hashes,
        local_sdk_site_packages=offset_modal.SDK, results_volume="memory-research-results",
        cache_volume="memory-research-cache", parent_image=offset_modal.transport.PARENT, region="eu-west")
    io.save(body/"plan.json", plan)
    io.save(body/"authority.json", dict(scope=plan["scope"], aggregate_seconds=cap,
                                        plan_sha256=io.sha(body/"plan.json"), instruction=authorization))
    return plan


def _body(work, extra=(), source=SOURCE):
    body = Path(work)/"packet"
    body.mkdir(parents=True)
    for name in ("writer_rl.py", "writer_train.py", "offset_checkpoint.py", *extra):
        shutil.copy2(ROOT/name, body/name)
    code = body/"game_memory"
    code.mkdir()
    for f in Path("game_memory").glob("*.py"):
        shutil.copy2(f, code/f.name)
    if source == "stock":
        return body, None
    path, sha = (ADAPTERS[source], io.sha(ADAPTERS[source])) if source in ADAPTERS else wt.baseline_adapters()[source]
    shutil.copy2(path, body/"adapter.safetensors")
    return body, sha


def qa_papers():
    """QA-round sampling papers: the writer cohort's training papers plus the extra cohort, with chunks."""
    manifest, _, _ = wt.load_package()
    cohort = io.read(ROOT/"cohort.json")["papers"]
    extra = io.read(SOURCES["dpo-v1e2"]/"extra-cohort.json")["papers"]
    chunks = {p: cohort[p]["chunks"] for p in manifest["train_papers"]} | {p: v["chunks"] for p, v in extra.items()}
    return sorted(chunks), chunks


def shards(manifest, papers=None):
    papers = sorted(manifest["train_papers"]) if papers is None else papers
    return [[[p, f] for p in papers[k::SHARDS] for f in FORMATS] for k in range(SHARDS)]


def freeze_samples(authorization, work=None, only=None, prior=None, source=SOURCE):
    work = SOURCES[source] if work is None else work
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    manifest, _, _ = wt.load_package()
    cohort = {p: dict(chunks=v["chunks"]) for p, v in io.read(ROOT/"cohort.json")["papers"].items()}
    papers = None
    if source == "dpo-v1e2":
        papers, chunks = qa_papers()
        cohort = {p: dict(chunks=c) for p, c in chunks.items()}
    plans = []
    for k, keys in enumerate(shards(manifest, papers), 1):
        if only is not None and k not in only:
            continue
        body, sha = _body(Path(work)/f"sample-{k}", source=source)
        io.save(body/"chunks.json", {p: cohort[p]["chunks"] for p in sorted({p for p, _ in keys})})
        resumed = {}
        if prior is not None:
            shutil.copy2(Path(prior)/"raw"/"records.jsonl", body/"prior-records.jsonl")
            chunks = io.read(body/"chunks.json")
            _, start = resume_point(io._jsonl(body/"prior-records.jsonl"), chunks, [tuple(x) for x in keys])
            resumed = dict(resumed_from=str(Path(prior).relative_to(ROOT)), resumed_bundle_sha256=wt.collected(prior),
                           resumed_at_chunk=start)
        plans.append(_seal(body, dict(study=VERSION+"-sample", scope="writer-onpolicy-sample", shard=k, keys=keys,
            k=K, sampling=dict(temperature=TEMPERATURE, top_p=TOP_P, top_k=TOP_K), draft_tokens=DRAFT_TOKENS,
            repeat_span=REPEAT, batch=BATCH, source_adapter=source, source_adapter_sha256=sha,
            package_manifest_sha256=manifest["manifest_sha256"], **resumed), authorization,
            STARTUP+SAMPLE_SECONDS+SHUTDOWN))
    print(f"Frozen {len(plans)} sampling shards over {sum(len(p['keys']) for p in plans)} chains, "
          f"{STARTUP+SAMPLE_SECONDS+SHUTDOWN} A10 seconds cap each.")
    return plans


def collected_samples(work):
    runs = []
    for k in range(1, SHARDS+1):
        run = Path(work)/f"sample-{k}"/"run"
        wt.collected(run)
        if not io.read(run/"raw"/"outcome.json")["complete"]:
            raise io.AuditError(f"sampling shard {k} did not complete")
        runs.append(io._jsonl(run/"raw"/"records.jsonl"))
    return runs


def check_data(manifest, cohort, chains):
    papers = sorted(manifest["validation_papers"])
    new, final = teacher_facts(chains, papers)
    return dict(keys=[[p, f] for p in papers for f in FORMATS], chunks={p: cohort[p]["chunks"] for p in papers},
                teacher_new=[[p, i, v] for (p, i), v in sorted(new.items())], teacher_final=final)


def train_packet(work, arm, rows, check, receipts, manifest, authorization, source=SOURCE):
    body, sha = _body(work, source=source)
    io.save(body/"rows.json", rows)
    io.save(body/"check.json", check)
    return _seal(body, dict(study=VERSION+"-"+arm, scope="writer-onpolicy-train", arm=arm, rows=len(rows),
        **ARMS[arm], accumulation=wt.ACCUMULATION, beta=BETA, nll_weight=NLL_WEIGHT, margin=MARGIN,
        selection=select.__doc__, source_adapter=source, source_adapter_sha256=sha, data_sha256=receipts,
        package_manifest_sha256=manifest["manifest_sha256"]), authorization, STARTUP+TRAIN_SECONDS+SHUTDOWN)


def freeze_train(authorization, work=None, source=SOURCE):
    """Score the collected drafts on CPU, keep every verdict, and seal one packet per arm."""
    work = SOURCES[source] if work is None else work
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    manifest, _, _ = wt.load_package()
    chains = io.read(wt.PACKAGE/"chains.json")
    cohort = io.read(ROOT/"cohort.json")["papers"]
    import offset_modal
    tok = runtime.cached_tokenizer(offset_modal.STUDENT_TOKENIZER.parent)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    rft, dpo, verdicts = (build_qa if source == "dpo-v1e2" else build)(collected_samples(work), chains, count)
    data = Path(work)/"data"
    data.mkdir()
    io.save(data/"rft.json", rft)
    io.save(data/"dpo.json", dpo)
    io.save(data/"verdicts.json", verdicts)
    receipts = {n: io.sha(data/n) for n in ("rft.json", "dpo.json", "verdicts.json")}
    plans = {arm: train_packet(Path(work)/f"train-{arm}", arm, rows, check_data(manifest, cohort, chains),
                               receipts, manifest, authorization, source)
             for arm, rows in (("rft", rft), ("dpo", dpo))}
    print(f"Scored {sum(len(v['drafts']) for v in verdicts)} drafts at {len(verdicts)} own-chain updates: "
          f"{len(rft)} RFT rows, {len(dpo)} DPO pairs; frozen both arms.")
    return plans


def freeze_heldout(authorization, arm, source=SOURCE):
    """Seal an arm's selected adapter for held-out chains on the evaluation writer path."""
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    run = SOURCES[source]/f"train-{arm}"/"run"
    wt.collected(run)
    raw = run/"raw"
    history, selection = io.read(raw/"history.json"), io.read(raw/"selection.json")
    best = select(history)
    if (not io.read(raw/"outcome.json")["complete"] or best["epoch"] != selection["chosen_epoch"] or
            not selection["adapter"] or io.sha(raw/selection["adapter"]) != selection["adapter_sha256"]):
        raise io.AuditError("arm run, selection and adapter do not agree (or the starting writer was selected)")
    return wt.heldout_packet(authorization, raw/selection["adapter"], selection["adapter_sha256"], run,
        {"training-selection.json": raw/"selection.json", "training-history.json": raw/"history.json"},
        dict(chosen_epoch=selection["chosen_epoch"], arm=arm, source_writer=source),
        SOURCES[source]/f"heldout-{arm}")


if __name__ == "__main__":
    # The optional last argument names the starting writer (SOURCES); default v1-epoch-2.
    args = sys.argv[1:]
    source = args.pop() if args and args[-1] in SOURCES else SOURCE
    if len(args) == 2 and args[0] == "freeze-samples":
        freeze_samples(args[1], source=source)
    elif len(args) == 3 and args[0] == "refreeze-shard":
        # A failed shard keeps its packet and run as -r<n> records; the new packet resumes its complete chunks.
        k = int(args[1])
        shard = SOURCES[source]/f"sample-{k}"
        n = 1+sum(1 for f in shard.iterdir() if f.name.startswith("packet-r"))
        if not (shard/"run"/"call-outcome.json").exists() or io.read(shard/"run"/"raw"/"outcome.json")["complete"]:
            raise io.AuditError("only a collected, failed shard is refrozen")
        (shard/"packet").rename(shard/f"packet-r{n}")
        (shard/"run").rename(shard/f"run-r{n}")
        freeze_samples(args[2], only={k}, prior=shard/f"run-r{n}", source=source)
    elif len(args) == 2 and args[0] == "freeze-train":
        freeze_train(args[1], source=source)
    elif len(args) == 2 and args[0] == "freeze-states":
        freeze_states(args[1])
    elif len(args) == 2 and args[0] == "freeze-mixed":
        freeze_mixed(args[1])
    elif len(args) == 3 and args[0] == "freeze-heldout":
        freeze_heldout(args[2], args[1], source=source)
    else:
        sys.exit("usage: writer_rl.py freeze-samples AUTH|refreeze-shard K AUTH|freeze-train AUTH|freeze-heldout ARM AUTH [stock|v1-epoch-2]")
