"""Fresh, question-blind v4 notebook chains for the QASPER reader gate.

Preparation selects original QASPER development papers offline. The writer run
receives only source chunks; questions and evidence stay in a separate review
file until the full chains are complete.
"""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re
import time

from . import checked_paper_memory as checked
from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample
from . import qasper_reader_finetune as reader
from .components import MemoryContext
from .transformers_model import TransformersConfig, TransformersModel

VERSION = "qasper-fresh-gate-notebooks-v1"
ARTICLE_COUNT = 20
SOURCE_LIMIT = reader.BUDGET
NOTE_LIMIT = reader.BUDGET
WRITER_CAP = 10240
CONTEXT_LIMIT = 65536


def select(development, count, benchmark, prior_ids):
    """Freeze short, eligible fresh papers before any writer predictions."""
    choices = []
    for article_id, article in sorted(development.items()):
        source, paragraphs = sample.render_article(article)
        if sample.overlap(article_id, article, paragraphs, benchmark,
                          sample.EXCLUDED | prior_ids):
            continue
        chunks = paper.chunk_text(source, SOURCE_LIMIT, count)
        eligible, _ = sample.eligible_questions(article, source, paragraphs, count, chunks)
        if not eligible:
            continue
        # The gate tests evidence discrimination. A bounded paper length keeps
        # the local writer run feasible without changing the v4 chunk budget.
        if 2 <= len(chunks) <= 4:
            item = eligible[0]
            evidence = paragraphs[item["evidence"]["paragraph_index"]]["text"]
            choices.append((article_id, source, chunks, item, evidence))
    if len(choices) < ARTICLE_COUNT:
        raise io.AuditError("fewer than 20 fresh, eligible 2-4 chunk papers")
    return choices[:ARTICLE_COUNT]


