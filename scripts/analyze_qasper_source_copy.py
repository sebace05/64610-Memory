"""Pair the three notebooks within paper, keeping evidence capture, reader correctness and F1 separate."""

from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean, median
import json
import re
import zipfile

from game_memory import longbench_qasper as q
from game_memory.qasper_pilot_report import paired_bootstrap
from scripts.analyze_qasper_replication import mentions, rescore_upstream
from scripts.qasper_deterministic_grades import answer_override
from scripts.qasper_source_copy_review import (
    ANSWER_CHECK,
    ARMS,
    ROOT,
    SELECTION,
    SUPPORT,
    io,
    review,
    save_equal,
)
from scripts.qasper_source_copy_experiment import STAGES, copy, study
from scripts.qasper_shard_recovery import effective


def trajectory(grades):
    enough = [g == "S" for g in grades]
    return dict(
        first=next((i + 1 for i, x in enumerate(enough) if x), None),
        ever=any(enough),
        loss_events=sum(a and not b for a, b in zip(enough, enough[1:])),
        lost_by_end=any(enough) and not enough[-1],
        final=enough[-1],
    )


def trace_selections():
    """Attribute losses of adjudicated source sentences to candidate availability, ranking and packing."""
    root = effective(STAGES["copy"])
    count = study.token_counter()
    witnesses = io.read(ROOT / "source-witnesses.json")["rows"]
    source = io.read(ROOT / "source-review.json")["rows"]
    details, updates = {}, []
    for path in sorted((root / "packet").glob("shard-*.json")):
        shard = io.read(path)
        index = path.stem.split("-")[-1]
        with zipfile.ZipFile(root / "raw" / index / "units.zip") as archive:
            for job in shard["jobs"]:
                if job["kind"] != "writer":
                    continue
                pid, step = job["context_key"], job["chunk_index"]
                chunk = shard["contexts"][pid]["chunks"][step]
                prefix = "units/" + job["unit_id"] + "/"
                write = json.loads(archive.read(prefix + "writes.jsonl"))
                prev, note = write["previous_state"], write["state"]
                entries, old = copy.candidates(prev, chunk)
                responses = [
                    r
                    for line in archive.read(prefix + "events.jsonl").splitlines()
                    if (r := json.loads(line))["event"] == "model_response"
                ]
                accepted = "memory_fallback:previous_valid_memory" not in write["update_events"]
                ranks = (
                    {int(n) - 1 for n in re.findall(r"[0-9]+", responses[-1]["text"])}
                    if accepted
                    else set()
                )
                selected = {entries[i] for i in ranks}
                kept = set(note.splitlines())
                if kept - set(entries):
                    raise io.AuditError("Non-source text in the extractive notebook")
                dropped = set(prev.splitlines()) - kept
                union = list(dict.fromkeys([*prev.splitlines(), *note.splitlines()]))
                updates.append(
                    dict(
                        paper=pid,
                        step=step + 1,
                        accepted=accepted,
                        offered_new=len(entries) - old,
                        ranked=len(ranks),
                        ranked_new=sum(i >= old for i in ranks),
                        ranked_excluded=len(selected - kept),
                        old_lines_dropped=len(dropped),
                        union_tokens=count("\n".join(union)),
                        final_tokens=count(note),
                    )
                )
                for qid, w in witnesses.items():
                    if source[qid]["paper"] != pid:
                        continue
                    case = details.setdefault(qid, [])
                    targets = w["sentences"]
                    case.append(
                        dict(
                            step=step + 1,
                            offered=[any(t in e for e in entries[old:]) for t in targets],
                            ranked=[any(t in e for e in selected) for t in targets],
                            written=[any(t in e for e in kept) for t in targets],
                        )
                    )
    summary = Counter()
    for qid, steps in details.items():
        n = len(witnesses[qid]["sentences"])
        if any(row["step"] != i + 1 for i, row in enumerate(steps)):
            raise io.AuditError("Incomplete source-copy trajectory")
        for key in ("offered", "ranked", "written"):
            ever = [any(s[key][i] for s in steps) for i in range(n)]
            summary["sentences_ever_" + key] += sum(ever)
            summary["questions_all_" + key] += all(ever)
        summary["sentences"] += n
        summary["questions"] += 1
        summary["questions_simultaneously_present"] += any(all(s["written"]) for s in steps)
        summary["questions_present_at_end"] += all(steps[-1]["written"])
        summary["sentences_present_at_end"] += sum(steps[-1]["written"])
    save_equal(
        ROOT / "selection-trace.json", dict(summary=dict(summary), updates=updates, questions=details)
    )


