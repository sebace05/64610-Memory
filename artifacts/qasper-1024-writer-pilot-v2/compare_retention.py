"""Compare two deterministic selectors on a fixed corpus. No model calls."""
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import random
import re
from statistics import mean

from build import BUDGET, FORMATS, check_target, decode, extracts, full_tokens, grouped, render, verify_source
from cohort import ROOT, TOKENIZER, NATIVE, io, q, runtime, sample

OUT = ROOT / "retention-comparison-v1"
CANDIDATES = ROOT / "candidates"
VARIANT = "balanced-context-slots-v1"
POINTER = re.compile(r"\b(?:given|listed|reported|presented|summari[sz]ed|described|shown|illustrated|detailed|provided|depicted)\s+(?:below\s+|above\s+)?in\s+(?:(?:the|our)\s+)?(?:tab\.?|table|fig\.?|figure|appendix)\b", re.I)
COUNTABLE = re.compile(r"\b(?:datasets?|corpora|corpus|questions?|images?|documents?|instances?|examples?|reviews?|sentences?|samples?|tokens?|speakers?|annotators?)\b", re.I)
DATA = re.compile(r"\b(?:datasets?|corpus|corpora|benchmarks?|annotation|train(?:ing)? set|test set|validation set)\b", re.I)
CONTRIBUTION = re.compile(r"\b(?:we|this (?:work|paper|study))\s+(?:have\s+)?(?:address|aim|focus|introduce|investigate|present|propose|study|show|develop|provide|build|construct|release|consider)\w*\b", re.I)
METHOD = re.compile(r"\b(?:architecture|model|representation|algorithm|method|framework|retrieval|encoder|decoder|train(?:ed|ing)?|loss|we use)\b", re.I)
RESULT = re.compile(r"\b(?:F1|F-score|accuracy|precision|recall|perplexity|BLEU|ROUGE|WER|scores?|outperform|error rates?|improv(?:es?|ed|ement))\b", re.I)
DIGITS = re.compile(r"(?<!\w)\d+(?:[.,]\d+)*(?:%|\s*(?:million|thousand))?(?!\w)", re.I)
REFERENCE = re.compile(r"\b(?:tab\.?|table|fig\.?|figure|appendix|section)\s*[A-Z]?\s*\d+(?:[.-]\d+)*\b", re.I)
ABBREVIATION = re.compile(r"\b(?:e\.g\.|i\.e\.|et al\.|Fig\.|Tab\.|vs\.|cf\.)\s*$", re.I)
FRAGMENT = re.compile(r"^(?:Then|Next|We also|In addition|As mentioned|For this reason|In contrast)\b")


def usable(fact, chunk):
    text = fact["text"]
    before = chunk[max(0, fact["start"]-24):fact["start"]]
    if ABBREVIATION.search(before) or text.count("(") != text.count(")") or FRAGMENT.search(text):
        return False
    if POINTER.search(text) and not DIGITS.search(REFERENCE.sub("", text)):
        return False
    return True


def scores(fact):
    t = fact["text"]
    g = fact["group"]
    numbers = len(DIGITS.findall(REFERENCE.sub("", t)))
    return {
        "task": 3 * (g == "overview") + 2 * bool(CONTRIBUTION.search(t)) + bool(re.search(r"\b(task|problem|challenge|objective)\b", t, re.I)),
        "data": 2 * (g == "data") + 2 * bool(DATA.search(t)) + 3 * bool(numbers and COUNTABLE.search(t)),
        "method": 3 * (g == "methods") + 2 * bool(METHOD.search(t)) + bool(CONTRIBUTION.search(t)),
        "result": 3 * (g == "results") + 2 * bool(RESULT.search(t)) + bool(numbers and RESULT.search(t)),
    }


def render_aligned(facts, fmt):
    if fmt == "json":
        return render(facts, fmt)
    return "\n".join(line for group, values in sorted(grouped(facts).items())
                     for line in [f"[{group.capitalize()}]", *(f"- {text}" for text in values)])


def fits(facts, count, cap):
    return all(count(render_aligned(facts, fmt)) <= cap for fmt in FORMATS)


