"""Offline-only evaluation. Questions, answers and probe definitions stay outside writer inputs."""
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
from statistics import mean, median
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory.components import Generation, MemoryContext
from game_memory import qasper_writer_retention as writers
from game_memory.qasper_pilot_report import paired_bootstrap
from scripts.analyze_qasper_replication import leaves, mentions, rescore_upstream
from scripts import qasper_writer_reliability as study


def guard_accounting(write, responses):
    """Independently inspect untouched entries in the accepted state against the proposed edits."""
    events = write["update_events"]
    old, new = write["previous_state"], write["state"]
    if "memory_fallback:previous_valid_memory" in events:
        if old != new:
            raise io.AuditError("fallback removed previous content")
        return {"fallbacks":1}
    if "guard:compressed" in events:
        checks = [json.loads(e.removeprefix("notebook_check:")) for e in events if e.startswith("notebook_check:")]
        if not any((c["over_by"] or 0) > 0 for c in checks):
            raise io.AuditError("full replacement without a measured overflow")
        return {"compressed":1}
    if "guard:merged" not in events:
        raise io.AuditError("missing guarded update decision")
    patch = json.loads(responses[-1]["text"])
    reviews = [json.loads(e.removeprefix("guard_edit_review:")) for e in events if e.startswith("guard_edit_review:")]
    if reviews:
        targets = reviews[-1]["accepted_targets"]
        rejected = len(reviews[-1]["rejected"])
        submitted = patch.get("correct", [])
        submitted = submitted if isinstance(submitted,list) else []
        for target in targets:
            if not any(isinstance(c,dict) and isinstance(c.get("target"),str) and
                       (c["target"].strip() if write["format"] == "prose" else c["target"]) == target for c in submitted):
                raise io.AuditError("accepted correction target missing from raw response")
    else:
        targets = [v["target"] for v in patch.get("correct", [])]
        rejected = 0
    if write["format"] == "json":
        prior, stored = json.loads(old), json.loads(new)
        untouched = set(prior) - set(targets)
        if any(k not in stored or json.dumps(stored[k],sort_keys=True) != json.dumps(prior[k],sort_keys=True)
               for k in untouched):
            raise io.AuditError("an unmentioned JSON field changed during merge")
        n = len(untouched)
    else:
        excluded = {t.strip() for t in targets}
        prior = Counter(x for x in old.splitlines() if x.strip() and x.strip() not in excluded)
        stored = Counter(new.splitlines())
        if prior - stored:
            raise io.AuditError("an unmentioned prose line changed during merge")
        n = sum(prior.values())
    return dict(merged=1, untouched_entries_verified=n, explicit_corrections=len(targets),
                rejected_operations=rejected, partial_merges=int(bool(rejected)), unchanged_merges=int(old == new))


def language_pair(state, fmt):
    parts = leaves(json.loads(state)) if fmt == "json" else state.splitlines()
    pattern = r"\benglish(?:\s*[-–—/→]\s*|\s+(?:to|and)\s+|\s*-to-\s*)japanese\b"
    return any(re.search(pattern, p, re.I) for p in parts)


