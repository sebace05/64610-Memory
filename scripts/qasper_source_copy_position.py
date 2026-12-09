"""Reader-position diagnostic on frozen notebooks. Every variant preserves every stored line."""

from collections import Counter, defaultdict
from functools import lru_cache
import sys

from game_memory import longbench_qasper as q
from scripts.analyze_qasper_replication import rescore_upstream
from scripts.analyze_qasper_source_copy import compare
from scripts.qasper_deterministic_grades import answer_override
from scripts.qasper_notebook_diagnosis import terms
from scripts.qasper_source_copy_review import ROOT, SELECTION, AUTHORITY, io, review, run, save_equal, study


STAGE = ROOT / "qasper-sourcecopy-position-r01"


def move_to_end(note, indices):
    lines = note.splitlines()
    move = set(indices)
    if move - set(range(len(lines))):
        raise ValueError("Unknown notebook line")
    return "\n".join(
        [s for i, s in enumerate(lines) if i not in move] + [s for i, s in enumerate(lines) if i in move]
    )


def prepare():
    sources = io.read(ROOT / "source-review.json")["rows"]
    isolation = io.read(ROOT / "isolation-lines.json")["rows"]
    notes = io.read(ROOT / "chains.json")
    count = lru_cache(maxsize=16000)(study.token_counter())
    cases, items = {}, []
    for qid, source in sources.items():
        note = notes[source["paper"]]["copy"][-1]["text"]
        lines, question = note.splitlines(), source["question"]
        lexical = set(review.ranked(note, "prose", question).splitlines())
        order = {"lexical": [i for i, s in enumerate(lines) if s in lexical]}
        if qid in isolation:
            target = isolation[qid]
            cues = terms(question + " " + " ".join(lines[i] for i in target))
            remaining = set(range(len(lines))) - set(target)
            sham = []
            for i in target:
                j = min(
                    remaining,
                    key=lambda j: (
                        abs(count(lines[j]) - count(lines[i])) + 3 * len(terms(lines[j]) & cues),
                        q.text_sha(qid + "/" + str(j)),
                    ),
                )
                sham.append(j)
                remaining.remove(j)
            order.update(oracle=target, sham=sorted(sham))
        variants = {a: move_to_end(note, ids) for a, ids in order.items()}
        overflow = {a for a, v in variants.items() if count(v) > q.BUDGET}
        # Keep the comparison paired if either matched move would exceed the limit.
        reverted = overflow | ({"oracle", "sham"} if {"oracle", "sham"} & overflow else set())
        cases[qid] = {}
        for arm, text in variants.items():
            if arm in reverted:
                text = note
            if Counter(text.splitlines()) != Counter(lines) or count(text) > q.BUDGET:
                raise io.AuditError("Lost or added notebook content")
            same = text == note
            cases[qid][arm] = dict(
                indices=order[arm],
                original_tokens=count(note),
                tokens=count(text),
                overflow=arm in overflow,
                reverted=arm in reverted,
                reused=same,
            )
            if not same:
                items.append(
                    dict(
                        id=qid,
                        unit_id=arm + "-" + qid,
                        context=text,
                        question=question,
                        arm=arm,
                        paper=source["paper"],
                    )
                )
    run.prepare_fixed(
        STAGE,
        items,
        stage="source_copy_reader_position_v1",
        shards=4,
        authority=AUTHORITY,
        preparation=__file__,
        protocol=dict(
            result_before_design=io.sha(ROOT / "followup-metrics.json"),
            isolation=io.sha(ROOT / "isolation-lines.json"),
            role="Exploratory follow-up. Full frozen copy note, fixed v2 reader. "
            "Move up to four lines using the existing question-only lexical selector on every question. "
            "On previously sufficient questions move the source-reviewed lines or equal-count disjoint lines "
            "matched for token length and low overlap. Retain source order within each block. Use the "
            "original note if over budget, jointly for the oracle/sham pair. Reuse identical base inputs.",
        ),
    )
    save_equal(STAGE / "cases.json", cases)


