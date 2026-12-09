"""Small, source-checked writer LoRA pilot before retraining the reader.

The frozen v4 chains provide the input state and ordinary targets. A few
reviewed corrections add facts available in the current chunk or prior state.
Questions and answers are never included in model-facing writer messages.
"""

from dataclasses import asdict
import argparse
import json
import os
from pathlib import Path
import random
import time

from . import checked_paper_memory as checked
from . import evaluation_io as io
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample
from . import qasper_reader_finetune as reader
from .components import MemoryContext
from .notebook_check import check_notebook
from .transformers_model import TransformersConfig, TransformersModel

VERSION = "qasper-writer-lora-v1"
BUDGET_VERSION = "qasper-writer-budget-lora-v1"
MAX_TRAIN_TOKENS = 3000  # The measured 3,442-token fit nearly filled 16 GiB.
BASE_ROWS = 40
CORRECTION_REPEATS = 4
EPOCHS = 1
ACCUMULATION = 8
LEARNING_RATE = 1e-4

# Each fact was checked against the original article and the complete frozen
# notebook chain. These are genuine omissions, not exact-phrase mismatches.
# The proof must occur in the writer's current chunk or previous notebook.
CORRECTIONS = (
    ("1906.11180", "json", 0, "via a SPARQL query to the KB", "SPARQL", "train"),
    ("1906.11180", "prose", 0, "via a SPARQL query to the KB", "SPARQL", "train"),
    ("2001.05284", "json", 1, "8.7M annotated anonymised user utterances", "8.7M", "train"),
    ("1909.00338", "json", 5, "27,534 curated tweets", "27,534", "train"),
    ("1909.07512", "prose", 1, "trained on both Wikipedea Corpus and BooksCorpus", "BooksCorpus", "train"),
    ("1807.03367", "prose", 0, "dataset on Mechanical Turk involving human perception, action and communication", "Mechanical Turk", "train"),
    ("1809.10644", "json", 0, "300 Dimensional Glove Common Crawl Embeddings (840B Token)", "Common Crawl", "validation"),
)

# Independent original-training papers, excluded from adapter training. The
# markers name concrete source facts, not answer strings passed to the writer.
HOLDOUT = (
    ("1804.04225", "regular expressions", "regular expressions"),
    ("1809.04960", "from 50K to 4.8M", "4.8M"),
    ("1809.10644", "Glove Common Crawl Embeddings", "Common Crawl"),
)


def _prompt(tok, writer, previous, chunk, budget=reader.BUDGET):
    messages = writer._messages(previous, chunk, budget)
    return tok.apply_chat_template([asdict(m) for m in messages],
                                   tokenize=False, add_generation_prompt=True)


def _target(original, fmt, fact):
    if fmt == "prose":
        return original.rstrip() + "\n- " + fact
    value = json.loads(original)
    if not isinstance(value, dict) or "retained_source_fact" in value:
        raise io.AuditError("writer JSON target is not a shallow object")
    value["retained_source_fact"] = fact
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def reviewed_target(original, previous, chunk, fmt, fact, marker, split,
                    declared_split, count, prompt_tokens):
    """Reject corrections that leak hidden evidence or exceed the fixed fit cap."""
    if (split != declared_split or
            (fact not in previous and fact not in chunk) or
            marker.lower() in original.lower()):
        raise io.AuditError("reviewed writer correction is unsupported or redundant")
    target = _target(original, fmt, fact)
    check = check_notebook(target, format=fmt, limit=reader.BUDGET,
                           count_tokens=count)
    if not check.valid or check.state != target:
        raise io.AuditError("corrected writer target is invalid or over budget")
    if prompt_tokens + count(target) + 1 > MAX_TRAIN_TOKENS:
        raise io.AuditError("reviewed writer correction exceeds local fit cap")
    return target


def validate_targets(rows):
    """A writer request can repeat for weighting, but cannot have two targets."""
    targets = {}
    for row in rows:
        key = (row["article_id"], row["format"], row["chunk_index"])
        previous = targets.setdefault(key, row["target"])
        if previous != row["target"]:
            raise io.AuditError("same writer input has conflicting supervision targets")


