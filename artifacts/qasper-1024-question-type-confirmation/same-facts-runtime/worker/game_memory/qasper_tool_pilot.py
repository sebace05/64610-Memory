"""Fixed 2048-token v3 development rerun of the completed eight-article pilot."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import shutil
import uuid
import zipfile

from . import checked_paper_memory as writer
from . import evaluation_io as io
from . import longbench_qasper as q
from . import longbench_qasper_modal as transport
from . import model_runtime as runtime
from . import qasper_budget_pilot as baseline
from . import qasper_pilot_report as reporting

VERSION = "qasper-tool-pilot-v1"
BASELINE_MANIFEST = "80ff004a34ec529bc744930a1c6af71c5ee154c2340bd772c8c92e16b60f869c"
LIMITS = q.ExecutionLimits(2048, 65536, 10240, 128, 2048)
FINISH_MARGIN = 2700  # Three full outputs at prior slowest decode rate, 1.5x + saving.


def settings():
    return {**baseline.settings(), "version": VERSION, "budgets": [2048],
            "writer_prompt": writer.WRITER_PROMPT_VERSION, "writer_tool": writer.TOOL_VERSION,
            "max_tool_calls": writer.MAX_TOOL_CALLS,
            "conditions": ["prose", "json"], "same_articles_development_followup": True}


def jobs(contexts, questions, namespace):
    return [j for j in baseline.jobs(contexts, questions, namespace)
            if j.get("budget") == 2048 and j.get("format", j.get("condition")) in ("prose", "json")]


def build_data(original):
    namespace = VERSION + "/" + uuid.uuid4().hex
    contexts = deepcopy(original["contexts"])
    for group in contexts.values():
        group["tails"] = {"2048": group["tails"]["2048"]}
    data = dict(version=VERSION, settings=settings(), namespace=namespace,
                baseline_manifest_sha256=BASELINE_MANIFEST, training_sha256=runtime.TRAIN_SHA,
                contexts=contexts, questions=deepcopy(original["questions"]),
                template=original["template"], tokenizer_files=original["tokenizer_files"])
    data["jobs"] = jobs(contexts, data["questions"], namespace)
    validate(data)
    return data


def validate(data):
    if (data.get("version") != VERSION or data.get("settings") != settings()
            or not data.get("namespace", "").startswith(VERSION + "/")
            or data.get("baseline_manifest_sha256") != BASELINE_MANIFEST
            or data.get("training_sha256") != runtime.TRAIN_SHA):
        raise io.AuditError("tool pilot identity/settings differ")
    if len(data["contexts"]) != 8 or len(data["questions"]) != 16:
        raise io.AuditError("same eight articles and sixteen original questions required")
    indices = []
    for key, group in data["contexts"].items():
        if q.text_sha(group["context"]) != key or "".join(group["chunks"]) != group["context"]:
            raise io.AuditError("source/chunk bytes differ")
        if len(group["row_indices"]) != 2:
            raise io.AuditError("two questions per article required")
        for index in group["row_indices"]:
            if (set(data["questions"][index]) != {"id", "input", "context_key"}
                    or data["questions"][index]["context_key"] != key):
                raise io.AuditError("question alignment/label isolation differs")
        indices.extend(group["row_indices"])
    if sorted(indices) != list(range(16)) or len({x["id"] for x in data["questions"]}) != 16:
        raise io.AuditError("question coverage differs")
    if data["jobs"] != jobs(data["contexts"], data["questions"], data["namespace"]):
        raise io.AuditError("fixed 2048 prose/JSON scheduling differs")


def prepare(root, original_package, original_units, tokenizer_path, instruction):
    root, original_package = Path(root), Path(original_package)
    manifest, original = baseline.verify(original_package)
    if manifest["manifest_sha256"] != BASELINE_MANIFEST:
        raise io.AuditError("this rerun requires the original completed pilot")
    tok = runtime.cached_tokenizer(tokenizer_path)
    count = lambda text: len(tok.encode(text, add_special_tokens=False))
    summaries, writes, _ = baseline.audit(original, original_units, count=count, tok=tok)
    if baseline.tokenizer_assets(tokenizer_path) != original["tokenizer_files"]:
        raise io.AuditError("preparation tokenizer differs from original pinned assets")
    data = build_data(original)
    checks = []
    for key, group in data["contexts"].items():
        for fmt, cls in writer.WRITERS.items():
            for i, chunk in enumerate(group["chunks"]):
                if count(chunk) > 2048:
                    raise io.AuditError("original source chunk exceeds limit")
                n = q.paper.prompt_tokens(tok, cls()._messages(cls().empty(), chunk, 2048))
                bound = n + 2048 + 3*10240 + 1024
                if bound > 65536:
                    raise io.AuditError("three-attempt prompt envelope exceeds context")
                checks.append(dict(context_key=key, format=fmt, chunk_index=i, reserved_bound=bound))
    data.update(authorization=instruction,
                resource_limits=dict(total_gpu_seconds=21600, development_gpu_seconds=21600))
    root.mkdir(parents=True, exist_ok=False)
    package = root/"prepared"
    package.mkdir()
    subset = lambda j: j.get("budget") == 2048 and j.get("format", j.get("condition")) in ("prose", "json")
    selected_summaries = [s for s in summaries if subset(s["job"])]
    ids = {s["job"]["unit_id"] for s in selected_summaries}
    selected_responses = [e for d in Path(original_units).iterdir() if d.name in ids
                          for e in io._jsonl(d/"events.jsonl") if e["event"] == "model_response"]
    io.save(package/"baseline.json", dict(manifest_sha256=BASELINE_MANIFEST,
        package=str(original_package.resolve()), units=str(Path(original_units).resolve()),
        summaries=selected_summaries, writes=[w for w in writes if subset(w)],
        usage=reporting.usage(selected_responses)))
    shutil.copyfile(original_package/"sample.json", package/"sample.json")
    shutil.copyfile(original_package/"manifest.json", package/"baseline-manifest.json")
    io.save(package/"preflight.json", dict(checks=checks, writer_updates=len(checks),
        reader_calls=32, maximum_calls=3*len(checks)+32, actual_tool_use_verified=False))
    io.save(package/"inference.json", data)
    sources = q._source_files()
    with zipfile.ZipFile(package/"source.zip", "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sources:
            archive.write(name, name)
    record = dict(version=VERSION, settings=settings(), source_files={n:io.sha(n) for n in sources},
                  files={p.name:io.sha(p) for p in package.iterdir() if p.is_file()})
    record["manifest_sha256"] = io.digest(record)
    io.save(package/"manifest.json", record)
    io.save(root/"authority.json", dict(instruction=instruction, scope="96-unit same-article development pilot",
        operational_resource_bound_seconds=21600, resource_bound_selected_by="agent under authorized pilot scope"))
    return record


def verify(package, *, source=None):
    package = Path(package)
    manifest = io.read(package/"manifest.json")
    if (manifest["version"] != VERSION or manifest["settings"] != settings()
            or io.digest({k:v for k,v in manifest.items() if k != "manifest_sha256"}) != manifest["manifest_sha256"]
            or {p.name for p in package.iterdir() if p.is_file()} != set(manifest["files"]) | {"manifest.json"}):
        raise io.AuditError("tool pilot manifest differs")
    for name, sha in manifest["files"].items():
        if Path(name).name != name or io.sha(package/name) != sha:
            raise io.AuditError("tool pilot payload differs")
    with zipfile.ZipFile(package/"source.zip") as archive:
        if len(archive.namelist()) != len(set(archive.namelist())) or set(archive.namelist()) != set(manifest["source_files"]):
            raise io.AuditError("source archive coverage differs")
        for name, sha in manifest["source_files"].items():
            if q.text_sha(archive.read(name).decode()) != sha or source is not None and io.sha(Path(source)/name) != sha:
                raise io.AuditError("tool pilot source differs")
    data = io.read(package/"inference.json")
    validate(data)
    data["manifest_sha256"] = manifest["manifest_sha256"]
    return manifest, data


def load_model(output):
    return q.load_model(output, limits=LIMITS)


def run_shard(data, output, *, commit=lambda:None, loader=load_model, deadline=None,
              clock=q.time.monotonic, units_root=None):
    validate(data)
    if loader is load_model:
        if not data.get("authorization") or data.get("is_fake"):
            raise ValueError("real pilot authorization required")
        if baseline.tokenizer_assets(q.cached_model_path()) != data["tokenizer_files"]:
            raise io.AuditError("serving tokenizer differs from original pinned assets")
    return q._run_shard(data, output, commit=commit, loader=loader, deadline=deadline,
                        clock=clock, units_root=units_root, limits=LIMITS)


def audit(data, units, *, count=None, tok=None, real=True):
    validate(data)
    result = q._audit_coverage(data, units, count=count, tok=tok, real=real, limits=LIMITS)
    if real:
        for summary in result[0]:
            baseline.check_model(summary)
    return result


def report(package, units, output, tokenizer_path):
    _, data = verify(package)
    tok = runtime.cached_tokenizer(tokenizer_path)
    summaries, writes, responses = audit(data, units, count=lambda s:len(tok.encode(s,add_special_tokens=False)), tok=tok)
    selection = io.read(Path(package)/"sample.json")
    gold = {x["id"]:x for identity in selection["selected_ids"] for x in selection["eligible_pool"][identity]["questions"]}
    previous = io.read(Path(package)/"baseline.json")
    result = dict(version=VERSION, complete=True, manifest_sha256=data["manifest_sha256"],
                  usage=reporting.usage(responses), formats={}, chains=[], writes=writes, questions=[])
    for fmt in ("prose", "json"):
        subset = [w for w in writes if w["format"] == fmt]
        checks = [json.loads(e.removeprefix("notebook_check:")) for w in subset
                  for e in w["update_events"] if e.startswith("notebook_check:")]
        attempts = Counter(c["reason"] or "accepted" for c in checks)
        metrics = {}
        for label, ss in (("v3", summaries), ("v2", previous["summaries"])):
            scores = []
            for s in ss:
                j = s["job"]
                if j["kind"] != "reader" or j["condition"] != fmt:
                    continue
                question = data["questions"][j["question_index"]]
                score = q.grade(s["answer"], gold[question["id"]]["answers"])
                scores.append(score)
                result["questions"].append(dict(version=label, format=fmt, id=question["id"],prediction=s["answer"],**score))
            if len(scores) != 16:
                raise io.AuditError("incomplete scored question coverage")
            metrics[label] = {k:100*sum(s[k] for s in scores)/16 for k in ("f1", "exact_match")}
        old = [w for w in previous["writes"] if w["format"] == fmt]
        result["formats"][fmt] = dict(updates=len(subset), tool_calls=len(checks),
            valid_protocol_calls=sum(c["reason"] != "check_notebook_call_required" for c in checks),
            attempts=dict(attempts), fallbacks=sum("memory_fallback:previous_valid_memory" in w["update_events"] for w in subset),
            baseline_fallbacks=sum("memory_fallback:previous_valid_memory" in w["update_events"] for w in old),
            third_attempt_accepts=sum(sum(e.startswith("notebook_check:") for e in w["update_events"]) == 3
                and any(e.endswith("_accepted") for e in w["update_events"]) for w in subset), metrics=metrics)
        for key, group in data["contexts"].items():
            chain = [w for w in subset if w["context_key"] == key]
            accepted = [i for i,w in enumerate(chain) if any(e.endswith("_accepted") for e in w["update_events"])]
            result["chains"].append(dict(article_id=group["article_id"],format=fmt,updates=len(chain),
                accepted_updates=accepted,final_tokens=chain[-1]["stored_tokens"],
                final_notebook=chain[-1]["state"],trailing_fallbacks=len(chain)-1-max(accepted,default=-1)))
    result["limitations"] = ["Development follow-up on the same eight training articles; not independent accuracy evidence.",
        "V3 changes the tool protocol and permits three attempts instead of v2's two; effects are not isolated.",
        "Model, original questions, source chunks, 2048 allowance, 10240 generation cap and 65536 context match the baseline."]
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    io.save(output/"report.json", result)
    return result


def run(root):
    root = Path(root)
    _, data = verify(root/"prepared", source=Path.cwd())
    for shard in range(12):
        name = f"pilot-{shard:03}"
        packet = root/name
        plan = transport.prepare(packet, name, data, resource_seconds=7200)
        # The update is atomic: reserve all three full-cap generations before
        # starting it, using the original measured writer throughput.
        transport.reserve_budget(root, packet, development=True)
        try:
            transport.launch(packet)
            download = transport.wait_collect_stop(packet)
        except BaseException as error:
            io.save(packet/"controller-exit.json", dict(exit_status=1,error=repr(error)))
            collections = list(packet.glob("collection-*/download"))
            download = collections[0] if len(collections) == 1 else None
            runtime_path = download/"evaluation/runtime-cache.json" if download else None
            outcome = io.read(download/"worker-outcome.json") if download and (download/"worker-outcome.json").exists() else {}
            if (runtime_path is not None and runtime_path.exists()
                    and io.read(runtime_path)["runtime"]["gpu"] != q.GPU
                    and outcome.get("delegated_calls") == 0
                    and not (download/"evaluation/model.json").exists()
                    and (packet/"budget-reconciled.json").exists()):
                print(json.dumps(dict(shard=shard, wrong_gpu_before_weights=True, calls=0)),flush=True)
                continue
            raise
        io.save(packet/"controller-exit.json", dict(exit_status=0))
        outcome = io.read(download/"worker-outcome.json")
        print(json.dumps(dict(shard=shard,completed_units=outcome["covered_writer_updates"]+outcome["covered_readers"],
                             calls=outcome["delegated_calls"], complete=outcome["evaluation_complete"])),flush=True)
        if outcome["evaluation_complete"]:
            transport.collect_namespace(plan, data["namespace"], root/"collected")
            return
        if not outcome["completed_units"]:
            raise RuntimeError("pilot made no progress")
    raise RuntimeError("pilot allocation bound exhausted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "report"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--tokenizer-path", type=Path)
    args = parser.parse_args()
    if args.action == "run":
        run(args.root)
    else:
        result = report(args.root/"prepared", args.root/"collected/units", args.root/"report", args.tokenizer_path)
        print(json.dumps({k:result[k] for k in ("complete", "usage", "formats")}),flush=True)


if __name__ == "__main__":
    main()
