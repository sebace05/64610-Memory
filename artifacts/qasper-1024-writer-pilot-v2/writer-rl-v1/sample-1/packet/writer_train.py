"""Supervised LoRA fine-tune of the stock Qwen writer on the quote-v3 teacher package.

Starts from the pinned stock Qwen3-4B-Instruct-2507 weights, never from an
existing writer adapter. The adapter shape and FP16 recipe match the 1,024-token
budget writer (rank-8 query/value LoRA, alpha 16) so the later pair comparison
loads both the same way. Loss covers only the target notebook and its EOS.

v2, after v1 (writer-sft-v1): v1 reached validation NLL 0.192 yet on held-out
chains 6 of 11 later JSON updates returned the previous notebook verbatim and
prose drafts looped to the 10,240-token cap. Most target tokens copy the previous
notebook, so the few tokens that add a fact barely moved the mean loss. v2
weights target tokens outside runs copied from the previous notebook by
NEW_WEIGHT, and selects the epoch by greedy drafts on the validation rows judged
by the runtime checker (failures = not accepted first, or copied when the teacher
changed the notebook), then the mean of new-fact coverage and previous-fact
retention (upweighting new tokens could trade retention away), then NLL. The v1 epoch adapters
get the same draft check as an unweighted baseline.

The selected adapter then writes complete chains for the six validation papers
in both formats through the evaluation writer path (longbench_qasper._run_shard,
v4 checked writer, 1,024-token notebook).
"""
from dataclasses import asdict
from difflib import SequenceMatcher
import json
import os
import re
from pathlib import Path
import random
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path.cwd()))  # Local CLI only; a sealed packet copy comes first.
from game_memory import evaluation_io as io, model_runtime as runtime
from game_memory import checked_paper_memory as checked
from game_memory import paper_memory as paper, qasper_reader_finetune as reader
from game_memory.components import Generation, MemoryContext
from offset_checkpoint import FORMATS, FULL, HARD, training_tokens

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT/"teacher-data-v3"/"package-v2"
WORK = ROOT/"writer-sft-v2"
BASELINE = ROOT/"writer-sft-v1"/"run"  # Unweighted v1 adapters, re-checked as a baseline.
VERSION = "qasper-writer-teacher-sft-v2"
PACKAGE_VERSION = "qasper-writer-quote-teacher-v3.1-r2"
EPOCHS = 3
ACCUMULATION = 8
LEARNING_RATE = 1e-4
SEED = 0
NEW_WEIGHT = 4.  # Loss weight of target tokens not copied from the previous notebook.
MIN_COPY = 3  # Shortest equal token run counted as copied.
CHECK_TOKENS, CHECK_BATCH = 1280, 8  # A draft over 1,024 tokens is rejected either way.
EOS = [151645, 151643]
COVERED = .5  # Same content-word line as the package's forgetting rule.
STOP = set("the a an of and to in for on with by is are was were that this from as at be its it which "
           "using uses use used paper model".split())
SELECTION = ("fewest failed validation drafts, then highest mean of new-fact coverage and previous-fact "
             "retention, then lowest validation NLL")
# Allocation: startup, training with draft checks, v1 baseline checks, held-out chains, shutdown (A10 s).
STARTUP, TRAIN_SECONDS, BASELINE_SECONDS, HELDOUT_SECONDS, SHUTDOWN = 300, 6600, 1500, 4800, 60
WRITER_OUTPUT_TOKENS = 10240  # Same writer cap as the 1,024-token replication.


def load_package(root=PACKAGE):
    root = Path(root)
    manifest = io.read(root/"manifest.json")
    identity = manifest.pop("manifest_sha256")
    if (manifest.get("version") != PACKAGE_VERSION or io.digest(manifest) != identity or
            any(io.sha(root/name) != h for name, h in manifest["files"].items())):
        raise io.AuditError("writer training package differs from its manifest")
    manifest["manifest_sha256"] = identity
    return manifest, io.read(root/"train.json"), io.read(root/"validation.json")


def copy_weights(tok, row, labels):
    """Per-position loss weights: NEW_WEIGHT on target tokens outside runs copied from the previous notebook."""
    target = tok.encode(row["target"], add_special_tokens=False)
    start = len(labels)-len(target)-1
    if labels[start:] != target+[tok.eos_token_id] or start < 1 or labels[start-1] != -100:
        raise io.AuditError("target tokens are not the supervised suffix")
    new = [1.]*len(target)
    previous = tok.encode(row["previous"], add_special_tokens=False)
    for op, _, _, j1, j2 in SequenceMatcher(None, previous, target, autojunk=False).get_opcodes():
        if op != "equal" or j2-j1 < MIN_COPY:  # A 1-2 token "match" inside new text is not a copy.
            new[j1:j2] = [NEW_WEIGHT]*(j2-j1)
    return [0.]*start+new+[1.]