def compare(rows, field, strata, arms=ARMS):
    """Compute paired paper means on a common question set, retaining every paper in each slice."""
    values = {arm: defaultdict(dict) for arm in arms}
    for row in rows:
        if row["arm"] in values and row.get(field) is not None:
            paper = values[row["arm"]][row["paper"]]
            if row["qid"] in paper:
                raise io.AuditError("Duplicate question in paired comparison")
            paper[row["qid"]] = 100 * row[field]
    if not any(values.values()):
        return {}
    pairs = {a: {(p, k) for p, g in groups.items() for k in g} for a, groups in values.items()}
    if any(keys != pairs[arms[0]] for keys in pairs.values()):
        raise io.AuditError("Comparison has unmatched questions")
    scores = {a: {pid: mean(v.values()) for pid, v in groups.items()} for a, groups in values.items()}
    ids = set(scores[arms[0]])
    differences = {
        f"{a}-{b}": {pid: scores[a][pid] - scores[b][pid] for pid in ids} for a, b in combinations(arms, 2)
    }
    intervals = paired_bootstrap(
        differences, {k: v for k, v in strata.items() if k in ids}, resamples=10000, seed=0
    )
    for key, pair in intervals.items():
        pair.update(
            estimate=mean(differences[key].values()),
            interpretation="Paired development papers within length groups.",
        )
    return dict(
        estimate={arm: mean(v.values()) for arm, v in scores.items()}, paired=intervals, papers=len(ids)
    )


def packing_audit():
    updates = {(r["paper"], r["step"]): r for r in io.read(ROOT / "selection-trace.json")["updates"]}
    count = study.token_counter()
    root = effective(STAGES["copy"])
    records = []
    for path in sorted((root / "packet").glob("shard-*.json")):
        shard = io.read(path)
        with zipfile.ZipFile(root / "raw" / path.stem.split("-")[-1] / "units.zip") as z:
            for job in shard["jobs"]:
                if job["kind"] != "writer":
                    continue
                pid, i = job["context_key"], job["chunk_index"]
                prefix = "units/" + job["unit_id"] + "/"
                write = json.loads(z.read(prefix + "writes.jsonl"))
                entries, _ = copy.candidates(write["previous_state"], shard["contexts"][pid]["chunks"][i])
                answers = [
                    e["text"]
                    for line in z.read(prefix + "events.jsonl").splitlines()
                    if (e := json.loads(line))["event"] == "model_response"
                ]
                ranks = list(dict.fromkeys(int(x) - 1 for x in re.findall("[0-9]+", answers[-1])))
                trace = updates[pid, i + 1]
                if not trace["accepted"] or len(ranks) != trace["ranked"]:
                    raise io.AuditError("Unexpected ranking")
                records.append(
                    dict(
                        **trace,
                        ascending=ranks == sorted(ranks),
                        proposed_fraction=len(ranks) / len(entries),
                    )
                )
    notes = io.read(ROOT / "chains.json")
    spare = Counter()
    for row in io.read(ROOT / "observations.json"):
        if row["arm"] not in ARMS or not row.get("path"):
            continue
        steps = notes[row["paper"]][row["arm"]]
        for i, (a, b) in enumerate(zip(row["path"], row["path"][1:])):
            if a != "S" or b == "S":
                continue
            before, after = steps[i]["text"], steps[i + 1]["text"]
            combined = "\n".join(dict.fromkeys([*before.splitlines(), *after.splitlines()]))
            if count(combined) <= q.BUDGET:
                spare[row["arm"]] += 1
    summary = dict(
        steps=len(records),
        ascending=sum(r["ascending"] for r in records),
        median_share_of_candidates_ranked=median(r["proposed_fraction"] for r in records),
        overflow=sum(r["ranked_excluded"] > 0 for r in records),
        ascending_and_overflow=sum(r["ascending"] and r["ranked_excluded"] > 0 for r in records),
        removed_old_lines=sum(r["old_lines_dropped"] > 0 for r in records),
        removed_old_lines_with_room=sum(
            r["old_lines_dropped"] > 0 and r["union_tokens"] <= q.BUDGET for r in records
        ),
        evidence_loss_with_room_for_both_notes={a: spare[a] for a in ARMS},
    )
    save_equal(ROOT / "packing-audit.json", dict(summary=summary, updates=records))