def prepare(root, training_path, handoff_dir, tokenizer_path):
    """Bind every target to v4 chain bytes and writer-visible source evidence."""
    root = Path(root)
    training = sample.load_training(training_path)
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    reader.handoff_annotations(handoff_dir, [], training, count)
    replication_ids = sorted({row["paper_id"] for row in reader._lines(
        Path(handoff_dir)/"replication-fresh.jsonl")})
    validation = set(replication_ids[:20])
    corrections = {(aid, fmt, index): (fact, marker, split)
                   for aid, fmt, index, fact, marker, split in CORRECTIONS}
    if len(corrections) != len(CORRECTIONS):
        raise io.AuditError("duplicate reviewed writer correction")
    ordinary, corrected, observed = [], [], set()
    for filename in reader.HANDOFF_FILES:
        for chain in reader._lines(Path(handoff_dir)/filename):
            aid, fmt = chain["paper_id"], chain["format"]
            source, _ = sample.render_article(training[aid])
            writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
            previous = writer.empty()
            split = "validation" if aid in validation else "train"
            for step in chain["steps"]:
                index = step["chunk_index"]
                chunk = source[step["source_start"]:step["source_end"]]
                prompt = _prompt(tok, writer, previous, chunk)
                original = step["state"]
                common = dict(article_id=aid, format=fmt, chunk_index=index,
                    split=split, previous=previous, chunk=chunk,
                    source_sha256=chain["source_sha256"],
                    original_sha256=step["state_sha256"])
                key = (aid, fmt, index)
                if key in corrections:
                    fact, marker, declared_split = corrections[key]
                    target = reviewed_target(original, previous, chunk, fmt, fact,
                        marker, split, declared_split, count, count(prompt))
                    corrected.append(dict(**common, target=target,
                        correction_fact=fact, correction_marker=marker,
                        evidence_location="previous" if fact in previous else "current_chunk"))
                    observed.add(key)
                # A corrected input must have one supervision target only.
                if key not in corrections and count(prompt) + count(original) + 1 <= MAX_TRAIN_TOKENS:
                    ordinary.append(dict(**common, target=original,
                        correction_fact=None, correction_marker=None,
                        evidence_location=None))
                previous = original
    if observed != set(corrections):
        raise io.AuditError("reviewed writer correction missing from frozen chains")
    # Fixed paper-disjoint split. Sample only ordinary training rows; all
    # reviewed corrections remain in the package for separate analysis.
    train_base = [row for row in ordinary if row["split"] == "train"]
    random.Random(0).shuffle(train_base)
    train_base = train_base[:BASE_ROWS]
    val_base = [row for row in ordinary if row["split"] == "validation"][:10]
    train_rows = train_base + [row for row in corrected if row["split"] == "train"] * CORRECTION_REPEATS
    random.Random(0).shuffle(train_rows)
    validation_rows = val_base + [row for row in corrected if row["split"] == "validation"]
    validate_targets(train_rows)
    validate_targets(validation_rows)
    if len(train_base) != BASE_ROWS or not validation_rows:
        raise io.AuditError("writer pilot split is too small")
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"train.json", train_rows)
    io.save(root/"validation.json", validation_rows)
    manifest = dict(version=VERSION, writer_prompt=checked.AUTO_PROMPT_VERSION,
        model_id=runtime.MODEL_ID, revision=runtime.REVISION,
        notebook_budget=reader.BUDGET, max_train_tokens=MAX_TRAIN_TOKENS,
        base_rows=BASE_ROWS, correction_repeats=CORRECTION_REPEATS,
        epochs=EPOCHS, accumulation=ACCUMULATION, learning_rate=LEARNING_RATE,
        validation_article_ids=sorted(validation),
        correction_keys=[list(key) for key in sorted(observed)],
        source_sha256=io.sha(training_path),
        handoff_manifest_sha256=io.sha(Path(handoff_dir)/"manifest.json"),
        tokenizer_sha256=io.sha(Path(tokenizer_path)/"tokenizer.json"),
        train_sha256=io.sha(root/"train.json"), validation_sha256=io.sha(root/"validation.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return manifest


def prepare_budget(base_package, root, budget, cache):
    """Train on existing reviewed v4 targets that fit a smaller notebook."""
    if budget not in (512, 1024):
        raise io.AuditError("writer budget training needs 512 or 1,024 tokens")
    base, training, validation = _package(base_package, cache)
    if base["version"] != VERSION or base["notebook_budget"] != reader.BUDGET:
        raise io.AuditError("writer budget training needs the frozen 2,048 package")
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))

    def eligible(rows):
        kept = []
        for row in rows:
            writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
            prompt = _prompt(tok, writer, row["previous"], row["chunk"], budget)
            check = check_notebook(row["target"], format=row["format"],
                                   limit=budget, count_tokens=count)
            if (count(row["previous"]) <= budget and check.valid and
                    check.state == row["target"] and
                    count(prompt) + count(row["target"]) + 1 <= MAX_TRAIN_TOKENS):
                kept.append(row)
        validate_targets(kept)
        if not {row["format"] for row in kept} == {"prose", "json"}:
            raise io.AuditError("writer budget package lost a note format")
        return kept

    train_rows, validation_rows = eligible(training), eligible(validation)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"train.json", train_rows)
    io.save(root/"validation.json", validation_rows)
    manifest = {key:value for key,value in base.items() if key != "manifest_sha256"}
    manifest.update(version=BUDGET_VERSION, notebook_budget=budget,
        parent_manifest_sha256=base["manifest_sha256"],
        selection="existing-v4-targets-fitting-previous-and-final-budget-v1",
        base_rows=sum(not row["correction_fact"] for row in train_rows),
        train_sha256=io.sha(root/"train.json"),
        validation_sha256=io.sha(root/"validation.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return dict(notebook_budget=budget, training_rows=len(train_rows),
                validation_rows=len(validation_rows),
                manifest_sha256=manifest["manifest_sha256"])


def _package(root, cache):
    root = Path(root)
    manifest = io.read(root/"manifest.json")
    identity = manifest.pop("manifest_sha256")
    if (manifest.get("version") not in (VERSION, BUDGET_VERSION) or
            (manifest["version"] == VERSION and
             manifest.get("notebook_budget") != reader.BUDGET) or
            (manifest["version"] == BUDGET_VERSION and
             manifest.get("notebook_budget") not in (512, 1024)) or
            io.digest(manifest) != identity or
            io.sha(root/"train.json") != manifest["train_sha256"] or
            io.sha(root/"validation.json") != manifest["validation_sha256"] or
            io.sha(Path(cache)/"tokenizer.json") != manifest["tokenizer_sha256"]):
        raise io.AuditError("writer package differs from frozen manifest")
    manifest["manifest_sha256"] = identity
    return manifest, io.read(root/"train.json"), io.read(root/"validation.json")


def _tokens(tok, row, budget=reader.BUDGET):
    writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
    prompt = tok.encode(_prompt(tok, writer, row["previous"], row["chunk"], budget),
                        add_special_tokens=False)
    answer = tok.encode(row["target"], add_special_tokens=False) + [tok.eos_token_id]
    if len(prompt) + len(answer) > MAX_TRAIN_TOKENS:
        raise io.AuditError("writer training row exceeds measured local fit cap")
    return reader.supervised_tokens(prompt, answer)


def train(package, cache, output, authorization):
    """Fit one local LoRA epoch; retain every request, loss and failure."""
    import torch
    from safetensors.torch import save_file
    manifest, rows, validation = _package(package, cache)
    authority = io.read(authorization)
    if (set(authority) != {"scope", "instruction", "max_gpu_seconds"} or
            authority["scope"] != manifest["version"] or
            not isinstance(authority["instruction"], str) or not authority["instruction"].strip() or
            type(authority["max_gpu_seconds"]) is not int or authority["max_gpu_seconds"] < 1):
        raise io.AuditError("separate writer GPU authorization required")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    io.save(output/"run.json", dict(version=manifest["version"],
        package_path=str(Path(package)), notebook_budget=manifest["notebook_budget"],
        package_sha256=manifest["manifest_sha256"], authorization=authority,
        authorization_sha256=io.sha(authorization)))
    started = time.monotonic()
    try:
        tok, model, evidence = reader._load_model(cache, trainable=True)
        io.save(output/"runtime.json", evidence)
        modules = reader.attach_lora(model)
        prepared = [(_tokens(tok, row, manifest["notebook_budget"]), row) for row in rows]
        optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),
            lr=LEARNING_RATE, weight_decay=0)
        scaler = torch.amp.GradScaler("cuda")
        losses, tokens, retries = [], 0, 0
        model.train()
        with (output/"train-events.jsonl").open("x", encoding="utf-8") as trace:
            for start in range(0, len(prepared), ACCUMULATION):
                group = prepared[start:start+ACCUMULATION]
                for attempt in range(1, 17):
                    optimizer.zero_grad(set_to_none=True)
                    for (ids, labels), row in group:
                        if time.monotonic()-started >= authority["max_gpu_seconds"]:
                            raise TimeoutError("writer GPU ceiling reached")
                        request = dict(event="request", article_id=row["article_id"],
                            format=row["format"], chunk_index=row["chunk_index"],
                            correction=bool(row["correction_fact"]), attempt=attempt,
                            input_tokens=len(ids), target_sha256=reader._hash(row["target"]))
                        trace.write(json.dumps(request, sort_keys=True)+"\n"); trace.flush(); os.fsync(trace.fileno())
                        begin = time.perf_counter()
                        with torch.autocast("cuda", dtype=torch.float16):
                            loss = model(input_ids=torch.tensor([ids], device="cuda"),
                                labels=torch.tensor([labels], device="cuda")).loss
                        if not torch.isfinite(loss):
                            raise FloatingPointError("nonfinite writer training loss")
                        scaler.scale(loss/len(group)).backward()
                        torch.cuda.synchronize()
                        trace.write(json.dumps(dict(**{k:v for k,v in request.items() if k!="event"},
                            event="response", loss=float(loss.detach()),
                            elapsed_seconds=time.perf_counter()-begin), sort_keys=True)+"\n")
                        trace.flush(); os.fsync(trace.fileno())
                        losses.append(float(loss.detach())); tokens += len(ids)
                    scaler.unscale_(optimizer)
                    norm = torch.nn.utils.clip_grad_norm_(
                        (p for p in model.parameters() if p.requires_grad), 1.)
                    old = scaler.get_scale(); scaler.step(optimizer); scaler.update()
                    overflow = scaler.get_scale() < old
                    trace.write(json.dumps(dict(event="optimizer_step", group_start=start,
                        attempt=attempt, overflow=overflow, scale_before=old,
                        scale_after=scaler.get_scale(), gradient_norm=float(norm)
                        if torch.isfinite(norm) else None), sort_keys=True)+"\n")
                    trace.flush(); os.fsync(trace.fileno())
                    if overflow:
                        retries += 1
                        if attempt == 16:
                            raise FloatingPointError("writer gradient overflow persisted")
                        continue
                    if not torch.isfinite(norm):
                        raise FloatingPointError("nonfinite writer adapter gradient")
                    break
        path = output/"adapter.safetensors"
        save_file(reader._adapter_state(model), str(path))
        report = dict(version=manifest["version"], adapter_sha256=io.sha(path),
            package_sha256=manifest["manifest_sha256"], training_rows=len(rows),
            validation_rows=len(validation), notebook_budget=manifest["notebook_budget"],
            input_tokens=tokens,
            mean_loss=sum(losses)/len(losses), overflow_retries=retries,
            stage_seconds=time.monotonic()-started, modules=modules)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error),
            stage_seconds=time.monotonic()-started))
        raise