def tokenized(tok, rows):
    """Exactly the tokens the package measured; the prompt is masked from the loss."""
    out = []
    for row in rows:
        ids, labels = training_tokens(tok, row)
        if len(ids) != row["full_sequence_tokens"] or len(ids) > FULL:
            raise io.AuditError("training row length differs from the package")
        out.append((ids, labels, copy_weights(tok, row, labels)))
    return out


def heldout_plan(cohort, validation_papers, manifest_sha256):
    """Evaluation-path writer jobs for complete validation chains in both formats."""
    from game_memory import longbench_qasper as q
    contexts, jobs = {}, []
    for pid in sorted(validation_papers):
        paper = cohort["papers"][pid]
        source = "".join(paper["chunks"])
        if paper["split"] != "validation" or q.text_sha(source) != paper["source_sha256"]:
            raise io.AuditError("held-out paper is not a frozen validation paper")
        contexts[pid] = dict(chunks=paper["chunks"], context=source,
                             source_tokens=paper["source_tokens"], tails={})
        for fmt in FORMATS:
            jobs.extend(dict(kind="writer", context_key=pid, format=fmt, chunk_index=i,
                             unit_id=f"w-{pid}-{fmt}-{i:03}") for i in range(len(paper["chunks"])))
    return dict(contexts=contexts, settings=dict(writer_prompt=checked.AUTO_PROMPT_VERSION),
                manifest_sha256=manifest_sha256, jobs=jobs)


def limits():
    from game_memory import longbench_qasper as q
    return q.ExecutionLimits(HARD, 65536, WRITER_OUTPUT_TOKENS, 128)


def baseline_adapters(training=BASELINE):
    """v1 epoch adapters with the hashes its collected run recorded."""
    received = io.read(Path(training)/"call-outcome.json")
    if not received["complete"] or io.sha(Path(training)/"raw"/"bundle.zip") != received["bundle_sha256"]:
        raise io.AuditError("v1 training run was not collected intact")
    found = {}
    for k in range(1, EPOCHS+1):
        path, record = Path(training)/"raw"/f"epoch-{k}.safetensors", io.read(Path(training)/"raw"/f"epoch-{k}.json")
        if io.sha(path) != record["adapter_sha256"]:
            raise io.AuditError("v1 adapter differs from its epoch record")
        found[f"v1-epoch-{k}"] = (path, record["adapter_sha256"])
    return found


