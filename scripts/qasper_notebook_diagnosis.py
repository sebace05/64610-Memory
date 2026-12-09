"""Source-grounded controls and evidence review data for the all-questions QASPER diagnostic."""
from collections import Counter
import json
from math import sqrt
from pathlib import Path
import re
from statistics import mean

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from scripts import qasper_all_questions as run
from scripts import qasper_writer_reliability as study


STOP = set("a an the in of to for their what which how and are is was were do does did they by have has much many with this that on it as or at from used use using paper study".split())
EXTRA = {
    "a978a1ee": [24], "551a17fc": [11, 23], "fbd09491": [8, 25], "a48c6d96": [25, 32],
    "01dc6893": [30], "d27f23bc": [3], "160e6d2f": [24], "30dad5d9": [23],
    "b43fa272": [21], "5dfa59c1": [35, 37], "1e4450e2": [14, 15],
    "bbaf7cba": [22, 23], "d47c0740": [27], "6743c1dd": [31],
}
SOURCE_LIMITS = {
    "a978a1ee":"The IWSLT improvement and comparison direction are in paragraph 24; the three annual BLEU differences are in an absent table.",
    "a0fbf90c":"The strongest previous system is identified only by citation and score, with no architecture name.",
    "bc1e3f67":"The within-system no-parse effect has a direction but no magnitude in the rendered paper. The reference gain compares different systems.",
    "8cc56fc4":"The comparison direction is reported. The complete requested numerical differences require missing tables.",
    "a3f108f6":"The three exact F1 scores are in an omitted table.",
    "281cd4e7":"The mean claim length is in an omitted statistics table.",
    "01dc6893":"The body names some debate topics; the complete annotated list is in an omitted figure.",
    "a4e66e84":"The worst technique is ranked in an omitted table.",
    "160e6d2f":"The exact accuracy is reported in an omitted result table.",
    "30dad5d9":"The body identifies several sentiment classes; the full mapping is in an omitted table.",
    "b43fa272":"The complete domain inventory is in an omitted table. Individual domains appear elsewhere.",
    "5dfa59c1":"The body describes the number per example but gives no total count of 6,980 newly corrected pairs.",
}
ALTERNATIVES = {
    "fbd09491":"No separate model pretraining experiment; they do compare dimensions of pretrained GloVe embeddings. Accept a qualified answer matching either reading.",
    "a48c6d96":"On transfer, the paper identifies training on MultiNLI as stronger, including the reverse-direction comparison.",
    "551a17fc":"No dataset-wide count of ambiguous abbreviations was studied; general background on ambiguity differs from that count.",
    "1e4450e2":"The baseline uses class-indicative hashtags discovered using pointwise mutual information. The complete list of individual baseline hashtags is unavailable; two specific Russian hashtags were used for a separate augmentation experiment.",
    "d27f23bc":"No automated truth-verification algorithm is specified. The described claim-matching pipeline embeds, compares and clusters claims for a factchecker.",
    "6743c1dd":"The question is malformed. If interpreted as specific pathology targets, tumor size and proximal and distal resection margins are supported.",
    "bbaf7cba":"Only 9 of 25 teams supplied detailed reports. Neural examples in the paper cannot establish that all 25 used neural networks.",
    "d47c0740":"A two-stage slot-status and value prediction procedure is described, but the reference gives no named baseline.",
    "71a7153e":"An answerable reference identifies the Chinese general corpus. An abstention does not recover this supported information.",
    "77cf4379":"An answerable reference identifies tumor size, proximal and distal margins. An abstention does not recover this supported information.",
    "58ad7e8f":"8,259 tweets were annotated; 27,534 remained after filtering. Use the labeled count for grounded correctness.",
    "e8ca81d5":"IEMOCAP and USC-IEMOCAP denote the same corpus.",
    "5f0bb32d":"Dialogue outlines came from simulation and crowdsourced paraphrases; Freebase provided entities, and DSTC8 was the challenge.",
}


def terms(value):
    return {w for w in re.findall(r"[a-z0-9]+", value.lower()) if len(w)>1 and w not in STOP}


def extract_memory(chunks, questions, count, budget=2048):
    """At each write the only evidence is the previous note and current chunk."""
    note = ""
    queries = [terms(x) for x in questions]
    for chunk in chunks:
        candidates = list(dict.fromkeys(x.strip() for x in note.splitlines() +
            re.split(r"(?<=[.!?])\s+|\n+", chunk) if x.strip() and not x.startswith("[Paragraph ")))
        words = [terms(x) for x in candidates]
        rankings = []
        for query in queries:
            scored = [(len(query & w)/sqrt(max(1, len(w))), i) for i,w in enumerate(words) if query & w]
            rankings.append([i for _, i in sorted(scored, key=lambda pair:(-pair[0],pair[1]))])
        kept, selected, cursors = [], set(), [0]*len(queries)
        while any(cursors[j] < len(rankings[j]) for j in range(len(queries))):
            for j, ranking in enumerate(rankings):
                while cursors[j] < len(ranking):
                    index = ranking[cursors[j]]
                    cursors[j] += 1
                    if index in selected:
                        continue
                    selected.add(index)
                    if count("\n".join([*kept, candidates[index]])) <= budget:
                        kept.append(candidates[index])
                        break
        note = "\n".join(kept)
    return note