def packed(records, count):
    ratings = {f["id"]: scores(f) for f in records}
    chosen, ids = [], set()

    def add(fact, cap):
        if fact["id"] in ids or not fits([*chosen, fact], count, cap):
            return False
        ids.add(fact["id"])
        chosen.append(fact)
        return True

    # Reserve up to half the common budget for at most two useful facts per role.
    # Round robin gives the main result a chance before a second fact of any type.
    by_role = {
        role: sorted((f for f in records if ratings[f["id"]][role] >= minimum),
                     key=lambda f: (-ratings[f["id"]][role], len(f["text"]), f["chunk_index"], f["start"]))
        for role, minimum in (("task",4), ("data",4), ("method",4), ("result",4))
    }
    for _ in range(2):
        for options in by_role.values():
            for f in options:
                if add(f, BUDGET//2):
                    break

    ranked = sorted(records, key=lambda f: (-max(ratings[f["id"]].values()),
                                            len(f["text"]), f["chunk_index"], f["start"]))
    for f in ranked:
        if f["group"]=="results" and not fits([v for v in [*chosen, f] if v["group"]=="results"],count,BUDGET//2):
            continue
        add(f, BUDGET)
    # Use any remaining space. The core facts have already been packed.
    for f in ranked:
        add(f, BUDGET)
    return chosen


def replay(item, tok, count):
    chunks = item["chunks"]
    previous, history = [], []
    for i, new in enumerate(extracts(chunks)[k] for k in range(len(chunks))):
        new = [r for r in new if usable(r,chunks[i])]
        available = list({f["text"]: f for f in reversed(previous + new)}.values())
        selected = packed(available, count)
        values = {fmt: render_aligned(selected,fmt) for fmt in FORMATS}
        check_target(selected,values,count)
        if list(decode(values["prose"],"prose")) != list(decode(values["json"],"json")):
            raise io.AuditError("format section order differs")
        visible = {r["id"] for r in previous+new}
        for r in selected:
            verify_source(chunks,r,i)
            if r["id"] not in visible:
                raise io.AuditError("fact restored from hidden history")
        history.append(dict(index=i, selected_facts=selected,
            removed_prior_ids=sorted({f["id"] for f in previous}-{f["id"] for f in selected}),
            stored_tokens={fmt:count(values[fmt]) for fmt in FORMATS},
            full_sequence_tokens={fmt:full_tokens(tok,dict(format=fmt,previous=render_aligned(previous,fmt),
                chunk=chunks[i],target=values[fmt])) for fmt in FORMATS},
            target_sha256={fmt:q.text_sha(values[fmt]) for fmt in FORMATS}))
        previous = selected
    return history


def build():
    frozen = io.read(ROOT/"cohort.json")
    manifest = io.read(CANDIDATES/"manifest.json")
    if io.sha(ROOT/"cohort.json") != manifest["source_cohort_sha256"]:
        raise io.AuditError("corpus differs from the archived baseline")
    tok = runtime.cached_tokenizer(TOKENIZER)
    count = lambda s:len(tok.encode(s,add_special_tokens=False))
    histories = {pid:replay(p,tok,count) for pid,p in frozen["papers"].items()}
    receipt = dict(variant=VARIANT, cohort_sha256=io.sha(ROOT/"cohort.json"),
                   policy_source_sha256=io.sha(Path(__file__)), papers=histories,
                   maximum_full_sequence_tokens=max(x for h in histories.values() for s in h for x in s["full_sequence_tokens"].values()))
    io.save(OUT/"balanced-chains.json",receipt)
    print(f"Replayed {len(histories)} entire papers before reading QA annotations.", flush=True)


def evidence(article, chunks):
    source = "".join(chunks)
    # Each QASPER evidence item can be a paragraph. This split avoids counting an
    # abbreviation as a full sentence and is shared by both policy arms.
    items = set()
    unmapped = set()
    for qa in article["qas"]:
        for annotated in qa["answers"]:
            answer = annotated["answer"]
            if answer["unanswerable"]:
                continue
            for span in answer["evidence"]:
                if not span.strip():
                    continue
                if span.startswith("FLOAT SELECTED") or span not in source:
                    unmapped.add(span)
                    continue
                start = 0
                for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z])",span):
                    if ABBREVIATION.search(span[max(start,m.start()-12):m.end()]):
                        continue
                    sentence = sample.normalized(span[start:m.start()])
                    if len(sentence.split()) >= 3:
                        items.add(sentence)
                    start = m.end()
                sentence = sample.normalized(span[start:])
                if len(sentence.split()) >= 3:
                    items.add(sentence)
    return items, len(unmapped)