def freeze(authorization, work=WORK):
    """Seal data, code, schedule and cap into an immutable launch packet."""
    import offset_modal
    if not authorization:
        raise io.AuditError("freezing a training packet requires an explicit authorization")
    manifest, train, validation = load_package()
    cohort = io.read(ROOT/"cohort.json")
    if io.sha(ROOT/"cohort.json") != manifest["cohort_sha256"]:
        raise io.AuditError("cohort differs from the training package")
    body = Path(work)/"packet"
    body.mkdir(parents=True)
    for name in ("train.json", "validation.json", "manifest.json"):
        shutil.copy2(PACKAGE/name, body/("package-"+name))
    for name in ("writer_train.py", "offset_checkpoint.py"):
        shutil.copy2(ROOT/name, body/name)
    code = body/"game_memory"
    code.mkdir()
    for f in Path("game_memory").glob("*.py"):
        shutil.copy2(f, code/f.name)
    io.save(body/"heldout.json", heldout_plan(cohort, manifest["validation_papers"], manifest["manifest_sha256"]))
    baseline = baseline_adapters()
    (body/"baseline").mkdir()
    for name, (path, _) in baseline.items():
        shutil.copy2(path, body/"baseline"/f"{name}.safetensors")
    hashes = {str(f.relative_to(body)): io.sha(f) for f in sorted(body.rglob("*")) if f.is_file()}
    cap = STARTUP+TRAIN_SECONDS+BASELINE_SECONDS+HELDOUT_SECONDS+SHUTDOWN
    plan = dict(study=VERSION, scope="writer-teacher-sft", base_model=runtime.MODEL_ID,
        base_revision=runtime.REVISION, starts_from="stock pinned base weights; no existing adapter",
        lora=dict(rank=reader.RANK, alpha=reader.ALPHA, modules=["q_proj", "v_proj"]),
        dtype="float16", epochs=EPOCHS, accumulation=ACCUMULATION, learning_rate=LEARNING_RATE,
        weight_decay=0, clip_norm=1.0, seed=SEED, selection=SELECTION, new_token_weight=NEW_WEIGHT,
        new_tokens=f"target tokens outside equal runs of >= {MIN_COPY} tokens in a token diff against the previous notebook",
        draft_check=dict(rows="validation", decoding="greedy, batched left-padded", max_new_tokens=CHECK_TOKENS,
                         batch=CHECK_BATCH, judge="runtime v4 checker, one draft", covered_fraction=COVERED),
        baseline_adapters={n: sha for n, (_, sha) in baseline.items()},
        train_rows=len(train), validation_rows=len(validation), max_sequence_tokens=FULL,
        notebook_tokens=HARD, writer_output_tokens=WRITER_OUTPUT_TOKENS,
        heldout_writer_updates=sum(2*len(cohort["papers"][p]["chunks"]) for p in manifest["validation_papers"]),
        package_manifest_sha256=manifest["manifest_sha256"],
        student_tokenizer_sha256=io.sha(offset_modal.STUDENT_TOKENIZER),
        gpu="A10", concurrency=1, retries=0, cap_seconds=cap, allocation_seconds=cap,
        startup_seconds=STARTUP, execution_seconds=cap-STARTUP-SHUTDOWN, shutdown_seconds=SHUTDOWN,
        train_seconds=TRAIN_SECONDS, baseline_seconds=BASELINE_SECONDS, payload_sha256=hashes,
        local_sdk_site_packages=offset_modal.SDK, results_volume="memory-research-results",
        cache_volume="memory-research-cache", parent_image=offset_modal.transport.PARENT, region="eu-west")
    io.save(body/"plan.json", plan)
    io.save(body/"authority.json", dict(scope=plan["scope"], aggregate_seconds=cap,
        plan_sha256=io.sha(body/"plan.json"), instruction=authorization))
    print(f"Frozen {len(train)} training rows x {EPOCHS} epochs and {plan['heldout_writer_updates']} "
          f"held-out writer updates under a {cap}-second A10 cap.")
    return plan


def _trace(handle, record):
    handle.write(json.dumps(record, sort_keys=True)+"\n")
    handle.flush()
    os.fsync(handle.fileno())


def target_nll(model, ids, labels, device):
    """Per-token NLL of the supervised positions, logits computed only there."""
    import torch
    positions = [t for t in range(len(ids)-1) if labels[t+1] != -100]  # Position t predicts labels[t+1].
    hidden = model.model(input_ids=torch.tensor([ids], device=device), use_cache=False).last_hidden_state
    logits = model.lm_head(hidden[0, positions]).float()
    gold = torch.tensor([labels[t+1] for t in positions], device=device)
    return torch.nn.functional.cross_entropy(logits, gold, reduction="none"), positions


def validation_loss(model, rows, device):
    """Teacher-forced target NLL: per token, per row, on new (weighted) tokens, and the training objective."""
    import torch
    total = tokens = new_total = new_tokens = weighted = weight = 0.
    per_row = []
    model.eval()
    with torch.inference_mode():
        for ids, labels, weights in rows:
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                nll, positions = target_nll(model, ids, labels, device)
            w = torch.tensor([weights[t+1] for t in positions], device=device)
            if not torch.isfinite(nll).all():
                raise FloatingPointError("nonfinite validation loss")
            total += float(nll.sum())
            tokens += len(positions)
            per_row.append(float(nll.mean()))
            new_total += float(nll[w > 1].sum())
            new_tokens += int((w > 1).sum())
            weighted += float((nll*w).sum())
            weight += float(w.sum())
    model.train()
    return dict(token_weighted=total/tokens, row_mean=sum(per_row)/len(per_row), target_tokens=int(tokens),
                new_token_nll=new_total/new_tokens if new_tokens else None, new_tokens=int(new_tokens),
                objective=weighted/weight)


def content_words(text):
    return {t for t in re.findall(r"[a-z0-9$]+", text.lower()) if t not in STOP}


def items(fmt, text):
    """Notebook facts: prose bullet lines, or JSON string values."""
    if fmt == "prose":
        return {line.strip()[2:] for line in text.splitlines() if line.strip().startswith("- ")}
    try:
        value = json.loads(text)
    except ValueError:
        return set()
    if not isinstance(value, dict):
        return set()
    return {v for vs in value.values() for v in (vs if isinstance(vs, list) else [vs]) if isinstance(v, str)}