def analyze():
    notes = io.read(ROOT / "chains.json")
    masks = io.read(ROOT / "trajectory-key.json")
    ratings = io.read(ROOT / "final-evidence.json")["grades"]
    answers = io.read(ROOT / "masked-answers.json")
    labels = io.read(ROOT / "reviewed-answers.json")["grades"]
    keys = io.read(ROOT / "answer-key.json")
    sources = io.read(ROOT / "source-review.json")["rows"]
    selection = io.read(SELECTION)["papers"]
    rows = []
    for qid, source in sources.items():
        pid, tag = source["paper"], source["tag"]
        available = source["source_status"] == "answerable"
        for prediction, verdict, arms in zip(answers[tag], labels[tag], keys[tag], strict=True):
            literal, rule = answer_override(prediction, source)
            if literal is not None and literal != verdict:
                raise io.AuditError(f"Masked answer rating {tag} conflicts with {rule}: {prediction}")
            for arm in arms:
                row = dict(
                    paper=pid,
                    qid=qid,
                    tag=tag,
                    arm=arm,
                    source_status=source["source_status"],
                    question=source["question"],
                    prediction=prediction,
                    grade=verdict,
                    rule=rule,
                    kind=source["kind"],
                    correct=verdict == ("C" if available else "A"),
                    f1=q.grade(prediction, source["native_refs"])["f1"],
                )
                if arm in ARMS:
                    if available:
                        path = ratings[tag]["ABC"[masks[pid].index(arm)]]
                        if len(path) != len(notes[pid][arm]) or set(path) - set("SPI"):
                            raise io.AuditError("Incomplete trajectory " + tag)
                        row.update(path=path, **trajectory(path))
                    row["grounded"] = row["correct"] and (not available or row["final"])
                    row["unsupported"] = verdict != "A" and (not available or row["path"][-1] == "I")
                    if (
                        available
                        and source["kind"] == "single_span"
                        and mentions(source["source_evidence"], "prose", source["native_refs"])
                    ):
                        path = [
                            "S" if mentions(v["text"], "prose", source["native_refs"]) else "I"
                            for v in notes[pid][arm]
                        ]
                        row["literal_trace"] = trajectory(path)
                rows.append(row)
    strata = {pid: r["stratum"] for pid, r in selection.items()}
    deployed = [r for r in rows if r["arm"] in ARMS]
    if len(deployed) != 3 * len(sources):
        raise io.AuditError("Missing matched QA")
    body = [r for r in deployed if r["source_status"] == "answerable"]
    metrics = {
        m: compare(deployed, m, strata)
        for m in ("grounded", "f1", "unsupported", "ever", "lost_by_end", "final")
    }
    metrics["body_grounded"] = compare(body, "grounded", strata)
    metrics["body_correct"] = compare(body, "correct", strata)
    eligible = {r["qid"] for r in body if all(x["final"] for x in body if x["qid"] == r["qid"])}
    metrics["all_sufficient_correct"] = compare(
        [r for r in body if r["qid"] in eligible], "correct", strata
    )
    metrics["specific"] = {}
    for arm in ARMS:
        part = [r for r in body if r["arm"] == arm]
        sufficient = [r for r in part if r["final"]]
        literal = [r["literal_trace"] for r in part if "literal_trace" in r]
        metrics["specific"][arm] = dict(
            body_answerable=len(part),
            first_captured=sum(r["ever"] for r in part),
            never=sum(not r["ever"] for r in part),
            lost_by_end=sum(r["lost_by_end"] for r in part),
            any_loss=sum(r["loss_events"] > 0 for r in part),
            total_loss_events=sum(r["loss_events"] for r in part),
            final_sufficient=len(sufficient),
            correct_on_sufficient=sum(r["correct"] for r in sufficient),
            first_capture_step_distribution=dict(Counter(str(r["first"]) for r in part if r["ever"])),
            literal=dict(
                n=len(literal),
                ever=sum(r["ever"] for r in literal),
                final=sum(r["final"] for r in literal),
                lost_by_end=sum(r["lost_by_end"] for r in literal),
            ),
            median_final_tokens=median(c[arm][-1]["tokens"] for c in notes.values()),
        )
    verified = [r for r in rows if r["arm"] == "verified"]
    if len(verified) != sum(s["source_status"] == "answerable" for s in sources.values()):
        raise io.AuditError("Incomplete verified-source control")
    metrics["verified"] = dict(
        n=len(verified),
        correct=sum(r["correct"] for r in verified),
        matched=compare(
            [r for r in rows if r["source_status"] == "answerable"], "correct", strata, (*ARMS, "verified")
        ),
    )
    scores = defaultdict(dict)
    for r in rows:
        scores[r["qid"]][r["arm"]] = r
    metrics["upstream_f1_replay"] = rescore_upstream(
        scores, {k: {"answers": s["native_refs"]} for k, s in sources.items()}
    )
    save_equal(ROOT / "observations.json", rows)
    save_equal(ROOT / "metrics.json", metrics)
    return metrics