def mask():
    cases = io.read(STAGE / "cases.json")
    sources = io.read(ROOT / "source-review.json")["rows"]
    prior = io.read(ROOT / "observations.json") + io.read(ROOT / "followup-observations.json")
    base = {r["qid"]: r for r in prior if r["arm"] == "copy"}
    known = {(r["qid"], r["prediction"]): r["grade"] for r in prior}
    predictions = {
        k: {a: base[k]["prediction"] for a, x in arms.items() if x["reused"]} for k, arms in cases.items()
    }
    for j, r in review.completed(STAGE):
        arm = j["unit_id"].split("-")[0]
        predictions[j["id"]][arm] = r["answer"]
    masked, grades, key = {}, {}, {}
    for k, arms in predictions.items():
        if set(arms) != set(cases[k]):
            raise io.AuditError("Missing reordered answer")
        tag = sources[k]["tag"]
        values = review.order("position-blind/" + k, set(arms.values()))
        masked[tag] = values
        grades[tag] = [known.get((k, v), answer_override(v, sources[k])[0]) for v in values]
        key[tag] = [[a for a, s in arms.items() if v == s] for v in values]
    for name, data in (("masked", masked), ("fixed", grades), ("key", key)):
        save_equal(STAGE / (name + ".json"), data)


def report():
    sources = io.read(ROOT / "source-review.json")["rows"]
    base = {r["qid"]: r for r in io.read(ROOT / "observations.json") if r["arm"] == "copy"}
    strata = {p: v["stratum"] for p, v in io.read(SELECTION)["papers"].items()}
    text, fixed, key, manual = [
        io.read(STAGE / (n + ".json")) for n in ("masked", "fixed", "key", "manual")
    ]
    rows = []
    for k, s in sources.items():
        tag = s["tag"]
        known = fixed[tag]
        unknown = manual.get(tag, "")
        if len(unknown) != known.count(None) or set(unknown) - set("CPWA"):
            raise io.AuditError("Missing position grades for " + tag)
        new = iter(unknown)
        for val, g, arms in zip(text[tag], known, key[tag], strict=True):
            grade = g or next(new)
            for a in arms:
                available = s["source_status"] == "answerable"
                correct = grade == ("C" if available else "A")
                rows.append(
                    dict(
                        paper=s["paper"],
                        qid=k,
                        tag=tag,
                        arm=a,
                        prediction=val,
                        grade=grade,
                        correct=correct,
                        grounded=correct and (not available or base[k]["final"]),
                        f1=q.grade(val, s["native_refs"])["f1"],
                    )
                )
    output = {}
    for name, arms in (
        ("lexical_all", ("lexical", "copy")),
        ("oracle_sufficient", ("oracle", "sham", "copy")),
    ):
        ids = {r["qid"] for r in rows if r["arm"] == arms[0]}
        group = [r for r in rows if r["arm"] in arms and r["qid"] in ids] + [base[k] for k in ids]
        matched = {a: {r["qid"]: r["correct"] for r in group if r["arm"] == a} for a in arms}
        x, y = arms[:2]
        output[name] = dict(
            n=len(ids),
            correct_counts={a: sum(c.values()) for a, c in matched.items()},
            first_only=sum(matched[x][k] and not matched[y][k] for k in ids),
            second_only=sum(matched[y][k] and not matched[x][k] for k in ids),
            **{f: compare(group, f, strata, arms) for f in ("grounded", "f1", "correct")}
        )
    pred = defaultdict(dict)
    for r in rows:
        pred[r["qid"]][r["arm"]] = r
    output["upstream_f1_replay"] = rescore_upstream(
        pred, {k: {"answers": v["native_refs"]} for k, v in sources.items()}
    )
    save_equal(STAGE / "observations.json", rows)
    save_equal(STAGE / "metrics.json", output)


if __name__ == "__main__":
    {"prepare": prepare, "mask": mask, "report": report}[sys.argv[1]]()