def _covered(wanted, made):
    wanted = [w for w in map(content_words, wanted) if w]
    made = [content_words(m) for m in made]
    if not wanted:
        return None
    return sum(max((len(w & m)/len(w) for m in made), default=0) >= COVERED for w in wanted)/len(wanted)


def coverage(row, memory):
    """Share of the teacher's new facts restated (>= half their content words) by a new fact in memory."""
    old = items(row["format"], row["previous"])
    return _covered(items(row["format"], row["target"])-old, items(row["format"], memory)-old)


def retention(row, memory):
    """Share of previous facts still restated somewhere in memory."""
    return _covered(items(row["format"], row["previous"]), items(row["format"], memory))


class _Replay:
    """Hands one fixed draft to the runtime writer and records how often it was asked."""
    def __init__(self, text, count):
        self.text, self.count_tokens, self.requests = text, count, 0

    def generate(self, messages, *, purpose):
        self.requests += 1
        return Generation(self.text, 1, 1, 0.)


def judge(row, text, count):
    """The runtime v4 checker's verdict on one draft; repeats of the same draft model ignored feedback."""
    writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
    model = _Replay(text, count)
    result = writer.update(row["previous"], row["chunk"], MemoryContext(HARD), model)
    accepted = result.events[-1] == "memory_accepted" and model.requests == 1
    copied = accepted and result.memory == row["previous"] and row["target"] != row["previous"]
    stored = result.memory if accepted else row["previous"]
    return dict(accepted_first=accepted, copied=copied, stored_tokens=count(result.memory),
                coverage=coverage(row, stored), retention=retention(row, stored))


def generation_check(model, tok, rows, data, device, deadline, clock=time.monotonic, cap=CHECK_TOKENS,
                     batch=CHECK_BATCH):
    """Greedy drafts from the teacher's previous notebook for every validation row, judged by the checker."""
    import torch
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    prompts = [ids[:next(k for k, x in enumerate(labels) if x != -100)] for ids, labels, _ in data]
    order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))
    drafts, started = [None]*len(rows), clock()
    model.eval()
    with torch.inference_mode():
        for s in range(0, len(order), batch):
            if clock() >= deadline:
                raise TimeoutError("generation check reached its time allowance")
            group = order[s:s+batch]
            width = max(len(prompts[i]) for i in group)
            pad = tok.pad_token_id
            ids = torch.tensor([[pad]*(width-len(prompts[i]))+prompts[i] for i in group], device=device)
            mask = torch.tensor([[0]*(width-len(prompts[i]))+[1]*len(prompts[i]) for i in group], device=device)
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                out = model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=cap, do_sample=False,
                                     temperature=None, top_p=None, top_k=None, eos_token_id=EOS,
                                     pad_token_id=pad, use_cache=True)
            for i, seq in zip(group, out[:, width:].tolist()):
                end = next((k for k, t in enumerate(seq) if t in EOS), None)
                seq = seq if end is None else seq[:end]
                drafts[i] = dict(text=tok.decode(seq, skip_special_tokens=True), output_tokens=len(seq),
                                 eos=end is not None)
    model.train()
    judged = [dict(article_id=r["article_id"], format=r["format"], chunk_index=r["chunk_index"], **d,
                   **judge(r, d["text"], count)) for r, d in zip(rows, drafts)]
    scored = [j["coverage"] for j in judged if j["coverage"] is not None]
    kept = [j["retention"] for j in judged if j["retention"] is not None]
    summary = dict(rows=len(judged), accepted_first=sum(j["accepted_first"] for j in judged),
                   copied=sum(j["copied"] for j in judged), no_eos=sum(not j["eos"] for j in judged),
                   failures=sum(not j["accepted_first"] or j["copied"] for j in judged),
                   coverage=sum(scored)/len(scored) if scored else 0., coverage_rows=len(scored),
                   retention=sum(kept)/len(kept) if kept else 1., retention_rows=len(kept),
                   output_tokens=sum(j["output_tokens"] for j in judged), seconds=clock()-started,
                   by_format={f: dict(failures=sum(not j["accepted_first"] or j["copied"] for j in judged
                                                   if j["format"] == f),
                                      copied=sum(j["copied"] for j in judged if j["format"] == f))
                              for f in FORMATS})
    return summary, judged


def select(history):
    """The predeclared epoch rule over trained epochs."""
    return min(history[1:], key=lambda h: (h["generation"]["failures"],
                                           -(h["generation"]["coverage"]+h["generation"]["retention"])/2,
                                           h["validation"]["token_weighted"]))


