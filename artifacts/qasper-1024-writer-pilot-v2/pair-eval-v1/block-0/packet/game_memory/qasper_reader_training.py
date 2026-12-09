"""A bounded LoRA overfit and independent reload check on the production QASPER reader."""
from collections import Counter
from dataclasses import asdict
import gc
import hashlib
from importlib import metadata
import json
import math
from pathlib import Path
import random
import time

from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import qasper_reader_sft as sft
from . import transformers_model as tm


PROTOCOL = dict(version="qasper-reader-lora-smoke-v1", seed=0, rank=16, alpha=32,
                modules=["q_proj", "k_proj", "v_proj", "o_proj"], learning_rate=1e-4,
                microbatch=1, dropout=0.0, max_epochs=10, check_every=2,
                train_nll_fraction=0.55, train_exact_fraction=0.75, reload_nll_tolerance=1e-5)
FIXED_PROTOCOL = dict(version="qasper-reader-budget-fixed-v1", seed=0, rank=16, alpha=32,
                      modules=["q_proj", "k_proj", "v_proj", "o_proj"], learning_rate=1e-4,
                      microbatch=1, dropout=0.0, epochs=2, reload_nll_tolerance=1e-5)


def load_adapter(reader, path):
    """Attach a saved adapter to a dedicated serving reader after checking both model revisions."""
    config = io.read(Path(path) / "adapter_config.json")
    if (reader.config.model_id != runtime.MODEL_ID or reader.config.revision != runtime.REVISION
            or config["base_model_name_or_path"] != reader.config.model_id
            or config["revision"] != reader.config.revision or config["task_type"] != "CAUSAL_LM"):
        raise io.AuditError("adapter and base model identity mismatch")
    from peft import PeftModel
    reader._model = PeftModel.from_pretrained(reader._model, str(path), is_trainable=False).eval()


def frozen_digest(model):
    """Hash every frozen base parameter in small blocks, including the input and output embeddings."""
    import torch
    h = hashlib.sha256()
    for name, p in model.named_parameters():
        if ".lora_" in name:
            continue
        if p.requires_grad:
            raise io.AuditError("trainable base parameter: " + name)
        h.update(name.encode())
        for piece in p.detach().reshape(-1).split(1 << 20):
            h.update(piece.cpu().contiguous().view(torch.uint8).numpy())
    return h.hexdigest()


def loss(model, encoded):
    import torch
    ids = torch.tensor([encoded["input_ids"]], device="cuda")
    labels = torch.tensor([encoded["labels"]], device="cuda")
    return model(input_ids=ids, labels=labels, use_cache=False).loss


def score(reader, rows, encodings, template, *, trace=None, commit=None):
    import torch
    records = {}
    reader._model.eval()
    if trace is not None:
        trace.mkdir(parents=True, exist_ok=True)
    for row in rows:
        rid = row["id"]
        messages = q.reader_messages(template, row["context"], row["question"])
        if trace is not None:
            key = q.text_sha(rid)
            io.save(trace / (key + "-request.json"), dict(id=rid, purpose="reader",
                    messages=[asdict(m) for m in messages], context_sha256=row["context_sha256"]))
            commit()
        out, ids = reader.generate_with_ids(messages, purpose="reader")
        if trace is not None:
            io.save(trace / (key + "-response.json"), dict(id=rid, output=asdict(out), ids=ids))
            commit()
        encoded = encodings[rid]
        with torch.inference_mode():
            nll = loss(reader._model, encoded).item()
        if not math.isfinite(nll) or out.input_tokens != encoded["prompt_tokens"]:
            raise io.AuditError("invalid teacher-forced loss or serving prefix")
        records[rid] = dict(**asdict(out), ids=ids, nll=nll, target_tokens=encoded["target_tokens"],
                            exact=out.text.strip() == row["target"], target=row["target"], split=row["split"])
    return records


def metrics(records):
    items = list(records.values())
    tokens = sum(r["target_tokens"] for r in items)
    return dict(n=len(items), exact=sum(r["exact"] for r in items),
                nll=sum(r["target_tokens"]*r["nll"] for r in items) / tokens,
                target_tokens=tokens, input_tokens=sum(r["input_tokens"] for r in items),
                generated_tokens=sum(r["output_tokens"] for r in items),
                generation_seconds=sum(r["elapsed_seconds"] for r in items))


def learned(records, base_nll):
    summary = metrics(records)
    correct = {r["target"] if r["target"] in {"yes", "no", sft.ABSTAIN} else "text"
               for r in records.values() if r["exact"]}
    return (summary["nll"] <= PROTOCOL["train_nll_fraction"] * base_nll
            and summary["exact"] >= PROTOCOL["train_exact_fraction"] * summary["n"]
            and correct == {"yes", "no", sft.ABSTAIN, "text"})


