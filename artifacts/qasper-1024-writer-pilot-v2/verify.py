"""Verify the saved matched corpus against the frozen source cohort and test failures."""
from collections import Counter

from build import BUDGET, FORMATS, check_target, full_tokens, render, verify_roster, verify_source
from cohort import ROOT, TOKENIZER, io, q, runtime


def disjoint(*splits):
    seen = set()
    for ids in splits:
        if seen & ids:
            raise io.AuditError("overlapping paper splits")
        seen.update(ids)


def rejects(fn, fragment):
    try:
        fn()
    except io.AuditError as error:
        if fragment not in str(error):
            raise
    else:
        raise AssertionError(f"invalid input was accepted: {fragment}")


def verify():
    path = ROOT/"candidates"
    manifest = io.read(path/"manifest.json")
    cohort = io.read(ROOT/"cohort.json")
    for name, receipt in manifest["files"].items():
        if io.sha(path/name) != receipt:
            raise io.AuditError(f"candidate output changed: {name}")
    if (io.sha(ROOT/"cohort.json") != manifest["source_cohort_sha256"] or
        io.sha(TOKENIZER/"tokenizer.json") != manifest["tokenizer_sha256"] or
        io.sha(ROOT/"build.py") != manifest["build_sha256"]):
        raise io.AuditError("cohort, tokenizer or generator differs")
    for name, receipt in cohort["source_receipts"].items():
        if io.sha(name) != receipt:
            raise io.AuditError(f"source or excluded-papers list changed: {name}")
    tok = runtime.cached_tokenizer(TOKENIZER)
    count = lambda s:len(tok.encode(s, add_special_tokens=False))
    papers = cohort["papers"]
    splits = {s:{pid:p for pid,p in papers.items() if p["split"]==s} for s in ("train","validation")}
    disjoint(set(splits["train"]), set(splits["validation"]), set(cohort["disjoint_from_fixed_evaluation"]))
    if any(len(values) != len(set(values)) for values in (
            [x for p in papers.values() for x in p["qids"]],
            [p["normalized_source_sha256"] for p in papers.values()],
            [p["scrolls_body_sha256"] for p in papers.values()])):
        raise io.AuditError("duplicate question or source identity")
    rows, proof = {}, Counter()
    for s, subset in splits.items():
        current = io.read(path/f"{s}.json")
        verify_roster(current,subset)
        rows.update({(r["article_id"], r["format"], r["chunk_index"]):r for r in current})
        proof[f"{s}_rows"] = len(current)
    traces = io.read(path/"chains.json")
    if set(traces) != set(papers):
        raise io.AuditError("missing or extra paper chain")
    for pid, article in papers.items():
        last_records = []
        for i,(chunk,step) in enumerate(zip(article["chunks"],traces[pid],strict=True)):
            current = step["selected_facts"]
            values = {fmt:rows[pid,fmt,i]["target"] for fmt in FORMATS}
            old = {f["id"]:f for f in last_records}
            now = {f["id"]:f for f in current}
            if (len(current) != len(now) or i != step["index"] or
                q.text_sha(chunk) != step["chunk_sha256"] or
                set(step["added_ids"]) != now.keys()-old.keys() or
                set(step["dropped_prior_ids"]) != old.keys()-now.keys()):
                raise io.AuditError("update lineage or selected fact accounting differs")
            for fact in current:
                verify_source(article["chunks"],fact,i)
                if fact["chunk_index"] < i and old.get(fact["id"]) != fact:
                    raise io.AuditError("fact restored from hidden history")
                proof["selected_fact_source_checks"] += 1
            check_target(current,values,count)
            for fmt in FORMATS:
                r=rows[pid,fmt,i]
                if (r["chunk"] != chunk or r["previous"] != render(last_records,fmt) or
                    count(r["previous"]) != step["previous_tokens"][fmt] or
                    count(r["target"]) != step["stored_tokens"][fmt] or
                    q.text_sha(r["target"]) != step["target_sha256"][fmt] or
                    full_tokens(tok,r) != r["full_sequence_tokens"]):
                    raise io.AuditError("render, token count or prior-state hash differs")
            last_records = current
            proof["verified_matched_transitions"] += 1
    article_id, article = next(iter(splits["train"].items()))
    first = traces[article_id][0]["selected_facts"]
    facts = {fmt: render(first,fmt) for fmt in FORMATS}
    first_fact = first[0]
    single = [rows[article_id,fmt,i] for fmt in FORMATS for i in range(len(article["chunks"]))]
    rejects(lambda: check_target(first,dict(facts,json=render(first[1:],"json")),count), "rendering changes fact set")
    rejects(lambda: check_target(first,dict(facts,prose=facts["prose"]+" x"*(BUDGET+1)),count), "over-budget")
    rejects(lambda: verify_source(article["chunks"],dict(first_fact,text=first_fact["text"]+" more"),0), "exact source span")
    rejects(lambda: verify_source(article["chunks"],dict(first_fact,chunk_index=1),0), "future evidence")
    rejects(lambda: disjoint({article_id},{article_id}), "overlapping")
    rejects(lambda: verify_roster(single[:-1],{article_id:article}), "missing or duplicate")
    rejects(lambda: verify_roster(single[:-1]+single[:1],{article_id:article}), "missing or duplicate")
    proof["deliberate_rejections"] = 7
    io.save(ROOT/"verification.json",dict(proof,manifest_sha256=io.sha(path/"manifest.json")))
    print(dict(proof))


if __name__ == "__main__":
    verify()
