"""Prepare and verify the paper-disjoint reader SFT wiring batch."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

from game_memory import checked_paper_memory as checked
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import paper_memory as paper
from game_memory import qasper_reader_sft as sft
from scripts import qasper_all_questions as run
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_source_copy_experiment as copy_study
from scripts import qasper_writer_reliability as study


ROOT = Path("artifacts/qasper-reader-sft-v1")
WRITER = ROOT / "qasper-reader-sft-notebooks-r01"
SELECTION = ROOT / "selection.json"
SPLIT = ROOT / "split.json"
VERSION = "qasper-reader-sft-smoke-v1"
REVIEWS = Path("data/qasper-reader-sft-smoke-v1/reviews.json")
RESERVED = Path("artifacts/qasper-writer-reliability/reserved-scrolls-qasper-test.json")
SCROLLS = Path("artifacts/qasper-reader-comparison/provenance/scrolls-qasper-927b8751.zip")
BATCH = ROOT / "batch"


def freeze_papers():
    ROOT.mkdir(exist_ok=True)
    if not SELECTION.exists():
        # Preserve the original pre-review selection, including its selection timestamp.
        shutil.copyfile(REVIEWS.with_name("selection.json"), SELECTION)
    if io.sha(SELECTION) != io.sha(REVIEWS.with_name("selection.json")):
        raise io.AuditError("pre-review paper selection changed")
    selected = io.read(SELECTION)["papers"]
    groups = defaultdict(list)
    for pid, item in selected.items():
        groups[item["stratum"]].append(pid)
    split = {}
    for group in groups.values():
        if len(group) != 3:
            raise io.AuditError("expected three papers in each length stratum")
        for index, pid in enumerate(sorted(group, key=lambda p: q.text_sha(VERSION + "/split/" + p))):
            split[pid] = dict(split="validation" if index == 2 else "train", writer=index != 1)
    record = dict(version=VERSION, selection_sha256=io.sha(SELECTION), papers=split)
    if SPLIT.exists():
        if io.read(SPLIT) != record:
            raise io.AuditError("frozen split changed")
    else:
        io.save(SPLIT, record)
    return selected, split


def check_writer_packet(packet, manifest, expected, count):
    if (manifest["writer"] != checked.AUTO_PROMPT_VERSION or manifest["stage"] != VERSION
            or manifest["model"] != runtime.REVISION or manifest["reader"] != q.READER_VERSION):
        raise io.AuditError("unexpected notebook producer")
    remaining = dict(expected)
    for index in range(manifest["shards"]):
        shard = io.read(packet / f"shard-{index:02d}.json")
        if shard["questions"] or shard["settings"]["writer_prompt"] != checked.AUTO_PROMPT_VERSION:
            raise io.AuditError("question-conditioned or unexpected writer")
        for pid, context in shard["contexts"].items():
            if pid not in remaining:
                raise io.AuditError("duplicate or unexpected notebook paper")
            source = remaining.pop(pid)
            if (set(context) != {"context", "chunks", "source_tokens", "tails"} or context["tails"] != {}
                    or context["context"] != source or context["source_tokens"] != count(source)
                    or context["chunks"] != paper.chunk_text(source, q.CHUNK, count)):
                raise io.AuditError("writer input differs from the native question-blind paper")
        if any(job["kind"] != "writer" or job["format"] != "prose" for job in shard["jobs"]):
            raise io.AuditError("unexpected job in notebook provenance")
    if remaining:
        raise io.AuditError("selected writer papers missing")


def check_reserved_bodies(selection, reserved, archive):
    """Recover the SCROLLS body IDs from development members without opening the test member."""
    if io.sha(archive) != reserved["archive_sha256"]:
        raise io.AuditError("published SCROLLS archive changed")
    owners = {qid:pid for pid, item in selection.items() for qid in item["qids"]}
    recovered = {}
    bodies = defaultdict(set)
    with zipfile.ZipFile(archive) as z:
        for name in ("qasper/train.jsonl", "qasper/validation.jsonl"):
            with z.open(name) as stream:
                for line in stream:
                    item = json.loads(line)
                    qid = item["id"]
                    if qid in owners:
                        body = item["input"].split("\n\n", 1)[1]
                        key = q.text_sha(run.sample.normalized(body))
                        if qid in recovered or key in reserved["papers"]:
                            raise io.AuditError("duplicate question or reserved SCROLLS paper body")
                        recovered[qid] = key
                        bodies[owners[qid]].add(key)
    if (recovered.keys() != owners.keys() or any(len(keys) != 1 for keys in bodies.values())
            or len(set(recovered.values())) != len(selection)):
        raise io.AuditError("paper-level SCROLLS identities do not reconcile")


def checked_inputs():
    """Recheck eligibility against the historical cohorts and the protected IDs before export."""
    from scripts import qasper_grounded_review as gr
    selection, split = freeze_papers()
    _, native, _, pool = run.frozen_inputs()
    prior = set(pool) | set(run.sample.EXCLUDED) | set(io.read(fresh.F)["papers"]) | set(io.read(copy_study.SELECTION)["papers"])
    prior.update(io.read(study.STUDY / "private-sample.json")["overlap_checks"]["excluded_ids"])
    reserved = io.read(RESERVED)
    if len(reserved["papers"]) != 397:
        raise io.AuditError("reserved evaluation inventory changed")
    check_reserved_bodies(selection, reserved, SCROLLS)
    protected = {qid for qids in reserved["papers"].values() for qid in qids}
    protected.update(item["question_id"] for pid in prior if pid in native for item in native[pid]["qas"])
    released = q.load_release("data/longbench-qasper-memory-a10-v1/qasper.jsonl", real=True)[0]
    comparisons = [dict(normalized_context=run.sample.normalized(r["context"])) for r in released]
    comparisons.extend(dict(normalized_context=run.sample.normalized(run.sample.render_article(native[p])[0]))
                       for p in prior if p in native)
    count = study.token_counter()
    for pid, selected in selection.items():
        article = native[pid]
        source, paragraphs = run.sample.render_article(article)
        ids = [item["question_id"] for item in article["qas"]]
        if (q.text_sha(source) != selected["source_sha256"] or count(source) != selected["source_tokens"]
                or sorted(ids) != sorted(selected["qids"]) or protected.intersection(ids)
                or run.sample.overlap(pid, article, paragraphs, comparisons, prior)):
            raise io.AuditError("paper overlap or source identity mismatch: " + pid)
        comparisons.append(dict(normalized_context=run.sample.normalized(source)))
    notes = {}
    chains = {}
    manifest = study.verify(WRITER / "packet", io.read(WRITER / "plan.json")["manifest_sha256"])
    sources = {pid: run.sample.render_article(native[pid])[0] for pid, s in split.items() if s["writer"]}
    if io.read(WRITER / "labels.json") != {"split_sha256": io.sha(SPLIT)}:
        raise io.AuditError("writer inputs were prepared for a different split")
    check_writer_packet(WRITER / "packet", manifest, sources, count)
    for job, row in gr.completed(WRITER, only_writers=True):
        pid = job["context_key"]
        previous = notes.get(pid, "")
        steps = chains.setdefault(pid, [])
        if (job["format"] != "prose" or len(steps) != job["chunk_index"]
                or row["predecessor_sha256"] != q.text_sha(previous)
                or count(row["state"]) != row["stored_tokens"] or row["stored_tokens"] > q.BUDGET):
            raise io.AuditError("broken notebook chain")
        notes[pid] = row["state"]
        steps.append(q.text_sha(row["state"]))
    if set(notes) != {p for p in split if split[p]["writer"]}:
        raise io.AuditError("missing final notebooks")
    for pid, steps in chains.items():
        source = run.sample.render_article(native[pid])[0]
        if len(steps) != len(paper.chunk_text(source, q.CHUNK, count)):
            raise io.AuditError("truncated notebook chain")
    return native, split, notes, chains, protected


def candidate(pid, question, annotation, selector, native, split, notes, count):
    article = native[pid]
    source, paragraphs = run.sample.render_article(article)
    answers = question["answers"]
    if type(annotation) is not int or not 0 <= annotation < len(answers):
        raise io.AuditError("unknown annotation")
    answer = answers[annotation]["answer"]
    kind, parts = sft.native_answer(answer)
    cited = list(dict.fromkeys(t for t in answer["evidence"] if t.strip()))
    located = sorted((s for s in cited if s in source), key=source.index)
    if selector == "evidence":
        context = "\n\n".join(located)
    elif selector == "abstract":
        context = article["abstract"]
    elif selector == "notebook":
        context = notes[pid]
    elif selector == "recent":
        context = q.recent_tail(source, count)["text"]
    elif selector.startswith("paragraphs/"):
        indices = [int(i) for i in selector.removeprefix("paragraphs/").split(",")]
        if sorted(set(indices)) != indices or indices[0] < 0:
            raise io.AuditError("invalid source paragraph selection")
        context = "\n\n".join(paragraphs[i]["text"] for i in indices)
    else:
        raise io.AuditError("unknown context selector")
    return dict(paper=pid, question_id=question["question_id"], split=split[pid]["split"],
                source_sha256=q.text_sha(source), annotation=annotation, annotation_sha256=io.digest(answers),
                context_sha256=q.text_sha(context), context_kind=selector, question=question["question"],
                context=context, answer_type=kind, parts=parts, missing_citations=len(cited)-len(located),
                native_disagreement=any(sft.native_answer(a["answer"]) != (kind, parts) for a in answers))


def row_id(case):
    return f'{case["paper"]}/{case["question_id"]}/{case["annotation"]}/{case["context_kind"]}'


def assemble():
    from scripts.qasper_all_questions_accounting import audit
    if any(io.sha(study.TOKENIZER / k) != v for k, v in sft.TOKENIZER_HASHES.items()):
        raise io.AuditError("training tokenizer files changed")
    tokenizer = runtime.cached_tokenizer(study.TOKENIZER)
    template = q.reader_template(sft.TEMPLATE_FILE)
    native, split, notes, chains, protected = checked_inputs()
    writer_audit = audit(WRITER, tokenizer)
    if writer_audit["accepted_steps"] != sum(map(len, chains.values())):
        raise io.AuditError("audited writer output coverage differs")
    review_file = io.read(REVIEWS)
    if review_file["version"] != VERSION or review_file["split_sha256"] != io.sha(SPLIT):
        raise io.AuditError("review identity or split mismatch")
    rows, decisions, pairs = [], [], []
    seen = set()
    count = study.token_counter()
    for review in review_file["cases"]:
        pid = review["paper"]
        item = next(x for x in native[pid]["qas"] if x["question_id"] == review["question_id"])
        case = candidate(pid, item, review["annotation"], review["context_kind"], native, split, notes, count)
        ident = row_id(case)
        if ident in seen:
            raise io.AuditError("duplicate review")
        seen.add(ident)
        source = run.sample.render_article(native[pid])[0]
        target = sft.reviewed_target(case, review, source)
        pairs.append((case, review))
        decisions.append(dict(id=ident, verdict=review["verdict"], reason=review["reason"]))
        if target is None:
            continue
        row = {k: case[k] for k in ("paper", "question_id", "split", "source_sha256", "context_sha256",
                                     "annotation", "annotation_sha256", "context_kind", "question", "context", "answer_type")}
        row.update(id=ident, target=target)
        encoded = sft.encode(row, tokenizer, template)
        row.update({k: encoded[k] for k in ("prompt_tokens", "context_tokens", "target_tokens")})
        row["encoded_sha256"] = io.digest([encoded["input_ids"], encoded["labels"]])
        rows.append(row)
    sft.check_groups(rows, protected)
    sft.check_abstentions(pairs)
    rows.sort(key=lambda row: row["id"])
    for fold in ("train", "validation"):
        fold_rows = [r for r in rows if r["split"] == fold]
        if ({r["paper"] for r in fold_rows} != {p for p, s in split.items() if s["split"] == fold}
                or not any(r["context_kind"] == "notebook" for r in fold_rows)
                or not any(r["target"] == sft.ABSTAIN for r in fold_rows)):
            raise io.AuditError("wiring batch lacks paper, notebook or abstention coverage")
    if not any(r["split"] == "train" and r["context_tokens"] == q.BUDGET for r in rows):
        raise io.AuditError("full-budget training input missing")
    record = dict(decisions=decisions, verdicts=dict(Counter(d["verdict"] for d in decisions)),
                  split_rows=dict(Counter(r["split"] for r in rows)), chains=chains, writer_audit=writer_audit,
                  reserved_papers=397, review_sha256=io.sha(REVIEWS), selection_sha256=io.sha(SELECTION),
                  split_sha256=io.sha(SPLIT), reserved_sha256=io.sha(RESERVED), native_sha256=runtime.TRAIN_SHA,
                  model=runtime.MODEL_ID, revision=runtime.REVISION, reader=q.READER_VERSION,
                  tokenizer_files=sft.TOKENIZER_HASHES, chat_template_sha256=q.text_sha(tokenizer.chat_template),
                  reader_template_sha256=q.text_sha(template), version=VERSION)
    return rows, record, pairs


def export(verify, *, review_sheet=False):
    rows, record, pairs = assemble()
    payload = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
    record["rows_sha256"] = q.text_sha(payload)
    if verify:
        if BATCH.joinpath("rows.jsonl").read_bytes() != payload.encode() or io.read(BATCH / "manifest.json") != record:
            raise io.AuditError("regenerated batch differs from sealed export")
        if review_sheet:
            blind, key = [], []
            for case, review in sorted(pairs, key=lambda pair: q.text_sha(VERSION + "/audit/" + row_id(pair[0]))):
                alias = q.text_sha(VERSION + "/audit/" + row_id(case))[:16]
                blind.append(dict(id=alias, question=case["question"], context=case["context"],
                                  coverage=None, proposed_answer=None, supporting_quotes=[]))
                key.append(dict(id=alias, case_id=row_id(case), native_answer_parts=case["parts"],
                                final_context_sha256=case["context_sha256"], source_sha256=case["source_sha256"],
                                missing_citations=case["missing_citations"], review=review))
            directory = ROOT / "human-review"
            directory.mkdir(exist_ok=True)
            for name, items in (("blind.jsonl", blind), ("key.jsonl", key)):
                path = directory / name
                content = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in items)
                if path.exists():
                    if path.read_bytes() != content.encode():
                        raise io.AuditError("existing reviewer sheet differs; preserve it")
                else:
                    with path.open("xb") as file:
                        file.write(content.encode())
    else:
        if BATCH.exists():
            raise FileExistsError(BATCH)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            stage = Path(tmp) / "batch"
            stage.mkdir()
            (stage / "rows.jsonl").write_bytes(payload.encode())
            io.save(stage / "manifest.json", record)
            stage.rename(BATCH)
    print(json.dumps({k: record[k] for k in ("split_rows", "verdicts", "rows_sha256")}))
    return rows


def context_coverage(rows):
    """Expose target shortcuts that a clean provenance and tokenization check cannot detect."""
    result = {}
    for fold in ("train", "validation"):
        cells = defaultdict(Counter)
        by_question = defaultdict(set)
        for r in rows:
            if r["split"] == fold:
                kind = r["context_kind"].split("/")[0]
                label = "insufficient" if r["target"] == sft.ABSTAIN else "supported"
                cells[kind][label] += 1
                by_question[r["question_id"], kind].add(label)
        result[fold] = dict(counts={k:dict(v) for k,v in sorted(cells.items())},
                            single_label_context_kinds=sorted(k for k,v in cells.items() if len(v) == 1),
                            same_question_same_kind_with_both_labels=sum(len(v) == 2 for v in by_question.values()))
    return result


def prepare_notebooks():
    selected, split = freeze_papers()
    if WRITER.exists():
        raise FileExistsError(WRITER)
    native = run.sample.load_training(run.TRAINING)
    count = study.token_counter()
    block = io.read(study.STUDY / "block-03/inputs.json")
    authority = "Work on this first deliverable and verify the final output: bounded reader training data and smoke test."
    shards = run.new_shards(WRITER, VERSION, block, n=3, authority=authority)
    for shard in shards:
        shard["settings"]["writer_prompt"] = checked.AUTO_PROMPT_VERSION
    for pid in sorted(split, key=lambda p: -selected[p]["source_tokens"]):
        if not split[pid]["writer"]:
            continue
        source, _ = run.sample.render_article(native[pid])
        if q.text_sha(source) != selected[pid]["source_sha256"]:
            raise io.AuditError("selected source changed")
        chunks = paper.chunk_text(source, q.CHUNK, count)
        shard = min(shards, key=lambda s: len(s["jobs"]))
        shard["contexts"][pid] = dict(context=source, chunks=chunks, source_tokens=count(source), tails={})
        for index in range(len(chunks)):
            shard["jobs"].append(dict(kind="writer", unit_id=f"{pid}-w{index:03}", context_key=pid,
                                      format="prose", chunk_index=index))
    run.freeze(WRITER, shards, {"split_sha256": io.sha(SPLIT)},
               {"role": "Supply six question-blind v4 notebooks for the reader wiring check."},
               preparation=__file__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare-notebooks", "build", "verify", "review-sheet", "coverage"])
    args = parser.parse_args()
    if args.action == "prepare-notebooks":
        prepare_notebooks()
    elif args.action == "coverage":
        rows = export(verify=True)
        record = dict(rows_sha256=io.sha(BATCH/"rows.jsonl"), folds=context_coverage(rows))
        dest = ROOT / "context-coverage.json"
        if dest.is_file() and io.read(dest) != record:
            raise io.AuditError("existing coverage record differs")
        if not dest.exists():
            io.save(dest, record)
        print(json.dumps(record["folds"], sort_keys=True))
    else:
        export(args.action != "build", review_sheet=args.action == "review-sheet")
