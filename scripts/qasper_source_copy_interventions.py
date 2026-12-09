"""Within-note reader interventions with matched source and distractor additions."""

from functools import lru_cache
from collections import defaultdict
import json
import sys

from game_memory import qasper_source_copy as writer
from scripts import qasper_grounded_review as review
from scripts.qasper_notebook_diagnosis import terms
from scripts.qasper_source_copy_experiment import AUTHORITY, ROOT, STAGES, io, q, run, study
from scripts.qasper_source_copy_review import save_equal


EDITS = ROOT / "qasper-sourcecopy-edits-r01"
ISOLATE = ROOT / "qasper-sourcecopy-isolate-r01"


def paired_append(note, evidence, distractor, count, limit=q.BUDGET):
    """Both variants lose exactly the same whole trailing lines if an addition needs space."""
    if max(count(evidence), count(distractor)) > limit:
        raise ValueError("A supplement alone exceeds the budget")
    old = note.splitlines()
    retained = len(old)
    while True:
        a = "\n".join([*old[:retained], evidence])
        b = "\n".join([*old[:retained], distractor])
        if max(count(a), count(b)) <= limit:
            return a, b, len(old) - retained
        retained -= 1


def distractor(row, evidence, paragraphs, note, count):
    target = count(evidence)
    cues = terms(row["question"] + " " + evidence + " " + " ".join(row["refs"]))
    candidates = []
    for paragraph in paragraphs:
        if paragraph["text"] in row["source_evidence"]:
            continue
        sentences = writer.statements(paragraph["text"])
        for first in range(len(sentences)):
            for length in range(1, min(6, len(sentences) - first) + 1):
                block = sentences[first : first + length]
                if any(s in row["source_evidence"] or s in note for s in block):
                    break
                fragment = "\n".join(block)
                size = count(fragment)
                if size > target + 40:
                    break
                if size < 8:
                    continue
                overlap = len(terms(fragment) & cues)
                candidates.append((abs(size - target) + 3 * overlap, overlap, abs(size - target), fragment))
    if not candidates:
        raise io.AuditError("No same-paper distractor")
    return min(candidates)[-1]


def edits():
    native = run.sample.load_training(run.TRAINING)
    count = lru_cache(maxsize=30000)(study.token_counter())
    sources = io.read(ROOT / "source-review.json")["rows"]
    witnesses = io.read(ROOT / "source-witnesses.json")["rows"]
    final = {
        job["context_key"]: row["state"] for job, row in review.completed(STAGES["copy"], only_writers=True)
    }
    items, cases = [], {}
    for qid, witness in witnesses.items():
        row = sources[qid]
        pid = row["paper"]
        paper, paragraphs = run.sample.render_article(native[pid])
        if not all(s in paper for s in witness["sentences"]):
            raise io.AuditError("Witness is not original source text")
        good = "\n".join(witness["sentences"])
        sham = distractor(row, good, paragraphs, final[pid], count)
        a, b, removed = paired_append(final[pid], good, sham, count)
        for arm, text in (("evidence", a), ("sham", b)):
            items.append(
                dict(
                    id=qid,
                    unit_id=f"{arm}-{qid}",
                    paper=pid,
                    arm=arm,
                    question=row["question"],
                    context=text,
                )
            )
        cases[qid] = dict(
            tag=row["tag"],
            paper=pid,
            evidence=good,
            sham=sham,
            evidence_tokens=count(good),
            sham_tokens=count(sham),
            original_note_sha256=q.text_sha(final[pid]),
            removed_lines=removed,
        )
    run.prepare_fixed(
        EDITS,
        items,
        stage="source_copy_matched_interventions_v1",
        shards=4,
        authority=AUTHORITY,
        preparation=__file__,
        protocol=dict(
            witnesses_sha256=io.sha(ROOT / "source-witnesses.json"),
            role="Matched source and same-paper additions, identical retained prefix and insertion position. Enroll by available source witness before observing outcomes.",
        ),
    )
    io.save(EDITS / "cases.json", cases)


def isolate():
    """A reviewer marks sufficient lines from the original notebook with zero-based line numbers."""
    cases = io.read(ROOT / "isolation-lines.json")["rows"]
    sources = io.read(ROOT / "source-review.json")["rows"]
    notes = io.read(ROOT / "chains.json")
    mask = io.read(ROOT / "trajectory-key.json")
    grades = io.read(ROOT / "final-evidence.json")["grades"]
    eligible = {
        k
        for k, s in sources.items()
        if s["source_status"] == "answerable"
        and grades[s["tag"]]["ABC"[mask[s["paper"]].index("copy")]][-1] == "S"
    }
    if set(cases) != eligible:
        raise io.AuditError("Isolation cases differ from the sealed sufficient-note cohort")
    items = []
    for qid, ids in cases.items():
        row = sources[qid]
        pid = row["paper"]
        note = notes[pid]["copy"][-1]["text"]
        if sorted(set(ids)) != ids or not ids or ids[0] < 0 or ids[-1] >= len(note.splitlines()):
            raise io.AuditError("Invalid selection of original lines")
        context = "\n".join(note.splitlines()[i] for i in ids)
        items.append(
            dict(
                id=qid,
                unit_id="isolate-" + qid,
                arm="isolate",
                paper=pid,
                question=row["question"],
                context=context,
            )
        )
    run.prepare_fixed(
        ISOLATE,
        items,
        stage="source_copy_isolate_verified_existing_lines_v1",
        shards=3,
        authority=AUTHORITY,
        preparation=__file__,
        protocol=dict(
            evidence_sha256=io.sha(ROOT / "final-evidence.json"),
            lines_sha256=io.sha(ROOT / "isolation-lines.json"),
            role="Fixed reader using only source-backed lines already present in its final notebook.",
        ),
    )


