"""Development-only paper calibration; no imports or calls load weights implicitly.

The original paper pilot remains frozen. This diagnostic reuses its writers and
durable request ledger while varying only notebook allowance and chunk size.
LongBench inputs are used for length/overlap metadata, never test predictions.
"""
from collections import Counter
from dataclasses import asdict, replace
import os
from pathlib import Path
import re
import string
import time
import traceback

from . import memory_probe as mp
from . import memory_probe_modal as transport
from . import paper_memory as paper
from .components import Message

VERSION = "longbench-qasper-calibration-v1.1"
CONTEXT = 32768
WRITER_CAP = 5120
READER_CAP = 128
GPU = "NVIDIA A10G"
TRAIN_SHA = "9458bfe76074a8fa8d1685af02bcc73537aa6d338ad20591dfaff1946bc88bf4"
READER_INSTRUCTION = (
    "Answer the question concisely using only the supplied context. Give a short "
    "phrase or sentence without explanation. For yes/no questions answer yes, no, "
    "or unanswerable. If the context does not support an answer, write unanswerable."
)


def chunks(text, limit, count):
    """Lossless paragraph packing, with Unicode-safe splitting of oversized units."""
    if not text or type(limit) is not int or limit < 1:
        raise ValueError("nonempty text and a positive chunk allowance required")
    result, current = [], ""
    paragraphs = [p for p in re.findall(r".*?(?:\n[ \t]*\n|$)", text, re.S) if p]
    for paragraph in paragraphs:
        if count(current + paragraph) <= limit:
            current += paragraph
            continue
        if current:
            result.append(current)
            current = ""
        while count(paragraph) > limit:
            low, high = 0, len(paragraph)
            while low < high:
                mid = (low + high + 1) // 2
                if count(paragraph[:mid]) <= limit:
                    low = mid
                else:
                    high = mid - 1
            if not low:
                raise ValueError("a Unicode character does not fit the chunk allowance")
            boundary = max(paragraph.rfind("\n", 0, low), paragraph.rfind(" ", 0, low))
            end = boundary + 1 if boundary >= low // 2 else low
            result.append(paragraph[:end])
            paragraph = paragraph[end:]
        current = paragraph
    if current:
        result.append(current)
    if "".join(result) != text or any(count(c) > limit for c in result):
        raise ValueError("lossless chunking/token limit check failed")
    return result


def normalized(text):
    # LongBench's English QA normalization: lower, punctuation/articles, whitespace.
    text = "".join(c for c in text.lower() if c not in string.punctuation)
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", text).split())


def grade(prediction, aliases):
    predicted = normalized(prediction)
    scores = []
    for alias in aliases:
        expected = normalized(alias)
        a, b = Counter(predicted.split()), Counter(expected.split())
        overlap = sum((a & b).values())
        scores.append(2 * overlap / (sum(a.values()) + sum(b.values())) if overlap else 0.)
    return dict(f1=max(scores), exact_match=any(predicted == normalized(a) for a in aliases),
                abstained=predicted == "unanswerable", empty=not predicted)


def reader_messages(context, question):
    return (Message("system", VERSION + "/reader-v1\n" + READER_INSTRUCTION),
            Message("user", "Context:\n" + context + "\n\nQuestion:\n" + question))


def candidates(train):
    """Predefined eligibility; original training questions, without rewrites."""
    selected = []
    for identity, source in sorted(train.items()):
        if identity in paper.PAPERS:
            continue
        paragraphs = [dict(section=s["section_name"], text=p)
                      for s in source["full_text"] for p in s["paragraphs"] if p.strip()]
        item = dict(qasper_id=identity, title=source["title"], abstract=source["abstract"],
                    paragraphs=paragraphs)
        text = paper.full_text(item)
        if not 14000 <= len(text) <= 44000:
            continue
        questions = []
        for q in source["qas"]:
            for annotation in q["answers"]:
                answer = annotation["answer"]
                spans, evidence = answer.get("extractive_spans", []), answer.get("evidence", [])
                if len(spans) != 1 or len(evidence) != 1 or not 0 < len(spans[0]) < 100:
                    continue
                matches = [i for i, p in enumerate(paragraphs) if evidence[0] == p["text"]]
                if len(matches) != 1 or spans[0] not in evidence[0]:
                    continue
                questions.append(dict(question_id=q["question_id"], question=q["question"],
                                      aliases=spans, evidence_text=evidence[0],
                                      evidence_index=matches[0]))
                break
            if len(questions) == 3:
                break
        if len(questions) == 3:
            selected.append({**item, "questions": questions})
    return selected