def replay_results(labels, writes):
    rows = {}
    totals = {"v4": Counter(), "candidate": Counter()}
    for write in writes:
        key = write["context_key"]
        label = labels[key]
        if key in rows or write["format"] != label["format"] or write["chunk_index"] != 0:
            raise io.AuditError("replay update duplicated or misaligned")
        cases = rows[key] = dict(article=label["article"], format=label["format"], index=label["index"],
                                 prior=write["previous_state"], old=label["old"], new=label["new"])
        for arm, state, fallback in (
            ("v4", label["baseline"], label["baseline_fallback"]),
            ("candidate", write["state"], "memory_fallback:previous_valid_memory" in write["update_events"]),
        ):
            scores = {qid: mentions(state, label["format"], label["aliases"][qid])
                      for qid in (*label["old"], *label["new"])}
            t = totals[arm]
            t["fallbacks"] += fallback
            t["unchanged_states"] += state == write["previous_state"]
            for kind in ("old", "new"):
                t[kind + "_opportunities"] += len(label[kind])
                t[kind + "_captured"] += sum(scores[qid] for qid in label[kind])
            pair = language_pair(state, label["format"]) if label["sentinel"] else None
            if pair is not None:
                t["language_pair_opportunities"] += 1
                t["language_pair_captured"] += pair
            cases[arm] = dict(state=state, detected=scores, language_pair=pair, fallback=fallback)
    if set(rows) != set(labels):
        raise io.AuditError("unpaired replay")
    by_format = {}
    for fmt in ("prose", "json"):
        group = [r for r in rows.values() if r["format"] == fmt]
        by_format[fmt] = {arm:{kind:sum(r[arm]["detected"][qid] for r in group for qid in r[kind])
                               for kind in ("old", "new")} for arm in totals}
    a, b = totals["v4"], totals["candidate"]
    advance = (b["old_captured"] >= a["old_captured"] + 3 and b["new_captured"] >= a["new_captured"]
               and b["fallbacks"] <= a["fallbacks"])
    return dict(arms=totals, by_format=by_format, passes_wording_screen=advance), rows


def complete_results(labels, replay_papers, summaries, writes):
    histories = defaultdict(dict)
    for write in writes:
        article, fmt = write["context_key"], write["format"]
        steps = histories[article].setdefault(fmt, [])
        if write["chunk_index"] != len(steps):
            raise io.AuditError("write order differs")
        label = labels[article]
        steps.append(dict(state=write["state"], tokens=write["stored_tokens"],
            fallback="memory_fallback:previous_valid_memory" in write["update_events"],
            events=write["update_events"], aliases_present={
                k:mentions(write["state"], fmt, v["answers"]) for k,v in label["questions"].items()}))
    scores, gold = {}, {}
    for s in summaries:
        job = s["job"]
        if job["kind"] != "reader":
            continue
        article, fmt, qid = job["context_key"], job["condition"], job["id"]
        label = labels[article]["questions"][qid]
        gold[qid] = {"answers":label["answers"]}
        stock = label["stock"][fmt]
        row = scores.setdefault(qid, {})
        for arm, pred in (("v4",stock["prediction"]), ("candidate",s["answer"])):
            key = arm + "/" + fmt
            if key in row:
                raise io.AuditError("duplicate QA score")
            row[key] = dict(prediction=pred, **q.grade(pred, label["answers"]))
        if row["v4/"+fmt]["f1"] != stock["f1"]:
            raise io.AuditError("saved v4 F1 differs")
    upstream = rescore_upstream(scores, gold)
    strata = {a:x["stratum"] for a,x in labels.items()}
    slices = {}
    for name, articles in (("all",set(labels)), ("replay_papers",set(replay_papers)),
                           ("other_papers",set(labels)-set(replay_papers))):
        articles = sorted(articles)
        qids = [qid for a in articles for qid in labels[a]["questions"]]
        arms = {}
        values = defaultdict(dict)
        for arm in ("v4", "candidate"):
            for fmt in ("prose", "json"):
                key = arm + "/" + fmt
                vals = [scores[qid][key] for qid in qids]
                steps = [(labels[a]["formats"] if arm == "v4" else histories[a])[fmt] for a in articles]
                if any(len(seq) != len(labels[a]["formats"][fmt]) for seq,a in zip(steps,articles,strict=True)):
                    raise io.AuditError("incomplete notebook")
                trajectories = [[step["aliases_present"][qid] for step in seq]
                                for a,seq in zip(articles,steps,strict=True) for qid in labels[a]["questions"]]
                arms[key] = dict(f1=100*mean(x["f1"] for x in vals),
                    exact_match=100*mean(x["exact_match"] for x in vals),
                    explicit_abstentions=sum(q.normalize_answer(x["prediction"])=="unanswerable" for x in vals),
                    final_alias=sum(sum(seq[-1]["aliases_present"].values()) for seq in steps),
                    captured_then_absent=sum(any(flags) and not flags[-1] for flags in trajectories),
                    never_captured=sum(not any(flags) for flags in trajectories),
                    fallbacks=sum(s["fallback"] for seq in steps for s in seq),
                    updates=sum(map(len,steps)), median_final_tokens=median(seq[-1]["tokens"] for seq in steps))
                for a in articles:
                    values[key][a] = 100*mean(scores[k][key]["f1"] for k in labels[a]["questions"])
        diffs = {fmt:{a:values["candidate/"+fmt][a]-values["v4/"+fmt][a] for a in articles}
                 for fmt in ("prose","json")}
        diffs["notebook_mean"] = {a:mean((diffs["prose"][a],diffs["json"][a])) for a in articles}
        intervals = paired_bootstrap(diffs,{a:strata[a] for a in articles},resamples=10000,seed=0)
        for k, samples in diffs.items():
            intervals[k]["estimate"] = mean(samples.values())
            intervals[k]["interpretation"] = f"Paired pilot comparison conditional on these {len(articles)} QASPER training papers."
        slices[name] = dict(articles=len(articles), questions=len(qids), arms=arms, paired_f1=intervals)
    return dict(slices=slices, upstream=upstream), dict(predictions=scores, chains=histories)


