"""Reverify the previously frozen exact-facts reader packet on CPU."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q, model_runtime as runtime
from game_memory.qasper_reader_finetune import _prompt_ids

ROOT = Path(__file__).resolve().parent
MECHANISM = Path("artifacts/qasper-tuned-format-mechanism")
PARENT = Path("artifacts/qasper-1024-heldout-replication")
sys.path.insert(0,str(MECHANISM.resolve()))
from build_notes import audit_renderings, BUDGETS, FORMATS


def verify():
    packet = MECHANISM/"frozen-excerpts-v1"
    manifest = io.read(packet/"manifest.json")
    if any(io.sha(packet/name) != sha for name, sha in manifest["files"].items()):
        raise io.AuditError("same-facts packet or references changed")
    public = io.read(packet/"public.json")
    references = io.read(packet/"local-scoring.json")
    provenance = io.read(packet/"provenance.json")
    original = io.read(PARENT/"packet/public.json")
    index = io.read(PARENT/"handoff/handoff/budget-1024.json")
    weight = PARENT/"handoff"/index["reader_adapter"]
    if not (io.sha(weight) == index["reader_adapter_sha256"] == manifest["reader_adapter_sha256"]
            == public["reader_adapter_sha256"]):
        raise io.AuditError("same-facts packet uses a different adapter")
    tokenizer = runtime.cached_tokenizer(PARENT/"handoff/model-snapshot"/runtime.REVISION)
    def count(text):
        return len(tokenizer.encode(text, add_special_tokens=False))

    cases = {(r["qid"],r["density"],r["format"]):r for r in public["cases"]}
    roster = {r["qid"]:r for r in provenance["cases"]}
    if (len(cases) != len(public["cases"]) or len(roster) != len(provenance["cases"])
            or set(cases) != set(product(roster, BUDGETS, FORMATS)) or set(roster) != set(references)):
        raise io.AuditError("duplicate or missing same-facts cell")
    for qid, row in roster.items():
        paper = original["papers"][row["paper"]]
        source = "".join(paper["chunks"])
        if q.text_sha(source)!=row["source_sha256"] or any(
                source[r["start"]:r["end"]]!=r["text"] for r in row["records"]):
            raise io.AuditError("same-facts source excerpt differs")
        texts={}
        for density, fmt in product(BUDGETS,FORMATS):
            case = cases[qid,density,fmt]
            note=case["note"]
            ids,_ = _prompt_ids(tokenizer,public["template"],
                                dict(context=note,question=case["question"],target="unanswerable"))
            if (case["paper"]!=row["paper"] or case["records_sha256"]!=row["records_sha256"]
                or case["prompt_ids_sha256"]!=io.digest(ids) or len(ids)!=case["prompt_tokens"]
                or case["note_sha256"]!=q.text_sha(note) or count(note)!=case["note_tokens"]):
                raise io.AuditError("reader prompt or source record identity differs")
            texts[density,fmt]=note
        audit_renderings(row["records"],texts,count)
    counts=Counter((r["density"],r["format"]) for r in cases.values())
    proof=dict(packet_manifest_sha256=io.sha(packet/"manifest.json"),adapter_sha256=io.sha(weight),
               authorizes_inference=False,papers=len({r["paper"] for r in roster.values()}),
               questions=len(roster),cases=len(cases),
               comparisons={f"{density}/{fmt}": value for (density,fmt),value in counts.items()},
               gpu_cap_seconds=manifest["requested_max_allocation_seconds"])
    if (proof["papers"],proof["questions"],proof["cases"]) != (
           manifest["papers"],manifest["eligible_questions"],manifest["calls"]):
        raise io.AuditError("same-facts workload differs from freeze")
    io.save(ROOT/"same-facts-preflight.json",proof)
    print(proof)


if __name__=="__main__":
    verify()