def fit(model, train, validation, out, *, device, deadline, commit, tok, validation_rows, epochs=EPOCHS,
        accumulation=ACCUMULATION, learning_rate=LEARNING_RATE, seed=SEED, clock=time.monotonic,
        check_tokens=CHECK_TOKENS):
    """Fixed epochs of weighted LoRA SFT; save and draft-check every epoch; select by SELECTION."""
    import torch
    from safetensors.torch import save_file
    params = [p for name, p in model.named_parameters() if p.requires_grad]
    if not params or any(not name.endswith((".a", ".b")) for name, p in model.named_parameters() if p.requires_grad):
        raise io.AuditError("base model weights are not frozen")
    optimizer = torch.optim.AdamW(params, lr=learning_rate, weight_decay=0)
    amp = device.type == "cuda"
    scaler = torch.amp.GradScaler(device.type, enabled=amp)

    def checked_epoch(epoch):
        summary, drafts = generation_check(model, tok, validation_rows, validation, device, deadline, clock,
                                           cap=check_tokens)
        io.save(out/f"drafts-epoch-{epoch}.json", drafts)
        return summary

    history = [dict(epoch=0, validation=validation_loss(model, validation, device), generation=checked_epoch(0))]
    io.save(out/"epoch-0.json", history[0])
    commit()
    model.train()
    with (out/"train-events.jsonl").open("x", encoding="utf-8") as trace:
        for epoch in range(1, epochs+1):
            order = list(range(len(train)))
            random.Random(seed+epoch).shuffle(order)
            losses, plain, steps, retries, started = [], [], 0, 0, clock()
            for start in range(0, len(order), accumulation):
                group = order[start:start+accumulation]
                for attempt in range(1, 17):
                    optimizer.zero_grad(set_to_none=True)
                    group_losses, group_plain = [], []
                    for i in group:
                        if clock() >= deadline:
                            raise TimeoutError("training stage reached its time allowance")
                        ids, labels, weights = train[i]
                        with torch.autocast(device.type, dtype=torch.float16, enabled=amp):
                            nll, positions = target_nll(model, ids, labels, device)
                        w = torch.tensor([weights[t+1] for t in positions], device=device)
                        loss = (nll*w).sum()/w.sum()
                        if not torch.isfinite(loss):
                            raise FloatingPointError("nonfinite writer training loss")
                        scaler.scale(loss/len(group)).backward()
                        group_losses.append(float(loss.detach()))
                        group_plain.append(float(nll.detach().mean()))
                    scaler.unscale_(optimizer)
                    norm = torch.nn.utils.clip_grad_norm_(params, 1.)
                    old = scaler.get_scale()
                    scaler.step(optimizer)
                    scaler.update()
                    overflow = amp and scaler.get_scale() < old
                    _trace(trace, dict(event="optimizer_step", epoch=epoch, group_start=start, rows=group,
                        attempt=attempt, losses=group_losses, plain_losses=group_plain, overflow=overflow,
                        scale_before=old, scale_after=scaler.get_scale(),
                        gradient_norm=float(norm) if torch.isfinite(norm) else None))
                    if overflow:
                        retries += 1
                        if attempt == 16:
                            raise FloatingPointError("writer gradient overflow persisted")
                        continue
                    if not torch.isfinite(norm):
                        raise FloatingPointError("nonfinite writer adapter gradient")
                    losses.extend(group_losses)
                    plain.extend(group_plain)
                    steps += 1
                    break
            path = out/f"epoch-{epoch}.safetensors"
            save_file(reader._adapter_state(model), str(path))
            history.append(dict(epoch=epoch, train_loss=sum(losses)/len(losses), train_plain_nll=sum(plain)/len(plain),
                optimizer_steps=steps, overflow_retries=retries, epoch_seconds=clock()-started,
                adapter_sha256=io.sha(path), validation=validation_loss(model, validation, device),
                generation=checked_epoch(epoch)))
            io.save(out/f"epoch-{epoch}.json", history[-1])
            commit()
    io.save(out/"history.json", history)
    best = select(history)
    selection = dict(chosen_epoch=best["epoch"], adapter=f"epoch-{best['epoch']}.safetensors",
                     adapter_sha256=best["adapter_sha256"], rule=SELECTION,
                     stock_validation=history[0]["validation"], stock_generation=history[0]["generation"],
                     chosen_validation=best["validation"], chosen_generation=best["generation"])
    io.save(out/"selection.json", selection)
    commit()
    return selection


