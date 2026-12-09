"""CPU checks for the quote checkpoint: each offset-checkpoint failure, real chunks, packing, packet."""
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io, model_runtime as runtime
from game_memory.notebook_check import check_notebook
import offset_modal
from offset_worker import padded
from quote_checkpoint import FULL, SOFT, execute_step, messages, pack, render, validate

ROOT = Path(__file__).resolve().parent
TOK = ROOT.parent/"qasper-1024-heldout-replication"/"handoff"/"model-snapshot"/runtime.REVISION
CHUNK = ("Visual question answering (VQA) tests reasoning. The benchmark includes 248,349 "
         "training questions and 14,000 images.\nWe report accuracy of 58.2% on the test set. "
         "We report results. We report results.")


def entry(claim, section, quote):
    return dict(claim=claim, section=section, quote=quote)


def reply(retained=(), new=(), priority=()):
    return json.dumps(dict(retained=list(retained), new=list(new), priority=list(priority)))


def reasons(raw, prior=()):
    return [r["reason"] for r in validate(raw, list(prior), CHUNK, 0)[1]]


def validator_cases():
    ok = entry("The VQA benchmark includes 248,349 training questions.", "data",
               "The benchmark includes 248,349 training questions and 14,000 images.")
    facts, errors, _, _, _ = validate(reply(new=[ok], priority=["new:0"]), [], CHUNK, 0)
    fact = facts[0]
    assert not errors and CHUNK[fact["span"]["start"]:fact["span"]["end"]] == fact["quote"] == ok["quote"]
    # Whitespace differences resolve to the exact source slice, including a newline.
    loose = entry("Accuracy was 58.2% on the test set.", "results", "14,000 images. We report accuracy of 58.2%")
    facts, errors, _, _, _ = validate(reply(new=[loose], priority=["new:0"]), [], CHUNK, 0)
    assert not errors and facts[0]["quote"] == "14,000 images.\nWe report accuracy of 58.2%"
    cases = [
        (entry("A claim about trees.", "aim", "Trees grow in forests."), "quote_not_found"),
        (entry("The paper reports results.", "results", "We report results."), "quote_ambiguous"),
        (entry("The benchmark is described.", "data", "enchmark includes 248,349"), "quote_splits_word"),
        # The offset checkpoint's dominant failure: the number exists elsewhere in the chunk.
        (entry("Accuracy reached 58.2%.", "results", "Visual question answering (VQA) tests reasoning."),
         "claim number missing verbatim"),
        (entry("VQA tests reasoning.", "task", "Visual question answering (VQA) tests reasoning."), "invalid_section"),
        (dict(claim="x", section="aim", span=dict(start=0, end=10)), "invalid_claim_fields"),
    ]
    for value, expected in cases:
        found = reasons(reply(new=[value], priority=["new:0"]))
        assert any(expected in r for r in found), (expected, found)
    assert reasons("not json") == ["malformed_json"]
    # A restated prior fact becomes a keep instead of a rejection or a new citation.
    prior = [dict(id="c0:0:10:0", claim="VQA tests reasoning.", section="aim",
                  span=dict(chunk_index=0, start=0, end=10), quote="x")]
    restated = entry("vqa tests reasoning.", "aim", "Visual question answering (VQA) tests reasoning.")
    facts, errors, remapped, _, _ = validate(reply(retained=["c0:0:10:0"], new=[restated],
                                                priority=["c0:0:10:0", "new:0"]), prior, CHUNK, 0)
    assert facts == prior and not errors and remapped == [dict(entry="new:0", kept="c0:0:10:0")]
    # Entity-tracking chunk 3 in quote-v2: retained IDs absent from priority must survive, ranked last.
    two = prior + [dict(prior[0], id="c0:20:30:1", claim="The data has 248,349 questions.", section="data")]
    added = entry("Accuracy was 58.2% on the test set.", "results", "We report accuracy of 58.2% on the test set.")
    facts, errors, _, appended, _ = validate(reply(retained=["c0:0:10:0", "c0:20:30:1"], new=[added],
                                                   priority=["new:0"]), two, CHUNK, 0)
    assert [f["id"] for f in facts][1:] == ["c0:0:10:0", "c0:20:30:1"] and not errors
    assert [a["entry"] for a in appended] == ["c0:0:10:0", "c0:20:30:1"]
    words = "Three highly reliable annotators labeled 2,220 posts."
    facts, errors, _, _, _ = validate(reply(new=[entry("The corpus used 3 highly reliable annotators.", "data", words)], priority=["new:0"]),
                                      [], words, 0)
    assert facts and not errors
    assert any("number missing" in r for r in reasons(reply(new=[entry("The corpus used 4 annotators.", "data",
        "The benchmark includes 248,349 training questions and 14,000 images.")], priority=["new:0"])))
    # v3.1: a bare question is not a finding; a quoted example question inside a statement is fine.
    asks = "Key questions include, `Does spatial attention help answer specific question-types?' We report results."
    found = [r["reason"] for r in validate(reply(new=[entry("Spatial attention helps specific question-types.", "results",
        "Does spatial attention help answer specific question-types?")], priority=["new:0"]), [], asks, 0)[1]]
    assert "quote_is_a_question" in found, found
    example = "For positional questions we ask `What is to the left of <object>?' using box locations. Done."
    facts, errors, _, _, _ = validate(reply(new=[entry("Positional questions use box locations.", "data",
        "For positional questions we ask `What is to the left of <object>?' using box locations.")], priority=["new:0"]), [], example, 0)
    assert facts and not errors
    # v3.1: first-letter case and a sentence-final stop where the source continues still map to the exact slice.
    text = "Results improve: the model achieves an accuracy of 51.1% on bigrams, which is relatively low overall."
    facts, errors, _, _, _ = validate(reply(new=[entry("Bigram accuracy is 51.1%, relatively low.", "results",
        "The model achieves an accuracy of 51.1% on bigrams.")], priority=["new:0"]), [], text, 0)
    assert not errors and facts[0]["quote"] == "the model achieves an accuracy of 51.1% on bigrams"
    return len(cases) + 10


