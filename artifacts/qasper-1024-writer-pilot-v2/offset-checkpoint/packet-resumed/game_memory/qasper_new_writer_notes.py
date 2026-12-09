"""Freeze and run corrected-LoRA writer notes for the next QASPER reader pilot."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random
import time

from . import checked_paper_memory as checked
from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample
from . import qasper_reader_finetune as reader
from . import qasper_writer_finetune as writer_fit
from .components import MemoryContext
from .transformers_model import TransformersConfig, TransformersModel

VERSION = "qasper-new-writer-reader-notes-v1"
STOCK_VERSION = "qasper-stock-writer-reader-notes-v1"
BUDGET_PACKAGE_VERSION = "qasper-fixed-chunks-note-budget-v1"
BUDGET_ADAPTED_VERSION = "qasper-budget-adapted-writer-notes-v1"
MAX_SOURCE_CHARS = 22000
MAX_CHUNKS = 3
VALIDATION_PAPERS = 7
WRITER_CAP = 10240
CONTEXT_LIMIT = 65536


def native_unanswerable(article):
    """Use only questions whose every original QASPER annotation abstains."""
    return [dict(question_id=item["question_id"], question=item["question"])
            for item in article["qas"] if item.get("answers") and
            all(answer["answer"].get("unanswerable") is True
                for answer in item["answers"])]


def select(training, benchmark, excluded_writer_ids, count):
    rough = []
    for aid, article in training.items():
        if aid in excluded_writer_ids:
            continue
        negatives = native_unanswerable(article)
        if not negatives:
            continue
        source, paragraphs = sample.render_article(article)
        if len(source) <= MAX_SOURCE_CHARS:
            rough.append((aid, article, source, paragraphs, negatives))
    rough.sort(key=lambda row:(len(row[2]), -len(row[4]), row[0]))
    selected = []
    for aid, article, source, paragraphs, negatives in rough:
        if sample.overlap(aid, article, paragraphs, benchmark, sample.EXCLUDED):
            continue
        chunks = paper.chunk_text(source, reader.BUDGET, count)
        if not 1 <= len(chunks) <= MAX_CHUNKS:
            continue
        positives, _ = sample.eligible_questions(article, source, paragraphs,
                                                   count, chunks)
        if positives:
            selected.append((aid, source, chunks, negatives, positives))
    if len(selected) < 24:
        raise io.AuditError("too few short, independent papers with both QA types")
    return selected


def prepare(root, training_path, handoff_dir, tokenizer_path):
    root = Path(root)
    training = sample.load_training(training_path)
    if io.sha(training_path) != runtime.TRAIN_SHA:
        raise io.AuditError("original QASPER training source differs")
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    benchmark_path = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
    benchmark, _ = q.load_release(benchmark_path)
    benchmark = [dict(row, normalized_context=sample.normalized(row["context"]))
                 for row in benchmark]
    old = {row["paper_id"] for filename in reader.HANDOFF_FILES
           for row in reader._lines(Path(handoff_dir)/filename)}
    selected = select(training, benchmark, old, count)
    ids = sorted(row[0] for row in selected)
    random.Random(0).shuffle(ids)
    validation = set(ids[:VALIDATION_PAPERS])
    inputs, references = [], []
    for aid, source, chunks, negatives, positives in selected:
        split = "validation" if aid in validation else "train"
        inputs.append(dict(article_id=aid, split=split,
            source_sha256=reader._hash(source), source_tokens=count(source),
            chunks=chunks))
        references.append(dict(article_id=aid, split=split,
            source_sha256=reader._hash(source), unanswerable=negatives,
            answerable=[dict(question_id=x["id"], question=x["input"],
                             answers=x["answers"], evidence=x["evidence"])
                        for x in positives]))
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"writer-inputs.json", inputs)
    io.save(root/"review-references.json", references)
    manifest = dict(version=VERSION, writer_prompt=checked.AUTO_PROMPT_VERSION,
        model_id=runtime.MODEL_ID, revision=runtime.REVISION,
        source_sha256=io.sha(training_path), release_sha256=io.sha(benchmark_path),
        old_handoff_manifest_sha256=io.sha(Path(handoff_dir)/"manifest.json"),
        tokenizer_sha256=io.sha(Path(tokenizer_path)/"tokenizer.json"),
        writer_inputs_sha256=io.sha(root/"writer-inputs.json"),
        review_references_sha256=io.sha(root/"review-references.json"),
        source_chunk_limit=reader.BUDGET, notebook_limit=reader.BUDGET,
        max_chunks=MAX_CHUNKS, writer_cap=WRITER_CAP, context_limit=CONTEXT_LIMIT,
        selection="all-short-native-unanswerable-and-eligible-answerable-excluding-v4-handoff-v1",
        article_ids=[row["article_id"] for row in inputs],
        validation_article_ids=sorted(validation),
        train_article_ids=sorted(set(ids)-validation))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return dict(articles=len(inputs), train_articles=len(ids)-len(validation),
        validation_articles=len(validation),
        writer_updates=2*sum(len(row["chunks"]) for row in inputs),
        unanswerable_questions=sum(len(x["unanswerable"]) for x in references),
        answerable_questions=sum(len(x["answerable"]) for x in references),
        manifest_sha256=manifest["manifest_sha256"])


def prepare_development(root, development_path, tokenizer_path):
    """Freeze untouched original-development papers for a separate reader test."""
    root = Path(root)
    if io.sha(development_path) != reader.DEV_SHA:
        raise io.AuditError("original QASPER development source differs")
    development = io.read(development_path)
    prior_ids, prior_files = sample.prior_development(sample.history_paths())
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    benchmark_path = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
    benchmark, _ = q.load_release(benchmark_path)
    benchmark = [dict(row, normalized_context=sample.normalized(row["context"]))
                 for row in benchmark]
    candidates = []
    for aid, article in development.items():
        if aid in prior_ids:
            continue
        negatives = native_unanswerable(article)
        if not negatives:
            continue
        source, paragraphs = sample.render_article(article)
        if len(source) > 50000 or sample.overlap(aid, article, paragraphs,
                                                 benchmark, sample.EXCLUDED | prior_ids):
            continue
        chunks = paper.chunk_text(source, reader.BUDGET, count)
        if len(chunks) > 7:
            continue
        positives, _ = sample.eligible_questions(article, source, paragraphs,
                                                   count, chunks)
        if positives:
            candidates.append((aid, source, chunks, negatives, positives))
    candidates.sort(key=lambda row:(len(row[1]), -len(row[3]), row[0]))
    if len(candidates) < 7:
        raise io.AuditError("too few untouched development papers with both QA types")
    selected = candidates[:7]
    inputs, references = [], []
    for aid, source, chunks, negatives, positives in selected:
        inputs.append(dict(article_id=aid, split="test",
            source_sha256=reader._hash(source), source_tokens=count(source),
            chunks=chunks))
        references.append(dict(article_id=aid, split="test",
            source_sha256=reader._hash(source), unanswerable=negatives,
            answerable=[dict(question_id=x["id"], question=x["input"],
                             answers=x["answers"], evidence=x["evidence"])
                        for x in positives]))
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"writer-inputs.json", inputs)
    io.save(root/"review-references.json", references)
    manifest = dict(version=VERSION, writer_prompt=checked.AUTO_PROMPT_VERSION,
        model_id=runtime.MODEL_ID, revision=runtime.REVISION,
        source_sha256=io.sha(development_path),
        release_sha256=io.sha(benchmark_path),
        prior_inventory=prior_files,
        tokenizer_sha256=io.sha(Path(tokenizer_path)/"tokenizer.json"),
        writer_inputs_sha256=io.sha(root/"writer-inputs.json"),
        review_references_sha256=io.sha(root/"review-references.json"),
        source_chunk_limit=reader.BUDGET, notebook_limit=reader.BUDGET,
        max_chunks=7, writer_cap=WRITER_CAP, context_limit=CONTEXT_LIMIT,
        selection="first-7-short-untouched-dev-native-unanswerable-and-answerable-v1",
        article_ids=[row["article_id"] for row in inputs],
        validation_article_ids=[], train_article_ids=[])
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return dict(articles=len(inputs),
        writer_updates=2*sum(len(row["chunks"]) for row in inputs),
        unanswerable_questions=sum(len(x["unanswerable"]) for x in references),
        answerable_questions=sum(len(x["answerable"]) for x in references),
        manifest_sha256=manifest["manifest_sha256"])


def prepare_budget(base_package, root, budget, cache):
    """Keep papers and 2,048-token source chunks fixed; vary only note capacity."""
    base, inputs = read_package(base_package, cache)
    if (base["version"] != VERSION or base["source_chunk_limit"] != reader.BUDGET or
            base["notebook_limit"] != reader.BUDGET or
            any(x["split"] not in ("train", "validation", "test") for x in inputs) or
            budget not in (512, 1024)):
        raise io.AuditError("budget test needs the frozen 2,048-token development package")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    for name in ("writer-inputs.json", "review-references.json"):
        with (Path(base_package)/name).open("rb") as source, (root/name).open("xb") as target:
            while chunk := source.read(1 << 20):
                target.write(chunk)
    manifest = {key:value for key,value in base.items() if key != "manifest_sha256"}
    manifest.update(version=BUDGET_PACKAGE_VERSION, notebook_limit=budget,
        parent_manifest_sha256=base["manifest_sha256"],
        selection="same-dev-papers-and-2048-source-chunks-vary-note-limit-v1")
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return dict(articles=len(inputs), writer_updates=2*sum(len(x["chunks"]) for x in inputs),
                notebook_limit=budget, manifest_sha256=manifest["manifest_sha256"])


def read_package(root, cache):
    root = Path(root)
    manifest = io.read(root/"manifest.json")
    identity = manifest.pop("manifest_sha256")
    if (manifest.get("version") not in (VERSION, BUDGET_PACKAGE_VERSION) or
            io.digest(manifest) != identity or
            io.sha(root/"writer-inputs.json") != manifest["writer_inputs_sha256"] or
            io.sha(root/"review-references.json") != manifest["review_references_sha256"] or
            io.sha(Path(cache)/"tokenizer.json") != manifest["tokenizer_sha256"] or
            manifest["source_chunk_limit"] != reader.BUDGET or
            (manifest["version"] == VERSION and
             manifest["notebook_limit"] != reader.BUDGET) or
            (manifest["version"] == BUDGET_PACKAGE_VERSION and
             manifest["notebook_limit"] not in (512, 1024))):
        raise io.AuditError("new-writer note package differs")
    manifest["manifest_sha256"] = identity
    inputs = io.read(root/"writer-inputs.json")
    if [x["article_id"] for x in inputs] != manifest["article_ids"]:
        raise io.AuditError("writer input selection differs from manifest")
    return manifest, inputs


def read_authorization(path, expected_scope=VERSION):
    authority = io.read(path)
    if (set(authority) != {"scope", "instruction", "max_gpu_seconds"} or
            authority["scope"] != expected_scope or
            not isinstance(authority["instruction"], str) or not authority["instruction"].strip() or
            type(authority["max_gpu_seconds"]) is not int or authority["max_gpu_seconds"] < 1):
        raise io.AuditError("separate new-writer note GPU authorization required")
    return authority


def run(package, cache, adapter, output, authorization):
    manifest, inputs = read_package(package, cache)
    version = (STOCK_VERSION if adapter is None else
               BUDGET_ADAPTED_VERSION if manifest["version"] == BUDGET_PACKAGE_VERSION
               else VERSION)
    authority = read_authorization(authorization, version)
    fit = None
    if adapter is not None:
        adapter = Path(adapter)
        fit = io.read(adapter.parent/"report.json")
        training_run = io.read(adapter.parent/"run.json")
        if (fit.get("adapter_sha256") != io.sha(adapter) or
                training_run.get("package_sha256") != fit.get("package_sha256") or
                (version == VERSION and
                 (fit.get("version") != writer_fit.VERSION or
                  fit.get("package_sha256") != io.read(
                      adapter.parent.parent/"package-r02"/"manifest.json")["manifest_sha256"])) or
                (version == BUDGET_ADAPTED_VERSION and
                 (fit.get("version") != writer_fit.BUDGET_VERSION or
                  fit.get("notebook_budget") != manifest["notebook_limit"] or
                  io.read(Path(training_run["package_path"])/"manifest.json")[
                      "manifest_sha256"] != fit["package_sha256"]))):
            raise io.AuditError("corrected writer adapter identity differs")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/"units").mkdir()
    io.save(output/"run.json", dict(version=version,
        package_sha256=manifest["manifest_sha256"],
        adapter_sha256=io.sha(adapter) if adapter is not None else None,
        writer_training_package_sha256=fit["package_sha256"] if fit else None,
        authorization=authority, authorization_sha256=io.sha(authorization)))
    started = time.monotonic()
    completed = []
    try:
        base = TransformersModel(TransformersConfig(model_id=str(cache),
            revision=runtime.REVISION, context_limit=CONTEXT_LIMIT,
            memory_max_new_tokens=WRITER_CAP,
            reader_max_new_tokens=reader.READER_CAP))
        if adapter is not None:
            reader.attach_lora(base._model)
            reader.load_adapter(base._model, adapter)
        base._model.eval()

        class AdaptedModel:
            @property
            def metadata(self):
                return {**base.metadata,
                        "adapter_sha256": fit["adapter_sha256"] if fit else None}

            def count_tokens(self, text):
                return base.count_tokens(text)

            def generate(self, messages, *, purpose):
                return base.generate(messages, purpose=purpose)

        model = AdaptedModel()
        io.save(output/"runtime.json", model.metadata)
        for item in inputs:
            aid = item["article_id"]
            if reader._hash("".join(item["chunks"])) != item["source_sha256"]:
                raise io.AuditError("writer source chunks do not reconstruct paper")
            for fmt in ("prose", "json"):
                writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
                previous = writer.empty()
                for index, chunk in enumerate(item["chunks"]):
                    if time.monotonic()-started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("new-writer note GPU ceiling reached")
                    unit_id = f"{aid}-{fmt}-{index:03d}"
                    unit = io.Unit(output/"units"/unit_id, model,
                        started+authority["max_gpu_seconds"], time.monotonic)
                    unit.context = dict(step=index, article_id=aid, format=fmt,
                                        source_chunk_sha256=reader._hash(chunk))
                    try:
                        begun = time.perf_counter()
                        update = writer.update(previous, chunk,
                            MemoryContext(manifest["notebook_limit"]), unit.logged)
                        io._write_line(unit.files["writes.jsonl"], dict(
                            previous_state=previous, state=update.memory,
                            update_events=list(update.events)))
                        unit.complete(dict(article_id=aid, format=fmt,
                            chunk_index=index, source_sha256=item["source_sha256"],
                            chunk_sha256=reader._hash(chunk),
                            previous_sha256=reader._hash(previous),
                            state=update.memory, state_sha256=reader._hash(update.memory),
                            stored_tokens=model.count_tokens(update.memory),
                            update_events=list(update.events),
                            input_tokens=unit.logged.input_tokens,
                            output_tokens=unit.logged.output_tokens,
                            generation_seconds=unit.logged.elapsed_seconds,
                            end_to_end_seconds=time.perf_counter()-begun,
                            usage_complete=unit.logged.usage_complete,
                            model=model.metadata, writer=writer.metadata), lambda: None)
                    finally:
                        unit.close()
                    previous = update.memory
                    completed.append(unit_id)
        report = dict(version=version, complete=True, completed_units=completed,
            writer_updates=len(completed), stage_seconds=time.monotonic()-started)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__,
            message=str(error), completed_units=completed,
            stage_seconds=time.monotonic()-started))
        raise


def audit(package, cache, run):
    manifest, inputs = read_package(package, cache)
    run = Path(run)
    identity = io.read(run/"run.json")
    report = io.read(run/"report.json")
    if (identity["package_sha256"] != manifest["manifest_sha256"] or
            identity.get("version") not in (VERSION, STOCK_VERSION,
                                            BUDGET_ADAPTED_VERSION) or
            report.get("version") != identity["version"] or not report.get("complete")):
        raise io.AuditError("new-writer note run differs from package")
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    seen, final = [], []
    for item in inputs:
        aid = item["article_id"]
        for fmt in ("prose", "json"):
            writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
            previous = writer.empty()
            chain = []
            for index, chunk in enumerate(item["chunks"]):
                unit_id = f"{aid}-{fmt}-{index:03d}"
                unit = run/"units"/unit_id
                io.verify_completion(unit)
                saved = io.read(unit/"summary.json")
                if (saved["article_id"] != aid or saved["format"] != fmt or
                        saved["chunk_index"] != index or
                        saved["source_sha256"] != item["source_sha256"] or
                        saved["chunk_sha256"] != reader._hash(chunk) or
                        saved["previous_sha256"] != reader._hash(previous) or
                        saved["state_sha256"] != reader._hash(saved["state"]) or
                        saved["stored_tokens"] != count(saved["state"]) or
                        saved["stored_tokens"] > manifest["notebook_limit"] or
                        saved["model"]["adapter_sha256"] != identity["adapter_sha256"] or
                        saved["writer"]["prompt_version"] != checked.AUTO_PROMPT_VERSION or
                        not saved["usage_complete"]):
                    raise io.AuditError(f"writer note chain differs: {unit_id}")
                reader._checked_note(saved["state"], fmt, count,
                                     limit=manifest["notebook_limit"])
                events = io._jsonl(unit/"events.jsonl")
                requests = [x for x in events if x["event"] == "model_request"]
                responses = [x for x in events if x["event"] == "model_response"]
                expected = [asdict(x) for x in writer._messages(previous, chunk,
                                                                   manifest["notebook_limit"])]
                if (not requests or requests[0]["messages"] != expected or
                        requests[0]["purpose"] != "memory" or
                        len(requests) != len(responses) or
                        sum(x["input_tokens"] for x in responses) != saved["input_tokens"] or
                        sum(x["output_tokens"] for x in responses) != saved["output_tokens"]):
                    raise io.AuditError(f"writer note trace differs: {unit_id}")
                previous = saved["state"]
                chain.append(dict(unit_id=unit_id, state_sha256=saved["state_sha256"],
                                  stored_tokens=saved["stored_tokens"],
                                  update_events=saved["update_events"]))
                seen.append(unit_id)
            final.append(dict(article_id=aid, split=item["split"], format=fmt,
                source_sha256=item["source_sha256"], note=previous,
                note_sha256=reader._hash(previous), chain=chain))
    if seen != report["completed_units"] or len(seen) != report["writer_updates"]:
        raise io.AuditError("new-writer note run coverage differs")
    output = run/"audited-final-notes.jsonl"
    with output.open("x", encoding="utf-8") as handle:
        for row in final:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False)+"\n")
    audited = dict(version=identity["version"], complete=True, writer_updates=len(seen),
        final_notes=len(final), final_notes_sha256=io.sha(output),
        input_tokens=sum(io.read(run/"units"/x/"summary.json")["input_tokens"] for x in seen),
        output_tokens=sum(io.read(run/"units"/x/"summary.json")["output_tokens"] for x in seen),
        generation_seconds=sum(io.read(run/"units"/x/"summary.json")["generation_seconds"] for x in seen),
        stage_seconds=report["stage_seconds"])
    io.save(run/"audited-report.json", audited)
    return audited


def main(argv=None):
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    prep = subs.add_parser("prepare")
    for name in ("root", "training", "handoff", "tokenizer"):
        prep.add_argument(name)
    dev = subs.add_parser("prepare-development")
    for name in ("root", "development", "tokenizer"):
        dev.add_argument(name)
    budget = subs.add_parser("prepare-budget")
    for name in ("base_package", "root", "budget", "cache"):
        budget.add_argument(name)
    execute = subs.add_parser("run")
    for name in ("package", "cache", "adapter", "output", "authorization"):
        execute.add_argument(name)
    stock = subs.add_parser("run-stock")
    for name in ("package", "cache", "output", "authorization"):
        stock.add_argument(name)
    review = subs.add_parser("audit")
    for name in ("package", "cache", "run"):
        review.add_argument(name)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        result = prepare(args.root, args.training, args.handoff, args.tokenizer)
    elif args.command == "prepare-development":
        result = prepare_development(args.root, args.development, args.tokenizer)
    elif args.command == "prepare-budget":
        result = prepare_budget(args.base_package, args.root, int(args.budget), args.cache)
    elif args.command == "run":
        result = run(args.package, args.cache, args.adapter, args.output,
                     args.authorization)
    elif args.command == "run-stock":
        result = run(args.package, args.cache, None, args.output,
                     args.authorization)
    else:
        result = audit(args.package, args.cache, args.run)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