def setup_selection(pool, test_contexts, count):
    """Match 25th/50th/90th test-length percentiles without examining test labels."""
    unique = {x["context"] for x in test_contexts}
    if not unique:
        raise ValueError("test contexts missing")
    lengths = sorted(count(x) for x in unique)
    test_texts = [" ".join(x.casefold().split()) for x in unique]
    eligible, excluded = [], []
    for item in pool:
        title = " ".join(item["title"].casefold().split())
        anchors = [" ".join(p["text"].casefold().split())[:240]
                   for p in item["paragraphs"] if len(p["text"].split()) >= 50][:3]
        if any(title in t or any(a in t for a in anchors) for t in test_texts):
            excluded.append(item["qasper_id"])
        else:
            eligible.append({**item, "source_tokens": count(paper.full_text(item))})
    if len(eligible) < 3:
        raise ValueError("fewer than three paper-disjoint eligible training papers")
    chosen = []
    for index, quantile in enumerate((.25, .50, .90)):
        target = lengths[round((len(lengths) - 1) * quantile)]
        item = min(eligible, key=lambda x: (abs(x["source_tokens"] - target), x["qasper_id"]))
        eligible.remove(item)
        chosen.append({**item, "paper_id": f"S{index:02}", "target_quantile": quantile,
                       "target_tokens": target})
    return dict(version=VERSION, papers=chosen, overlap_exclusions=excluded,
                test_contexts=len(test_contexts), distinct_test_contexts=len(unique),
                test_token_lengths=lengths, test_predictions=0)


def schedule(item, count):
    pairs = ((2048, 2048), (2048, 1024), (4096, 2048), (4096, 1024))
    if item["paper_id"] != "S01":
        pairs = pairs[:1]
    result = []
    for allowance, chunk_limit in pairs:
        source_chunks = chunks(paper.full_text(item), chunk_limit, count)
        for fmt in ("prose", "json"):
            result.append(dict(name=f"{fmt}-b{allowance}-c{chunk_limit}", format=fmt,
                               allowance=allowance, chunk_limit=chunk_limit,
                               chunks=source_chunks, request_ceiling=2 * len(source_chunks) + 3))
    return result


def tokenizer():
    cache = Path("/cache/huggingface/hub/models--Qwen--Qwen3-4B-Instruct-2507/snapshots") / mp.MODEL_REVISION
    return transport.cached_tokenizer(cache)


def preflight(inputs, output):
    from . import transformers_model as tm
    os.environ.update(transport.ENV)
    # Token counts and source selection are CPU-only; reserve A10G for inference.
    config = tm.TransformersConfig(revision=mp.MODEL_REVISION, dtype="float32", device="cpu",
             context_limit=CONTEXT, action_max_new_tokens=READER_CAP,
             memory_max_new_tokens=WRITER_CAP, generation_seed=0, local_files_only=True)
    runtime = dict(runtime=tm.runtime_metadata(config), phase="CPU tokenizer only", weights_loaded=False,
                   model_revision=mp.MODEL_REVISION)
    transport.save(output / "runtime-cache.json", runtime)
    if any(runtime["runtime"].get(k) != v for k, v in transport.RUNTIME.items()):
        raise RuntimeError("pinned tokenizer runtime differs")
    tok = tokenizer()
    count = lambda x: len(tok.encode(x, add_special_tokens=False))
    result = setup_selection(inputs["candidates"], inputs["test_contexts"], count)
    for item in result["papers"]:
        item["schedule"] = schedule(item, count)
        item["request_ceiling"] = 9 + sum(x["request_ceiling"] for x in item["schedule"])
        checks = []
        for setting in item["schedule"]:
            writer = paper.WRITERS[setting["format"]]()
            for chunk in setting["chunks"]:
                n = paper.prompt_tokens(tok, writer._messages(writer.empty(), "", chunk,
                    paper.PaperContext(setting["allowance"]), setting["allowance"]))
                checks.append(n + 3 * setting["allowance"] + 2 * WRITER_CAP + 512)
        for q in item["questions"]:
            checks.append(paper.prompt_tokens(tok, reader_messages(paper.full_text(item), q["question"]))
                          + READER_CAP)
        if max(checks) > CONTEXT:
            raise ValueError("setup prompt/repair headroom exceeds context before weights")
        item["preflight_max_reserved_tokens"] = max(checks)
    result.update(model_id=mp.MODEL_ID, model_revision=mp.MODEL_REVISION,
                  tokenizer_revision=mp.MODEL_REVISION, required_inference_gpu=GPU, weights_loaded=False,
                  context_limit=CONTEXT, writer_cap=WRITER_CAP, reader_cap=READER_CAP)
    result["selection_sha256"] = transport.digest(result)
    transport.save(output / "selection.json", result)
    return dict(selection_sha256=result["selection_sha256"],
                distinct_test_contexts=result["distinct_test_contexts"],
                selected=[{k:x[k] for k in ("paper_id", "qasper_id", "source_tokens", "request_ceiling")}
                          for x in result["papers"]], inference_calls=0)