def baseline_checks(model, tok, validation, validation_rows, out, adapters, *, device, deadline, commit):
    """The same draft check on the unweighted v1 epoch adapters."""
    results = {}
    for name, (path, sha) in adapters.items():
        if io.sha(path) != sha:
            raise io.AuditError("baseline adapter differs from the v1 record")
        reader.load_adapter(model, path)
        summary, drafts = generation_check(model, tok, validation_rows, validation, device, deadline)
        io.save(out/f"baseline-drafts-{name}.json", drafts)
        results[name] = dict(adapter_sha256=sha, generation=summary)
        io.save(out/f"baseline-{name}.json", results[name])
        commit()
    return results


def heldout_summary(data, units, count, tok, real=True):
    """Replay every saved unit and summarize the complete adapted chains."""
    from game_memory import longbench_qasper as q
    states, rows = {}, []
    for job in data["jobs"]:
        pair = (job["context_key"], job["format"])
        previous = states.get(pair, q.initial_state(data, job))
        summary = q.audit_unit(units/job["unit_id"], job, data, previous, count=count, tok=tok,
                               real=real, limits=limits())
        events = io._jsonl(units/job["unit_id"]/"writes.jsonl")[0]["update_events"]
        _, responses, _ = q._events(units/job["unit_id"])
        states[pair] = summary["state"]
        rows.append(dict(paper=pair[0], format=pair[1], chunk_index=job["chunk_index"],
            stored_tokens=summary["stored_tokens"], attempts=len(responses),
            accepted_first=bool(events) and events[-1] == "memory_accepted",
            fallback="memory_fallback:previous_valid_memory" in events,
            output_tokens=sum(r["output_tokens"] for r in responses),
            generation_seconds=sum(r["elapsed_seconds"] for r in responses)))
    return dict(updates=len(rows), first_attempt_accepted=sum(r["accepted_first"] for r in rows),
                fallbacks=sum(r["fallback"] for r in rows), rows=rows,
                final_notebooks={f"{p}/{f}": s for (p, f), s in states.items()})


def write_heldout(data, out, adapter, adapter_sha256, deadline, commit):
    """Complete held-out chains with one adapter through the evaluation writer path."""
    from game_memory import longbench_qasper as q
    if os.environ.get("HF_HOME") != runtime.ENV["HF_HOME"]:
        # huggingface_hub fixes its cache root at import; load_model's env update is too late.
        raise RuntimeError("the evaluation loader needs the runtime HF_HOME in the image environment")
    if io.sha(adapter) != adapter_sha256:
        raise io.AuditError("held-out adapter differs from the selected checkpoint")
    units = out/"heldout-units"
    holder = {}

    def loader(directory):
        model = q.load_model(directory, limits=limits())
        reader.attach_lora(model._model)
        reader.load_adapter(model._model, adapter)
        model._model.eval()
        model._metadata["adapter_sha256"] = adapter_sha256
        holder["model"] = model
        return model

    status = q._run_shard(data, out/"heldout", loader=loader, commit=commit, deadline=deadline,
                          clock=time.monotonic, units_root=units, limits=limits())
    if not status["complete"]:
        raise TimeoutError("held-out writer chains did not complete")
    model = holder["model"]
    io.save(out/"heldout-summary.json", heldout_summary(data, units, model.count_tokens, model._tokenizer))
    io.save(out/"heldout-units-manifest.json", {str(p.relative_to(units)): io.sha(p)
                                                for p in sorted(units.rglob("*")) if p.is_file()})


def _sealed(packet, out, outcome, began, stage):
    """Shared entry checks, failure record and bundle for both Modal entry points."""
    import traceback
    import zipfile
    try:
        plan = io.read(packet/"plan.json")
        for name, receipt in plan["payload_sha256"].items():
            if io.sha(packet/name) != receipt:
                raise io.AuditError("payload bytes changed")
        authority = io.read(packet/"authority.json")
        if (authority["plan_sha256"] != io.sha(packet/"plan.json") or authority["scope"] != plan["scope"]
                or authority["aggregate_seconds"] != plan["allocation_seconds"]):
            raise io.AuditError("launch authority does not match the frozen plan")
        stage(plan)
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
    return io.sha(out/"bundle.zip")