def mask_followup():
    from scripts.qasper_deterministic_grades import answer_override

    sources = io.read(ROOT / "source-review.json")["rows"]
    prior = io.read(ROOT / "observations.json")
    prior_grades = {(r["qid"], r["prediction"]): r["grade"] for r in prior}
    answers = defaultdict(dict)
    for root in (EDITS, ISOLATE):
        for job, result in review.completed(root):
            arm = job["unit_id"].split("-")[0]
            answers[job["id"]][arm] = result["answer"]
    masked, keys, fixed = {}, {}, {}
    for qid, values in answers.items():
        tag = sources[qid]["tag"]
        ordered = review.order("fresh-copy-edits-answer-review-v1/" + qid, list(set(values.values())))
        keys[tag] = [[k for k, v in values.items() if v == s] for s in ordered]
        masked[tag] = ordered
        fixed[tag] = []
        for s in ordered:
            literal, _ = answer_override(s, sources[qid])
            grade = prior_grades.get((qid, s), literal)
            fixed[tag].append(grade)
    save_equal(ROOT / "followup-masked.json", masked)
    save_equal(ROOT / "followup-answer-key.json", keys)
    save_equal(ROOT / "followup-fixed-grades.json", fixed)


def report_followup():
    from scripts.analyze_qasper_source_copy import compare
    from scripts.qasper_source_copy_experiment import SELECTION
    from scripts.analyze_qasper_replication import rescore_upstream

    sources = io.read(ROOT / "source-review.json")["rows"]
    by_tag = {v["tag"]: k for k, v in sources.items()}
    strata = {p: v["stratum"] for p, v in io.read(SELECTION)["papers"].items()}
    pred = io.read(ROOT / "followup-masked.json")
    keys = io.read(ROOT / "followup-answer-key.json")
    fixed = io.read(ROOT / "followup-fixed-grades.json")
    manual = io.read(ROOT / "followup-other-grades.json")
    original = {r["qid"]: r for r in io.read(ROOT / "observations.json") if r["arm"] == "copy"}
    rows, matched = [], []
    for tag, texts in pred.items():
        qid = by_tag[tag]
        base = original[qid]
        grades = iter(manual.get(tag, ""))
        for text, arms, known in zip(texts, keys[tag], fixed[tag], strict=True):
            grade = known or next(grades)
            if grade not in "CPWA":
                raise io.AuditError("Unknown answer grade")
            for arm in arms:
                r = dict(
                    paper=base["paper"],
                    qid=qid,
                    tag=tag,
                    arm=arm,
                    prediction=text,
                    grade=grade,
                    f1=q.grade(text, sources[qid]["native_refs"])["f1"],
                    correct=grade == "C",
                    original_sufficient=base["final"],
                    original_correct=base["correct"],
                )
                rows.append(r)
                if arm == "isolate":
                    matched.extend([r, {**base, "arm": "full"}])
        if list(grades):
            raise io.AuditError("Unused blinded follow-up grade")
    experiments = {
        "all_additions": rows,
        "incomplete_additions": [r for r in rows if not r["original_sufficient"]],
        "sufficient_additions": [r for r in rows if r["original_sufficient"]],
        "incomplete_misses": [
            r for r in rows if not r["original_sufficient"] and not r["original_correct"]
        ],
        "isolated_existing_lines": matched,
    }
    summary = {}
    for name, group in experiments.items():
        arms = ("isolate", "full") if name == "isolated_existing_lines" else ("evidence", "sham")
        chosen = [r for r in group if r["arm"] in arms]
        if not chosen:
            continue
        ids = {r["qid"] for r in chosen}
        pairs = {qid: {r["arm"]: r["correct"] for r in chosen if r["qid"] == qid} for qid in ids}
        summary[name] = dict(
            n=len(ids),
            correct={a: sum(p[a] for p in pairs.values()) for a in arms},
            first_only=sum(p[arms[0]] and not p[arms[1]] for p in pairs.values()),
            second_only=sum(p[arms[1]] and not p[arms[0]] for p in pairs.values()),
            f1=compare(chosen, "f1", strata, arms),
            accuracy=compare(chosen, "correct", strata, arms),
        )
    official = defaultdict(dict)
    for r in rows:
        official[r["qid"]][r["arm"]] = r
    summary["upstream_f1_replay"] = rescore_upstream(
        official, {k: {"answers": v["native_refs"]} for k, v in sources.items()}
    )
    save_equal(ROOT / "followup-observations.json", rows)
    save_equal(ROOT / "followup-metrics.json", summary)


if __name__ == "__main__":
    {"edits": edits, "isolate": isolate, "mask": mask_followup, "report": report_followup}[sys.argv[1]]()
