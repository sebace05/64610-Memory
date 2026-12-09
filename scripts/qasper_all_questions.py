"""Freeze and audit the all-questions QASPER comparison and its fixed-context interventions."""
import argparse
from collections import Counter
from pathlib import Path
import shutil

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import qasper_pilot_sample as sample
from game_memory import qasper_question_aware as aware
from scripts import qasper_writer_reliability as study


DESIGN = Path("artifacts/qasper-all-questions-design")
ROOT = Path("artifacts/qasper-all-questions-diagnostic")
TRAINING = Path("artifacts/qasper-budget-pilot/attempt-20261130T210512Z/prepared-16q-v2/qasper-train-v0.3.json")
PRIOR = Path("artifacts/qasper-question-awareness/qasper-one-question-r01")
FORMATS = ("prose", "json")
AUTHORITY = "sure bro run this full thing so we can diagnose this. continue going until we have a solid deliverable to present."


def frozen_inputs():
    inventory = io.read(DESIGN / "paper-questions.json")
    audit = io.read(DESIGN / "scope-audit.json")
    native = sample.load_training(TRAINING)
    labels = io.read(PRIOR / "labels.json")["rows"]
    pool = io.read(study.STUDY / "private-sample.json")["eligible_pool"]
    if (io.sha(DESIGN / "paper-questions.json") != audit["inventory_sha256"]
            or io.sha(PRIOR / "labels.json") != audit["cohort_labels_sha256"]
            or set(inventory) != set(labels) or len(inventory) != 40):
        raise io.AuditError("previously verified cohort or question inventory differs")
    for paper, items in inventory.items():
        original = {x["question_id"]: x["question"] for x in native[paper]["qas"]}
        if ({x["id"]: x["question"] for x in items} != original or len(items) != len(original)
                or sample.render_article(native[paper])[0] != pool[paper]["context"]):
            raise io.AuditError("all original questions and exact rendered paper are required")
    return inventory, native, labels, pool


def new_shards(root, stage, block, template=None, *, n=8, authority=AUTHORITY):
    return [dict(version=study.VERSION, stage=stage, namespace=f"{root.name}/work/{i:02d}",
                 authorization=authority, settings={"writer_prompt": aware.ALL_VERSION},
                 tokenizer_files=block["tokenizer_files"], template=template or block["template"],
                 contexts={}, questions=[], jobs=[]) for i in range(n)]


def freeze(root, shards, private, protocol, *, preparation=__file__):
    root.mkdir(parents=True, exist_ok=False)
    packet = root / "packet"
    src = packet / "source"
    (src / "scripts").mkdir(parents=True)
    shutil.copyfile(study.__file__, src / "scripts/qasper_writer_reliability.py")
    shutil.copytree("game_memory", src / "game_memory", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for index, shard in enumerate(shards):
        shard["manifest_sha256"] = io.digest(shard)
        io.save(packet / f"shard-{index:02d}.json", shard)
    io.save(root / "labels.json", private)
    io.save(root / "protocol.json", protocol)
    shutil.copyfile(preparation, root / "preparation.py")
    manifest = dict(study=study.VERSION, stage=shards[0]["stage"], writer=shards[0]["settings"]["writer_prompt"],
        reader=q.READER_VERSION, model=runtime.REVISION, gpu=q.GPU, region="eu-west", budget=2048,
        max_attempts=3, shards=len(shards), seed=0, execution_seconds=4200, startup_seconds=600,
        authorization=shards[0]["authorization"], labels_sha256=io.sha(root / "labels.json"),
        protocol_sha256=io.sha(root / "protocol.json"), preparation_sha256=io.sha(root / "preparation.py"),
        files={str(p.relative_to(packet)): io.sha(p) for p in sorted(packet.rglob("*")) if p.is_file()},
        jobs=dict(Counter(job["kind"] for shard in shards for job in shard["jobs"])))
    io.save(packet / "manifest.json", manifest)
    parent = io.read(PRIOR / "plan.json")
    io.save(root / "plan.json", dict(run_id=root.name, prepared_utc=study.now(),
        manifest_sha256=io.sha(packet / "manifest.json"),
        **{k: parent[k] for k in ("local_sdk_site_packages", "results_volume", "cache_volume")}))


def prepare_writers(root):
    inventory, _, _, _ = frozen_inputs()
    work, _, _, block = study.build_work(study.CHAINS)
    shards = new_shards(root, "all_questions_complete_chains_v1", block)
    for paper, group, _ in sorted(work, key=lambda row: (-len(row[1]["chunks"]), row[0])):
        group.pop("questions")
        items = inventory[paper]
        group["writer_questions"] = [item["question"] for item in items]
        shard = min(shards, key=lambda s: len(s["jobs"]))
        shard["contexts"][paper] = group
        first = len(shard["questions"])
        shard["questions"].extend(dict(id=r["id"], input=r["question"], context_key=paper) for r in items)
        for fmt in FORMATS:
            for i in range(len(group["chunks"])):
                shard["jobs"].append(dict(unit_id=f"{paper}-{fmt}-w{i:03d}", kind="writer",
                    context_key=paper, format=fmt, chunk_index=i))
            for i, item in enumerate(items):
                shard["jobs"].append(dict(unit_id=f"{paper}-{fmt}-r{i:02d}", kind="reader",
                    context_key=paper, condition=fmt, question_index=first+i, id=item["id"]))
    assert Counter(j["kind"] for s in shards for j in s["jobs"]) == {"writer": 244, "reader": 342}
    freeze(root, shards, {"inventory_sha256": io.sha(DESIGN / "paper-questions.json")},
        dict(primary="Paper-macro grounded correctness over all original questions, equal weight for notebook formats. Correct abstention for truly unanswerable questions.",
             pairing="Paired whole-paper bootstrap by original length stratum, 10000 draws, seed 0. Report matched 80 benchmark questions separately.",
             evidence_review="Judge paper and note support before opening new reader outputs; mask conditions. Secondary independent review of disagreements and sample of successes.",
             interventions="Shared source evidence, recent window, all-question streaming lexical extraction, source insertion vs sham, sufficient note lines vs full note and source.",
             reserved="Keep 397 reserved test papers out of selection and diagnosis."))


def prepare_fixed(root, items, *, template=None, protocol, stage="all_questions_fixed_readers_v1",
                  shards=8, authority=AUTHORITY, preparation=__file__):
    """Use the existing frozen-context reader path. Inference receives only supplied context and question."""
    block = io.read(study.STUDY / "block-03/inputs.json")
    data = new_shards(root, stage, block, template, n=min(shards, len(items)), authority=authority)
    unique = set()
    for row in sorted(items, key=lambda x: (-len(x["context"]), x["unit_id"])):
        if row["unit_id"] in unique:
            raise ValueError("duplicate scheduled unit")
        unique.add(row["unit_id"])
        shard = min(data, key=lambda s: len(s["jobs"]))
        # Explicit-context readers need no paper store or additional writer state.
        shard["jobs"].append(dict(kind="reader", condition="fixed_context", context_key=row["unit_id"],
            **{k:row[k] for k in ("unit_id", "context", "question", "id")}))
    freeze(root, data, {"items": [{k: v for k,v in row.items() if k not in ("context","question")} for row in items]},
           protocol, preparation=preparation)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare-writers","launch","collect","progress"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if args.action == "prepare-writers":
        prepare_writers(args.root)
    elif args.action == "launch":
        study.launch(args.root)
    elif args.action == "collect":
        study.collect(args.root)
    else:
        print(study.progress(args.root))
