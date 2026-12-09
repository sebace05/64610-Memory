"""Question-answering reader LoRA pilot and evidence-availability gate.

Preparation is offline. Training and gate commands are separate GPU stages.
The original QASPER training split supplies reader examples; frozen v4 notebook
chains supply contexts, and independent reviews supply targets based on each
notebook. Fresh original QASPER development papers supply the evidence gate.
"""

import argparse
from collections import Counter
from dataclasses import asdict
import json
import math
import os
from pathlib import Path
import random
import re
import time

from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample
from .notebook_check import check_notebook

VERSION = "qasper-reader-lora-v1"
NEW_WRITER_VERSION = "qasper-reader-lora-v2"
BUDGET_VERSION = "qasper-reader-budget-lora-v1"
TRAIN_RECIPE = "qasper-reader-lora-fp16-retry-v2"
GATE_VERSION = "qasper-reader-evidence-gate-v1"
DEV_SHA = "2ae7ee62a65b1c4225791c70de80c2aad4e8998cf1fd4f09a53103db4f21af93"
BUDGET = 2048
CONTEXT_LIMIT = 8192
READER_CAP = 128
RANK = 8
ALPHA = 16
EPOCHS = 2
ACCUMULATION = 16
LEARNING_RATE = 1e-4
SEED = 0
GATE_MIN_SUPPORTED = .90
GATE_MIN_MISSING = .90
GATE_MIN_PAIRED = .80
GATE_MIN_ARTICLES_PER_FORMAT = 20
READER_MIN_VALIDATION_ARTICLES = 10
LOCAL_GPU = "NVIDIA GeForce RTX 5070 Ti"
MIN_FREE_GPU_BYTES = 14 * 2**30
HANDOFF_FILES = ("replication-development.jsonl", "replication-fresh.jsonl",
                 "fresh-confirmation.jsonl")
HANDOFF_MANIFEST = "qasper-v4-notebook-chains-v1"


def _lines(path):
    with Path(path).open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise io.AuditError(f"{name} must be nonempty text")
    value.encode("utf-8")
    return value


def _hash(text):
    return q.text_sha(text)


def _checked_note(note, fmt, count, *, limit=BUDGET):
    result = check_notebook(note, format=fmt, limit=limit, count_tokens=count)
    if not result.valid or result.state != note:
        raise io.AuditError("reviewed notebook is invalid, over budget, or not the frozen rendering")


def handoff_annotations(directory, labels, training, count):
    """Join reviewed answers to the published, hash-checked v4 notebook bytes."""
    directory = Path(directory)
    manifest = io.read(directory/"manifest.json")
    if (manifest.get("schema") != HANDOFF_MANIFEST or
            manifest.get("writer") != "paper-notebook-writer-v4" or
            manifest.get("question_blind") is not True or
            manifest.get("model") != runtime.MODEL_ID or
            manifest.get("revision") != runtime.REVISION or
            manifest.get("notebook_token_budget") != BUDGET or
            manifest.get("max_source_chunk_tokens") != BUDGET or
            manifest.get("native_qasper_train_sha256") != runtime.TRAIN_SHA):
        raise io.AuditError("v4 handoff manifest does not match reader pilot")
    indexed = {}
    for filename in HANDOFF_FILES:
        expected = manifest["files"][filename]["sha256"]
        source_run = _text(manifest["files"][filename]["source_run"], "source_run")
        if io.sha(directory/filename) != expected:
            raise io.AuditError(f"v4 handoff bytes differ: {filename}")
        for row in _lines(directory/filename):
            article_id, fmt = row["paper_id"], row["format"]
            if (row["cohort"] != filename.removesuffix(".jsonl") or
                    article_id not in training or fmt not in ("prose", "json")):
                raise io.AuditError("v4 native article or format differs")
            source, _ = sample.render_article(training[article_id])
            if row["source_sha256"] != _hash(source):
                raise io.AuditError("v4 source hash differs from original QASPER")
            original_ids = {q["question_id"] for q in training[article_id]["qas"]}
            if (set(row["question_ids"]) != original_ids or
                    len(row["question_ids"]) != len(original_ids) or
                    row["source_tokens"] != count(source)):
                raise io.AuditError("v4 question IDs differ from original QASPER")
            steps = row["steps"]
            if not steps:
                raise io.AuditError("v4 notebook chain is empty")
            prior = "" if fmt == "prose" else "{}"
            source_end = 0
            for index, step in enumerate(steps):
                if (step["chunk_index"] != index or
                        step["source_start"] != source_end or
                        not source_end < step["source_end"] <= len(source)):
                    raise io.AuditError("v4 source chunks are not a complete ordered chain")
                chunk = source[step["source_start"]:step["source_end"]]
                state = step["state"]
                if (step["chunk_sha256"] != _hash(chunk) or
                        step["previous_state_sha256"] != _hash(prior) or
                        step["state_sha256"] != _hash(state) or
                        step["stored_tokens"] != count(state)):
                    raise io.AuditError("v4 notebook chain hashes or token count differ")
                _checked_note(state, fmt, count)
                prior = state
                source_end = step["source_end"]
            if source_end != len(source):
                raise io.AuditError("v4 source chunks do not cover the paper")
            key = (row["cohort"], article_id, fmt)
            if key in indexed:
                raise io.AuditError("duplicate v4 notebook identity")
            indexed[key] = (row, source_run)
    annotations, seen = [], set()
    for label in labels:
        if set(label) != {"cohort", "article_id", "question_id", "format",
                          "state_sha256", "supported_answer", "reviewer"}:
            raise io.AuditError("reviewed v4 label fields differ")
        key = (label["cohort"], label["article_id"], label["format"])
        question_id = label["question_id"]
        if key not in indexed or (key, question_id) in seen:
            raise io.AuditError("reviewed v4 label has duplicate or unknown notebook")
        seen.add((key, question_id))
        row, source_run = indexed[key]
        if question_id not in row["question_ids"]:
            raise io.AuditError("reviewed v4 question differs from notebook paper")
        note = row["steps"][-1]["state"]
        if label["state_sha256"] != _hash(note):
            raise io.AuditError("reviewed v4 label points to different notebook bytes")
        annotations.append(dict(article_id=label["article_id"], question_id=question_id,
            format=label["format"], notebook=note, source_sha256=row["source_sha256"],
            notebook_sha256=label["state_sha256"], writer_run=source_run,
            supported_answer=label["supported_answer"], reviewer=label["reviewer"]))
    return annotations


