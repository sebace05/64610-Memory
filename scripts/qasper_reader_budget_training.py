"""Freeze and reproduce the reviewed mixed-format reader batch without loading model weights."""
import argparse
from collections import Counter
from dataclasses import asdict
import json
import math
from pathlib import Path
import shutil
import tempfile
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import paper_memory
from game_memory import qasper_reader_sft as sft
from game_memory import qasper_reader_training as training
from scripts import qasper_all_questions as run
from scripts import qasper_reader_rows as smoke
from scripts import qasper_writer_reliability as study


DESTINATION = Path("artifacts/qasper-reader-budget-v1/training")
SEEDS = Path("artifacts/qasper-reader-matched-sft-v1/archived-v4-seed-pairs.json")
COPY = Path("artifacts/qasper-source-copy-v1")
RATINGS = Path("artifacts/qasper-all-questions-diagnostic/chain-review")
REPLICATION = study.STUDY / "report/chains.json"

# Reviewed positives and negatives are exact stored states of the blind v4 writer. Each row
# identifies the native question, format, positive/negative zero-based steps, and witnesses.
# Reasons record what the negative actually contained and why it did not answer the question.
REVIEWS = [
    ("1702.03274", "6a9eb407be6a459dc976ffeae17bdd8f71c8791c", "prose", 3, 1,
     "A discount of $0.95$ was used", "discount 0.95 → return G = 0.95^{T−1}",
     "The policy can explore, but neither terminal reward nor turn discount is supplied.", "seed"),
    ("1804.03396", "fd8b6723ad5f52770bec9009e45f860f4a8c4321", "prose", 2, 0,
     "Self-Matching Networks", "GloVe + CharCNN → fed into Highway Layer → BiLSTM → attention flow → self-matching → pointer network",
     "QA4IE and its pipeline appear, but the QA encoder and decoder are unspecified.", "seed"),
    ("1909.02265", "d1909ce77d09983aa1b3ab5c56e2458caefbd442", "prose", 1, 0,
     "we report entity match rate, BLEU score and Success F1 score",
     "Success F1 (↓10% vs. ↓3.5%) and BLEU; entity match rate",
     "KVRET and a relative accuracy gain appear without the three evaluation metrics.", "seed"),
    ("2001.00137", "4debd7926941f1a02266b1a7be2df8ba6e79311a", "prose", 2, 1,
     "The second version (Corr) considers the corrected tweets", "Corr: 82% vs 76%",
     "The note describes testing incorrect text, with no result or recommendation for corrected inputs.", "seed"),
    ("1606.02006", "d9c26c1bfb3830c9f3dbcccf4c8ecbcd3cb54404", "json", 1, 3,
     "two English-Japanese translation corpora", "English-Japanese corpora (KFTT, BTEC)",
     "Corpus and dictionary names survive, but identifying the language pair would need external knowledge.", "03"),
    ("1606.02006", "d9c26c1bfb3830c9f3dbcccf4c8ecbcd3cb54404", "prose", 1, 2,
     "two English-Japanese translation corpora", "Experiments on English-to-Japanese (KFTT, BTEC)",
     "The text gives corpus names and outcomes without specifying the languages in the experiments.", "04"),
    ("1701.03214", "46ee1cbbfbf0067747b28bdf4c8c2f7dc8955650", "prose", 0, 1,
     "We used 2-layer LSTMs", "2-layer LSTMs",
     "The training regimes remain; the future-work RNN suggestion does not identify the implemented cells.", "05"),
    ("1904.12535", "8c0e8a312b85c4ffdffabeef0d29df1ef8ff7fb2", "prose", 1, 0,
     "3,200 sentences in 2 domains", "limited to 3,200 sentences",
     "The 48,248-sentence figure belongs to the new corpus. Its predecessor's size is absent.", "14"),
    ("1909.00338", "12eba1598dca14db64dbc8b73484639363a4618e", "json", 2, 1,
     "we extracted word unigrams, bigrams, and trigrams as features", "unigrams, bigrams, trigrams",
     "Coosto's keyword features belong to the comparator; the classifier's n-grams are unspecified.", "20"),
    ("1909.07593", "00d6228bcd6b839529e52d0d622bf787a9356158", "prose", 2, 1,
     "scores for target recognition and targeted sentiment", "precision, recall, $F_1$; correct target",
     "The tasks, model and tweet counts are described without the metrics used to evaluate it.", "25"),
    ("1909.03526", "18412237f7faafc6befe975d5bcd348e2b499b55", "json", 1, 0,
     "ranks $4th$ on this shared task", "ranks 4th in shared task",
     "82.4 macro F1 does not specify rank among shared-task submissions.", "new review"),
    ("1912.03234", "57e783f00f594e08e43a31939aedb235c9d5a102", "json", 1, 0,
     "maximize the AUC-ROC", "hyperparameters optimized for AUC-ROC",
     "The feedback labels and ranking result are present but no evaluation metric is given.", "new review"),
    ("1910.04601", "565d668947ffa6d52dad019af79289420505889b", "json", 1, 0,
     "deployed the task on Amazon Mechanical Turk", "Crowdsourced on Amazon Mechanical Turk",
     "Annotation types and benchmark construction do not identify crowdworkers or a platform.", "new review"),
]

