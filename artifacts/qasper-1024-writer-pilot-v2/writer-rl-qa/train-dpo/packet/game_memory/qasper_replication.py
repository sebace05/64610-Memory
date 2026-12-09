"""Paired 2048-token QASPER replication on the entire remaining eligible article pool."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import fcntl
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile

from . import checked_paper_memory as writer
from . import evaluation_io as io
from . import longbench_qasper as q
from . import longbench_qasper_modal as transport
from . import qasper_budget_pilot as baseline
from . import qasper_tool_pilot as previous

VERSION = "qasper-writer-replication-v1"
PARENT = "e79446fc352de72031d4fce041a73f7c4406d197a43220233917f435918b36b9"
BLOCKS = 8
LIMITS = previous.LIMITS
BLOCK_SECONDS = 10620  # Leaves 180s/block for the closed pre-inference provisioning attempt.


def settings():
    return {**previous.settings(), "version": VERSION, "writer_prompt": writer.AUTO_PROMPT_VERSION,
            "conditions": list(q.CONDITIONS), "same_articles_development_followup": False,
            "cohorts": {"development": 8, "fresh": 40}, "fresh_primary": "json_minus_prose_f1"}


def block_articles(selection):
    """One old article per block. Balance fresh articles by chunk count before viewing outcomes."""
    old = selection["selected_ids"]
    pool = selection["eligible_pool"]
    blocks = [[identity] for identity in old]
    sizes = [len(pool[identity]["chunks"]) for identity in old]
    fresh = sorted(set(pool) - set(old), key=lambda k: (-len(pool[k]["chunks"]), k))
    if len(set(old)) != BLOCKS or len(fresh) != 40:
        raise io.AuditError("fixed eligible pool differs")
    for identity in fresh:
        index = min(range(BLOCKS), key=lambda i: (sizes[i], i))
        blocks[index].append(identity)
        sizes[index] += len(pool[identity]["chunks"])
    return blocks


def jobs(data):
    schedule = baseline.jobs(data["contexts"], data["questions"], data["namespace"])
    return [job for job in schedule if job.get("budget", 2048) == 2048
            and (job["article_id"] != data["development_article"]
                 or job.get("format", job.get("condition")) in ("prose", "json"))]


def validate(data):
    if (data["version"] != VERSION or data["settings"] != settings()
            or data["parent_manifest"] != PARENT or not data["namespace"].startswith(VERSION + "/")):
        raise io.AuditError("replication settings/parent differ")
    articles = set()
    indices = []
    for key, group in data["contexts"].items():
        if (key != q.text_sha(group["context"]) or "".join(group["chunks"]) != group["context"]
                or key != group["source_sha256"] or len(group["row_indices"]) != 2
                or group["article_id"] in articles):
            raise io.AuditError("article/chunk identity differs")
        articles.add(group["article_id"])
        tail = group["tails"]["2048"]
        if tail["text"] != group["context"][tail["start"]:] or tail["tokens"] > 2048:
            raise io.AuditError("recent-text control differs")
        for index in group["row_indices"]:
            question = data["questions"][index]
            if set(question) != {"id", "input", "context_key"} or question["context_key"] != key:
                raise io.AuditError("reader question or label isolation differs")
            indices.append(index)
    if (sorted(indices) != list(range(len(data["questions"]))) or data["development_article"] not in articles
            or len({a["id"] for a in data["questions"]}) != len(indices) or data["jobs"] != jobs(data)):
        raise io.AuditError("paired question/job coverage differs")


def prepare(root, parent, tokenizer_path, instruction):
    manifest, original = previous.verify(parent)
    if manifest["manifest_sha256"] != PARENT or not instruction.strip():
        raise ValueError("frozen original pool and execution instruction required")
    if baseline.tokenizer_assets(tokenizer_path) != original["tokenizer_files"]:
        raise io.AuditError("tokenizer files differ")
    tok = q.runtime.cached_tokenizer(tokenizer_path)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    selection = io.read(parent/"sample.json")
    blocks = block_articles(selection)
    namespace = VERSION + "/" + uuid.uuid4().hex
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(parent/"sample.json", root/"private-sample.json")
    index = dict(version=VERSION, parent_manifest=PARENT, settings=settings(), blocks=[],
        sample_sha256=manifest["files"]["sample.json"], authorization=instruction,
        block_allocation_seconds=BLOCK_SECONDS, total_allocation_seconds=BLOCKS*BLOCK_SECONDS,
        sampling="All 40 eligible training articles outside the original 8. Two original single-span questions per article.",
        comparisons="Primary: JSON minus prose answer F1 on the 40 fresh articles. Secondary: notebook minus recent text; full and no-context references. Paired whole-article bootstrap within length stratum, 10000 draws, seed 0. Original eight used only for paired writer-version diagnostics.",
        qualitative="Trace both original annotated answers after each update. Check alias tokens and inspect source, notes and predictions for one predetermined fresh article per length stratum (lowest article ID), including both questions and formats.")
    sources = q._source_files()
    index["source_files"] = {name: io.sha(name) for name in sources}
    with zipfile.ZipFile(root/"source.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for name in sources:
            archive.write(name)
    for number, identities in enumerate(blocks):
        block = root/f"block-{number:02}"
        block.mkdir()
        data = dict(version=VERSION, parent_manifest=PARENT, settings=settings(),
            namespace=f"{namespace}/{block.name}", development_article=identities[0],
            template=original["template"], tokenizer_files=original["tokenizer_files"],
            authorization=instruction, resource_limits=dict(total_gpu_seconds=BLOCK_SECONDS,
                development_gpu_seconds=BLOCK_SECONDS), contexts={}, questions=[])
        for identity in identities:
            item = selection["eligible_pool"][identity]
            key = item["source_sha256"]
            group = {k:item[k] for k in ("article_id","source_sha256","source_tokens","chunks","context","stratum")}
            start = len(data["questions"])
            group.update(row_indices=[start, start+1], tails={"2048":q.recent_tail(item["context"], count, 2048)})
            if count(group["context"]) != group["source_tokens"] or any(count(c)>2048 for c in group["chunks"]):
                raise io.AuditError("pinned article/chunk recount differs")
            for chunk in group["chunks"]:
                for cls in writer.AUTO_WRITERS.values():
                    n = q.paper.prompt_tokens(tok, cls()._messages(cls().empty(), chunk, 2048))
                    if n + 2048 + 3 * LIMITS.writer_output_tokens + 1024 > LIMITS.context_tokens:
                        raise io.AuditError("writer repair envelope exceeds model context")
            for question in item["questions"]:
                full = q.reader_messages(data["template"], group["context"], question["input"])
                if q.paper.prompt_tokens(tok, full) + LIMITS.reader_output_tokens > LIMITS.context_tokens:
                    raise io.AuditError("full reader exceeds model context")
                data["questions"].append(dict(id=question["id"], input=question["input"], context_key=key))
            data["contexts"][key] = group
        data["jobs"] = jobs(data)
        validate(data)
        io.save(block/"inputs.json", data)
        index["blocks"].append(dict(name=block.name, articles=identities, input_sha256=io.sha(block/"inputs.json"),
                                   job_counts=dict(Counter(j["kind"] for j in data["jobs"]))))
    index["source_zip_sha256"] = io.sha(root/"source.zip")
    index["manifest_sha256"] = io.digest(index)
    io.save(root/"manifest.json", index)
    return index


def read_block(root, number, *, source=False):
    return read_frozen_block(root, number, validate, "private-sample.json", source)


def read_frozen_block(root, number, validate_data, private_name, source):
    index = io.read(root/"manifest.json")
    manifest_hash = index.pop("manifest_sha256")
    if io.digest(index) != manifest_hash or io.sha(root/private_name) != index["sample_sha256"]:
        raise io.AuditError("replication manifest or private sample differs")
    if source and any(io.sha(name) != sha for name,sha in index["source_files"].items()):
        raise io.AuditError("use the frozen replication source to launch or resume")
    item = index["blocks"][number]
    block = root/item["name"]
    if io.sha(block/"inputs.json") != item["input_sha256"]:
        raise io.AuditError("frozen block payload differs")
    data = io.read(block/"inputs.json")
    validate_data(data)
    data["manifest_sha256"] = manifest_hash
    return block, data


def run_shard(data, output, *, commit=lambda:None, loader=previous.load_model, deadline=None,
              clock=q.time.monotonic, units_root=None):
    validate(data)
    return execute_block(data, output, commit=commit, loader=loader, deadline=deadline, clock=clock, units_root=units_root)


def execute_block(data, output, *, commit, loader, deadline, clock, units_root):
    if loader is previous.load_model and (data.get("is_fake") or not data.get("authorization")
            or baseline.tokenizer_assets(q.cached_model_path()) != data["tokenizer_files"]):
        raise io.AuditError("execution authorization or serving tokenizer differs")
    units = Path(units_root) if units_root else Path("/results")/data["namespace"]/"units"
    status = q._run_shard(data, output, commit=commit, loader=loader, deadline=deadline,
                          clock=clock, units_root=units, limits=LIMITS)
    if status["complete"]:
        # One transfer includes every raw ledger and per-unit completion hash.
        with zipfile.ZipFile(Path(output)/"units.zip", "x", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(units.glob("*/*")):
                if path.is_file():
                    archive.write(path, path.relative_to(units.parent))
        commit()
    return status


def audit(data, units, tok):
    validate(data)
    return audit_block(data, units, tok)


def audit_block(data, units, tok):
    result = q._audit_coverage(data, units, count=lambda s:len(tok.encode(s, add_special_tokens=False)),
                               tok=tok, real=True, limits=LIMITS)
    for summary in result[0]:
        baseline.check_model(summary)
    return result


def wrong_gpu_before_inference(packet):
    """Only a verified, zero-call hardware rejection admits another allocation."""
    for path in packet.glob("collection-*/download/evaluation/runtime-cache.json"):
        folder = path.parent
        if ((packet/"budget-reconciled.json").exists() and not (folder/"model.json").exists()
                and io.read(folder.parent/"worker-outcome.json").get("delegated_calls") == 0
                and io.read(path)["runtime"]["gpu"] != q.GPU):
            return True
    return False


def run_block(root, number, *, read=read_block, development=True):
    block, data = read(root, number, source=True)
    with (block/"controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (block/"complete.json").exists():
            return
        for serial in range(8):
            name = f"{block.name}-part-{serial:02}"
            packet = block/name
            if not packet.exists():
                charged = sum(io.read(p)["charged_seconds"] for p in block.glob("*/budget-reconciled.json"))
                seconds = min(7200, data["resource_limits"]["total_gpu_seconds"] - charged)
                transport.prepare(packet, name, data, resource_seconds=seconds)
            if not (packet/"budget-reservation.json").exists():
                transport.reserve_budget(block, packet, development=development)
            if not (packet/"submission-reservation.json").exists():
                transport.launch(packet)
            if not (packet/"call-reference.json").exists():
                raise RuntimeError("submission acknowledgement missing; reconcile the recorded App")
            if not (packet/"budget-reconciled.json").exists():
                if not (packet/"call-outcome.json").exists() and not (packet/"call-error.json").exists():
                    try:
                        transport.wait_collect_stop(packet)
                    except Exception:
                        if wrong_gpu_before_inference(packet):
                            continue
                        raise
                else:
                    transport.shutdown_verified(packet)
                    download = transport.collect(packet)
                    transport.reconcile_budget(packet, download)
            rec = io.read(packet/"budget-reconciled.json")
            outcome = rec["outcome"]
            if (packet/"call-error.json").exists() or outcome["exit_status"]:
                if wrong_gpu_before_inference(packet):
                    continue
                raise RuntimeError(f"remote failure in {packet}; preserved all attempts")
            if outcome["evaluation_complete"]:
                received = [p.parent/"download/evaluation/units.zip" for p in packet.glob("collection-*/receipt.json")]
                path = next(p for p in received if p.is_file())
                io.save(block/"complete.json", dict(archive=str(path.relative_to(block)), sha256=io.sha(path),
                        planned_units=len(data["jobs"]), covered_writers=outcome["covered_writer_updates"],
                        covered_readers=outcome["covered_readers"]))
                return
            if not outcome["completed_units"]:
                raise RuntimeError(f"no progress in {packet}")
        raise RuntimeError("replication allocation limit reached")


def run_all(root, module="game_memory.qasper_replication"):
    def run_child(number):
        block = root/f"block-{number:02}"
        logs = Path(tempfile.mkdtemp(prefix="controller-", dir=block))
        with (logs/"output.log").open("x") as out:
            process = subprocess.run([sys.executable, "-u", "-m", module,
                "run-block", str(root), "--block", str(number)],
                stdout=out, stderr=subprocess.STDOUT)
        io.save(logs/"exit.json", dict(exit_status=process.returncode))
        print(f"{block.name} exit {process.returncode}", flush=True)
        return process.returncode
    with ThreadPoolExecutor(max_workers=BLOCKS) as pool:
        codes = list(pool.map(run_child, range(BLOCKS)))
    if any(codes):
        raise SystemExit(next(code for code in codes if code))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare","run","run-block"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--tokenizer", type=Path)
    parser.add_argument("--instruction")
    parser.add_argument("--block", type=int)
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.root, args.parent, args.tokenizer, args.instruction)
        print(result["manifest_sha256"])
    elif args.action == "run":
        run_all(args.root.resolve())
    else:
        run_block(args.root.resolve(), args.block)


if __name__ == "__main__":
    main()
