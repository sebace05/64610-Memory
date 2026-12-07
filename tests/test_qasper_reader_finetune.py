"""Offline reader-pilot checks; no Qwen weights, GPU calls or released labels."""
import copy
import json

import pytest

from game_memory import evaluation_io as io
from game_memory import qasper_reader_finetune as pilot


def article(name, answer):
    paragraph = f"The measured discount was {answer} for the training sample."
    return dict(title=name, abstract="Abstract.",
        full_text=[dict(section_name="Results", paragraphs=[paragraph])],
        qas=[dict(question_id=name+"/Q1", question="What was the measured discount?",
            answers=[dict(answer=dict(extractive_spans=[answer], unanswerable=False,
                yes_no=None, free_form_answer="", evidence=[paragraph]))])])


def inputs():
    training = {"train-paper": article("train-paper", "0.90"),
                "val-paper": article("val-paper", "0.95")}
    hashes = {}
    for article_id, data in training.items():
        source, _ = pilot.sample.render_article(data)
        hashes[article_id] = pilot.q.text_sha(source)
    annotations = []
    for article_id, value in (("train-paper", "0.90"), ("val-paper", "0.95")):
        for fmt in ("prose", "json"):
            note = (f"discount {value}" if fmt == "prose" else
                    json.dumps({"discount":value}, separators=(",", ":")))
            annotations.append(dict(article_id=article_id, question_id=article_id+"/Q1",
                format=fmt, notebook=note, source_sha256=hashes[article_id],
                notebook_sha256=pilot.q.text_sha(note), writer_run="frozen-v4-run",
                supported_answer=value, reviewer="independent reviewer"))
    cases = [dict(article_id="val-paper", question_id="val-paper/Q1", format=fmt,
                  source_sha256=hashes["val-paper"],
                  sufficient="discount 0.95" if fmt == "prose" else '{"discount":"0.95"}',
                  missing="discount omitted" if fmt == "prose" else '{"discount":"omitted"}',
                  evidence_quote="0.95", reviewer="independent reviewer")
             for fmt in ("prose", "json")]
    return training, annotations, cases, hashes


def test_compilation_preserves_article_split_and_notebook_evidence_targets():
    training, annotations, cases, _ = inputs()
    annotations[0]["supported_answer"] = None
    examples, hashes, questions = pilot.compile_examples(
        training, annotations, {"val-paper"}, len)
    pilot.validate_gate(cases, {"val-paper"}, hashes, questions, len)
    assert {x["article_id"] for x in examples if x["split"] == "train"} == {"train-paper"}
    assert {x["article_id"] for x in examples if x["split"] == "validation"} == {"val-paper"}
    assert next(x for x in examples if x["article_id"] == "train-paper" and
                x["source"] == "notebook_prose")["target"] == "unanswerable"
    assert next(x for x in examples if x["article_id"] == "train-paper" and
                x["source"] == "passage")["target"] == "0.90"
    assert len(pilot._training_rows(examples, "passage", "train")) == 1
    assert len(pilot._training_rows(examples, "mixed", "train")) == 3


def test_unreviewed_or_mismatched_gate_is_rejected():
    training, annotations, cases, hashes = inputs()
    _, _, questions = pilot.compile_examples(training, annotations, {"val-paper"}, len)
    bad = copy.deepcopy(cases)
    bad[0]["missing"] = "discount 0.95 appears here too"
    with pytest.raises(io.AuditError, match="evidence contrast"):
        pilot.validate_gate(bad, {"val-paper"}, hashes, questions, len)
    bad = copy.deepcopy(cases)
    bad[0]["article_id"] = "train-paper"
    with pytest.raises(io.AuditError, match="outside validation"):
        pilot.validate_gate(bad, {"val-paper"}, hashes, questions, len)
    bad = copy.deepcopy(cases)
    bad[1]["sufficient"] = '{"discount": "0.95"'  # Missing closing brace.
    with pytest.raises(io.AuditError, match="invalid, over budget"):
        pilot.validate_gate(bad, {"val-paper"}, hashes, questions, len)