def counts(history, items):
    final = {sample.normalized(f["text"]) for f in history[-1]["selected_facts"]}
    ever = {sample.normalized(f["text"]) for s in history for f in s["selected_facts"]}
    return dict(evidence_total=len(items), final_match=len(final & items), ever_match=len(ever & items),
        later_lost=len((ever-final) & items), never_kept=len(items-ever),
        final_groups=dict(Counter(f["group"] for f in history[-1]["selected_facts"])),
        final_source_claims=len(final))


def summarize(rows):
    with_items = [r for r in rows if r["v2"]["evidence_total"]]
    summary = dict(papers=len(rows), papers_with_mapped_evidence=len(with_items),
                   unmapped_evidence_items=sum(r["unmapped_items"] for r in rows))
    for key in ("v2","balanced"):
        v = [r[key] for r in with_items]
        summary[key] = dict(
            exact_sentences=sum(x["final_match"] for x in v), evidence_sentences=sum(x["evidence_total"] for x in v),
            paper_macro_fraction=mean(x["final_match"]/x["evidence_total"] for x in v),
            ever_kept=sum(x["ever_match"] for x in v), later_lost=sum(x["later_lost"] for x in v),
            never_kept=sum(x["never_kept"] for x in v),
            papers_only_results=sum(set(r[key]["final_groups"])=={"results"} for r in rows),
            papers_with_overview=sum("overview" in r[key]["final_groups"] for r in rows),
            papers_with_data=sum("data" in r[key]["final_groups"] for r in rows))
    paired = [(r["balanced"]["final_match"]-r["v2"]["final_match"])/r["v2"]["evidence_total"] for r in with_items]
    rng = random.Random(0)
    dist = sorted(mean(rng.choices(paired,k=len(paired))) for _ in range(10000))
    summary["delta_macro"] = mean(paired)
    summary["paired_paper_interval_95"] = [dist[249],dist[9749]]
    return summary


def evaluate():
    frozen = io.read(ROOT/"cohort.json")
    original_manifest = io.read(CANDIDATES/"manifest.json")
    original = io.read(CANDIDATES/"chains.json")
    revised = io.read(OUT/"balanced-chains.json")
    if (io.sha(CANDIDATES/"chains.json") != original_manifest["files"]["chains.json"] or
        io.sha(ROOT/"cohort.json") != revised["cohort_sha256"]):
        raise io.AuditError("policy artifacts do not share the frozen cohort")
    native = sample.load_training(NATIVE)
    rows = {}
    for pid,p in frozen["papers"].items():
        units, unmapped = evidence(native[pid],p["chunks"])
        rows[pid] = dict(split=p["split"], chunk_count=len(p["chunks"]), unmapped_items=unmapped,
            v2=counts(original[pid],units), balanced=counts(revised["papers"][pid],units))
    receipts = dict(policy=VARIANT, paired_seed=0, paired_resamples=10000,
        archived_trace_sha256=io.sha(CANDIDATES/"chains.json"),
        balanced_trace_sha256=io.sha(OUT/"balanced-chains.json"),
        metric="exact normalized evidence sentence represented by a final selected fact",
        cohorts={split:summarize([v for v in rows.values() if v["split"]==split]) for split in ("train","validation")},
        by_paper=rows)
    io.save(OUT/"evidence-report.json",receipts)
    print(json.dumps(receipts["cohorts"],indent=2))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["build"]:
        build()
    elif sys.argv[1:] == ["evaluate"]:
        evaluate()
    else:
        sys.exit("usage: compare_retention.py build|evaluate")