def real_chunks():
    """Whole real sentences quoted with collapsed whitespace must locate exactly."""
    cohort = io.read(ROOT/"cohort.json")["papers"]
    checked = 0
    for pid in offset_modal.QUOTE_ROSTER:
        for step, chunk in enumerate(cohort[pid]["chunks"]):
            sentences = [m for m in re.finditer(r"(?<=[.!?]\s)[A-Z][^\n]{40,300}?[.!?](?=\s)", chunk)
                         if chunk.count(m[0]) == 1]
            assert sentences, (pid, step)
            for m in sentences[:5]:
                quote = " ".join(m[0].split())
                facts, errors, _, _, _ = validate(reply(new=[entry(quote, "method", quote)], priority=["new:0"]),
                                               [], chunk, step)
                assert not errors and facts[0]["span"]["start"] == m.start() and facts[0]["quote"] == m[0], (pid, step, errors)
                checked += 1
    return checked


def step_cases(tok, count):
    first = entry("The VQA benchmark includes 248,349 training questions.", "data",
                  "The benchmark includes 248,349 training questions and 14,000 images.")
    aim = entry("VQA tests reasoning.", "aim", "Visual question answering (VQA) tests reasoning.")
    bad = entry("Accuracy reached 58.2%.", "results", "Visual question answering (VQA) tests reasoning.")
    calls = []

    def once(raw):
        def generate(request):
            calls.append(request)
            return raw, dict(input_tokens=1, output_tokens=1)
        return generate

    result = execute_step([], CHUNK, 0, tok, "Test prompt", once(reply(new=[first, bad, aim], priority=["new:0", "new:1", "new:2"])), lambda _: None)
    assert len(calls) == 1 and len(result["attempts"]) == 1 and result["trainable"]
    assert [f["section"] for f in result["accepted"]] == ["data", "aim"]
    targets = {r["format"]: r["target"] for r in result["rows"]}
    assert list(json.loads(targets["json"])) == ["aim", "data"] and targets["prose"].startswith("[Aim]")
    for fmt, text in targets.items():
        assert check_notebook(text, format=fmt, limit=1024, count_tokens=count).state == text
    payload = json.loads(messages(result["accepted"], "Next chunk.", "Test prompt")[1]["content"])
    assert payload == dict(previous_facts=[dict(id=f["id"], claim=f["claim"]) for f in result["accepted"]],
                           current_chunk="Next chunk.")
    calls.clear()
    fallback = execute_step(result["accepted"], CHUNK, 1, tok, "Test prompt", once(reply(new=[bad], priority=["new:0"])), lambda _: None)
    assert len(calls) == 1 and fallback["prior_fallback"] and not fallback["trainable"]
    assert fallback["accepted"] == result["accepted"]
    empty = execute_step([], CHUNK, 0, tok, "Test prompt", once("{"), lambda _: None)
    assert empty["empty_target"] and not empty["trainable"] and empty["rows"][1]["target"] == "{}"


def packing(count):
    filler = [dict(id=f"r{i}", claim=f"Result claim {i} " + "memory " * 30, section="results") for i in range(60)]
    floor = [dict(id="a", claim="The paper studies VQA.", section="aim"),
             dict(id="d", claim="VQA has 248,349 questions.", section="data")]
    ranked = filler + floor  # Floor facts ranked last must still survive.
    keep, targets, drops, protected = pack(ranked, count, lambda fmt, text: 0)
    assert protected == ["a", "d"] and {"a", "d"} <= {f["id"] for f in keep}
    assert all(count(t) <= SOFT for t in targets.values()) and drops
    assert [f for f in keep if f["section"] == "results"] == filler[:len(keep) - 2]
    assert {d["reason"] for d in drops} == {"joint_960_token_target"}
    _, _, seq_drops, _ = pack(floor + filler[:3], count, lambda fmt, text: FULL - 50 + count(text))
    assert seq_drops and {d["reason"] for d in seq_drops} == {"full_sequence_4608_tokens"}
    ids, labels = padded([1, 2, 3, 4], [-100, -100, 3, 4], 9)
    assert ids == [1, 2, 3, 4, 3, 4, 3, 4, 3] and labels == [-100, -100, 3, 4, 3, 4, 3, 4, 3]
    assert padded([1, 2], [-100, 2], 2) == ([1, 2], [-100, 2])