def notebook_review_packet(training_path, handoff_dir, tokenizer_path, output):
    """Write unlabeled notebook/question pairs for independent evidence review."""
    training = sample.load_training(training_path)
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    handoff_annotations(handoff_dir, [], training, count)
    replication_ids = sorted({row["paper_id"] for row in
        _lines(Path(handoff_dir)/"replication-fresh.jsonl")})
    validation_ids = set(replication_ids[:20])
    packet = []
    for filename in HANDOFF_FILES:
        for row in _lines(Path(handoff_dir)/filename):
            article_id = row["paper_id"]
            article = training[article_id]
            source, paragraphs = sample.render_article(article)
            chunks = paper.chunk_text(source, BUDGET, count)
            eligible, _ = sample.eligible_questions(article, source, paragraphs, count, chunks)
            note = row["steps"][-1]["state"]
            for item in eligible:
                packet.append(dict(cohort=row["cohort"], article_id=article_id,
                    question_id=item["id"], format=row["format"],
                    reader_fold="validation" if article_id in validation_ids else "train",
                    state_sha256=_hash(note), notebook=note,
                    question=item["input"], paper_answers_for_review_only=item["answers"],
                    review_instruction="Record the exact answer supported by this notebook, or null if insufficient; never infer from the paper answer alone."))
    output = Path(output)
    with output.open("x", encoding="utf-8") as handle:
        for row in packet:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True)+"\n")
    return dict(output=str(output), rows=len(packet),
                paper_contexts=len({x["article_id"] for x in packet}),
                sha256=io.sha(output))


def compile_examples(training, annotations, validation_ids, count, *, require_notebooks=True):
    """Create passage supervision and separately reviewed real-notebook rows."""
    if not validation_ids or not set(validation_ids) <= set(training):
        raise io.AuditError("validation article IDs are missing or unknown")
    examples, questions, source_hashes = [], {}, {}
    for article_id in sorted(training):
        source, paragraphs = sample.render_article(training[article_id])
        source_hashes[article_id] = _hash(source)
        chunks = paper.chunk_text(source, 2048, count)
        eligible, _ = sample.eligible_questions(
            training[article_id], source, paragraphs, count, chunks)
        split = "validation" if article_id in validation_ids else "train"
        for item in eligible:
            question_id = item["id"]
            questions[(article_id, question_id)] = item
            evidence = paragraphs[item["evidence"]["paragraph_index"]]["text"]
            examples.append(dict(article_id=article_id, question_id=question_id,
                split=split, source="passage", context=evidence,
                question=item["input"], target=item["answers"][0],
                aliases=item["answers"], source_sha256=source_hashes[article_id],
                context_sha256=_hash(evidence)))
    seen = set()
    notebook_identity = {}
    for row in annotations:
        if set(row) != {"article_id", "question_id", "format", "notebook",
                        "source_sha256", "notebook_sha256", "writer_run",
                        "supported_answer", "reviewer"}:
            raise io.AuditError("notebook annotation fields differ")
        article_id, question_id, fmt = row["article_id"], row["question_id"], row["format"]
        key = (article_id, question_id, fmt)
        if key in seen or (article_id, question_id) not in questions or fmt not in ("prose", "json"):
            raise io.AuditError("duplicate or unknown notebook question/format")
        seen.add(key)
        if row["source_sha256"] != source_hashes[article_id]:
            raise io.AuditError("notebook source hash differs from QASPER article")
        _text(row["reviewer"], "reviewer")
        _text(row["writer_run"], "writer_run")
        note = _text(row["notebook"], "notebook")
        if row["notebook_sha256"] != _hash(note):
            raise io.AuditError("reviewed notebook bytes differ from writer record")
        _checked_note(note, fmt, count)
        identity = (row["writer_run"], row["notebook_sha256"])
        prior = notebook_identity.setdefault((article_id, fmt), identity)
        if prior != identity:
            raise io.AuditError("same article/format has conflicting frozen notebooks")
        target = row["supported_answer"]
        if target is not None:
            target = _text(target, "supported_answer")
        item = questions[(article_id, question_id)]
        examples.append(dict(article_id=article_id, question_id=question_id,
            split="validation" if article_id in validation_ids else "train",
            source="notebook_" + fmt, context=note, question=item["input"],
            target=target if target is not None else "unanswerable",
            aliases=[target] if target is not None else ["unanswerable"],
            source_sha256=source_hashes[article_id], context_sha256=_hash(note),
            writer_run=row["writer_run"]))
    if not any(x["source"] == "passage" and x["split"] == "train" for x in examples):
        raise io.AuditError("no passage training examples")
    if not any(x["source"] == "passage" and x["split"] == "validation" for x in examples):
        raise io.AuditError("no passage validation examples")
    annotated = {(article_id, question_id) for article_id, question_id, _ in seen}
    if any((article_id, question_id, fmt) not in seen
           for article_id, question_id in annotated for fmt in ("prose", "json")):
        raise io.AuditError("every annotated question needs matched prose and JSON notebooks")
    if require_notebooks:
        for split in ("train", "validation"):
            for fmt in ("prose", "json"):
                if not any(x["split"] == split and x["source"] == "notebook_" + fmt
                           for x in examples):
                    raise io.AuditError(f"missing {split} {fmt} notebook annotations")
    return examples, source_hashes, questions


def validate_gate(cases, validation_ids, source_hashes, questions, count):
    """Require independent, matched sufficient/missing validation notebooks."""
    seen = set()
    for case in cases:
        if set(case) != {"article_id", "question_id", "format", "source_sha256",
                         "sufficient", "missing", "evidence_quote", "reviewer"}:
            raise io.AuditError("gate case fields differ")
        article_id, question_id, fmt = case["article_id"], case["question_id"], case["format"]
        key = (article_id, question_id, fmt)
        if (key in seen or article_id not in validation_ids or
                (article_id, question_id) not in questions or fmt not in ("prose", "json")):
            raise io.AuditError("gate case is duplicate, unvalidated or outside validation")
        seen.add(key)
        if case["source_sha256"] != source_hashes[article_id]:
            raise io.AuditError("gate source hash differs")
        sufficient = _text(case["sufficient"], "sufficient")
        missing = _text(case["missing"], "missing")
        quote = _text(case["evidence_quote"], "evidence_quote")
        _text(case["reviewer"], "reviewer")
        if quote not in sufficient or quote in missing or sufficient == missing:
            raise io.AuditError("gate pair is not a reviewed, within-budget evidence contrast")
        _checked_note(sufficient, fmt, count)
        _checked_note(missing, fmt, count)
    paired = {(c["article_id"], c["question_id"]) for c in cases}
    if (not cases or any((article_id, question_id, fmt) not in seen
                         for article_id, question_id in paired for fmt in ("prose", "json"))):
        raise io.AuditError("gate must match prose and JSON for every question")


def passage_dataset_sha256(examples, template, tokenizer_files):
    """Bind a passage adapter to its exact prompts, targets and tokenizer."""
    return io.digest(dict(version=VERSION, revision=runtime.REVISION,
        context_limit=CONTEXT_LIMIT, reader_cap=READER_CAP, template=template,
        tokenizer_files=tokenizer_files,
        passage_examples=[x for x in examples if x["source"] == "passage"]))


def mixed_dataset_sha256(examples, template, tokenizer_files):
    """Bind a mixed adapter to its reviewed examples and held-out fold."""
    return io.digest(dict(version=VERSION, revision=runtime.REVISION,
        context_limit=CONTEXT_LIMIT, reader_cap=READER_CAP, template=template,
        tokenizer_files=tokenizer_files, examples=examples))


