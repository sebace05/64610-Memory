"""Freeze source-only paper chains for the matched writer data proposal."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(ROOT.parent/"qasper-1024-question-type-confirmation"))

from screen import NATIVE, RELEASE, exclusion_index
from scout import reconcile_protection
from game_memory import evaluation_io as io, longbench_qasper as q, model_runtime as runtime
from game_memory import paper_memory as paper, qasper_pilot_sample as sample

PRIOR = ROOT.parent/"qasper-1024-writer-pilot-v1"
CONFIRM = ROOT.parent/"qasper-1024-question-type-confirmation"/"packet/public.json"
HANDOFF = ROOT.parent/"qasper-1024-heldout-replication"/"handoff"
TOKENIZER = HANDOFF/"model-snapshot"/runtime.REVISION
TRAIN_COUNTS = {3: 10, 4: 30, 5: 10}
VALIDATION_COUNTS = {3: 2, 4: 2, 5: 2}
VERSION = "qasper-1024-matched-source-v2"


def rank(identity):
    return hashlib.sha256(f"{VERSION}/{identity}".encode()).hexdigest()


def add_excluded(ids, native, dev, excluded, held, titles, exact, bodies, anchors):
    for pid in ids:
        article = native.get(pid) or dev[pid]
        text, paragraphs = sample.render_article(article)
        excluded.add(pid)
        held.update(qst["question_id"] for qst in article["qas"])
        titles.add(sample.normalized(article["title"]))
        exact.add(q.text_sha(text))
        bodies.add(q.text_sha(sample.normalized(text)))
        anchors.update(a[:200] for p in paragraphs if len(a := sample.normalized(p["text"])) >= 200)


def eligible_papers():
    """Clean, unprotected whole-chain candidates in rank order, with the exclusion receipts."""
    native = sample.load_training(NATIVE)
    dev_path = NATIVE.with_name("qasper-dev-v0.3.json")
    dev = io.read(dev_path)
    excluded, held, titles, exact, bodies, anchors, files = exclusion_index(native, dev)
    earlier = PRIOR/"evaluation/public.json"
    paths = [earlier, CONFIRM, dev_path, NATIVE, RELEASE]
    for path in (earlier, CONFIRM):
        add_excluded(io.read(path)["papers"], native, dev, excluded, held, titles, exact, bodies, anchors)
    benchmark_rows, _ = q.load_release(RELEASE, real=True)
    benchmark = [dict(normalized_context=x) for x in {sample.normalized(r["context"]) for r in benchmark_rows}]
    tok = runtime.cached_tokenizer(TOKENIZER)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))

    provisional, skipped = {}, Counter()
    for pid, article in sorted(native.items(), key=lambda x: rank(x[0])):
        if pid in excluded:
            skipped["known_project_paper"] += 1
            continue
        qids = [r["question_id"] for r in article["qas"]]
        if not qids or len(qids) != len(set(qids)) or held.intersection(qids):
            skipped["overlapping_or_missing_question_ids"] += 1
            continue
        src, paragraphs = sample.render_article(article)
        size = count(src)
        if not 4096 < size <= 10240:
            skipped["outside_source_size"] += 1
            continue
        identity = q.text_sha(src)
        normalized = sample.normalized(src)
        title = sample.normalized(article["title"])
        source_anchors = {n[:200] for p in paragraphs if len(n := sample.normalized(p["text"])) >= 200}
        if (title in titles or identity in exact or q.text_sha(normalized) in bodies or
            source_anchors & anchors or sample.overlap(pid, article, paragraphs, benchmark, excluded)):
            skipped["possible_source_overlap"] += 1
            continue
        chunks = paper.chunk_text(src, q.CHUNK, count)
        if len(chunks) not in TRAIN_COUNTS:
            skipped["outside_chunk_strata"] += 1
            continue
        provisional[pid] = dict(title=article["title"], chunks=chunks, qids=qids,
            source_sha256=identity, source_tokens=size, normalized_source_sha256=q.text_sha(normalized),
            anchors=sorted(source_anchors))

    protection = reconcile_protection(provisional)
    print("Verified protected-set membership via source fingerprints. Selecting frozen cohorts.", flush=True)
    eligible = [p for p in provisional if p not in protection]
    return provisional, eligible, skipped, protection, files, paths, earlier


def freeze():
    provisional, eligible, skipped, protection, files, paths, earlier = eligible_papers()
    eligible_counts = Counter(len(provisional[p]["chunks"]) for p in eligible)
    print("Eligible by number of chunks:", dict(eligible_counts), flush=True)
    seen_titles, seen_bodies, seen_anchors, seen_qids = set(), set(), set(), set()
    chosen, groups = {}, Counter()
    for pid in eligible:
        entry = provisional[pid]
        n = len(entry["chunks"])
        split = "train" if groups["train", n] < TRAIN_COUNTS[n] else "validation"
        if split == "validation" and groups[split, n] >= VALIDATION_COUNTS[n]:
            continue
        source_title = sample.normalized(entry["title"])
        body = entry["normalized_source_sha256"]
        if (source_title in seen_titles or body in seen_bodies or set(entry["anchors"]) & seen_anchors
            or set(entry["qids"]) & seen_qids):
            skipped["duplicate_source_across_selected_papers"] += 1
            continue
        seen_titles.add(source_title)
        seen_bodies.add(body)
        seen_anchors.update(entry["anchors"])
        seen_qids.update(entry["qids"])
        chosen[pid] = {k: v for k, v in entry.items() if k != "anchors"} | {"split": split}
        groups[split, n] += 1
    expected = {("train", n): size for n, size in TRAIN_COUNTS.items()} | {
        ("validation", n): size for n, size in VALIDATION_COUNTS.items()}
    if groups != expected:
        raise io.AuditError(f"insufficient clean whole chains in a stratum: {dict(groups)}")
    cohort = dict(version=VERSION, base_revision=runtime.REVISION, chunk_limit=q.CHUNK,
        notebook_limit=1024, provisional_counts=dict(eligible_counts),
        exclusions=skipped + Counter(protection.values()), papers=chosen,
        disjoint_from_fixed_evaluation=sorted(io.read(earlier)["papers"]),
        source_receipts={str(p):io.sha(p) for p in dict.fromkeys([*files, *paths])})
    io.save(ROOT/"cohort.json", cohort)
    print("Frozen papers:", dict(groups), flush=True)


if __name__ == "__main__":
    freeze()