def test_gate_does_not_require_citation_placeholder_in_supported_answer():
    cases = [dict(article_id="paper", question_id="q", format=fmt) for fmt in ("prose", "json")]
    predictions = [dict(article_id="paper", question_id="q", format=fmt, arm=arm,
                        prediction="baseline transformer" if arm == "sufficient" else "unanswerable")
                   for fmt in ("prose", "json") for arm in ("sufficient", "missing")]
    report = pilot.gate_metrics(cases, predictions,
        {("paper", "q"): {"answers": ["baseline transformer BIBREF8"]}})
    assert report["by_format"]["prose"]["supported_correct"] == 1
    assert report["by_format"]["json"]["pair_correct"] == 1


def test_gate_recovery_requires_complete_frozen_request_response_pairs():
    _, _, cases, _ = inputs()
    questions = {("val-paper", "val-paper/Q1"): {"question":"What was the measured discount?"}}
    events = []
    for case in cases:
        for arm in ("sufficient", "missing"):
            identity = dict(article_id=case["article_id"], question_id=case["question_id"],
                format=case["format"], arm=arm,
                context_sha256=pilot.q.text_sha(case[arm]),
                question=questions[(case["article_id"], case["question_id"])]["question"])
            events.extend([dict(event="request", **identity),
                dict(event="response", **identity, prediction="0.95" if arm == "sufficient"
                     else "unanswerable", input_tokens=10, output_tokens=1,
                     generation_seconds=.1)])
    assert len(pilot.gate_predictions_from_trace(cases, questions, events)) == 4
    with pytest.raises(io.AuditError, match="cover every"):
        pilot.gate_predictions_from_trace(cases, questions, events[:-1])
    wrong = copy.deepcopy(events)
    wrong[0]["context_sha256"] = "wrong"
    with pytest.raises(io.AuditError, match="frozen context differs"):
        pilot.gate_predictions_from_trace(cases, questions, wrong)


def test_published_handoff_joins_only_reviewed_targets_and_checks_bytes(tmp_path, monkeypatch):
    source_article = article("paper", "0.95")
    source, _ = pilot.sample.render_article(source_article)
    note = "discount 0.95"
    step = dict(chunk_index=0, source_start=0, source_end=len(source),
        chunk_sha256=pilot.q.text_sha(source),
        previous_state_sha256=pilot.q.text_sha(""), state=note,
        state_sha256=pilot.q.text_sha(note), stored_tokens=len(note))
    row = dict(cohort="replication-fresh", paper_id="paper",
        source_sha256=pilot.q.text_sha(source), source_tokens=len(source), format="prose",
        question_ids=["paper/Q1"], steps=[step])
    for name in pilot.HANDOFF_FILES:
        (tmp_path/name).write_text(json.dumps({**row,
            "cohort":name.removesuffix(".jsonl")})+"\n")
    monkeypatch.setattr(pilot.runtime, "TRAIN_SHA", "fixture-source")
    io.save(tmp_path/"manifest.json", dict(schema=pilot.HANDOFF_MANIFEST,
        writer="paper-notebook-writer-v4", question_blind=True,
        model=pilot.runtime.MODEL_ID, revision=pilot.runtime.REVISION,
        notebook_token_budget=pilot.BUDGET, max_source_chunk_tokens=pilot.BUDGET,
        native_qasper_train_sha256="fixture-source",
        files={name:{"sha256":io.sha(tmp_path/name), "source_run":"frozen-run"}
               for name in pilot.HANDOFF_FILES}))
    label = dict(cohort="replication-fresh", article_id="paper", question_id="paper/Q1",
        format="prose", state_sha256=pilot.q.text_sha(note),
        supported_answer="0.95", reviewer="reviewer-1")
    rows = pilot.handoff_annotations(tmp_path, [label], {"paper":source_article}, len)
    assert rows[0]["notebook"] == note
    assert rows[0]["supported_answer"] == "0.95"
    assert rows[0]["writer_run"] == "frozen-run"
    with pytest.raises(io.AuditError, match="different notebook bytes"):
        pilot.handoff_annotations(tmp_path, [{**label,"state_sha256":"wrong"}],
                                  {"paper":source_article}, len)
    (tmp_path/"replication-fresh.jsonl").write_text("corrupted\n")
    with pytest.raises(io.AuditError, match="handoff bytes differ"):
        pilot.handoff_annotations(tmp_path, [label], {"paper":source_article}, len)