def prepare_passage(root, training_path, handoff_dir, tokenizer_path, labels_path=None):
    """Freeze reader examples before the fresh-development gate is reviewed."""
    root = Path(root)
    training = sample.load_training(training_path)
    release_path = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
    benchmark, _ = q.load_release(release_path)
    benchmark = [dict(row, normalized_context=sample.normalized(row["context"]))
                 for row in benchmark]
    eligible_training, excluded = {}, {}
    for article_id, article in training.items():
        _, paragraphs = sample.render_article(article)
        reasons = sample.overlap(article_id, article, paragraphs, benchmark, sample.EXCLUDED)
        if reasons:
            excluded[article_id] = reasons
        else:
            eligible_training[article_id] = article
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    annotations = handoff_annotations(handoff_dir,
        _lines(labels_path) if labels_path is not None else [], training, count)
    replication_ids = sorted({row["paper_id"] for row in
        _lines(Path(handoff_dir)/"replication-fresh.jsonl")})
    if len(replication_ids) != 40:
        raise io.AuditError("v4 replication cohort does not contain 40 papers")
    validation_ids = set(replication_ids[:20]) & set(eligible_training)
    if len(validation_ids) < READER_MIN_VALIDATION_ARTICLES:
        raise io.AuditError("insufficient held-out reader papers")
    examples, _, _ = compile_examples(eligible_training, annotations, validation_ids,
                                      count, require_notebooks=labels_path is not None)
    if labels_path is not None:
        for split in ("train", "validation"):
            labeled = {x["article_id"] for x in examples
                       if x["split"] == split and x["source"] == "notebook_prose"}
            if len(labeled) < READER_MIN_VALIDATION_ARTICLES:
                raise io.AuditError(f"too few reviewed {split} notebook papers")
    template_path = Path("data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json")
    template = q.reader_template(template_path)
    for row in examples:
        if paper.prompt_tokens(tok, q.reader_messages(template, row["context"],
                                                       row["question"])) + READER_CAP > CONTEXT_LIMIT:
            raise io.AuditError("reader training input exceeds context limit")
    tokenizer_files = {name: io.sha(Path(tokenizer_path)/name)
                       for name in ("tokenizer.json", "tokenizer_config.json")}
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"examples.json", examples)
    io.save(root/"gate.json", [])
    source_paths = (training_path, release_path, template_path,
        Path(handoff_dir)/"manifest.json", *(Path(handoff_dir)/name for name in HANDOFF_FILES))
    manifest = dict(version=VERSION,
        kind="mixed-validation" if labels_path is not None else "passage-only",
        model_id=runtime.MODEL_ID,
        revision=runtime.REVISION, budget=BUDGET, context_limit=CONTEXT_LIMIT,
        reader_cap=READER_CAP, template=template,
        validation_ids=sorted(validation_ids), gate_article_ids=[], gate_questions=[],
        source_files={str(p): io.sha(p) for p in
                      (*source_paths, *((labels_path,) if labels_path is not None else ()))},
        excluded_articles=excluded, tokenizer_files=tokenizer_files,
        passage_dataset_sha256=passage_dataset_sha256(examples, template, tokenizer_files),
        mixed_dataset_sha256=(mixed_dataset_sha256(examples, template, tokenizer_files)
                              if labels_path is not None else None),
        examples_sha256=io.sha(root/"examples.json"), gate_sha256=io.sha(root/"gate.json"),
        counts={f"{split}/{source}": n for (split, source), n in
                Counter((x["split"], x["source"]) for x in examples).items()})
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return manifest


def prepare(root, training_path, development_path, handoff_dir, labels_path,
            gate_path, tokenizer_path):
    """Freeze native-train reader folds and a separate fresh-development gate."""
    root = Path(root)
    training = sample.load_training(training_path)
    if io.sha(development_path) != DEV_SHA:
        raise io.AuditError("original QASPER v0.3 development bytes differ")
    development = io.read(development_path)
    if (not isinstance(development, dict) or not development or
            set(training) & set(development)):
        raise io.AuditError("original QASPER train/development articles overlap")
    prior_ids, prior_files = sample.prior_development(sample.history_paths())
    release_path = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
    benchmark, _ = q.load_release(release_path)
    benchmark = [dict(row, normalized_context=sample.normalized(row["context"]))
                 for row in benchmark]
    excluded, eligible_training, eligible_development = {}, {}, {}
    for article_id, article in {**training, **development}.items():
        _, paragraphs = sample.render_article(article)
        reasons = sample.overlap(article_id, article, paragraphs, benchmark,
                                 sample.EXCLUDED | (prior_ids if article_id in development else set()))
        if reasons:
            excluded[article_id] = reasons
        elif article_id in training:
            eligible_training[article_id] = article
        else:
            eligible_development[article_id] = article
    # The published 40-paper replication supplies a fixed paper-disjoint
    # validation fold. Its first 20 sorted IDs were selected before labels.
    replication = _lines(Path(handoff_dir)/"replication-fresh.jsonl")
    replication_ids = sorted({row["paper_id"] for row in replication})
    if len(replication_ids) != 40:
        raise io.AuditError("v4 replication cohort does not contain 40 papers")
    validation_ids = set(replication_ids[:20]) & set(eligible_training)
    if len(validation_ids) < READER_MIN_VALIDATION_ARTICLES or not eligible_development:
        raise io.AuditError("insufficient held-out reader or fresh gate papers")
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    annotations = handoff_annotations(handoff_dir, _lines(labels_path), training, count)
    cases = _lines(gate_path)
    examples, _, _ = compile_examples(eligible_training, annotations,
                                                   validation_ids, count)
    labeled_validation = {x["article_id"] for x in examples
                          if x["split"] == "validation" and x["source"] == "notebook_prose"}
    labeled_training = {x["article_id"] for x in examples
                        if x["split"] == "train" and x["source"] == "notebook_prose"}
    if (len(labeled_validation) < READER_MIN_VALIDATION_ARTICLES or
            len(labeled_training) < READER_MIN_VALIDATION_ARTICLES):
        raise io.AuditError("too few independently labeled training or validation notebooks")
    gate_ids = {case["article_id"] for case in cases}
    if not gate_ids or not gate_ids <= set(eligible_development):
        raise io.AuditError("gate cases must use fresh original development papers")
    gate_hashes, gate_questions = {}, {}
    gate_evidence = {}
    for article_id in sorted(gate_ids):
        article = eligible_development[article_id]
        source, paragraphs = sample.render_article(article)
        gate_hashes[article_id] = _hash(source)
        chunks = paper.chunk_text(source, BUDGET, count)
        eligible, _ = sample.eligible_questions(article, source, paragraphs, count, chunks)
        for item in eligible:
            gate_questions[(article_id, item["id"])] = item
            gate_evidence[(article_id, item["id"])] = paragraphs[
                item["evidence"]["paragraph_index"]]["text"]
    validate_gate(cases, gate_ids, gate_hashes, gate_questions, count)
    for case in cases:
        key = (case["article_id"], case["question_id"])
        if case["evidence_quote"] not in gate_evidence[key]:
            raise io.AuditError("gate evidence quote differs from original paper evidence")
    if len(gate_ids) < GATE_MIN_ARTICLES_PER_FORMAT:
        raise io.AuditError("too few fresh development papers for evidence gate")
    template_path = Path("data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json")
    template = q.reader_template(template_path)
    for row in examples:
        messages = q.reader_messages(template, row["context"], row["question"])
        if paper.prompt_tokens(tok, messages) + READER_CAP > CONTEXT_LIMIT:
            raise io.AuditError("reader training input exceeds context limit")
    for case in cases:
        question = gate_questions[(case["article_id"], case["question_id"])]["input"]
        for arm in ("sufficient", "missing"):
            if paper.prompt_tokens(tok, q.reader_messages(template, case[arm], question)) + READER_CAP > CONTEXT_LIMIT:
                raise io.AuditError("reader gate input exceeds context limit")
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"examples.json", examples)
    io.save(root/"gate.json", cases)
    tokenizer_files = {name: io.sha(Path(tokenizer_path)/name)
                       for name in ("tokenizer.json", "tokenizer_config.json")}
    manifest = dict(version=VERSION, kind="full", model_id=runtime.MODEL_ID, revision=runtime.REVISION,
        budget=BUDGET, context_limit=CONTEXT_LIMIT, reader_cap=READER_CAP,
        template=template, validation_ids=sorted(validation_ids),
        gate_article_ids=sorted(gate_ids),
        gate_questions=[dict(article_id=article_id, question_id=question_id,
                             question=item["input"], answers=item["answers"])
                        for (article_id, question_id), item in sorted(gate_questions.items())
                        if article_id in gate_ids],
        source_files={str(p): io.sha(p) for p in (training_path, development_path,
            labels_path, gate_path, release_path, template_path,
            Path(handoff_dir)/"manifest.json", *(Path(handoff_dir)/name for name in HANDOFF_FILES))},
        prior_inspected_ids=sorted(prior_ids), prior_inventory_files=prior_files,
        excluded_articles=excluded,
        tokenizer_files=tokenizer_files,
        passage_dataset_sha256=passage_dataset_sha256(examples, template, tokenizer_files),
        mixed_dataset_sha256=mixed_dataset_sha256(examples, template, tokenizer_files),
        examples_sha256=io.sha(root/"examples.json"), gate_sha256=io.sha(root/"gate.json"),
        counts=dict(Counter((x["split"], x["source"]) for x in examples)))
    # JSON object keys cannot be tuples; report simple stable labels.
    manifest["counts"] = {f"{split}/{source}": n for (split, source), n in manifest["counts"].items()}
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return manifest