QUARANTINE = {
    "a12a08099e8193ff2833f79ecf70acf132eda646": "Native no conflicts with paper examples of augmentation for semantic parsing and QA.",
    "abc5836c54fc2ac8465aee5a83b9c0f86c6fd6f5": "Native no conflicts with the explicitly evaluated corrected Sentiment140 corpus.",
}


def check_development_bodies(roster, reserved, archive):
    """SCROLLS can repeat a native QID for multiple answers on the same article."""
    if io.sha(archive) != reserved["archive_sha256"]:
        raise io.AuditError("SCROLLS archive identity differs")
    owners = {qid: p for p, paper in roster.items() for qid in paper["qids"]}
    if len(owners) != sum(len(p["qids"]) for p in roster.values()):
        raise io.AuditError("native QID belongs to more than one paper")
    bodies = {p: set() for p in roster}
    seen = set()
    with zipfile.ZipFile(archive) as z:
        for member in ("qasper/train.jsonl", "qasper/validation.jsonl"):
            with z.open(member) as stream:
                for line in stream:
                    item = json.loads(line)
                    qid = item["id"]
                    if qid in owners:
                        body = q.text_sha(run.sample.normalized(item["input"].split("\n\n", 1)[1]))
                        if body in reserved["papers"]:
                            raise io.AuditError("reserved SCROLLS body")
                        bodies[owners[qid]].add(body)
                        seen.add(qid)
    if (seen != owners.keys() or any(len(v) != 1 for v in bodies.values())
            or len(set.union(*bodies.values())) != len(roster)):
        raise io.AuditError("SCROLLS development body identity does not reconcile")
    return {p: next(iter(hashes)) for p, hashes in bodies.items()}