def run_heldout(packet, out, commit):
    """Modal entry point for held-out chains only, with the sealed selected adapter."""
    import torch
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        if torch.cuda.get_device_name() != "NVIDIA A10":
            raise io.AuditError("held-out chains require the planned A10")
        io.save(out/"entry.json", dict(device=torch.cuda.get_device_name(), hf_home=os.environ.get("HF_HOME"),
                                       adapter_sha256=plan["adapter_sha256"]))
        commit()
        write_heldout(io.read(packet/"heldout.json"), out, packet/"adapter.safetensors", plan["adapter_sha256"],
                      began+plan["execution_seconds"]-120, commit)

    try:
        return _sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def collected(training):
    """Bundle hash of a collected run whose top-level files equal its worker bundle (complete or interrupted)."""
    import zipfile
    raw = Path(training)/"raw"
    received = io.read(Path(training)/"call-outcome.json")
    with zipfile.ZipFile(raw/"bundle.zip") as bundle:
        names = sorted(f.name for f in raw.iterdir() if f.is_file() and f.name not in ("bundle.zip", "collection-receipt.json"))
        if bundle.namelist() != names or any((raw/f).read_bytes() != bundle.read(f) for f in names):
            raise io.AuditError("collected files differ from the worker bundle")
    sha = io.sha(raw/"bundle.zip")
    if received.get("bundle_sha256", sha) != sha:
        raise io.AuditError("collected bundle differs from the call receipt")
    return sha


def freeze_heldout(authorization, training=WORK/"run", work=ROOT/"writer-sft-v2-heldout"):
    """Seal the selected adapter of a completed, collected training run for held-out chains."""
    if not authorization:
        raise io.AuditError("freezing a held-out packet requires an explicit authorization")
    raw = Path(training)/"raw"
    selection, history = io.read(raw/"selection.json"), io.read(raw/"history.json")
    best = select(history)
    # Selection exists only after fit finished; the run may have stopped later, in its held-out chains.
    collected(training)
    if (selection["chosen_epoch"] != best["epoch"] or io.sha(raw/selection["adapter"]) != selection["adapter_sha256"]
            or best["adapter_sha256"] != selection["adapter_sha256"]):
        raise io.AuditError("training run, selection and adapter do not agree")
    return heldout_packet(authorization, raw/selection["adapter"], selection["adapter_sha256"], training,
        {"training-selection.json": raw/"selection.json", "training-history.json": raw/"history.json"},
        dict(chosen_epoch=selection["chosen_epoch"]), work)


def freeze_heldout_checked(authorization, name="v1-epoch-2", checks=WORK/"run",
                           work=ROOT/"writer-sft-v1e2-heldout"):
    """Seal a v1 epoch adapter chosen by the v2 run's draft check of the v1 baseline."""
    if not authorization:
        raise io.AuditError("freezing a held-out packet requires an explicit authorization")
    path, sha = baseline_adapters()[name]
    record = Path(checks)/"raw"/f"baseline-{name}.json"
    collected(checks)
    if io.read(record)["adapter_sha256"] != sha:
        raise io.AuditError("draft-check record does not match the collected run or adapter")
    return heldout_packet(authorization, path, sha, BASELINE, {"draft-check.json": record},
        dict(adapter_name=name, chosen_by="v2 run draft check of v1 epochs: fewest failures"), work)


def heldout_packet(authorization, adapter, adapter_sha256, training, records, provenance, work):
    import offset_modal
    manifest, _, _ = load_package()
    training_plan = io.read(Path(training)/"plan.json")
    if training_plan["package_manifest_sha256"] != manifest["manifest_sha256"] or io.sha(adapter) != adapter_sha256:
        raise io.AuditError("adapter was trained on a different package or changed")
    body = Path(work)/"packet"
    body.mkdir(parents=True)
    shutil.copy2(adapter, body/"adapter.safetensors")
    for name, source in records.items():
        shutil.copy2(source, body/name)
    for name in ("writer_train.py", "offset_checkpoint.py"):
        shutil.copy2(ROOT/name, body/name)
    code = body/"game_memory"
    code.mkdir()
    for f in Path("game_memory").glob("*.py"):
        shutil.copy2(f, code/f.name)
    cohort = io.read(ROOT/"cohort.json")
    io.save(body/"heldout.json", heldout_plan(cohort, manifest["validation_papers"], manifest["manifest_sha256"]))
    hashes = {str(f.relative_to(body)): io.sha(f) for f in sorted(body.rglob("*")) if f.is_file()}
    cap = STARTUP+HELDOUT_SECONDS+SHUTDOWN
    plan = dict(study=VERSION+"-heldout", scope="writer-teacher-sft-heldout", base_model=runtime.MODEL_ID,
        base_revision=runtime.REVISION, adapter_sha256=adapter_sha256, **provenance,
        training_plan_sha256=io.sha(Path(training)/"plan.json"), package_manifest_sha256=manifest["manifest_sha256"],
        notebook_tokens=HARD, writer_output_tokens=WRITER_OUTPUT_TOKENS, image_env="runtime.ENV",
        heldout_writer_updates=sum(2*len(cohort["papers"][p]["chunks"]) for p in manifest["validation_papers"]),
        student_tokenizer_sha256=io.sha(offset_modal.STUDENT_TOKENIZER),
        gpu="A10", concurrency=1, retries=0, cap_seconds=cap, allocation_seconds=cap,
        startup_seconds=STARTUP, execution_seconds=cap-STARTUP-SHUTDOWN, shutdown_seconds=SHUTDOWN,
        payload_sha256=hashes, local_sdk_site_packages=offset_modal.SDK, results_volume="memory-research-results",
        cache_volume="memory-research-cache", parent_image=offset_modal.transport.PARENT, region="eu-west")
    io.save(body/"plan.json", plan)
    io.save(body/"authority.json", dict(scope=plan["scope"], aggregate_seconds=cap,
        plan_sha256=io.sha(body/"plan.json"), instruction=authorization))
    print(f"Frozen adapter {adapter_sha256[:12]} for {plan['heldout_writer_updates']} held-out writer "
          f"updates under a {cap}-second A10 cap.")
    return plan