def baseline_cost(keys):
    """Use archived v4 calls for exactly the selected updates/readers."""
    total = Counter()
    remaining = set(keys)
    for block in sorted(study.STUDY.glob("block-[0-9][0-9]")):
        receipt = io.read(block / "complete.json")
        filename = block / receipt["archive"]
        if io.sha(filename) != receipt["sha256"]:
            raise io.AuditError("baseline archive checksum differs")
        with zipfile.ZipFile(filename) as archive:
            found = {Path(name).parent.name for name in archive.namelist() if name.endswith("/events.jsonl")} & remaining
            for key in found:
                prefix = "units/" + key + "/"
                summary = json.loads(archive.read(prefix+"summary.json"))
                total["unit_seconds_pre_commit"] += summary["end_to_end_seconds"]
                for line in archive.read(prefix+"events.jsonl").splitlines():
                    e = json.loads(line)
                    if e["event"] == "model_response":
                        total.update(calls=1, input_tokens=e["input_tokens"], output_tokens=e["output_tokens"],
                                     generation_seconds=e["elapsed_seconds"])
            remaining -= found
    if remaining:
        raise io.AuditError("baseline units missing")
    return total


def report(root):
    manifest, summaries, writes, responses, timings, workers = study.audit(root)
    if "analysis_sha256" in manifest and io.sha(__file__) != manifest["analysis_sha256"]:
        raise io.AuditError("report using the analysis source frozen with this run")
    private = io.read(root / "labels.json")
    labels = private["rows"]
    if manifest["stage"] == study.REPLAY:
        result, details = replay_results(labels, writes)
        baseline_ids = set(labels)
    else:
        result, details = complete_results(labels, private["replay_papers"], summaries, writes)
        chains = io.read(study.STUDY / "report/chains.json")
        baseline_ids = {s["unit_id"] for c in chains if c["article_id"] in labels for s in c["steps"]}
        baseline_ids.update(qrow["stock"][fmt]["unit_id"] for a in labels.values()
                            for qrow in a["questions"].values() for fmt in ("prose","json"))
    shutdown = next(root.glob("shutdown-*/verified.json"))
    elapsed = (datetime.fromisoformat(io.read(shutdown)["service_stopped_utc"])
               -datetime.fromisoformat(io.read(root/"reservation.json")["utc"])).total_seconds()
    guard_events = Counter(event for w in writes for event in w["update_events"] if event.startswith("guard:"))
    structural = Counter()
    for w in writes:
        structural.update(w.get("guard_accounting", {}))
    result.update(writer=manifest["writer"], stage=manifest["stage"], baseline_usage=baseline_cost(baseline_ids),
        guard_events=guard_events, guard_accounting=structural, analysis_sha256=io.sha(__file__),
        usage=dict(calls=len(responses), units=len(summaries), repairs=sum(r["purpose"]=="memory_repair" for r in responses),
            input_tokens=sum(r["input_tokens"] for r in responses),output_tokens=sum(r["output_tokens"] for r in responses),
            generation_seconds=sum(r["elapsed_seconds"] for r in responses),
            unit_seconds_pre_commit=sum(s["end_to_end_seconds"] for s in summaries),
            unit_seconds_with_commit=sum(t["end_to_end_seconds"] for t in timings),
            worker_seconds=sum(workers), reservation_to_stop_wall_seconds=elapsed))
    directory = root / "report"
    directory.mkdir(exist_ok=False)
    io.save(directory / "observations.json", details)
    io.save(directory / "metrics.json", result)
    return result