def single_label(text, alphabet):
    try:
        return review.decode(text, alphabet, 1), "strict"
    except ValueError:
        # Report a separate sensitivity for an unambiguous repetition. Never choose between mixed labels.
        compact = re.sub(r"\s+", "", text.strip().upper())
        if len(set(compact)) == 1 and compact[0] in alphabet:
            return compact[0], "repeated"
        return None, "invalid"


def grader_check():
    rows = io.read(ROOT / "observations.json")
    followup = io.read(ROOT / "followup-observations.json")
    sources = io.read(ROOT / "source-review.json")["rows"]
    strata = {k: v["stratum"] for k, v in io.read(SELECTION)["papers"].items()}
    study_rows = {(r["qid"], r["arm"]): r for r in rows if r["arm"] in ARMS}
    primary_responses = {(r["qid"], r["prediction"]): r["grade"] for r in [*rows, *followup]}
    provenance, response_scores, final_scores = {}, {}, {}
    final_comparison, steps_comparison, answer_comparison = Counter(), Counter(), Counter()
    for root, alphabet in ((SUPPORT, "SPI"), (ANSWER_CHECK, "CPWA")):
        key = io.read(root / "key.json")
        raw = {}
        for job, result in review.completed(root):
            label, parse = single_label(result["answer"], alphabet)
            raw[job["unit_id"]] = dict(label=label, parse=parse)
            slot = key[job["unit_id"]]
            qid = slot["qid"]
            if root == SUPPORT:
                for arm, step in slot["locations"]:
                    path = study_rows[qid, arm]["path"]
                    steps_comparison[(path[step], label)] += 1
                    if step + 1 == len(path):
                        final_scores[qid, arm] = label
                        final_comparison[(path[step], label)] += 1
            else:
                s = slot["answer"]
                response_scores[qid, s] = label
                answer_comparison[primary_responses[qid, s], label] += 1
        if set(raw) != set(key):
            raise io.AuditError("Secondary grader missed units")
        provenance[root.name] = dict(counts=dict(Counter(v["parse"] for v in raw.values())), units=raw)

    def describe(matrix, sufficient):
        valid = {(a, b): n for (a, b), n in matrix.items() if b is not None}
        return dict(
            cells=sum(matrix.values()),
            valid=sum(valid.values()),
            exact_agreement=sum(n for (a, b), n in valid.items() if a == b),
            binary_agreement=sum(
                n for (a, b), n in valid.items() if (a == sufficient) == (b == sufficient)
            ),
            counts={a + "/" + (b or "?"): n for (a, b), n in matrix.items()},
        )

    def secondary_answer(row):
        rule = answer_override(row["prediction"], sources[row["qid"]])[0]
        return rule or response_scores[row["qid"], row["prediction"]]

    paired = []
    answer_only = []
    for r in study_rows.values():
        k, a = r["qid"], r["arm"]
        ans = secondary_answer(r)
        body = r["source_status"] == "answerable"
        support = final_scores.get((k, a))
        # A comparison question must have a usable judgment under all systems.
        if all(secondary_answer(study_rows[k, b]) for b in ARMS):
            correct = ans == ("C" if body else "A")
            answer_only.append({**r, "grounded": correct and (not body or r["final"])})
            if not body or all(final_scores[k, b] is not None for b in ARMS):
                paired.append({**r, "grounded": correct and (not body or support == "S")})

    def effect(part):
        ids = {r["qid"] for r in part}
        return dict(
            n=len(ids),
            alternative=compare(part, "grounded", strata),
            primary_same_questions=compare(
                [r for r in study_rows.values() if r["qid"] in ids], "grounded", strata
            ),
        )

    alt_follow = {}
    for name, group, arms in (
        ("all_additions", followup, ("evidence", "sham")),
        (
            "incomplete_additions",
            [r for r in followup if not r["original_sufficient"]],
            ("evidence", "sham"),
        ),
        (
            "isolated_existing_lines",
            [r for r in followup if r["arm"] == "isolate"]
            + [r for r in study_rows.values() if r["arm"] == "copy" and r.get("final")],
            ("isolate", "copy"),
        ),
    ):
        scores = defaultdict(dict)
        for r in group:
            if r["arm"] in arms:
                scores[r["qid"]][r["arm"]] = secondary_answer(r)
        complete = [v for v in scores.values() if all(v.get(a) is not None for a in arms)]
        alt_follow[name] = dict(
            n=len(complete), correct={a: sum(v[a] == "C" for v in complete) for a in arms}
        )
    check = dict(
        parsing=provenance,
        support_steps=describe(steps_comparison, "S"),
        support_final=describe(final_comparison, "S"),
        answer_substantive=describe(answer_comparison, "C"),
        both_rereviewed=effect(paired),
        answers_rereviewed=effect(answer_only),
        followup=alt_follow,
    )
    save_equal(ROOT / "second-grader-check.json", check)