def read_package(root):
    root = Path(root)
    manifest = io.read(root/"manifest.json")
    identity = manifest.pop("manifest_sha256")
    if (manifest.get("version") not in (VERSION, NEW_WRITER_VERSION,
                                        BUDGET_VERSION) or
            io.digest(manifest) != identity or
            io.sha(root/"examples.json") != manifest["examples_sha256"] or
            io.sha(root/"gate.json") != manifest["gate_sha256"]):
        raise io.AuditError("reader pilot package differs from frozen manifest")
    manifest["manifest_sha256"] = identity
    return manifest, io.read(root/"examples.json"), io.read(root/"gate.json")


def verify_package_tokenizer(manifest, cache):
    if any(io.sha(Path(cache)/name) != digest
           for name, digest in manifest["tokenizer_files"].items()):
        raise io.AuditError("training tokenizer differs from frozen preparation")


def gate_metrics(cases, predictions, questions):
    """Score support and appropriate abstention separately, preserving pairs."""
    if len(predictions) != 2 * len(cases):
        raise io.AuditError("gate prediction coverage differs")
    indexed = {}
    for row in predictions:
        key = (row["article_id"], row["question_id"], row["format"], row["arm"])
        if key in indexed:
            raise io.AuditError("duplicate gate prediction")
        indexed[key] = row
    details = []
    for case in cases:
        key = (case["article_id"], case["question_id"], case["format"])
        expected = questions[key[:2]]
        try:
            supported = indexed[key + ("sufficient",)]["prediction"]
            missing = indexed[key + ("missing",)]["prediction"]
        except KeyError as error:
            raise io.AuditError("missing gate prediction") from error
        # Native QASPER extractive spans sometimes carry citation placeholders.
        # They are not answer facts, so accept the same span without them too.
        aliases = list(expected["answers"])
        aliases += [re.sub(r"\bBIBREF\d+\b", "", answer).strip()
                    for answer in aliases if re.search(r"\bBIBREF\d+\b", answer)]
        support_ok = bool(q.grade(supported, aliases)["exact_match"])
        missing_ok = bool(q.grade(missing, ["unanswerable"])["exact_match"])
        details.append(dict(article_id=key[0], question_id=key[1], format=key[2],
                            supported_correct=support_ok, missing_abstained=missing_ok,
                            pair_correct=support_ok and missing_ok))
    if len(indexed) != 2 * len(cases):
        raise io.AuditError("unexpected gate prediction")
    metrics = {}
    for fmt in ("prose", "json"):
        rows = [r for r in details if r["format"] == fmt]
        if not rows:
            raise io.AuditError("gate format has no cases")
        metrics[fmt] = {k: sum(r[k] for r in rows)/len(rows) for k in
                        ("supported_correct", "missing_abstained", "pair_correct")}
        metrics[fmt]["cases"] = len(rows)
        metrics[fmt]["articles"] = len({r["article_id"] for r in rows})
    passed = all(m["articles"] >= GATE_MIN_ARTICLES_PER_FORMAT and
                 m["supported_correct"] >= GATE_MIN_SUPPORTED and
                 m["missing_abstained"] >= GATE_MIN_MISSING and
                 m["pair_correct"] >= GATE_MIN_PAIRED for m in metrics.values())
    return dict(version=GATE_VERSION, passed=passed, by_format=metrics, cases=details,
                thresholds=dict(supported=GATE_MIN_SUPPORTED, missing=GATE_MIN_MISSING,
                paired=GATE_MIN_PAIRED,
                articles_per_format=GATE_MIN_ARTICLES_PER_FORMAT))


def _training_rows(examples, arm, split):
    if arm not in ("passage", "mixed"):
        raise ValueError("arm must be passage or mixed")
    allowed = {"passage"} if arm == "passage" else {"passage", "notebook_prose", "notebook_json"}
    return [x for x in examples if x["split"] == split and x["source"] in allowed]


def _source_weights(rows):
    counts = Counter(row["source"] for row in rows)
    if not counts:
        raise io.AuditError("empty reader training split")
    return {source: len(rows)/(len(counts)*n) for source, n in counts.items()}


def _macro_f1(predictions):
    sources = sorted({row["source"] for row in predictions})
    return sum(sum(row["f1"] for row in predictions if row["source"] == source)
               / sum(row["source"] == source for row in predictions)
               for source in sources) / len(sources)


