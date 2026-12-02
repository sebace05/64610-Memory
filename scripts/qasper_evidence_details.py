"""Descriptive follow-up from completed QASPER traces. This module performs no inference."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
from statistics import mean, median
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q


def evidence_position(root):
    """Locate each original answer annotation against the actual suffix given to the reader."""
    sample = io.read(root / "private-sample.json")
    questions = io.read(root / "report/questions.json")
    groups = {}
    for path in sorted(root.glob("block-*/inputs.json")):
        groups.update(io.read(path)["contexts"])
    rows = []
    for article in sorted(set(sample["eligible_pool"]) - set(sample["selected_ids"])):
        item = sample["eligible_pool"][article]
        group = groups[item["source_sha256"]]
        suffix = group["tails"]["2048"]
        for half, question in zip(("early", "late"), item["questions"], strict=True):
            anchor = question["evidence"]["answer_start"]
            answer = question["answers"][0]
            if group["context"][anchor:anchor+len(answer)] != answer:
                raise io.AuditError("answer anchor differs from the original text")
            covered = anchor >= suffix["start"]
            rows.append(dict(article=article, question_id=question["id"], half=half,
                             anchor_in_suffix=covered, suffix_start=suffix["start"], anchor=anchor,
                             f1={c:questions[question["id"]][c]["f1"] for c in q.CONDITIONS}))
    if len(rows) != 80:
        raise io.AuditError("expected both original questions from all 40 new articles")
    by_half = {}
    by_coverage = {}
    for half in ("early", "late"):
        subset = [r for r in rows if r["half"] == half]
        by_half[half] = dict(questions=len(subset), anchors_in_suffix=sum(r["anchor_in_suffix"] for r in subset))
    for covered in (True, False):
        subset = [r for r in rows if r["anchor_in_suffix"] == covered]
        by_coverage[str(covered)] = dict(questions=len(subset),
            f1={c:100*mean(r["f1"][c] for r in subset) for c in q.CONDITIONS})
    return dict(half=by_half, by_annotation_in_suffix=by_coverage, rows=rows,
                interpretation="The annotated occurrence may have paraphrases or repetitions elsewhere.")


def release_details(root):
    output = root / "report"
    audited = io.read(output / "audited-report.json")
    usage = io.read(output / "run-accounting.json")
    rows = audited["rows"]
    clusters = [row["context_key"] for row in rows]
    contrasts = [(c, None) for c in q.CONDITIONS]
    contrasts.extend([("json","prose"), ("json","recent_text"), ("prose","recent_text"),
                      ("full_article","prose"), ("full_article","json"), ("full_article","recent_text")])
    intervals = {}
    for left, right in contrasts:
        values = [dict(json=r["scores"][left]["f1"], prose=r["scores"][right]["f1"] if right else 0.0)
                  for r in rows]
        key = left if right is None else f"{left}-minus-{right}"
        intervals[key] = dict(estimate=100*mean(v["json"]-v["prose"] for v in values),
                              **q.bootstrap_difference(values, clusters))
    official = audited["paired_95_percentile_interval"]
    for k in ("lower", "upper"):
        if intervals["json-minus-prose"][k] != official[k]:
            raise io.AuditError("primary interval replay differs")
    writes = io.read(output / "complete-chains.json")
    summaries = {}
    for fmt in ("prose", "json"):
        subset = [w for w in writes if w["format"] == fmt]
        chains = [c for c in audited["chains"] if c["format"] == fmt]
        decisions = Counter()
        for w in subset:
            for event in w["update_events"]:
                if event.startswith("notebook_check:"):
                    result = json.loads(event.split(":", 1)[1])
                    decisions[(result["reason"] or "accepted").split(":")[0]] += 1
        summaries[fmt] = dict(chains=len(chains), updates=len(subset), check_reasons=dict(decisions),
            first_pass_accepts=sum(w["repair_calls"] == 0 for w in subset),
            fallbacks=sum("memory_fallback:previous_valid_memory" in w["update_events"] for w in subset),
            final_fallbacks=sum(c["trailing_fallback_updates"] > 0 for c in chains),
            median_final_tokens=median(c["final_stored_tokens"] for c in chains),
            max_stored_tokens=max(w["stored_tokens"] for w in subset))
    by_arm = defaultdict(Counter)
    for block in sorted(root.glob("block-??")):
        receipt = io.read(block / "complete.json")
        archive_path = block / receipt["archive"]
        if io.sha(archive_path) != receipt["sha256"]:
            raise io.AuditError("raw release archive changed after audit")
        with zipfile.ZipFile(archive_path) as archive:
            for name in archive.namelist():
                if not name.endswith("/events.jsonl"):
                    continue
                for line in archive.read(name).splitlines():
                    event = json.loads(line)
                    if event["event"] == "model_response":
                        arm = event.get("format") if event["kind"] == "writer" else event["condition"]
                        totals = by_arm[f"{arm}/{event['kind']}"]
                        totals.update(calls=1, input_tokens=event["input_tokens"],
                                      output_tokens=event["output_tokens"], generation_seconds=event["elapsed_seconds"])
    for k in ("calls", "input_tokens", "output_tokens", "generation_seconds"):
        if abs(sum(t[k] for t in by_arm.values()) - audited[k]) > 1e-6:
            raise io.AuditError("arm totals differ from audited physical totals")
    alloc = usage["allocations"]
    start = min(datetime.fromisoformat(a["start"]) for a in alloc)
    end = max(datetime.fromisoformat(a["stop"]) for a in alloc)
    return dict(manifest_sha256=usage["manifest_sha256"], intervals=intervals, writer=summaries,
                generation_by_arm=dict(by_arm), summed_unit_seconds=usage["unit_seconds"],
                charged_allocation_seconds=sum(a["charged_seconds"] for a in alloc),
                parallel_wall_seconds=(end-start).total_seconds(), apps=len(alloc),
                all_stopped=all(a["state"]=="stopped" and a["live_tasks"]==0 for a in alloc))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("fresh","release"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if args.cohort == "fresh":
        data = evidence_position(args.root)
        name = "annotated-evidence-position.json"
    else:
        data = release_details(args.root)
        name = "secondary-metrics.json"
    data["analysis_sha256"] = io.sha(__file__)
    io.save(args.root / "report" / name, data)
