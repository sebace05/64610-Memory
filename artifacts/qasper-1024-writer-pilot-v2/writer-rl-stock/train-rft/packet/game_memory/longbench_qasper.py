"""LongBench v1 Qasper with checked v3 writers and the frozen v2 reader."""
from collections import Counter
import argparse
from dataclasses import asdict, dataclass
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import string
import os
import time
import traceback
import uuid
import zipfile

from . import evaluation_io as io
from . import model_runtime as runtime
from . import paper_memory as paper
from . import checked_paper_memory as checked_paper
from . import qasper_question_aware
from .components import MemoryContext, Message

VERSION = "longbench-qasper-memory-a10-v3"
CODE_REVISION = "2e00731f8d0bff23dc4325161044d0ed8af94c1e"
DATA_REVISION = "5e628be450b7e67fb7ae6e201bd6d8f7056f7672"
DATA_SHA = "29aa07d2a63f36f4fb8e8cd200a3428ee3126d750bde6af1c8f9bc41c2366854"
ARCHIVE_SHA = "cb45b11a4133c6bc1d6a44b0f8e701335ff1e543195db1103472e575857f7f64"
CONFIG_SHA = "56d22ad4f382169c2b8a11ff4c982a4a1bea096c8152b0f0b85b64686b157c30"
CONDITIONS = ("prose", "json", "recent_text", "full_article", "no_context")
BUDGET = 2048  # Maximum stored notebook tokens.
CHUNK = 2048  # Maximum new source tokens per update; independent of notebook size.
CONTEXT, WRITER_CAP, READER_CAP = 32768, 5120, 128
GPU = "NVIDIA A10"
READER_VERSION = "longbench-qasper-memory-a10-v2/upstream-reader-v2"


@dataclass(frozen=True)
class ExecutionLimits:
    """Explicit runner limits; None notebook size means a frozen per-job allowance."""
    notebook_tokens: int | None
    context_tokens: int
    writer_output_tokens: int
    reader_output_tokens: int
    source_chunk_tokens: int = 2048

    def budget(self, job):
        value = self.notebook_tokens if self.notebook_tokens is not None else job.get("budget")
        if job["kind"] == "reader" and job["condition"] in ("full_article", "no_context"):
            return 0
        if type(value) is not int or value < 1:
            raise io.AuditError("explicit notebook allowance required")
        return value


def initial_state(data, job):
    fmt = job.get("format", job.get("condition"))
    if data.get("stage") == "frozen_writer_replay" and job["kind"] == "writer":
        return data["contexts"][job["context_key"]]["previous"]
    if job.get("fit_only") and data.get("stage") == "technical" and fmt in paper.WRITERS:
        return data["contexts"][job["context_key"]]["initial_notes"][fmt]
    return writer_for(data, fmt, job.get("context_key")).empty() if fmt in paper.WRITERS else ""


def writer_for(data, format, context_key=None):
    version = data["settings"]["writer_prompt"]
    if version == "qasper-paragraph-json-v1":
        from .qasper_paragraph_memory import WRITERS
        return WRITERS[format]()
    if version == "paper-notebook-source-copy-v1":
        from .qasper_source_copy import SourceCopyWriter
        if format != "prose":
            raise ValueError("source-copy v1 stores prose statements")
        return SourceCopyWriter()
    if version == qasper_question_aware.ALL_VERSION:
        return qasper_question_aware.all_questions_writer(format, data["contexts"][context_key]["writer_questions"])
    if version == qasper_question_aware.VERSION:
        return qasper_question_aware.writer_for(format, data["contexts"][context_key]["writer_question"])
    if version.startswith("paper-notebook-retention-"):
        from . import qasper_writer_retention
        return qasper_writer_retention.writer_for(format, version)
    return paper.writer_for(format, version)


def default_limits():
    return ExecutionLimits(BUDGET, CONTEXT, WRITER_CAP, READER_CAP, CHUNK)


def chain_key(job):
    return (job.get("context_key"), job.get("format", job.get("condition")), job.get("budget"))


def settings():
    return dict(version=VERSION, notebook_tokens=BUDGET, source_chunk_tokens=CHUNK,
                context_tokens=CONTEXT, writer_output_tokens=WRITER_CAP,
                reader_output_tokens=READER_CAP, writer_prompt=checked_paper.WRITER_PROMPT_VERSION,
                writer_tool_version=checked_paper.TOOL_VERSION,
                writer_max_tool_calls=checked_paper.MAX_TOOL_CALLS,
                reader_prompt=READER_VERSION, model_id=runtime.MODEL_ID,
                model_revision=runtime.REVISION, gpu=GPU, dtype="float16",
                generation_seed=0, do_sample=False, num_beams=1,
                conditions=list(CONDITIONS))


def validate_protocol(data):
    if data.get("version") != VERSION or data.get("settings") != settings():
        raise io.AuditError("study version/settings differ; old results require archived source")
    if not data.get("namespace", "").startswith(VERSION + "/"):
        raise io.AuditError("fresh v3 study namespace required")


def cached_model_path():
    return Path("/cache/huggingface/hub/models--Qwen--Qwen3-4B-Instruct-2507/snapshots") / runtime.REVISION


def _source_files():
    return sorted([str(p) for directory in ("game_memory", "tests")
                   for p in Path(directory).glob("*.py")] +
                  ["README.md", "AGENTS.md", "requirements.txt", "requirements-model.txt",
                   "requirements-modal.txt", "pytest.ini"])


def _seal_package(output, data, **extra):
    io.save(output/"inference.json", data)
    manifest = dict(version=VERSION, settings=settings(), **extra,
                    source_files={name:io.sha(name) for name in _source_files()},
                    files={p.name:io.sha(p) for p in output.iterdir() if p.is_file()})
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(output/"manifest.json", manifest)
    return manifest


