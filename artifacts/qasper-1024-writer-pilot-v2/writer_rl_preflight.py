"""CPU checks for the on-policy writer stages.

`python writer_rl_preflight.py` checks draft scoring, pair construction, shards and
sealed packets. `python writer_rl_preflight.py run` (torch + transformers) checks the
repeat stop and rehearses run_sample and both run_train arms end to end on a tiny
random Qwen3; only the base model, GPU name, 4B adapter loading and draft length
are stand-ins.
"""
from pathlib import Path
import sys
import tempfile

sys.path[:0] = [str(Path.cwd()), str(Path(__file__).resolve().parent)]
from game_memory import evaluation_io as io
import writer_rl as rl
import writer_train as wt
from writer_train_preflight import tokenizer


def scoring(tok):
    """A teacher target is chosen over a verbatim copy, a loop and broken JSON; every verdict is kept."""
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    _, train, _ = wt.load_package()
    chains = io.read(wt.PACKAGE/"chains.json")
    added, _ = rl.teacher_facts(chains, sorted({r["article_id"] for r in train}))
    rows = [r for r in train if r["chunk_index"] > 0 and added[r["article_id"], r["chunk_index"]]][:6]
    records = []
    for r in rows:
        drafts = [dict(text=r["previous"], tokens=count(r["previous"]), eos=True, loop=False, sampled=False),
                  dict(text=r["target"], tokens=count(r["target"]), eos=True, loop=False, sampled=True),
                  dict(text=r["target"][:200], tokens=40, eos=False, loop=True, sampled=True),
                  dict(text='{"aim":["unfinished', tokens=6, eos=True, loop=False, sampled=True)]
        records.append(dict(paper=r["article_id"], format=r["format"], chunk_index=r["chunk_index"],
                            previous=r["previous"], drafts=drafts))
    rft, dpo, verdicts = rl.build([records], chains, count)
    assert len(verdicts) == len(rows) and all(len(v["drafts"]) == 4 for v in verdicts)
    assert [x["target"] for x in rft] == [r["target"] for r in rows], "teacher target not chosen"
    assert all(p["rejected_kind"] == "copy" and p["chosen"] == r["target"] for p, r in zip(dpo, rows))
    for v in verdicts:
        copy, good, loop, broken = v["drafts"]
        assert copy["copied"] and good["valid"] and loop["loop"] and not loop["valid"]
        assert not broken["valid"] if v["format"] == "json" else True
    # A lone valid draft gives an RFT row but no pair without a failure or a MARGIN-lower draft.
    alone = [dict(records[0], drafts=[records[0]["drafts"][1]])]
    rft1, dpo1, _ = rl.build([alone], chains, count)
    assert len(rft1) == 1 and not dpo1
    return len(rft), len(dpo)


def plans():
    import offset_modal
    manifest, _, _ = wt.load_package()
    keys = [tuple(k) for shard in rl.shards(manifest) for k in shard]
    assert len(keys) == len(set(keys)) == 2*len(manifest["train_papers"])
    assert not {p for p, _ in keys} & set(manifest["validation_papers"])
    with tempfile.TemporaryDirectory() as scratch:
        try:
            rl.freeze_samples("", Path(scratch))
            raise AssertionError("froze without authorization")
        except io.AuditError:
            pass
        made = rl.freeze_samples("dry run", Path(scratch))
        for k, plan in enumerate(made, 1):
            _, sealed = offset_modal.read_plan(Path(scratch)/f"sample-{k}"/"packet")
            assert sealed == plan and plan["source_adapter_sha256"] == wt.baseline_adapters()[rl.SOURCE][1]
        stock = rl.freeze_samples("dry run", Path(scratch)/"stock", only={1}, source="stock")[0]
        _, sealed = offset_modal.read_plan(Path(scratch)/"stock"/"sample-1"/"packet")
        assert sealed == stock and stock["source_adapter_sha256"] is None
        assert not (Path(scratch)/"stock"/"sample-1"/"packet"/"adapter.safetensors").exists()
    for k in range(1, rl.SHARDS+1):
        assert offset_modal.VARIANTS[f"rl-sample{k}"]["entry"] == "run_sample"
        assert offset_modal.VARIANTS[f"rl-stock-sample{k}"]["work"] == rl.SOURCES["stock"]/f"sample-{k}"
    return len(made), len(keys)


