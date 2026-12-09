"""Execute and replay the four frozen renderings for each source-grounded question."""
from itertools import product
from pathlib import Path
import os
import time
import traceback

from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory import qasper_reader_finetune as reader

BUDGETS = {"compact": 1024, "expanded": 2048}
FORMATS = ("prose", "json")
LIMITS = q.ExecutionLimits(2048, 8192, 10240, 128)


def key(case):
    return case["qid"], case["density"], case["format"]


def check_roster(public, manifest):
    cases = public["cases"]
    ids = {case["qid"] for case in cases}
    keys = {key(case) for case in cases}
    if len(keys) != len(cases) or keys != set(product(ids, BUDGETS, FORMATS)):
        raise io.AuditError("missing or duplicate same-facts comparison cell")
    papers = {case["paper"] for case in cases}
    if (len(cases), len(ids), len(papers)) != (
            manifest["calls"], manifest["eligible_questions"], manifest["papers"]):
        raise io.AuditError("same-facts cohort changed")
    by_question = {}
    for case in cases:
        identity = case["paper"], case["question"], case["records_sha256"]
        if by_question.setdefault(case["qid"], identity) != identity:
            raise io.AuditError("source facts or question differ across renderings")
    if public["reader_adapter_sha256"] != manifest["reader_adapter_sha256"]:
        raise io.AuditError("unexpected reader adapter")


def request(case, template, tokenizer, adapter):
    prompt, _ = reader._prompt_ids(tokenizer, template, dict(
        context=case["note"], question=case["question"], target="unanswerable"))
    tokens = len(tokenizer.encode(case["note"], add_special_tokens=False))
    if (tokens != case["note_tokens"] or tokens > BUDGETS[case["density"]]
            or len(prompt) != case["prompt_tokens"] or len(prompt)+128 > LIMITS.context_tokens
            or q.text_sha(case["note"]) != case["note_sha256"]
            or io.digest(prompt) != case["prompt_ids_sha256"]):
        raise io.AuditError("frozen reader input, note hash or budget differs")
    fields = ("qid", "paper", "density", "format", "note_sha256", "records_sha256",
              "prompt_ids_sha256", "note_tokens", "prompt_tokens")
    return {**{field: case[field] for field in fields}, "adapter_sha256": adapter}


def acceptable(result, record):
    return (type(result.get("prediction")) is str
            and result.get("input_tokens") == record["prompt_tokens"]
            and type(result.get("output_tokens")) is int and 0 <= result["output_tokens"] <= 128
            and type(result.get("generation_seconds")) in (int, float) and result["generation_seconds"] >= 0)


def answer(public, manifest, model, tokenizer, events, deadline, commit, generate=reader._generate):
    check_roster(public, manifest)
    adapter = manifest["reader_adapter_sha256"]
    with events.open("x") as log:
        for case in public["cases"]:
            if time.monotonic() >= deadline:
                raise TimeoutError("same-facts deadline reached before reader call")
            record = request(case, public["template"], tokenizer, adapter)
            io._write_line(log, dict(event="request", **record))
            os.fsync(log.fileno())
            result = generate(model, tokenizer, public["template"],
                              dict(context=case["note"], question=case["question"]))
            if not acceptable(result, record):
                raise io.AuditError("same-facts generation disagrees with reader request")
            io._write_line(log, dict(event="response", **record, **result))
            os.fsync(log.fileno())
            commit()


def replay(public, manifest, tokenizer, events):
    check_roster(public, manifest)
    records = iter(io._jsonl(events))
    predictions = {}
    for case in public["cases"]:
        expected = request(case, public["template"], tokenizer, manifest["reader_adapter_sha256"])
        sent, received = next(records, None), next(records, None)
        if (sent != dict(event="request", **expected) or received is None
                or received.get("event") != "response"
                or any(received.get(k) != v for k, v in expected.items())
                or not acceptable(received, expected)):
            raise io.AuditError("same-facts log does not match the frozen request")
        predictions[key(case)] = received
    if next(records, None) is not None:
        raise io.AuditError("unexpected same-facts events")
    return predictions


def worker(packet: Path, out: Path, block, deadline, commit):
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    try:
        if block != 0:
            raise io.AuditError("same-facts study expects one block")
        manifest = io.read(packet/"manifest.json")
        public_path, reader_path = packet/"public.json", packet/"reader.safetensors"
        if (io.sha(public_path) != manifest["files"]["public.json"]
                or io.sha(reader_path) != manifest["reader_adapter_sha256"]):
            raise io.AuditError("same-facts public packet or reader adapter changed")
        public = io.read(public_path)
        model = q.load_model(out, limits=LIMITS)
        reader.attach_lora(model._model)
        reader.load_adapter(model._model, reader_path)
        model._model.eval()
        events = out/"reader.jsonl"
        answer(public, manifest, model._model, model._tokenizer, events, deadline, commit)
        replay(public, manifest, model._tokenizer, events)
        io.save(out/"outcome.json", dict(complete=True, block=block,
                worker_seconds=time.monotonic()-start, manifest_sha256=io.sha(packet/"manifest.json"),
                reader_events_sha256=io.sha(events)))
    except BaseException:
        io.save(out/"failure.json", dict(traceback=traceback.format_exc(), worker_seconds=time.monotonic()-start))
        raise
    finally:
        commit()
