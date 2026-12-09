"""Paper-paired budget interactions and sealed evidence/answer review for QASPER."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
import math
from pathlib import Path
import random
from statistics import NormalDist, mean, stdev

from . import evaluation_io as io
from . import longbench_qasper as q


BUDGETS = (2048, 4096, 8192)
FORMATS = ("prose", "json", "recent")
READERS = ("stock", "adapter")
HISTORICAL = Path("artifacts/qasper-budget-pilot/attempt-20261130T210512Z/main-report-005/report.json")


def historical():
    report = io.read(HISTORICAL)
    if report["coverage"]["complete"] is not True or report["is_fake"] is not False:
        raise io.AuditError("Historical estimate requires complete real units")
    groups, identities = defaultdict(dict), set()
    for row in report["rows"]:
        paper, qid, b, f = (row[key] for key in ("article_id", "id", "budget", "condition"))
        if f not in ("prose", "json"):
            continue
        key = (paper, qid, b, f)
        if key in identities or q.grade(row["prediction"], row["answers"])["f1"] != row["f1"]:
            raise io.AuditError("Duplicate or incorrect historical QA score")
        identities.add(key)
        groups[paper, qid][b, f] = 100 * row["f1"]
    per_paper = defaultdict(list)
    for (paper, _), scores in groups.items():
        per_paper[paper].append((scores[8192, "prose"] - scores[8192, "json"])
                                - (scores[2048, "prose"] - scores[2048, "json"]))
    if len(per_paper) != 8 or {len(values) for values in per_paper.values()} != {2}:
        raise io.AuditError("Historical paper or question coverage differs")
    chain_keys = set()
    utilization = {}
    for chain in report["chains"]:
        pid, b, f = chain["article_id"], chain["budget"], chain["format"]
        key = (pid, b, f)
        steps = chain["complete_chain"]
        if (key in chain_keys or len(steps) != chain["planned_updates"]
                or any(s["job"]["chunk_index"] != i or i and s["previous_state"] != steps[i-1]["state"]
                       for i, s in enumerate(steps))):
            raise io.AuditError("Historical chain is incomplete")
        chain_keys.add(key)
        usage = utilization.setdefault(f"{f}/{b}", dict(updates=0, fallbacks=0, final_stored_tokens=[]))
        usage["updates"] += len(steps)
        usage["fallbacks"] += sum("memory_fallback:previous_valid_memory" in s["update_events"] for s in steps)
        usage["final_stored_tokens"].append(steps[-1]["stored_tokens"])
    if chain_keys != set(product(per_paper, BUDGETS, ("prose", "json"))):
        raise io.AuditError("Historical chains do not cover all six cells for every paper")
    paper_values = {pid: mean(vals) for pid, vals in sorted(per_paper.items())}
    sd = stdev(paper_values.values())
    z = NormalDist().inv_cdf(.975) + NormalDist().inv_cdf(.8)
    return dict(source=str(HISTORICAL), source_sha256=io.sha(HISTORICAL),
                frozen_parent_manifest_sha256=report["parent_manifest_sha256"], papers=8, questions=16,
                complete_chains=len(chain_keys), paper_contrasts_pp=paper_values, mean_pp=mean(paper_values.values()),
                sample_sd_pp=sd, proposed_papers=48, threshold_pp=10, alpha_two_sided=.05, power_target=.8,
                approximate_papers_for_10pp=math.ceil((z*sd/10)**2), approximate_mde_at_48_pp=z*sd/math.sqrt(48),
                scope="Historical stock reader and v2 writer, two selected questions per paper. Normal approximation for independent paper means. The new v4 writer, adapter and varying question counts can change variance.",
                writer_by_cell=utilization, aggregate_all_arms_physical_usage=report["physical_usage"],
                aggregate_gpu_wall_seconds=report["aggregate_gpu_wall_seconds"],
                aggregate_audited_unit_seconds=report["audited_unit_end_to_end_seconds"])


def group_contrasts(cells):
    """Each within-question contrast is in F1 points. All arms share the question."""
    values = {}
    for reader in READERS:
        gaps = {}
        for b in BUDGETS:
            for fmt in ("prose", "json"):
                values[f"{reader}/{b}/{fmt}-recent"] = cells[reader, fmt, b] - cells[reader, "recent", b]
            gaps[b] = cells[reader, "prose", b] - cells[reader, "json", b]
            values[f"{reader}/{b}/prose-json"] = gaps[b]
        for low, high in ((2048,4096), (4096,8192), (2048,8192)):
            values[f"{reader}/{high}-{low}/prose-json"] = gaps[high] - gaps[low]
    values["adapter-stock/8192-2048/prose-json"] = (values["adapter/8192-2048/prose-json"]
                                                     - values["stock/8192-2048/prose-json"])
    for f,b in product(FORMATS,BUDGETS):
        values[f"adapter-stock/{b}/{f}"] = cells["adapter",f,b] - cells["stock",f,b]
    return values


def intervals(by_paper, strata, draws=10000):
    """Resample papers within strata while preserving question weighting and paired arms."""
    rng = random.Random(0)
    groups = defaultdict(list)
    for p in sorted(by_paper):
        groups[strata[p]].append(p)
    names = list(next(iter(by_paper.values()))[0])
    sizes = {p: len(rows) for p, rows in by_paper.items()}
    sums = {p: [sum(row[k] for row in rows) for k in names] for p, rows in by_paper.items()}
    estimates = [sum(v)/sum(sizes.values()) for v in zip(*sums.values())]
    samples = [[] for _ in names]
    for _ in range(draws):
        ps = [p for group in groups.values() for p in rng.choices(group,k=len(group))]
        n = sum(sizes[p] for p in ps)
        for i, vals in enumerate(zip(*(sums[p] for p in ps))):
            samples[i].append(sum(vals)/n)
    def percentile(vals, q):
        i = q*(len(vals)-1)
        return vals[math.floor(i)]*(1-i%1) + vals[math.ceil(i)]*(i%1)
    output = {}
    for name, est, sample in zip(names, estimates, samples, strict=True):
        sample.sort()
        output[name] = dict(estimate_pp=est, lower95_pp=percentile(sample,.025), upper95_pp=percentile(sample,.975))
    return output


def load_study(plan_dir, run_dir):
    plan = io.read(plan_dir/"plan.json")
    ev = io.read(run_dir/"evaluation.json")
    if (ev["plan_sha256"] != io.sha(plan_dir/"plan.json") or list(BUDGETS) != plan["budgets"]
            or ev["public_sha256"] != io.sha(run_dir/"packet/public.json") or ev["complete"] is not True):
        raise io.AuditError("Incomplete or mismatched evaluation and frozen plan")
    if any(io.sha(plan_dir/name) != plan["files"][name] for name in ("papers.json","questions.json")):
        raise io.AuditError("Paper or reference file changed after freeze")
    papers = io.read(plan_dir/"papers.json")
    questions = io.read(plan_dir/"questions.json")
    public = io.read(run_dir/"packet/public.json")
    if set(questions) != set(papers) or set(public["contexts"]) != set(papers):
        raise io.AuditError("Question, source and paper inventories differ")
    refs = {(p,r["id"]):r for p,items in questions.items() for r in items}
    if len(refs) != sum(map(len,questions.values())):
        raise io.AuditError("Duplicate question ID in a paper")
    predictions = {}
    for row in ev["predictions"]:
        key = tuple(row[k] for k in ("paper", "qid", "reader", "representation", "budget"))
        if key in predictions:
            raise io.AuditError(f"Duplicate prediction {key}")
        predictions[key] = row
    if set(predictions) != {(*ident,r,f,b) for ident in refs for r,f,b in product(READERS, FORMATS, BUDGETS)}:
        raise io.AuditError("Incomplete paired reader coverage")
    updates = {}
    for row in ev["writer_updates"]:
        key = tuple(row[k] for k in ("paper", "representation", "budget", "chunk_index"))
        if key in updates:
            raise io.AuditError(f"Duplicate writer update {key}")
        updates[key] = row
    expected = {(p,f,b,i) for p,ctx in public["contexts"].items() for f,b in product(("prose","json"),BUDGETS)
                for i in range(len(ctx["chunks"]))}
    if set(updates) != expected:
        raise io.AuditError("Incomplete writer chains")
    for (p,qid,r,f,b),row in predictions.items():
        ctx = public["contexts"][p]
        if f == "recent":
            tail = ctx["tails"][str(b)]
            expected_hash, expected_tokens = q.text_sha(tail["text"]), tail["tokens"]
        else:
            final = updates[p,f,b,len(ctx["chunks"])-1]
            expected_hash, expected_tokens = final["state_sha256"], final["stored_tokens"]
        if row["context_sha256"] != expected_hash:
            raise io.AuditError("Reader did not receive the expected final context")
        tokens = row["context_tokens"]
        if type(tokens) is not int or tokens != expected_tokens or not 0 <= tokens <= b:
            raise io.AuditError("Reader context token count differs or exceeds the budget")
        stock = predictions[p,qid,"stock",f,b]
        if (not isinstance(row.get("prompt_sha256"), str) or len(row["prompt_sha256"]) != 64
                or row["prompt_sha256"] != stock["prompt_sha256"] or row["input_tokens"] != stock["input_tokens"]):
            raise io.AuditError("Paired stock and adapter reader prompts differ or lack a digest")
    return plan, papers, refs, public["contexts"], predictions, updates, ev


def tally_numeric(study, draws=10000):
    _, papers, refs, _, predictions, updates, ev = study
    cells = defaultdict(list)
    by_paper = defaultdict(list)
    usage = defaultdict(Counter)
    numeric_scores = {}
    for (p,qid), item in sorted(refs.items()):
        scores = {}
        for r,f,b in product(READERS, FORMATS, BUDGETS):
            row = predictions[p,qid,r,f,b]
            score = 100*q.grade(row["answer"],item["aliases"])["f1"]
            scores[r,f,b] = numeric_scores[p,qid,r,f,b] = score
            cells[f"{r}/{f}/{b}"].append(score)
            u = usage[f"reader/{r}/{f}/{b}"]
            u["calls"] += 1
            u["literal_unanswerable"] += q.normalize_answer(row["answer"]) == "unanswerable"
            for k in ("input_tokens", "output_tokens", "generation_seconds", "end_to_end_seconds"):
                u[k] += row[k]
        by_paper[p].append(group_contrasts(scores))
    for (_,f,b,_),row in updates.items():
        u = usage[f"writer/{f}/{b}"]
        u["updates"] += 1
        for k in ("calls","repairs","fallback","input_tokens","output_tokens","generation_seconds","end_to_end_seconds"):
            u[k] += row[k]
    contrasts = intervals(by_paper,{p:s["stratum"] for p,s in papers.items()},draws)
    primary = contrasts["adapter/8192-2048/prose-json"]
    return dict(primary=dict(**primary, magnitude_at_least_10pp=abs(primary["estimate_pp"])>=10,
                    interval_entirely_above_plus_10pp=primary["lower95_pp"]>10,
                    interval_entirely_below_minus_10pp=primary["upper95_pp"]< -10,
                    interval_direction=("positive" if primary["lower95_pp"]>0 else
                                        "negative" if primary["upper95_pp"]<0 else "includes_zero")),
                cells={k:dict(questions=len(v),f1=mean(v)) for k,v in sorted(cells.items())},
                contrasts=contrasts, bootstrap=dict(unit="paper within length stratum", weighting="questions",
                    draws=draws,seed=0,interval="percentile; linear interpolation; secondary comparisons descriptive"),
                papers=len(papers), questions=len(refs), accounting=dict(by_arm=usage,
                    evaluation_allocation_seconds=ev["allocation_seconds"],
                    evaluation_reserved_gpu_seconds=ev["reserved_gpu_seconds"])), numeric_scores


def evidence_packet(study, run_dir):
    plan, _, refs, contexts, _, updates, _ = study
    selection = plan["diagnostic_qids"]
    if set(selection) != set(plan["diagnostic_papers"]):
        raise io.AuditError("Diagnostic qids differ from the frozen paper roster")
    questions, cases, paths = {}, {}, {}
    for p, ids in sorted(selection.items()):
        for qid in ids:
            item = refs[p,qid]
            doc = contexts[p]
            tag = io.digest(["budget-review-v1",p,qid])
            questions[tag] = dict(question=item["question"], aliases=item["aliases"], source=doc["context"])
            for f,b in product(FORMATS,BUDGETS):
                notes = []
                if f == "recent":
                    notes.append(doc["tails"][str(b)]["text"])
                else:
                    for i in range(len(doc["chunks"])):
                        row = updates[p,f,b,i]
                        state = io.read(run_dir/"raw"/"units"/row["unit_id"]/"summary.json")["state"]
                        if (q.text_sha(state) != row["state_sha256"]
                                or notes and q.text_sha(notes[-1]) != row["previous_state_sha256"]):
                            raise io.AuditError("Complete diagnostic state chain differs from audited bytes")
                        notes.append(state)
                seq = []
                for note in notes:
                    ident = io.digest([tag,note])
                    cases[ident] = dict(question_key=tag,context=note)
                    seq.append(ident)
                paths[p,qid,f,b] = seq
    packet = dict(version="reader-budget-evidence-v1", questions=questions, cases=dict(sorted(cases.items())))
    return packet, paths


def read_judgments(packet, file):
    data = io.read(file)
    if (not data["reviewer"].strip() or data["packet_sha256"] != io.digest(packet)
            or set(data["cases"]) != set(packet["cases"])):
        raise io.AuditError("Missing reviews or mismatched masked packet")
    if packet["version"] == "reader-budget-evidence-v1":
        if set(data.get("sources", {})) != set(packet["questions"]):
            raise io.AuditError("Every diagnostic question needs a blinded full-paper judgment")
        for key, row in data["sources"].items():
            if (row["status"] not in {"answerable","limited","ambiguous"} or not row["reason"].strip()
                    or not isinstance(row["quotes"],list) or not row["quotes"]
                    or any(not text.strip() or text not in packet["questions"][key]["source"] for text in row["quotes"])):
                raise io.AuditError("Full-paper judgment needs rationale and exact source quotations")
    for key, row in data["cases"].items():
        if not row["reason"].strip():
            raise io.AuditError("Expected a documented judgment")
        if packet["version"] == "reader-budget-evidence-v1":
            text = packet["cases"][key]["context"]
            if (row["support"] not in {"sufficient", "partial", "insufficient", "ambiguous"}
                    or not isinstance(row["quotes"],list)
                    or any(not quote.strip() or quote not in text for quote in row["quotes"])
                    or row["support"] in {"sufficient","partial"} and not row["quotes"]):
                raise io.AuditError("Invalid support label or evidence quote")
        else:
            outcome, assertion = row["outcome"], row["assertion"]
            if (outcome not in {"correct","partial","wrong","abstain","ambiguous"}
                    or assertion not in {"supported","unsupported","none","ambiguous"}
                    or (outcome == "abstain") != (assertion == "none")
                    or q.normalize_answer(packet["cases"][key]["answer"]) == "unanswerable" and outcome != "abstain"):
                raise io.AuditError("Invalid answer review or misclassified explicit abstention")
    return data


def answer_packet(study, ep, paths, judgments):
    predictions = study[4]
    cases, lookup = {}, {}
    for (p,qid,f,b),seq in paths.items():
        for r in READERS:
            key = (p,qid,r,f,b)
            answer = predictions[key]["answer"]
            ident = io.digest([seq[-1],answer])
            context = ep["cases"][seq[-1]]
            cases[ident] = dict(**context,answer=answer,reviewed_support=judgments["cases"][seq[-1]]["support"],
                                source_status=judgments["sources"][context["question_key"]]["status"])
            lookup[key] = ident
    return dict(version="reader-budget-answers-v1", sealed_evidence_sha256=io.digest(judgments),
                questions=ep["questions"], cases=dict(sorted(cases.items()))), lookup


def error_summary(study, paths, evidence, lookup, answers, scores):
    refs, predictions = study[2], study[4]
    counts, examples = defaultdict(Counter), {}
    for key, aid in sorted(lookup.items()):
        p,qid,r,f,b = key
        seq = paths[p,qid,f,b]
        grades = [evidence["cases"][ident]["support"] for ident in seq]
        support = grades[-1]
        source = evidence["sources"][io.digest(["budget-review-v1",p,qid])]
        grade = answers["cases"][aid]
        c = counts[f"{r}/{f}/{b}"]
        c["reviewed"] += 1
        c[f"source_{source['status']}"] += 1
        c[f"context_{support}"] += 1
        c[f"answer_{grade['outcome']}"] += 1
        c[f"assertion_{grade['assertion']}"] += 1
        reasons = []
        if source["status"] == "answerable" and support == "sufficient" and grade["outcome"] != "ambiguous":
            c["sufficient_with_resolved_response"] += 1
            if grade["outcome"] == "abstain":
                c["false_abstentions"] += 1
                reasons.append("false_abstention_with_sufficient_evidence")
            elif grade["outcome"] in {"wrong","partial"}:
                reasons.append("reader_error_with_sufficient_evidence")
        if support == "insufficient" and grade["assertion"] != "ambiguous":
            c["insufficient_with_resolved_assertion"] += 1
            if grade["assertion"] == "unsupported":
                c["unsupported_on_insufficient"] += 1
        if grade["assertion"] == "unsupported":
            reasons.append("unsupported_assertion")
        if f != "recent" and source["status"] == "answerable" and support in {"partial","insufficient"}:
            if "sufficient" in grades[:-1]:
                reasons.append("lost_evidence_by_final_update")
            elif "ambiguous" not in grades:
                reasons.append("never_sufficient")
        for reason in reasons:
            # Hash-ordered example from the complete prespecified diagnostic roster.
            rank = io.digest([reason,*key])
            if reason not in examples or rank < examples[reason]["selection_hash"]:
                examples[reason] = dict(selection_hash=rank,paper=p,qid=qid,reader=r,representation=f,budget=b,
                    question=refs[p,qid]["question"],aliases=refs[p,qid]["aliases"],answer=predictions[key]["answer"],
                    official_f1=scores[key],states=grades,packet_state_ids=seq,answer_review_id=aid,
                    source_review=source,evidence_review=evidence["cases"][seq[-1]],answer_review=grade)
    def ratio(n,d):
        return dict(numerator=n, denominator=d, fraction=n/d if d else None)
    summary = {}
    for arm,c in sorted(counts.items()):
        summary[arm] = dict(counts=dict(c),
            false_abstention=ratio(c["false_abstentions"],c["sufficient_with_resolved_response"]),
            unsupported_on_insufficient=ratio(c["unsupported_on_insufficient"],c["insufficient_with_resolved_assertion"]),
            unsupported_overall=ratio(c["assertion_unsupported"],c["reviewed"]-c["assertion_ambiguous"]))
    source_reviews = {p + "/" + qid: evidence["sources"][io.digest(["budget-review-v1",p,qid])]
                      for p,qid,_,_ in paths}
    return dict(by_arm=summary, examples=examples, source_reviews=source_reviews, evidence_reviewer=evidence["reviewer"],
                answer_reviewer=answers["reviewer"], selection="first SHA-256 per category in prespecified diagnostic cases",
                scope="Subset denominators only. Ambiguous response or assertion judgments excluded from the corresponding rates.")


def markdown(result):
    primary = result["primary"]
    def contrast(v):
        return f'{v["estimate_pp"]:+.2f} [{v["lower95_pp"]:+.2f}, {v["upper95_pp"]:+.2f}]'
    lines = ["# QASPER reader and memory budgets", "",
        f'On {result["questions"]} questions from {result["papers"]} papers, the tuned prose-minus-JSON gap changed by '
        f'{contrast(primary)} F1 points from 2,048 to 8,192 tokens (paired 95% interval).', "",
        "| Reader | Budget | Prose F1 | JSON F1 | Recent F1 | Prose minus JSON [95% CI] |",
        "|---|---:|---:|---:|---:|---:|"]
    for r,b in product(READERS,BUDGETS):
        vals = [result["cells"][f"{r}/{f}/{b}"]["f1"] for f in FORMATS]
        lines.append(f'| {r} | {b:,} | {vals[0]:.2f} | {vals[1]:.2f} | {vals[2]:.2f} | '
                     f'{contrast(result["contrasts"][f"{r}/{b}/prose-json"])} |')
    lines += ["", "## Tuned reader minus stock on identical contexts", "",
              "| Budget | Prose F1 change [95% CI] | JSON F1 change [95% CI] | Recent F1 change [95% CI] |",
              "|---:|---:|---:|---:|"]
    for b in BUDGETS:
        differences = [contrast(result["contrasts"][f"adapter-stock/{b}/{f}"]) for f in FORMATS]
        lines.append(f"| {b:,} | " + " | ".join(differences) + " |")
    lines += ["", "## Prespecified diagnostic questions", "",
              "| Reader, format, budget | False abstentions / source-answerable and sufficient | Unsupported / insufficient | Unsupported / all resolved |",
              "|---|---:|---:|---:|"]
    for arm,row in result["diagnostics"]["by_arm"].items():
        rates = [row[k] for k in ("false_abstention","unsupported_on_insufficient","unsupported_overall")]
        lines.append(f"| {arm} | " + " | ".join(f"{s['numerator']}/{s['denominator']}" for s in rates) + " |")
    lines += ["","A zero denominator indicates no eligible reviewed cases. The JSON contains ambiguous counts and complete chain labels.", "",
              "## Failure cases", ""]
    if not result["diagnostics"]["examples"]:
        lines.append("No prespecified failure category was observed on the reviewed subset.")
    for name,row in sorted(result["diagnostics"]["examples"].items()):
        lines.extend([f"**{name.replace('_',' ')}.** {row['paper']}, {row['reader']}, {row['representation']}, {row['budget']}.",
                      row["question"], "", f"Answer: {row['answer']}", "", row["answer_review"]["reason"], "",
                      row["evidence_review"]["reason"], ""])
    return "\n".join(lines) + "\n"


def run(args):
    if args.action == "historical":
        io.save(args.output, historical())
        return
    study = load_study(args.plan,args.run)
    ep, paths = evidence_packet(study,args.run)
    if args.action == "evidence":
        io.save(args.output,ep)
        print("Packet identity:",io.digest(ep))
        return
    judgments = read_judgments(ep,args.evidence_labels)
    ap, lookup = answer_packet(study,ep,paths,judgments)
    if args.action == "answers":
        io.save(args.output,ap)
        print("Packet identity:",io.digest(ap))
        return
    answers = read_judgments(ap,args.answer_labels)
    result, scores = tally_numeric(study)
    result["diagnostics"] = error_summary(study,paths,judgments,lookup,answers,scores)
    result["diagnostics"]["trajectories"] = [
        dict(paper=p,qid=qid,representation=f,budget=b,states=[
            dict(case_id=k,**judgments["cases"][k]) for k in seq])
        for (p,qid,f,b),seq in sorted(paths.items())]
    result["provenance"] = dict(plan_sha256=io.sha(args.plan/"plan.json"),
        evaluation_sha256=io.sha(args.run/"evaluation.json"), adapter_sha256=study[-1]["adapter_sha256"],
        evidence_review_sha256=io.sha(args.evidence_labels), answer_review_sha256=io.sha(args.answer_labels))
    args.output.mkdir(exist_ok=False)
    io.save(args.output/"metrics.json",result)
    with (args.output/"report.md").open("x") as f:
        f.write(markdown(result))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action",required=True)
    actions.add_parser("historical",help="recover the v2 planning contrast").add_argument("output",type=Path)
    for action in ("evidence","answers","report"):
        parser = actions.add_parser(action)
        parser.add_argument("plan",type=Path)
        parser.add_argument("run",type=Path)
        if action in ("answers","report"):
            parser.add_argument("evidence_labels",type=Path)
        if action == "report":
            parser.add_argument("answer_labels",type=Path)
        parser.add_argument("output",type=Path)
    run(cli.parse_args())
