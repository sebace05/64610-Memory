"""Frozen LongBench v1 Qasper adaptation; preparation never loads model weights."""
from collections import Counter
from dataclasses import asdict
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import string
import os
import time
import traceback

from . import memory_probe as mp
from . import memory_probe_modal as tr
from . import paper_calibration as calibration
from . import paper_memory as paper
from .components import Message

VERSION = "longbench-qasper-memory-a10-v1"
CODE_REVISION = "2e00731f8d0bff23dc4325161044d0ed8af94c1e"
DATA_REVISION = "5e628be450b7e67fb7ae6e201bd6d8f7056f7672"
DATA_SHA = "29aa07d2a63f36f4fb8e8cd200a3428ee3126d750bde6af1c8f9bc41c2366854"
ARCHIVE_SHA = "cb45b11a4133c6bc1d6a44b0f8e701335ff1e543195db1103472e575857f7f64"
CONFIG_SHA = "56d22ad4f382169c2b8a11ff4c982a4a1bea096c8152b0f0b85b64686b157c30"
CONDITIONS = ("prose", "json", "recent_text", "full_article", "no_context")
BUDGET = CHUNK = 2048
CONTEXT, WRITER_CAP, READER_CAP = 32768, 5120, 128
GPU = "NVIDIA A10"
READER_VERSION = VERSION + "/upstream-reader-v1"


def text_sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_release(path, *, real=True):
    path = Path(path)
    if real and tr.sha(path) != DATA_SHA:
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
    if tr.sha(path) != CONFIG_SHA:
        raise ValueError("pinned reader config differs")
    template = json.loads(Path(path).read_text())["qasper"]
    if set(re.findall(r"\{(.*?)\}", template)) != {"context", "input"}:
        raise ValueError("reader substitutions differ")
    return template


def reader_messages(template, context, question):
    return (Message("user", template.format(context=context, input=question)),)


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
        chunks = calibration.chunks(text, CHUNK, count)
        cursor, boundaries, checks = 0, [], []
        for chunk in chunks:
            boundaries.append(dict(start=cursor, end=cursor + len(chunk), tokens=count(chunk),
                                   sha256=text_sha(chunk)))
            cursor += len(chunk)
            for fmt, cls in paper.WRITERS.items():
                writer = cls()
                n = paper.prompt_tokens(tok, writer._messages(writer.empty(), "", chunk,
                                        paper.PaperContext(BUDGET), BUDGET))
                # Conservative calibrated headroom, actual prompts checked again.
                checks.append(dict(format=fmt, chunk_index=len(boundaries)-1,
                    empty_prompt_tokens=n, reserved_bound=n + 3*BUDGET + 2*WRITER_CAP + 512))
        tail = recent_tail(text, count)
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
    return dict(version=VERSION, contexts=contexts, ordered_ids=[r["_id"] for r in rows],
        intended_pairs=[[r["_id"], c] for r in rows for c in CONDITIONS],
        total_chunks=c, writer_updates=2*c, primary_reader_calls=1000,
        calls_before_repairs=2*c+1000, maximum_calls=4*c+1000,
        longest_full_reader_prompt=maximum, template_sha256=text_sha(template),
        tail_policy="Unicode character suffix; binary search, then adjacent left fill; exact source characters",
        uncertainty_clusters="exact context SHA256; release provides no original paper IDs",
        slices=dict(answer_type="all aliases normalize into yes/no, unanswerable, or other; mixed separate",
                    length="Qwen source tokens: <4096, 4096..8191, >=8192"),
        error_sample="first 5 released IDs with an error in each condition; first 5 JSON>prose and prose>JSON F1 disagreements",
        test_predictions=0)


def development_jobs(s02, training, preflight, template, tok):
    """Final-reader integration only; select fit input by lengths, never scores."""
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    source = paper.full_text(s02)
    tail = recent_tail(source, count)
    jobs = []
    for condition in CONDITIONS:
        context = (s02["notes"][condition] if condition in ("prose", "json") else
            tail["text"] if condition == "recent_text" else source if condition == "full_article" else "")
        for index, question in enumerate(s02["questions"]):
            jobs.append(dict(kind="reader", unit_id=f"smoke-{condition}-{index}",
                condition=condition, id=question["question_id"], context=context,
                question=question["question"], fit_only=False))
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
            return dict(jobs=jobs, s02_tail=tail, fit_selection="smallest character length then ID; natural nonoverlapping train paper meeting rendered test bound",
                        training_sha256=calibration.TRAIN_SHA, test_predictions=0)
    raise ValueError("no natural training fit fixture; documented concatenation required")