def run_holdout(package, training_path, handoff_dir, cache, adapter, output, authorization):
    """Run complete held-out writer chains with durable raw traces."""
    manifest, training_rows, _ = _package(package, cache)
    authority = io.read(authorization)
    if (authority.get("scope") != VERSION or
            type(authority.get("max_gpu_seconds")) is not int or
            authority["max_gpu_seconds"] < 1):
        raise io.AuditError("separate writer GPU authorization required")
    adapter = Path(adapter)
    train_report = io.read(adapter.parent/"report.json")
    if (train_report.get("package_sha256") != manifest["manifest_sha256"] or
            train_report.get("adapter_sha256") != io.sha(adapter)):
        raise io.AuditError("writer adapter differs from frozen training run")
    training = sample.load_training(training_path)
    if io.sha(training_path) != manifest["source_sha256"]:
        raise io.AuditError("writer holdout source differs")
    if {row["article_id"] for row in training_rows} & {aid for aid, _, _ in HOLDOUT}:
        raise io.AuditError("writer holdout article entered training")
    chains = {}
    for filename in reader.HANDOFF_FILES:
        for row in reader._lines(Path(handoff_dir)/filename):
            key = (row["paper_id"], row["format"])
            if row["paper_id"] in {aid for aid, _, _ in HOLDOUT}:
                if key in chains:
                    raise io.AuditError("duplicate holdout chain")
                chains[key] = row
    if len(chains) != 2*len(HOLDOUT):
        raise io.AuditError("holdout needs both frozen notebook formats")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/"units").mkdir()
    io.save(output/"run.json", dict(version=VERSION, kind="writer-holdout-full-chains",
        package_sha256=manifest["manifest_sha256"], adapter_sha256=io.sha(adapter),
        authorization=authority, authorization_sha256=io.sha(authorization),
        holdout=list(HOLDOUT)))
    completed = []
    started = time.monotonic()
    try:
        base = TransformersModel(TransformersConfig(model_id=str(cache),
            revision=runtime.REVISION, context_limit=65536,
            memory_max_new_tokens=10240, reader_max_new_tokens=reader.READER_CAP))
        reader.attach_lora(base._model)
        reader.load_adapter(base._model, adapter)
        base._model.eval()

        class AdaptedModel:
            @property
            def metadata(self):
                return {**base.metadata, "adapter_sha256": io.sha(adapter),
                        "training_package_sha256": manifest["manifest_sha256"]}

            def count_tokens(self, text):
                return base.count_tokens(text)

            def generate(self, messages, *, purpose):
                return base.generate(messages, purpose=purpose)

        model = AdaptedModel()
        io.save(output/"runtime.json", model.metadata)
        results = []
        for aid, evidence, marker in HOLDOUT:
            source, _ = sample.render_article(training[aid])
            if evidence.lower() not in source.lower():
                raise io.AuditError("holdout fact absent from source")
            for fmt in ("prose", "json"):
                chain = chains[(aid, fmt)]
                writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
                previous = writer.empty()
                if chain["source_sha256"] != reader._hash(source):
                    raise io.AuditError("holdout source hash differs from v4")
                for step in chain["steps"]:
                    if time.monotonic()-started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("writer holdout GPU ceiling reached")
                    index = step["chunk_index"]
                    chunk = source[step["source_start"]:step["source_end"]]
                    if reader._hash(chunk) != step["chunk_sha256"]:
                        raise io.AuditError("holdout chunk hash differs from v4")
                    unit_id = f"{aid}-{fmt}-{index:03d}"
                    unit = io.Unit(output/"units"/unit_id, model,
                                   started+authority["max_gpu_seconds"], time.monotonic)
                    unit.context = dict(step=index, article_id=aid, format=fmt,
                        source_chunk_sha256=reader._hash(chunk))
                    try:
                        step_started = time.perf_counter()
                        update = writer.update(previous, chunk, MemoryContext(reader.BUDGET),
                                               unit.logged)
                        io._write_line(unit.files["writes.jsonl"], dict(
                            previous_state=previous, state=update.memory,
                            update_events=list(update.events)))
                        summary = dict(article_id=aid, format=fmt, chunk_index=index,
                            source_sha256=reader._hash(source),
                            chunk_sha256=reader._hash(chunk),
                            previous_sha256=reader._hash(previous),
                            state=update.memory, state_sha256=reader._hash(update.memory),
                            stored_tokens=model.count_tokens(update.memory),
                            update_events=list(update.events),
                            input_tokens=unit.logged.input_tokens,
                            output_tokens=unit.logged.output_tokens,
                            generation_seconds=unit.logged.elapsed_seconds,
                            end_to_end_seconds=time.perf_counter()-step_started,
                            usage_complete=unit.logged.usage_complete,
                            model=model.metadata, writer=writer.metadata)
                        unit.complete(summary, lambda: None)
                    finally:
                        unit.close()
                    previous = update.memory
                    completed.append(unit_id)
                baseline = chain["steps"][-1]["state"]
                results.append(dict(article_id=aid, format=fmt,
                    baseline_state_sha256=reader._hash(baseline),
                    adapted_state_sha256=reader._hash(previous),
                    baseline_tokens=model.count_tokens(baseline),
                    adapted_tokens=model.count_tokens(previous),
                    baseline_fact_present=marker.lower() in baseline.lower(),
                    adapted_fact_present=marker.lower() in previous.lower(),
                    marker=marker, final_notebook=previous))
        report = dict(version=VERSION, kind="writer-holdout-full-chains",
            complete=True, writer_updates=len(completed), completed_units=completed,
            results=results, stage_seconds=time.monotonic()-started)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__,
            message=str(error), completed_units=completed,
            stage_seconds=time.monotonic()-started))
        raise


