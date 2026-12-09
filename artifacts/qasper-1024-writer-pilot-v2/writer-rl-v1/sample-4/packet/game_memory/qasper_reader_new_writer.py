"""Reader v2 data from complete, audited corrected-writer notebook chains."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import time

from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample
from . import qasper_reader_finetune as reader
from . import qasper_new_writer_notes as notes

VERSION = reader.NEW_WRITER_VERSION


def source_articles(path, manifest):
    digest = io.sha(path)
    if (digest != manifest["source_sha256"] or
            digest not in (runtime.TRAIN_SHA, reader.DEV_SHA)):
        raise io.AuditError("QASPER source differs from frozen train/development bytes")
    articles = io.read(path)
    if not isinstance(articles, dict) or not articles:
        raise io.AuditError("QASPER source must contain articles")
    return articles


def literal_candidate(answers, notebook):
    """Suggest only contiguous answer phrases; a reviewer still decides support."""
    text = q.normalize_answer(notebook)
    for answer in answers:
        clean = re.sub(r"\bBIBREF\d+\b", "", answer).strip(" ,")
        phrase = q.normalize_answer(clean)
        if phrase and phrase in text:
            return clean
    return None


def read_notes(package, writer_run, cache, *, writer_version=notes.VERSION):
    manifest, inputs = notes.read_package(package, cache)
    if (writer_version == notes.VERSION and
            manifest["version"] == notes.BUDGET_PACKAGE_VERSION):
        writer_version = notes.BUDGET_ADAPTED_VERSION
    writer_run = Path(writer_run)
    run_id = io.read(writer_run/"run.json")
    audited = io.read(writer_run/"audited-report.json")
    final_path = writer_run/"audited-final-notes.jsonl"
    if (run_id.get("version") != writer_version or
            run_id.get("package_sha256") != manifest["manifest_sha256"] or
            audited.get("version") != writer_version or not audited.get("complete") or
            io.sha(final_path) != audited["final_notes_sha256"] or
            audited["final_notes"] != 2*len(inputs)):
        raise io.AuditError("new writer final notes differ from audited run")
    rows = reader._lines(final_path)
    indexed = {}
    for row in rows:
        key = (row["article_id"], row["format"])
        if (key in indexed or row["format"] not in ("prose", "json") or
                row["note_sha256"] != reader._hash(row["note"])):
            raise io.AuditError("new writer final note identity differs")
        indexed[key] = row
    for item in inputs:
        for fmt in ("prose", "json"):
            row = indexed.get((item["article_id"], fmt))
            if (row is None or row["split"] != item["split"] or
                    row["source_sha256"] != item["source_sha256"] or
                    len(row["chain"]) != len(item["chunks"])):
                raise io.AuditError("new writer final note coverage differs")
    return manifest, inputs, indexed


def review_packet(package, writer_run, training_path, cache, output):
    """Make all note/question cases for independent support review."""
    manifest, inputs, indexed = read_notes(package, writer_run, cache)
    training = source_articles(training_path, manifest)
    references = {x["article_id"]:x for x in io.read(Path(package)/"review-references.json")}
    rows = []
    for item in inputs:
        aid = item["article_id"]
        source, paragraphs = sample.render_article(training[aid])
        if reader._hash(source) != item["source_sha256"]:
            raise io.AuditError("review paper source differs")
        for fmt in ("prose", "json"):
            note = indexed[(aid, fmt)]
            for question in references[aid]["unanswerable"]:
                rows.append(dict(article_id=aid,
                    question_id=question["question_id"], split=item["split"],
                    format=fmt, note_sha256=note["note_sha256"],
                    notebook=note["note"],
                    question_for_review_only=question["question"],
                    original_annotation="unanswerable",
                    answers_for_review_only=None,
                    literal_candidate_for_review_only=None,
                    evidence_for_review_only=None,
                    instruction=("Confirm this final notebook lacks enough evidence "
                                 "to answer. Record null only if it really does; "
                                 "leave ambiguous cases unlabelled.")))
            for question in references[aid]["answerable"]:
                rows.append(dict(article_id=aid, question_id=question["question_id"],
                    split=item["split"], format=fmt,
                    note_sha256=note["note_sha256"], notebook=note["note"],
                    question_for_review_only=question["question"],
                    original_annotation="extractive",
                    answers_for_review_only=question["answers"],
                    literal_candidate_for_review_only=literal_candidate(
                        question["answers"], note["note"]),
                    evidence_for_review_only=paragraphs[
                        question["evidence"]["paragraph_index"]]["text"],
                    instruction=("Record an answer supported by this final notebook, "
                                 "or null if it lacks enough evidence. Do not infer a "
                                 "missing fact from the source paragraph.")))
    output = Path(output)
    with output.open("x", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False)+"\n")
    return dict(cases=len(rows), articles=len(inputs), sha256=io.sha(output))


def reviewed_labels(labels, references, indexed):
    """Bind independent support judgments to exact final notebook bytes."""
    accepted = {}
    for label in labels:
        if set(label) != {"article_id", "question_id", "format", "note_sha256",
                          "supported_answer", "reviewer"}:
            raise io.AuditError("new-writer reader label fields differ")
        aid, qid, fmt = label["article_id"], label["question_id"], label["format"]
        key = (aid, qid, fmt)
        if (key in accepted or aid not in references or (aid, fmt) not in indexed or
                qid not in {x["question_id"] for kind in ("answerable", "unanswerable")
                            for x in references[aid][kind]} or
                label["note_sha256"] != indexed[(aid, fmt)]["note_sha256"] or
                not isinstance(label["reviewer"], str) or not label["reviewer"].strip()):
            raise io.AuditError("new-writer reader label is duplicate or unbound")
        target = label["supported_answer"]
        if target is not None and (not isinstance(target, str) or not target.strip() or
                                   q.normalize_answer(target) == "unanswerable"):
            raise io.AuditError("supported answer must be text or null")
        if target is not None and qid in {
                x["question_id"] for x in references[aid]["unanswerable"]}:
            raise io.AuditError("original unanswerable case cannot become a positive label")
        accepted[key] = target
    return accepted


def compile_examples(package, writer_run, training_path, cache, labels):
    manifest, inputs, indexed = read_notes(package, writer_run, cache)
    training = source_articles(training_path, manifest)
    references = {x["article_id"]:x for x in io.read(Path(package)/"review-references.json")}
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    accepted = reviewed_labels(labels, references, indexed)
    examples = []
    for item in inputs:
        aid, split = item["article_id"], item["split"]
        source, paragraphs = sample.render_article(training[aid])
        if reader._hash(source) != item["source_sha256"]:
            raise io.AuditError("reader source differs from writer input")
        for question in references[aid]["answerable"]:
            qid = question["question_id"]
            evidence = paragraphs[question["evidence"]["paragraph_index"]]["text"]
            examples.append(dict(article_id=aid, question_id=qid, split=split,
                source="passage", context=evidence, question=question["question"],
                target=question["answers"][0], aliases=question["answers"],
                source_sha256=item["source_sha256"],
                context_sha256=reader._hash(evidence), label_kind="supported"))
        for fmt in ("prose", "json"):
            note = indexed[(aid, fmt)]
            reader._checked_note(note["note"], fmt, count,
                                 limit=manifest["notebook_limit"])
            for question in references[aid]["unanswerable"]:
                key = (aid, question["question_id"], fmt)
                if key not in accepted:
                    continue
                if accepted[key] is not None:
                    raise io.AuditError("reviewed native unanswerable target differs")
                examples.append(dict(article_id=aid,
                    question_id=question["question_id"], split=split,
                    source="notebook_"+fmt, context=note["note"],
                    question=question["question"], target="unanswerable",
                    aliases=["unanswerable"], source_sha256=item["source_sha256"],
                    context_sha256=note["note_sha256"],
                    writer_run=str(writer_run),
                    label_kind="reviewed_native_unanswerable"))
            for question in references[aid]["answerable"]:
                qid = question["question_id"]
                key = (aid, qid, fmt)
                if key not in accepted:
                    continue
                target = accepted[key]
                examples.append(dict(article_id=aid, question_id=qid,
                    split=split, source="notebook_"+fmt, context=note["note"],
                    question=question["question"],
                    target=target if target is not None else "unanswerable",
                    aliases=[target] if target is not None else ["unanswerable"],
                    source_sha256=item["source_sha256"],
                    context_sha256=note["note_sha256"], writer_run=str(writer_run),
                    label_kind="reviewed_supported" if target is not None
                               else "reviewed_missing"))
    return examples


def add_passage_anchor(examples, old_examples, validation_ids):
    """Reuse old verified passages without leaking any new validation paper."""
    result = list(examples)
    seen = {(x["article_id"], x["question_id"])
            for x in result if x["source"] == "passage"}
    for row in old_examples:
        key = (row["article_id"], row["question_id"])
        if row["source"] != "passage" or row["article_id"] in validation_ids or key in seen:
            continue
        result.append(dict(row, split="train", label_kind="supported"))
        seen.add(key)
    return result


def prepare_reader(root, package, writer_run, training_path, cache, labels_path,
                   passage_package):
    root = Path(root)
    manifest, inputs, _ = read_notes(package, writer_run, cache)
    examples = compile_examples(package, writer_run, training_path, cache,
                                reader._lines(labels_path))
    old_manifest, old_examples, _ = reader.read_package(passage_package)
    if (old_manifest["version"] != reader.VERSION or
            old_manifest["kind"] != "passage-only" or
            old_manifest["source_files"].get(str(training_path)) != io.sha(training_path)):
        raise io.AuditError("verified passage anchor package differs")
    examples = add_passage_anchor(examples, old_examples,
                                  set(manifest["validation_article_ids"]))
    counts = Counter((x["split"], x["source"], x["label_kind"]) for x in examples)
    for split in ("train", "validation"):
        for fmt in ("prose", "json"):
            if not counts[(split, "notebook_"+fmt, "reviewed_native_unanswerable")]:
                raise io.AuditError("missing natural no-answer notebook supervision")
            if not counts[(split, "notebook_"+fmt, "reviewed_supported")]:
                raise io.AuditError("missing reviewed answerable notebook supervision")
    template_path = Path("data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json")
    template = q.reader_template(template_path)
    tok = runtime.cached_tokenizer(cache)
    for row in examples:
        if (paper.prompt_tokens(tok, q.reader_messages(template, row["context"],
                                                         row["question"])) + reader.READER_CAP
                > reader.CONTEXT_LIMIT):
            raise io.AuditError("new-writer reader context exceeds limit")
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"examples.json", examples)
    io.save(root/"gate.json", [])
    tokenizer_files = {name:io.sha(Path(cache)/name)
                       for name in ("tokenizer.json", "tokenizer_config.json")}
    version = (reader.BUDGET_VERSION if
               manifest["version"] == notes.BUDGET_PACKAGE_VERSION else VERSION)
    budget_identity = ({"notebook_budget":manifest["notebook_limit"]}
                       if version == reader.BUDGET_VERSION else {})
    passage = io.digest(dict(version=version, view="passage", template=template,
        tokenizer_files=tokenizer_files,
        rows=[x for x in examples if x["source"] == "passage"],
        **budget_identity))
    mixed = io.digest(dict(version=version, view="mixed", template=template,
        tokenizer_files=tokenizer_files, rows=examples, **budget_identity))
    result = dict(version=version, kind="mixed-validation", model_id=runtime.MODEL_ID,
        revision=runtime.REVISION, budget=manifest["notebook_limit"],
        context_limit=reader.CONTEXT_LIMIT, reader_cap=reader.READER_CAP,
        template=template, tokenizer_files=tokenizer_files,
        validation_ids=manifest["validation_article_ids"],
        writer_adapter_sha256=io.read(Path(writer_run)/"run.json")["adapter_sha256"],
        writer_notes_sha256=io.sha(Path(writer_run)/"audited-final-notes.jsonl"),
        labels_sha256=io.sha(labels_path),
        passage_anchor_package_sha256=old_manifest["manifest_sha256"],
        source_files={str(path):io.sha(path) for path in
            (training_path, template_path, labels_path,
             Path(package)/"manifest.json", Path(writer_run)/"audited-report.json",
             Path(passage_package)/"manifest.json")},
        passage_dataset_sha256=passage, mixed_dataset_sha256=mixed,
        examples_sha256=io.sha(root/"examples.json"),
        gate_sha256=io.sha(root/"gate.json"),
        counts={"/".join(key):value for key,value in counts.items()})
    result["manifest_sha256"] = io.digest(result)
    io.save(root/"manifest.json", result)
    return result


def external_test(reader_package, test_notes_package, test_writer_run,
                  development_path, labels_path, cache, output,
                  authorization, *, arm, adapter=None):
    """Compare stock and selected reader on untouched new-writer final notes."""
    manifest, _, _ = reader.read_package(reader_package)
    if manifest["version"] != VERSION or manifest["kind"] != "mixed-validation":
        raise io.AuditError("external test needs frozen reader v2 package")
    authority = reader.read_authorization(authorization, VERSION)
    if arm == "stock":
        if adapter is not None:
            raise ValueError("stock reader cannot load an adapter")
    elif arm == "mixed" and adapter is not None:
        reader.verify_adapter(adapter, "mixed", manifest)
    else:
        raise ValueError("external test needs stock or selected mixed reader")
    test_manifest, _, _ = read_notes(test_notes_package, test_writer_run, cache)
    if test_manifest["source_sha256"] != io.sha(development_path):
        raise io.AuditError("external development source differs")
    if set(test_manifest["article_ids"]) & set(manifest["validation_ids"]):
        raise io.AuditError("reader training and external test articles overlap")
    examples = compile_examples(test_notes_package, test_writer_run,
                                development_path, cache, reader._lines(labels_path))
    if not examples or any(x["split"] != "test" for x in examples):
        raise io.AuditError("external reader test has no test examples")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    identity = dict(version=VERSION, kind="external-development-test", arm=arm,
        reader_package_sha256=manifest["manifest_sha256"],
        test_notes_manifest_sha256=test_manifest["manifest_sha256"],
        test_notes_sha256=io.sha(Path(test_writer_run)/"audited-final-notes.jsonl"),
        labels_sha256=io.sha(labels_path),
        adapter_sha256=io.sha(adapter) if adapter is not None else None,
        authorization=authority, authorization_sha256=io.sha(authorization))
    io.save(output/"run.json", identity)
    started = time.monotonic()
    try:
        tok, model, runtime_evidence = reader._load_model(cache, trainable=False)
        io.save(output/"runtime.json", runtime_evidence)
        if adapter is not None:
            reader.attach_lora(model)
            reader.load_adapter(model, adapter)
        model.eval()
        scored = []
        with (output/"predictions.jsonl").open("x", encoding="utf-8") as trace:
            for row in examples:
                if time.monotonic()-started >= authority["max_gpu_seconds"]:
                    raise TimeoutError("reader external test GPU ceiling reached")
                request = dict(event="request", article_id=row["article_id"],
                    question_id=row["question_id"], source=row["source"],
                    label_kind=row["label_kind"],
                    context_sha256=row["context_sha256"])
                trace.write(json.dumps(request, sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                result = reader._generate(model, tok, manifest["template"], row)
                grade = q.grade(result["prediction"], row["aliases"])
                response = dict(**{k:v for k,v in request.items() if k!="event"},
                    event="response", **result, f1=grade["f1"],
                    exact_match=grade["exact_match"])
                trace.write(json.dumps(response, sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                scored.append(response)
        by_group = {}
        for source, kind in sorted({(x["source"], x["label_kind"]) for x in scored}):
            rows = [x for x in scored if x["source"] == source and x["label_kind"] == kind]
            by_group[f"{source}/{kind}"] = dict(cases=len(rows),
                f1=sum(x["f1"] for x in rows)/len(rows),
                exact_match=sum(x["exact_match"] for x in rows)/len(rows),
                abstained=sum(q.normalize_answer(x["prediction"]) == "unanswerable"
                              for x in rows))
        report = dict(**identity, cases=len(scored),
            articles=len({x["article_id"] for x in scored}),
            by_group=by_group,
            input_tokens=sum(x["input_tokens"] for x in scored),
            output_tokens=sum(x["output_tokens"] for x in scored),
            generation_seconds=sum(x["generation_seconds"] for x in scored),
            stage_seconds=time.monotonic()-started)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error),
            stage_seconds=time.monotonic()-started))
        raise


def external_gate(reader_package, gate_package, cache, output, authorization, adapter):
    """Retest the earlier matched sufficient/missing gate with the new reader."""
    current, examples, _ = reader.read_package(reader_package)
    older, _, cases = reader.read_package(gate_package)
    if (current["version"] != VERSION or current["kind"] != "mixed-validation" or
            older["version"] != reader.VERSION or older["kind"] != "full" or
            current["template"] != older["template"]):
        raise io.AuditError("external gate packages differ from the fixed reader setup")
    reader.verify_package_tokenizer(current, cache)
    reader.verify_package_tokenizer(older, cache)
    reader.verify_adapter(adapter, "mixed", current)
    authority = reader.read_authorization(authorization, VERSION)
    trained = {x["article_id"] for x in examples}
    if trained & {x["article_id"] for x in cases}:
        raise io.AuditError("external gate includes a reader training paper")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    identity = dict(version="qasper-reader-v2-external-gate-v1",
        reader_package_sha256=current["manifest_sha256"],
        gate_package_sha256=older["manifest_sha256"], adapter_sha256=io.sha(adapter),
        authorization=authority, authorization_sha256=io.sha(authorization))
    io.save(output/"run.json", identity)
    started = time.monotonic()
    try:
        tok, model, runtime_evidence = reader._load_model(cache, trainable=False)
        io.save(output/"runtime.json", runtime_evidence)
        reader.attach_lora(model)
        reader.load_adapter(model, adapter)
        model.eval()
        questions = {(x["article_id"], x["question_id"]):x
                     for x in older["gate_questions"]}
        predictions = []
        with (output/"predictions.jsonl").open("x", encoding="utf-8") as trace:
            for case in cases:
                key = case["article_id"], case["question_id"]
                for arm in ("sufficient", "missing"):
                    if time.monotonic()-started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("external gate GPU ceiling reached")
                    request = dict(article_id=key[0], question_id=key[1],
                        format=case["format"], arm=arm,
                        context_sha256=reader._hash(case[arm]),
                        question=questions[key]["question"])
                    trace.write(json.dumps(dict(event="request", **request),
                                           ensure_ascii=False)+"\n")
                    trace.flush(); os.fsync(trace.fileno())
                    result = reader._generate(model, tok, current["template"],
                        {"context":case[arm], "question":questions[key]["question"]})
                    prediction = dict(**request, **result)
                    trace.write(json.dumps(dict(event="response", **prediction),
                                           ensure_ascii=False)+"\n")
                    trace.flush(); os.fsync(trace.fileno())
                    predictions.append(prediction)
        scored = reader.gate_metrics(cases, predictions, questions)
        report = {**scored, **identity,
            "input_tokens":sum(x["input_tokens"] for x in predictions),
            "output_tokens":sum(x["output_tokens"] for x in predictions),
            "generation_seconds":sum(x["generation_seconds"] for x in predictions),
            "stage_seconds":time.monotonic()-started}
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error),
            stage_seconds=time.monotonic()-started))
        raise


def original_cases(inputs, indexed, references):
    """Make the same original QASPER questions for either complete system."""
    cases = []
    for item in inputs:
        aid = item["article_id"]
        for fmt in ("prose", "json"):
            note = indexed[(aid, fmt)]
            for question in references[aid]["answerable"]:
                aliases = list(question["answers"])
                aliases += [re.sub(r"\bBIBREF\d+\b", "", answer).strip()
                            for answer in aliases if re.search(r"\bBIBREF\d+\b", answer)]
                cases.append(dict(article_id=aid, question_id=question["question_id"],
                    format=fmt, question=question["question"], note=note["note"],
                    note_sha256=note["note_sha256"], original_kind="answerable",
                    aliases=aliases))
            for question in references[aid]["unanswerable"]:
                cases.append(dict(article_id=aid, question_id=question["question_id"],
                    format=fmt, question=question["question"], note=note["note"],
                    note_sha256=note["note_sha256"], original_kind="unanswerable",
                    aliases=["unanswerable"]))
    keys = [(x["article_id"], x["question_id"], x["format"]) for x in cases]
    if len(keys) != len(set(keys)):
        raise io.AuditError("end-to-end questions are duplicated")
    return cases


def end_to_end_test(reader_package, test_notes_package, writer_run, cache,
                    output, authorization, *, arm, adapter=None):
    """Score both complete writer/reader systems on the same original QASPER QA."""
    current, _, _ = reader.read_package(reader_package)
    reader.verify_package_tokenizer(current, cache)
    if (current["version"] not in (VERSION, reader.BUDGET_VERSION) or
            current["kind"] != "mixed-validation"):
        raise io.AuditError("end-to-end test needs the selected reader package")
    authority = reader.read_authorization(authorization, current["version"])
    if arm == "stock":
        if adapter is not None:
            raise ValueError("stock system cannot load an adapter")
        writer_version = notes.STOCK_VERSION
    elif arm == "adapted" and adapter is not None:
        reader.verify_adapter(adapter, "mixed", current)
        writer_version = notes.VERSION
    else:
        raise ValueError("end-to-end test needs stock or selected adapted system")
    test_manifest, inputs, indexed = read_notes(test_notes_package, writer_run,
        cache, writer_version=writer_version)
    if test_manifest["version"] == notes.BUDGET_PACKAGE_VERSION:
        writer_version = notes.BUDGET_ADAPTED_VERSION
    if (current["budget"] != test_manifest["notebook_limit"] or
            (current["version"] == reader.BUDGET_VERSION) !=
            (test_manifest["version"] == notes.BUDGET_PACKAGE_VERSION)):
        raise io.AuditError("reader and test notebook budgets differ")
    if any(x["split"] != "test" for x in inputs):
        raise io.AuditError("end-to-end test needs held-out papers")
    training_ids = {x["article_id"] for x in reader.read_package(reader_package)[1]}
    if training_ids & set(test_manifest["article_ids"]):
        raise io.AuditError("end-to-end test overlaps reader training")
    references = {x["article_id"]:x for x in
                  io.read(Path(test_notes_package)/"review-references.json")}
    cases = original_cases(inputs, indexed, references)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    identity = dict(version=("qasper-end-to-end-budget-trained-v1"
                             if current["version"] == reader.BUDGET_VERSION
                             else "qasper-end-to-end-writer-reader-v1"), arm=arm,
        reader_package_sha256=current["manifest_sha256"],
        test_notes_manifest_sha256=test_manifest["manifest_sha256"],
        final_notes_sha256=io.sha(Path(writer_run)/"audited-final-notes.jsonl"),
        writer_version=writer_version,
        writer_adapter_sha256=io.read(Path(writer_run)/"run.json")["adapter_sha256"],
        reader_adapter_sha256=io.sha(adapter) if adapter is not None else None,
        authorization=authority, authorization_sha256=io.sha(authorization))
    io.save(output/"run.json", identity)
    started = time.monotonic()
    try:
        tok, model, runtime_evidence = reader._load_model(cache, trainable=False)
        io.save(output/"runtime.json", runtime_evidence)
        if adapter is not None:
            reader.attach_lora(model)
            reader.load_adapter(model, adapter)
        model.eval()
        scored = []
        with (output/"predictions.jsonl").open("x", encoding="utf-8") as trace:
            for case in cases:
                if time.monotonic()-started >= authority["max_gpu_seconds"]:
                    raise TimeoutError("end-to-end reader GPU ceiling reached")
                request = dict(event="request", article_id=case["article_id"],
                    question_id=case["question_id"], format=case["format"],
                    original_kind=case["original_kind"],
                    note_sha256=case["note_sha256"])
                trace.write(json.dumps(request, sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                result = reader._generate(model, tok, current["template"],
                    {"context":case["note"], "question":case["question"]})
                grade = q.grade(result["prediction"], case["aliases"])
                response = dict(**{k:v for k,v in request.items() if k!="event"},
                    event="response", **result, f1=grade["f1"],
                    exact_match=grade["exact_match"])
                trace.write(json.dumps(response, sort_keys=True)+"\n")
                trace.flush(); os.fsync(trace.fileno())
                scored.append(response)
        by_group = {}
        for fmt in ("prose", "json"):
            for kind in ("answerable", "unanswerable"):
                rows = [x for x in scored if x["format"] == fmt and
                        x["original_kind"] == kind]
                if not rows:
                    raise io.AuditError("end-to-end question group is empty")
                by_group[f"{fmt}/{kind}"] = dict(cases=len(rows),
                    f1=sum(x["f1"] for x in rows)/len(rows),
                    exact_match=sum(x["exact_match"] for x in rows)/len(rows),
                    abstained=sum(q.normalize_answer(x["prediction"]) == "unanswerable"
                                  for x in rows))
        report = dict(**identity, cases=len(scored), articles=len(inputs),
            by_group=by_group, input_tokens=sum(x["input_tokens"] for x in scored),
            output_tokens=sum(x["output_tokens"] for x in scored),
            generation_seconds=sum(x["generation_seconds"] for x in scored),
            stage_seconds=time.monotonic()-started)
        io.save(output/"report.json", report)
        return report
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error),
            stage_seconds=time.monotonic()-started))
        raise


def main(argv=None):
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    review = subs.add_parser("review-packet")
    for name in ("package", "writer_run", "training", "cache", "output"):
        review.add_argument(name)
    prep = subs.add_parser("prepare")
    for name in ("root", "package", "writer_run", "training", "cache", "labels",
                 "passage_package"):
        prep.add_argument(name)
    evaluate = subs.add_parser("external-test")
    for name in ("reader_package", "test_notes_package", "test_writer_run",
                 "development", "labels", "cache", "output", "authorization"):
        evaluate.add_argument(name)
    evaluate.add_argument("--arm", choices=("stock", "mixed"), required=True)
    evaluate.add_argument("--adapter")
    gate = subs.add_parser("external-gate")
    for name in ("reader_package", "gate_package", "cache", "output",
                 "authorization", "adapter"):
        gate.add_argument(name)
    end_to_end = subs.add_parser("end-to-end")
    for name in ("reader_package", "test_notes_package", "writer_run", "cache",
                 "output", "authorization"):
        end_to_end.add_argument(name)
    end_to_end.add_argument("--arm", choices=("stock", "adapted"), required=True)
    end_to_end.add_argument("--adapter")
    args = parser.parse_args(argv)
    if args.command == "review-packet":
        result = review_packet(args.package, args.writer_run, args.training,
                               args.cache, args.output)
    elif args.command == "prepare":
        result = prepare_reader(args.root, args.package, args.writer_run,
            args.training, args.cache, args.labels, args.passage_package)
    elif args.command == "external-test":
        result = external_test(args.reader_package, args.test_notes_package,
            args.test_writer_run, args.development, args.labels, args.cache,
            args.output, args.authorization, arm=args.arm, adapter=args.adapter)
    elif args.command == "external-gate":
        result = external_gate(args.reader_package, args.gate_package, args.cache,
            args.output, args.authorization, args.adapter)
    else:
        result = end_to_end_test(args.reader_package, args.test_notes_package,
            args.writer_run, args.cache, args.output, args.authorization,
            arm=args.arm, adapter=args.adapter)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