def reference_answers(question):
    refs, types = [], []
    for entry in question["answers"]:
        a = entry["answer"]
        if a["unanswerable"]:
            ref, kind = "unanswerable", "unanswerable"
        elif a["yes_no"] is not None:
            ref, kind = ("yes" if a["yes_no"] else "no"), "yes_no"
        elif a["free_form_answer"].strip():
            ref, kind = a["free_form_answer"].strip(), "free_form"
        else:
            ref = ", ".join(s.strip() for s in a["extractive_spans"])
            kind = "single_span" if len(a["extractive_spans"])==1 else "multiple_spans"
        if not ref:
            raise ValueError("empty reference")
        refs.append(ref)
        types.append(kind)
    return list(dict.fromkeys(refs)), "/".join(sorted(set(types)))


def source_locations(source, paragraphs, question):
    evidence = {s for ann in question["answers"] if not ann["answer"]["unanswerable"]
                for s in ann["answer"]["evidence"] if s.strip()}
    ranges = set()
    for span in evidence:
        start = source.find(span)
        if start >= 0:
            ranges.add((start, start+len(span)))
    for index in EXTRA.get(question["question_id"][:8], ()):
        span = paragraphs[index]["text"]
        start = source.index(span)
        ranges.add((start,start+len(span)))
    return sorted(ranges)


def source_packet(source, ranges, count, budget=2048):
    merged = []
    for start,end in sorted(set(ranges)):
        if merged and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start,end))
    kept = []
    for start,end in merged:
        if count("\n\n".join([*kept, source[start:end]])) <= budget:
            kept.append(source[start:end])
        else:
            raise io.AuditError("evidence union exceeds allowance; resolve explicitly before freezing")
    return "\n\n".join(kept)


def prepare_controls(root):
    inventory, native, labels, pool = run.frozen_inputs()
    count = study.token_counter()
    inputs, papers, cache = [], {}, {}
    original_passages = io.read(study.READER/"report/predictions.json")
    prior_rubric = io.read(run.PRIOR/"review/source-rubric.json")["alternate_source_answers"]
    for pid, items in inventory.items():
        paper = native[pid]
        source, paragraphs = run.sample.render_article(paper)
        article = pool[pid]
        prior = labels[pid]
        qs = {x["question_id"]:x for x in paper["qas"]}
        rows = {}
        all_ranges = []
        for rec in items:
            qid = rec["id"]; qu = qs[qid]; short = qid[:8]
            ranges = source_locations(source, paragraphs, qu)
            all_ranges.extend(ranges)
            refs, kind = reference_answers(qu)
            case = dict(question=rec["question"], refs=refs, kind=kind, ranges=ranges,
                source_status="limited" if short in SOURCE_LIMITS else "unanswerable" if kind=="unanswerable" and short not in ("1e4450e2","6743c1dd","d27f23bc") else "answerable",
                qualification=SOURCE_LIMITS.get(short) or ALTERNATIVES.get(short) or prior_rubric.get(pid+"/"+short,""),
                single=source_packet(source,ranges,count), anchor=qid in prior["questions"])
            if case["anchor"]:
                original = next(r for r in article["questions"] if r["id"]==qid)["evidence"]
                case["single"] = source[original["start"]:original["end"]]
            rows[qid] = case
        contexts = dict(oracle=source_packet(source,all_ranges,count),
            lexical=extract_memory(article["chunks"],[r["question"] for r in items],count),
            recent=q.recent_tail(source,count,2048)["text"],
            blind_prose=prior["formats"]["prose"][-1]["state"], blind_json=prior["formats"]["json"][-1]["state"])
        assert all(count(value)<=2048 for value in contexts.values())
        for qid,row in rows.items():
            for arm,ctx in {**contexts,"single":row["single"]}.items():
                unit = f"{pid}-{arm}-{qid[:10]}"
                if row["anchor"] and arm in ("blind_prose","blind_json","recent","single"):
                    if arm=="single":
                        saved=original_passages[qid]["qwen/annotated_passage"]
                    else:
                        old = {"blind_prose":"prose","blind_json":"json","recent":"recent_text"}[arm]
                        saved = prior["questions"][qid]["stock"][old]
                    cache[unit]=dict(paper=pid, arm=arm, id=qid, prediction=saved["prediction"],
                        context_sha256=q.text_sha(ctx), source_unit=saved.get("unit_id"))
                else:
                    inputs.append(dict(unit_id=unit,id=qid,paper=pid,arm=arm,question=row["question"],context=ctx))
        papers[pid] = dict(stratum=prior["stratum"], questions=rows, contexts=contexts,
                           context_tokens={k:count(v) for k,v in contexts.items()})
    run.prepare_fixed(root,inputs,protocol=dict(control="Same frozen v2 QA reader. One source-order evidence union per paper; lexical streaming sentence extraction, recent window and archived blind notes.",cache_count=len(cache)))
    io.save(root/"evaluation-only.json",dict(papers=papers,cache=cache))


if __name__ == "__main__":
    import sys
    prepare_controls(Path(sys.argv[1]))
