"""Prepare question-blind inputs for one final-update writer branch per fresh pilot paper."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile
import zipfile

from game_memory import checked_paper_memory as checked
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import paper_memory
from game_memory import qasper_reader_sft as sft
from scripts import qasper_all_questions as run
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_reader_rows as reader_rows
from scripts import qasper_source_copy_experiment as copy_study
from scripts import qasper_writer_reliability as study


VERSION = "qasper-writer-preference-v1"
PREPARATION = Path("artifacts") / VERSION / "preparation"
PER_STRATUM = 8
RESERVED_SHA256 = "495d108e47d3cf8dc74ec726b6b429f8b4d5781aa20e25ecf62ca041535cf330"


def branch_inputs(native, selection, protected, count):
    writers, questions = {}, {}
    seen_bodies = set()
    seen_qids = set(protected)
    for pid, record in sorted(selection.items()):
        article = native[pid]
        source, _ = run.sample.render_article(article)
        body_id = q.text_sha(run.sample.normalized(source))
        ids = [row["question_id"] for row in article["qas"]]
        if (body_id in seen_bodies or seen_qids.intersection(ids)
                or len(set(ids)) != len(ids) or sorted(ids) != sorted(record["qids"])):
            raise io.AuditError(f"duplicate or mismatched paper/question identity for {pid}")
        length = count(source)
        stratum = next((f"{lo}-{hi}" for lo, hi, _ in run.sample.STRATA if lo <= length <= hi), None)
        if (stratum is None or record["stratum"] != stratum or length != record["source_tokens"]
                or q.text_sha(source) != record["source_sha256"]):
            raise io.AuditError(f"selected source or length stratum differs for {pid}")
        chunks = paper_memory.chunk_text(source, q.CHUNK, count)
        if len(chunks) < 2 or "".join(chunks) != source or any(not 0 < count(c) <= q.CHUNK for c in chunks):
            raise io.AuditError(f"invalid final branch or chunk coverage for {pid}")
        writers[pid] = dict(source_sha256=q.text_sha(source), stratum=stratum, source_tokens=length,
                            chunks=chunks, chunk_sha256=[q.text_sha(c) for c in chunks],
                            final_chunk_index=len(chunks) - 1)
        questions[pid] = record["qids"]
        seen_bodies.add(body_id)
        seen_qids.update(ids)
    return writers, questions


def prepare(destination=PREPARATION):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    previous_files = [fresh.F, copy_study.SELECTION, reader_rows.SELECTION]
    previous = {pid for path in previous_files for pid in io.read(path)["papers"]}
    reserved = io.read(reader_rows.RESERVED)
    if io.sha(reader_rows.RESERVED) != RESERVED_SHA256 or any(io.sha(study.TOKENIZER / name) != digest
            for name, digest in sft.TOKENIZER_HASHES.items()):
        raise io.AuditError("reserved paper inventory or tokenizer identity changed")
    native = run.sample.load_training(run.TRAINING)
    historical_pool = io.read(study.STUDY / "private-sample.json")
    prior_ids = (previous | set(historical_pool["eligible_pool"]) | set(run.sample.EXCLUDED)
                 | set(historical_pool["overlap_checks"]["excluded_ids"]))
    protected = {qid for group in reserved["papers"].values() for qid in group}
    protected.update(row["question_id"] for pid in prior_ids if pid in native for row in native[pid]["qas"])
    released = q.load_release("data/longbench-qasper-memory-a10-v1/qasper.jsonl", real=True)[0]
    protected.update(row["_id"] for row in released)
    # The existing SCROLLS body audit requires one development record for every native QID.
    # Check that eligibility condition before selection, using only public development members.
    if io.sha(reader_rows.SCROLLS) != reserved["archive_sha256"]:
        raise io.AuditError("SCROLLS archive identity changed")
    multiplicity = Counter()
    with zipfile.ZipFile(reader_rows.SCROLLS) as archive:
        for member in ("qasper/train.jsonl", "qasper/validation.jsonl"):
            with archive.open(member) as stream:
                multiplicity.update(json.loads(line)["id"] for line in stream)
    exclusions = {}
    for pid, article in native.items():
        ids = [row["question_id"] for row in article["qas"]]
        if pid in prior_ids:
            continue
        reasons = []
        if protected.intersection(ids):
            reasons.append("historical_or_reserved_question")
        if any(multiplicity[qid] != 1 for qid in ids):
            reasons.append("nonunique_or_missing_scrolls_development_identity")
        if reasons:
            exclusions[pid] = reasons
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "preparation"
        staging.mkdir()
        selection_file = Path(tmp) / "selection.json"
        fresh.select(selection_file, additional_papers=sorted(previous | exclusions.keys()), per_stratum=PER_STRATUM,
                     order_prefix=VERSION)
        selected = io.read(selection_file)["papers"]
        expected = {f"{lo}-{hi}": PER_STRATUM for lo, hi, _ in run.sample.STRATA}
        counts = Counter(row["stratum"] for row in selected.values())
        if counts != expected or selected.keys() & (prior_ids | exclusions.keys()):
            raise io.AuditError("pilot strata or historical cohort exclusion differs")
        reader_rows.check_reserved_bodies(selected, reserved, reader_rows.SCROLLS)
        writers, questions = branch_inputs(native, selected, protected, study.token_counter())
        io.save(staging / "writer-inputs.json", writers)
        io.save(staging / "private-questions.json", questions)
        total_prefix = sum(row["final_chunk_index"] for row in writers.values())
        total_questions = sum(map(len, questions.values()))
        manifest = dict(version=VERSION, model_revision=runtime.REVISION, writer=checked.AUTO_PROMPT_VERSION,
                        format="prose", reader=q.READER_VERSION, chunk_tokens=q.CHUNK, budget=q.BUDGET,
                        strata=dict(counts), native_training_sha256=runtime.TRAIN_SHA,
                        release_sha256=q.DATA_SHA, tokenizer_sha256=sft.TOKENIZER_HASHES,
                        order_prefix=VERSION, additional_identity_exclusions=exclusions,
                        selection_rule="Fixed hash order after prior-study, development identity, question ID, "
                                       "and normalized title/body-anchor exclusions; eight per length stratum.",
                        historical_inputs={str(p): io.sha(p) for p in [
                            *previous_files, reader_rows.RESERVED, study.STUDY / "private-sample.json",
                            Path("data/paper-memory-v1/papers.json")]},
                        counts=dict(papers=len(writers), questions=total_questions,
                                    prefix_updates=total_prefix, final_branch_points=len(writers),
                                    proposed_final_candidates=2*len(writers),
                                    proposed_reader_answers=2*total_questions),
                        files={name: io.sha(staging / name) for name in (
                            "writer-inputs.json", "private-questions.json")})
        io.save(staging / "manifest.json", manifest)
        staging.rename(destination)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", default=PREPARATION)
    args = parser.parse_args()
    print(prepare(args.destination)["counts"])
