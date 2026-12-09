"""Audit the collected checkpoint and write the requested standalone Markdown report."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path.cwd()))
from cohort import NATIVE, TOKENIZER, io, q, runtime, sample
from compare_retention import evidence as evidence_sentences
from offset_checkpoint import FORMATS

ROOT=Path(__file__).resolve().parent


def use(work):
    """Point the report at one checkpoint directory (offset or quote)."""
    global WORK, RESUMED, ARTIFACTS, PACKET, RAW
    WORK=work
    RESUMED=(WORK/"run-resumed").is_dir()
    ARTIFACTS=WORK/("run-resumed" if RESUMED else "run")
    PACKET=WORK/("packet-resumed" if RESUMED else "packet")
    RAW=ARTIFACTS/"raw"


use(ROOT/"offset-checkpoint")
CHECKPOINTS=dict(quote=ROOT/"quote-checkpoint",quote3=ROOT/"quote-checkpoint-v3")


def sealed_step(plan):
    """Replay with the step code sealed in this run's packet, not the working copy."""
    name=plan.get("step_module","offset_checkpoint")
    spec=importlib.util.spec_from_file_location(f"sealed_{name}_{io.sha(PACKET/(name+'.py'))[:12]}",PACKET/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fence(text,language):
    mark="`"*max(3,1+max((len(m) for m in re.findall(r"`+",text)),default=0))
    return f"{mark}{language}\n{text}\n{mark}"


def json_block(obj):
    return fence(json.dumps(obj,indent=2,ensure_ascii=False),"json")


def compare(evidence, facts, field):
    text=[f" {sample.normalized(f[field])} " for f in facts]
    return {s for s in evidence if any(f" {s} " in f for f in text)}


def comparable(unit):
    return dict(unit,attempts=[dict(a,rejections=sorted(a["rejections"],
                key=lambda item:json.dumps(item,sort_keys=True))) for a in unit["attempts"]])


def proof_and_rows(plan):
    packet=PACKET
    source=io.read(packet/"source.json")
    prompt=(packet/"prompt.txt").read_text()
    tok=runtime.cached_tokenizer(TOKENIZER)
    execute_step=sealed_step(plan).execute_step
    records={}
    for pid in plan["roster"]:
        previous=[]
        history=[]
        for step,chunk in enumerate(source[pid]):
            path=RAW/f"unit-{pid}-{step+1:02}.json"
            if not path.exists():
                break
            recorded=io.read(path)
            attempts=iter(recorded["attempts"])
            def replay(request):
                record=next(attempts)
                if request!=record["request"]:
                    raise io.AuditError("teacher request differs from exact prior facts and current chunk")
                return record["output"],record["usage"]
            rebuilt=execute_step(previous,chunk,step,tok,prompt,replay,lambda _:None)
            if comparable(rebuilt)!=comparable(recorded):
                raise io.AuditError("CPU validation replay differs from the saved result")
            for attempt in recorded["attempts"]:
                name=f"attempt-{pid}-{step+1:02}-{attempt['attempt']}.json"
                if io.read(RAW/name)!=attempt:
                    raise io.AuditError("individual attempt receipt differs from its complete unit")
            history.append(recorded)
            # Keep the compiler's insertion order. Saved audit JSON sorts nested
            # keys, while the original model request preserved their order.
            previous=rebuilt["accepted"]
        records[pid]=history
    return source,records,prompt


def retain_table(lines,plan,source,records,native,cohort):
    original=io.read(ROOT/"candidates/chains.json")
    balanced=io.read(ROOT/"retention-comparison-v1/balanced-chains.json")["papers"]
    lines.extend(["## Evidence retention", "",
        "Each cell shows complete evidence sentences found in the final notebook, followed by complete evidence sentences present in its cited spans. The second count can overstate what a paraphrase actually preserves. The same normalization and denominator apply to all three policies. Read these counts as a development diagnostic.",
        "",
        "| Paper | Evidence sentences | Original exact / cited | Original prose / JSON tokens | Revised exact / cited | Revised prose / JSON tokens | Teacher exact / cited | Teacher prose / JSON tokens |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for pid in plan["roster"]:
        items,unmapped=evidence_sentences(native[pid],source[pid])
        cells=[]
        for trace in (original[pid],balanced[pid]):
            state=trace[-1]
            seen=compare(items,state["selected_facts"],"text")
            count=len(seen)
            cells.extend([f"{count} / {count}",f"{state['stored_tokens']['prose']} / {state['stored_tokens']['json']}"])
        if len(records[pid])==len(source[pid]):
            state=records[pid][-1]
            exact=compare(items,state["accepted"],"claim")
            support=compare(items,state["accepted"],"quote")
            cells.extend([f"{len(exact)} / {len(support)}",f"{state['stored_tokens']['prose']} / {state['stored_tokens']['json']}"])
        else:
            cells.extend(["Incomplete","Incomplete"])
        lines.append(f"| `{pid}` {cohort[pid]['title'].replace('|','/')} | {len(items)} | "+" | ".join(cells)+" |")
        if unmapped:
            lines.append(f"<!-- {pid} had {unmapped} float or unmapped evidence items outside the denominator. -->")
    lines.append("")


def span_evidence():
    """After the review report exists, count evidence sentences inside kept source spans."""
    if not (WORK/"REPORT.md").is_file():
        raise io.AuditError("write and review REPORT.md before computing evidence retention")
    plan=io.read(PACKET/"plan.json")
    for relative,receipt in plan["frozen_baselines"].items():
        if io.sha(ROOT/relative)!=receipt:
            raise io.AuditError("baseline changed after freezing")
    source,records,_=proof_and_rows(plan)
    if any(len(records[p])!=len(source[p]) for p in plan["roster"]):
        raise io.AuditError("evidence retention requires every planned update")
    original=io.read(ROOT/"candidates/chains.json")
    balanced=io.read(ROOT/"retention-comparison-v1/balanced-chains.json")["papers"]
    native=sample.load_training(NATIVE)
    cohort=io.read(ROOT/"cohort.json")["papers"]
    lines=["# Evidence retention after target freeze", "",
        f"Computed after `REPORT.md` (sha256 `{io.sha(WORK/'REPORT.md')}`). Each cell counts QASPER evidence "
        "sentences contained in a source span kept in the final notebook. Baseline spans are the stored sentences; "
        "teacher spans are the CPU-located quotes. A contained sentence shows what was cited, not that a paraphrased "
        "claim preserves it. Development diagnostic only: never tune prompts or select rows by it.", "",
        "| Paper | Evidence sentences | Original | Revised | Teacher | Teacher prose / JSON tokens |",
        "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for pid in plan["roster"]:
        items,unmapped=evidence_sentences(native[pid],source[pid])
        state=records[pid][-1]
        cells=[len(compare(items,original[pid][-1]["selected_facts"],"text")),
               len(compare(items,balanced[pid][-1]["selected_facts"],"text")),
               len(compare(items,state["accepted"],"quote"))]
        lines.append(f"| `{pid}` {cohort[pid]['title'].replace('|','/')} | {len(items)} | "
                     +" | ".join(map(str,cells))+f" | {state['stored_tokens']['prose']} / {state['stored_tokens']['json']} |")
        if unmapped:
            lines.append(f"<!-- {pid} had {unmapped} float or unmapped evidence items outside the denominator. -->")
    out=WORK/"EVIDENCE.md"
    with out.open("x") as f:
        f.write("\n".join(lines)+"\n")
    print(out.resolve())


def report(notes):
    plan=io.read(PACKET/"plan.json")
    quote=plan.get("step_module")=="quote_checkpoint"
    for relative,receipt in plan["frozen_baselines"].items():
        if io.sha(ROOT/relative)!=receipt:
            raise io.AuditError("baseline changed after freezing")
    source, records, prompt=proof_and_rows(plan)
    outcome=io.read(RAW/"outcome.json")
    allocation=io.read(ARTIFACTS/"allocation.json")
    original=io.read(WORK/"run/allocation.json") if RESUMED else None
    combined_seconds=allocation["seconds"]+(original["seconds"] if original else 0)
    cohort=io.read(ROOT/"cohort.json")["papers"]
    native=sample.load_training(NATIVE)
    teacher=plan["teacher"]
    unit_count=sum(map(len,records.values()))
    rejections=Counter(r["reason"] for h in records.values() for u in h for a in u["attempts"] for r in a["rejections"])
    attempts=[a for h in records.values() for u in h for a in u["attempts"]]
    requests=[io.read(f) for f in sorted(RAW.glob("request-*.json"))]
    if outcome["complete"] and (len(attempts)!=outcome["teacher_attempts"] or
        [a["request"] for a in attempts]!=[r["messages"] for r in requests]):
        raise io.AuditError("saved teacher request, attempt, and outcome counts do not reconcile")
    empty=sum(u["empty_target"] for h in records.values() for u in h)
    fallbacks=sum(u["prior_fallback"] for h in records.values() for u in h)
    lines=[
        "# QASPER 1,024-token writer teacher checkpoint", "",
        f"Recorded and replayed **{unit_count} of {plan['updates']}** planned updates across {len(records)} frozen training papers. "
        f"Worker completion was `{outcome['complete']}`. The run used {outcome['teacher_attempts']} teacher calls and stopped before training.", "",
        f"Teacher model `{teacher['model']}` at `{teacher['revision']}` with BF16, "
        +(f"seed {teacher['seed']}, temperature {teacher['temperature']}, top-p {teacher['top_p']}, top-k {teacher['top_k']}, "
          if teacher.get("do_sample",True) else "greedy decoding, ")
        +f"thinking disabled, a {teacher['max_input_tokens']:,}-token input cap and a {teacher['max_new_tokens']:,}-token generation cap.", "",
        "## Validator and cost", "",
        f"- {sum(a['proposed'] for a in attempts)} claims proposed across all attempts. Malformed responses have no parseable proposal count.",
        f"- {sum(u['teacher_valid_claims'] for h in records.values() for u in h)} valid prioritized claims on final attempts before packing, "
        f"{sum(len(u['accepted']) for h in records.values() for u in h)} stored claims across updates, and "
        f"{sum(len(u['added']) for h in records.values() for u in h)} newly stored claims.",
        f"- {sum(a['attempt']==2 for a in attempts)} re-prompts, {fallbacks} prior-state fallbacks, and {empty} empty targets."
        +(f" {sum(not u['trainable'] for h in records.values() for u in h)} updates are marked not trainable, and "
          f"{sum(len(a['remapped']) for a in attempts)} restated prior claims were kept by ID."
          +(f" {sum(len(a['appended']) for a in attempts)} valid facts missing from the teacher's priority list were appended at lowest priority."
            if all("appended" in a for a in attempts) else "") if quote else ""),
        f"- {sum(a['usage']['input_tokens'] for a in attempts):,} teacher input tokens and {sum(a['usage']['output_tokens'] for a in attempts):,} generated tokens in replayed units.",
        f"- Verified A10 reservation duration across allocations {combined_seconds:.1f} seconds of "
        f"{plan['allocation_seconds']+plan.get('previous_reservation_seconds',0)} permitted. "
        f"The result-producing worker spent {outcome['worker_seconds']:.1f} seconds.",
        f"- At Modal list rates, the allocation-duration upper estimate is **${combined_seconds*0.00037224:.3f}** for GPU, four vCPUs, and 32 GiB memory. "
        "The estimate excludes storage, egress and account credits. [Modal pricing](https://modal.com/pricing).", "",
        "| Validation rejection | Logged events |", "| --- | ---: |",
    ]
    lines.extend(f"| `{reason}` | {n} |" for reason,n in sorted(rejections.items()))
    lines.extend(["", "A single malformed claim can also trigger an invalid priority reference, so event counts can exceed rejected-claim counts.", ""])
    if (RAW/"smoke.json").is_file():
        smoke=io.read(RAW/"smoke.json")
        row=io.read(RAW/"smoke-selection.json")
        lines.extend(["## A10 LoRA smoke test", "",
            f"Longest row was `{row['article_id']}`, chunk {row['chunk_index']+1}, {row['format']}, with "
            +(f"{row['full_sequence_tokens']:,} combined tokens, padded with repeated answer tokens to "
              if smoke['tokens']!=row['full_sequence_tokens'] else "")
            +f"{smoke['tokens']:,} combined tokens and {smoke['target_tokens']:,} supervised tokens. "
            f"One BF16 forward/backward with gradient checkpointing on {smoke['device']} used "
            f"**{smoke['peak_allocated_bytes']/2**30:.2f} GiB allocated** and "
            f"**{smoke['peak_reserved_bytes']/2**30:.2f} GiB reserved**. "
            f"Loss was {smoke['loss']:.4f}. Base weights were frozen and the run made {smoke['optimizer_steps']} optimizer steps.", ""])
    else:
        lines.extend(["## A10 LoRA smoke test", "", "The smoke test has no completed receipt.", ""])
    if outcome.get("error"):
        lines.extend(["Worker error", "", json_block(outcome["error"]), ""])
    if not quote:
        retain_table(lines,plan,source,records,native,cohort)
    lines.extend(["## Scope and judgment calls", "",
        f"- The original container used {original['seconds']:.1f} seconds downloading and loading weights "
        "before it was stopped. Its receipts contained zero teacher responses. The resumed allocation "
        "retained the prompt, roster and validators and deducted the first allocation from the cap." if original else
        "- All teacher operations used one reserved A10 allocation.",
        *(["- The teacher copies a quote. The CPU locates it (whitespace-tolerant, unique, whole words) and stores the exact source slice and offsets. Numbers and recognized units in each claim must appear in that slice. A located quote does not establish that the claim means what the quote says.",
           "- Sections are aim, data, method, results; alphabetical order equals reading order, so both targets equal the runtime-stored notebooks (sorted JSON) and keep one section order. The top short aim and data facts are protected from budget drops.",
           "- One greedy call per update, no repair. Updates with no valid claims fall back to the prior state and are marked not trainable. Evidence retention is computed separately, after this report, in `EVIDENCE.md`."] if quote else
          ["- The validator uses the exact span offsets delivered by the teacher. It compares numeric expressions and recognized written units verbatim, and logs rejects and priority overflow. Coordinate validity alone cannot establish meaning.",
           "- The two formats share the same ranked fact set and use task, data, method, results order. The JSON targets here use an explicitly ordered serializer. The historical runner alphabetizes JSON keys, so applying this order at deployment would require a versioned renderer.",
           "- CPU replay reproduced the teacher requests, targets, selected facts and rejection contents. The frozen worker iterated missing priority IDs as a set, so their log order could differ across processes. The report preserves the actual logged order for every attempt."]),
        "- The extent of manual semantic review is documented below. Teacher responses and source chunks remain visible in full for review.",
        "", *notes, "", "## Frozen teacher prompt", "", fence(prompt,"text"), "",
        *([] if quote else ["A validation failure triggers at most one repeat of the same inputs with a system reminder to recheck offsets, quantities and IDs.", ""]),
        "## Complete update records", ""])
    for pid,history in records.items():
        for u in history:
            idx=u["index"]
            lines.extend([f"### {pid}, chunk {idx+1}", "",
                "Previous accepted facts", "",json_block(u["prior"]), "",
                "Exact current chunk", "",fence(u["chunk"],"text"), ""])
            for a in u["attempts"]:
                lines.extend([f"Raw teacher response, attempt {a['attempt']}", "",
                    fence(a["output"],"text"), "", "Rejected entries and reasons", "",json_block(a["rejections"]), "",
                    *(["Restated prior claims kept by ID", "", json_block(a["remapped"]), ""] if "remapped" in a else [])])
            lines.extend(["New accepted facts", "",
                          json_block([dict(fact=f,reason="validated_span_and_numbers_then_fit_at_teacher_priority")
                                      for f in u["added"]]), "",
                          "Dropped facts and reasons", "",json_block(u["dropped"]), "",
                          f"Prior-state fallback `{u['prior_fallback']}`. Empty target `{u['empty_target']}`."
                          +(f" Trainable `{u['trainable']}`. Protected floor IDs `{u['protected_ids']}`." if "trainable" in u else ""), ""])
            for row in u["rows"]:
                fmt=row["format"]
                lines.extend([f"{fmt.upper()} target, {u['stored_tokens'][fmt]} stored tokens, {row['full_sequence_tokens']} combined tokens", "",
                              fence(row["target"],"json" if fmt=="json" else "text"),""])
    out=WORK/"REPORT.md"
    with out.open("x") as f:
        f.write("\n".join(lines)+"\n")
    print(out.resolve())


if __name__=="__main__":
    if len(sys.argv)==2:
        report(Path(sys.argv[1]).read_text().splitlines())
    elif len(sys.argv)==3 and sys.argv[1] in CHECKPOINTS:
        use(CHECKPOINTS[sys.argv[1]])
        if sys.argv[2]=="evidence":
            span_evidence()
        else:
            report(Path(sys.argv[2]).read_text().splitlines())
    else:
        sys.exit("usage: offset_report.py HUMAN_REVIEW.md | quote|quote3 HUMAN_REVIEW.md | quote|quote3 evidence")