def sealed_replays():
    """Earlier runs must still replay from their own sealed packet code."""
    import offset_report
    counts = []
    for work in (ROOT/"offset-checkpoint", ROOT/"quote-checkpoint"):
        offset_report.use(work)
        _, records, _ = offset_report.proof_and_rows(io.read(offset_report.PACKET/"plan.json"))
        counts.append(sum(map(len, records.values())))
    assert counts == [13, 13], counts
    return counts


def dry_data_freeze():
    """All four data batches seal together: 56 distinct papers, 224 updates, v3 settings."""
    names = [f"data{k}" for k in range(1, offset_modal.DATA_BATCHES+1)]
    with tempfile.TemporaryDirectory() as scratch:
        real = {n: offset_modal.VARIANTS[n]["work"] for n in names}
        plans = []
        try:
            for n in names:
                offset_modal.VARIANTS[n]["work"] = Path(scratch)/n
                offset_modal.VARIANTS[n]["work"].mkdir()
                v = offset_modal.VARIANTS[n]
                offset_modal.freeze(v["roster"], v["updates"], "dry run, not a launch", n)
                plans.append(offset_modal.read_plan(v["work"]/"packet")[1])
        finally:
            for n in names:
                offset_modal.VARIANTS[n]["work"] = real[n]
        papers = [p for plan in plans for p in plan["roster"]]
        cohort = io.read(ROOT/"cohort.json")["papers"]
        assert len(papers) == len(set(papers)) == len(cohort) and set(papers) == set(cohort)
        assert sum(plan["updates"] for plan in plans) == 224 == sum(plan["max_calls"] for plan in plans)
        assert all(plan["teacher"]["max_new_tokens"] == 4096 and plan["teacher"]["do_sample"] is False for plan in plans)
        prompt = (offset_modal.VARIANTS["quote3"]["work"]/"prompt.txt").read_bytes()
        assert all((Path(scratch)/n/"packet/prompt.txt").read_bytes() == prompt for n in names)


def dry_freeze(name="quote"):
    """Freeze the real 13-update packet into a scratch copy and verify its sealed plan."""
    with tempfile.TemporaryDirectory() as scratch:
        variant = offset_modal.VARIANTS[name]
        real = variant["work"]
        try:
            variant["work"] = Path(scratch)
            shutil.copy2(real/"prompt.txt", Path(scratch)/"prompt.txt")
            offset_modal.freeze(offset_modal.QUOTE_ROSTER, 13, "dry run, not a launch", name)
            body, plan = offset_modal.read_plan(Path(scratch)/"packet")
            try:
                offset_modal.freeze(offset_modal.QUOTE_ROSTER, 13, "", name)
            except io.AuditError:
                pass
            else:
                raise AssertionError("freeze accepted an empty authorization")
        finally:
            variant["work"] = real
        assert plan["max_calls"] == 13 and plan["smoke_tokens"] == FULL and plan["step_module"] == "quote_checkpoint"
        assert plan["teacher"]["do_sample"] is False and "quote_checkpoint.py" in plan["payload_sha256"]
        assert sum(map(len, io.read(body/"source.json").values())) == 13


def forgetting_cases():
    """A rewrite of a previous fact is not forgetting; an uncovered deletion under budget is; a packer drop never is."""
    import teacher_dataset as data
    fact = lambda claim: dict(id=claim[:8], claim=claim, section="data")
    old = fact("The GoodNewsEveryone dataset is collected from 82 different sources.")
    lost = fact("The QuAC dataset contains 83,568 training questions.")
    rewrite = fact("The GoodNewsEveryone dataset contains 5,000 headlines from 82 news sources.")
    unit = lambda dropped: dict(trainable=True, added=[rewrite], dropped=dropped)
    assert data.trained(unit([dict(fact=old, reason="omitted_by_teacher")]))
    assert data.forgotten(unit([dict(fact=lost, reason="omitted_by_teacher")])) == [lost]
    assert data.trained(unit([dict(fact=lost, reason="joint_960_token_target")]))
    assert not data.trained(dict(trainable=False, added=[], dropped=[]))


def preflight():
    tok = runtime.cached_tokenizer(TOK)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    rejected = validator_cases()
    located = real_chunks()
    step_cases(tok, count)
    packing(count)
    dry_freeze("quote3")
    dry_data_freeze()
    forgetting_cases()
    replays = sealed_replays()
    print(f"{rejected} validator cases, {located} real-chunk quotes located exactly, single-call step, "
          "fallback and empty rows not trainable, runtime-equal ordered targets, floor and sequence-limit "
          f"packing, padded smoke row, forgetting exclusion, sealed v3 checkpoint and 224-update data packets, and sealed replays {replays} verified.")


if __name__ == "__main__":
    preflight()