def build():
    native = run.sample.load_training(run.TRAINING)
    rep_chains = {(x["article_id"], x["format"]): x["steps"] for x in io.read(REPLICATION)}
    archived = io.read(SEEDS)
    if any(io.sha(COPY / name) != digest for name, digest in archived["archive_sha256"].items()):
        raise io.AuditError("archived complete seed chains or review changed")
    seed_pairs = {r["qid"]: r for r in archived["pairs"]}
    if set(seed_pairs) != ({r[1] for r in REVIEWS if r[-1] == "seed"} | QUARANTINE.keys()):
        raise io.AuditError("unaccounted archived seed")
    seed_chains = io.read(COPY / "chains.json")
    source_selections = {**io.read(COPY / "selection.json")["papers"],
                         **io.read(study.STUDY / "private-sample.json")["eligible_pool"]}
    count = study.token_counter()
    if any(io.sha(study.TOKENIZER / f) != h for f, h in sft.TOKENIZER_HASHES.items()):
        raise io.AuditError("pinned tokenizer changed")
    tokenizer = runtime.cached_tokenizer(study.TOKENIZER)
    template = q.reader_template(sft.TEMPLATE_FILE)
    # Two untouched-in-training development papers, chosen deterministically within format.
    dev = {min({r[0] for r in REVIEWS if r[2] == fmt},
               key=lambda p: q.text_sha(training.FIXED_PROTOCOL["version"] + "/" + fmt + "/" + p))
           for fmt in ("prose", "json")}
    reserved = io.read(smoke.RESERVED)
    roster = {}
    rows = []
    for pid, qid, fmt, positive, negative, source_witness, shown_witness, reason, origin in REVIEWS:
        article = native[pid]
        source = run.sample.render_article(article)[0]
        source_hash = q.text_sha(source)
        chunks = paper_memory.chunk_text(source, q.CHUNK, count)
        if source_hash != source_selections[pid]["source_sha256"] or source_witness not in source:
            raise io.AuditError(f"source or witness differs for {pid}/{qid}")
        split = "validation" if pid in dev else "train"
        roster[pid] = dict(split=split, source_sha256=source_hash, qids=sorted(x["question_id"] for x in article["qas"]))
        question = next(row for row in article["qas"] if row["question_id"] == qid)
        alternatives = [sft.native_answer(a["answer"]) for a in question["answers"]]
        if not alternatives or any(x != alternatives[0] for x in alternatives):
            raise io.AuditError("conflicting targets for " + qid)
        answer_type, parts = alternatives[0]
        states = seed_chains[pid]["v4"] if origin == "seed" else rep_chains[(pid, fmt)]
        notes = [n["text" if origin == "seed" else "state"] for n in states]
        hashes = [q.text_sha(n) for n in notes]
        if len(notes) != len(chunks) or any(count(t) != s["tokens"] or count(t) > q.BUDGET
                                         for t, s in zip(notes, states)):
            raise io.AuditError("incomplete or over-budget writer chain")
        if origin == "seed":
            pair = seed_pairs[qid]
            for label, i in (("sufficient", positive), ("insufficient", negative)):
                evidence = pair["previously_rated_" + label]
                if (evidence["chunk_index"] != i or evidence["notebook_sha256"] != hashes[i]
                        or evidence["notebook"] != notes[i] or pair["paper"] != pid or pair["question"] != question["question"]):
                    raise io.AuditError("seed state differs from archived reviewed notebook")
        else:
            boundary = 0
            for i, (state, chunk) in enumerate(zip(states, chunks)):
                boundary += len(chunk)
                if state["source_end"] != boundary or state["chunk_index"] != i:
                    raise io.AuditError("replication source/chunk ordering differs")
            if origin != "new review":
                judgment = io.read(RATINGS / "blind" / (origin + ".json"))
                if (judgment["state_hashes"] != hashes or judgment["qid"] != qid or judgment["format"] != fmt
                        or judgment["ratings"][positive] != "S" or judgment["ratings"][negative] != "I"):
                    raise io.AuditError("earlier masked review does not reconcile")
        if shown_witness not in notes[positive] or shown_witness in notes[negative]:
            raise io.AuditError("shown support does not distinguish the pair")
        for verdict, index in (("supported", positive), ("insufficient", negative)):
            note = notes[index]
            target = ", ".join(parts) if verdict == "supported" else sft.ABSTAIN
            row = dict(id=f"{pid}/{qid}/{fmt}/{index}", paper=pid, question_id=qid, split=split,
                       source_sha256=source_hash, context_sha256=hashes[index], writer_chain_hashes=hashes,
                       context_kind=fmt, question=question["question"], context=note, answer_type=answer_type,
                       target=target, verdict=verdict, annotation_sha256=io.digest(question["answers"]),
                       review_source=origin, source_witness=source_witness, positive_witness=shown_witness,
                       negative_reason=reason)
            encoded = sft.encode(row, tokenizer, template)
            row.update({k: encoded[k] for k in ("prompt_tokens", "context_tokens", "target_tokens")})
            row["encoded_sha256"] = io.digest([encoded["input_ids"], encoded["labels"]])
            rows.append(row)
    protected_qids = {qid for qs in reserved["papers"].values() for qid in qs}
    body_ids = check_development_bodies(roster, reserved, smoke.SCROLLS)
    for p in roster:
        roster[p]["scrolls_body_sha256"] = body_ids[p]
    sft.check_groups(rows, protected_qids)
    rows.sort(key=lambda r: r["id"])
    content = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode()
    splits = dict(Counter(r["split"] for r in rows))
    manifest = dict(version=training.FIXED_PROTOCOL["version"], protocol=training.FIXED_PROTOCOL, papers=roster,
                    split_rows=splits, planned_generation_calls=3*len(rows),
                    planned_optimizer_steps=training.FIXED_PROTOCOL["epochs"]*splits["train"],
                    review="Codex semantic review using native annotations and archived question-blind notebook states.",
                    quarantined_seed_qids=QUARANTINE, rows_sha256=q.text_sha(content.decode()),
                    model=runtime.MODEL_ID, revision=runtime.REVISION, reader=q.READER_VERSION,
                    tokenizer_files=sft.TOKENIZER_HASHES, chat_template_sha256=q.text_sha(tokenizer.chat_template),
                    reader_template_sha256=q.text_sha(template), native_training_sha256=runtime.TRAIN_SHA,
                    evidence_sha256={str(f): io.sha(f) for f in [SEEDS, REPLICATION, smoke.RESERVED]})
    return content, manifest


def prepare(root, verify):
    if not verify and root.exists():
        raise FileExistsError(root)
    content, manifest = build()
    if verify:
        if ((root / "batch/rows.jsonl").read_bytes() != content or io.read(root / "batch/manifest.json") != manifest
                or io.sha(root / "dataset2prompt.json") != q.CONFIG_SHA):
            raise io.AuditError("sealed reader training packet differs")
    else:
        root.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            stage = Path(tmp) / "packet"
            (stage / "batch").mkdir(parents=True)
            (stage / "batch/rows.jsonl").write_bytes(content)
            io.save(stage / "batch/manifest.json", manifest)
            shutil.copyfile(sft.TEMPLATE_FILE, stage / "dataset2prompt.json")
            stage.rename(root)
    return manifest