def read_authorization(path, expected_scope=VERSION):
    authority = io.read(path)
    if (set(authority) != {"scope", "instruction", "max_gpu_seconds"} or
            authority["scope"] != expected_scope or not isinstance(authority["instruction"], str)
            or not authority["instruction"].strip() or
            type(authority["max_gpu_seconds"]) is not int or authority["max_gpu_seconds"] < 1):
        raise io.AuditError("separate reader-pilot GPU authorization required")
    return authority


def _prompt_ids(tok, template, row):
    messages = q.reader_messages(template, row["context"], row["question"])
    prompt = tok.apply_chat_template([asdict(m) for m in messages],
                                     tokenize=False, add_generation_prompt=True)
    ids = tok.encode(prompt, add_special_tokens=False)
    answer = tok.encode(row["target"], add_special_tokens=False)
    if not answer or tok.eos_token_id is None:
        raise io.AuditError("reader target or EOS is empty")
    target = answer + [tok.eos_token_id]
    if len(ids) + len(target) > CONTEXT_LIMIT:
        raise io.AuditError("complete answer exceeds context limit; no truncation")
    return ids, target


def supervised_tokens(prompt, answer):
    if not prompt or not answer:
        raise io.AuditError("reader prompt and complete answer are required")
    return prompt + answer, [-100]*len(prompt) + answer


def attach_lora(model, rank=RANK, alpha=ALPHA):
    """Attach FP32 low-rank query/value updates to a frozen Qwen model."""
    import torch
    from torch import nn
    from torch.nn import functional as F

    class LoRALinear(nn.Module):
        def __init__(self, base):
            super().__init__()
            self.base = base
            self.a = nn.Parameter(torch.empty(rank, base.in_features, dtype=torch.float32,
                                              device=base.weight.device))
            self.b = nn.Parameter(torch.zeros(base.out_features, rank, dtype=torch.float32,
                                              device=base.weight.device))
            nn.init.kaiming_uniform_(self.a, a=math.sqrt(5))

        def forward(self, x):
            update = F.linear(F.linear(x.float(), self.a), self.b)
            return self.base(x) + update.to(x.dtype) * (alpha / rank)

    for parameter in model.parameters():
        parameter.requires_grad_(False)
    names = [name for name, layer in model.named_modules()
             if name.rsplit(".", 1)[-1] in ("q_proj", "v_proj") and isinstance(layer, nn.Linear)]
    if not names or len(names) % 2:
        raise io.AuditError("expected paired Qwen query/value projections")
    for name in names:
        parent_name, child = name.rsplit(".", 1)
        parent = model.get_submodule(parent_name)
        setattr(parent, child, LoRALinear(getattr(parent, child)))
    return names


def _adapter_state(model):
    return {k: v.detach().cpu().contiguous() for k, v in model.state_dict().items()
            if k.endswith((".a", ".b"))}


def load_adapter(model, path):
    import torch
    from safetensors.torch import load_file
    expected = _adapter_state(model)
    state = load_file(str(path))
    if (set(state) != set(expected) or
            any(state[k].shape != expected[k].shape or not torch.isfinite(state[k]).all()
                for k in state)):
        raise io.AuditError("reader adapter names or shapes differ")
    params = dict(model.named_parameters())
    for name, value in state.items():
        params[name].data.copy_(value.to(device=params[name].device, dtype=params[name].dtype))


def verify_adapter(path, arm, manifest):
    path = Path(path)
    selected = io.read(path.parent/"selection.json")
    dataset_key = "passage_dataset_sha256" if arm == "passage" else "mixed_dataset_sha256"
    compatible = (selected.get(dataset_key) is not None and
                  selected.get(dataset_key) == manifest.get(dataset_key))
    if (selected.get("arm") != arm or not compatible or
            selected.get("chosen_epoch") not in (1, 2) or
            path.name != f"epoch-{selected['chosen_epoch']}.safetensors" or
            io.sha(path) != selected.get("adapter_sha256")):
        raise io.AuditError("reader adapter differs from selected training checkpoint")
    return selected


def local_preflight(cache):
    """Check the pinned local snapshot and free VRAM before loading weights."""
    import torch
    from .transformers_model import TransformersConfig
    from . import transformers_model as tm
    config = TransformersConfig(revision=runtime.REVISION, context_limit=CONTEXT_LIMIT,
                                reader_max_new_tokens=READER_CAP)
    evidence = tm.runtime_metadata(config)
    expected = {k:v for k,v in runtime.RUNTIME.items() if k not in ("python_version",)}
    if evidence["gpu"] != LOCAL_GPU or any(evidence[k] != v for k,v in expected.items()):
        raise RuntimeError("local RTX 5070 Ti or pinned model libraries differ")
    cache = Path(cache)
    if cache.name != runtime.REVISION:
        raise io.AuditError("model cache must be the pinned immutable snapshot")
    config_path = cache/"config.json"
    model_config = io.read(config_path)
    if model_config.get("model_type") != "qwen3" or model_config.get("max_position_embeddings", 0) < CONTEXT_LIMIT:
        raise io.AuditError("cached model configuration differs")
    index = io.read(cache/"model.safetensors.index.json")
    weights = sorted(set(index["weight_map"].values()))
    if not weights or any(Path(name).name != name or not (cache/name).is_file()
                          for name in weights):
        raise io.AuditError("pinned model weight shards are incomplete")
    for name in ("tokenizer.json", "tokenizer_config.json"):
        if not (cache/name).is_file():
            raise io.AuditError("pinned tokenizer asset is missing")
    free, total = torch.cuda.mem_get_info()
    return dict(**evidence, cache_path=str(cache.resolve()),
                config_sha256=io.sha(config_path),
                weight_bytes=sum((cache/name).stat().st_size for name in weights),
                weight_files=weights, free_gpu_bytes=free, total_gpu_bytes=total,
                enough_free_memory_for_fit_check=free >= MIN_FREE_GPU_BYTES)


def _load_model(cache, *, trainable):
    import torch
    from transformers import AutoModelForCausalLM
    evidence = local_preflight(cache)
    if not evidence["enough_free_memory_for_fit_check"]:
        raise RuntimeError("fewer than 14 GiB GPU memory free; wait for other GPU users before loading Qwen")
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    tok = runtime.cached_tokenizer(cache)
    model = AutoModelForCausalLM.from_pretrained(str(cache), local_files_only=True,
        trust_remote_code=False, use_safetensors=True, dtype=torch.float16,
        attn_implementation="sdpa").to("cuda")
    if trainable:
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        model.config.use_cache = False
    model.eval()
    return tok, model, evidence