def checked_rows(packet, reader):
    manifest = io.read(packet / "batch/manifest.json")
    tokenizer = reader._tokenizer
    template = q.reader_template(packet / "dataset2prompt.json")
    if (manifest["rows_sha256"] != io.sha(packet / "batch/rows.jsonl")
            or manifest["revision"] != runtime.REVISION or manifest["reader"] != q.READER_VERSION
            or manifest["tokenizer_files"] != sft.TOKENIZER_HASHES
            or any(io.sha(q.cached_model_path()/name) != digest for name, digest in sft.TOKENIZER_HASHES.items())
            or manifest["chat_template_sha256"] != q.text_sha(tokenizer.chat_template)
            or manifest["reader_template_sha256"] != q.text_sha(template)):
        raise io.AuditError("sealed training inputs or tokenizer identity differ")
    rows = io._jsonl(packet / "batch/rows.jsonl")
    sft.check_groups(rows)
    encodings = {}
    for row in rows:
        enc = sft.encode(row, tokenizer, template)
        if (row["encoded_sha256"] != io.digest([enc["input_ids"], enc["labels"]])
                or any(row[k] != enc[k] for k in ("prompt_tokens", "target_tokens", "context_tokens"))):
            raise io.AuditError("local and GPU token boundaries differ")
        encodings[row["id"]] = enc
    if len(encodings) != len(rows) or dict(Counter(r["split"] for r in rows)) != manifest["split_rows"]:
        raise io.AuditError("missing or duplicate row identity")
    return rows, encodings, template


def train(packet, out, commit, *, fixed=False):
    import torch
    from peft import LoraConfig, get_peft_model

    reader = tm.TransformersModel(tm.TransformersConfig(revision=runtime.REVISION))
    rows, encodings, template = checked_rows(packet, reader)
    train_rows = [r for r in rows if r["split"] == "train"]
    val_rows = [r for r in rows if r["split"] == "validation"]
    base = score(reader, rows, encodings, template, trace=out / "calls/stock" if fixed else None, commit=commit)
    io.save(out / "stock.json", base)
    base_nll = metrics({r["id"]: base[r["id"]] for r in train_rows})["nll"]
    protocol = FIXED_PROTOCOL if fixed else PROTOCOL
    config = LoraConfig(task_type="CAUSAL_LM", r=protocol["rank"], lora_alpha=protocol["alpha"],
                        target_modules=protocol["modules"], lora_dropout=protocol["dropout"],
                        bias="none", revision=runtime.REVISION)
    model = get_peft_model(reader._model, config, revision=runtime.REVISION)
    reader._model = model
    params = [p for p in model.parameters() if p.requires_grad]
    digest = frozen_digest(model)
    if not params or not all(p.dtype == torch.float32 for p in params):
        raise io.AuditError("expected full-precision trainable adapters on a frozen base")
    io.save(out / "initial.json", dict(frozen_base_sha256=digest, trainable=sum(p.numel() for p in params),
                                       total=sum(p.numel() for p in model.parameters()), reader=reader.metadata))
    commit()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    optimizer = torch.optim.AdamW(params, lr=protocol["learning_rate"], weight_decay=0)
    scaler = torch.amp.GradScaler("cuda", init_scale=32)
    train_steps = 0
    epochs = protocol["epochs"] if fixed else protocol["max_epochs"]
    for epoch in range(1, epochs + 1):
        model.train()
        torch.cuda.reset_peak_memory_stats()
        epoch_start = time.monotonic()
        order = train_rows.copy()
        random.Random(protocol["seed"] + epoch).shuffle(order)
        steps = []
        for row in order:
            optimizer.zero_grad(set_to_none=True)
            item = encodings[row["id"]]
            value = loss(model, item)
            scaler.scale(value).backward()
            scaler.unscale_(optimizer)
            norm = torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True).item()
            v = value.item()
            if not math.isfinite(v):
                raise io.AuditError("nonfinite training loss")
            scaler.step(optimizer)
            scaler.update()
            steps.append(dict(id=row["id"], loss=v, gradient_norm=norm, context_tokens=row["context_tokens"],
                              input_tokens=len(item["input_ids"]), target_tokens=row["target_tokens"]))
        elapsed = time.monotonic() - epoch_start
        train_steps += len(steps)
        io.save(out / f"epoch-{epoch:02}.json", dict(steps=steps, seconds=elapsed,
                peak_cuda_bytes=torch.cuda.max_memory_allocated()))
        commit()
        if not fixed and epoch % PROTOCOL["check_every"] == 0:
            trained = score(reader, train_rows, encodings, template)
            io.save(out / f"train-greedy-{epoch:02}.json", trained)
            print("epoch", epoch, "train", metrics(trained), flush=True)
            if learned(trained, base_nll):
                break
    optimizer.zero_grad(set_to_none=True)
    if fixed:
        trained = score(reader, train_rows, encodings, template, trace=out / "calls/trained", commit=commit)
    result = {**trained, **score(reader, val_rows, encodings, template,
                                trace=out / "calls/trained" if fixed else None, commit=commit)}
    io.save(out / "before-reload.json", result)
    model.save_pretrained(out / "adapter", safe_serialization=True, save_embedding_layers=False)
    base_after = frozen_digest(model)
    io.save(out / "training.json", dict(epochs=epoch, steps=train_steps, frozen_before=digest,
            frozen_after=base_after, learned=None if fixed else learned(trained, base_nll), stock_train_nll=base_nll))
    commit()