def replay_policy(origin, destination):
    """Try the revised host rules using only already generated, exactly matched requests."""
    manifest, _, _, _, _, _ = study.audit(origin)
    if manifest["stage"] != study.REPLAY or manifest["writer"] != writers.GUARDED:
        raise io.AuditError("the strict-guard replay supplies the measured draft history")
    count = study.token_counter()
    labels = io.read(origin / "labels.json")["rows"]
    writes, audit_counts, used_calls = [], Counter(), 0
    unresolved = {}

    class MissingDraft(Exception):
        pass

    def run_one(fmt, previous, chunk, events):
        consumed = []
        class Recorded:
            count_tokens = staticmethod(count)
            def generate(self, messages, *, purpose):
                index = 2*len(consumed)
                if index >= len(events) or events[index]["messages"] != [asdict(m) for m in messages] or events[index]["purpose"] != purpose:
                    raise MissingDraft("next model input has no identical saved response")
                res = events[index+1]
                consumed.append(res)
                return Generation(res["text"],res["input_tokens"],res["output_tokens"],res["elapsed_seconds"])
        try:
            result = writers.writer_for(fmt,writers.INDEPENDENT_EDITS).update(previous,chunk,MemoryContext(2048),Recorded())
            return result, consumed
        except MissingDraft:
            return None, consumed

    for index in range(manifest["shards"]):
        data = io.read(origin/"packet"/f"shard-{index:02d}.json")
        with zipfile.ZipFile(origin/"raw"/f"{index:02d}"/"units.zip") as archive:
            for job in data["jobs"]:
                key, fmt = job["context_key"], job["format"]
                group = data["contexts"][key]
                path = "units/"+job["unit_id"]+"/events.jsonl"
                events = [json.loads(line) for line in archive.read(path).splitlines()]
                result, used = run_one(fmt,group["previous"],group["context"],events)
                used_calls += len(used)
                if result is None:
                    unresolved[key] = dict(matched_prefix_calls=len(used))
                    continue
                write = dict(**job,previous_state=group["previous"],state=result.memory,update_events=list(result.events))
                audit_counts.update(guard_accounting(write,used))
                writes.append(write)
    complete = {w["context_key"] for w in writes}
    paired, cases = replay_results({k:labels[k] for k in complete},writes)
    destination.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(writers.__file__, destination/"host-policy.py")
    io.save(destination/"cases.json",cases)
    io.save(destination/"outcome.json",dict(origin=origin.name,version=writers.INDEPENDENT_EDITS,
        utc=study.now(),host_sha256=io.sha(writers.__file__),analysis_sha256=io.sha(__file__),
        completed=len(writes), planned=len(labels), matched_saved_responses=used_calls,
        new_inference_calls=0, unresolved=unresolved, complete_subset_metrics=paired,
        guard_accounting=audit_counts))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Replay v2 host edits offline on the strict guard's measured drafts.")
    parser.add_argument("strict_guard_run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    replay_policy(args.strict_guard_run, args.output)