def prepare(root, development_path, tokenizer_path):
    root = Path(root)
    if io.sha(development_path) != reader.DEV_SHA:
        raise io.AuditError("original QASPER development bytes differ")
    development = io.read(development_path)
    prior_ids, prior_files = sample.prior_development(sample.history_paths())
    release_path = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
    benchmark, _ = q.load_release(release_path)
    benchmark = [dict(row, normalized_context=sample.normalized(row["context"]))
                 for row in benchmark]
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    selected = select(development, count, benchmark, prior_ids)
    inputs, references = [], []
    for article_id, source, chunks, item, evidence in selected:
        if "".join(chunks) != source or any(count(chunk) > SOURCE_LIMIT for chunk in chunks):
            raise io.AuditError("source chunking differs")
        inputs.append(dict(article_id=article_id, source_sha256=q.text_sha(source),
                           source_tokens=count(source), chunks=chunks))
        references.append(dict(article_id=article_id, source_sha256=q.text_sha(source),
                               question_id=item["id"], question=item["input"],
                               answers=item["answers"], evidence=evidence,
                               evidence_position=item["evidence"]))
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/"writer-inputs.json", inputs)
    io.save(root/"review-references.json", references)
    manifest = dict(version=VERSION, model_id=runtime.MODEL_ID,
                    revision=runtime.REVISION, writer=checked.AUTO_PROMPT_VERSION,
                    question_blind=True, source_chunk_limit=SOURCE_LIMIT,
                    notebook_limit=NOTE_LIMIT, writer_cap=WRITER_CAP,
                    context_limit=CONTEXT_LIMIT, selection="first-20-sorted-eligible-2-to-4-chunks-v1",
                    article_ids=[row["article_id"] for row in inputs],
                    input_sha256=io.sha(root/"writer-inputs.json"),
                    reference_sha256=io.sha(root/"review-references.json"),
                    source_sha256=io.sha(development_path),
                    release_sha256=io.sha(release_path),
                    prior_inventory=prior_files,
                    tokenizer_sha256=io.sha(Path(tokenizer_path)/"tokenizer.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(root/"manifest.json", manifest)
    return dict(root=str(root), articles=len(inputs), chunks=sum(len(x["chunks"]) for x in inputs),
                manifest_sha256=manifest["manifest_sha256"])


def audit_input(root, tokenizer):
    root = Path(root)
    manifest = io.read(root/"manifest.json")
    identity = manifest.pop("manifest_sha256")
    if (manifest.get("version") != VERSION or io.digest(manifest) != identity or
            manifest["writer"] != checked.AUTO_PROMPT_VERSION or
            io.sha(root/"writer-inputs.json") != manifest["input_sha256"] or
            io.sha(root/"review-references.json") != manifest["reference_sha256"] or
            io.sha(Path(tokenizer)/"tokenizer.json") != manifest["tokenizer_sha256"]):
        raise io.AuditError("fresh gate writer package differs")
    inputs = io.read(root/"writer-inputs.json")
    if [row["article_id"] for row in inputs] != manifest["article_ids"]:
        raise io.AuditError("fresh gate writer paper IDs differ")
    manifest["manifest_sha256"] = identity
    return manifest, inputs


def run(package, cache, output, authorization):
    """Run complete v4 chains with one durable unit per writer update."""
    authority = io.read(authorization)
    if (set(authority) != {"scope", "instruction", "max_gpu_seconds"} or
            authority["scope"] != VERSION or
            not isinstance(authority["instruction"], str) or not authority["instruction"].strip() or
            type(authority["max_gpu_seconds"]) is not int or authority["max_gpu_seconds"] < 1):
        raise io.AuditError("separate GPU authorization for fresh gate writers required")
    manifest, inputs = audit_input(package, cache)
    preflight = reader.local_preflight(cache)
    if not preflight["enough_free_memory_for_fit_check"]:
        raise RuntimeError("local GPU has less than 14 GiB free")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/"units").mkdir()
    io.save(output/"run.json", dict(version=VERSION, package_sha256=manifest["manifest_sha256"],
                                    authorization_sha256=io.sha(authorization), authorization=authority,
                                    preflight=preflight))
    started = time.monotonic()
    completed = []
    try:
        model = TransformersModel(TransformersConfig(revision=runtime.REVISION,
            context_limit=CONTEXT_LIMIT, memory_max_new_tokens=WRITER_CAP,
            reader_max_new_tokens=reader.READER_CAP))
        io.save(output/"runtime.json", model.metadata)
        for item in inputs:
            article_id = item["article_id"]
            if (not item["chunks"] or
                    q.text_sha("".join(item["chunks"])) != item["source_sha256"]):
                raise io.AuditError("writer input chunk hashes differ")
            for fmt in ("prose", "json"):
                writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
                previous = writer.empty()
                for index, chunk in enumerate(item["chunks"]):
                    if time.monotonic() - started >= authority["max_gpu_seconds"]:
                        raise TimeoutError("fresh gate writer GPU ceiling reached before next update")
                    unit_id = f"{article_id}-{fmt}-{index:03d}"
                    unit = io.Unit(output/"units"/unit_id, model,
                                   started+authority["max_gpu_seconds"], time.monotonic)
                    unit.context = dict(step=index, article_id=article_id, format=fmt,
                                        source_chunk_sha256=q.text_sha(chunk))
                    try:
                        step_started = time.perf_counter()
                        result = writer.update(previous, chunk, MemoryContext(NOTE_LIMIT), unit.logged)
                        io._write_line(unit.files["writes.jsonl"], dict(previous_state=previous,
                            state=result.memory, update_events=list(result.events)))
                        summary = dict(article_id=article_id, format=fmt, chunk_index=index,
                            source_sha256=item["source_sha256"], chunk_sha256=q.text_sha(chunk),
                            previous_sha256=q.text_sha(previous), state=result.memory,
                            state_sha256=q.text_sha(result.memory),
                            stored_tokens=model.count_tokens(result.memory),
                            update_events=list(result.events),
                            input_tokens=unit.logged.input_tokens,
                            output_tokens=unit.logged.output_tokens,
                            generation_seconds=unit.logged.elapsed_seconds,
                            end_to_end_seconds=time.perf_counter()-step_started,
                            usage_complete=unit.logged.usage_complete,
                            model=model.metadata, writer=writer.metadata)
                        unit.complete(summary, lambda: None)
                    finally:
                        unit.close()
                    previous = result.memory
                    completed.append(unit_id)
        io.save(output/"report.json", dict(version=VERSION, complete=True,
            completed_units=completed, writer_updates=len(completed),
            stage_seconds=time.monotonic()-started))
        return dict(complete=True, writer_updates=len(completed), stage_seconds=time.monotonic()-started)
    except BaseException as error:
        io.save(output/"error.json", dict(type=type(error).__name__, message=str(error),
            completed_units=completed, stage_seconds=time.monotonic()-started))
        raise


def review_packet(package, cache, writer_run, output):
    """Audit every complete chain before exposing final notes for evidence review."""
    manifest, inputs = audit_input(package, cache)
    run = Path(writer_run)
    report = io.read(run/"report.json")
    if not report.get("complete") or report.get("version") != VERSION:
        raise io.AuditError("fresh gate writer run is incomplete")
    identity = io.read(run/"run.json")
    if identity["package_sha256"] != manifest["manifest_sha256"]:
        raise io.AuditError("fresh gate writer run points to another package")
    references = {row["article_id"]: row for row in io.read(Path(package)/"review-references.json")}
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    packet, seen_units = [], []
    for item in inputs:
        source = "".join(item["chunks"])
        if q.text_sha(source) != item["source_sha256"] or count(source) != item["source_tokens"]:
            raise io.AuditError("writer input source differs")
        reference = references[item["article_id"]]
        if reference["source_sha256"] != item["source_sha256"] or reference["evidence"] not in source:
            raise io.AuditError("fresh gate review evidence differs from paper")
        for fmt in ("prose", "json"):
            writer = paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION)
            previous, chain = writer.empty(), []
            for index, chunk in enumerate(item["chunks"]):
                unit_id = f"{item['article_id']}-{fmt}-{index:03d}"
                unit = run/"units"/unit_id
                io.verify_completion(unit)
                step = io.read(unit/"summary.json")
                if (step["article_id"] != item["article_id"] or step["format"] != fmt or
                        step["chunk_index"] != index or step["source_sha256"] != item["source_sha256"] or
                        step["chunk_sha256"] != q.text_sha(chunk) or
                        step["previous_sha256"] != q.text_sha(previous) or
                        step["state_sha256"] != q.text_sha(step["state"]) or
                        step["stored_tokens"] != count(step["state"]) or
                        step["writer"]["prompt_version"] != checked.AUTO_PROMPT_VERSION or
                        not step["usage_complete"]):
                    raise io.AuditError(f"writer chain differs: {unit_id}")
                reader._checked_note(step["state"], fmt, count)
                events = io._jsonl(unit/"events.jsonl")
                requests = [event for event in events if event["event"] == "model_request"]
                responses = [event for event in events if event["event"] == "model_response"]
                expected_messages = [asdict(message) for message in
                                     writer._messages(previous, chunk, NOTE_LIMIT)]
                if (not requests or requests[0]["messages"] != expected_messages or
                        requests[0]["purpose"] != "memory" or
                        len(requests) != len(responses) or
                        sum(response["input_tokens"] for response in responses) != step["input_tokens"] or
                        sum(response["output_tokens"] for response in responses) != step["output_tokens"]):
                    raise io.AuditError(f"writer trace incomplete: {unit_id}")
                chain.append(dict(unit_id=unit_id, chunk_index=index,
                    previous_sha256=step["previous_sha256"], state_sha256=step["state_sha256"],
                    stored_tokens=step["stored_tokens"], update_events=step["update_events"],
                    state=step["state"]))
                previous = step["state"]
                seen_units.append(unit_id)
            packet.append(dict(article_id=item["article_id"], format=fmt,
                source_sha256=item["source_sha256"], question_id=reference["question_id"],
                question=reference["question"], paper_answers_for_review_only=reference["answers"],
                evidence_paragraph_for_review_only=reference["evidence"],
                chain=chain, final_notebook=previous,
                review_instruction="Compare the full chain and evidence. Make a matched sufficient/missing pair; missing must omit every equivalent answer fact."))
    if seen_units != report["completed_units"]:
        raise io.AuditError("writer report differs from audited complete chains")
    output = Path(output)
    with output.open("x", encoding="utf-8") as handle:
        for row in packet:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False)+"\n")
    return dict(output=str(output), cases=len(packet), chains=len(seen_units),
                sha256=io.sha(output))


