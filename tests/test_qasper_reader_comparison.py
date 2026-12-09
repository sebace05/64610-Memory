import json

import pytest

from game_memory import evaluation_io as io, longbench_qasper as q
from scripts import compare_qasper_readers as readers


@pytest.fixture
def comparison(tmp_path):
    packet = tmp_path / "packet"
    raw = tmp_path / "raw"
    packet.mkdir()
    raw.mkdir()
    template = "Article: {context}\nQuestion: {input}"
    question = "Which dataset?"
    contexts = {"prose": "  Corpus A.\n", "json": '{"corpus":"A"}',
                "annotated_passage": "The authors used Corpus A.", "no_context": ""}
    io.save(packet / "inputs.json", dict(template=template, records=[
        dict(id="q", question=question, contexts=contexts)]))
    stock = {c:dict(prediction="unanswerable", **q.grade("unanswerable", ["Corpus A"]))
             for c in ("prose", "json", "no_context")}
    io.save(tmp_path / "scoring.json", {"q":dict(article="p", stratum="short", answers=["Corpus A"], stock=stock)})
    io.save(packet / "manifest.json", dict(version=readers.VERSION, revision=readers.REVISION,
        led_decoding=readers.DECODE, input_sha256=io.sha(packet/"inputs.json"), source_files={},
        scoring_sha256=io.sha(tmp_path/"scoring.json")))
    digest = io.sha(packet/"manifest.json")
    io.save(tmp_path / "plan.json", dict(manifest_sha256=digest))
    io.save(raw / "outcome.json", dict(complete=True, manifest_sha256=digest, worker_seconds=1,
                                      calls=dict(led=4, qwen=1)))
    shutdown = tmp_path / "shutdown-test"
    shutdown.mkdir()
    io.save(shutdown / "verified.json", dict(tasks=0))
    for reader in ("led", "qwen"):
        events = []
        for c in (readers.CONDITIONS if reader == "led" else ("annotated_passage",)):
            key = dict(reader=reader, condition=c, id="q")
            prompt = (question + "\n\n" + contexts[c] if reader == "led" else
                      q.reader_messages(template, contexts[c], question)[0].content)
            events.append(dict(event="request", prompt=prompt, **key))
            events.append(dict(event="response", prediction="Corpus A" if contexts[c] else "unanswerable",
                input_tokens=10, output_tokens=3, generation_seconds=.1, request_to_response_seconds=.3,
                finish_reason="eos", **key))
        (raw / (reader+"-events.jsonl")).write_text("".join(json.dumps(e)+"\n" for e in events))
    return tmp_path


def test_pairs_fixed_notebooks_and_reuses_only_identical_stock_conditions(comparison):
    readers.report(comparison)
    report = io.read(comparison / "report/metrics.json")
    assert report["led_minus_qwen_f1_points"]["notebook_mean"]["estimate"] == 100
    assert report["led_minus_qwen_f1_points"]["annotated_passage"]["estimate"] == 0
    assert report["upstream"]["mismatches"] == 0
    assert report["metrics"]["led/no_context"]["abstentions"] == 1
    assert report["reused_stock_calls"] == 3
    scores = io.read(comparison / "report/predictions.json")["q"]
    assert {arm for arm, result in scores.items() if result["reused"]} == {
        "qwen/prose", "qwen/json", "qwen/no_context"}


@pytest.mark.parametrize("damage", ["strip_note", "lost_response"])
def test_declines_a_changed_notebook_or_unresolved_request(comparison, damage):
    path = comparison / "raw/led-events.jsonl"
    events = [json.loads(line) for line in path.read_text().splitlines()]
    if damage == "strip_note":
        events[0]["prompt"] = events[0]["prompt"].rstrip()
    else:
        events.pop()
    path.write_text("".join(json.dumps(e)+"\n" for e in events))
    with pytest.raises(ValueError, match="raw prompt|incomplete raw"):
        readers.report(comparison)
    assert not (comparison / "report").exists()