def main():
    tok = tokenizer()
    rows, pairs = scoring(tok)
    shards, chains = plans()
    print(f"scoring: teacher targets chosen over copy/loop/broken drafts on {rows} rows, {pairs} copy pairs, "
          f"lone valid drafts give no pair; {shards} sampling shards sealed over {chains} disjoint training chains.")


def repeat_criterion():
    import torch
    stop = rl.repeat_stop(2, span=3)
    seqs = torch.tensor([[9, 9, 1, 2, 3, 4, 1, 2, 3], [9, 9, 1, 2, 3, 4, 5, 6, 7]])
    for n in range(3, seqs.shape[1]+1):
        flags = stop(seqs[:, :n], None)
    assert flags.tolist() == [True, False] and stop.at == [7, None]


def batching():
    """Groups respect both budgets, keep every prompt once, and outputs return in prompt order."""
    prompts = [[0]*n for n in (3500, 100, 3400, 3600, 200, 3300, 3550)]
    groups = rl.batches(prompts, 1040, batch=18, budget=48000)
    assert sorted(i for g in groups for i in g) == list(range(len(prompts)))
    assert all(len(g)*(max(len(prompts[i]) for i in g)+1040) <= 48000 or len(g) == 1 for g in groups)
    assert rl.batches([[0]]*40, 10, batch=18, budget=10**9) == [list(range(18)), list(range(18, 36)), list(range(36, 40))]