def verify_package(package, *, source=None):
    package = Path(package)
    manifest = io.read(package/"manifest.json")
    if (manifest.get("version") != VERSION or manifest.get("settings") != settings()
            or io.digest({k:v for k,v in manifest.items() if k != "manifest_sha256"})
            != manifest.get("manifest_sha256")):
        raise io.AuditError("package study/settings/manifest identity differs")
    expected = set(manifest["files"]) | {"manifest.json"}
    if {p.name for p in package.iterdir() if p.is_file()} != expected:
        raise io.AuditError("package file coverage differs")
    if source is not None and set(manifest["source_files"]) != set(_source_files()):
        raise io.AuditError("current source inventory differs")
    for name, sha in manifest["files"].items():
        if Path(name).name != name or io.sha(package/name) != sha:
            raise io.AuditError("package bytes differ: " + name)
    with zipfile.ZipFile(package/"source.zip") as archive:
        if (len(archive.namelist()) != len(set(archive.namelist()))
                or set(archive.namelist()) != set(manifest["source_files"])):
            raise io.AuditError("package source inventory differs")
        for name, sha in manifest["source_files"].items():
            if (Path(name).is_absolute() or ".." in Path(name).parts
                    or hashlib.sha256(archive.read(name)).hexdigest() != sha
                    or source is not None and io.sha(Path(source)/name) != sha):
                raise io.AuditError("archived/current source differs: " + name)
    data = io.read(package/"inference.json")
    validate_protocol(data)
    data["manifest_sha256"] = manifest["manifest_sha256"]
    return manifest, data


