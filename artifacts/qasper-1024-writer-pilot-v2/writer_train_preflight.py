"""CPU checks before the writer SFT launch.

`python writer_train_preflight.py` checks data, runtime-path equivalence,
held-out plan and a dry freeze. `python writer_train_preflight.py loop` runs
the real fit() loop on a tiny random Qwen3 model and `... run` rehearses the
whole run() entry point on CPU (both need torch + transformers).
"""
from pathlib import Path
import sys
import tempfile

sys.path[:0] = [str(Path.cwd()), str(Path(__file__).resolve().parent)]
from game_memory import checked_paper_memory as checked, evaluation_io as io
from game_memory import paper_memory as paper, qasper_writer_finetune as fitmod
from game_memory.components import Generation, MemoryContext
from offset_checkpoint import FORMATS, HARD
import writer_train as wt

TOK = Path("artifacts/qasper-1024-heldout-replication/handoff/model-snapshot")


def tokenizer():
    from game_memory import model_runtime as runtime
    import offset_modal
    return runtime.cached_tokenizer(offset_modal.STUDENT_TOKENIZER.parent)


class Fake:
    """Returns the training target as the model's response and records each request."""
    def __init__(self, text, count):
        self.text, self.count_tokens, self.requests = text, count, []

    def generate(self, messages, *, purpose):
        self.requests.append((messages, purpose))
        return Generation(self.text, 1, 1, 0.)


def runtime_equivalence(rows, tok, count):
    """The evaluation writer sends the training prompt and stores the target verbatim."""
    for row in rows:
        writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
        if row["chunk_index"] == 0 and row["previous"] != writer.empty():
            raise AssertionError(f"{row['article_id']} {row['format']}: first input is not the runtime empty state")
        model = Fake(row["target"], count)
        result = writer.update(row["previous"], row["chunk"], MemoryContext(HARD), model)
        (messages, purpose), = model.requests
        trained = fitmod._prompt(tok, writer, row["previous"], row["chunk"], HARD)
        served = tok.apply_chat_template([dict(role=m.role, content=m.content) for m in messages],
                                         tokenize=False, add_generation_prompt=True)
        if purpose != "memory" or served != trained:
            raise AssertionError(f"{row['article_id']} {row['format']} {row['chunk_index']}: runtime prompt differs")
        if result.memory != row["target"] or result.events[-1] != "memory_accepted" or len(result.events) != 2:
            raise AssertionError(f"{row['article_id']} {row['format']} {row['chunk_index']}: target not stored verbatim")
    return len(rows)


def weights_and_judge(rows, data, tok, count):
    """New-token weights mark exactly the non-copied target tokens; the draft judge separates the failure kinds."""
    weighted = total = 0
    for row, (ids, labels, weights) in zip(rows, data):
        target = tok.encode(row["target"], add_special_tokens=False)
        new = [t for t, w in zip(target, weights[len(ids)-len(target)-1:]) if w > 1]
        weighted, total = weighted+len(new), total+len(target)
        assert len(weights) == len(labels) and all(w == 0 for w, x in zip(weights, labels) if x == -100)
        assert weights[-1] == 1 and set(weights) <= {0., 1., wt.NEW_WEIGHT}
        if row["target"] == row["previous"] and new:
            raise AssertionError("a verbatim copy has weighted tokens")
    # An appended prose line is weighted and the copied prefix is not.
    row = next(r for r in rows if r["format"] == "prose" and r["chunk_index"] > 0 and r["target"] != r["previous"])
    extra = dict(row, target=row["previous"].rstrip()+"\n- The appended fact names WMT14 and 28.4 BLEU.")
    _, labels = wt.training_tokens(tok, extra)
    w = wt.copy_weights(tok, extra, labels)
    marked = tok.decode([x for x, v in zip(labels, w) if v > 1])
    assert "WMT14 and 28.4 BLEU" in marked and row["previous"][:40] not in marked, marked
    later = [r for r in rows if r["chunk_index"] > 0 and r["target"] != r["previous"]]
    for r in later:
        good, copy = wt.judge(r, r["target"], count), wt.judge(r, r["previous"], count)
        if not good["accepted_first"] or good["copied"] or good["coverage"] not in (None, 1.):
            raise AssertionError(f"{r['article_id']} {r['format']} {r['chunk_index']}: teacher target misjudged")
        if good["retention"] is not None and good["retention"] < .5:
            raise AssertionError(f"{r['article_id']} {r['format']} {r['chunk_index']}: teacher retention scored low")
        if not copy["copied"] or copy["coverage"] not in (None, 0.) or copy["retention"] not in (None, 1.):
            raise AssertionError(f"{r['article_id']} {r['format']} {r['chunk_index']}: copy not caught")
    loop = wt.judge(later[0], (later[0]["target"]+"\n")*12, count)
    assert not loop["accepted_first"] and loop["coverage"] in (None, 0.)
    return weighted/total, len(later)


