"""Freeze the verified 1,024-token replication inputs. Runs without model weights."""
from collections import Counter
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import checked_paper_memory as checked
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import paper_memory as paper
from game_memory import qasper_pilot_sample as sample
from game_memory import qasper_reader_finetune as reader
from game_memory import qasper_reader_new_writer as combined
from scripts.qasper_notebook_diagnosis import reference_answers
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parent
HANDOFF = ROOT/"handoff"
PARENT = Path("artifacts/qasper-reader-budget-v1")
FORMATS = ("prose", "json")
BUDGET = 1024
CAP_SECONDS = 28800
MANIFEST_ID = "c99c3b69a342b3a415e7d567d403666c6a21b97188e2eaeec8e76b9ceb2cacf0"
ZIP_SHA = "44a0d41b0b66ebd72a9c8dae818b0e7f02cfb17471dcac91dab196b3da947fec"


def checked_receipts(paths):
    index = io.read(HANDOFF/"handoff/budget-1024.json")
    adapter_hashes = {}
    metadata = {}
    for kind in ("writer", "reader"):
        adapter = HANDOFF/index[f"{kind}_adapter"]
        sha = io.sha(adapter)
        manifest_path = paths[f"{kind}_package"]/"manifest.json"
        record = io.read(manifest_path)
        identity = record.pop("manifest_sha256")
        if (sha != index[f"{kind}_adapter_sha256"] or io.digest(record) != identity
                or io.sha(manifest_path) != index[f"{kind}_manifest_file_sha256"]):
            raise io.AuditError(f"{kind} LoRA handoff mismatch")
        run_receipt = io.read(paths["evaluation"]/"run.json")
        fit = io.read(paths[f"{kind}_training"]/("selection.json" if kind == "reader" else "report.json"))
        if (identity != fit["package_sha256"] or sha != fit["adapter_sha256"]
                or sha != run_receipt[f"{kind}_adapter_sha256"]):
            raise io.AuditError(f"{kind} fit or evaluation identity mismatch")
        adapter_hashes[kind] = sha
        metadata[kind] = dict(**record, manifest_sha256=identity)
    if (metadata["reader"]["manifest_sha256"] != MANIFEST_ID
            or metadata["reader"]["writer_adapter_sha256"] != adapter_hashes["writer"]
            or io.read(paths["training_notes"]/"run.json")["adapter_sha256"] != adapter_hashes["writer"]
            or metadata["writer"]["notebook_budget"] != BUDGET or metadata["reader"]["budget"] != BUDGET):
        raise io.AuditError("reader was not selected for this writer and budget")
    reader.verify_adapter(HANDOFF/index["reader_adapter"], "mixed", metadata["reader"])
    return adapter_hashes, metadata["reader"]


