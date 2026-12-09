"""A reader matched to the selected writer, then pair-vs-pair on the fixed 1,024-token evaluation.

Liam's 1,024-token reader was trained (qasper_reader_finetune.train, arm "mixed") on
482 writer-independent passage rows plus ~130 notebook rows built from Liam's
writer's notes on 26 QASPER training papers and labeled by an automated review. The
matched reader keeps the identical package, passage rows, train/validation fold,
template and recipe, and replaces only the notebook rows with rows built from the
selected writer's final notes on the same 26 papers:

- natively unanswerable question -> target "unanswerable" (auto_native_unanswerable)
- answerable, a reference alias is covered by the note (>= half its content words, the
  package's rule, or a normalized substring) -> the shortest covered alias (auto_supported)
- answerable but not covered, yes/no and mixed-annotation questions are left out
Checked on Liam's own notes: this rule matched 61/61 native-unanswerable and 55/67
reviewed-supported labels; of 14 uncovered answerable notes the review called 12
supported, so uncovered rows are dropped rather than labeled unanswerable.

Liam's reader was trained on an RTX 5070 Ti; the same recipe runs on the A10 here
(only the recipe's local-GPU constant is set to the A10). Questions never reach the
writer; gold aliases are read only to build reader targets and to score.
"""
from pathlib import Path
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path.cwd()))  # Local CLI only; a sealed packet copy comes first.
from game_memory import evaluation_io as io
from game_memory import qasper_reader_finetune as reader
import writer_train as wt

ROOT = wt.ROOT
WORK = ROOT/"writer-pair-v1"
REPLICATION = ROOT.parent/"qasper-1024-heldout-replication"
LIAM_PACKAGE = REPLICATION/"handoff"/"artifacts"/"qasper-budget-retrain-v1"/"reader-package-1024"
WRITER = ROOT/"writer-rl-v1"/"train-dpo"/"run"/"raw"/"epoch-2.safetensors"
COVERED = .5
STARTUP, TRAIN_SECONDS, SHUTDOWN = 300, 5400, 60


def freeze_notes(authorization):
    """The selected writer's chains on the 26 notebook-row papers (dev-check entry, Liam's reader answers too)."""
    import writer_dev as dev
    import writer_rl as rl
    from game_memory import longbench_qasper as q, paper_memory as paper, model_runtime as runtime
    from game_memory import qasper_pilot_sample as sample
    import offset_modal
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    examples = io.read(LIAM_PACKAGE/"examples.json")
    pids = sorted({x["article_id"] for x in examples if x["source"] != "passage"})
    native = sample.load_training(ROOT.parent/"paper-memory-v1"/"qasper-train-v0.3.json")
    tok = runtime.cached_tokenizer(offset_modal.STUDENT_TOKENIZER.parent)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    papers = {}
    for pid in pids:
        src, _ = sample.render_article(native[pid])
        papers[pid] = dict(chunks=paper.chunk_text(src, q.CHUNK, count), source_sha256=q.text_sha(src),
                           questions=[dict(id=x["question_id"], input=x["question"]) for x in native[pid]["qas"]])
    sources = {x["article_id"]: x["source_sha256"] for x in examples if x["source"] != "passage"}
    if any(papers[p]["source_sha256"] != sources[p] for p in pids):
        raise io.AuditError("rendered sources differ from the reader package")
    WORK.mkdir(exist_ok=False)
    io.save(WORK/"notes-cohort.json", dict(papers=papers, from_package=str(LIAM_PACKAGE.relative_to(ROOT.parent))))
    public = io.read(REPLICATION/"runtime"/"worker"/"public.json")
    body, _ = rl._body(WORK/"notes", source="stock")
    shutil.copy2(ROOT/"writer_dev.py", body/"writer_dev.py")
    shutil.copy2(WORK/"notes-cohort.json", body/"dev-cohort.json")
    shutil.copy2(dev.LIAM_READER, body/"reader.safetensors")
    shutil.copy2(WRITER, body/"writer.safetensors")
    io.save(body/"template.json", dict(template=public["template"]))
    plan = rl._seal(body, dict(study="qasper-writer-pair-notes-v1", scope="writer-pair-notes", candidate="dpo-v1e2",
        writer_adapter_sha256=io.sha(WRITER), reader_adapter_sha256=io.sha(dev.LIAM_READER), source_adapter_sha256=None,
        dev_cohort_sha256=io.sha(WORK/"notes-cohort.json")), authorization, dev.STARTUP+dev.DEV_SECONDS+dev.SHUTDOWN)
    print(f"Frozen writer notes for {len(pids)} reader-package papers, {plan['cap_seconds']} A10 seconds cap.")
    return plan