def rehearse():
    import time
    from unittest import mock
    import torch
    import transformers
    from transformers import Qwen3Config, Qwen3ForCausalLM
    import offset_modal
    from game_memory import longbench_qasper as q
    repeat_criterion()
    batching()
    tok = tokenizer()
    torch.manual_seed(0)
    config = Qwen3Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=8192)
    patches = lambda: [mock.patch.object(torch.cuda, "get_device_name", lambda *a: "NVIDIA A10G"),
        mock.patch.object(q, "cached_model_path", lambda: offset_modal.STUDENT_TOKENIZER.parent),
        mock.patch.object(transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: Qwen3ForCausalLM(config)),
        mock.patch.object(rl.reader, "load_adapter", lambda m, p: None),
        mock.patch.dict(rl.drafts.__kwdefaults__, cap=12)]
    manifest, _, _ = wt.load_package()
    chains = io.read(wt.PACKAGE/"chains.json")
    cohort = io.read(wt.ROOT/"cohort.json")["papers"]
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    with tempfile.TemporaryDirectory() as scratch:
        scratch = Path(scratch)
        rl.freeze_samples("rehearsal", scratch)
        packet, out = scratch/"sample-6"/"packet", scratch/"sample-6"/"run"
        ctx = patches()
        for c in ctx:
            c.start()
        try:
            rl.run_sample(packet, out, commit=lambda: None)
            outcome = io.read(out/"outcome.json")
            assert outcome["complete"], (out/"error.txt").read_text() if (out/"error.txt").exists() else outcome
            records = io._jsonl(out/"records.jsonl")
            plan = io.read(packet/"plan.json")
            assert len(records) == sum(len(cohort[p]["chunks"]) for p, _ in plan["keys"])
            assert all(len(r["drafts"]) == 1+rl.K and r["drafts"][0]["sampled"] is False for r in records)
            assert all(d["tokens"] <= 12 for r in records for d in r["drafts"])
            # Stock source: no adapter in the packet, none loaded.
            rl.freeze_samples("rehearsal", scratch/"stock", only={6}, source="stock")
            calls = []
            with mock.patch.object(rl.reader, "load_adapter", lambda m, p: calls.append(p)):
                rl.run_sample(scratch/"stock"/"sample-6"/"packet", scratch/"stock"/"sample-6"/"run", commit=lambda: None)
            assert io.read(scratch/"stock"/"sample-6"/"run"/"outcome.json")["complete"] and not calls
            # Resume: a packet carrying the first two chunk indices continues the same chains.
            keys = [tuple(x) for x in plan["keys"]]
            chunks = io.read(packet/"chunks.json")
            head = [r for r in records if r["chunk_index"] < 2]
            state, start = rl.resume_point(head, chunks, keys)
            assert start == 2 and all(state[r["paper"], r["format"]] == r["next_state"] for r in head if r["chunk_index"] == 1)
            try:
                rl.resume_point(head[:-1], chunks, keys)
                raise AssertionError("accepted a partial chunk index")
            except io.AuditError:
                pass
            again = scratch/"sample-6-resumed"
            (again/"packet").parent.mkdir()
            import shutil
            shutil.copytree(packet, again/"packet")
            (again/"packet"/"prior-records.jsonl").write_text("".join(__import__("json").dumps(r, sort_keys=True)+"\n" for r in head))
            plan2 = io.read(again/"packet"/"plan.json")
            plan2["payload_sha256"]["prior-records.jsonl"] = io.sha(again/"packet"/"prior-records.jsonl")
            io.save(again/"packet"/"plan.json", plan2, overwrite=True) if "overwrite" in io.save.__code__.co_varnames else (
                (again/"packet"/"plan.json").write_text(__import__("json").dumps(plan2, indent=1, sort_keys=True)))
            auth = io.read(again/"packet"/"authority.json")
            auth["plan_sha256"] = io.sha(again/"packet"/"plan.json")
            (again/"packet"/"authority.json").write_text(__import__("json").dumps(auth, indent=1, sort_keys=True))
            rl.run_sample(again/"packet", again/"run", commit=lambda: None)
            resumed = io._jsonl(again/"run"/"records.jsonl")
            assert io.read(again/"run"/"outcome.json")["complete"], (again/"run"/"error.txt").read_text()
            assert resumed[:len(head)] == head and len(resumed) == len(records)
            assert [r["chunk_index"] for r in resumed] == sorted(r["chunk_index"] for r in resumed)
            # Tiny random drafts fail; give one update a valid teacher draft so both arms have data.
            rft, dpo, verdicts = rl.build([records], chains, count)
            assert len(verdicts) == len(records)
            _, train, _ = wt.load_package()
            row = next(r for r in train if r["chunk_index"] == 0)
            fake = dict(paper=row["article_id"], format=row["format"], chunk_index=0, previous=row["previous"],
                        drafts=[dict(text=row["target"], tokens=count(row["target"]), eos=True, loop=False, sampled=True),
                                records[0]["drafts"][0] | dict(eos=False, loop=True)])
            rft, dpo, _ = rl.build([[fake]], chains, count)
            assert len(rft) == len(dpo) == 1 and dpo[0]["rejected_kind"] == "loop"
            check = rl.check_data(manifest, cohort, chains)
            check["keys"] = check["keys"][:2]
            for arm, rows in (("rft", rft*4), ("dpo", dpo*4)):
                work = scratch/f"train-{arm}"
                plan = rl.train_packet(work, arm, rows, check, {}, manifest, "rehearsal")
                _, sealed = offset_modal.read_plan(work/"packet")
                assert sealed == plan
                with mock.patch.dict(rl.optimize.__kwdefaults__, accumulation=2):
                    rl.run_train(work/"packet", work/"run", commit=lambda: None)
                outcome = io.read(work/"run"/"outcome.json")
                assert outcome["complete"], (work/"run"/"error.txt").read_text()
                history, selection = io.read(work/"run"/"history.json"), io.read(work/"run"/"selection.json")
                assert [h["epoch"] for h in history] == [0, 1, 2] and selection["chosen_epoch"] == rl.select(history)["epoch"]
                assert all(h["optimizer_steps"] == 2 for h in history[1:])
                checked = io.read(work/"run"/"check-epoch-2.json")
                assert checked["summary"]["updates"] == sum(len(check["chunks"][p]) for p, _ in check["keys"])
                if arm == "dpo":
                    events = io._jsonl(work/"run"/"train-events.jsonl")
                    assert all("margin" in p for e in events for p in e["parts"])
        finally:
            for c in ctx:
                c.stop()
    print(f"repeat stop flags the repeated span only; run_sample wrote {len(records)} own-chain updates with "
          f"{1+rl.K} drafts each; both arms trained 2 epochs with own-chain checks and selection.")




