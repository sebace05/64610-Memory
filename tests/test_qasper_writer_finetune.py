"""Writer corrections must be grounded in the actual bounded writer input."""

import pytest

from game_memory import evaluation_io as io
from game_memory import qasper_writer_finetune as writer


def count(text):
    return len(text.split())


def test_reviewed_correction_requires_visible_fact():
    target = writer.reviewed_target("- prior fact", "- prior fact",
        "The dataset contains 8.7M utterances.", "prose", "8.7M utterances",
        "8.7M", "train", "train", count, 100)
    assert "8.7M utterances" in target
    with pytest.raises(io.AuditError, match="unsupported"):
        writer.reviewed_target("- prior fact", "- prior fact", "New unrelated chunk",
            "prose", "8.7M utterances", "8.7M", "train", "train", count, 100)
    with pytest.raises(io.AuditError, match="unsupported"):
        writer.reviewed_target("- prior fact", "8.7M", "utterances",
            "prose", "8.7M utterances", "8.7M", "train", "train", count, 100)


def test_reviewed_correction_rejects_redundancy_and_overlength():
    with pytest.raises(io.AuditError, match="redundant"):
        writer.reviewed_target("- 8.7M utterances", "", "8.7M utterances",
            "prose", "8.7M utterances", "8.7M", "train", "train", count, 100)
    with pytest.raises(io.AuditError, match="fit cap"):
        writer.reviewed_target("- prior fact", "", "8.7M utterances",
            "prose", "8.7M utterances", "8.7M", "train", "train", count, 2999)


def test_reviewed_json_target_is_a_valid_notebook():
    result = writer.reviewed_target('{"method":"M"}', "", "SPARQL query",
        "json", "SPARQL query", "SPARQL", "validation", "validation",
        count, 100)
    assert result == '{"method":"M","retained_source_fact":"SPARQL query"}'


def test_repeated_writer_input_cannot_have_conflicting_targets():
    row = dict(article_id="paper", format="json", chunk_index=0, target='{"fact":"A"}')
    writer.validate_targets([row, dict(row)])
    with pytest.raises(io.AuditError, match="conflicting"):
        writer.validate_targets([row, {**row, "target": '{"fact":"B"}'}])


def test_budget_training_keeps_only_notes_that_fit(tmp_path, monkeypatch):
    class Tokenizer:
        def encode(self, text, add_special_tokens=False):
            return list(range(len(text.split())))

        def apply_chat_template(self, messages, **kwargs):
            return str(messages)

    monkeypatch.setattr(writer.runtime, "cached_tokenizer", lambda _: Tokenizer())
    base, cache = tmp_path/"base", tmp_path/"cache"
    base.mkdir(); cache.mkdir()
    io.save(cache/"tokenizer.json", {})
    rows = [dict(article_id="paper", format=fmt, chunk_index=i,
                 previous="{}" if fmt == "json" else "", chunk="source",
                 target=target, correction_fact=None)
            for fmt, i, target in (("prose", 0, "- short fact"),
                                   ("json", 0, '{"fact":"short"}'),
                                   ("prose", 1, "- " + "word " * 600))]
    io.save(base/"train.json", rows)
    io.save(base/"validation.json", rows[:2])
    manifest = dict(version=writer.VERSION, notebook_budget=2048,
        tokenizer_sha256=io.sha(cache/"tokenizer.json"),
        train_sha256=io.sha(base/"train.json"),
        validation_sha256=io.sha(base/"validation.json"))
    manifest["manifest_sha256"] = io.digest(manifest)
    io.save(base/"manifest.json", manifest)
    result = writer.prepare_budget(base, tmp_path/"small", 512, cache)
    frozen, training, validation = writer._package(tmp_path/"small", cache)
    assert result["training_rows"] == len(training) == 2
    assert len(validation) == 2
    assert frozen["notebook_budget"] == 512
    assert frozen["parent_manifest_sha256"] == manifest["manifest_sha256"]
    assert "512" in writer._prompt(Tokenizer(),
        writer.paper.writer_for("prose", writer.checked.AUTO_PROMPT_VERSION),
        "", "source", 512)