def covered(alias, note):
    from game_memory import longbench_qasper as q
    words = wt.content_words(alias)
    return bool(words) and (len(words & wt.content_words(note))/len(words) >= COVERED or
                            q.normalize_answer(alias) in q.normalize_answer(note))


def build_package():
    """Liam's package with notebook rows rebuilt from the selected writer's notes; every label kept."""
    from game_memory import qasper_pilot_sample as sample
    sys.path.insert(0, str(Path.cwd()))
    from scripts.qasper_notebook_diagnosis import reference_answers
    raw = WORK/"notes"/"run"/"raw"
    if not io.read(raw/"outcome.json")["complete"]:
        raise io.AuditError("writer notes run did not complete")
    notes = io.read(raw/"notes.json")
    manifest, examples, _ = reader.read_package(LIAM_PACKAGE)
    native = sample.load_training(ROOT.parent/"paper-memory-v1"/"qasper-train-v0.3.json")
    old = [x for x in examples if x["source"] != "passage"]
    split = {x["article_id"]: x["split"] for x in old}
    sources = {x["article_id"]: x["source_sha256"] for x in old}
    rows, labels = [], []
    for pid in sorted(split):
        for qa in native[pid]["qas"]:
            refs, kind = reference_answers(qa)
            for fmt in ("prose", "json"):
                note = notes[f"{pid}/{fmt}"]
                if kind == "unanswerable":
                    label, target = "auto_native_unanswerable", "unanswerable"
                elif "unanswerable" in kind.split("/") or "yes_no" in kind.split("/"):
                    labels.append(dict(article_id=pid, question_id=qa["question_id"], format=fmt, label="skipped", kind=kind))
                    continue
                else:
                    hits = sorted((a for a in refs if covered(a, note)), key=len)
                    if not hits:
                        labels.append(dict(article_id=pid, question_id=qa["question_id"], format=fmt,
                                           label="skipped_uncovered", kind=kind))
                        continue
                    label, target = "auto_supported", hits[0]
                labels.append(dict(article_id=pid, question_id=qa["question_id"], format=fmt, label=label, target=target,
                                   note_sha256=reader._hash(note)))
                rows.append(dict(aliases=refs, article_id=pid, context=note, context_sha256=reader._hash(note),
                                 label_kind=label, question=qa["question"], question_id=qa["question_id"],
                                 source=f"notebook_{fmt}", source_sha256=sources[pid], split=split[pid], target=target))
    examples = [x for x in examples if x["source"] == "passage"]+rows
    package = WORK/"reader-package"
    package.mkdir()
    io.save(package/"examples.json", examples)
    shutil.copy2(LIAM_PACKAGE/"gate.json", package/"gate.json")
    io.save(WORK/"labels.json", labels)
    from collections import Counter
    counts = Counter(f"{x['split']}/{x['source']}/{x['label_kind']}" for x in examples)
    new = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    new.update(examples_sha256=io.sha(package/"examples.json"), counts=dict(sorted(counts.items())),
               writer_adapter_sha256=io.sha(WRITER), writer_notes_sha256=io.sha(raw/"notes.json"),
               labels_sha256=io.sha(WORK/"labels.json"), labels="automatic coverage labels (writer_pair.py)",
               mixed_dataset_sha256=reader.mixed_dataset_sha256(examples, manifest["template"], manifest["tokenizer_files"]),
               source_files={"writer-pair-v1/notes/run/raw/notes.json": io.sha(raw/"notes.json")})
    new["manifest_sha256"] = io.digest(new)
    io.save(package/"manifest.json", new)
    reader.read_package(package)
    print("Reader package:", dict(sorted(counts.items())))