def load_model(output):
    """The new study owns its A10 guard; historical calibrations stay untouched."""
    from . import transformers_model as tm
    os.environ.update(tr.ENV)
    config = tm.TransformersConfig(revision=mp.MODEL_REVISION, dtype="float16", device="cuda",
        context_limit=CONTEXT, action_max_new_tokens=READER_CAP,
        memory_max_new_tokens=WRITER_CAP, generation_seed=0, local_files_only=True)
    cache = Path("/cache/huggingface/hub/models--Qwen--Qwen3-4B-Instruct-2507/snapshots")/mp.MODEL_REVISION
    runtime, cfg = tr.runtime_and_cache(tm, config, cache)
    tr.save(output/"runtime-cache.json", runtime)
    if runtime["runtime"]["gpu"] != GPU or cfg.get("max_position_embeddings", 0) < CONTEXT:
        raise RuntimeError(f"actual NVIDIA A10 and configured context required before weights; got {runtime['runtime']['gpu']!r}")
    model = tm.TransformersModel(config)
    tr.save(output/"model.json", model.metadata)
    return model


class CheckedModel:
    def __init__(self, model):
        self.model, self.calls = model, 0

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
        cap = READER_CAP if purpose == "action" else WRITER_CAP
        if n is not None and n+cap > CONTEXT:
            raise ValueError("actual prompt overflow; never truncate")
        self.calls += 1
        result = self.model.generate(messages, purpose=purpose)
        if n is not None and n != result.input_tokens:
            raise ValueError("backend prompt token accounting differs")
        return replace(result, metadata={**result.metadata,
            "rendered_prompt_sha256": text_sha(prompt) if prompt is not None else None,
            "messages_sha256": tr.digest([asdict(m) for m in messages]),
            "reference_input_tokens": n})


class DurableUnit(mp._Unit):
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
    mp.verify_completion(directory)
    events = mp._jsonl(directory/"events.jsonl")
    requests = [e for e in events if e["event"] == "model_request"]
    responses = [e for e in events if e["event"] == "model_response"]
    if (len(events) != 2*len(requests) or len(requests) != len(responses)
            or [e["sequence"] for e in events] != list(range(len(events)))):
        raise mp.AuditError("incomplete physical request coverage")
    for i, (req, res) in enumerate(zip(requests, responses)):
        if (events[2*i] != req or events[2*i+1] != res or req["request_id"] != i
                or res["request_id"] != i or req["purpose"] != res["purpose"]):
            raise mp.AuditError("request identity/order differs")
    return requests, responses, tr.read(directory/"summary.json")


