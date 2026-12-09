"""Package the quote-v3 teacher data batches as matched writer training rows.

Every unit is replayed on CPU from the step code sealed in its batch packet
before any row is written. Rows carry only model-visible inputs and targets;
no QASPER question, answer or evidence field is read here.

r2, after reviewing the first build (package/): 75 of 93 teacher omissions
deleted a previous fact under budget that no new claim restated (one update
kept 3 of 22 facts). Deletion belongs to the priority packer, so a unit that
forgets an uncovered fact is kept in its chain but not trained on. A fact is
covered when a new claim in the same update holds at least half its content
words; at that line the reviewed omissions were rewrites, below 0.4 losses.
"""
from collections import Counter
import json
from pathlib import Path
import random
import re
from statistics import median
import sys

sys.path.insert(0, str(Path.cwd()))
import offset_report as report
from cohort import ROOT, TOKENIZER, io, q, runtime
from offset_checkpoint import FORMATS, FULL, HARD, SOFT
import offset_modal

OUT = offset_modal.DATA/"package-v2"
VERSION = "qasper-writer-quote-teacher-v3.1-r2"
NEAR_CAP = 922
COVERED = 0.5
STOP = set("the a an of and to in for on with by is are was were that this from as at be its it which "
           "using uses use used paper model".split())


def content_words(text):
    return {t for t in re.findall(r"[a-z0-9$]+", text.lower()) if t not in STOP}


def forgotten(unit):
    """Previous facts the teacher deleted under budget that no new claim in this update restates."""
    new = [content_words(f["claim"]) for f in unit["added"]]
    lost = []
    for d in unit["dropped"]:
        words = content_words(d["fact"]["claim"])
        if d["reason"] == "omitted_by_teacher" and (
                not words or max((len(words & n)/len(words) for n in new), default=0) < COVERED):
            lost.append(d["fact"])
    return lost


def trained(unit):
    return unit["trainable"] and not forgotten(unit)


def collected_units():
    """Replay every batch; return per-paper unit chains and per-batch run receipts."""
    chains, receipts = {}, {}
    for k in range(1, offset_modal.DATA_BATCHES+1):
        work = offset_modal.VARIANTS[f"data{k}"]["work"]
        report.use(work)
        if report.RESUMED:
            raise io.AuditError("resumed data batches need their own packaging rule")
        plan = io.read(report.PACKET/"plan.json")
        outcome = io.read(report.RAW/"outcome.json")
        if not outcome["complete"] or not io.read(report.ARTIFACTS/"call-outcome.json")["complete"]:
            raise io.AuditError(f"data batch {k} did not complete")
        source, records, _ = report.proof_and_rows(plan)
        for pid in plan["roster"]:
            if len(records[pid]) != len(source[pid]):
                raise io.AuditError(f"{pid} chain is incomplete")
            chains[pid] = records[pid]
        receipts[f"batch-{k}"] = dict(plan_sha256=io.sha(report.PACKET/"plan.json"),
            bundle_sha256=io.sha(report.RAW/"bundle.zip"), teacher_calls=outcome["teacher_attempts"],
            worker_seconds=outcome["worker_seconds"],
            allocation_seconds=io.read(report.ARTIFACTS/"allocation.json")["seconds"],
            smoke=io.read(report.RAW/"smoke.json"))
    return chains, receipts


def verify_chain(pid, paper, units):
    previous = []
    for i, (chunk, unit) in enumerate(zip(paper["chunks"], units, strict=True)):
        if unit["index"] != i or unit["chunk"] != chunk or unit["prior"] != previous:
            raise io.AuditError(f"{pid} chunk {i}: lineage differs from the frozen source chain")
        for fact in unit["accepted"]:
            span = fact["span"]
            if (span["chunk_index"] > i or
                    paper["chunks"][span["chunk_index"]][span["start"]:span["end"]] != fact["quote"]):
                raise io.AuditError(f"{pid} chunk {i}: stored quote differs from its source span")
        rows = {r["format"]: r for r in unit["rows"]}
        if set(rows) != set(FORMATS) or any(r["chunk"] != chunk or r["full_sequence_tokens"] > FULL for r in rows.values()):
            raise io.AuditError(f"{pid} chunk {i}: rows differ from the chunk or exceed {FULL} tokens")
        previous = unit["accepted"]