def prepare(release, config, output, tokenizer):
    """CPU/tokenizer only. Always create a fresh package; no launch or weights."""
    template = reader_template(config)
    rows, _ = load_release(release)
    checked = preflight(release, template, tokenizer)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(release, output/"qasper.jsonl")
    shutil.copyfile(config, output/"dataset2prompt.json")
    io.save(output/"preflight.json", checked)
    with zipfile.ZipFile(output/"source.zip", "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in _source_files():
            archive.write(name, name)
    questions = [dict(id=row["_id"], input=row["input"], context_key=text_sha(row["context"])) for row in rows]
    data = dict(version=VERSION, settings=settings(), namespace=VERSION+"/"+uuid.uuid4().hex,
                contexts=checked["contexts"], questions=questions, template=template,
                jobs=jobs_from_preflight(checked, questions))
    return _seal_package(output, data, prepared_utc=datetime.now(timezone.utc).isoformat(),
                         gates=dict(passed=False), workload=dict(writer_updates=checked["writer_updates"],
                         reader_calls=checked["primary_reader_calls"], maximum_calls=checked["maximum_calls"]))


def freeze(package, output, gates_path, estimate_path, authorization_path):
    """Freeze reviewed fit evidence, estimates, and a separately supplied authority."""
    parent, data = verify_package(package, source=Path.cwd())
    gates, estimate, authority = map(io.read, (gates_path, estimate_path, authorization_path))
    if gates.get("passed") is not True or gates.get("settings_sha256") != io.digest(settings()):
        raise ValueError("passed technical gates for the exact v3 settings required")
    if not isinstance(authority.get("instruction"), str) or not authority["instruction"].strip():
        raise ValueError("explicit new inference execution authorization required")
    limits = {key:authority.get(key) for key in ("total_gpu_seconds", "development_gpu_seconds")}
    if (any(type(value) is not int or value <= 0 for value in limits.values())
            or limits["development_gpu_seconds"] > limits["total_gpu_seconds"]):
        raise ValueError("explicit positive total/development resource ceilings required")
    for key in ("writer_seconds_per_update", "reader_seconds_per_call", "save_seconds_per_unit",
                "allocation_overhead_seconds", "projected_gpu_seconds"):
        if (type(estimate.get(key)) not in (int, float) or not math.isfinite(estimate[key])
                or estimate[key] <= 0):
            raise ValueError("positive finite measured resource estimate required: " + key)
    if estimate["projected_gpu_seconds"] > limits["total_gpu_seconds"]:
        raise ValueError("projected evaluation exceeds the authorized resource ceiling")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name in ("qasper.jsonl", "dataset2prompt.json", "preflight.json", "source.zip"):
        shutil.copyfile(Path(package)/name, output/name)
    for path, name in ((gates_path,"technical-gates.json"), (estimate_path,"estimate.json"),
                       (authorization_path,"authorization.json")):
        shutil.copyfile(path, output/name)
    data.pop("manifest_sha256")
    data.update(authorization=authority["instruction"], resource_limits=limits, is_fake=gates.get("fixture", False))
    return _seal_package(output, data, parent_manifest_sha256=parent["manifest_sha256"],
                         gates=gates, estimate=estimate, resource_limits=limits, workload=parent["workload"])


def text_sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_release(path, *, real=True):
    path = Path(path)
    if real and io.sha(path) != DATA_SHA:
        raise ValueError("released Qasper bytes differ")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    ids, groups = set(), {}
    for index, row in enumerate(rows):
        identity = row["_id"]
        if not isinstance(identity, str) or not identity or identity in ids:
            raise ValueError("missing/duplicate released ID")
        ids.add(identity)
        if (any(not isinstance(row[k], str) or not row[k].strip() for k in ("context", "input"))
                or not isinstance(row["answers"], list) or not row["answers"]
                or any(not isinstance(a, str) or not a.strip() for a in row["answers"])):
            raise ValueError("empty/invalid question, context or accepted answers")
        key = text_sha(row["context"])
        group = groups.setdefault(key, dict(context=row["context"], row_indices=[]))
        if group["context"] != row["context"]:
            raise ValueError("context hash collision")
        group["row_indices"].append(index)
    if real and (len(rows) != 200 or len(groups) != 148):
        raise ValueError("expected 200 questions and 148 exact contexts")
    return rows, groups


def reader_template(path):
    """Extract exactly from the hash-pinned upstream file, without text repair."""
    if io.sha(path) != CONFIG_SHA:
        raise ValueError("pinned reader config differs")
    template = json.loads(Path(path).read_text())["qasper"]
    if set(re.findall(r"\{(.*?)\}", template)) != {"context", "input"}:
        raise ValueError("reader substitutions differ")
    return template


def reader_messages(template, context, question):
    """One common concise-but-complete reader for every context condition."""
    return (Message("user", paper.READER_COMPLETENESS_INSTRUCTION + "\n\n"
                    + template.format(context=context, input=question)),)


def recent_tail(text, count, limit=BUDGET):
    """Contiguous Unicode-character suffix; binary-search boundary, then fill left.

    BPE lengths need not be monotonic. This deterministic policy validates the
    result and fills adjacent characters until the immediately preceding one
    fails. It does not claim a globally longest suffix across BPE discontinuities.
    """
    if count(text) <= limit:
        return dict(text=text, start=0, tokens=count(text))
    low, high = 0, len(text)
    while low < high:
        mid = (low + high) // 2
        if count(text[mid:]) <= limit:
            high = mid
        else:
            low = mid + 1
    start = low
    while start and count(text[start - 1:]) <= limit:
        start -= 1
    tail = text[start:]
    if count(tail) > limit or tail.encode().decode() != tail:
        raise ValueError("invalid suffix")
    return dict(text=tail, start=start, tokens=count(tail))


# English QA functions attributed to THUDM/LongBench, MIT license, pinned above.
# Preserve upstream arithmetic, including zero overlap for two empty strings.
def normalize_answer(s):
    text = "".join(ch for ch in s.lower() if ch not in set(string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", text).split())


def qa_f1_score(prediction, ground_truth, **kwargs):
    prediction_tokens = normalize_answer(prediction).split()
    ground_truth_tokens = normalize_answer(ground_truth).split()
    common = Counter(prediction_tokens) & Counter(ground_truth_tokens)
    num_same = sum(common.values())
    if num_same == 0:
        return 0
    precision = 1.0 * num_same / len(prediction_tokens)
    recall = 1.0 * num_same / len(ground_truth_tokens)
    return (2 * precision * recall) / (precision + recall)


def grade(prediction, aliases):
    return dict(f1=max(qa_f1_score(prediction, a) for a in aliases),
                exact_match=max(normalize_answer(prediction) == normalize_answer(a) for a in aliases))


def preflight(release, template, tok):
    rows, groups = load_release(release)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    contexts, maximum = {}, 0
    for key, group in groups.items():
        text = group["context"]
        chunks = paper.chunk_text(text, CHUNK, count)
        cursor, boundaries, checks = 0, [], []
        for chunk in chunks:
            boundaries.append(dict(start=cursor, end=cursor + len(chunk), tokens=count(chunk),
                                   sha256=text_sha(chunk)))
            cursor += len(chunk)
            for fmt, cls in checked_paper.WRITERS.items():
                writer = cls()
                n = paper.prompt_tokens(tok, writer._messages(writer.empty(), chunk, BUDGET))
                # Conservative calibrated headroom, actual prompts checked again.
                checks.append(dict(format=fmt, chunk_index=len(boundaries)-1,
                    empty_prompt_tokens=n, reserved_bound=n + BUDGET + 3*WRITER_CAP + 1024))
        tail = recent_tail(text, count, BUDGET)
        readers = []
        for index in group["row_indices"]:
            row = rows[index]
            for condition, ctx in (("full_article", text), ("recent_text", tail["text"]), ("no_context", "")):
                messages = reader_messages(template, ctx, row["input"])
                n = paper.prompt_tokens(tok, messages)
                readers.append(dict(id=row["_id"], condition=condition, input_tokens=n,
                                    reserved_bound=n+READER_CAP))
                if condition == "full_article":
                    maximum = max(maximum, n)
            # Bounded contexts do not exist until generated; actual checks required.
            n = paper.prompt_tokens(tok, reader_messages(template, "", row["input"]))
            readers.append(dict(id=row["_id"], condition="prose/json", reserved_bound=n+BUDGET+512+READER_CAP))
        bounds = [x["reserved_bound"] for x in checks + readers]
        if max(bounds) > CONTEXT:
            raise ValueError("preflight context headroom exceeded")
        contexts[key] = dict(**group, source_tokens=count(text), chunks=chunks,
            boundaries=boundaries, tail=tail, writer_checks=checks, reader_checks=readers)
    c = sum(len(x["chunks"]) for x in contexts.values())
    # No reliable original paper IDs are included in this release. Use exact
    # contexts as uncertainty clusters; never infer IDs from answer predictions.
    return dict(version=VERSION, settings=settings(), contexts=contexts, ordered_ids=[r["_id"] for r in rows],
        intended_pairs=[[r["_id"], c] for r in rows for c in CONDITIONS],
        total_chunks=c, writer_updates=2*c, primary_reader_calls=1000,
        calls_before_repairs=2*c+1000, maximum_calls=2*checked_paper.MAX_TOOL_CALLS*c+1000,
        longest_full_reader_prompt=maximum, template_sha256=text_sha(template),
        tail_policy="Unicode character suffix; binary search, then adjacent left fill; exact source characters",
        uncertainty_clusters="exact context SHA256; release provides no original paper IDs",
        slices=dict(answer_type="all aliases normalize into yes/no, unanswerable, or other; mixed separate",
                    length="Qwen source tokens: <4096, 4096..8191, >=8192"),
        error_sample="first 5 released IDs with an error in each condition; first 5 JSON>prose and prose>JSON F1 disagreements",
        test_predictions=0)


def development_jobs(s02, training, preflight, template, tok):
    """Fresh v3 training-only notebook chains, common readers, and a long fit check."""
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    source = paper.full_text(s02)
    tail = recent_tail(source, count, BUDGET)
    key = text_sha(source)
    contexts = {key:dict(context=source, source_tokens=count(source),
                        chunks=paper.chunk_text(source, CHUNK, count), tail=tail,
                        row_indices=list(range(len(s02["questions"]))))}
    questions = [dict(id=question["question_id"], input=question["question"], context_key=key)
                 for question in s02["questions"]]
    jobs = jobs_from_preflight(dict(contexts=contexts), questions)
    tests = [" ".join(g["context"].casefold().split()) for g in preflight["contexts"].values()]
    target = preflight["longest_full_reader_prompt"]
    candidates = []
    for identity, record in training.items():
        item = dict(qasper_id=identity, title=record["title"], abstract=record["abstract"],
            paragraphs=[dict(section=s["section_name"], text=p)
                for s in record["full_text"] for p in s["paragraphs"] if p.strip()])
        text = paper.full_text(item)
        if len(text) >= 60000 and record["qas"]:
            candidates.append((len(text), identity, item, record["qas"][0]))
    for _, identity, item, question in sorted(candidates):
        title = " ".join(item["title"].casefold().split())
        anchors = [" ".join(p["text"].casefold().split())[:240]
                   for p in item["paragraphs"] if len(p["text"].split()) >= 50][:3]
        if any(title in t or any(a in t for a in anchors) for t in tests):
            continue
        text = paper.full_text(item)
        n = paper.prompt_tokens(tok, reader_messages(template, text, question["question"]))
        if target <= n and n+READER_CAP <= CONTEXT:
            jobs.append(dict(kind="reader", unit_id="long-fit", condition="full_article",
                id=question["question_id"], context=text, question=question["question"],
                fit_only=True, qasper_id=identity, rendered_input_tokens=n,
                required_minimum=target, source_tokens=count(text)))
            data = dict(version=VERSION, settings=settings(), contexts=contexts, questions=questions,
                        namespace=VERSION+"/development-"+uuid.uuid4().hex, template=template, jobs=jobs,
                        fit_selection="smallest character length then ID; natural nonoverlapping train paper meeting rendered test bound",
                        training_sha256=runtime.TRAIN_SHA, test_predictions=0)
            data["manifest_sha256"] = io.digest(data)
            return data
    raise ValueError("no natural training fit fixture; documented concatenation required")


def load_model(output, *, limits=None):
    """The new study owns its A10 guard; historical calibrations stay untouched."""
    limits = limits or default_limits()
    from . import transformers_model as tm
    os.environ.update(runtime.ENV)
    config = tm.TransformersConfig(revision=runtime.REVISION, dtype="float16", device="cuda",
        context_limit=limits.context_tokens, reader_max_new_tokens=limits.reader_output_tokens,
        memory_max_new_tokens=limits.writer_output_tokens, generation_seed=0, local_files_only=True)
    runtime_info, cfg = runtime.runtime_and_cache(tm, config, cached_model_path())
    io.save(output/"runtime-cache.json", runtime_info)
    if runtime_info["runtime"]["gpu"] != GPU or cfg.get("max_position_embeddings", 0) < limits.context_tokens:
        raise RuntimeError(f"actual NVIDIA A10 and configured context required before weights; got {runtime_info['runtime']['gpu']!r}")
    model = tm.TransformersModel(config)
    io.save(output/"model.json", model.metadata)
    return model


class CheckedModel:
    def __init__(self, model, limits=None):
        self.model, self.calls = model, 0
        self.limits = limits or default_limits()

    @property
    def metadata(self):
        return self.model.metadata

    def count_tokens(self, text):
        return self.model.count_tokens(text)

    def generate(self, messages, *, purpose):
        tok = getattr(self.model, "_tokenizer", None)
        prompt = (tok.apply_chat_template([asdict(m) for m in messages], tokenize=False,
                  add_generation_prompt=True) if tok is not None else None)
        n = len(tok.encode(prompt, add_special_tokens=False)) if tok is not None else None
        cap = self.limits.reader_output_tokens if purpose == "reader" else self.limits.writer_output_tokens
        if n is not None and n+cap > self.limits.context_tokens:
            raise ValueError("actual prompt overflow; never truncate")
        self.calls += 1
        result = self.model.generate(messages, purpose=purpose)
        if n is not None and n != result.input_tokens:
            raise ValueError("backend prompt token accounting differs")
        return replace(result, metadata={**result.metadata,
            "rendered_prompt_sha256": text_sha(prompt) if prompt is not None else None,
            "messages_sha256": io.digest([asdict(m) for m in messages]),
            "reference_input_tokens": n})


class DurableUnit(io.Unit):
    """Use the existing raw ledger, committing inputs before delegation."""
    def __init__(self, *args, commit, **kwargs):
        self.commit = commit
        super().__init__(*args, **kwargs)

    def _emit(self, event, **data):
        super()._emit(event, **data)
        handle = self.files["events.jsonl"]
        handle.flush()
        os.fsync(handle.fileno())
        # Rejected primary responses are included in the next repair's input
        # commit; accepted responses are included in complete(). Avoid a second
        # remote commit between a response and its immediately saved decision.
        if event in ("model_request", "model_error"):
            self.commit()


def jobs_from_preflight(preflight, questions):
    """Question-blind writer order, then readers of the verified frozen notes."""
    jobs = []
    for key, group in preflight["contexts"].items():
        for fmt in ("prose", "json"):
            for index in range(len(group["chunks"])):
                jobs.append(dict(kind="writer", context_key=key, format=fmt, chunk_index=index,
                                 unit_id=f"w-{key}-{fmt}-{index:03}"))
        for index in group["row_indices"]:
            question = questions[index]
            if question["context_key"] != key:
                raise ValueError("question/context alignment differs")
            for condition in CONDITIONS:
                jobs.append(dict(kind="reader", context_key=key, condition=condition,
                                 question_index=index, unit_id=f"r-{index:03}-{condition}"))
    return jobs


def _events(directory):
    io.verify_completion(directory)
    events = io._jsonl(directory/"events.jsonl")
    requests = [e for e in events if e["event"] == "model_request"]
    responses = [e for e in events if e["event"] == "model_response"]
    if (len(events) != 2*len(requests) or len(requests) != len(responses)
            or [e["sequence"] for e in events] != list(range(len(events)))):
        raise io.AuditError("incomplete physical request coverage")
    for i, (req, res) in enumerate(zip(requests, responses)):
        if (events[2*i] != req or events[2*i+1] != res or req["request_id"] != i
                or res["request_id"] != i or req["purpose"] != res["purpose"]):
            raise io.AuditError("request identity/order differs")
    return requests, responses, io.read(directory/"summary.json")


def audit_unit(directory, job, data, predecessor, *, count=None, tok=None, real=True, limits=None):
    """Replay syntax/size decisions and exact prompts from preserved raw outputs."""
    limits = limits or default_limits()
    budget = limits.budget(job)
    directory = Path(directory)
    requests, responses, summary = _events(directory)
    if (summary["job"] != job or summary["manifest_sha256"] != data["manifest_sha256"]
            or summary["predecessor_sha256"] != text_sha(predecessor)):
        raise io.AuditError("unit/predecessor/frozen manifest identity differs")
    if real:
        meta = summary["model"]
        expected = dict(is_fake=False, gpu=GPU, revision=runtime.REVISION, dtype="float16",
            generation_seed=0, context_limit=limits.context_tokens, memory_max_new_tokens=limits.writer_output_tokens,
            reader_max_new_tokens=limits.reader_output_tokens, num_beams=1, do_sample=False, use_model_defaults=False)
        if any(meta.get(k)!=v for k,v in expected.items()):
            raise io.AuditError("pinned actual model identity differs")
    for req, res in zip(requests, responses):
        if real:
            meta = res["metadata"]
            cap = limits.reader_output_tokens if req["purpose"] == "reader" else limits.writer_output_tokens
            if (meta.get("messages_sha256") != io.digest(req["messages"])
                    or meta.get("reference_input_tokens") != res["input_tokens"]
                    or not meta.get("rendered_prompt_sha256")
                    or meta.get("max_new_tokens") != cap or res["input_tokens"]+cap > limits.context_tokens
                    or meta.get("do_sample") is not False or meta.get("num_beams") != 1
                    or meta.get("use_model_defaults") is not False):
                raise io.AuditError("actual prompt/generation accounting differs")
            if tok is not None:
                rendered = tok.apply_chat_template(req["messages"], tokenize=False, add_generation_prompt=True)
                if (text_sha(rendered) != meta["rendered_prompt_sha256"]
                        or len(tok.encode(rendered, add_special_tokens=False)) != res["input_tokens"]):
                    raise io.AuditError("independent actual prompt recount differs")
    if job["kind"] == "reader":
        messages = _reader_job(job, data, predecessor)
        if (len(requests) != 1 or requests[0]["messages"] != [asdict(m) for m in messages]
                or requests[0]["purpose"] != (job.get("fit_purpose", "reader") if data.get("stage") == "technical" else "reader") or summary["answer"] != responses[0]["text"]
                or io._jsonl(directory/"writes.jsonl")):
            raise io.AuditError("reader routing/input/output differs")
        return summary
    writer = writer_for(data, job["format"], job["context_key"])
    chunk = data["contexts"][job["context_key"]]["chunks"][job["chunk_index"]]
    messages = writer._messages(predecessor, chunk, budget)
    recounts = summary["recounts"]
    def stored_count(s):
        recorded = recounts["counts"][text_sha(s)]
        if count is not None and count(s) != recorded:
            raise io.AuditError("independent stored-token recount differs")
        return recorded
    if stored_count(predecessor) > budget:
        raise io.AuditError("predecessor over allowance")
    if getattr(writer, "uses_edits", False):
        from .qasper_writer_retention import replay_guard
        result = replay_guard(writer, predecessor, chunk, budget, requests, responses, stored_count)
        expected_write = dict(previous_state=predecessor, state=result.memory, update_events=list(result.events))
        if (io._jsonl(directory/"writes.jsonl") != [expected_write] or summary["state"] != result.memory
                or summary["stored_tokens"] != stored_count(result.memory) or summary["stored_tokens"] > budget):
            raise io.AuditError("guarded merge/overflow/fallback replay differs")
        return summary
    events, accepted, state = [], False, predecessor
    checked = "tool_version" in writer.metadata
    maximum_calls = writer.metadata["max_repairs"] + 1
    if not 1 <= len(requests) <= maximum_calls:
        raise io.AuditError("writer repair ceiling differs")
    for i, (req, res) in enumerate(zip(requests, responses)):
        purpose = "memory_repair" if i else "memory"
        if accepted or req["purpose"] != purpose or req["messages"] != [asdict(m) for m in messages]:
            raise io.AuditError("writer evidence/repair routing differs")
        if checked:
            check = writer.check_call(res["text"], budget, stored_count)
            events.append(writer.tool_event(check))
            candidate, reason = check.state, check.reason
        else:
            candidate, reason = io._candidate(job["format"], res["text"])
            if candidate is not None and stored_count(candidate) > budget:
                reason = f"over_budget:{stored_count(candidate)}>{budget}"
        if reason is None:
            if candidate != (res["text"][len(writer.call_prefix):] if checked else res["text"]):
                events.append(purpose+"_json_canonicalized")
            events.append(purpose+"_accepted")
            state, accepted = candidate, True
        else:
            events.append(purpose+"_rejected:"+reason)
            messages = (*messages, Message("assistant", res["text"]), Message("user",
                writer.tool_feedback(check, res["text"]) if checked else writer._repair_message(reason, budget)))
    if not accepted:
        if len(requests) != maximum_calls:
            raise io.AuditError("missing permitted repair")
        events.append("memory_fallback:previous_valid_memory")
    writes = io._jsonl(directory/"writes.jsonl")
    if (len(writes) != 1 or writes[0]["previous_state"] != predecessor or writes[0]["state"] != state
            or writes[0]["update_events"] != events or summary["state"] != state
            or summary["stored_tokens"] != stored_count(state) or stored_count(state) > budget):
        raise io.AuditError("strict fallback/validation replay differs")
    return summary


def _reader_job(job, data, notes):
    if job.get("fit_only") and data.get("stage") == "technical" and "fit_messages" in job:
        return tuple(Message(**m) for m in job["fit_messages"])
    if "context" in job:  # Development smoke: supplied, frozen S02 notebooks.
        return reader_messages(data["template"], job["context"], job["question"])
    group = data["contexts"][job["context_key"]]
    condition = job["condition"]
    context = (notes if condition in ("prose", "json") else group["context"]
        if condition == "full_article" else (group["tails"][str(job["budget"])]["text"] if "budget" in job else group["tail"]["text"]) if condition == "recent_text" else "")
    question = data["questions"][job["question_index"]]["input"]
    return reader_messages(data["template"], context, question)


def run_shard(data, output, *, commit=lambda: None, loader=load_model,
              deadline=None, clock=time.monotonic, units_root=None):
    """Resume only completed, audited units. Partial/unknown requests fail closed."""
    validate_protocol(data)
    if loader is load_model:
        if data.get("is_fake"):
            raise ValueError("fixture packages cannot load real weights")
        if not data.get("authorization"):
            raise ValueError("new inference execution authorization required before loading weights")
    return _run_shard(data, output, commit=commit, loader=loader, deadline=deadline,
                      clock=clock, units_root=units_root, limits=default_limits())


def _run_shard(data, output, *, commit, loader, deadline, clock, units_root, limits):
    """Shared executor. Callers validate their own immutable study protocol first."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    units = Path(units_root) if units_root is not None else Path("/results")/data["namespace"]/"units"
    units.mkdir(parents=True, exist_ok=True)
    started = clock()
    deadline = deadline if deadline is not None else started+5700
    original, unit, model = None, None, None
    status = dict(complete=False, delegated_calls=0, completed_units=[], reused_units=0,
        covered_writer_updates=0, covered_readers=0, covered_writer_seconds=0., covered_reader_seconds=0., unit_timings=[])
    states, consumed = {}, {}
    try:
        model = CheckedModel(loader(output), limits)
        if model.metadata.get("is_fake") is False:
            for group in data["contexts"].values():
                if "".join(group["chunks"]) != group["context"]:
                    raise io.AuditError("source chunks are not lossless")
                if model.count_tokens(group["context"]) != group["source_tokens"]:
                    raise io.AuditError("preflight tokenizer count differs from the actual model")
                if any(model.count_tokens(chunk) > limits.source_chunk_tokens for chunk in group["chunks"]):
                    raise io.AuditError("actual source chunk exceeds the declared token limit")
                tails = group.get("tails", {str(limits.notebook_tokens): group.get("tail", {})})
                for budget, tail in tails.items():
                    if model.count_tokens(tail["text"]) > int(budget):
                        raise io.AuditError("actual recent-text control exceeds the notebook allowance")
        tok = getattr(model.model, "_tokenizer", None)
        for job in data["jobs"]:
            key = chain_key(job)
            budget = limits.budget(job)
            previous = states.get(key, initial_state(data, job))
            if job["kind"] == "writer":
                if job["chunk_index"] != consumed.get(key, 0):
                    raise io.AuditError("chain order/reset differs")
            elif key[1] in paper.WRITERS and "context" not in job:
                if consumed.get(key) != len(data["contexts"][key[0]]["chunks"]):
                    raise io.AuditError("reader requested before complete notebook")
            directory = units/job["unit_id"]
            if directory.exists():
                summary = audit_unit(directory, job, data, previous, count=model.count_tokens,
                                     tok=tok, real=model.metadata.get("is_fake") is False, limits=limits)
                status["reused_units"] += 1
            else:
                if clock() >= (deadline(job) if callable(deadline) else deadline):
                    break
                # One update, including its repair, is indivisible. No deadline
                # check inside that pair; the controller reserves a finish margin.
                unit_started = time.perf_counter()
                unit = DurableUnit(directory, model, float("inf"), clock, commit=commit)
                unit.context = dict(step=0, **job)
                summary = dict(job=job, manifest_sha256=data["manifest_sha256"],
                    predecessor_sha256=text_sha(previous), model=model.metadata)
                if job["kind"] == "writer":
                    writer = writer_for(data, job["format"], job["context_key"])
                    chunk = data["contexts"][job["context_key"]]["chunks"][job["chunk_index"]]
                    result = writer.update(previous, chunk, MemoryContext(budget), unit.logged)
                    io._write_line(unit.files["writes.jsonl"], dict(previous_state=previous,
                        state=result.memory, update_events=list(result.events)))
                    if getattr(writer, "uses_edits", False):
                        # Count the exact merged text, including drafts that triggered compression.
                        counts = {item["text_sha256"]:item["count"] for item in unit.counter.counts}
                        for text in (previous, result.memory):
                            counts[text_sha(text)] = model.count_tokens(text)
                        recounts = dict(evidence="serving_tokenizer_during_merge", counts=counts)
                    else:
                        texts = [previous, result.memory]
                        for response in io._jsonl(directory/"events.jsonl"):
                            if response["event"] == "model_response":
                                if "tool_version" in writer.metadata:
                                    candidate = writer.check_call(response["text"], budget, model.count_tokens).state
                                else:
                                    candidate, _ = io._candidate(job["format"], response["text"])
                                if candidate is not None:
                                    texts.append(candidate)
                        recounts = paper._recounts(model.model, texts)
                    summary.update(state=result.memory, stored_tokens=model.count_tokens(result.memory),
                        recounts=recounts)
                else:
                    result = unit.logged.generate(_reader_job(job, data, previous),
                        purpose=job.get("fit_purpose", "reader") if data.get("stage") == "technical" else "reader")
                    summary["answer"] = result.text
                summary["end_to_end_seconds"] = time.perf_counter()-unit_started
                unit.complete(summary, commit)
                status["unit_timings"].append(dict(unit_id=job["unit_id"],
                    end_to_end_seconds=time.perf_counter()-unit_started,
                    completion_commit_seconds=time.perf_counter()-unit_started-summary["end_to_end_seconds"]))
                unit = None
                audit_unit(directory, job, data, previous, count=model.count_tokens, tok=tok,
                           real=model.metadata.get("is_fake") is False, limits=limits)
                status["completed_units"].append(job["unit_id"])
            if job["kind"] == "writer":
                states[key] = summary["state"]
                consumed[key] = job["chunk_index"]+1
            _, covered_responses, _ = _events(directory)
            label = "writer" if job["kind"]=="writer" else "reader"
            status["covered_writer_updates" if label=="writer" else "covered_readers"] += 1
            status["covered_"+label+"_seconds"] += sum(r["elapsed_seconds"] for r in covered_responses)
        else:
            status["complete"] = True
    except BaseException as error:
        original = error
        status.update(error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        if unit is not None:
            unit.close()
        status.update(delegated_calls=model.calls if model else 0, end_to_end_seconds=clock()-started)
        try:
            io.save(output/"status.json", status)
            commit()
        except BaseException as cleanup:
            if original is None:
                raise
            original.add_note(f"Persisting shard status also failed: {cleanup!r}")
    return status


def audit_coverage(data, units, *, real=True, count=None, tok=None):
    """Every intended job must exist exactly once; no shortened denominators."""
    validate_protocol(data)
    return _audit_coverage(data, units, real=real, count=count, tok=tok, limits=default_limits())


def _audit_coverage(data, units, *, real, count=None, tok=None, limits):
    units = Path(units)
    expected = [j["unit_id"] for j in data["jobs"]]
    actual = [p.name for p in units.iterdir() if p.is_dir()]
    if len(expected) != len(set(expected)) or set(actual) != set(expected):
        raise io.AuditError("incomplete/extra unit coverage")
    states, summaries, responses, writer_rows = {}, [], [], []
    for job in data["jobs"]:
        key = chain_key(job)
        previous = states.get(key, initial_state(data, job))
        summary = audit_unit(units/job["unit_id"], job, data, previous, count=count, tok=tok, real=real, limits=limits)
        summaries.append(summary)
        req, res, _ = _events(units/job["unit_id"])
        responses.extend(res)
        if job["kind"] == "writer":
            states[key] = summary["state"]
            write = io._jsonl(units/job["unit_id"]/"writes.jsonl")[0]
            writer_rows.append(dict(**job, **write, stored_tokens=summary["stored_tokens"],
                repair_calls=len(res)-1,
                repair_repeated_verbatim=any(a["text"]==b["text"] for a,b in zip(res, res[1:])),
                generation_seconds=sum(r["elapsed_seconds"] for r in res)))
    return summaries, writer_rows, responses


def bootstrap_difference(rows, clusters, *, resamples=10000, seed=0):
    """Whole-cluster paired percentile bootstrap, weighted by question counts."""
    import random
    rng = random.Random(seed)
    grouped = {}
    for row, cluster in zip(rows, clusters, strict=True):
        grouped.setdefault(cluster, []).append(row)
    aggregates = [(sum(r["json"]-r["prose"] for r in group), len(group))
                  for group in grouped.values()]
    samples = []
    for _ in range(resamples):
        selected = rng.choices(aggregates, k=len(aggregates))
        samples.append(100*sum(s for s,n in selected)/sum(n for s,n in selected))
    samples.sort()
    def percentile(p):
        x = p*(len(samples)-1)
        low = int(x)
        high = min(low+1, len(samples)-1)
        return samples[low]+(samples[high]-samples[low])*(x-low)
    return dict(lower=percentile(.025), upper=percentile(.975), resamples=resamples, seed=seed,
                method="whole-context paired percentile; linear quantile interpolation")


def report(data, release, units, output, *, real=True):
    rows, groups = load_release(release, real=real)
    audited = audit_coverage(data, units, real=real)
    return _report_audited_release(data, rows, groups, audited, output, real=real)


def _report_audited_release(data, rows, groups, audited, output, *, real):
    summaries, writes, responses = audited
    predictions = {}
    for summary in summaries:
        job = summary["job"]
        if job["kind"] == "reader":
            key = (job["question_index"], job["condition"])
            if key in predictions:
                raise io.AuditError("duplicate reader ID/condition")
            predictions[key] = summary["answer"]
    if set(predictions) != {(i,c) for i in range(len(rows)) for c in CONDITIONS}:
        raise io.AuditError("incomplete condition/ID coverage; no score released")
    scored, exports = [], {c:[] for c in CONDITIONS}
    for i, row in enumerate(rows):
        key = text_sha(row["context"])
        scores = {c:grade(predictions[i,c], row["answers"]) for c in CONDITIONS}
        normalized = {normalize_answer(a) for a in row["answers"]}
        answer_type = ("yes_no" if normalized <= {"yes","no"} else "unanswerable"
            if normalized == {"unanswerable"} else "mixed" if normalized & {"yes","no","unanswerable"} else "other")
        length = data["contexts"][key]["source_tokens"]
        scored.append(dict(id=row["_id"], context_key=key, scores=scores,
            answer_type=answer_type, length_slice="<4096" if length<4096 else "4096..8191" if length<8192 else ">=8192"))
        for condition in CONDITIONS:
            exports[condition].append(dict(_id=row["_id"], pred=predictions[i,condition],
                answers=row["answers"], all_classes=row["all_classes"], length=row["length"]))
    metrics = {c:dict(f1=100*sum(r["scores"][c]["f1"] for r in scored)/len(rows),
        exact_match=100*sum(r["scores"][c]["exact_match"] for r in scored)/len(rows),
        questions=len(rows), context_macro_f1=100*sum(sum(scored[i]["scores"][c]["f1"]
            for i in g["row_indices"])/len(g["row_indices"]) for g in groups.values())/len(groups)) for c in CONDITIONS}
    context_rows = [dict(context_key=k, questions=len(g["row_indices"]),
        f1={c:100*sum(scored[i]["scores"][c]["f1"] for i in g["row_indices"])/len(g["row_indices"])
            for c in CONDITIONS}) for k,g in groups.items()]
    slices = {}
    for dimension in ("answer_type", "length_slice"):
        slices[dimension] = {}
        for value in sorted({r[dimension] for r in scored}):
            subset = [r for r in scored if r[dimension]==value]
            slices[dimension][value] = dict(questions=len(subset),
                f1={c:100*sum(r["scores"][c]["f1"] for r in subset)/len(subset) for c in CONDITIONS})
    diagnostics = {}
    chains = []
    for fmt in ("prose", "json"):
        subset = [w for w in writes if w["format"]==fmt]
        rejections = Counter(e.split(":",1)[1].split(":",1)[0] for w in subset
            for e in w["update_events"] if e.startswith("memory_rejected:"))
        repairs = [w for w in subset if any(e.startswith("memory_rejected:") for e in w["update_events"])]
        diagnostics[fmt] = dict(attempted_updates=len(subset), primary_rejections=dict(rejections),
            rejected_updates=sum(rejections.values()), repairs=len(repairs),
            repair_calls=sum(w["repair_calls"] for w in subset),
            accepted_repairs=sum("memory_repair_accepted" in w["update_events"] for w in repairs),
            fallbacks=sum("memory_fallback:previous_valid_memory" in w["update_events"] for w in subset),
            verbatim_repairs=sum(w["repair_repeated_verbatim"] for w in repairs))
        for key in groups:
            chain = [w for w in subset if w["context_key"]==key]
            accepted = [w["chunk_index"] for w in chain if any(e.endswith("_accepted") for e in w["update_events"])]
            last = max(accepted, default=-1)
            chains.append(dict(context_key=key, format=fmt, updates=len(chain),
                final_stored_tokens=chain[-1]["stored_tokens"], last_accepted_chunk=last,
                trailing_fallback_updates=len(chain)-1-last))
    ci = bootstrap_difference([{c:r["scores"][c]["f1"] for c in ("json","prose")} for r in scored],
                              [r["context_key"] for r in scored])
    error_sample = {c:[r["id"] for r in scored if r["scores"][c]["f1"]<1][:5] for c in CONDITIONS}
    error_sample.update(json_higher=[r["id"] for r in scored if r["scores"]["json"]["f1"]>r["scores"]["prose"]["f1"]][:5],
                        prose_higher=[r["id"] for r in scored if r["scores"]["prose"]["f1"]>r["scores"]["json"]["f1"]][:5])
    result = dict(version=data.get("version", VERSION), is_fake=not real or data.get("is_fake", False), metrics=metrics,
        json_minus_prose_pp=metrics["json"]["f1"]-metrics["prose"]["f1"],
        paired_95_percentile_interval=ci, diagnostics=diagnostics, contexts=context_rows, slices=slices,
        rows=scored, chains=chains, predeclared_error_sample=error_sample,
        calls=len(responses), input_tokens=sum(r["input_tokens"] for r in responses),
        output_tokens=sum(r["output_tokens"] for r in responses), generation_seconds=sum(r["elapsed_seconds"] for r in responses),
        output_cap_hits=sum(r["metadata"].get("finish_reason")=="length" for r in responses),
        max_peak_cuda_allocated_bytes=max((r["metadata"].get("peak_cuda_allocated_bytes",0) for r in responses),default=0))
    result["limitations"] = [
        "Memory-strategy adaptation of LongBench v1 Qasper, not original QASPER or an unmodified leaderboard protocol.",
        "148 exact document contexts and 200 questions; original paper IDs unavailable in released metadata.",
        "The contrast includes writer compliance, strict validation, repairs and fallbacks; it does not isolate intrinsic representation effects.",
        ("V2 was designed after inspecting v1 benchmark results; another evaluation on the same questions is an adaptive follow-up, not independent held-out confirmation."
         if result["version"] == VERSION else
         "The revised writers were designed after prior project evaluations. Reusing this released benchmark yields an adaptive follow-up."),
        "Development checks are technical preflights, not independent held-out evidence of accuracy.",
        "Notebook staleness is diagnostic, not a measurement of factual coverage. No-context scores do not establish absence of pretrained knowledge.",
        "An interval spanning zero is inconclusive; conclusions apply only to this stock checkpoint, dataset, declared budget and frozen protocol."]
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for condition, exported in exports.items():
        directory = output/condition
        directory.mkdir()
        with (directory/"qasper.jsonl").open("x") as f:
            for row in exported:
                f.write(json.dumps(row, ensure_ascii=False)+"\n")
        if [r["_id"] for r in exported] != [r["_id"] for r in rows]:
            raise io.AuditError("export order differs")
    io.save(output/"audited-report.json", result)
    selected = {identity for values in error_sample.values() for identity in values}
    review = []
    for index, row in enumerate(rows):
        if row["_id"] not in selected:
            continue
        key = text_sha(row["context"])
        review.append(dict(id=row["_id"], question=row["input"], accepted_answers=row["answers"],
            context_key=key, source=row["context"],
            predictions={c:predictions[index,c] for c in CONDITIONS},
            scores=scored[index]["scores"],
            accepted_notebooks={fmt:[dict(chunk_index=w["chunk_index"],state=w["state"])
                for w in writes if w["context_key"]==key and w["format"]==fmt
                and any(e.endswith("_accepted") for e in w["update_events"])] for fmt in ("prose","json")}))
    io.save(output/"predeclared-error-review-evidence.json", dict(examples=review,
        categories=["fact never stored", "fact later lost", "reader error with sufficient notes", "wording or label issue", "uncertain"],
        instruction="Human qualitative judgments remain separate from unchanged official scores; no additional model calls."))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preparation = commands.add_parser("prepare", help="CPU-only cached-tokenizer preflight and source snapshot")
    preparation.add_argument("release", type=Path)
    preparation.add_argument("reader_config", type=Path)
    preparation.add_argument("output", type=Path)
    preparation.add_argument("--tokenizer-path", type=Path, required=True)
    freezing = commands.add_parser("freeze", help="Freeze reviewed gates, costs, and explicit execution authority")
    freezing.add_argument("package", type=Path)
    freezing.add_argument("output", type=Path)
    freezing.add_argument("--technical-gates", type=Path, required=True)
    freezing.add_argument("--estimate", type=Path, required=True)
    freezing.add_argument("--authorization", type=Path, required=True)
    reporting = commands.add_parser("report", help="Read-only audit and scoring into a fresh output directory")
    reporting.add_argument("package", type=Path)
    reporting.add_argument("units", type=Path)
    reporting.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        result = prepare(args.release, args.reader_config, args.output, runtime.cached_tokenizer(args.tokenizer_path))
    elif args.command == "freeze":
        result = freeze(args.package, args.output, args.technical_gates, args.estimate, args.authorization)
    else:
        _, data = verify_package(args.package)
        result = report(data, args.package/"qasper.jsonl", args.units, args.output)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