def audit_unit(directory, job, data, predecessor, *, count=None, tok=None, real=True):
    """Replay syntax/size decisions and exact prompts from preserved raw outputs."""
    directory = Path(directory)
    requests, responses, summary = _events(directory)
    if (summary["job"] != job or summary["manifest_sha256"] != data["manifest_sha256"]
            or summary["predecessor_sha256"] != text_sha(predecessor)):
        raise mp.AuditError("unit/predecessor/frozen manifest identity differs")
    if real:
        meta = summary["model"]
        expected = dict(is_fake=False, gpu=GPU, revision=mp.MODEL_REVISION, dtype="float16",
            generation_seed=0, context_limit=CONTEXT, memory_max_new_tokens=WRITER_CAP,
            action_max_new_tokens=READER_CAP, num_beams=1, do_sample=False, use_model_defaults=False)
        if any(meta.get(k)!=v for k,v in expected.items()):
            raise mp.AuditError("pinned actual model identity differs")
    for req, res in zip(requests, responses):
        if real:
            meta = res["metadata"]
            cap = READER_CAP if req["purpose"] == "action" else WRITER_CAP
            if (meta.get("messages_sha256") != tr.digest(req["messages"])
                    or meta.get("reference_input_tokens") != res["input_tokens"]
                    or not meta.get("rendered_prompt_sha256")
                    or meta.get("max_new_tokens") != cap or res["input_tokens"]+cap > CONTEXT
                    or meta.get("do_sample") is not False or meta.get("num_beams") != 1
                    or meta.get("use_model_defaults") is not False):
                raise mp.AuditError("actual prompt/generation accounting differs")
            if tok is not None:
                rendered = tok.apply_chat_template(req["messages"], tokenize=False, add_generation_prompt=True)
                if (text_sha(rendered) != meta["rendered_prompt_sha256"]
                        or len(tok.encode(rendered, add_special_tokens=False)) != res["input_tokens"]):
                    raise mp.AuditError("independent actual prompt recount differs")
    if job["kind"] == "reader":
        messages = _reader_job(job, data, predecessor)
        if (len(requests) != 1 or requests[0]["messages"] != [asdict(m) for m in messages]
                or requests[0]["purpose"] != "action" or summary["answer"] != responses[0]["text"]
                or mp._jsonl(directory/"writes.jsonl")):
            raise mp.AuditError("reader routing/input/output differs")
        return summary
    writer = paper.WRITERS[job["format"]]()
    chunk = data["contexts"][job["context_key"]]["chunks"][job["chunk_index"]]
    messages = writer._messages(predecessor, "", chunk, paper.PaperContext(BUDGET), BUDGET)
    recounts = summary["recounts"]
    def stored_count(s):
        recorded = recounts["counts"][text_sha(s)]
        if count is not None and count(s) != recorded:
            raise mp.AuditError("independent stored-token recount differs")
        return recorded
    if stored_count(predecessor) > BUDGET:
        raise mp.AuditError("predecessor over allowance")
    events, accepted, state = [], False, predecessor
    if len(requests) not in (1, 2):
        raise mp.AuditError("writer repair ceiling differs")
    for i, (req, res) in enumerate(zip(requests, responses)):
        purpose = "memory_repair" if i else "memory"
        if accepted or req["purpose"] != purpose or req["messages"] != [asdict(m) for m in messages]:
            raise mp.AuditError("writer evidence/repair routing differs")
        candidate, reason = mp._candidate(job["format"], res["text"])
        if candidate is not None and stored_count(candidate) > BUDGET:
            reason = f"over_budget:{stored_count(candidate)}>{BUDGET}"
        if reason is None:
            if candidate != res["text"]:
                events.append(purpose+"_json_canonicalized")
            events.append(purpose+"_accepted")
            state, accepted = candidate, True
        else:
            events.append(purpose+"_rejected:"+reason)
            messages = (*messages, Message("assistant", res["text"]), Message("user",
                mp.REPAIR_INSTRUCTION.format(reason=reason, limit=BUDGET)))
    if not accepted:
        if len(requests) != 2:
            raise mp.AuditError("missing permitted repair")
        events.append("memory_fallback:previous_valid_memory")
    writes = mp._jsonl(directory/"writes.jsonl")
    if (len(writes) != 1 or writes[0]["previous_state"] != predecessor or writes[0]["state"] != state
            or writes[0]["update_events"] != events or summary["state"] != state
            or summary["stored_tokens"] != stored_count(state) or stored_count(state) > BUDGET):
        raise mp.AuditError("strict fallback/validation replay differs")
    return summary


def _reader_job(job, data, notes):
    if "context" in job:  # Development smoke: supplied, frozen S02 notebooks.
        return reader_messages(data["template"], job["context"], job["question"])
    group = data["contexts"][job["context_key"]]
    condition = job["condition"]
    context = (notes if condition in ("prose", "json") else group["context"]
        if condition == "full_article" else group["tail"]["text"] if condition == "recent_text" else "")
    question = data["questions"][job["question_index"]]["input"]
    return reader_messages(data["template"], context, question)


