"""Paired one-question-revealed QASPER study. Review material stays outside the inference packet."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
from statistics import mean
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_question_aware as aware
from game_memory.qasper_pilot_report import paired_bootstrap
from scripts import analyze_writer_retention as retention
from scripts import qasper_writer_reliability as study


PROTOCOL = dict(
    seed=20261203,
    allocation="Sort papers and both original question IDs, then draw one of the two uniformly per paper with Python Random. Use that same question at each write and repair in both formats.",
    baseline="Archived checked v4 writer, same input paper, chunks, budget, stock Qwen reader, tokenizer, hardware and decoding. All 40 studied training papers, two original questions per paper.",
    evidence="Before viewing new reader predictions, rate all 320 final note/question pairs as sufficient, partial or insufficient for a source-supported answer. Use the original paper to check ambiguous annotations. Fully sufficient means the requested entity/relation and material qualifiers can be recovered. A paraphrase counts. A reference mention or unsupported guess alone does not. Record source insufficiency separately.",
    blind="Show the reviewer the question, references, source and four notebooks in masked order within each format. Hide the revealed question ID, the writer condition and model predictions. Notebook text itself can disclose the focus.",
    primary="For each paper average the prose and JSON official alias-max LongBench token F1. Compare aware minus blind for the revealed question. Also report the unrevealed question, and the paired revealed-minus-unrevealed difference of changes.",
    secondary="Final-note sufficiency, exact match, explicit abstentions, annotated-passage and recent-text controls, complete literal capture/loss histories, repairs, fallbacks and physical usage. Review semantic answer correctness after freezing the evidence judgments.",
    uncertainty="10,000 bootstrap draws of complete papers within original length groups, seed 0. Preserve both questions, notebook formats, and writer conditions. Development cohort only.",
)
FORMATS = ("prose", "json")
ARMS = ("blind", "aware")
LABELS = ("sufficient", "partial", "insufficient")


def assign_questions(work, labels):
    rng = random.Random(PROTOCOL["seed"])
    for article, group, _ in sorted(work, key=lambda row: row[0]):
        questions = sorted(group["questions"], key=lambda row: row["id"])
        if (len(questions) != 2 or len({r["input"] for r in questions}) != 2
                or {r["id"] for r in questions} != set(labels[article]["questions"])):
            raise io.AuditError("each paper must have two distinct paired questions")
        chosen = rng.choice(questions)
        group["writer_question"] = chosen["input"]
        labels[article]["revealed_id"] = chosen["id"]


def mask(article, fmt):
    first = sha256(f"question-awareness-review-v1/{article}/{fmt}".encode()).digest()[0] % 2
    return {fmt+"-A": ARMS[first], fmt+"-B": ARMS[1-first]}


def check_plan(root):
    manifest = study.verify(root/"packet", io.read(root/"plan.json")["manifest_sha256"])
    if (manifest["writer"] != aware.VERSION or manifest["question_protocol"] != PROTOCOL
            or io.sha(__file__) != manifest["question_analysis_sha256"]
            or io.sha(root/"question_analysis.py") != manifest["question_analysis_sha256"]
            or io.sha(root/"labels.json") != manifest["labels_sha256"]):
        raise io.AuditError("question-aware plan, analysis or private labels changed")
    return manifest


def notes_for_review(root):
    """Verify writer records without reading any reader responses or revealing the assignment."""
    m = check_plan(root)
    labels = io.read(root/"labels.json")["rows"]
    pool = io.read(study.STUDY/"private-sample.json")["eligible_pool"]
    raw = root/"raw"
    receipt = io.read(raw/"collection-receipt.json")["files"]
    destination = root/"review/notes"
    destination.mkdir(parents=True, exist_ok=True)
    for index in range(m["shards"]):
        shard = f"{index:02d}"
        data = io.read(root/"packet"/f"shard-{shard}.json")
        file = raw/shard/"units.zip"
        if io.sha(file) != receipt[f"{shard}/units.zip"]:
            raise io.AuditError("writer archive differs from collection receipt")
        with zipfile.ZipFile(file) as archive:
            for article, group in data["contexts"].items():
                source = pool[article]
                questions = {r["id"]:dict(question=r["input"], references=r["answers"],
                    paragraph=source["context"][r["evidence"]["start"]:r["evidence"]["end"]])
                    for r in source["questions"]}
                revealed = labels[article]["revealed_id"]
                if group["writer_question"] != questions[revealed]["question"] or group["context"] != source["context"]:
                    raise io.AuditError("assigned question or paper differs from the reviewed inputs")
                notes = {}
                for fmt in FORMATS:
                    previous = "{}" if fmt == "json" else ""
                    for n in range(len(group["chunks"])):
                        directory = f"units/{article}-{fmt}-w{n:03d}/"
                        content = archive.read(directory+"summary.json")
                        completed = json.loads(archive.read(directory+"completion.json"))
                        if sha256(content).hexdigest() != completed["files"]["summary.json"]:
                            raise io.AuditError("writer state checksum differs")
                        state = json.loads(content)
                        job = state["job"]
                        if (job["kind"], job["format"], job["chunk_index"], state["predecessor_sha256"]) != (
                                "writer", fmt, n, q.text_sha(previous)):
                            raise io.AuditError("invalid writer chain in review materials")
                        previous = state["state"]
                    finals = dict(blind=labels[article]["formats"][fmt][-1]["state"], aware=previous)
                    notes.update({key:finals[arm] for key,arm in mask(article,fmt).items()})
                packet = dict(article=article, title=source["title"], questions=questions, notes=notes)
                out = destination/(article+".json")
                if out.exists():
                    if io.read(out) != packet:
                        raise io.AuditError("existing masked notes differ")
                else:
                    io.save(out,packet)
    if {p.stem for p in destination.glob("*.json")} != set(labels):
        raise io.AuditError("review does not cover all study papers")


def read_judgments(root, labels):
    directory = root/"review/support"
    if {p.stem for p in directory.glob("*.json")} != set(labels):
        raise io.AuditError("finish the masked evidence review before revealing predictions")
    result = {}
    for article, data in labels.items():
        notes = root/"review/notes"/(article+".json")
        row = io.read(directory/(article+".json"))
        qids = set(data["questions"])
        if (row["notes_sha256"] != io.sha(notes) or set(row["source"]) != qids
                or any(x not in LABELS for x in row["source"].values())
                or set(row["judgments"]) != set(io.read(notes)["notes"])):
            raise io.AuditError("incomplete source or notebook review")
        for tag, ratings in row["judgments"].items():
            if set(ratings) != qids or any(v["label"] not in LABELS or not v["basis"].strip() for v in ratings.values()):
                raise io.AuditError("invalid note evidence judgment")
            fmt = tag.split("-")[0]
            arm = mask(article,fmt)[tag]
            for qid, v in ratings.items():
                result[article,fmt,arm,qid] = (v["label"], row["source"][qid])
    return result


def paired_metrics(rows, strata):
    arms = defaultdict(list)
    paper = defaultdict(dict)
    for row in rows:
        arms[row["exposure"],row["arm"]].append(row)
    by_paper = defaultdict(list)
    for row in rows:
        by_paper[row["article"],row["exposure"],row["arm"]].append(row)
    for article in strata:
        for metric in ("f1","sufficient"):
            differences = {}
            for exposure in ("revealed","unrevealed"):
                groups = [by_paper[article,exposure,arm] for arm in ARMS]
                if any(len(g) != 2 or {r["format"] for r in g} != set(FORMATS) for g in groups):
                    raise io.AuditError("missing paired question/format")
                blind, aware_score = (100*mean(r[metric] for r in g) for g in groups)
                differences[exposure] = aware_score - blind
                paper[metric+"/"+exposure][article] = aware_score-blind
            paper[metric+"/interaction"][article] = differences["revealed"]-differences["unrevealed"]
            paper[metric+"/overall"][article] = mean(differences.values())
    intervals = paired_bootstrap(paper, strata, resamples=10000, seed=0)
    for key, interval in intervals.items():
        interval.update(estimate=mean(paper[key].values()),interpretation="Paired 40-paper development cohort.")
    summary = {}
    for (exposure,arm), group in arms.items():
        for fmt in ("both",*FORMATS):
            selected = [r for r in group if fmt=="both" or r["format"]==fmt]
            summary["/".join((exposure,arm,fmt))] = dict(n=len(selected), f1=100*mean(r["f1"] for r in selected),
                exact=sum(r["exact_match"] for r in selected), abstentions=sum(r["abstained"] for r in selected),
                evidence=Counter(r["support"] for r in selected), trajectories=Counter(r["trajectory"] for r in selected))
    return dict(summary=summary, paired=intervals)


def report(root):
    m = check_plan(root)
    labels = io.read(root/"labels.json")["rows"]
    judgments = read_judgments(root, labels)
    review = root/"review"
    seal = dict(files={p.name:io.sha(p) for p in sorted((review/"support").glob("*.json"))}, judgments=len(judgments))
    if (review/"sealed.json").exists():
        if io.read(review/"sealed.json") != seal:
            raise io.AuditError("previously sealed review changed")
    else:
        io.save(review/"sealed.json",seal)
    directory = root/"report"
    if not (directory/"metrics.json").exists():
        retention.report(root)
    details = io.read(directory/"observations.json")
    archived = io.read(study.READER/"report/predictions.json")
    rows = []
    for article, data in sorted(labels.items()):
        for qid, question in data["questions"].items():
            for fmt in FORMATS:
                for arm in ARMS:
                    internal = "v4" if arm=="blind" else "candidate"
                    prediction = details["predictions"][qid][internal+"/"+fmt]
                    support, source = judgments[article,fmt,arm,qid]
                    chain = data["formats"][fmt] if arm=="blind" else details["chains"][article][fmt]
                    flags = [s["aliases_present"][qid] for s in chain]
                    rows.append(dict(article=article, qid=qid, format=fmt, arm=arm,
                        exposure="revealed" if qid==data["revealed_id"] else "unrevealed",
                        support=support, source=source, sufficient=support=="sufficient",
                        abstained=q.normalize_answer(prediction["prediction"])=="unanswerable",
                        trajectory="final" if flags[-1] else ("lost" if any(flags) else "never"),
                        recent_f1=question["stock"]["recent_text"]["f1"],
                        passage_f1=archived[qid]["qwen/annotated_passage"]["f1"], **prediction))
    results = paired_metrics(rows, {a:labels[a]["stratum"] for a in sorted(labels)})
    results.update(review_sha256=io.sha(review/"sealed.json"),protocol=m["question_protocol"])
    io.save(directory/"question-results.json", results)
    io.save(directory/"question-observations.json", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("review", "report"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    (notes_for_review if args.action=="review" else report)(args.root)
