"""Re-score explicit abstentions and unambiguous literal yes/no answers without invoking a judge."""
from collections import Counter
import re

from game_memory import evaluation_io as io
from scripts import analyze_qasper_all_questions as analysis
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_grounded_review as gr


def answer_override(answer, source_row):
    """Return the replacement grade and rule for responses covered by the deterministic checks."""
    value = answer.strip().casefold()
    if re.fullmatch(r"(?:answer\s*:\s*)?unanswerable[.!]?", value):
        return "A", "literal_abstention"
    if re.search(r"(?:[.!?]\s+|\n)(?:answer\s*:\s*|therefore, the answer is )?unanswerable\.?$", value):
        return "A", "concluding_abstention"
    if value.rstrip(".") in {"not specified", "not specified in the article", "not specified in the paper"}:
        return "A", "literal_abstention"

    refs = {s.strip().casefold() for s in source_row["refs"]}
    if (
        source_row["source_status"] == "answerable"
        and not source_row["qualification"]
        and refs in ({"yes"}, {"no"})
        and re.fullmatch(r"(?:yes|no)[.!]?", value)
    ):
        grade = "C" if value.rstrip(".!") in refs else "W"
        return grade, "unambiguous_binary"
    return None, None


def rescore(fresh_cohort):
    base = "fresh-report" if fresh_cohort else "report"
    evidence = io.read(fresh.FC / "evaluation-only.json") if fresh_cohort else gr.evidence_data()
    papers = evidence["papers"]
    source = gr.ROOT / base / "observations.json"
    rows = io.read(source)
    changes = []
    checked = Counter()
    for row in rows:
        question = papers[row["paper"]]["questions"][row["id"]]
        grade, rule = answer_override(row["prediction"], question)
        if grade is None:
            continue
        checked[rule] += 1
        if grade == row["grade"]:
            continue
        changes.append(dict(paper=row["paper"], qid=row["id"], arm=row["arm"],
                            old=row["grade"], new=grade, rule=rule))
        row["grade"] = grade
        row["abstain"] = grade == "A"
        unavailable = row["source"] in ("limited", "unanswerable")
        row["correct"] = row["abstain"] if unavailable else grade == "C"
        if row["support"] is not None:
            row["grounded"] = row["abstain"] if unavailable else grade == "C" and row["support"] == "S"
            row["unsupported_assertion"] = not row["abstain"] and (unavailable or row["support"] == "I")

    metrics = analysis.aggregate(rows, papers)
    metrics["audit"] = dict(
        version="qasper-semantic-literal-guards-v1", frozen_source=io.sha(source), checked=checked,
        changed=len(changes), changes=changes,
        role="Post hoc deterministic scoring sensitivity. Other answers and every evidence rating retain the frozen grader.",
    )
    out = gr.ROOT / (base + "-guarded")
    out.mkdir(exist_ok=True)
    for name, content in (("observations.json", rows), ("metrics.json", metrics)):
        path = out / name
        try:
            io.save(path, content)
        except FileExistsError:
            if io.read(path) != content:
                raise io.AuditError(f"Replayed scores disagree with {path}") from None
    print(base, checked, len(changes), metrics["paired"]["all-blind/grounded"]["estimate"])


if __name__ == "__main__":
    rescore(False)
    rescore(True)