def heldout(manifest, count):
    cohort = io.read(wt.ROOT/"cohort.json")
    data = wt.heldout_plan(cohort, manifest["validation_papers"], manifest["manifest_sha256"])
    for pid, group in data["contexts"].items():
        if count(group["context"]) != group["source_tokens"] or any(count(c) > 2048 for c in group["chunks"]):
            raise AssertionError(f"{pid}: held-out source or chunk tokens differ from the runtime limits")
    if set(data["contexts"]) & set(manifest["train_papers"]) or len(data["contexts"]) != 6:
        raise AssertionError("held-out papers overlap training or are not the six validation papers")
    if [j["unit_id"] for j in data["jobs"]] != sorted({j["unit_id"] for j in data["jobs"]}, key=[j["unit_id"] for j in data["jobs"]].index):
        raise AssertionError("duplicate held-out unit")
    return len(data["jobs"])


def heldout_path(manifest, rows, count):
    """Evaluation-path chains for one validation paper, scripted with its teacher targets, then replayed."""
    from game_memory import longbench_qasper as q
    cohort = io.read(wt.ROOT/"cohort.json")
    complete = lambda p: {(r["format"], r["chunk_index"]) for r in rows if r["article_id"] == p} == {
        (f, i) for f in FORMATS for i in range(len(cohort["papers"][p]["chunks"]))}
    pid = next(p for p in sorted(manifest["validation_papers"]) if complete(p))
    data = wt.heldout_plan(cohort, [pid], "fixture")
    targets = {(r["format"], r["chunk_index"]): r["target"] for r in rows if r["article_id"] == pid}
    script = [targets[j["format"], j["chunk_index"]] for j in data["jobs"]]

    class Model:
        metadata = {"is_fake": True}
        count_tokens = staticmethod(count)

        def __init__(self):
            self.outputs = iter(script)

        def generate(self, messages, *, purpose):
            return Generation(next(self.outputs), 1, 1, .01)

    with tempfile.TemporaryDirectory() as scratch:
        status = q._run_shard(data, Path(scratch)/"work", commit=lambda: None, loader=lambda _: Model(),
                              deadline=float("inf"), clock=lambda: 1, units_root=Path(scratch)/"units",
                              limits=wt.limits())
        summary = wt.heldout_summary(data, Path(scratch)/"units", count, None, real=False)
    last = len(cohort["papers"][pid]["chunks"])-1
    assert status["complete"] and summary["updates"] == len(script) == summary["first_attempt_accepted"]
    assert summary["fallbacks"] == 0 and all(summary["final_notebooks"][f"{pid}/{f}"] == targets[f, last] for f in FORMATS)
    return len(script)


def dry_freeze():
    import offset_modal
    with tempfile.TemporaryDirectory() as scratch:
        try:
            wt.freeze("", Path(scratch)/"a")
            raise AssertionError("freeze accepted an empty authorization")
        except io.AuditError:
            pass
        plan = wt.freeze("dry run", Path(scratch)/"b")
        _, sealed = offset_modal.read_plan(Path(scratch)/"b"/"packet")
        assert sealed == plan and plan["starts_from"].startswith("stock")
        assert plan["lora"] == dict(rank=8, alpha=16, modules=["q_proj", "v_proj"])
        assert "writer_train.py" in plan["payload_sha256"] and "heldout.json" in plan["payload_sha256"]
        adapters = sorted(n for n in plan["payload_sha256"] if "safetensors" in n)
        assert adapters == [f"baseline/v1-epoch-{k}.safetensors" for k in (1, 2, 3)], adapters
        assert plan["cap_seconds"] == 13260 and plan["new_token_weight"] == wt.NEW_WEIGHT
    return plan