def test_gate_scores_support_and_abstention_as_separate_abilities():
    training, annotations, cases, _ = inputs()
    _, _, questions = pilot.compile_examples(training, annotations, {"val-paper"}, len)
    predictions = []
    for case in cases:
        for arm, answer in (("sufficient", "0.95"), ("missing", "unanswerable")):
            predictions.append(dict(article_id=case["article_id"],
                question_id=case["question_id"], format=case["format"], arm=arm,
                prediction=answer))
    result = pilot.gate_metrics(cases, predictions, questions)
    assert result["by_format"]["prose"]["pair_correct"] == 1
    assert result["passed"] is False  # One article does not establish reliability.
    many_cases, many_predictions, many_questions = [], [], {}
    for index in range(pilot.GATE_MIN_ARTICLES_PER_FORMAT):
        for case in cases:
            copied = {**case, "article_id":f"validation-{index}"}
            many_cases.append(copied)
            many_questions[(copied["article_id"], copied["question_id"])] = {"answers":["0.95"]}
            for arm, answer in (("sufficient", "0.95"), ("missing", "unanswerable")):
                many_predictions.append(dict(article_id=copied["article_id"],
                    question_id=copied["question_id"], format=copied["format"],
                    arm=arm, prediction=answer))
    assert pilot.gate_metrics(many_cases, many_predictions, many_questions)["passed"] is True
    predictions[0]["prediction"] = "unanswerable"
    result = pilot.gate_metrics(cases, predictions, questions)
    assert result["passed"] is False
    assert result["by_format"]["prose"]["supported_correct"] == 0
    assert result["by_format"]["prose"]["missing_abstained"] == 1
    with pytest.raises(io.AuditError, match="coverage"):
        pilot.gate_metrics(cases, predictions[:-1], questions)


def test_adapter_only_trains_query_value_updates_and_masks_reader_prompt():
    torch = pytest.importorskip("torch")
    from transformers import Qwen3Config, Qwen3ForCausalLM
    torch.manual_seed(0)
    model = Qwen3ForCausalLM(Qwen3Config(vocab_size=32, hidden_size=32,
        intermediate_size=64, num_hidden_layers=1, num_attention_heads=2,
        num_key_value_heads=1, head_dim=16, max_position_embeddings=128))
    names = pilot.attach_lora(model)
    assert len(names) == 2
    assert all(p.requires_grad == name.endswith((".a", ".b"))
               for name, p in model.named_parameters())
    ids, labels = pilot.supervised_tokens([1, 2, 3], [4, 5])
    assert labels == [-100, -100, -100, 4, 5]
    loss = model(input_ids=torch.tensor([ids]), labels=torch.tensor([labels])).loss
    loss.backward()
    assert any(p.grad is not None and p.grad.abs().sum() > 0
               for name, p in model.named_parameters() if name.endswith(".b"))
    assert all(p.grad is None for name, p in model.named_parameters()
               if not name.endswith((".a", ".b")))