def audit_holdout(package, training_path, handoff_dir, cache, run):
    """Replay every saved held-out update before interpreting its final note."""
    manifest, training_rows, _ = _package(package, cache)
    training = sample.load_training(training_path)
    run = Path(run)
    identity = io.read(run/"run.json")
    report = io.read(run/"report.json")
    if (identity.get("package_sha256") != manifest["manifest_sha256"] or
            identity.get("kind") != "writer-holdout-full-chains" or
            report.get("kind") != identity["kind"] or not report.get("complete")):
        raise io.AuditError("writer holdout report differs from training package")
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    chains = {}
    for filename in reader.HANDOFF_FILES:
        for row in reader._lines(Path(handoff_dir)/filename):
            if row["paper_id"] in {aid for aid, _, _ in HOLDOUT}:
                key = (row["paper_id"], row["format"])
                if key in chains:
                    raise io.AuditError("duplicate frozen writer chain")
                chains[key] = row
    seen, final = [], {}
    for aid, _, _ in HOLDOUT:
        source, _ = sample.render_article(training[aid])
        for fmt in ("prose", "json"):
            chain = chains[(aid, fmt)]
            writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
            previous = writer.empty()
            for step in chain["steps"]:
                index = step["chunk_index"]
                chunk = source[step["source_start"]:step["source_end"]]
                unit_id = f"{aid}-{fmt}-{index:03d}"
                unit = run/"units"/unit_id
                io.verify_completion(unit)
                saved = io.read(unit/"summary.json")
                if (saved["article_id"] != aid or saved["format"] != fmt or
                        saved["chunk_index"] != index or
                        saved["previous_sha256"] != reader._hash(previous) or
                        saved["chunk_sha256"] != reader._hash(chunk) or
                        saved["state_sha256"] != reader._hash(saved["state"]) or
                        saved["stored_tokens"] != count(saved["state"]) or
                        saved["model"]["adapter_sha256"] != identity["adapter_sha256"] or
                        saved["writer"]["prompt_version"] != checked.AUTO_PROMPT_VERSION or
                        not saved["usage_complete"]):
                    raise io.AuditError(f"adapted writer chain differs: {unit_id}")
                reader._checked_note(saved["state"], fmt, count)
                events = io._jsonl(unit/"events.jsonl")
                requests = [event for event in events if event["event"] == "model_request"]
                responses = [event for event in events if event["event"] == "model_response"]
                expected = [asdict(message) for message in
                            writer._messages(previous, chunk, reader.BUDGET)]
                if (not requests or requests[0]["messages"] != expected or
                        requests[0]["purpose"] != "memory" or
                        len(requests) != len(responses) or
                        sum(x["input_tokens"] for x in responses) != saved["input_tokens"] or
                        sum(x["output_tokens"] for x in responses) != saved["output_tokens"]):
                    raise io.AuditError(f"adapted writer raw trace differs: {unit_id}")
                previous = saved["state"]
                seen.append(unit_id)
            final[(aid, fmt)] = previous
    if seen != report["completed_units"] or len(seen) != report["writer_updates"]:
        raise io.AuditError("writer holdout coverage differs")
    for item in report["results"]:
        if item["final_notebook"] != final[(item["article_id"], item["format"])]:
            raise io.AuditError("writer holdout result differs from raw chain")
    return dict(audited=True, writer_updates=len(seen), complete_chains=len(final),
                report_sha256=io.sha(run/"report.json"))