def execute(packet, out, commit):
    return _execute(packet, out, commit, fixed=False)


def execute_fixed(packet, out, commit):
    """Train one predeclared mixed-format adapter on the frozen packet and verify its reload."""
    manifest = io.read(packet / "batch/manifest.json")
    if manifest.get("protocol") != FIXED_PROTOCOL or not manifest.get("papers"):
        raise io.AuditError("unexpected fixed-epoch training packet")
    return _execute(packet, out, commit, fixed=True)


def _execute(packet, out, commit, *, fixed):
    import torch
    started = time.monotonic()
    config = tm.TransformersConfig(revision=runtime.REVISION)
    host, _ = runtime.runtime_and_cache(tm, config, q.cached_model_path())
    versions = {k: metadata.version(k) for k in ("peft", "accelerate")}
    if versions != {"peft": "0.17.1", "accelerate": "1.10.1"}:
        raise io.AuditError("unexpected adapter runtime")
    io.save(out / "runtime.json", dict(**host, training_libraries=versions, protocol=FIXED_PROTOCOL if fixed else PROTOCOL))
    train(packet, out, commit, fixed=fixed)
    gc.collect()
    torch.cuda.empty_cache()
    fresh = tm.TransformersModel(config)
    load_adapter(fresh, out / "adapter")
    rows, encoded, template = checked_rows(packet, fresh)
    reloaded = score(fresh, rows, encoded, template, trace=out / "calls/reloaded" if fixed else None, commit=commit)
    before = io.read(out / "before-reload.json")
    initial = io.read(out / "training.json")
    io.save(out / "reloaded.json", reloaded)
    token_mismatches = [k for k in before if before[k]["ids"] != reloaded[k]["ids"]]
    nll_drift = max(abs(before[k]["nll"] - reloaded[k]["nll"]) for k in before)
    steps = [s for p in sorted(out.glob("epoch-*.json")) for s in io.read(p)["steps"]]
    base_reload = frozen_digest(fresh._model)
    gates = dict(learned=initial["learned"], frozen_base=initial["frozen_before"] == initial["frozen_after"] == base_reload,
                 reload_tokens=not token_mismatches, reload_nll=nll_drift <= PROTOCOL["reload_nll_tolerance"],
                 full_budget_backward=any(s["context_tokens"] == q.BUDGET and s["gradient_norm"] > 0 for s in steps),
                 reload_frozen=not any(p.requires_grad for p in fresh._model.parameters()),
                 train_only={s["id"] for s in steps} == {r["id"] for r in rows if r["split"] == "train"})
    stock = io.read(out / "stock.json")
    if fixed:
        manifest = io.read(packet / "batch/manifest.json")
        train_ids = [r["id"] for r in rows if r["split"] == "train"]
        gates.pop("learned")
        gates.pop("full_budget_backward")
        gates["fixed_schedule"] = (
            initial["epochs"] == FIXED_PROTOCOL["epochs"]
            and len(steps) == initial["steps"] == manifest["planned_optimizer_steps"]
            and Counter(s["id"] for s in steps) == {k: FIXED_PROTOCOL["epochs"] for k in train_ids}
            and len(stock) + len(before) + len(reloaded) == manifest["planned_generation_calls"])
    summary = {name: {fold: metrics({k:v for k,v in rec.items() if v["split"] == fold})
                      for fold in ("train","validation")} for name, rec in (("stock",stock),("reload",reloaded))}
    report = dict(gates=gates, passed=all(gates.values()), metrics=summary, reload_max_nll_drift=nll_drift,
                  token_mismatches=token_mismatches, reload_base_sha256=base_reload, elapsed_seconds=time.monotonic()-started,
                  steps=initial["steps"], epochs=initial["epochs"], adapter_sha256=io.sha(out / "adapter/adapter_model.safetensors"))
    if fixed:
        report.update(training_manifest_sha256=io.sha(packet / "batch/manifest.json"),
                      adapter_config_sha256=io.sha(out / "adapter/adapter_config.json"),
                      frozen_before=initial["frozen_before"], frozen_after=initial["frozen_after"])
    io.save(out / "verification.json", report)
    commit()
    if not report["passed"]:
        raise io.AuditError("reader smoke failed: " + json.dumps(gates))
