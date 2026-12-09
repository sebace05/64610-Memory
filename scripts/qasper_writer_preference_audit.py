"""Compare historical source-copy and v4 paper scores against reviewed evidence."""

import argparse
from collections import Counter
import json
from math import isclose
from pathlib import Path
from statistics import mean

from game_memory import evaluation_io as io
from game_memory.longbench_qasper import grade


ROOT = Path("artifacts/qasper-source-copy-v1")
ARMS = ("copy", "v4")
MARGIN = 0.15


def direction(delta):
    return "higher" if delta > 0 else "lower" if delta < 0 else "equal"


def audit(root):
    evidence = io.read(root / "final-evidence.json")
    for name, digest in (("chains", "chains_sha256"), ("source-review", "source_sha256")):
        if io.sha(root / f"{name}.json") != evidence[digest]:
            raise io.AuditError(f"{name} differs from the reviewed snapshot")
    chains = io.read(root / "chains.json")
    sources = io.read(root / "source-review.json")["rows"]
    papers = io.read(root / "selection.json")["papers"]
    masks = io.read(root / "trajectory-key.json")
    expected = [(paper, qid) for paper, item in papers.items() for qid in item["qids"]]
    if (set(chains) != set(papers) or set(masks) != set(papers)
            or len(expected) != len(sources)
            or set(expected) != {(s["paper"], qid) for qid, s in sources.items()}):
        raise io.AuditError("Paper selection and reviewed question identities differ")
    for paper, by_arm in chains.items():
        if (sorted(masks[paper]) != ["copy", "recent", "v4"] or set(by_arm) != set(masks[paper])
                or not by_arm["copy"] or len({len(steps) for steps in by_arm.values()}) != 1):
            raise io.AuditError(f"Missing or inconsistent writer chains for {paper}")

    observations = {}
    for row in io.read(root / "observations.json"):
        arm = row["arm"]
        if arm not in ARMS:
            continue
        paper, qid = row["paper"], row["qid"]
        key = (paper, qid, arm)
        s = sources[qid]
        if key in observations or paper != s["paper"] or any(
            row[k] != s[k] for k in ("tag", "question", "source_status")
        ):
            raise io.AuditError(f"Duplicate or mismatched observation {key}")
        if row["f1"] != grade(row["prediction"], s["native_refs"])["f1"]:
            raise io.AuditError(f"F1 differs from the replayed score for {key}")
        available = s["source_status"] == "answerable"
        if available:
            path = evidence["grades"][s["tag"]]["ABC"[masks[paper].index(arm)]]
            if (not path or set(path) - set("SPI") or len(path) != len(chains[paper][arm])
                    or path != row["path"] or row["final"] is not (path[-1] == "S")):
                raise io.AuditError(f"Incomplete or mismatched evidence trajectory {key}")
        correct = row["grade"] == ("C" if available else "A")
        if row["grounded"] is not (correct and (not available or row["final"])):
            raise io.AuditError(f"Grounded score differs from the answer and evidence grades {key}")
        observations[key] = row
    if set(observations) != {(p, q, a) for p, q in expected for a in ARMS}:
        raise io.AuditError("Incomplete paired questions")

    qualifying = []
    grounded = Counter(dict.fromkeys(("higher", "equal", "lower"), 0))
    sufficient = grounded.copy()
    for paper, item in papers.items():
        qids = item["qids"]
        rows = {a: [observations[paper, q, a] for q in qids] for a in ARMS}
        scores = {a: mean(r["f1"] for r in rows[a]) for a in ARMS}
        gap = abs(scores["copy"] - scores["v4"])
        if gap < MARGIN and not isclose(gap, MARGIN, abs_tol=1e-12, rel_tol=0):
            continue
        low, high = sorted(ARMS, key=scores.get)
        grounded_diff = sum(r["grounded"] for r in rows[high]) - sum(r["grounded"] for r in rows[low])
        answerable = [q for q in qids if sources[q]["source_status"] == "answerable"]
        evidence_diff = sum(observations[paper, q, high]["final"] -
                            observations[paper, q, low]["final"] for q in answerable)
        grounded[direction(grounded_diff)] += 1
        evidence_result = direction(evidence_diff) if answerable else "no_answerable_questions"
        sufficient[evidence_result] += 1
        qualifying.append(dict(paper=paper, questions=len(qids), source_answerable=len(answerable),
                               f1=scores, winner=high, gap=gap, grounded_count_delta=grounded_diff,
                               sufficient_count_delta=evidence_diff if answerable else None))
    return dict(purpose="Historical cross-writer diagnostic only. No same-state training pairs.",
                margin=MARGIN, papers=len(papers), questions=len(sources),
                source_answerable=sum(s["source_status"] == "answerable" for s in sources.values()),
                papers_by_question_count=dict(sorted(Counter(len(p["qids"]) for p in papers.values()).items())),
                qualifying_papers=len(qualifying), grounded_qa=dict(grounded),
                final_evidence=dict(sufficient), qualifying=qualifying)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, default=ROOT, nargs="?")
    print(json.dumps(audit(parser.parse_args().root), indent=2, sort_keys=True))