def _generate(model, tok, template, row):
    import torch
    from transformers import GenerationConfig
    ids, _ = _prompt_ids(tok, template, {**row, "target": "unanswerable"})
    if len(ids) + READER_CAP > CONTEXT_LIMIT:
        raise io.AuditError("reader generation would overflow context")
    input_ids = torch.tensor([ids], device="cuda")
    settings = GenerationConfig(do_sample=False, num_beams=1,
        max_new_tokens=READER_CAP, eos_token_id=tok.eos_token_id,
        pad_token_id=tok.pad_token_id or tok.eos_token_id)
    torch.cuda.synchronize()
    started = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(input_ids=input_ids, generation_config=settings,
                                use_model_defaults=False)
    torch.cuda.synchronize()
    seconds = time.perf_counter()-started
    return dict(prediction=tok.decode(output[0, len(ids):], skip_special_tokens=True),
                input_tokens=len(ids), output_tokens=output.shape[-1]-len(ids),
                generation_seconds=seconds)


def train(package, cache, output, arm, authorization):
    """Run two fixed LoRA epochs; choose by held-out article validation F1."""
    import torch
    from safetensors.torch import save_file
    manifest, examples, _ = read_package(package)
    verify_package_tokenizer(manifest, cache)
    authority = read_authorization(authorization, manifest["version"])
    if arm not in ("passage", "mixed"):
        raise ValueError("arm must be passage or mixed")
    if arm == "mixed" and manifest.get("kind") not in ("full", "mixed-validation"):
        raise io.AuditError("mixed reader needs reviewed notebook examples")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    io.save(output/"run.json", dict(version=manifest["version"], package_sha256=manifest["manifest_sha256"],
        arm=arm, model_revision=runtime.REVISION, rank=RANK, alpha=ALPHA,
        train_recipe=TRAIN_RECIPE,
        epochs=EPOCHS, accumulation=ACCUMULATION, learning_rate=LEARNING_RATE,
        seed=SEED, cache_config_sha256=io.sha(Path(cache)/"config.json"),
        authorization=authority, authorization_sha256=io.sha(authorization)))
    try:
        stage_started = time.monotonic()
        load_started = time.perf_counter()
        tok, model, evidence = _load_model(cache, trainable=True)
        io.save(output/"runtime.json", dict(**evidence,
            model_load_seconds=time.perf_counter()-load_started))
        names = attach_lora(model)
        training = _training_rows(examples, arm, "train")
        validation = _training_rows(examples, arm, "validation")
        if not training or not validation:
            raise io.AuditError("reader train/validation arm is empty")
        weights = _source_weights(training)
        prepared = [(_prompt_ids(tok, manifest["template"], row), row) for row in training]
        optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),
            lr=LEARNING_RATE, betas=(.9, .999), eps=1e-8, weight_decay=0)
        scaler = torch.amp.GradScaler("cuda")
        epochs = []
        for epoch in range(EPOCHS):
            order = list(range(len(prepared)))
            random.Random(SEED+epoch).shuffle(order)
            model.train()
            losses, train_tokens, overflow_retries = [], 0, 0
            started = time.perf_counter()
            with (output/f"epoch-{epoch+1}-events.jsonl").open("x", encoding="utf-8") as trace:
                for start in range(0, len(order), ACCUMULATION):
                    group = order[start:start+ACCUMULATION]
                    for attempt in range(1, 17):
                        optimizer.zero_grad(set_to_none=True)
                        for index in group:
                            if time.monotonic()-stage_started >= authority["max_gpu_seconds"]:
                                raise TimeoutError("reader training GPU ceiling reached before next example")
                            (prompt, answer), row = prepared[index]
                            ids, labels = supervised_tokens(prompt, answer)
                            event = dict(event="request", epoch=epoch+1, attempt=attempt,
                                group_start=start, article_id=row["article_id"],
                                question_id=row["question_id"], source=row["source"],
                                input_tokens=len(ids), prompt_sha256=_hash(row["context"]),
                                target_sha256=_hash(row["target"]))
                            trace.write(json.dumps(event, sort_keys=True)+"\n"); trace.flush(); os.fsync(trace.fileno())
                            input_ids = torch.tensor([ids], device="cuda")
                            target = torch.tensor([labels], device="cuda")
                            started_example = time.perf_counter()
                            with torch.autocast("cuda", dtype=torch.float16):
                                loss = model(input_ids=input_ids, labels=target).loss
                            if not torch.isfinite(loss):
                                raise FloatingPointError("nonfinite reader training loss")
                            scaler.scale(loss*weights[row["source"]]/len(group)).backward()
                            torch.cuda.synchronize()
                            trace.write(json.dumps(dict(event="response", **{k:v for k,v in event.items() if k!="event"},
                                loss=float(loss.detach()), elapsed_seconds=time.perf_counter()-started_example),
                                sort_keys=True)+"\n"); trace.flush(); os.fsync(trace.fileno())
                            losses.append(float(loss.detach()))
                            train_tokens += len(ids)
                        scaler.unscale_(optimizer)
                        norm = torch.nn.utils.clip_grad_norm_(
                            (p for p in model.parameters() if p.requires_grad), 1.)
                        old_scale = scaler.get_scale()
                        scaler.step(optimizer)
                        scaler.update()
                        overflow = scaler.get_scale() < old_scale
                        trace.write(json.dumps(dict(event="optimizer_step", epoch=epoch+1,
                            group_start=start, attempt=attempt, loss_scale_before=old_scale,
                            loss_scale_after=scaler.get_scale(), overflow=overflow,
                            gradient_norm=float(norm) if torch.isfinite(norm) else None,
                            nonfinite_gradient=not bool(torch.isfinite(norm))), sort_keys=True)+"\n")
                        trace.flush(); os.fsync(trace.fileno())
                        if overflow:
                            overflow_retries += 1
                            if attempt == 16:
                                raise FloatingPointError("reader gradient overflow persisted after 16 attempts")
                            continue
                        if not torch.isfinite(norm):
                            raise FloatingPointError("nonfinite reader adapter gradient without scaler overflow")
                        break
            torch.cuda.synchronize()
            train_seconds = time.perf_counter()-started
            path = output/f"epoch-{epoch+1}.safetensors"
            save_file(_adapter_state(model), str(path))
            model.eval()
            predictions = []
            with (output/f"epoch-{epoch+1}-validation.jsonl").open("x", encoding="utf-8") as trace:
                for row in validation:
                    if time.monotonic()-stage_started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("reader validation GPU ceiling reached")
                    request = dict(article_id=row["article_id"], question_id=row["question_id"],
                                   source=row["source"], context_sha256=row["context_sha256"])
                    trace.write(json.dumps(dict(event="request", **request), sort_keys=True)+"\n")
                    trace.flush(); os.fsync(trace.fileno())
                    result = _generate(model, tok, manifest["template"], row)
                    score = q.grade(result["prediction"], row["aliases"])["f1"]
                    response = dict(**request, **result, f1=score)
                    trace.write(json.dumps(dict(event="response", **response), sort_keys=True)+"\n")
                    trace.flush(); os.fsync(trace.fileno())
                    predictions.append(response)
            report = dict(epoch=epoch+1, adapter_sha256=io.sha(path),
                training_examples=len(training), validation_examples=len(validation),
                train_input_tokens=train_tokens, mean_loss=sum(losses)/len(losses),
                train_seconds=train_seconds, overflow_retries=overflow_retries,
                source_weights=weights, train_recipe=TRAIN_RECIPE,
                validation_f1=_macro_f1(predictions),
                validation_predictions=predictions, modules=names)
            io.save(output/f"epoch-{epoch+1}.json", report)
            epochs.append(report)
        chosen = max(epochs, key=lambda row:(row["validation_f1"], -row["epoch"]))
        io.save(output/"selection.json", dict(chosen_epoch=chosen["epoch"],
            adapter_sha256=chosen["adapter_sha256"], selection="highest validation F1; tie epoch 1",
            package_sha256=manifest["manifest_sha256"], arm=arm,
            passage_dataset_sha256=manifest["passage_dataset_sha256"],
            mixed_dataset_sha256=manifest["mixed_dataset_sha256"],
            stage_seconds=time.monotonic()-stage_started))
        return chosen
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error)))
        raise


