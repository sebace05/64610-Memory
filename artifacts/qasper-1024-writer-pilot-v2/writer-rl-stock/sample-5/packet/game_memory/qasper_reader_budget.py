"""Paired reader-budget execution and replay using the v4 durable writer units."""
from dataclasses import asdict
import time

from . import checked_paper_memory as checked
from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_reader_training as training

BUDGETS = (2048, 4096, 8192)
FORMATS = ("prose", "json")
READERS = ("stock", "adapter")
LIMITS = q.ExecutionLimits(None, 65536, 10240, 128, 2048)


def public_inputs(plan, papers, questions, plan_sha256, count):
    """Project the verified local plan onto allowed inference inputs."""
    if (plan["budgets"] != list(BUDGETS) or plan["writer"] != checked.AUTO_PROMPT_VERSION
            or plan["reader"] != q.READER_VERSION or plan["model_revision"] != runtime.REVISION
            or plan["gpu"] != q.GPU or (plan["context_tokens"], plan["writer_cap"], plan["reader_cap"])
            != (LIMITS.context_tokens, LIMITS.writer_output_tokens, LIMITS.reader_output_tokens)):
        raise io.AuditError("reader or writer protocol differs from the budget study")
    if (set(papers) != set(questions) or not papers or set(papers) & set(plan["training_papers"])
            or not set(plan["diagnostic_papers"]) <= set(papers)):
        raise io.AuditError("overlapping or incomplete paper cohort")
    contexts, public_questions = {}, []
    qids, source_hashes = set(), set()
    for pid, record in sorted(papers.items()):
        chunks = record["chunks"]
        source = "".join(chunks)
        digest = q.text_sha(source)
        if (not chunks or not all(chunks) or digest in source_hashes or digest != record["source_sha256"]
                or count(source) != record["source_tokens"] or record["final_chunk_index"] != len(chunks)-1
                or [q.text_sha(s) for s in chunks] != record["chunk_sha256"]
                or any(count(s) > LIMITS.source_chunk_tokens for s in chunks)):
            raise io.AuditError(f"overlapping source or invalid fixed chunks for {pid}")
        source_hashes.add(digest)
        contexts[pid] = dict(context=source, chunks=chunks, source_tokens=count(source),
                             tails={str(b): q.recent_tail(source, count, b) for b in BUDGETS})
        if not questions[pid]:
            raise io.AuditError("missing evaluation questions")
        for row in questions[pid]:
            if row["id"] in qids or not row["question"]:
                raise io.AuditError("duplicate question or missing text")
            qids.add(row["id"])
            public_questions.append(dict(id=row["id"], input=row["question"], context_key=pid))
    return dict(manifest_sha256=plan_sha256, settings={"writer_prompt": checked.AUTO_PROMPT_VERSION},
                template=plan["reader_template"], contexts=contexts, questions=public_questions)


def writer_jobs(public):
    return [dict(kind="writer", context_key=pid, format=fmt, budget=b, chunk_index=i,
                 unit_id=f"w-{j}-{fmt}-{b}-{i}")
            for j, (pid, group) in enumerate(sorted(public["contexts"].items()))
            for b in BUDGETS for fmt in FORMATS for i in range(len(group["chunks"]))]


def preflight(public, tokenizer):
    """CPU envelopes include two failed generations and capacity for the final answer."""
    max_writer = max_reader = 0
    for job in writer_jobs(public):
        pid, fmt, budget = q.chain_key(job)
        writer = q.writer_for(public, fmt, pid)
        chunk = public["contexts"][pid]["chunks"][job["chunk_index"]]
        base = paper.prompt_tokens(tokenizer, writer._messages(writer.empty(), chunk, budget))
        # The stored state is inserted once. Reserve the historical 3x budget headroom
        # for retokenization and 1024 further tokens for feedback and message boundaries.
        envelope = base + 3 * budget + checked.MAX_TOOL_CALLS * LIMITS.writer_output_tokens + 1024
        max_writer = max(max_writer, envelope)
    for row in public["questions"]:
        source = public["contexts"][row["context_key"]]
        for tail in source["tails"].values():
            messages = q.reader_messages(public["template"], tail["text"], row["input"])
            max_reader = max(max_reader, paper.prompt_tokens(tokenizer, messages) + LIMITS.reader_output_tokens)
        empty = q.reader_messages(public["template"], "", row["input"])
        max_reader = max(max_reader, paper.prompt_tokens(tokenizer, empty) + 3 * max(BUDGETS)
                         + 512 + LIMITS.reader_output_tokens)
    if max(max_writer, max_reader) > LIMITS.context_tokens:
        raise io.AuditError("tokenizer preflight exceeds the frozen context limit")
    return dict(max_writer_envelope=max_writer, max_reader_envelope=max_reader,
                context_tokens=LIMITS.context_tokens, maximum_writer_attempts=checked.MAX_TOOL_CALLS,
                hardware_fit_verified=False)


