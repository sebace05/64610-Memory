"""Software fixtures run the normal three-stage executor with a CPU-only fake model."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import time

import pytest

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_reader_budget as rb
from game_memory import qasper_reader_budget_report as reporting
from game_memory.components import Generation
from scripts import qasper_reader_budget_run as run


def inputs():
    chunks = ["a"*1800, "b"*1200]
    plan = dict(budgets=list(rb.BUDGETS), writer="paper-notebook-writer-v4", reader=q.READER_VERSION,
                model_revision=rb.runtime.REVISION, gpu=q.GPU, context_tokens=65536, writer_cap=10240,
                reader_cap=128, training_papers=["train"], diagnostic_papers=["a"],
                reader_template="Article {context}\nQuestion {input}")
    papers = {"a": dict(chunks=chunks, final_chunk_index=1, source_tokens=3000,
                        source_sha256=q.text_sha("".join(chunks)), chunk_sha256=[q.text_sha(c) for c in chunks])}
    questions = {"a": [dict(id="q", question="A held-out question?", aliases=["secret-label"])]}
    return plan, papers, questions


class Model:
    def __init__(self):
        self._metadata = dict(is_fake=True)
        self.calls = []

    @property
    def metadata(self):
        return self._metadata.copy()

    def count_tokens(self, text):
        return len(text)

    def generate(self, messages, *, purpose):
        self.calls.append((purpose, messages))
        if purpose == "reader":
            text = "fine" if "reader_adapter_sha256" in self.metadata else "base"
        elif purpose == "memory" and len(self.calls) == 1:
            text = "e"*2049
        elif "JSON object" in messages[0].content:
            text = '{"state":"new"}'
        else:
            text = "new"
        return Generation(text, 12, len(text), 0.1, dict(finish_reason="eos"))


def execute_fixture(tmp_path, public):
    out = tmp_path / "runner" / "raw"
    out.mkdir(parents=True)
    adapter = tmp_path / "adapter"
    adapter.mkdir()
    weights = adapter / "adapter_model.safetensors"
    weights.write_bytes(b"fake")
    model = Model()
    rb.execute(public, out, adapter, io.sha(weights), lambda: None, time.monotonic()+300,
               loader=lambda _: model, attach=lambda *_: None)
    return public, out / "units", io.sha(weights), model


@pytest.fixture
def completed(tmp_path):
    return execute_fixture(tmp_path, rb.public_inputs(*inputs(), "plan", len))


def test_stored_writer_chains_feed_the_paired_reader_report(tmp_path):
    plan, papers, questions = inputs()
    papers["a"]["stratum"] = "fixture"
    questions["a"][0]["aliases"] = ["fine"]
    plan["diagnostic_qids"] = {"a": ["q"]}
    directory = tmp_path / "plan"
    directory.mkdir()
    io.save(directory / "papers.json", papers)
    io.save(directory / "questions.json", questions)
    plan["files"] = {name: io.sha(directory / name) for name in ("papers.json", "questions.json")}
    io.save(directory / "plan.json", plan)
    public = rb.public_inputs(plan, papers, questions, io.sha(directory / "plan.json"), len)
    _, units, adapter, _ = execute_fixture(tmp_path, public)
    runner = tmp_path / "runner"
    (runner / "packet").mkdir()
    io.save(runner / "packet/public.json", public)
    replay = rb.audit(public, units, adapter, len, real=False)
    io.save(runner / "evaluation.json", dict(**replay, complete=True, allocation_seconds=1,
            reserved_gpu_seconds=2, public_sha256=io.sha(runner / "packet/public.json")))

    study = reporting.load_study(directory, runner)
    metrics, _ = reporting.tally_numeric(study, draws=10)
    for budget in rb.BUDGETS:
        for representation in ("prose", "json", "recent"):
            delta = metrics["contrasts"][f"adapter-stock/{budget}/{representation}"]
            assert delta["estimate_pp"] == 100
    assert metrics["primary"]["estimate_pp"] == 0
    packet, paths = reporting.evidence_packet(study, runner)
    for update in replay["writer_updates"]:
        path = paths["a", "q", update["representation"], update["budget"]]
        case = packet["cases"][path[update["chunk_index"]]]
        assert q.text_sha(case["context"]) == update["state_sha256"]


def test_raw_units_shared_between_readers_and_one_repair(completed):
    public, units, digest, model = completed
    report = rb.audit(public, units, digest, len, real=False)
    assert len(report["writer_updates"]) == 12
    assert len(report["predictions"]) == 18
    assert sum(row["repairs"] for row in report["writer_updates"]) == 1
    assert sum(row["calls"] for row in report["writer_updates"]) == 13
    assert "secret-label" not in json.dumps(public)
    assert not any("held-out question" in str(msgs) for purpose, msgs in model.calls if purpose != "reader")
    for a, b in zip(report["predictions"][:9], report["predictions"][9:], strict=True):
        assert (a["answer"], b["answer"]) == ("base", "fine")
        assert a["context_sha256"] == b["context_sha256"] and a["prompt_sha256"] == b["prompt_sha256"]
    assert [r["context_tokens"] for r in report["predictions"][:9] if r["representation"] == "recent"] == [2048, 3000, 3000]


@pytest.mark.parametrize("problem", ["overlap", "duplicate", "wrong_chunk", "missing_chunk"])
def test_packet_rejects_overlap_duplicates_and_altered_chains(problem):
    plan, papers, questions = inputs()
    if problem == "overlap":
        plan["training_papers"] = ["a"]
    elif problem == "duplicate":
        questions["a"] += deepcopy(questions["a"])
    elif problem == "wrong_chunk":
        papers["a"]["chunk_sha256"].reverse()
    else:
        papers["a"]["chunks"].pop(0)
    with pytest.raises(io.AuditError):
        rb.public_inputs(plan, papers, questions, "plan", len)


def test_incomplete_unit_cannot_be_resumed_as_new_work(completed):
    public, units, _, model = completed
    job = rb.writer_jobs(public)[0]
    (units / job["unit_id"] / "completion.json").unlink()
    calls = len(model.calls)
    with pytest.raises(io.AuditError, match="no completion record"):
        q._run_shard(dict(public, jobs=[job]), units.parent / "new-observer", units_root=units,
                     commit=lambda: None, clock=time.monotonic, deadline=time.monotonic()+300,
                     limits=rb.LIMITS, loader=lambda _: model)
    assert len(model.calls) == calls


def test_changed_adapter_input_after_resealing_unit_is_rejected(completed):
    public, units, digest, _ = completed
    directory = units / "r-adapter-0-prose-2048"
    events = io._jsonl(directory / "events.jsonl")
    events[1]["metadata"]["rendered_prompt_sha256"] = "wrong prompt"
    (directory / "events.jsonl").write_text("".join(json.dumps(e)+"\n" for e in events))
    receipt = io.read(directory / "completion.json")
    receipt["files"]["events.jsonl"] = io.sha(directory / "events.jsonl")
    (directory / "completion.json").write_text(json.dumps(receipt))
    with pytest.raises(io.AuditError, match="inputs differ"):
        rb.audit(public, units, digest, len, real=False)


def test_overbudget_and_extra_units_fail(completed):
    public, units, digest, _ = completed
    (units / "unplanned").mkdir()
    with pytest.raises(io.AuditError, match="unexpected raw units"):
        rb.audit(public, units, digest, len, real=False)
    (units / "unplanned").rmdir()
    # Independent serving-tokenizer replay finds the over-budget retained note.
    with pytest.raises(io.AuditError, match="recount differs"):
        rb.audit(public, units, digest, lambda s: 2049 if s == "new" else len(s), real=False)


def test_allocation_overrun_retains_charge(tmp_path):
    run_plan = {"approved_seconds": 900}
    io.save(tmp_path / "plan.json", run_plan)
    io.save(tmp_path / "app-reference.json", {"app_id": "app"})
    start = datetime.now(timezone.utc)
    io.save(tmp_path / "reservation.json", dict(run_plan_sha256=io.sha(tmp_path/"plan.json"),
                                                 reserved_seconds=900, utc=start.isoformat()))
    proof = tmp_path / "shutdown-fixture"
    proof.mkdir()
    io.save(proof / "verified.json", dict(app_id="app", tasks=0, state="stopped",
                                           service_stopped_utc=(start + timedelta(seconds=901)).isoformat()))
    (tmp_path / "raw").mkdir()
    io.save(tmp_path / "raw/outcome.json", dict(complete=True, worker_seconds=800))
    with pytest.raises(io.AuditError, match="exceeded"):
        run.accounting(tmp_path, run_plan)
    assert io.read(tmp_path/"accounting.json")["allocation_seconds"] == 901


def test_writer_preflight_reserves_both_repair_transcripts_and_rejects_overflow():
    class Tokenizer:
        def __init__(self, tokens):
            self.tokens = tokens
        def apply_chat_template(self, *args, **kwargs):
            return "prompt"
        def encode(self, *args, **kwargs):
            return range(self.tokens)

    public = rb.public_inputs(*inputs(), "plan", len)
    fit = rb.preflight(public, Tokenizer(100))
    assert fit["max_writer_envelope"] >= 8192 + 3 * 10240
    assert not fit["hardware_fit_verified"]
    with pytest.raises(io.AuditError, match="context limit"):
        rb.preflight(public, Tokenizer(16000))
