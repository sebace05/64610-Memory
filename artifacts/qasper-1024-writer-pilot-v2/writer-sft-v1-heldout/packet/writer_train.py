"""Supervised LoRA fine-tune of the stock Qwen writer on the quote-v3 teacher package.

Starts from the pinned stock Qwen3-4B-Instruct-2507 weights, never from an
existing writer adapter. The adapter shape and FP16 recipe match the 1,024-token
budget writer (rank-8 query/value LoRA, alpha 16) so the later pair comparison
loads both the same way. Loss covers only the target notebook and its EOS.

Three fixed epochs; the epoch with the lowest token-weighted validation loss is
selected. The selected adapter then writes complete chains for the six
validation papers in both formats through the evaluation writer path
(longbench_qasper._run_shard, v4 checked writer, 1,024-token notebook).
"""
from dataclasses import asdict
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
from game_memory import checked_paper_memory as checked
from game_memory import qasper_reader_finetune as reader
from offset_checkpoint import FORMATS, FULL, HARD, training_tokens

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT/"teacher-data-v3"/"package-v2"
WORK = ROOT/"writer-sft-v1"
VERSION = "qasper-writer-teacher-sft-v1"
PACKAGE_VERSION = "qasper-writer-quote-teacher-v3.1-r2"
EPOCHS = 3
ACCUMULATION = 8
LEARNING_RATE = 1e-4
SEED = 0
# Allocation: startup, training, held-out chains, shutdown (A10 seconds).
STARTUP, TRAIN_SECONDS, HELDOUT_SECONDS, SHUTDOWN = 300, 6600, 3600, 60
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