def verify_result(packet, out):
    """Independently reconcile each GPU generation and update before accepting an adapter."""
    manifest = io.read(packet / "batch/manifest.json")
    if (manifest["protocol"] != training.FIXED_PROTOCOL
            or io.sha(packet / "batch/rows.jsonl") != manifest["rows_sha256"]):
        raise io.AuditError("training inputs changed")
    rows = io._jsonl(packet / "batch/rows.jsonl")
    targets = {r["id"]: r for r in rows}
    training_ids = [r["id"] for r in rows if r["split"] == "train"]
    template = q.reader_template(packet / "dataset2prompt.json")
    raw = {}
    for stage, name in (("stock", "stock"), ("trained", "before-reload"), ("reloaded", "reloaded")):
        results = io.read(out / (name + ".json"))
        if results.keys() != targets.keys():
            raise io.AuditError("missing or unexpected " + name + " generation")
        events = out / "calls" / stage
        if len(list(events.glob("*.json"))) != 2 * len(targets):
            raise io.AuditError("unexpected raw call count")
        for rid, row in targets.items():
            key = q.text_sha(rid)
            request = io.read(events / (key + "-request.json"))
            response = io.read(events / (key + "-response.json"))
            record = results[rid]
            messages = q.reader_messages(template, row["context"], row["question"])
            if (request != dict(id=rid, purpose="reader", messages=[asdict(m) for m in messages],
                                context_sha256=row["context_sha256"])
                    or response["id"] != rid or response["ids"] != record["ids"]
                    or any(record[k] != v for k, v in response["output"].items())
                    or row["prompt_tokens"] != record["input_tokens"] or not math.isfinite(record["nll"])):
                raise io.AuditError("raw response or request differs")
        raw[stage] = results
    expected_epochs = training.FIXED_PROTOCOL["epochs"]
    epochs = sorted(out.glob("epoch-*.json"))
    if len(epochs) != expected_epochs:
        raise io.AuditError("wrong number of optimizer epochs")
    for epoch in epochs:
        steps = io.read(epoch)["steps"]
        if (Counter(s["id"] for s in steps) != Counter(training_ids)
                or any(not math.isfinite(s["loss"]) or not math.isfinite(s["gradient_norm"]) for s in steps)):
            raise io.AuditError("optimizer schedule differs from the training split")
    report = io.read(out / "verification.json")
    progress = io.read(out / "training.json")
    initial = io.read(out / "initial.json")["frozen_base_sha256"]
    drift = max(abs(raw["trained"][k]["nll"] - raw["reloaded"][k]["nll"]) for k in targets)
    required = {"fixed_schedule", "reload_tokens", "reload_nll", "reload_frozen", "train_only", "frozen_base"}
    if (report["passed"] is not True or report["gates"] != dict.fromkeys(required, True)
            or initial != progress["frozen_before"] or initial != progress["frozen_after"]
            or initial != report["frozen_before"] or initial != report["frozen_after"]
            or initial != report["reload_base_sha256"] or report["token_mismatches"]
            or report["epochs"] != expected_epochs or report["steps"] != manifest["planned_optimizer_steps"]
            or sum(map(len, raw.values())) != manifest["planned_generation_calls"]
            or report["adapter_sha256"] != io.sha(out / "adapter/adapter_model.safetensors")
            or report["adapter_config_sha256"] != io.sha(out / "adapter/adapter_config.json")
            or report["training_manifest_sha256"] != io.sha(packet / "batch/manifest.json")
            or drift != report["reload_max_nll_drift"] or drift > training.FIXED_PROTOCOL["reload_nll_tolerance"]
            or any(raw["trained"][k]["ids"] != raw["reloaded"][k]["ids"] for k in targets)):
        raise io.AuditError("saved adapter, exact token reload, or training receipt mismatch")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "verify", "verify-result"))
    parser.add_argument("directory", nargs="?", type=Path, default=DESTINATION)
    parser.add_argument("--raw", type=Path)
    args = parser.parse_args()
    if args.action == "verify-result":
        if args.raw is None:
            parser.error("verify-result requires --raw")
        print(verify_result(args.directory, args.raw)["adapter_sha256"])
    else:
        result = prepare(args.directory, args.action == "verify")
        print({k: result[k] for k in ("split_rows", "planned_generation_calls", "planned_optimizer_steps", "rows_sha256")})