def validate_reader(package, cache, output, authorization, *, view="passage",
                    arm="stock", adapter=None):
    """Measure one reader on a frozen passage or mixed validation fold."""
    manifest, examples, _ = read_package(package)
    verify_package_tokenizer(manifest, cache)
    authority = read_authorization(authorization, manifest["version"])
    if arm == "stock":
        if adapter is not None:
            raise ValueError("stock validation cannot use an adapter")
    elif arm in ("passage", "mixed") and adapter is not None:
        verify_adapter(adapter, arm, manifest)
    else:
        raise ValueError("adapted validation needs its selected adapter")
    if view == "mixed" and manifest.get("kind") not in ("mixed-validation", "full"):
        raise io.AuditError("mixed stock validation needs reviewed notebook examples")
    validation = _training_rows(examples, view, "validation")
    if not validation:
        raise io.AuditError("passage validation fold is empty")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    identity = dict(version=manifest["version"], arm=arm, kind="reader-validation", view=view,
                    package_sha256=manifest["manifest_sha256"],
                    passage_dataset_sha256=manifest["passage_dataset_sha256"],
                    mixed_dataset_sha256=manifest["mixed_dataset_sha256"],
                    adapter_sha256=io.sha(adapter) if adapter else None,
                    authorization=authority, authorization_sha256=io.sha(authorization))
    io.save(output/"run.json", identity)
    try:
        stage_started = time.monotonic()
        load_started = time.perf_counter()
        tok, model, evidence = _load_model(cache, trainable=False)
        io.save(output/"runtime.json", dict(**evidence,
            model_load_seconds=time.perf_counter()-load_started))
        if adapter:
            attach_lora(model)
            load_adapter(model, adapter)
        model.eval()
        results = []
        with (output/"predictions.jsonl").open("x", encoding="utf-8") as trace:
            for row in validation:
                if time.monotonic()-stage_started >= authority["max_gpu_seconds"]:
                    raise TimeoutError("stock validation GPU ceiling reached")
                request = dict(article_id=row["article_id"], question_id=row["question_id"],
                               source=row["source"], context_sha256=row["context_sha256"])
                trace.write(json.dumps(dict(event="request", **request), sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                result = _generate(model, tok, manifest["template"], row)
                scores = q.grade(result["prediction"], row["aliases"])
                response = dict(**request, **result, f1=scores["f1"],
                                exact_match=scores["exact_match"])
                trace.write(json.dumps(dict(event="response", **response), sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                results.append(response)
        by_source = {}
        for source in sorted({x["source"] for x in results}):
            source_rows = [x for x in results if x["source"] == source]
            by_source[source] = dict(cases=len(source_rows),
                f1=sum(x["f1"] for x in source_rows)/len(source_rows),
                exact_match=sum(x["exact_match"] for x in source_rows)/len(source_rows))
        report = dict(**identity, cases=len(results),
            articles=len({x["article_id"] for x in results}),
            f1=_macro_f1(results),
            by_source=by_source,
            exact_match=sum(x["exact_match"] for x in results)/len(results),
            input_tokens=sum(x["input_tokens"] for x in results),
            output_tokens=sum(x["output_tokens"] for x in results),
            generation_seconds=sum(x["generation_seconds"] for x in results),
            stage_seconds=time.monotonic()-stage_started)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error)))
        raise


def evaluate_gate(package, cache, output, *, arm, authorization, adapter=None):
    """Keep raw predictions and generation usage; gate is per reader identity."""
    manifest, examples, cases = read_package(package)
    if manifest.get("kind") != "full":
        raise io.AuditError("evidence gate needs reviewed full reader package")
    verify_package_tokenizer(manifest, cache)
    authority = read_authorization(authorization, manifest["version"])
    if arm == "stock":
        if adapter is not None:
            raise ValueError("stock reader must not load an adapter")
    elif arm not in ("passage", "mixed") or adapter is None:
        raise ValueError("adapted reader requires its matching adapter")
    if adapter:
        verify_adapter(adapter, arm, manifest)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    identity = dict(version=GATE_VERSION, arm=arm, package_sha256=manifest["manifest_sha256"],
                    adapter_sha256=io.sha(adapter) if adapter else None,
                    authorization=authority, authorization_sha256=io.sha(authorization))
    io.save(output/"run.json", identity)
    try:
        stage_started = time.monotonic()
        load_started = time.perf_counter()
        tok, model, evidence = _load_model(cache, trainable=False)
        io.save(output/"runtime.json", dict(**evidence,
            model_load_seconds=time.perf_counter()-load_started))
        if adapter:
            attach_lora(model)
            load_adapter(model, adapter)
        model.eval()
        predictions = []
        question_map = {(x["article_id"], x["question_id"]): x
                        for x in manifest["gate_questions"]}
        with (output/"predictions.jsonl").open("x", encoding="utf-8") as handle:
            for case in cases:
                question = question_map[(case["article_id"], case["question_id"])]
                for label in ("sufficient", "missing"):
                    if time.monotonic()-stage_started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("reader gate GPU ceiling reached before next request")
                    request = dict(article_id=case["article_id"], question_id=case["question_id"],
                                   format=case["format"], arm=label, context_sha256=_hash(case[label]),
                                   question=question["question"])
                    handle.write(json.dumps(dict(event="request", **request), ensure_ascii=False)+"\n")
                    handle.flush()
                    result = _generate(model, tok, manifest["template"],
                        {"context":case[label], "question":question["question"]})
                    response = dict(**request, **result)
                    handle.write(json.dumps(dict(event="response", **response), ensure_ascii=False)+"\n")
                    handle.flush()
                    predictions.append(response)
        questions = {(x["article_id"], x["question_id"]): x
                     for x in manifest["gate_questions"]}
        report = gate_metrics(cases, predictions, questions)
        io.save(output/"report.json", {**identity, **report,
            "input_tokens":sum(x["input_tokens"] for x in predictions),
            "output_tokens":sum(x["output_tokens"] for x in predictions),
            "generation_seconds":sum(x["generation_seconds"] for x in predictions),
            "stage_seconds":time.monotonic()-stage_started})
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error)))
        raise