def tokenized(tok, rows):
    """Exactly the tokens the package measured; the prompt is masked from the loss."""
    out = []
    for row in rows:
        ids, labels = training_tokens(tok, row)
        if len(ids) != row["full_sequence_tokens"] or len(ids) > FULL:
            raise io.AuditError("training row length differs from the package")
        out.append((ids, labels))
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
    hashes = {str(f.relative_to(body)): io.sha(f) for f in sorted(body.rglob("*")) if f.is_file()}
    cap = STARTUP+TRAIN_SECONDS+HELDOUT_SECONDS+SHUTDOWN
    plan = dict(study=VERSION, scope="writer-teacher-sft", base_model=runtime.MODEL_ID,
        base_revision=runtime.REVISION, starts_from="stock pinned base weights; no existing adapter",
        lora=dict(rank=reader.RANK, alpha=reader.ALPHA, modules=["q_proj", "v_proj"]),
        dtype="float16", epochs=EPOCHS, accumulation=ACCUMULATION, learning_rate=LEARNING_RATE,
        weight_decay=0, clip_norm=1.0, seed=SEED, selection="lowest token-weighted validation loss",
        train_rows=len(train), validation_rows=len(validation), max_sequence_tokens=FULL,
        notebook_tokens=HARD, writer_output_tokens=WRITER_OUTPUT_TOKENS,
        heldout_writer_updates=sum(2*len(cohort["papers"][p]["chunks"]) for p in manifest["validation_papers"]),
        package_manifest_sha256=manifest["manifest_sha256"],
        student_tokenizer_sha256=io.sha(offset_modal.STUDENT_TOKENIZER),
        gpu="A10", concurrency=1, retries=0, cap_seconds=cap, allocation_seconds=cap,
        startup_seconds=STARTUP, execution_seconds=cap-STARTUP-SHUTDOWN, shutdown_seconds=SHUTDOWN,
        train_seconds=TRAIN_SECONDS, payload_sha256=hashes,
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


def validation_loss(model, rows, device):
    """Token-weighted target NLL and the per-row mean, teacher-forced."""
    import torch
    total, tokens, per_row = 0., 0, []
    model.eval()
    with torch.inference_mode():
        for ids, labels in rows:
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                loss = model(input_ids=torch.tensor([ids], device=device),
                             labels=torch.tensor([labels], device=device), use_cache=False).loss
            n = sum(x != -100 for x in labels[1:])  # Causal LM loss predicts labels[1:].
            value = float(loss)
            if not value == value or value in (float("inf"), float("-inf")):
                raise FloatingPointError("nonfinite validation loss")
            total += value*n
            tokens += n
            per_row.append(value)
    model.train()
    return dict(token_weighted=total/tokens, row_mean=sum(per_row)/len(per_row), target_tokens=tokens)


def fit(model, train, validation, out, *, device, deadline, commit, epochs=EPOCHS,
        accumulation=ACCUMULATION, learning_rate=LEARNING_RATE, seed=SEED, clock=time.monotonic):
    """Fixed epochs of LoRA SFT; save every epoch; select by validation loss."""
    import torch
    from safetensors.torch import save_file
    params = [p for name, p in model.named_parameters() if p.requires_grad]
    if not params or any(not name.endswith((".a", ".b")) for name, p in model.named_parameters() if p.requires_grad):
        raise io.AuditError("base model weights are not frozen")
    optimizer = torch.optim.AdamW(params, lr=learning_rate, weight_decay=0)
    amp = device.type == "cuda"
    scaler = torch.amp.GradScaler(device.type, enabled=amp)
    history = [dict(epoch=0, validation=validation_loss(model, validation, device))]
    commit()
    model.train()
    with (out/"train-events.jsonl").open("x", encoding="utf-8") as trace:
        for epoch in range(1, epochs+1):
            order = list(range(len(train)))
            random.Random(seed+epoch).shuffle(order)
            losses, steps, retries, started = [], 0, 0, clock()
            for start in range(0, len(order), accumulation):
                group = order[start:start+accumulation]
                for attempt in range(1, 17):
                    optimizer.zero_grad(set_to_none=True)
                    group_losses = []
                    for i in group:
                        if clock() >= deadline:
                            raise TimeoutError("training stage reached its time allowance")
                        ids, labels = train[i]
                        with torch.autocast(device.type, dtype=torch.float16, enabled=amp):
                            loss = model(input_ids=torch.tensor([ids], device=device),
                                         labels=torch.tensor([labels], device=device), use_cache=False).loss
                        if not torch.isfinite(loss):
                            raise FloatingPointError("nonfinite writer training loss")
                        scaler.scale(loss/len(group)).backward()
                        group_losses.append(float(loss.detach()))
                    scaler.unscale_(optimizer)
                    norm = torch.nn.utils.clip_grad_norm_(params, 1.)
                    old = scaler.get_scale()
                    scaler.step(optimizer)
                    scaler.update()
                    overflow = amp and scaler.get_scale() < old
                    _trace(trace, dict(event="optimizer_step", epoch=epoch, group_start=start, rows=group,
                        attempt=attempt, losses=group_losses, overflow=overflow, scale_before=old,
                        scale_after=scaler.get_scale(),
                        gradient_norm=float(norm) if torch.isfinite(norm) else None))
                    if overflow:
                        retries += 1
                        if attempt == 16:
                            raise FloatingPointError("writer gradient overflow persisted")
                        continue
                    if not torch.isfinite(norm):
                        raise FloatingPointError("nonfinite writer adapter gradient")
                    losses.extend(group_losses)
                    steps += 1
                    break
            path = out/f"epoch-{epoch}.safetensors"
            save_file(reader._adapter_state(model), str(path))
            history.append(dict(epoch=epoch, train_loss=sum(losses)/len(losses), optimizer_steps=steps,
                overflow_retries=retries, epoch_seconds=clock()-started, adapter_sha256=io.sha(path),
                validation=validation_loss(model, validation, device)))
            io.save(out/f"epoch-{epoch}.json", history[-1])
            commit()
    io.save(out/"history.json", history)
    best = min(history[1:], key=lambda h: h["validation"]["token_weighted"])
    selection = dict(chosen_epoch=best["epoch"], adapter=f"epoch-{best['epoch']}.safetensors",
                     adapter_sha256=best["adapter_sha256"], rule="lowest token-weighted validation loss",
                     stock_validation=history[0]["validation"], chosen_validation=best["validation"])
    io.save(out/"selection.json", selection)
    commit()
    return selection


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


def freeze_heldout(authorization, training=WORK/"run", work=ROOT/"writer-sft-v1-heldout"):
    """Seal the selected adapter of a completed, collected training run for held-out chains."""
    import offset_modal
    if not authorization:
        raise io.AuditError("freezing a held-out packet requires an explicit authorization")
    raw = Path(training)/"raw"
    selection, history = io.read(raw/"selection.json"), io.read(raw/"history.json")
    best = min(history[1:], key=lambda h: h["validation"]["token_weighted"])
    received = io.read(Path(training)/"call-outcome.json")
    if (not received["complete"] or io.sha(raw/"bundle.zip") != received["bundle_sha256"] or
            selection["chosen_epoch"] != best["epoch"] or io.sha(raw/selection["adapter"]) != selection["adapter_sha256"]
            or best["adapter_sha256"] != selection["adapter_sha256"]):
        raise io.AuditError("training run, selection and adapter do not agree")
    manifest, _, _ = load_package()
    training_plan = io.read(Path(training)/"plan.json")
    if training_plan["package_manifest_sha256"] != manifest["manifest_sha256"]:
        raise io.AuditError("adapter was trained on a different package")
    body = Path(work)/"packet"
    body.mkdir(parents=True)
    shutil.copy2(raw/selection["adapter"], body/"adapter.safetensors")
    for name in ("selection.json", "history.json"):
        shutil.copy2(raw/name, body/("training-"+name))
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
        base_revision=runtime.REVISION, adapter_sha256=selection["adapter_sha256"],
        chosen_epoch=selection["chosen_epoch"], training_plan_sha256=io.sha(Path(training)/"plan.json"),
        training_bundle_sha256=received["bundle_sha256"], package_manifest_sha256=manifest["manifest_sha256"],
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
    print(f"Frozen epoch-{plan['chosen_epoch']} adapter for {plan['heldout_writer_updates']} held-out writer "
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
            validation_rows=len(validation), train_tokens=sum(len(i) for i, _ in train)))
        commit()
        torch.manual_seed(SEED)
        torch.cuda.manual_seed_all(SEED)
        device = torch.device("cuda")
        model = AutoModelForCausalLM.from_pretrained(str(snapshot), local_files_only=True,
            trust_remote_code=False, use_safetensors=True, dtype=torch.float16,
            attn_implementation="sdpa").to(device)
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        model.config.use_cache = False
        modules = reader.attach_lora(model)
        print(f"Stock base loaded with {len(modules)} LoRA modules. Training {len(train)} rows.", flush=True)
        selection = fit(model, train, validation, out, device=device,
                        deadline=began+plan["train_seconds"], commit=commit)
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
    else:
        sys.exit("usage: writer_train.py freeze|freeze-heldout AUTHORIZATION")
