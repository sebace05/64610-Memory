"""High-recall source-only review queue for native QASPER training and validation."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path.cwd()))
from screen import (ROOT, NATIVE, RELEASE, EXACT_QUANTITY, NUMERIC_AS_ENTITY,
                    EXPLAIN, EXPLANATION_REFERENCE, CITATIONS, DIGITS,
                    anchors, quantities, exclusion_index)
from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory import qasper_pilot_sample as sample, model_runtime as runtime
from game_memory.qasper_reader_finetune import DEV_SHA
from scripts.qasper_notebook_diagnosis import reference_answers
from scripts.qasper_reader_rows import RESERVED, SCROLLS

NUMERIC_WORDING = re.compile(r"\b(?:counts?|values?|compare[ds]?|comparisons?|performance|statistic\w*|hours?|times?|scores?|runtime|length|largest|smallest|highest|lowest|differences?|ratios?|balanced|rates?|thresholds?|statistics|mean|average|median|cost|amount|frequency)\b", re.I)


def classify(row, source):
    try:
        ref, kind = reference_answers(row)
    except ValueError:
        return None
    if {"unanswerable", "yes_no"}.intersection(kind.split("/")):
        return None
    question = row["question"].strip()
    reftext = " ".join(ref)
    if not question:
        return None
    explicit = EXACT_QUANTITY.search(question)
    has_digits = any(re.search(DIGITS, CITATIONS.sub("", a)) for a in ref)
    if explicit or (has_digits and NUMERIC_WORDING.search(question)):
        label = "numeric"
    elif EXPLAIN.search(question) or (len(sample.normalized(reftext).split()) >= 6 and EXPLANATION_REFERENCE.search(reftext)):
        label = "explanation"
    elif has_digits:
        label = "numeric_review"
    else:
        return None
    provided = {e for ann in row["answers"] for e in ann["answer"]["evidence"] if e.strip()}
    exact = anchors(source, provided)
    passages = "\n".join(source[a:b] for a,b in exact)
    numbers = [quantities(text) for text in ref]
    matched = bool(passages and all(x and x <= quantities(passages) for x in numbers))
    return dict(question=question, id=row["question_id"], aliases=ref,label=label, exact=exact,
                all_quantities_in_exact=matched, quantities_in_source=bool(all(x and x<=quantities(source) for x in numbers)),
                has_float_annotation=any(x.startswith("FLOAT SELECTED") for x in provided),
                evidence=list(sorted(provided)))


def reconcile_protection(candidates):
    reserved = io.read(RESERVED)
    if io.sha(SCROLLS) != reserved["archive_sha256"]:
        raise io.AuditError("protected archive identity changed")
    requested = {qid for item in candidates.values() for qid in item["qids"]}
    recovered = defaultdict(list)
    with ZipFile(SCROLLS) as archive:
        for member in ("qasper/train.jsonl", "qasper/validation.jsonl"):
            with archive.open(member) as document:
                for line in document:
                    row = json.loads(line)
                    if row["id"] in requested:
                        body = q.text_sha(sample.normalized(row["input"].split("\n\n", 1)[1]))
                        recovered[row["id"]].append(body)
    reasons = {}
    for paper, item in candidates.items():
        matches = [recovered[qid] for qid in item["qids"]]
        bodies = {body for entry in matches for body in entry}
        if any(b in reserved["papers"] for b in bodies):
            reasons[paper] = "reserved_body_overlap"
        elif not all(len(set(entry)) == 1 for entry in matches) or len(bodies) != 1:
            reasons[paper] = "incomplete_or_non_unique_development_identity"
        else:
            item["scrolls_body_sha256"] = next(iter(bodies))
    by_body = defaultdict(list)
    for paper, item in candidates.items():
        if paper not in reasons:
            by_body[item["scrolls_body_sha256"]].append(paper)
    for papers in by_body.values():
        if len(papers)>1:
            reasons.update(dict.fromkeys(papers,"duplicate_development_body"))
    return reasons


def scout():
    native = sample.load_training(NATIVE)
    dev_path=NATIVE.with_name("qasper-dev-v0.3.json")
    if io.sha(dev_path)!=DEV_SHA:
        raise io.AuditError("native validation dataset hash differs")
    dev=io.read(dev_path)
    assert not native.keys()&dev.keys()
    excluded, held, titles, exact, bodies, long_anchors, _=exclusion_index(native,dev)
    released,_=q.load_release(RELEASE,real=True)
    benchmark=[dict(normalized_context=x) for x in {sample.normalized(r["context"]) for r in released}]
    all_candidates={}
    for name, data in (("train",native),("validation",dev)):
        counts=Counter()
        for pid,a in sorted(data.items()):
            if pid in excluded:
                counts["prior_paper"]+=1
                continue
            qids=[r["question_id"] for r in a["qas"]]
            if len(qids)<2 or len(qids)!=len(set(qids)) or held.intersection(qids):
                counts["question_overlap_or_too_few"]+=1
                continue
            src,pars=sample.render_article(a)
            candidates=[x for row in a["qas"] if (x:=classify(row,src))]
            labels=Counter(x["label"] for x in candidates)
            if not labels["explanation"] or not labels["numeric"]+labels["numeric_review"]:
                counts["no_plausible_type_pair"]+=1
                continue
            if (sample.normalized(a["title"]) in titles or q.text_sha(sample.normalized(src)) in bodies or
                q.text_sha(src) in exact or any(s[:200] in long_anchors for p in pars
                    if len(s:=sample.normalized(p["text"]))>=200) or sample.overlap(pid,a,pars,benchmark,())):
                counts["source_overlap"]+=1
                continue
            counts["pair_candidate"]+=1
            if any(q["label"]=="explanation" and q["exact"] for q in candidates):
                counts["exact_anchor_explanation"]+=1
                if any(q["label"]=="numeric" and q["all_quantities_in_exact"] for q in candidates):
                    counts["both_exact_anchored_and_numeric_grounded"]+=1
                if any(q["label"] in ("numeric","numeric_review") and q["quantities_in_source"] for q in candidates):
                    counts["explain_anchor_and_potential_numeric_in_source"]+=1
            all_candidates[pid]=dict(split=name,qids=qids,title=a["title"],candidates=candidates)
        print(name,counts,flush=True)
    removed = reconcile_protection(all_candidates)
    survivors = {p:r for p,r in all_candidates.items() if p not in removed}
    io.save(ROOT/"native-review-queue-v3.json", dict(candidates=survivors, removed=removed))
    print("After protected-body and identity reconciliation", Counter(r["split"] for r in survivors.values()),
          "removed", Counter(removed.values()), flush=True)


if __name__=="__main__":
    scout()