def rehearse_dev():
    """run_dev end to end on CPU: tiny Qwen3, two dev papers, reader generation stubbed (it needs CUDA)."""
    from unittest import mock
    import torch
    import transformers
    from transformers import Qwen3Config, Qwen3ForCausalLM
    import offset_modal
    import writer_dev as dev
    from game_memory import longbench_qasper as q
    tok = tokenizer()
    torch.manual_seed(0)
    config = Qwen3Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=8192)
    cohort = io.read(dev.WORK/"dev-cohort.json")
    small = dict(cohort, papers=dict(sorted(cohort["papers"].items())[:2]))
    with tempfile.TemporaryDirectory() as scratch:
        scratch = Path(scratch)
        work = scratch/"dev"
        with mock.patch.object(dev, "WORK", work):
            work.mkdir()
            io.save(work/"dev-cohort.json", small)
            plans = dev.freeze("rehearsal")
        assert plans["stock"]["writer_adapter_sha256"] is None and plans["liam-writer"]["writer_adapter_sha256"]
        for name in ("stock", "liam-writer"):
            body = work/name/"packet"
            _, sealed = offset_modal.read_plan(body)
            assert sealed == plans[name]
            loads = []
            with mock.patch.object(torch.cuda, "get_device_name", lambda *a: "NVIDIA A10"), \
                    mock.patch.object(q, "cached_model_path", lambda: offset_modal.STUDENT_TOKENIZER.parent), \
                    mock.patch.object(transformers.AutoModelForCausalLM, "from_pretrained",
                                      lambda *a, **k: Qwen3ForCausalLM(config)), \
                    mock.patch.object(dev.reader, "load_adapter", lambda m, p: loads.append(Path(p).name)), \
                    mock.patch.dict(rl.drafts.__kwdefaults__, cap=12), mock.patch.object(dev, "RETRY_TOKENS", 12), \
                    mock.patch.object(dev.reader, "_generate", lambda m, t, tpl, row: dict(
                        prediction="unanswerable", input_tokens=1, output_tokens=1)):
                dev.run_dev(body, work/name/"run", commit=lambda: None)
            outcome = io.read(work/name/"run"/"outcome.json")
            assert outcome["complete"], (work/name/"run"/"error.txt").read_text()
            assert loads == (["reader.safetensors"] if name == "stock" else ["writer.safetensors", "reader.safetensors"])
            updates = io.read(work/name/"run"/"writer-updates.json")
            assert len(updates) == 2*sum(len(v["chunks"]) for v in small["papers"].values())
            assert any(len(u["calls"]) > 1 for u in updates), "no rejected first draft went through retries"
            answers = io.read(work/name/"run"/"answers.json")
            assert len(answers) == 2*sum(len(v["questions"]) for v in small["papers"].values())
    print(f"dev rehearsal: stock and adapter candidates sealed and run; {len(updates)} updates with checked-writer "
          f"retries; {len(answers)} reader answers per candidate.")





def rehearse_states():
    """run_states on CPU: tiny Qwen3 at five real DPO-writer states; same prompts, K+1 drafts each."""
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
    real = rl.collected_samples(rl.SOURCES["dpo-v1e2"])
    with tempfile.TemporaryDirectory() as scratch:
        scratch = Path(scratch)
        with mock.patch.dict(rl.SOURCES, mix=scratch/"mix"), \
                mock.patch.object(rl, "collected_samples", lambda work: [real[0][:5]]):
            plans = rl.freeze_states("rehearsal", shards_n=1)
        body = scratch/"mix"/"states-1"/"packet"
        _, sealed = offset_modal.read_plan(body)
        assert sealed == plans[0] and not (body/"adapter.safetensors").exists()
        with mock.patch.object(torch.cuda, "get_device_name", lambda *a: "NVIDIA A10"), \
                mock.patch.object(q, "cached_model_path", lambda: offset_modal.STUDENT_TOKENIZER.parent), \
                mock.patch.object(transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: Qwen3ForCausalLM(config)), \
                mock.patch.dict(rl.drafts.__kwdefaults__, cap=8):
            rl.run_states(body, scratch/"run", commit=lambda: None)
        assert io.read(scratch/"run"/"outcome.json")["complete"], (scratch/"run"/"error.txt").read_text()
        rows = io._jsonl(scratch/"run"/"records.jsonl")
        assert [(r["paper"], r["format"], r["chunk_index"], r["previous"]) for r in rows] == \
               [(r["paper"], r["format"], r["chunk_index"], r["previous"]) for r in real[0][:5]]
        assert all(len(r["drafts"]) == 1+rl.K for r in rows)
    print(f"state rehearsal: {len(rows)} real DPO-writer states resampled from stock weights with {1+rl.K} drafts each.")


if __name__ == "__main__":
    {"run": rehearse, "dev": rehearse_dev, "states": rehearse_states}.get(sys.argv[1] if sys.argv[1:] else "", main)()