def heldout_freeze():
    """The held-out packet seals the collected selected adapter; the HF_HOME guard fails fast."""
    import os
    import shutil
    import offset_modal
    from game_memory import model_runtime as runtime
    if not (wt.WORK/"run"/"raw"/"selection.json").exists():
        return "skipped (no collected training run)"
    with tempfile.TemporaryDirectory() as scratch:
        plan = wt.freeze_heldout("dry run", work=Path(scratch)/"h")
        _, sealed = offset_modal.read_plan(Path(scratch)/"h"/"packet")
        selection = io.read(wt.WORK/"run"/"raw"/"selection.json")
        assert sealed == plan and plan["adapter_sha256"] == selection["adapter_sha256"]
        assert io.sha(Path(scratch)/"h"/"packet"/"adapter.safetensors") == selection["adapter_sha256"]
        copy = Path(scratch)/"tampered"
        shutil.copytree(wt.WORK/"run", copy)
        (copy/"raw"/selection["adapter"]).write_bytes(b"x")
        try:
            wt.freeze_heldout("dry run", training=copy, work=Path(scratch)/"t")
            raise AssertionError("held-out freeze accepted a changed adapter")
        except io.AuditError:
            pass
        v1 = wt.freeze_heldout_checked("dry run", work=Path(scratch)/"v1e2")
        _, sealed_v1 = offset_modal.read_plan(Path(scratch)/"v1e2"/"packet")
        assert sealed_v1 == v1 and v1["adapter_sha256"] == wt.baseline_adapters()["v1-epoch-2"][1]
        assert io.sha(Path(scratch)/"v1e2"/"packet"/"adapter.safetensors") == v1["adapter_sha256"]
        try:
            wt.freeze_heldout_checked("dry run", name="v1-epoch-3", work=Path(scratch)/"v1e3")
            raise AssertionError("sealed an adapter without a draft-check record")
        except FileNotFoundError:
            pass
        saved = os.environ.get("HF_HOME")
        os.environ["HF_HOME"] = "/tmp/checkpoint-hf"
        try:
            wt.write_heldout({}, Path(scratch), Path("missing"), "", 0, lambda: None)
            raise AssertionError("write_heldout ran with the teacher HF_HOME")
        except RuntimeError:
            pass
        finally:
            os.environ.pop("HF_HOME") if saved is None else os.environ.__setitem__("HF_HOME", saved)
    assert offset_modal.VARIANTS["writer-heldout"]["env"] == "runtime" and runtime.ENV["HF_HOME"] == "/cache/huggingface"
    return (f"epoch-{plan['chosen_epoch']} adapter sealed, tampered adapter refused, v1 epoch-2 sealed from its draft "
            f"check, unchecked v1 epoch-3 refused, HF_HOME guard fails fast")


def main():
    tok = tokenizer()
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    manifest, train, validation = wt.load_package()
    rows = train + validation
    data = wt.tokenized(tok, rows)
    share, judged = weights_and_judge(rows, data, tok, count)
    checked_rows = runtime_equivalence(rows, tok, count)
    jobs = heldout(manifest, count)
    scripted = heldout_path(manifest, rows, count)
    plan = dry_freeze()
    sealed = heldout_freeze()
    print(f"{checked_rows} rows re-tokenized to their package lengths and stored verbatim by the runtime writer "
          f"with the training prompt; {share:.1%} of target tokens get weight {wt.NEW_WEIGHT:g}; judge passes teacher "
          f"targets and catches copies on {judged} changed later rows; {jobs} held-out writer jobs within limits; {scripted} scripted held-out updates "
          f"ran and replayed through the evaluation path; dry freeze sealed "
          f"{plan['cap_seconds']} A10 seconds; held-out packet: {sealed}.")


def loop():
    """Real fit() on a tiny random Qwen3 using real token rows: selection, adapters, trace."""
    import torch
    from transformers import Qwen3Config, Qwen3ForCausalLM
    from game_memory import qasper_reader_finetune as reader
    tok = tokenizer()
    _, train, validation = wt.load_package()
    raw = train[:4] + validation[:2]
    rows = wt.tokenized(tok, raw)
    torch.manual_seed(0)
    config = Qwen3Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=8192)
    make = lambda: Qwen3ForCausalLM(config)
    model = make()
    base = {k: v.clone() for k, v in model.state_dict().items()}
    modules = reader.attach_lora(model)
    with tempfile.TemporaryDirectory() as scratch:
        out = Path(scratch)
        commits = []
        selection = wt.fit(model, rows[:4], rows[4:], out, device=torch.device("cpu"), deadline=float("inf"),
                           commit=lambda: commits.append(1), epochs=2, accumulation=2,
                           learning_rate=1e-2, tok=tok, validation_rows=raw[4:], check_tokens=6)
        history = io.read(out/"history.json")
        assert [h["epoch"] for h in history] == [0, 1, 2] and all(h["optimizer_steps"] == 2 for h in history[1:])
        assert selection["chosen_epoch"] == wt.select(history)["epoch"]
        drafts = io.read(out/"drafts-epoch-2.json")
        # Random-weight drafts stop at the cap; the checker rejects broken JSON (prose only has a budget).
        assert len(drafts) == 2 and all(d["output_tokens"] == 6 and not d["eos"] for d in drafts)
        assert not any(d["accepted_first"] for d in drafts if d["format"] == "json")
        assert history[0]["generation"]["failures"] >= 1 and history[0]["validation"]["new_tokens"] > 0
        assert history[2]["validation"]["token_weighted"] < history[0]["validation"]["token_weighted"], "no learning"
        frozen = {k: v for k, v in model.state_dict().items() if not k.endswith((".a", ".b"))}
        assert all(torch.equal(frozen[k.replace(".weight", ".base.weight") if k.replace(".weight", ".base.weight") in frozen else k], v)
                   for k, v in base.items()), "base weights changed"
        fresh = make()
        reader.attach_lora(fresh)
        reader.load_adapter(fresh, out/selection["adapter"])
        assert io.sha(out/selection["adapter"]) == selection["adapter_sha256"]
        base = wt.baseline_checks(fresh, tok, rows[4:], raw[4:], out,
                                  {"probe": (out/"epoch-1.safetensors", history[1]["adapter_sha256"])},
                                  device=torch.device("cpu"), deadline=float("inf"), commit=lambda: None)
        assert base["probe"]["generation"]["rows"] == 2
        events = io._jsonl(out/"train-events.jsonl")
        assert len(events) == 4 and all(e["event"] == "optimizer_step" for e in events)
        (out/"late").mkdir()
        try:
            wt.fit(make_lora(make, reader), rows[:4], rows[4:], out/"late", device=torch.device("cpu"),
                   deadline=0, commit=lambda: None, epochs=1, accumulation=2, tok=tok, validation_rows=raw[4:])
            raise AssertionError("fit ignored its deadline")
        except TimeoutError as error:
            late = str(error)
    print(f"tiny-model fit: {len(modules)} LoRA modules, drafts checked per epoch and for a baseline, losses "
          f"{[round(h['validation']['token_weighted'], 3) for h in history]}, chose epoch "
          f"{selection['chosen_epoch']}, adapter reloads, base frozen, deadline -> {late}.")