def review_packet(training_path, handoff_dir, tokenizer_path, output):
    """Expose writer-visible evidence and complete chains for offline target review."""
    training = sample.load_training(training_path)
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    reader.handoff_annotations(handoff_dir, [], training, count)
    validation = set(sorted({row["paper_id"] for row in reader._lines(
        Path(handoff_dir)/"replication-fresh.jsonl")})[:20])
    rows = []
    for filename in reader.HANDOFF_FILES:
        for chain in reader._lines(Path(handoff_dir)/filename):
            aid, fmt = chain["paper_id"], chain["format"]
            source, paragraphs = sample.render_article(training[aid])
            chunks = paper.chunk_text(source, reader.BUDGET, count)
            eligible, _ = sample.eligible_questions(
                training[aid], source, paragraphs, count, chunks)
            writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
            previous = writer.empty()
            steps = []
            for step in chain["steps"]:
                chunk = source[step["source_start"]:step["source_end"]]
                steps.append(dict(chunk_index=step["chunk_index"],
                    previous=previous, current_chunk=chunk, saved_note=step["state"],
                    previous_sha256=reader._hash(previous),
                    chunk_sha256=reader._hash(chunk),
                    saved_note_sha256=step["state_sha256"]))
                previous = step["state"]
            for item in eligible:
                indices = item["evidence"]["chunk_indices"]
                if not indices or any(type(i) is not int or i < 0 or i >= len(steps)
                                      for i in indices):
                    raise io.AuditError("writer review evidence chunk index differs")
                rows.append(dict(article_id=aid, question_id=item["id"], format=fmt,
                    split="validation" if aid in validation else "train",
                    source_sha256=chain["source_sha256"],
                    question_for_review_only=item["input"],
                    answers_for_review_only=item["answers"],
                    source_evidence_for_review_only=paragraphs[
                        item["evidence"]["paragraph_index"]]["text"],
                    candidate_steps=[steps[i] for i in indices],
                    full_chain=[dict(chunk_index=x["chunk_index"],
                        saved_note=x["saved_note"],
                        saved_note_sha256=x["saved_note_sha256"])
                        for x in steps],
                    final_note=steps[-1]["saved_note"],
                    review_instruction=("Inspect the full frozen chain before correction. "
                        "Add a target only when a needed source fact is visible in the "
                        "current chunk or previous note and genuinely absent from the "
                        "saved note; a paraphrase is not an omission. Questions and "
                        "answers are for offline review only.")))
    output = Path(output)
    with output.open("x", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False)+"\n")
    return dict(rows=len(rows), articles=len({x["article_id"] for x in rows}),
                sha256=io.sha(output), output=str(output))


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    for name in ("root", "training", "handoff", "tokenizer"):
        prep.add_argument(name)
    budget = sub.add_parser("prepare-budget")
    for name in ("base_package", "root", "budget", "cache"):
        budget.add_argument(name, type=int if name == "budget" else str)
    fit = sub.add_parser("train")
    for name in ("package", "cache", "output", "authorization"):
        fit.add_argument(name)
    held = sub.add_parser("holdout")
    for name in ("package", "training", "handoff", "cache", "adapter", "output", "authorization"):
        held.add_argument(name)
    audit = sub.add_parser("audit-holdout")
    for name in ("package", "training", "handoff", "cache", "run"):
        audit.add_argument(name)
    packet = sub.add_parser("review-packet")
    for name in ("training", "handoff", "tokenizer", "output"):
        packet.add_argument(name)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        result = prepare(args.root, args.training, args.handoff, args.tokenizer)
    elif args.command == "prepare-budget":
        result = prepare_budget(args.base_package, args.root, args.budget, args.cache)
    elif args.command == "train":
        result = train(args.package, args.cache, args.output, args.authorization)
    elif args.command == "holdout":
        result = run_holdout(args.package, args.training, args.handoff, args.cache,
                             args.adapter, args.output, args.authorization)
    elif args.command == "audit-holdout":
        result = audit_holdout(args.package, args.training, args.handoff,
                               args.cache, args.run)
    else:
        result = review_packet(args.training, args.handoff, args.tokenizer,
                               args.output)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