def reader_jobs(public, states, reader):
    jobs = []
    for i, question in enumerate(public["questions"]):
        pid = question["context_key"]
        for b in BUDGETS:
            for fmt in (*FORMATS, "recent"):
                context = (public["contexts"][pid]["tails"][str(b)]["text"] if fmt == "recent"
                           else states[pid, fmt, b])
                jobs.append(dict(kind="reader", context_key=pid, condition=fmt, budget=b,
                                 question=question["input"], question_index=i, context=context,
                                 unit_id=f"r-{reader}-{i}-{fmt}-{b}"))
    return jobs


def audited_unit(public, units, job, previous, count, tok, real):
    directory = units / job["unit_id"]
    summary = q.audit_unit(directory, job, public, previous, count=count, tok=tok, real=real,
                           limits=LIMITS)
    _, responses, _ = q._events(directory)
    total = dict(unit_id=job["unit_id"], input_tokens=sum(r["input_tokens"] for r in responses),
                 output_tokens=sum(r["output_tokens"] for r in responses),
                 generation_seconds=sum(r["elapsed_seconds"] for r in responses),
                 end_to_end_seconds=summary["end_to_end_seconds"])
    return summary, responses, total


def writer_states(public, units, count, tok=None, real=True):
    states, updates = {}, []
    for job in writer_jobs(public):
        pid, fmt, budget = q.chain_key(job)
        key = (pid, fmt, budget)
        previous = states.get(key, q.initial_state(public, job))
        summary, responses, total = audited_unit(public, units, job, previous, count, tok, real)
        if summary["model"].get("reader_adapter_sha256") is not None:
            raise io.AuditError("writer was run with a reader adapter")
        write, = io._jsonl(units / job["unit_id"] / "writes.jsonl")
        states[key] = summary["state"]
        updates.append(dict(paper=pid, representation=fmt, budget=budget, chunk_index=job["chunk_index"],
                            previous_state_sha256=q.text_sha(previous), state_sha256=q.text_sha(summary["state"]),
                            stored_tokens=summary["stored_tokens"], calls=len(responses), repairs=len(responses)-1,
                            fallback="memory_fallback:previous_valid_memory" in write["update_events"], **total))
    return states, updates


def audit(public, units, adapter_sha256, count, tok=None, *, real=True):
    states, updates = writer_states(public, units, count, tok, real)
    predictions, stock = [], {}
    for reader in READERS:
        for job in reader_jobs(public, states, reader):
            previous = q.initial_state(public, job)
            summary, responses, total = audited_unit(public, units, job, previous, count, tok, real)
            expected_adapter = adapter_sha256 if reader == "adapter" else None
            if summary["model"].get("reader_adapter_sha256") != expected_adapter:
                raise io.AuditError("reader weights do not match the assigned arm")
            pid, fmt, budget = q.chain_key(job)
            qid = public["questions"][job["question_index"]]["id"]
            context = job["context"]
            tokens = count(context)
            if tokens > budget:
                raise io.AuditError("reader received an over-budget context")
            digest = responses[0]["metadata"]["rendered_prompt_sha256"]
            if not real and digest is None:
                digest = io.digest([asdict(m) for m in q._reader_job(job, public, previous)])
            signature = (digest, q.text_sha(context), total["input_tokens"])
            key = (pid, qid, fmt, budget)
            if reader == "stock":
                stock[key] = signature
            elif signature != stock[key]:
                raise io.AuditError("stock and adapter reader inputs differ")
            predictions.append(dict(paper=pid, qid=qid, reader=reader, representation=fmt,
                                    budget=budget, answer=summary["answer"], context_tokens=tokens,
                                    context_sha256=signature[1], prompt_sha256=digest, **total))
    expected = [row["unit_id"] for row in [*updates, *predictions]]
    if len(expected) != len(set(expected)) or set(expected) != {p.name for p in units.iterdir()}:
        raise io.AuditError("missing, duplicate or unexpected raw units")
    return dict(plan_sha256=public["manifest_sha256"], adapter_sha256=adapter_sha256,
                predictions=predictions, writer_updates=updates)


def execute(public, out, adapter, adapter_sha256, commit, deadline, *, loader=None, attach=None):
    """One stock writer chain per budget/format. Both readers consume each frozen result."""
    units = out / "units"
    model_dir = out / "runtime"
    model_dir.mkdir()
    model = (loader or (lambda path: q.load_model(path, limits=LIMITS)))(model_dir)
    tok = getattr(model, "_tokenizer", None)
    real = model.metadata["is_fake"] is False

    def stage(name, jobs):
        status = q._run_shard(dict(public, jobs=jobs), out / name, commit=commit, loader=lambda _: model,
                              deadline=deadline, clock=time.monotonic, units_root=units, limits=LIMITS)
        if not status["complete"]:
            raise TimeoutError(f"reader budget allocation ended before {name} completed")

    stage("writers", writer_jobs(public))
    states, _ = writer_states(public, units, model.count_tokens, tok, real)
    stage("stock", reader_jobs(public, states, "stock"))
    if io.sha(adapter / "adapter_model.safetensors") != adapter_sha256:
        raise io.AuditError("reader adapter checksum changed")
    (attach or training.load_adapter)(model, adapter)
    model._metadata["reader_adapter_sha256"] = adapter_sha256
    stage("adapter", reader_jobs(public, states, "adapter"))
    audit(public, units, adapter_sha256, model.count_tokens, tok, real=real)