def prepare():
    if io.sha(ROOT/"qasper-1024-modal-handoff.zip") != ZIP_SHA:
        raise io.AuditError("handoff ZIP differs from published checksum")
    index_file = HANDOFF/"handoff/budget-1024.json"
    index = io.read(index_file)
    paths = {k:HANDOFF/v for k,v in index["paths"].items()}
    adapters, manifest = checked_receipts(paths)
    tokenizer = HANDOFF/"model-snapshot"/runtime.REVISION
    if any(io.sha(tokenizer/name)!=h for name,h in manifest["tokenizer_files"].items()):
        raise io.AuditError("bundled tokenizer identity differs")
    tok = AutoTokenizer.from_pretrained(tokenizer, local_files_only=True, trust_remote_code=False)
    def count(text):
        return len(tok.encode(text, add_special_tokens=False))

    native_root = HANDOFF/"artifacts/qasper-reader-v1/source"
    native = sample.load_training(native_root/"qasper-train-v0.3.json")
    dev_path = native_root/"qasper-dev-v0.3.json"
    if io.sha(dev_path) != reader.DEV_SHA:
        raise io.AuditError("development source identity differs")
    dev = io.read(dev_path)
    inventory_path = HANDOFF/"handoff/overlap-denylist.json"
    deny = io.read(inventory_path)
    denied = {r["article_id"] for r in deny}
    titles = {sample.normalized(r["title"]) for r in deny if r["title"]}
    source_hashes = {s for r in deny for s in r["source_sha256"]}
    excluded_questions = {qid for r in deny for qid in r["question_ids"]}
    original_test, _, _ = combined.read_notes(paths["test_package"], paths["test_notes"], tokenizer,
                                               writer_version=io.read(paths["evaluation"]/"run.json")["writer_version"])
    exact_fold_ids = {r["article_id"] for n in ("train.json","validation.json")
                      for r in io.read(paths["writer_package"]/n)}
    exact_fold_ids.update(r["article_id"] for r in io.read(paths["reader_package"]/"examples.json"))
    exact_fold_ids.update(original_test["article_ids"])
    if not exact_fold_ids <= denied:
        raise io.AuditError("handoff denylist omits training, selection or earlier pilot identities")
    bodies, anchors = set(), set()
    for pid in denied:
        source_record = native.get(pid) or dev.get(pid)
        if not source_record:
            raise io.AuditError(f"missing native source for denylisted paper {pid}")
        text, paragraphs = sample.render_article(source_record)
        bodies.add(q.text_sha(sample.normalized(text)))
        anchors.update(n[:200] for p in paragraphs if len(n:=sample.normalized(p["text"]))>=200)
    old_public = PARENT/"runner/packet/public.json"
    selection_file = PARENT/"cohort/selection.json"
    old_plan = io.read(PARENT/"plan/plan.json")
    source = io.read(old_public)
    selection = io.read(selection_file)["papers"]
    if (source["manifest_sha256"] != io.sha(PARENT/"plan/plan.json")
            or set(selection) != set(old_plan["evaluation_papers"]) or set(source["contexts"]) != set(selection)
            or source["template"] != manifest["template"]):
        raise io.AuditError("candidate public packet or reader prompt mismatch")
    source_qids = {(r["context_key"],r["id"]):r["input"] for r in source["questions"]}
    papers, questions, gold, removed = {}, {}, {}, {}
    pair_counts = Counter()
    max_writer, max_reader = 0, 0
    for pid,row in sorted(selection.items()):
        article = native[pid]
        text, paragraphs = sample.render_article(article)
        qids = {r["question_id"] for r in article["qas"]}
        identity = q.text_sha(sample.normalized(text))
        long_paragraph = any(n[:200] in anchors for p in paragraphs if len(n:=sample.normalized(p["text"]))>=200)
        why = [name for name,hit in (
            ("article_id",pid in denied), ("source_hash",row["source_sha256"] in source_hashes),
            ("question_id",bool(qids & excluded_questions)), ("title",sample.normalized(article["title"]) in titles),
            ("normalized_body",identity in bodies),
            ("long_paragraph",long_paragraph),
        ) if hit]
        if why:
            removed[pid] = why
            continue
        group = source["contexts"][pid]
        chunks = group["chunks"]
        if ("".join(chunks) != text or q.text_sha(text) != row["source_sha256"] or count(text) != row["source_tokens"]
                or max(map(count,chunks))>2048 or qids != set(row["qids"])):
            raise io.AuditError(f"candidate source, questions or chunks differ for {pid}")
        papers[pid] = dict(chunks=chunks, source_sha256=row["source_sha256"], source_tokens=row["source_tokens"],
                           stratum=row["stratum"])
        questions[pid],gold[pid] = [],[]
        for x in article["qas"]:
            qid=x["question_id"]
            question=x["question"]
            if source_qids[pid,qid]!=question:
                raise io.AuditError("frozen question text differs")
            refs, kind = reference_answers(x)
            label = ("abstention" if kind == "unanswerable" else
                     "mixed" if "unanswerable" in kind.split("/") else "primary")
            if label == "primary":
                refs += [re.sub(r"\bBIBREF\d+\b", "", answer).strip()
                         for answer in refs if re.search(r"\bBIBREF\d+\b", answer)]
                refs = list(dict.fromkeys(refs))
            pair_counts[label]+=1
            questions[pid].append(dict(id=qid,input=question))
            gold[pid].append(dict(id=qid,aliases=refs,group=label))
            messages=q.reader_messages(manifest["template"],"",question)
            max_reader=max(max_reader,paper.prompt_tokens(tok,messages)+3*BUDGET+512+128)
        for fmt in FORMATS:
            for chunk in chunks:
                messages=paper.writer_for(fmt,checked.AUTO_PROMPT_VERSION)._messages("",chunk,BUDGET)
                max_writer=max(max_writer,paper.prompt_tokens(tok,messages)+3*BUDGET+3*10240+1024)
    if not papers or not pair_counts["primary"] or max_writer>65536 or max_reader>8192:
        raise io.AuditError(f"invalid cohort or envelope: {len(papers)=}, {pair_counts=}, {max_writer=}, {max_reader=}")

    notes = {(r["article_id"],r["format"]):r for r in
             map(json.loads,(paths["test_notes"]/"audited-final-notes.jsonl").read_text().splitlines())}
    archived_predictions = [x for x in map(json.loads,(paths["evaluation"]/"predictions.jsonl").read_text().splitlines())
                            if x["event"]=="response"]
    reference = {r["article_id"]:r for r in io.read(paths["test_package"]/"review-references.json")}
    calibration = []
    for answer in archived_predictions:
        pid,fmt,qid = (answer[k] for k in ("article_id","format","question_id"))
        original = next(x for group in ("answerable","unanswerable") for x in reference[pid][group]
                        if x["question_id"]==qid)
        note = notes[pid,fmt]["note"]
        ids,_ = reader._prompt_ids(tok,manifest["template"],dict(context=note,question=original["question"],target="unanswerable"))
        if q.text_sha(note)!=answer["note_sha256"] or len(ids)!=answer["input_tokens"] or count(note)>BUDGET:
            raise io.AuditError("original calibration context or reader prompt cannot be reproduced")
        calibration.append(dict(paper=pid, format=fmt, id=qid, input=original["question"], note=note,
                                expected_prompt_tokens=len(ids)))
    splits = [dict(papers=[],source_chunks=0) for _ in range(3)]
    for pid,row in sorted(papers.items(),key=lambda e:(-len(e[1]["chunks"]),e[0])):
        share=min(splits,key=lambda x:x["source_chunks"])
        share["papers"].append(pid)
        share["source_chunks"]+=len(row["chunks"])
    out=ROOT/"packet"
    out.mkdir(exist_ok=False)
    public=dict(model=runtime.MODEL_ID, revision=runtime.REVISION, budget=BUDGET, papers=papers,
                questions=questions, calibration=calibration, template=manifest["template"])
    io.save(out/"public.json", public)
    io.save(out/"scoring.json",dict(fresh=gold,calibration=archived_predictions))
    updates=2*sum(x["source_chunks"] for x in splits)
    evaluation=2*sum(pair_counts.values())
    for group in splits:
        group["fresh_reader_calls"]=2*sum(len(questions[pid]) for pid in group["papers"])
        group["writer_updates"]=2*group["source_chunks"]
    freeze=dict(study="qasper-1024-heldout-v1", adapters=adapters, handoff_sha256=ZIP_SHA,
                candidate_public_sha256=io.sha(old_public), candidate_selection_sha256=io.sha(selection_file),
                source_denylist_sha256=io.sha(inventory_path), preparer_sha256=io.sha(__file__),
                cohort_sha256=io.digest({k:v["source_sha256"] for k,v in papers.items()}),
                approved_seconds=None, proposed_cap_seconds=CAP_SECONDS, gpu=q.GPU, concurrency=1,
                writer_prompt=checked.AUTO_PROMPT_VERSION,reader_prompt=q.READER_VERSION,
                decoding=dict(dtype="float16",greedy=True, seed=0, writer_new_tokens=10240,
                              reader_new_tokens=128,source_chunk=2048,writer_context=65536,
                              reader_context=8192,prose_and_json_cap=BUDGET),
                retained=len(papers),questions=dict(pair_counts),removed=removed,blocks=splits,
                writer_updates=updates,fresh_reader_calls=evaluation,calibration_reader_calls=len(calibration),
                max_generations=3*updates+evaluation+len(calibration),
                max_writer_envelope=max_writer,max_reader_envelope=max_reader,
                packet_hashes={n:io.sha(out/n) for n in ("public.json","scoring.json")},
                primary="JSON minus prose F1 on originally answerable questions with no unanswerable annotation; within-length-stratum paired paper bootstrap, 10000 draws, seed 0")
    io.save(out/"manifest.json",freeze)
    print(dict(papers=len(papers), questions=pair_counts, updates=updates,
               calibration=len(calibration), evaluation=evaluation, blocks=splits, hash=io.sha(out/"manifest.json")))


if __name__ == "__main__":
    prepare()