def run_train(packet, out, commit):
    """Modal entry: Liam's reader recipe (arm mixed) on the matched package."""
    from game_memory import longbench_qasper as q
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        import torch
        gpu = torch.cuda.get_device_name()
        if gpu not in ("NVIDIA A10", "NVIDIA A10G"):
            raise io.AuditError("reader training requires the planned A10")
        reader.LOCAL_GPU = gpu  # The recipe was frozen on an RTX 5070 Ti; every other runtime check stands.
        io.save(out/"entry.json", dict(device=gpu, recipe=reader.TRAIN_RECIPE))
        commit()
        reader.train(packet/"reader-package", q.cached_model_path(), out/"train", "mixed", packet/"reader-authority.json")

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def freeze_train(authorization):
    import writer_rl as rl
    if not authorization:
        raise io.AuditError("freezing requires an explicit authorization")
    body = WORK/"train"/"packet"
    body.mkdir(parents=True)
    for name in ("writer_pair.py", "writer_train.py", "offset_checkpoint.py"):
        shutil.copy2(ROOT/name, body/name)
    (body/"game_memory").mkdir()
    for f in Path("game_memory").glob("*.py"):
        shutil.copy2(f, body/"game_memory"/f.name)
    shutil.copytree(WORK/"reader-package", body/"reader-package")
    io.save(body/"reader-authority.json", dict(scope=reader.BUDGET_VERSION, instruction=authorization,
                                               max_gpu_seconds=TRAIN_SECONDS-300))
    plan = rl._seal(body, dict(study="qasper-writer-pair-reader-v1", scope="writer-pair-reader", source_adapter_sha256=None,
        package_manifest_sha256=io.read(WORK/"reader-package"/"manifest.json")["manifest_sha256"],
        recipe=reader.TRAIN_RECIPE, liam_package_manifest_sha256=io.read(LIAM_PACKAGE/"manifest.json")["manifest_sha256"]),
        authorization, STARTUP+TRAIN_SECONDS+SHUTDOWN)
    print(f"Frozen matched reader training, {plan['cap_seconds']} A10 seconds cap.")
    return plan


def run_reader(packet, out, commit):
    """Modal entry: one reader adapter answers every dev question on saved dev notes (no writer calls)."""
    out.mkdir(exist_ok=False)
    began = time.monotonic()
    outcome = dict(complete=False, task_id=os.environ.get("MODAL_TASK_ID"), region=os.environ.get("MODAL_REGION"))

    def stage(plan):
        import torch
        import writer_rl as rl
        model, tok, device, gpu = rl._model(packet, dict(plan, source_adapter_sha256=None), train=False)
        if io.sha(packet/"reader.safetensors") != plan["reader_adapter_sha256"] or io.sha(packet/"notes.json") != plan["notes_sha256"]:
            raise io.AuditError("reader or notes differ from the plan")
        reader.load_adapter(model, packet/"reader.safetensors")
        model.eval()
        notes, cohort = io.read(packet/"notes.json"), io.read(packet/"dev-cohort.json")["papers"]
        template = io.read(packet/"template.json")["template"]
        io.save(out/"entry.json", dict(device=gpu))
        answers = []
        with torch.inference_mode():
            for pid, row in sorted(cohort.items()):
                for question in row["questions"]:
                    for fmt in ("prose", "json"):
                        result = reader._generate(model, tok, template, dict(context=notes[f"{pid}/{fmt}"],
                                                                             question=question["input"]))
                        answers.append(dict(paper=pid, id=question["id"], format=fmt, prediction=result["prediction"],
                                            input_tokens=result["input_tokens"], output_tokens=result["output_tokens"]))
        io.save(out/"answers.json", answers)

    try:
        return wt._sealed(packet, out, outcome, began, stage)
    finally:
        commit()


def freeze_dev_reader(authorization):
    """The matched reader on the selected writer's saved dev notes, for the dev pair-vs-pair readout."""
    import writer_dev as dev
    import writer_rl as rl
    notes = dev.WORK/"dpo-v1e2"/"run"/"raw"/"notes.json"
    adapter = WORK/"train"/"run"/"raw"/"train"/"epoch-2.safetensors"
    public = io.read(REPLICATION/"runtime"/"worker"/"public.json")
    body, _ = rl._body(WORK/"dev-reader", source="stock")
    shutil.copy2(ROOT/"writer_pair.py", body/"writer_pair.py")
    shutil.copy2(dev.WORK/"dev-cohort.json", body/"dev-cohort.json")
    shutil.copy2(notes, body/"notes.json")
    shutil.copy2(adapter, body/"reader.safetensors")
    io.save(body/"template.json", dict(template=public["template"]))
    plan = rl._seal(body, dict(study="qasper-writer-pair-dev-v1", scope="writer-pair-dev", source_adapter_sha256=None,
        reader_adapter_sha256=io.sha(adapter), notes_sha256=io.sha(notes), notes_from="writer-dev-v1/dpo-v1e2"),
        authorization, 300+1800+60)
    print(f"Frozen matched-reader dev readout, {plan['cap_seconds']} A10 seconds cap.")
    return plan


if __name__ == "__main__":
    actions = {"freeze-notes": freeze_notes, "freeze-train": freeze_train, "freeze-dev-reader": freeze_dev_reader}
    if len(sys.argv) == 3 and sys.argv[1] in actions:
        actions[sys.argv[1]](sys.argv[2])
    elif sys.argv[1:] == ["package"]:
        build_package()
    else:
        sys.exit("usage: writer_pair.py freeze-notes AUTH|package|freeze-train AUTH")