def test_gpu_stages_require_separate_bounded_authorization(tmp_path):
    path = tmp_path/"authority.json"
    io.save(path, dict(scope=pilot.VERSION, instruction="Reader pilot approved",
                       max_gpu_seconds=3600))
    assert pilot.read_authorization(path)["max_gpu_seconds"] == 3600
    bad = tmp_path/"wrong.json"
    io.save(bad, dict(scope="historical-release-v4", instruction="Old run authority",
                      max_gpu_seconds=3600))
    with pytest.raises(io.AuditError, match="separate reader-pilot"):
        pilot.read_authorization(bad)


def test_gate_comparison_rejects_unmatched_cases(tmp_path):
    paths = []
    for arm in ("stock", "passage", "mixed"):
        path = tmp_path/f"{arm}.json"
        io.save(path, dict(arm=arm, package_sha256="same", passed=True,
            by_format={"prose":{}, "json":{}},
            cases=[dict(article_id="A", question_id="Q", format="prose")]))
        paths.append(path)
    assert pilot.compare_gates(*paths)["writer_training_allowed"] is True
    io.save(tmp_path/"mismatch.json", dict(arm="mixed", package_sha256="different",
        passed=True, by_format={}, cases=[]))
    with pytest.raises(io.AuditError, match="not matched"):
        pilot.compare_gates(paths[0], paths[1], tmp_path/"mismatch.json")


def test_gate_only_loads_selected_adapter_for_same_package_and_arm(tmp_path):
    adapter = tmp_path/"epoch-2.safetensors"
    adapter.write_bytes(b"fixture adapter identity")
    io.save(tmp_path/"selection.json", dict(arm="mixed", package_sha256="prepared-A",
        passage_dataset_sha256="passages-A", mixed_dataset_sha256="mixed-A",
        chosen_epoch=2, adapter_sha256=io.sha(adapter)))
    assert pilot.verify_adapter(adapter, "mixed", {"manifest_sha256":"prepared-B",
        "mixed_dataset_sha256":"mixed-A"})["chosen_epoch"] == 2
    with pytest.raises(io.AuditError, match="selected training checkpoint"):
        pilot.verify_adapter(adapter, "passage", {"passage_dataset_sha256":"passages-A"})
    with pytest.raises(io.AuditError, match="selected training checkpoint"):
        pilot.verify_adapter(adapter, "mixed", {"mixed_dataset_sha256":"mixed-B"})
    io.save(tmp_path/"passage-selection.json", dict(arm="passage",
        package_sha256="earlier-passage-package", passage_dataset_sha256="passages-A",
        chosen_epoch=2, adapter_sha256=io.sha(adapter)))
    (tmp_path/"selection.json").write_text((tmp_path/"passage-selection.json").read_text())
    assert pilot.verify_adapter(adapter, "passage", {"manifest_sha256":"later-full-package",
        "passage_dataset_sha256":"passages-A"})["chosen_epoch"] == 2