def rehearse():
    """The real run() on CPU over the full sealed packet; only the base model, GPU calls, baseline adapter
    loading (4B shapes), draft length and the held-out chains (scripted in main()) are stand-ins."""
    import time
    from unittest import mock
    import torch
    import transformers
    from transformers import Qwen3Config, Qwen3ForCausalLM
    import offset_modal
    from game_memory import longbench_qasper as q
    tok = tokenizer()
    torch.manual_seed(0)
    config = Qwen3Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=8192)
    calls = dict(baseline=[])
    with tempfile.TemporaryDirectory() as scratch:
        wt.freeze("rehearsal", Path(scratch)/"w")
        packet, out = Path(scratch)/"w"/"packet", Path(scratch)/"run"
        with mock.patch.object(torch.cuda, "get_device_name", lambda *a: "NVIDIA A10"), \
                mock.patch.object(torch.cuda, "synchronize", lambda *a: None), \
                mock.patch.object(torch.cuda, "max_memory_allocated", lambda *a: 0), \
                mock.patch.object(q, "cached_model_path", lambda: offset_modal.STUDENT_TOKENIZER.parent), \
                mock.patch.object(transformers.AutoModelForCausalLM, "from_pretrained",
                                  lambda *a, **k: Qwen3ForCausalLM(config)), \
                mock.patch.object(wt.reader, "load_adapter", lambda m, p: calls["baseline"].append(Path(p).name)), \
                mock.patch.object(wt, "write_heldout", lambda data, o, adapter, sha, deadline, commit:
                                  calls.update(heldout=(len(data["jobs"]), io.sha(adapter) == sha))), \
                mock.patch.dict(wt.fit.__kwdefaults__, check_tokens=4), \
                mock.patch.object(wt.generation_check, "__defaults__", (time.monotonic, 4, wt.CHECK_BATCH)):
            wt.run(packet, out, commit=lambda: None)
        outcome = io.read(out/"outcome.json")
        assert outcome["complete"] and "baseline_error" not in outcome, (out/"error.txt").read_text() \
            if (out/"error.txt").exists() else outcome
        history, entry = io.read(out/"history.json"), io.read(out/"entry.json")
        assert entry["train_rows"] == 358 and [h["epoch"] for h in history] == [0, 1, 2, 3]
        assert io.read(out/"selection.json")["chosen_epoch"] == wt.select(history)["epoch"]
        assert all(len(io.read(out/f"drafts-epoch-{k}.json")) == 40 for k in range(4))
        assert calls["baseline"] == [f"v1-epoch-{k}.safetensors" for k in (1, 2, 3)]
        assert all((out/f"baseline-v1-epoch-{k}.json").exists() for k in (1, 2, 3)) and calls["heldout"] == (48, True)
        steps = sum(h["optimizer_steps"] for h in history[1:])
    print(f"run() rehearsal: 358 rows, {steps} optimizer steps, 4 draft checks of 40 rows, 3 baseline checks, "
          f"selected adapter handed to 48 held-out jobs; outcome complete.")


def make_lora(make, reader):
    model = make()
    reader.attach_lora(model)
    return model


if __name__ == "__main__":
    {"loop": loop, "run": rehearse}.get(sys.argv[1] if sys.argv[1:] else "", main)()