def gate_predictions_from_trace(cases, questions, events):
    """Recover only a complete, ordered request/response gate ledger."""
    expected = [(case, label) for case in cases for label in ("sufficient", "missing")]
    if len(events) != 2*len(expected):
        raise io.AuditError("gate trace does not cover every request and response")
    predictions = []
    for index, (case, label) in enumerate(expected):
        request, response = events[2*index:2*index+2]
        identity = dict(article_id=case["article_id"], question_id=case["question_id"],
            format=case["format"], arm=label, context_sha256=_hash(case[label]),
            question=questions[(case["article_id"], case["question_id"])]["question"])
        if request != {"event":"request", **identity} or response.get("event") != "response" or any(
                response.get(key) != value for key, value in identity.items()):
            raise io.AuditError("gate trace request, response or frozen context differs")
        for field in ("prediction", "input_tokens", "output_tokens", "generation_seconds"):
            if field not in response:
                raise io.AuditError("gate trace response is incomplete")
        if (type(response["input_tokens"]) is not int or response["input_tokens"] < 0 or
                type(response["output_tokens"]) is not int or response["output_tokens"] < 0 or
                not isinstance(response["generation_seconds"], (int, float)) or
                not math.isfinite(response["generation_seconds"]) or response["generation_seconds"] < 0):
            raise io.AuditError("gate trace usage is invalid")
        predictions.append({key:value for key,value in response.items() if key != "event"})
    return predictions


def recover_gate_report(package, failed_run, output):
    """Score complete raw predictions after the known report-assembly failure."""
    manifest, _, cases = read_package(package)
    failed_run = Path(failed_run)
    identity = io.read(failed_run/"run.json")
    error = io.read(failed_run/"error.json")
    if ((failed_run/"report.json").exists() or identity.get("version") != GATE_VERSION or
            identity.get("package_sha256") != manifest["manifest_sha256"] or
            error != {"type":"TypeError", "message":"dict() got multiple values for keyword argument 'version'"}):
        raise io.AuditError("gate recovery does not match known completed-report failure")
    questions = {(x["article_id"], x["question_id"]):x for x in manifest["gate_questions"]}
    trace = failed_run/"predictions.jsonl"
    predictions = gate_predictions_from_trace(cases, questions, _lines(trace))
    report = gate_metrics(cases, predictions, questions)
    recovered = {**identity, **report,
        "input_tokens":sum(x["input_tokens"] for x in predictions),
        "output_tokens":sum(x["output_tokens"] for x in predictions),
        "generation_seconds":sum(x["generation_seconds"] for x in predictions),
        "stage_seconds":None,
        "recovered_from":str(failed_run), "raw_predictions_sha256":io.sha(trace),
        "original_failure":error}
    io.save(output, recovered)
    return recovered


def compare_gates(stock, passage, mixed):
    reports = [io.read(path) for path in (stock, passage, mixed)]
    coverage = [tuple((x["article_id"], x["question_id"], x["format"])
                      for x in r["cases"]) for r in reports]
    if ({r["arm"] for r in reports} != {"stock", "passage", "mixed"} or
            len({r["package_sha256"] for r in reports}) != 1 or
            len(set(coverage)) != 1):
        raise io.AuditError("reader gate reports are not matched")
    return dict(package_sha256=reports[0]["package_sha256"],
                readers={r["arm"]: {"passed":r["passed"], "by_format":r["by_format"]}
                         for r in reports}, writer_training_allowed=reports[2]["passed"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preflight = commands.add_parser("preflight")
    preflight.add_argument("cache", type=Path)
    review = commands.add_parser("review-packet")
    for name in ("training", "handoff", "tokenizer", "output"):
        review.add_argument(name, type=Path)
    prep = commands.add_parser("prepare")
    for name in ("root", "training", "development", "handoff", "labels", "gate", "tokenizer"):
        prep.add_argument(name, type=Path)
    passage = commands.add_parser("prepare-passage")
    for name in ("root", "training", "handoff", "tokenizer"):
        passage.add_argument(name, type=Path)
    mixed = commands.add_parser("prepare-mixed")
    for name in ("root", "training", "handoff", "labels", "tokenizer"):
        mixed.add_argument(name, type=Path)
    training = commands.add_parser("train")
    for name in ("package", "cache", "output"):
        training.add_argument(name, type=Path)
    training.add_argument("--arm", required=True, choices=("passage", "mixed"))
    training.add_argument("--authorization", type=Path, required=True)
    stock_validation = commands.add_parser("validate-stock")
    for name in ("package", "cache", "output"):
        stock_validation.add_argument(name, type=Path)
    stock_validation.add_argument("--authorization", type=Path, required=True)
    stock_validation.add_argument("--view", choices=("passage", "mixed"), default="passage")
    adapted_validation = commands.add_parser("validate-adapter")
    for name in ("package", "cache", "output"):
        adapted_validation.add_argument(name, type=Path)
    adapted_validation.add_argument("--arm", choices=("passage", "mixed"), required=True)
    adapted_validation.add_argument("--adapter", type=Path, required=True)
    adapted_validation.add_argument("--authorization", type=Path, required=True)
    adapted_validation.add_argument("--view", choices=("passage", "mixed"), default="mixed")
    gate = commands.add_parser("gate")
    for name in ("package", "cache", "output"):
        gate.add_argument(name, type=Path)
    gate.add_argument("--arm", required=True, choices=("stock", "passage", "mixed"))
    gate.add_argument("--adapter", type=Path)
    gate.add_argument("--authorization", type=Path, required=True)
    compare = commands.add_parser("compare-gates")
    for name in ("stock", "passage", "mixed", "output"):
        compare.add_argument(name, type=Path)
    recover = commands.add_parser("recover-gate-report")
    for name in ("package", "failed_run", "output"):
        recover.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.command == "preflight":
        result = local_preflight(args.cache)
    elif args.command == "review-packet":
        result = notebook_review_packet(args.training, args.handoff,
                                        args.tokenizer, args.output)
    elif args.command == "prepare":
        result = prepare(args.root, args.training, args.development,
                         args.handoff, args.labels, args.gate, args.tokenizer)
    elif args.command == "prepare-passage":
        result = prepare_passage(args.root, args.training, args.handoff, args.tokenizer)
    elif args.command == "prepare-mixed":
        result = prepare_passage(args.root, args.training, args.handoff, args.tokenizer,
                                 labels_path=args.labels)
    elif args.command == "train":
        result = train(args.package, args.cache, args.output, args.arm, args.authorization)
    elif args.command == "validate-stock":
        result = validate_reader(args.package, args.cache, args.output, args.authorization,
                                view=args.view)
    elif args.command == "validate-adapter":
        result = validate_reader(args.package, args.cache, args.output, args.authorization,
                                 view=args.view, arm=args.arm, adapter=args.adapter)
    elif args.command == "gate":
        result = evaluate_gate(args.package, args.cache, args.output,
                               arm=args.arm, adapter=args.adapter, authorization=args.authorization)
    elif args.command == "recover-gate-report":
        result = recover_gate_report(args.package, args.failed_run, args.output)
    else:
        result = compare_gates(args.stock, args.passage, args.mixed)
        io.save(args.output, result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