def test_preparation_freezes_separate_articles_and_detects_tampering(tmp_path, monkeypatch):
    training, annotations, cases, _ = inputs()
    training["gate-paper"] = article("gate-paper", "0.95")
    source, _ = pilot.sample.render_article(training["gate-paper"])
    for case in cases:
        case["article_id"] = "gate-paper"
        case["question_id"] = "gate-paper/Q1"
        case["source_sha256"] = pilot.q.text_sha(source)
    class CharacterTokenizer:
        def encode(self, text, **_):
            return list(text)
        def apply_chat_template(self, messages, **_):
            return "\n".join(m["content"] for m in messages)
    monkeypatch.setattr(pilot.sample, "load_training", lambda _: {
        "train-paper":training["train-paper"], "val-paper":training["val-paper"]})
    monkeypatch.setattr(pilot.sample, "overlap", lambda *args: [])
    monkeypatch.setattr(pilot.sample, "prior_development", lambda _: (set(), {}))
    monkeypatch.setattr(pilot.runtime, "cached_tokenizer", lambda _: CharacterTokenizer())
    monkeypatch.setattr(pilot.q, "load_release", lambda _: ([], {}))
    monkeypatch.setattr(pilot, "handoff_annotations", lambda *args: annotations)
    paths = [tmp_path/name for name in ("source.json", "development.json",
                                       "labels.jsonl", "gate.jsonl")]
    paths[0].write_text("fixture source")
    paths[1].write_text(json.dumps({"gate-paper":training["gate-paper"]}))
    monkeypatch.setattr(pilot, "DEV_SHA", io.sha(paths[1]))
    paths[2].write_text("\n".join(json.dumps(x) for x in annotations))
    paths[3].write_text("\n".join(json.dumps(x) for x in cases))
    handoff = tmp_path/"handoff"
    handoff.mkdir()
    (handoff/"manifest.json").write_text("fixture")
    for name in pilot.HANDOFF_FILES:
        (handoff/name).write_text("fixture")
    (handoff/"replication-fresh.jsonl").write_text("\n".join(
        json.dumps({"paper_id":name}) for name in
        ["val-paper"]+[f"z{i:02}" for i in range(39)]))
    monkeypatch.setattr(pilot, "READER_MIN_VALIDATION_ARTICLES", 1)
    monkeypatch.setattr(pilot, "GATE_MIN_ARTICLES_PER_FORMAT", 1)
    tokenizer = tmp_path/"tokenizer"
    tokenizer.mkdir()
    for name in ("tokenizer.json", "tokenizer_config.json"):
        (tokenizer/name).write_text("fixture")
    root = tmp_path/"prepared"
    manifest = pilot.prepare(root, paths[0], paths[1], handoff, paths[2], paths[3], tokenizer)
    assert manifest["counts"]["validation/notebook_json"] == 1
    assert manifest["gate_article_ids"] == ["gate-paper"]
    assert len(pilot.read_package(root)[1]) == 6
    with pytest.raises(FileExistsError):
        pilot.prepare(root, paths[0], paths[1], handoff, paths[2], paths[3], tokenizer)
    (root/"gate.json").write_text("[]")
    with pytest.raises(io.AuditError, match="differs from frozen manifest"):
        pilot.read_package(root)


def test_mixed_reader_does_not_let_many_passages_hide_notebook_errors():
    rows = ([dict(source="passage") for _ in range(10)] +
            [dict(source="notebook_prose"), dict(source="notebook_json")])
    weights = pilot._source_weights(rows)
    assert weights["passage"] == pytest.approx(.4)
    assert weights["notebook_prose"] == pytest.approx(4.)
    predictions = ([dict(source="passage", f1=1.) for _ in range(10)] +
                   [dict(source="notebook_prose", f1=0.),
                    dict(source="notebook_json", f1=0.)])
    assert pilot._macro_f1(predictions) == pytest.approx(1/3)


def test_passage_dataset_identity_survives_later_notebook_reviews():
    training, annotations, _, _ = inputs()
    passage, _, _ = pilot.compile_examples(training, [], {"val-paper"}, len,
                                          require_notebooks=False)
    full, _, _ = pilot.compile_examples(training, annotations, {"val-paper"}, len)
    identity = pilot.passage_dataset_sha256(passage, "reader prompt", {"tokenizer.json":"same"})
    assert identity == pilot.passage_dataset_sha256(full, "reader prompt",
                                                     {"tokenizer.json":"same"})
    changed = copy.deepcopy(passage)
    changed[0]["target"] = "different answer"
    assert identity != pilot.passage_dataset_sha256(changed, "reader prompt",
                                                    {"tokenizer.json":"same"})
    mixed_identity = pilot.mixed_dataset_sha256(full, "reader prompt",
                                               {"tokenizer.json":"same"})
    changed = copy.deepcopy(full)
    next(x for x in changed if x["source"] == "notebook_prose")["target"] = "different"
    assert mixed_identity != pilot.mixed_dataset_sha256(changed, "reader prompt",
                                                        {"tokenizer.json":"same"})