def draft_pairs(packet_path, cache, output):
    """Make unreviewed minimal-pair suggestions; these cannot enter the gate."""
    tok = runtime.cached_tokenizer(cache)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    drafts = []
    for row in reader._lines(packet_path):
        aliases = row["paper_answers_for_review_only"]
        evidence = row["evidence_paragraph_for_review_only"]
        quote = next((alias.strip() for alias in aliases if alias.strip() in evidence), None)
        if quote is None:
            raise io.AuditError("review answer is absent from original evidence")
        answer_words = set(q.normalize_answer(re.sub(r"\bBIBREF\d+\b", "", quote)).split())
        if not answer_words:
            raise io.AuditError("review answer becomes empty after normalization")

        def mentions_answer(value):
            words = set(q.normalize_answer(str(value)).split())
            return answer_words <= words

        note = row["final_notebook"]
        if row["format"] == "prose":
            lines = note.splitlines()
            removed = [line for line in lines if mentions_answer(line)]
            missing = "\n".join(line for line in lines if not mentions_answer(line)).strip()
            sufficient = missing + "\n- Source evidence: " + evidence
        else:
            obj = json.loads(note)
            if not isinstance(obj, dict):
                raise io.AuditError("v4 JSON notebook is not an object")
            removed = []
            drop = object()

            def strip_leaf(value, path):
                if isinstance(value, dict):
                    return {key:clean for key, child in value.items()
                            if (clean := strip_leaf(child, path+[key])) is not drop}
                if isinstance(value, list):
                    return [clean for index, child in enumerate(value)
                            if (clean := strip_leaf(child, path+[index])) is not drop]
                if mentions_answer(value):
                    removed.append(path)
                    return drop
                return value

            missing_obj = strip_leaf(obj, [])
            sufficient_obj = {**missing_obj, "reviewed_source_evidence": evidence}
            missing = json.dumps(missing_obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            sufficient = json.dumps(sufficient_obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        within_budget = count(missing) <= NOTE_LIMIT and count(sufficient) <= NOTE_LIMIT
        drafts.append(dict(article_id=row["article_id"], question_id=row["question_id"],
            format=row["format"], source_sha256=row["source_sha256"],
            question_for_review_only=row["question"],
            answers_for_review_only=aliases, source_evidence_for_review_only=evidence,
            original_notebook_for_review_only=note, removed_sections_for_review_only=removed,
            sufficient=sufficient, missing=missing, evidence_quote=quote,
            within_budget=within_budget, review_status="unreviewed"))
    with Path(output).open("x", encoding="utf-8") as handle:
        for draft in drafts:
            handle.write(json.dumps(draft, sort_keys=True, ensure_ascii=False)+"\n")
    return dict(output=str(output), drafts=len(drafts),
                within_budget=sum(x["within_budget"] for x in drafts), sha256=io.sha(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    for name in ("root", "development", "tokenizer"):
        prep.add_argument(name, type=Path)
    execute = sub.add_parser("run")
    for name in ("package", "cache", "output"):
        execute.add_argument(name, type=Path)
    execute.add_argument("--authorization", type=Path, required=True)
    review = sub.add_parser("review-packet")
    for name in ("package", "cache", "writer_run", "output"):
        review.add_argument(name, type=Path)
    draft = sub.add_parser("draft-pairs")
    for name in ("packet", "cache", "output"):
        draft.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.root, args.development, args.tokenizer)
    elif args.command == "run":
        result = run(args.package, args.cache, args.output, args.authorization)
    elif args.command == "review-packet":
        result = review_packet(args.package, args.cache, args.writer_run, args.output)
    else:
        result = draft_pairs(args.packet, args.cache, args.output)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