def run(packet, out, commit):
    """Modal entry point: train, select, then write held-out chains with the selected adapter."""
    import gc
    import traceback
    import zipfile
    import torch
    from transformers import AutoModelForCausalLM
    from game_memory import longbench_qasper as q

    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))
    try:
        plan = io.read(packet/"plan.json")
        for name, receipt in plan["payload_sha256"].items():
            if io.sha(packet/name) != receipt:
                raise io.AuditError("training payload bytes changed")
        authority = io.read(packet/"authority.json")
        if (authority["plan_sha256"] != io.sha(packet/"plan.json") or authority["scope"] != plan["scope"]
                or authority["aggregate_seconds"] != plan["allocation_seconds"]):
            raise io.AuditError("launch authority does not match the frozen training plan")
        gpu = torch.cuda.get_device_name()
        if gpu not in ("NVIDIA A10", "NVIDIA A10G"):
            raise io.AuditError("training requires the planned A10")
        snapshot = q.cached_model_path()
        if io.sha(snapshot/"tokenizer.json") != plan["student_tokenizer_sha256"]:
            raise io.AuditError("writer tokenizer differs from the frozen asset")
        tok = runtime.cached_tokenizer(snapshot)
        train = tokenized(tok, io.read(packet/"package-train.json"))
        validation = tokenized(tok, io.read(packet/"package-validation.json"))
        io.save(out/"entry.json", dict(device=gpu, snapshot=str(snapshot), train_rows=len(train),
            validation_rows=len(validation), train_tokens=sum(len(i) for i, _, _ in train)))
        commit()
        torch.manual_seed(SEED)
        torch.cuda.manual_seed_all(SEED)
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")  # CPU only in the rehearsal.
        model = AutoModelForCausalLM.from_pretrained(str(snapshot), local_files_only=True,
            trust_remote_code=False, use_safetensors=True, dtype=torch.float16,
            attn_implementation="sdpa").to(device)
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        model.config.use_cache = False
        modules = reader.attach_lora(model)
        print(f"Stock base loaded with {len(modules)} LoRA modules. Training {len(train)} rows.", flush=True)
        selection = fit(model, train, validation, out, device=device, deadline=began+plan["train_seconds"],
                        commit=commit, tok=tok, validation_rows=io.read(packet/"package-validation.json"))
        try:
            baseline_checks(model, tok, validation, io.read(packet/"package-validation.json"), out,
                {n: (packet/"baseline"/f"{n}.safetensors", sha) for n, sha in plan["baseline_adapters"].items()},
                device=device, deadline=began+plan["train_seconds"]+plan["baseline_seconds"], commit=commit)
        except TimeoutError as trouble:  # The baseline is diagnostic; keep the selected adapter's chains.
            outcome["baseline_error"] = str(trouble)
        torch.cuda.synchronize()
        outcome["peak_training_allocated_bytes"] = torch.cuda.max_memory_allocated(device)
        del model
        gc.collect()
        torch.cuda.empty_cache()
        print(f"Selected epoch {selection['chosen_epoch']}. Writing held-out chains.", flush=True)
        write_heldout(io.read(packet/"heldout.json"), out, out/selection["adapter"], selection["adapter_sha256"],
                      began+plan["execution_seconds"]-120, commit)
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


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "freeze":
        freeze(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "freeze-heldout":
        freeze_heldout(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "freeze-heldout-v1e2":
        freeze_heldout_checked(sys.argv[2])
    else:
        sys.exit("usage: writer_train.py freeze|freeze-heldout AUTHORIZATION")