def triage_cases():
    """Reproducible error-review cases for the next pilot. All belong to evaluated development papers."""
    primary = {(r["qid"], r["arm"]): r for r in io.read(ROOT / "observations.json")}
    edits = {(r["qid"], r["arm"]): r for r in io.read(ROOT / "followup-observations.json")}
    sources = io.read(ROOT / "source-review.json")["rows"]
    parsed = io.read(ROOT / "second-grader-check.json")["parsing"]
    lines = io.read(ROOT / "isolation-lines.json")["rows"]
    qa = {
        (v["qid"], v["answer"]): parsed[ANSWER_CHECK.name]["units"][k]["label"]
        for k, v in io.read(ANSWER_CHECK / "key.json").items()
    }
    final = {
        v["qid"]: parsed[SUPPORT.name]["units"][k]["label"]
        for k, v in io.read(SUPPORT / "key.json").items()
        for a, i in v["locations"]
        if a == "copy" and i + 1 == len(primary[v["qid"], a]["path"])
    }
    groups = {"sufficient_note_miss": [], "verified_passage_miss": [], "missing_evidence_rescue": []}

    def response(row):
        text = row["prediction"]
        grade = answer_override(text, sources[row["qid"]])[0] or qa[row["qid"], text]
        return dict(text=text, primary_grade=row["grade"], secondary_grade=grade)

    for qid, s in sources.items():
        if s["source_status"] != "answerable":
            continue
        base = primary[qid, "copy"]
        common = dict(
            id=qid,
            paper=s["paper"],
            tag=s["tag"],
            question=s["question"],
            references=s["refs"],
            qualification=s["qualification"],
            verified_source=s["source_evidence"],
        )
        pred = response(base)
        if (
            base["final"]
            and final[qid] == "S"
            and pred["primary_grade"] != "C"
            and pred["secondary_grade"] != "C"
        ):
            groups["sufficient_note_miss"].append(
                dict(**common, response=pred, existing_notebook_line_indices=lines[qid])
            )
        verified = response(primary[qid, "verified"])
        if verified["primary_grade"] != "C" and verified["secondary_grade"] != "C":
            groups["verified_passage_miss"].append(dict(**common, response=verified))
        good = edits.get((qid, "evidence"))
        if not base["final"] and good and good["grade"] == "C" and edits[qid, "sham"]["grade"] != "C":
            groups["missing_evidence_rescue"].append(
                dict(
                    **common,
                    trajectory=base["path"],
                    original=pred,
                    evidence_added=response(good),
                    comparison=response(edits[qid, "sham"]),
                )
            )
    save_equal(
        ROOT / "triage-cases.json",
        dict(
            purpose="Human audit and diagnosis. Exclude all these papers from any training and future confirmation.",
            groups={
                k: sorted(v, key=lambda r: tuple(map(int, r["tag"].split(".")))) for k, v in groups.items()
            },
        ),
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["check-graders"]:
        grader_check()
    elif sys.argv[1:] == ["packing"]:
        packing_audit()
    elif sys.argv[1:] == ["cases"]:
        triage_cases()
    else:
        scores = analyze()
        print("grounded accuracy", scores["grounded"])