def run_shard(data, output, *, commit=lambda: None, loader=load_model,
              deadline=None, clock=time.monotonic, units_root=None):
    """Resume only completed, audited units. Partial/unknown requests fail closed."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    units = Path(units_root) if units_root is not None else Path("/results")/data["namespace"]/"units"
    units.mkdir(parents=True, exist_ok=True)
    started = clock()
    deadline = deadline if deadline is not None else started+5700
    original, unit, model = None, None, None
    status = dict(complete=False, delegated_calls=0, completed_units=[], reused_units=0,
        covered_writer_updates=0, covered_readers=0, covered_writer_seconds=0., covered_reader_seconds=0.)
    states, consumed = {}, {}
    try:
        model = CheckedModel(loader(output))
        tok = getattr(model.model, "_tokenizer", None)
        for job in data["jobs"]:
            key = (job.get("context_key"), job.get("format", job.get("condition")))
            previous = states.get(key, paper.WRITERS[key[1]]().empty() if key[1] in paper.WRITERS else "")
            if job["kind"] == "writer":
                if job["chunk_index"] != consumed.get(key, 0):
                    raise mp.AuditError("chain order/reset differs")
            elif key[1] in paper.WRITERS and "context" not in job:
                if consumed.get(key) != len(data["contexts"][key[0]]["chunks"]):
                    raise mp.AuditError("reader requested before complete notebook")
            directory = units/job["unit_id"]
            if directory.exists():
                summary = audit_unit(directory, job, data, previous, count=model.count_tokens,
                                     tok=tok, real=model.metadata.get("is_fake") is False)
                status["reused_units"] += 1
            else:
                if clock() >= deadline:
                    break
                # One update, including its repair, is indivisible. No deadline
                # check inside that pair; 780 execution seconds remain at soft stop.
                unit = DurableUnit(directory, model, float("inf"), clock, commit=commit)
                unit.context = dict(step=0, **job)
                summary = dict(job=job, manifest_sha256=data["manifest_sha256"],
                    predecessor_sha256=text_sha(previous), model=model.metadata)
                if job["kind"] == "writer":
                    writer = paper.WRITERS[job["format"]]()
                    chunk = data["contexts"][job["context_key"]]["chunks"][job["chunk_index"]]
                    result = writer.update(previous, "", chunk, paper.PaperContext(BUDGET), unit.logged)
                    mp._write_line(unit.files["writes.jsonl"], dict(previous_state=previous,
                        state=result.memory, update_events=list(result.events)))
                    texts = [previous, result.memory]
                    for response in mp._jsonl(directory/"events.jsonl"):
                        if response["event"] == "model_response":
                            candidate, _ = mp._candidate(job["format"], response["text"])
                            if candidate is not None:
                                texts.append(candidate)
                    summary.update(state=result.memory, stored_tokens=model.count_tokens(result.memory),
                        recounts=paper._recounts(model.model, texts))
                else:
                    result = unit.logged.generate(_reader_job(job, data, previous), purpose="action")
                    summary["answer"] = result.text
                unit.complete(summary, commit)
                unit = None
                audit_unit(directory, job, data, previous, count=model.count_tokens, tok=tok,
                           real=model.metadata.get("is_fake") is False)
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
            tr.save(output/"status.json", status)
            commit()
        except BaseException as cleanup:
            if original is None:
                raise
            original.add_note(f"Persisting shard status also failed: {cleanup!r}")
    return status


def audit_coverage(data, units, *, real=True, count=None, tok=None):
    """Every intended job must exist exactly once; no shortened denominators."""
    units = Path(units)
    expected = [j["unit_id"] for j in data["jobs"]]
    actual = [p.name for p in units.iterdir() if p.is_dir()]
    if len(expected) != len(set(expected)) or set(actual) != set(expected):
        raise mp.AuditError("incomplete/extra unit coverage")
    states, summaries, responses, writer_rows = {}, [], [], []
    for job in data["jobs"]:
        key = (job.get("context_key"), job.get("format", job.get("condition")))
        previous = states.get(key, paper.WRITERS[key[1]]().empty() if key[1] in paper.WRITERS else "")
        summary = audit_unit(units/job["unit_id"], job, data, previous, count=count, tok=tok, real=real)
        summaries.append(summary)
        req, res, _ = _events(units/job["unit_id"])
        responses.extend(res)
        if job["kind"] == "writer":
            states[key] = summary["state"]
            write = mp._jsonl(units/job["unit_id"]/"writes.jsonl")[0]
            writer_rows.append(dict(**job, **write, stored_tokens=summary["stored_tokens"],
                repair_repeated_verbatim=len(res)==2 and res[0]["text"]==res[1]["text"],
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
    summaries, writes, responses = audit_coverage(data, units, real=real)
    predictions = {}
    for summary in summaries:
        job = summary["job"]
        if job["kind"] == "reader":
            key = (job["question_index"], job["condition"])
            if key in predictions:
                raise mp.AuditError("duplicate reader ID/condition")
            predictions[key] = summary["answer"]
    if set(predictions) != {(i,c) for i in range(len(rows)) for c in CONDITIONS}:
        raise mp.AuditError("incomplete condition/ID coverage; no score released")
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
    result = dict(version=VERSION, metrics=metrics, json_minus_prose_pp=metrics["json"]["f1"]-metrics["prose"]["f1"],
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
        "The development reader check used only three S02 questions, all with evidence in the first chunk; its accuracy was not a continuation gate.",
        "Notebook staleness is diagnostic, not a measurement of factual coverage. No-context scores do not establish absence of pretrained knowledge.",
        "An interval spanning zero is inconclusive; conclusions apply only to this stock checkpoint, dataset, 2048-token operating point and frozen protocol."]
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for condition, exported in exports.items():
        directory = output/condition
        directory.mkdir()
        with (directory/"qasper.jsonl").open("x") as f:
            for row in exported:
                f.write(json.dumps(row, ensure_ascii=False)+"\n")
        if [r["_id"] for r in exported] != [r["_id"] for r in rows]:
            raise mp.AuditError("export order differs")
    tr.save(output/"audited-report.json", result)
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
    tr.save(output/"predeclared-error-review-evidence.json", dict(examples=review,
        categories=["fact never stored", "fact later lost", "reader error with sufficient notes", "wording or label issue", "uncertain"],
        instruction="Human qualitative judgments remain separate from unchanged official scores; no additional model calls."))
    return result