class LimitedModel:
    def __init__(self, model, ceiling, deadline, clock):
        self.model, self.ceiling, self.deadline, self.clock = model, ceiling, deadline, clock
        self.calls = 0

    @property
    def metadata(self):
        return self.model.metadata

    def count_tokens(self, text):
        return self.model.count_tokens(text)

    def generate(self, messages, *, purpose):
        if self.calls >= self.ceiling or self.clock() >= self.deadline:
            raise mp.StageTimeout("calibration request ceiling/deadline reached")
        tok = getattr(self.model, "_tokenizer", None)
        reference = paper.prompt_tokens(tok, messages) if tok is not None else None
        cap = READER_CAP if purpose == "action" else WRITER_CAP
        if reference is not None and reference + cap > CONTEXT:
            raise ValueError("actual prompt exceeds context; no truncation")
        self.calls += 1
        result = self.model.generate(messages, purpose=purpose)
        return replace(result, metadata={**result.metadata, "reference_input_tokens": reference,
                       "messages_sha256": transport.digest([asdict(m) for m in messages])})


def load_model(output):
    from . import transformers_model as tm
    os.environ.update(transport.ENV)
    config = tm.TransformersConfig(revision=mp.MODEL_REVISION, dtype="float16", device="cuda",
             context_limit=CONTEXT, action_max_new_tokens=READER_CAP,
             memory_max_new_tokens=WRITER_CAP, generation_seed=0, local_files_only=True)
    cache = Path("/cache/huggingface/hub/models--Qwen--Qwen3-4B-Instruct-2507/snapshots") / mp.MODEL_REVISION
    runtime, _ = transport.runtime_and_cache(tm, config, cache)
    transport.save(output / "runtime-cache.json", runtime)
    if runtime["runtime"]["gpu"] != GPU:
        raise RuntimeError(f"actual NVIDIA A10G required before loading weights; got {runtime['runtime']['gpu']!r}")
    model = tm.TransformersModel(config)
    transport.save(output / "model.json", model.metadata)
    return model


