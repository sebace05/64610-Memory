"""Prepare, execute and audit paired QASPER writer replays and complete notebook chains."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import tempfile
import time
import zipfile

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport
from game_memory import model_runtime as runtime
from game_memory import qasper_replication as replication
from game_memory import qasper_writer_retention as writers
from game_memory import qasper_question_aware


VERSION = "qasper-writer-reliability-v1"
STUDY = Path("artifacts/qasper-writer-replication/attempt-20261201T2046Z")
READER = Path("artifacts/qasper-reader-comparison/qasper-readers-20261202T2315Z")
TOKENIZER = (Path("artifacts/qasper-budget-pilot/attempt-20261130T210512Z/public-tokenizer/snapshots")
             / runtime.REVISION)
REPLAY = "frozen_writer_replay"
CHAINS = "complete_writer_chains"


def now():
    return datetime.now(timezone.utc).isoformat()


def token_counter():
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(TOKENIZER / "tokenizer.json"))
    tok.no_padding()
    tok.no_truncation()
    return lambda text: len(tok.encode(text, add_special_tokens=False).ids)


def build_work(stage):
    from scripts.analyze_qasper_replication import mentions
    manifest = io.read(READER / "packet/manifest.json")
    if io.sha(READER / "packet/manifest.json") != "3c28cc424a2e5331f7dc303230a21fb05aead3a121838a68b16fff451548f334":
        raise io.AuditError("frozen baseline provenance differs")
    for name, digest in manifest["source_inputs"].items():
        if io.sha(name) != digest:
            raise io.AuditError("measured v4 input differs: " + name)
    pool = io.read(STUDY / "private-sample.json")["eligible_pool"]
    fresh = set(io.read(STUDY / "report/metrics.json")["fresh"]["article_f1"])
    stock = io.read(STUDY / "report/questions.json")
    block = io.read(STUDY / "block-03/inputs.json")
    if replication.baseline.tokenizer_assets(TOKENIZER) != block["tokenizer_files"]:
        raise io.AuditError("local tokenizer identity differs")
    count = token_counter()
    work, labels, replay_papers = [], {}, set()
    for chain in io.read(STUDY / "report/chains.json"):
        article, fmt = chain["article_id"], chain["format"]
        if article not in fresh:
            continue
        item = pool[article]
        chunks, steps = item["chunks"], chain["steps"]
        if q.text_sha("".join(chunks)) != item["source_sha256"]:
            raise io.AuditError("source differs from measured article")
        previous = "{}" if fmt == "json" else ""
        end = 0
        for index, (step, chunk) in enumerate(zip(steps, chunks, strict=True)):
            end += len(chunk)
            state = step["state"]
            checks = step["checks"]
            if (step["chunk_index"] != index or step["source_end"] != end
                    or count(state) != step["tokens"] or count(state) > 2048):
                raise io.AuditError("invalid baseline chain")
            if step["fallback"]:
                if state != previous or any(check["valid"] for check in checks):
                    raise io.AuditError("invalid baseline fallback")
            elif not checks[-1]["valid"] or checks[-1]["rendered_sha256"] != q.text_sha(state):
                raise io.AuditError("invalid accepted baseline state")
            old, new = [], []
            for question in item["questions"]:
                aliases = question["answers"]
                if mentions(state, fmt, aliases) != step["aliases_present"][question["id"]]:
                    raise io.AuditError("baseline mention differs")
                if mentions(previous, fmt, aliases):
                    old.append(question["id"])
                elif index in question["evidence"]["chunk_indices"]:
                    new.append(question["id"])
            sentinel = article == "1606.02006" and index == 2
            if index and (old or sentinel):
                replay_papers.add(article)
                if stage == REPLAY:
                    key = step["unit_id"]
                    work.append((key, dict(context=chunk, chunks=[chunk], previous=previous,
                                          source_tokens=count(chunk), tails={}), fmt))
                    labels[key] = dict(article=article, format=fmt, index=index, baseline=state,
                        old=old, new=new, sentinel=sentinel, baseline_fallback=step["fallback"],
                        aliases={qu["id"]:qu["answers"] for qu in item["questions"]})
            previous = state
        if stage == CHAINS and fmt == "prose":
            group = dict(context=item["context"], chunks=chunks, source_tokens=item["source_tokens"],
                         tails={}, questions=[dict(id=x["id"], input=x["input"]) for x in item["questions"]])
            work.append((article, group, None))
        if stage == CHAINS:
            labels.setdefault(article, dict(stratum=item["stratum"], formats={},
                questions={x["id"]:dict(answers=x["answers"], stock=stock[x["id"]])
                           for x in item["questions"]}))
            labels[article]["formats"][fmt] = [dict(state=s["state"], tokens=s["tokens"],
                fallback=s["fallback"], aliases_present=s["aliases_present"]) for s in steps]
    if len(replay_papers) != 18 or len(work) != (43 if stage == REPLAY else 40):
        raise io.AuditError("fixed QASPER cohort or coverage differs")
    return work, labels, sorted(replay_papers), block


def prepare(root, version, stage, authority):
    if not authority.strip() or stage not in (REPLAY, CHAINS):
        raise ValueError("a study stage and inference authority are required")
    aware = version == qasper_question_aware.VERSION
    if aware and stage != CHAINS:
        raise ValueError("the known-question comparison requires complete papers")
    if not aware:
        writers.writer_for("prose", version)
    work, labels, replay_papers, block = build_work(stage)
    if aware:
        from scripts import analyze_qasper_question_aware as question_study
        question_study.assign_questions(work, labels)
    root.mkdir(parents=True, exist_ok=False)
    packet = root / "packet"
    source = packet / "source"
    (source / "scripts").mkdir(parents=True)
    shutil.copyfile(__file__, source / "scripts/qasper_writer_reliability.py")
    shutil.copytree("game_memory", source / "game_memory", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shard_count = 4 if stage == REPLAY else replication.BLOCKS
    shards = [dict(version=VERSION, stage=stage, namespace=f"{root.name}/work/{i:02d}",
                   authorization=authority, settings={"writer_prompt":version},
                   tokenizer_files=block["tokenizer_files"], template=block["template"],
                   contexts={}, questions=[], jobs=[]) for i in range(shard_count)]
    # Assign complete articles to workers. Every rewrite in a chain has one owner.
    for key, group, replay_format in sorted(work, key=lambda r: (-len(r[1]["chunks"]), r[0])):
        shard = min(shards, key=lambda s: len(s["jobs"]))
        questions = group.pop("questions", [])
        first_question = len(shard["questions"])
        shard["questions"].extend({**question, "context_key":key} for question in questions)
        shard["contexts"][key] = group
        for fmt in ([replay_format] if replay_format else ["prose", "json"]):
            for index in range(len(group["chunks"])):
                shard["jobs"].append(dict(kind="writer", context_key=key, format=fmt, chunk_index=index,
                                          unit_id=f"{key}-{fmt}-w{index:03}"))
            for n, question in enumerate(questions):
                shard["jobs"].append(dict(kind="reader", context_key=key, condition=fmt,
                    question_index=first_question+n, id=question["id"], unit_id=f"{key}-{fmt}-r{n}"))
    for i, shard in enumerate(shards):
        shard["manifest_sha256"] = io.digest(shard)
        io.save(packet / f"shard-{i:02d}.json", shard)
    io.save(root / "labels.json", dict(rows=labels, replay_papers=replay_papers))
    shutil.copyfile(Path(__file__).with_name("analyze_writer_retention.py"), root / "analysis.py")
    manifest = dict(study=VERSION, stage=stage, writer=version, reader=q.READER_VERSION, model=runtime.REVISION,
        gpu=q.GPU, region="eu-west", budget=2048, max_attempts=3, shards=shard_count, seed=0,
        execution_seconds=2700 if stage == REPLAY else 4200, startup_seconds=600,
        authorization=authority, labels_sha256=io.sha(root / "labels.json"), analysis_sha256=io.sha(root / "analysis.py"),
        files={str(p.relative_to(packet)):io.sha(p) for p in sorted(packet.rglob("*")) if p.is_file()},
        jobs=dict(Counter(job["kind"] for s in shards for job in s["jobs"])),
        screen="Compare 46 previously present answer phrases, 13 new-chunk opportunities, two language-pair rewrites and fallbacks. An improvement of 3 retained phrases with no loss of new captures or additional fallbacks advances a wording change. Otherwise test the shorter preference separately. Test explicit carry-forward separately for residual silent deletion.",
        confirmation="Compare complete chains and v2 Qwen QA for the strongest candidate on all 40 papers. Primary is paired mean prose/JSON official token F1. Report 18 replay papers and their 22-paper complement separately. Retain v4 as reference if the paired 95% interval includes zero.")
    if aware:
        shutil.copyfile(question_study.__file__, root / "question_analysis.py")
        manifest.pop("screen")
        manifest.pop("confirmation")
        manifest.update(question_protocol=question_study.PROTOCOL,
                        question_analysis_sha256=io.sha(root / "question_analysis.py"))
    io.save(packet / "manifest.json", manifest)
    parent_plan = io.read(READER / "plan.json")
    io.save(root / "plan.json", dict(run_id=root.name, prepared_utc=now(),
        manifest_sha256=io.sha(packet / "manifest.json"),
        **{k:parent_plan[k] for k in ("local_sdk_site_packages", "results_volume", "cache_volume")}))


def verify(packet, digest):
    m = io.read(packet / "manifest.json")
    if io.sha(packet / "manifest.json") != digest or m["study"] != VERSION:
        raise io.AuditError("writer experiment identity differs")
    for name, expected in m["files"].items():
        if io.sha(packet / name) != expected:
            raise io.AuditError("frozen file changed: " + name)
    return m


def execute(packet, digest, shard_index, output, units, commit):
    m = verify(packet, digest)
    data = io.read(packet / f"shard-{shard_index:02d}.json")
    if data["settings"]["writer_prompt"] != m["writer"] or data["stage"] != m["stage"]:
        raise io.AuditError("writer or stage mismatch")
    status = replication.execute_block(data, output, commit=commit, loader=replication.previous.load_model,
        deadline=float("inf"), clock=time.monotonic, units_root=units)
    if not status["complete"] or status["reused_units"]:
        raise io.AuditError("incomplete or repeated physical shard")
    return shard_index


def launch(root, *, reservation_name="reservation.json"):
    plan = io.read(root / "plan.json")
    packet = root / "packet"
    digest = plan["manifest_sha256"]
    m = verify(packet, digest)
    if io.sha(root / "labels.json") != m["labels_sha256"]:
        raise io.AuditError("scoring labels changed before launch")
    modal = runtime.sdk(plan)
    results = modal.Volume.from_name(plan["results_volume"], create_if_missing=False)
    cache = modal.Volume.from_name(plan["cache_volume"], create_if_missing=False)
    image = (modal.Image.from_id(transport.PARENT).env({**runtime.ENV, "VIRTUAL_ENV":"/opt/memory/.venv",
        "PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"}).add_local_dir(packet, "/opt/writers", copy=True))
    app = modal.App(root.name)

    @app.function(image=image, gpu="A10", region=m["region"], cpu=4, memory=32768, retries=0,
                  startup_timeout=m["startup_seconds"], timeout=m["execution_seconds"],
                  min_containers=0, max_containers=m["shards"], single_use_containers=True, scaledown_window=2,
                  volumes={"/cache":cache.read_only(), "/results":results}, serialized=True, include_source=False)
    def run(name, manifest_hash, index):
        from pathlib import Path
        import sys
        sys.path[:0] = ["/opt/writers/source", "/opt/memory/.venv/lib/python3.12/site-packages"]
        from scripts.qasper_writer_reliability import execute
        base = Path("/results") / name
        return execute(Path("/opt/writers"), manifest_hash, index, base / "export" / f"{index:02d}",
                       base / "work" / f"{index:02d}" / "units", results.commit)

    io.save(root / reservation_name, dict(utc=now(), shards=m["shards"],
        per_worker_limit_seconds=m["execution_seconds"]+m["startup_seconds"], authorization=m["authorization"]))
    with modal.enable_output(), app.run(detach=True):
        io.save(root / "app-reference.json", dict(app_id=app.app_id))
        for index in range(m["shards"]):
            call = run.spawn(root.name, digest, index)
            io.save(root / f"call-{index:02d}.json", dict(call_id=call.object_id, shard=index))


def collect(root):
    plan = io.read(root / "plan.json")
    m = verify(root / "packet", plan["manifest_sha256"])
    modal = runtime.sdk(plan)
    calls = [modal.FunctionCall.from_id(io.read(root / f"call-{i:02d}.json")["call_id"])
             for i in range(m["shards"])]
    def observe(pair):
        i, call = pair
        try:
            if call.get() != i:
                raise io.AuditError("unexpected shard identity")
        except Exception as exc:
            graph = call.get_call_graph()
            if not graph or graph[0].status.name not in ("SUCCESS", "FAILURE", "TERMINATED", "TIMEOUT"):
                raise
            return dict(shard=i, error=repr(exc))
        return dict(shard=i, success=True)
    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        outcomes = list(pool.map(observe, enumerate(calls)))
    if not (root / "outcomes.json").exists():
        io.save(root / "outcomes.json", outcomes)
    transport.shutdown_verified(root)
    transport.collect_namespace(plan, root.name + "/export", root / "raw")
    if any("error" in item for item in outcomes):
        transport.collect_namespace(plan, root.name + "/work", root / "failed-work")
        raise RuntimeError("worker failed; original outcomes and partial request records were collected")


def progress(root):
    """Read durable completion markers without opening notes or predictions."""
    plan = io.read(root / "plan.json")
    m = verify(root / "packet", plan["manifest_sha256"])
    scheduled = {}
    counts = Counter()
    for index in range(m["shards"]):
        data = io.read(root / "packet" / f"shard-{index:02d}.json")
        scheduled.update({job["unit_id"]:job["kind"] for job in data["jobs"]})
    if (root / "raw/collection-receipt.json").is_file():
        completed = [key for i in range(m["shards"])
                     for key in io.read(root / "raw" / f"{i:02d}/status.json")["completed_units"]]
    else:
        volume = runtime.sdk(plan).Volume.from_name(plan["results_volume"], create_if_missing=False)
        completed = [Path(entry.path).parent.name for entry in volume.iterdir(root.name+"/work", recursive=True)
                     if entry.path.endswith("/completion.json")]
    for key in completed:
        counts[scheduled[key]] += 1
    return dict(complete=dict(counts), planned=dict(Counter(scheduled.values())))


def audit(root, *, tokenizer=None):
    plan = io.read(root / "plan.json")
    m = verify(root / "packet", plan["manifest_sha256"])
    if io.sha(root / "labels.json") != m["labels_sha256"]:
        raise io.AuditError("private reference data differ")
    if "analysis_sha256" in m and io.sha(root / "analysis.py") != m["analysis_sha256"]:
        raise io.AuditError("frozen analysis source changed")
    if not any(io.read(p)["tasks"] == 0 for p in root.glob("shutdown-*/verified.json")):
        raise io.AuditError("missing shutdown verification")
    raw = root / "raw"
    for name, digest in io.read(raw / "collection-receipt.json")["files"].items():
        if io.sha(raw / name) != digest:
            raise io.AuditError("download digest differs")
    count = token_counter()
    summaries, writes, responses, timings = [], [], [], []
    workers = []
    for i in range(m["shards"]):
        data = io.read(root / "packet" / f"shard-{i:02d}.json")
        directory = raw / f"{i:02d}"
        status = io.read(directory / "status.json")
        if not status["complete"] or status["reused_units"] or status["completed_units"] != [j["unit_id"] for j in data["jobs"]]:
            raise io.AuditError("worker completion differs")
        expected = {f"units/{j['unit_id']}/{name}" for j in data["jobs"] for name in (
            "events.jsonl","assessments.jsonl","writes.jsonl","completion.json","summary.json")}
        with tempfile.TemporaryDirectory() as temp, zipfile.ZipFile(directory / "units.zip") as archive:
            if set(archive.namelist()) != expected or len(archive.namelist()) != len(expected):
                raise io.AuditError("incomplete or duplicate archived files")
            archive.extractall(temp)
            ss, ww, rr = q._audit_coverage(data, Path(temp) / "units", count=count, tok=tokenizer,
                                           real=True, limits=replication.LIMITS)
            if m["writer"] in (writers.GUARDED, writers.INDEPENDENT_EDITS, writers.ADDITIONS_FIRST):
                from scripts.analyze_writer_retention import guard_accounting
                for w in ww:
                    _, drafts, _ = q._events(Path(temp) / "units" / w["unit_id"])
                    w["guard_accounting"] = guard_accounting(w, drafts)
        if status["delegated_calls"] != len(rr):
            raise io.AuditError("physical request accounting differs")
        summaries.extend(ss)
        writes.extend(ww)
        responses.extend(rr)
        timings.extend(status["unit_timings"])
        workers.append(status["end_to_end_seconds"])
    return m, summaries, writes, responses, timings, workers


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("prepare", "launch", "progress", "collect", "report"))
    p.add_argument("root", type=Path)
    p.add_argument("--writer")
    p.add_argument("--stage", choices=(REPLAY, CHAINS))
    p.add_argument("--authority", default="")
    args = p.parse_args()
    if args.action == "prepare":
        prepare(args.root, args.writer, args.stage, args.authority)
    elif args.action == "launch":
        launch(args.root)
    elif args.action == "collect":
        collect(args.root)
    elif args.action == "progress":
        print(json.dumps(progress(args.root)))
    else:
        manifest = io.read(args.root / "packet/manifest.json")
        if manifest["writer"] == qasper_question_aware.VERSION:
            from scripts.analyze_qasper_question_aware import report
        else:
            from scripts.analyze_writer_retention import report
        report(args.root)


if __name__ == "__main__":
    main()
