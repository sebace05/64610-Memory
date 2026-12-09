"""Tally a completed 24-paper pilot from a frozen preparation and audited results.

Usage: python -m scripts.qasper_writer_preference_decision PREPARATION RESULTS

RESULTS contains four JSON files. The workflow document defines the rubric.
All SHA-256 values refer to exact bytes.

* outcomes.json maps each prepared paper ID to {"status": "complete", "branches":
  [{"prompt_sha256": ..., "note_sha256": ..., "predictions": {qid: text}}, ...]}.
  Known "repaired", "fallback", "duplicate" or "failed" outcomes instead supply "reason".
  Unresolved results and missing papers prevent a decision.
* review-1.json and review-2.json each have "reviewer" (distinct identity) and
  "papers" keyed by every complete paper, including low-margin cases. Each
  judgment has "notes" (two note hashes in the reviewer's blinded order), "pick"
  (first, second, tie, unclear), "material_errors" (two booleans in that order)
  and "reason" (source-grounded rationale). Seal the exact files before unblinding.
* audit.json is an upstream auditor's receipt with "manifest_sha256",
  "files" mapping the other three filenames to SHA-256, "traces_verified": true,
  "blinding_verified": true, and total measured "allocation_seconds". Trace
  audit must bind each branch to its accepted first draft, exact prompt and
  reader outputs, all known failure dispositions, fixed pilot settings, ordered
  prefix, accounting and confirmed shutdown. Blinding audit must verify the
  independent review packets, masked ordering, seal times and original digests.
  This tally checks the handoff identities; it trusts those upstream audits.
"""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import isfinite
from pathlib import Path
import re
from statistics import mean

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory.qasper_pilot_sample import load_training
from scripts.qasper_all_questions import TRAINING
from scripts.qasper_notebook_diagnosis import reference_answers


def exact_f1(answer, aliases):
    # F1 = 2 * token_overlap / total_tokens, including for the winning alias.
    # Character length bounds that denominator, so recover its exact fraction
    # from the pinned scorer before applying the paper-level threshold.
    score = q.grade(answer, aliases)["f1"]
    return Fraction(score).limit_denominator(max(1, len(answer) + max(map(len, aliases))))


def reviewed_choice(row, notes):
    ordered = row["notes"]
    errors = row["material_errors"]
    pick = row["pick"]
    if (len(ordered) != 2 or set(ordered) != set(notes) or len(errors) != 2
            or any(type(e) is not bool for e in errors) or not row["reason"].strip()
            or pick not in {"first", "second", "tie", "unclear"}):
        raise io.AuditError("Invalid or mismatched blinded judgment")
    chosen = {"first": ordered[0], "second": ordered[1]}.get(pick)
    return chosen, {note for note, error in zip(ordered, errors) if error}


def tally(references, outcomes, reviews, seconds):
    if len(references) != 24 or set(outcomes) != set(references):
        raise io.AuditError("Every frozen paper requires one known outcome")
    if type(seconds) not in (float, int) or not isfinite(seconds) or seconds <= 0:
        raise io.AuditError("A positive measured allocation is required")
    paired = {pid for pid, item in outcomes.items() if item["status"] == "complete"}
    identities = {r["reviewer"].strip() for r in reviews}
    if (len(reviews) != 2 or len(identities) != 2 or "" in identities
            or any(set(r["papers"]) != paired for r in reviews)):
        raise io.AuditError("Two distinct complete review ledgers are required")
    dispositions = Counter()
    margin_count = 0
    admitted = []
    pairs = []
    for paper, item in sorted(outcomes.items()):
        status = item["status"]
        if status != "complete":
            if status not in {"repaired", "fallback", "duplicate", "failed"} or not item["reason"].strip():
                raise io.AuditError(f"Unresolved or undocumented outcome on {paper}")
            dispositions[status] += 1
            continue
        first, second = branches = item["branches"]
        notes = [b["note_sha256"] for b in branches]
        if (first["prompt_sha256"] != second["prompt_sha256"] or notes[0] == notes[1]
                or not all(re.fullmatch("[0-9a-f]{64}", s) for s in [*notes, first["prompt_sha256"]])):
            raise io.AuditError(f"Expected distinct accepted edits from the same prompt on {paper}")
        refs = references[paper]
        scores = []
        for branch in branches:
            answers = branch["predictions"]
            if not refs or set(answers) != set(refs):
                raise io.AuditError(f"Incomplete paired question coverage on {paper}")
            scores.append(mean(exact_f1(answers[qid], aliases) for qid, aliases in refs.items()))
        judgments = [reviewed_choice(r["papers"][paper], notes) for r in reviews]
        gap = abs(scores[1] - scores[0])
        pairs.append(dict(paper=paper, questions=len(refs), note_sha256=notes, f1=list(map(float, scores)),
                          gap=float(gap), reviewer_picks=[r["papers"][paper]["pick"] for r in reviews],
                          reviewer_chosen_notes=[pick for pick, _ in judgments],
                          material_error_notes=sorted(set.union(*(errors for _, errors in judgments)))))
        if gap < Fraction(3, 20):
            dispositions["score_tie" if gap == 0 else "below_margin"] += 1
            continue
        margin_count += 1
        winner = notes[int(scores[1] > scores[0])]
        if any(winner in errors for _, errors in judgments):
            dispositions["winner_material_error"] += 1
        elif all(choice == winner for choice, _ in judgments):
            dispositions["admitted"] += 1
            admitted.append({"paper": paper, "winner_sha256": winner, "f1_margin": float(gap)})
        else:
            dispositions["unconfirmed_preference"] += 1
    n = len(admitted)
    proceed = margin_count >= 8 and n >= 6 and 4 * n >= 3 * margin_count
    return dict(decision="consider_larger_collection" if proceed else "stop_collection",
                compute_authorized=False, papers=len(references), margin_eligible=margin_count,
                admitted_count=n, admitted_fraction_of_eligible=n / margin_count if margin_count else None,
                dispositions=dict(dispositions), pairs=pairs, admitted=admitted, allocation_seconds=seconds,
                allocation_seconds_per_admitted_pair=seconds / n if n else None)


def decide(prep, results):
    manifest = io.read(prep / "manifest.json")
    audit = io.read(results / "audit.json")
    if (audit["traces_verified"] is not True or audit["blinding_verified"] is not True
            or audit["manifest_sha256"] != io.sha(prep / "manifest.json")):
        raise io.AuditError("A reconciled trace and sealed-review audit for this preparation is required")
    for root, files, names in (
        (prep, manifest["files"], ("writer-inputs.json", "private-questions.json")),
        (results, audit["files"], ("outcomes.json", "review-1.json", "review-2.json")),
    ):
        for name in names:
            if io.sha(root / name) != files[name]:
                raise io.AuditError(f"Sealed {name} changed")
    roster = io.read(prep / "private-questions.json")
    if set(roster) != set(io.read(prep / "writer-inputs.json")):
        raise io.AuditError("Writer and private paper rosters differ")
    training = load_training(TRAINING)
    references = {}
    for pid, qids in roster.items():
        refs = {item["question_id"]: reference_answers(item)[0] for item in training[pid]["qas"]}
        if len(qids) != len(refs) or set(qids) != set(refs):
            raise io.AuditError(f"Native and frozen question rosters differ on {pid}")
        references[pid] = refs
    reviews = [io.read(results / f"review-{i}.json") for i in (1, 2)]
    return tally(references, io.read(results / "outcomes.json"), reviews, audit["allocation_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("preparation", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    print(json.dumps(decide(args.preparation, args.results), indent=2, sort_keys=True))