def run(item, output, *, loader=load_model, commit=lambda: None, clock=time.monotonic):
    """One frozen training paper; errors stop visibly and preserve partial units."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = clock()
    deadline = started + 6900
    transport.save(output / "paper.json", item)
    commit()
    status = dict(complete=False, version=VERSION, paper_id=item["paper_id"], test_predictions=0)
    original, limited, unit = None, None, None
    try:
        model = loader(output)
        limited = LimitedModel(model, item["request_ceiling"], deadline, clock)
        status["model_is_fake"] = model.metadata.get("is_fake") is not False
        jobs = [("references", None), *((x["name"], x) for x in item["schedule"])]
        for name, setting in jobs:
            unit = mp._Unit(output / name, limited, deadline, clock)
            if setting is not None:
                writer = paper.WRITERS[setting["format"]]()
                state = writer.empty()
                for index, chunk in enumerate(setting["chunks"]):
                    first = unit.request_id + 1
                    unit.context = dict(step=index, role="writer", paper_id=item["paper_id"],
                                        format=setting["format"], allowance=setting["allowance"],
                                        chunk_limit=setting["chunk_limit"], chunk_index=index)
                    unit.counter.counts = []
                    update = writer.update(state, "", chunk,
                                           paper.PaperContext(setting["allowance"]), unit.logged)
                    mp._write_line(unit.files["writes.jsonl"], dict(chunk_index=index,
                        previous_state=state, state=update.memory, rendered=writer.render(update.memory),
                        stored_tokens=limited.count_tokens(writer.render(update.memory)),
                        update_events=list(update.events), token_counts=unit.counter.counts,
                        request_ids=list(range(first, unit.request_id + 1))))
                    state = update.memory
                    paper._sync(unit, commit)
                notes = writer.render(state)
                contexts = [(name, notes, q) for q in item["questions"]]
            else:
                contexts = [(condition, (paper.full_text(item) if condition == "full_paper" else
                             q["evidence_text"] if condition == "evidence" else ""), q)
                            for condition in ("full_paper", "evidence", "no_context")
                            for q in item["questions"]]
            for index, (condition, context, question) in enumerate(contexts):
                unit.context = dict(step=index, role="reader", paper_id=item["paper_id"],
                                    condition=condition, question_id=question["question_id"])
                result = unit.logged.generate(reader_messages(context, question["question"]), purpose="action")
                mp._write_line(unit.files["assessments.jsonl"], dict(condition=condition,
                    question_id=question["question_id"], answer=result.text,
                    source_request_id=unit.request_id, **grade(result.text, question["aliases"])))
                paper._sync(unit, commit)
            summary = dict(model=model.metadata, setting=setting,
                           final_memory=notes if setting is not None else None,
                           recounts=paper._recounts(model, [x["rendered"] for x in
                               mp._jsonl(unit.dir / "writes.jsonl")]))
            unit.complete(summary, commit)
            unit = None
        status["complete"] = True
    except BaseException as error:
        original = error
        status.update(error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        if unit is not None:
            unit.close()
        status.update(end_to_end_seconds=clock() - started,
                      delegated_calls=limited.calls if limited else 0)
        try:
            transport.save(output / "status.json", status)
            commit()
        except BaseException as cleanup:
            if original is None:
                raise
            original.add_note(f"Persisting calibration outcome also failed: {cleanup!r}")
    return status


def report(output):
    """Read-only audit/report; incomplete results never become zero-filled scores."""
    output = Path(output)
    status = transport.read(output / "status.json")
    item = transport.read(output / "paper.json")
    if not status["complete"]:
        raise mp.AuditError("calibration incomplete; preserve partial evidence")
    rows, all_responses, total_requests = [], [], 0
    settings = {x["name"]: x for x in item["schedule"]}
    for name in ("references", *settings):
        unit = output / name
        mp.verify_completion(unit)
        events = mp._jsonl(unit / "events.jsonl")
        requests = [x for x in events if x["event"] == "model_request"]
        responses = [x for x in events if x["event"] == "model_response"]
        if (len(events) != 2 * len(requests) or len(requests) != len(responses)
                or [x["sequence"] for x in events] != list(range(len(events)))):
            raise mp.AuditError("incomplete/duplicate event coverage")
        for index, (request, response) in enumerate(zip(requests, responses)):
            if (events[2 * index] != request or events[2 * index + 1] != response
                    or request["request_id"] != index or response["request_id"] != index
                    or request["purpose"] != response["purpose"]):
                raise mp.AuditError("request/response identity differs")
            if not status["model_is_fake"]:
                meta = response["metadata"]
                cap = READER_CAP if request["purpose"] == "action" else WRITER_CAP
                if (meta.get("reference_input_tokens") != response["input_tokens"]
                        or meta.get("messages_sha256") != transport.digest(request["messages"])
                        or meta.get("do_sample") is not False or meta.get("num_beams") != 1
                        or meta.get("max_new_tokens") != cap
                        or response["input_tokens"] + cap > CONTEXT):
                    raise mp.AuditError("pinned actual prompt/generation evidence differs")
        summary = transport.read(unit / "summary.json")
        if not status["model_is_fake"] and (summary["model"].get("gpu") != GPU
                or summary["model"].get("revision") != mp.MODEL_REVISION):
            raise mp.AuditError("pinned A10G model identity missing")
        assessments = mp._jsonl(unit / "assessments.jsonl")
        writes = mp._jsonl(unit / "writes.jsonl")
        if name == "references":
            expected = [(c, paper.full_text(item) if c == "full_paper" else
                         q["evidence_text"] if c == "evidence" else "", q)
                        for c in ("full_paper", "evidence", "no_context") for q in item["questions"]]
            if writes:
                raise mp.AuditError("reference unit has writer updates")
        else:
            setting = settings[name]
            writer = paper.WRITERS[setting["format"]]()
            previous = writer.empty()
            if len(writes) != len(setting["chunks"]):
                raise mp.AuditError("missing chunk/update")
            for index, (write, chunk) in enumerate(zip(writes, setting["chunks"])):
                if write["previous_state"] != previous or write["chunk_index"] != index:
                    raise mp.AuditError("notebook predecessor/index differs")
                linked = write["request_ids"]
                if len(linked) not in (1, 2):
                    raise mp.AuditError("writer repair count differs")
                first = requests[linked[0]]
                expected_messages = writer._messages(previous, "", chunk,
                    paper.PaperContext(setting["allowance"]), setting["allowance"])
                if first["messages"] != [asdict(m) for m in expected_messages]:
                    raise mp.AuditError("writer supplied evidence differs")
                accepted = any(e.endswith("_accepted") for e in write["update_events"])
                if accepted:
                    candidate, error = mp._candidate(setting["format"], responses[linked[-1]]["text"])
                    if error or candidate != write["state"]:
                        raise mp.AuditError("accepted notebook differs from raw response")
                elif write["state"] != previous:
                    raise mp.AuditError("fallback did not preserve previous state")
                if write["stored_tokens"] > setting["allowance"]:
                    raise mp.AuditError("stored memory exceeds allowance")
                if not status["model_is_fake"]:
                    import hashlib
                    digest = hashlib.sha256(write["rendered"].encode()).hexdigest()
                    recounts = summary["recounts"]
                    if (recounts["evidence"] != "independent_cached_tokenizer"
                            or recounts["counts"].get(digest) != write["stored_tokens"]):
                        raise mp.AuditError("independent stored-token recount differs")
                previous = write["state"]
            if summary["final_memory"] != previous:
                raise mp.AuditError("final notebook differs")
            expected = [(name, previous, q) for q in item["questions"]]
        if len(assessments) != len(expected):
            raise mp.AuditError("reader coverage differs")
        for row, (condition, context, q) in zip(assessments, expected):
            request, response = requests[row["source_request_id"]], responses[row["source_request_id"]]
            if (row["condition"] != condition or row["question_id"] != q["question_id"]
                    or request["purpose"] != "action"
                    or request["messages"] != [asdict(m) for m in reader_messages(context, q["question"])]
                    or row["answer"] != response["text"]
                    or any(row[k] != v for k, v in grade(row["answer"], q["aliases"]).items())):
                raise mp.AuditError("reader input/output/scoring differs")
        total_requests += len(requests)
        all_responses.extend(responses)
        for condition in sorted({x["condition"] for x in assessments}):
            subset = [x for x in assessments if x["condition"] == condition]
            rows.append(dict(condition=condition, questions=len(subset),
                f1=sum(x["f1"] for x in subset) / len(subset),
                correct=sum(x["exact_match"] for x in subset),
                stored_tokens=writes[-1]["stored_tokens"] if writes else None,
                updates=len(writes), repairs=sum(x["purpose"] == "memory_repair" for x in requests),
                fallbacks=sum("memory_fallback:previous_valid_memory" in x["update_events"] for x in writes),
                writer_output_tokens=sum(x["output_tokens"] for x in responses if x["purpose"] != "action"),
                writer_seconds=sum(x["elapsed_seconds"] for x in responses if x["purpose"] != "action"),
                max_stored_tokens=max((x["stored_tokens"] for x in writes), default=0),
                output_cap_hits=sum(x["output_tokens"] >= (READER_CAP if x["purpose"] == "action" else WRITER_CAP)
                                    for x in responses)))
    if total_requests != status["delegated_calls"] or total_requests > item["request_ceiling"]:
        raise mp.AuditError("physical request accounting differs")
    return dict(status=status, qasper_id=item["qasper_id"], source_tokens=item["source_tokens"],
                rows=rows, requests=total_requests, responses=len(all_responses),
                input_tokens=sum(x["input_tokens"] for x in all_responses),
                output_tokens=sum(x["output_tokens"] for x in all_responses),
                generation_seconds=sum(x["elapsed_seconds"] for x in all_responses))
