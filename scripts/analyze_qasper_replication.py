"""Read-only scoring and chain audit for the fixed QASPER writer replication."""
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import string
from statistics import mean, median
from tempfile import TemporaryDirectory
import unicodedata
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_pilot_report as reporting
from game_memory import qasper_replication as study


def rescore_upstream(scores, gold):
    """Replay the pinned English functions without importing unrelated benchmark dependencies."""
    path=Path("data/longbench-qasper-memory-a10-v1/upstream/metrics.py")
    tree=ast.parse(path.read_text())
    functions=[node for node in tree.body if isinstance(node,ast.FunctionDef)
               and node.name in {"normalize_answer","f1_score","qa_f1_score"}]
    scope=dict(re=re,string=string,Counter=Counter)
    exec(compile(ast.Module(body=functions,type_ignores=[]),str(path),"exec"),scope)
    count=0
    for identity, arms in scores.items():
        for row in arms.values():
            expected=max(scope["qa_f1_score"](row["prediction"],alias) for alias in gold[identity]["answers"])
            if abs(expected-row["f1"])>1e-14:
                raise io.AuditError("upstream alias-max F1 differs")
            count+=1
    return dict(predictions=count, mismatches=0, upstream_metrics_sha256=io.sha(path))


def words(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())


def leaves(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from leaves(item)
    elif isinstance(value, list):
        for item in value:
            yield from leaves(item)
    else:
        yield str(value)


def mentions(state, fmt, aliases):
    """Whole token sequences in prose or individual JSON keys/values, without joining fields."""
    pieces = list(leaves(json.loads(state))) if fmt == "json" else [state]
    rendered = [" " + " ".join(words(piece)) + " " for piece in pieces]
    return any(" " + " ".join(words(alias)) + " " in text
               for alias in aliases if words(alias) for text in rendered)


def verified_block(root, number, tok, protocol=study):
    block, data = protocol.read_block(root, number)
    receipt = io.read(block/"complete.json")
    path = block/receipt["archive"]
    if io.sha(path) != receipt["sha256"]:
        raise io.AuditError("changed raw archive")
    expected = {j["unit_id"] for j in data["jobs"]}
    files = ("summary.json", "events.jsonl", "completion.json", "assessments.jsonl", "writes.jsonl")
    allowed = {f"units/{unit}/{name}" for unit in expected for name in files}
    with TemporaryDirectory() as temp, zipfile.ZipFile(path) as archive:
        if set(archive.namelist()) != allowed or len(archive.namelist()) != len(allowed):
            raise io.AuditError("missing/duplicate/unexpected archive member")
        archive.extractall(temp)
        summaries, writes, responses = protocol.audit(data, Path(temp)/"units", tok)
    expenses, timings = [], {}
    for packet in sorted(block.glob("block-*-part-*")):
        rec = io.read(packet/"budget-reconciled.json")
        result = rec["outcome"]
        ref = io.read(packet/"app-reference.json")
        stop = [io.read(p) for p in packet.glob("shutdown-*/verified.json")]
        proof = next(p for p in stop if p["app_id"] == ref["app_id"] and p["state"] == "stopped" and p["tasks"] == 0)
        if result["exit_status"] and not study.wrong_gpu_before_inference(packet):
            raise io.AuditError("unexplained failed worker")
        for row in result.get("unit_timings", []):
            if row["unit_id"] in timings:
                raise io.AuditError("duplicate physical completion")
            timings[row["unit_id"]] = row["end_to_end_seconds"]
        expenses.append(dict(packet=packet.name,app_id=ref["app_id"],state=proof["state"],live_tasks=proof["tasks"],
            charged_seconds=rec["charged_seconds"],worker_seconds=rec["worker_seconds"],calls=result["delegated_calls"],
            start=io.read(packet/"budget-reservation.json")["reserved_utc"],stop=proof["service_stopped_utc"],
            exit_status=result["exit_status"]))
    if expected != set(timings) or len(responses) != sum(a["calls"] for a in expenses):
        raise io.AuditError("physical generation/unit accounting differs")
    return data, summaries, writes, responses, expenses, timings


def score_cohort(ids, scores, sample, conditions):
    """The two questions weigh equally within each article and all conditions stay paired."""
    by_article = {}
    for identity in sorted(ids):
        questions = sample["eligible_pool"][identity]["questions"]
        by_article[identity] = {c:mean(scores[x["id"]][c]["f1"] for x in questions)*100 for c in conditions}
    metrics = {c:{m:100*mean(scores[x["id"]][c][m] for a in ids
                              for x in sample["eligible_pool"][a]["questions"])
                  for m in ("f1", "exact_match")} for c in conditions}
    values = {c:{i:row[c] for i,row in by_article.items()} for c in conditions}
    contrasts = [("json","prose")]
    if "recent_text" in conditions:
        contrasts.extend([("prose","recent_text"),("json","recent_text"),("full_article","prose"),
                          ("full_article","json"),("recent_text","no_context")])
    for left,right in contrasts:
        values[left+"-minus-"+right] = {i:row[left]-row[right] for i,row in by_article.items()}
    strata = {i:sample["eligible_pool"][i]["stratum"] for i in sorted(ids)}
    intervals = reporting.paired_bootstrap(values, strata, resamples=10000,seed=0)
    for name, interval in intervals.items():
        interval.update(estimate=mean(values[name].values()),
                        interpretation=f"Conditional on {len(ids)} eligible articles and their two selected questions.")
    halves = {}
    for position, label in enumerate(("early", "late")):
        halves[label] = {c:100*mean(scores[sample["eligible_pool"][i]["questions"][position]["id"]][c]["f1"]
                                   for i in ids) for c in conditions}
    return dict(articles=len(ids),questions=2*len(ids),strata=dict(Counter(strata.values())),
                metrics=metrics,paired_intervals=intervals,by_evidence_half_f1=halves,article_f1=by_article)


def inspect_chain(item, fmt, writes, scores):
    ordered = sorted(writes, key=lambda w:w["chunk_index"])
    if [w["chunk_index"] for w in ordered] != list(range(len(item["chunks"]))):
        raise io.AuditError("incomplete notebook chain")
    last = "{}" if fmt == "json" else ""
    steps, end = [], 0
    for write, chunk in zip(ordered, item["chunks"], strict=True):
        end += len(chunk)
        fallback = "memory_fallback:previous_valid_memory" in write["update_events"]
        if write["previous_state"] != last or (fallback and write["state"] != last):
            raise io.AuditError("broken predecessor or fallback")
        accepted_unchanged = not fallback and write["state"] == last
        last = write["state"]
        checks = [json.loads(e.split(":",1)[1]) for e in write["update_events"] if e.startswith("notebook_check:")]
        steps.append(dict(unit_id=write["unit_id"], chunk_index=write["chunk_index"], state=last,
            tokens=write["stored_tokens"], fallback=fallback, accepted_unchanged=accepted_unchanged, checks=checks,source_end=end,
            aliases_present={x["id"]:mentions(last, fmt, x["answers"]) for x in item["questions"]}))
    traces = []
    for question in item["questions"]:
        identity = question["id"]
        seen = [s["aliases_present"][identity] for s in steps]
        ev = question["evidence"]
        anchor_end = ev["answer_start"]+len(question["answers"][0])
        source_chunk = next(s["chunk_index"] for s in steps if s["source_end"] >= anchor_end)
        traces.append(dict(id=identity, question=question["input"], aliases=question["answers"],
            annotated_source_chunk=source_chunk, evidence=item["context"][ev["start"]:ev["end"]],
            alias_in_steps=seen, final_alias=seen[-1], ever_then_absent=any(seen) and not seen[-1],
            reader=scores[identity][fmt]))
    return dict(article_id=item["article_id"], title=item["title"], stratum=item["stratum"],format=fmt,
                steps=steps, questions=traces)


def operational(chains):
    result = {}
    for fmt in ("prose","json"):
        subset = [c for c in chains if c["format"] == fmt]
        steps = [s for c in subset for s in c["steps"]]
        questions = [x for c in subset for x in c["questions"]]
        checks = [v for s in steps for v in s["checks"]]
        by_mention = {}
        for present in (True, False):
            group = [x["reader"] for x in questions if x["final_alias"] == present]
            by_mention["present" if present else "absent"] = dict(questions=len(group),
                f1=100*mean(r["f1"] for r in group) if group else None,
                exact_matches=sum(r["exact_match"] for r in group),
                explicit_abstentions=sum(q.normalize_answer(r["prediction"])=="unanswerable" for r in group))
        result[fmt] = dict(chains=len(subset),updates=len(steps),checks=len(checks),
            first_pass_accepts=sum(s["checks"][0]["valid"] for s in steps), fallbacks=sum(s["fallback"] for s in steps),
            recovery_on_third=sum(len(s["checks"])==3 and not s["fallback"] for s in steps),
            accepted_unchanged=sum(s["accepted_unchanged"] for s in steps),
            empty_final=sum(c["steps"][-1]["state"] == ("{}" if fmt=="json" else "") for c in subset),
            median_final_tokens=median(c["steps"][-1]["tokens"] for c in subset),
            attempts_by_decision=dict(Counter((c["reason"] or "accepted").split(":")[0] for c in checks)),
            final_update_stale=sum(c["steps"][-1]["fallback"] for c in subset),
            max_stored_tokens=max(s["tokens"] for s in steps),median_stored_tokens=median(s["tokens"] for s in steps),
            final_alias_present=sum(x["final_alias"] for x in questions),
            alias_ever_then_absent=sum(x["ever_then_absent"] for x in questions),
            alias_never_seen=sum(not any(x["alias_in_steps"]) for x in questions),
            reader_by_final_literal_alias=by_mention)
    return result


def citation_sensitivity(ids, sample, scores, conditions):
    """Secondary diagnostic for dataset citation placeholders included in a gold span."""
    questions=[x for identity in ids for x in sample["eligible_pool"][identity]["questions"]]
    marker=re.compile(r"\bBIBREF\d+\b",re.IGNORECASE)
    affected=[x["id"] for x in questions if any(marker.search(a) for a in x["answers"])]
    def strip(text):
        return marker.sub(" ",text)
    values={}
    for c in conditions:
        grades=[q.grade(strip(scores[x["id"]][c]["prediction"]),[strip(a) for a in x["answers"]]) for x in questions]
        values[c]={m:100*mean(g[m] for g in grades) for m in ("f1","exact_match")}
    return dict(affected_gold_questions=affected, stripped_scores=values)


def analyze(root, tok, output):
    master = io.read(root/"manifest.json")
    sample = io.read(root/"private-sample.json")
    old = set(sample["selected_ids"])
    pool = sample["eligible_pool"]
    fresh = set(pool)-old
    all_summaries, all_writes, responses, allocations = [], [], [], []
    questions, times, covered = {}, {}, set()
    for index in range(study.BLOCKS):
        data, summaries, writes, calls, expenses, timings = verified_block(root, index, tok)
        ids = {g["article_id"] for g in data["contexts"].values()}
        if ids & covered or ids & old != {data["development_article"]}:
            raise io.AuditError("overlapping partitions or changing cohorts")
        for key, group in data["contexts"].items():
            item = pool[group["article_id"]]
            if item["source_sha256"] != key or item["chunks"] != group["chunks"]:
                raise io.AuditError("source differs from frozen original QASPER sample")
            for i, x in zip(group["row_indices"], item["questions"], strict=True):
                if data["questions"][i] != dict(id=x["id"], input=x["input"], context_key=key):
                    raise io.AuditError("original question identity differs")
        covered.update(ids)
        for s in summaries:
            j = s["job"]
            if j["kind"] == "reader":
                questions[j["unit_id"]] = data["questions"][j["question_index"]]["id"]
        all_summaries.extend(summaries)
        all_writes.extend(writes)
        responses.extend(calls)
        allocations.extend(expenses)
        times.update(timings)
    if covered != set(pool) or len(fresh)!=40 or len(old)!=8 or len(all_writes)!=308 or len(questions)!=432:
        raise io.AuditError("incomplete study denominator")
    gold = {x["id"]:x for item in pool.values() for x in item["questions"]}
    scores = defaultdict(dict)
    for s in all_summaries:
        job=s["job"]
        if job["kind"]=="reader":
            identity,condition=questions[job["unit_id"]],job["condition"]
            if condition in scores[identity]:
                raise io.AuditError("duplicate reader answer")
            scores[identity][condition]=dict(prediction=s["answer"],unit_id=job["unit_id"],
                                              **q.grade(s["answer"],gold[identity]["answers"]))
    for article in covered:
        expected = {"prose","json"} if article in old else set(q.CONDITIONS)
        if any(set(scores[x["id"]])!=expected for x in pool[article]["questions"]):
            raise io.AuditError("incomplete scoring arms for an original question")
    chains = [inspect_chain(pool[i], fmt, [w for w in all_writes if w["article_id"]==i and w["format"]==fmt], scores)
              for i in sorted(covered) for fmt in ("prose","json")]
    report = dict(manifest_sha256=master["manifest_sha256"],analysis_sha256=io.sha(__file__),
        complete=True,gpu=q.GPU,stored_token_limit=2048,units=len(all_summaries),generations=len(responses),
        upstream_scoring=rescore_upstream(scores,gold),
        fresh=score_cohort(sorted(fresh),scores,sample,q.CONDITIONS),
        development=score_cohort(sorted(old),scores,sample,("prose","json")))
    usage = {}
    for name, ids in (("fresh",fresh),("development",old)):
        report[name]["writer"] = operational([c for c in chains if c["article_id"] in ids])
        conditions=q.CONDITIONS if name=="fresh" else ("prose","json")
        report[name]["citation_sensitivity"]=citation_sensitivity(sorted(ids),sample,scores,conditions)
        usage[name] = {}
        for kind in ("writer","reader"):
            for arm in (("prose","json") if kind=="writer" or name=="development" else q.CONDITIONS):
                jobs = [s["job"] for s in all_summaries if s["job"]["kind"]==kind and s["job"]["article_id"] in ids
                        and s["job"].get("format",s["job"].get("condition"))==arm]
                unit_ids={j["unit_id"] for j in jobs}
                usage[name][f"{arm}/{kind}"]=dict(units=len(jobs),unit_seconds=sum(times[i] for i in unit_ids),
                    **reporting.usage([r for r in responses if r["unit_id"] in unit_ids]))
    start=min(datetime.fromisoformat(a["start"]) for a in allocations)
    stop=max(datetime.fromisoformat(a["stop"]) for a in allocations)
    report["usage"]=dict(total=reporting.usage(responses),by_cohort=usage,
        concurrent_run_wall_seconds=(stop-start).total_seconds(),
        total_unit_seconds=sum(times.values()),total_charged_allocation_seconds=sum(a["charged_seconds"] for a in allocations))
    chosen = [min(i for i in fresh if pool[i]["stratum"]==s) for s in sorted({pool[i]["stratum"] for i in fresh})]
    output.mkdir(parents=True,exist_ok=False)
    io.save(output/"metrics.json",report)
    io.save(output/"questions.json",scores)
    io.save(output/"chains.json",chains)
    io.save(output/"allocations.json",allocations)
    io.save(output/"qualitative-cases.json",[c for c in chains if c["article_id"] in chosen])
    return report


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--tokenizer",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=analyze(args.root,q.runtime.cached_tokenizer(args.tokenizer),args.output)
    print(json.dumps(dict(fresh=result["fresh"]["metrics"], primary=result["fresh"]["paired_intervals"]["json-minus-prose"],
                          units=result["units"],generations=result["generations"])))