def stats(chains, papers):
    units = [(pid, u) for pid, h in chains.items() for u in h]
    attempts = [u["attempts"][0] for _, u in units]
    finals = {pid: h[-1] for pid, h in chains.items()}
    tokens = {fmt: [u["stored_tokens"][fmt] for _, u in units if trained(u)] for fmt in FORMATS}
    sections = {pid: set(Counter(f["section"] for f in u["accepted"])) for pid, u in finals.items()}
    return dict(
        updates=len(units), trainable_updates=sum(u["trainable"] for _, u in units),
        forgetting_excluded_updates=sum(u["trainable"] and bool(forgotten(u)) for _, u in units),
        trained_updates=sum(trained(u) for _, u in units),
        forgotten_facts=sum(len(forgotten(u)) for _, u in units),
        prior_fallbacks=sum(u["prior_fallback"] for _, u in units), empty_targets=sum(u["empty_target"] for _, u in units),
        proposed_claims=sum(a["proposed"] for a in attempts), valid_claims=sum(u["teacher_valid_claims"] for _, u in units),
        newly_stored_claims=sum(len(u["added"]) for _, u in units),
        rejections=dict(Counter(r["reason"] for a in attempts for r in a["rejections"])),
        restated_keeps=sum(len(a["remapped"]) for a in attempts), appended_unranked=sum(len(a["appended"]) for a in attempts),
        packer_drops=dict(Counter(d["reason"] for _, u in units for d in u["dropped"])),
        generation_limit_hits=sum(a["usage"]["finish"] != "eos" for a in attempts),
        teacher_input_tokens=sum(a["usage"]["input_tokens"] for a in attempts),
        teacher_output_tokens=sum(a["usage"]["output_tokens"] for a in attempts),
        teacher_generation_seconds=sum(a["usage"]["generation_seconds"] for a in attempts),
        target_tokens={fmt: dict(min=min(v), median=median(v), max=max(v), near_cap=sum(x >= NEAR_CAP for x in v))
                       for fmt, v in tokens.items()},
        final_notebooks=dict(papers=len(finals), with_aim=sum("aim" in s for s in sections.values()),
            with_data=sum("data" in s for s in sections.values()),
            results_only=sum(s == {"results"} for s in sections.values()),
            without_aim_or_data=sorted(p for p, s in sections.items() if not {"aim", "data"} <= s)),
        max_full_sequence_tokens=max(r["full_sequence_tokens"] for _, u in units for r in u["rows"]))


def review_sample(chains, size=40):
    """Seeded sample of newly stored claims with their quotes for semantic review."""
    added = [dict(paper=pid, chunk=u["index"]+1, section=f["section"], claim=f["claim"], quote=f["quote"])
             for pid, h in sorted(chains.items()) for u in h for f in u["added"]]
    return random.Random(0).sample(added, min(size, len(added)))


def build():
    cohort_path = ROOT/"cohort.json"
    cohort = io.read(cohort_path)
    papers = cohort["papers"]
    chains, receipts = collected_units()
    if set(chains) != set(papers):
        raise io.AuditError("data batches do not cover the frozen cohort exactly")
    for pid, units in chains.items():
        if q.text_sha("".join(papers[pid]["chunks"])) != papers[pid]["source_sha256"]:
            raise io.AuditError(f"{pid} source lineage differs")
        verify_chain(pid, papers[pid], units)
    splits = {s: {p for p, v in papers.items() if v["split"] == s} for s in ("train", "validation")}
    if splits["train"] & splits["validation"] or (splits["train"] | splits["validation"]) & set(cohort["disjoint_from_fixed_evaluation"]):
        raise io.AuditError("split or evaluation overlap")
    rows = {"train": [], "validation": []}
    for pid in sorted(chains):
        for u in chains[pid]:
            if not trained(u):
                continue
            for r in u["rows"]:
                rows[papers[pid]["split"]].append(dict(article_id=pid, split=papers[pid]["split"], format=r["format"],
                    chunk_index=u["index"], previous=r["previous"], chunk=r["chunk"], target=r["target"],
                    full_sequence_tokens=r["full_sequence_tokens"], correction_fact=None))
    for split, values in rows.items():
        if Counter((r["article_id"], r["chunk_index"]) for r in values) != Counter(
                {(r["article_id"], r["chunk_index"]): 2 for r in values}):
            raise io.AuditError(f"{split} rows are not matched prose/JSON pairs")
    OUT.mkdir(exist_ok=False)
    io.save(OUT/"train.json", rows["train"])
    io.save(OUT/"validation.json", rows["validation"])
    io.save(OUT/"chains.json", {pid: [dict(index=u["index"], trainable=u["trainable"], trained=trained(u),
        forgotten=forgotten(u), accepted=u["accepted"],
        added=[f["id"] for f in u["added"]], dropped=u["dropped"], stored_tokens=u["stored_tokens"])
        for u in h] for pid, h in sorted(chains.items())})
    io.save(OUT/"review-sample.json", review_sample(chains))
    summary = {split: stats({p: chains[p] for p in sorted(splits[split])}, papers) for split in splits}
    manifest = dict(version=VERSION, step_module="quote_checkpoint", writer_prompt="paper-notebook-writer-v4",
        model_id=runtime.MODEL_ID, revision=runtime.REVISION, notebook_budget=HARD, soft_target_tokens=SOFT,
        max_train_tokens=FULL, sections=["aim", "data", "method", "results"],
        training_rule=dict(exclude="teacher fallback, empty target, or a previous fact deleted under budget "
                           "with no new claim in the update covering it", covered_fraction=COVERED,
                           first_build="package/manifest.json"),
        cohort_sha256=io.sha(cohort_path), tokenizer_sha256=io.sha(TOKENIZER/"tokenizer.json"),
        heldout_eval_papers=cohort["disjoint_from_fixed_evaluation"],
        train_papers=sorted(splits["train"]), validation_papers=sorted(splits["validation"]),
        train_rows=len(rows["train"]), validation_rows=len(rows["validation"]),
        batches=receipts, summary=summary, builder_sha256=io.sha(Path(__file__)),
        files={name: io.sha(OUT/name) for name in ("train.json", "validation.json", "chains.json", "review-sample.json")})
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(OUT/"manifest.json", manifest)
    print(json.dumps(dict(train_rows=len(rows["train"]), validation_rows=len(rows["validation"]), summary=summary), indent=1))


if __name__ == "__main__":
    build()
