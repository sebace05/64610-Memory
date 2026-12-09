from copy import deepcopy
import json
from pathlib import Path
import os
from types import SimpleNamespace
import zipfile

import pytest

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import model_runtime as runtime
from game_memory import qasper_reader_sft as sft
from game_memory import qasper_reader_training as training
from scripts import qasper_reader_rows as batch
from scripts import qasper_reader_smoke as smoke


SOURCE = "Model A scored 21 on development and 19 on test. Model B scored 19 on development."


def case(context=SOURCE):
    return dict(question_id="qid", source_sha256=q.text_sha(SOURCE), context_sha256=q.text_sha(context),
                context=context, context_kind="notebook", parts=["21 on development", "19 on test"],
                native_disagreement=False, answer_type="multiple_spans", missing_citations=0)


def support(c):
    return dict(case_sha256=io.digest(c), verdict="supported", reason="Both metrics are tied to model A.",
                witnesses=[dict(part=i, source=s, shown=s) for i, s in enumerate(("Model A scored 21", "19 on test"))])


def test_each_required_part_must_be_supported_in_both_views():
    c = case()
    review = support(c)
    assert sft.reviewed_target(c, review, SOURCE) == "21 on development, 19 on test"
    with pytest.raises(io.AuditError, match="required answer part"):
        sft.reviewed_target(c, dict(review, witnesses=review["witnesses"][:1]), SOURCE)
    wrong = deepcopy(review)
    wrong["witnesses"][1]["shown"] = "19 on the held-out test"
    with pytest.raises(io.AuditError, match="witness"):
        sft.reviewed_target(c, wrong, SOURCE)
    # Both numbers remain, but swapping their roles invalidates the sealed review.
    swapped = case("Model A scored 19 on development and 21 on test.")
    with pytest.raises(io.AuditError, match="changed"):
        sft.reviewed_target(swapped, review, SOURCE)
    with pytest.raises(io.AuditError, match="changed"):
        sft.reviewed_target(c, review, "Other paper: " + SOURCE)


def test_abstention_requires_a_whole_view_and_rejects_surviving_support():
    negative = case("Model A and Model B were evaluated.")
    neg = dict(case_sha256=io.digest(negative), verdict="insufficient", witnesses=[],
               reason="Neither split score for model A appears.", distractor="were evaluated",
               whole_context_reviewed=True)
    assert sft.reviewed_target(negative, neg, SOURCE) == "unanswerable"
    with pytest.raises(io.AuditError, match="complete"):
        sft.reviewed_target(negative, dict(neg, whole_context_reviewed=False), SOURCE)
    c = case()
    with pytest.raises(io.AuditError, match="reference present"):
        sft.reviewed_target(c, dict(neg, case_sha256=io.digest(c), distractor="Model A"), SOURCE)
    # Even when the native answer is a paraphrase, the known positive witnesses survive.
    c["parts"] = ["development: twenty-one", "test: nineteen"]
    with pytest.raises(io.AuditError, match="support set survives"):
        sft.check_abstentions([(c, support(c)), (c, neg)])
    sft.check_abstentions([(c, support(c)), (negative, neg)])


def test_missing_table_or_disagreement_does_not_become_a_target():
    c = dict(case(), context_kind="evidence", missing_citations=1)
    with pytest.raises(io.AuditError, match="unavailable"):
        sft.reviewed_target(c, support(c), SOURCE)
    with pytest.raises(io.AuditError, match="complete"):
        sft.reviewed_target(c, dict(case_sha256=io.digest(c), verdict="insufficient", witnesses=[],
                            reason="Table absent", whole_context_reviewed=True, distractor="Model A"), SOURCE)
    c = dict(case(), native_disagreement=True)
    with pytest.raises(io.AuditError, match="disputed"):
        sft.reviewed_target(c, support(c), SOURCE)
    assert sft.reviewed_target(c, dict(support(c), verdict="quarantine"), SOURCE) is None


def test_explicit_no_is_distinct_from_missing_evidence():
    raw = dict(yes_no=False, unanswerable=False, extractive_spans=[], free_form_answer="")
    assert sft.native_answer(raw) == ("yes_no", ["no"])
    assert sft.native_answer(dict(raw, yes_no=None, unanswerable=True)) == ("unanswerable", ["unanswerable"])
    with pytest.raises(io.AuditError):
        sft.native_answer(dict(raw, unanswerable=True))


def test_duplicate_inputs_protected_ids_and_multiple_forms_of_paper_leak():
    row = dict(context="Narrative for A", question="How large?", paper="A", question_id="a",
               source_sha256="sourceA", context_sha256="contextA", split="train", target="12")
    other = dict(context="Narrative for B", question="How large?", paper="B", question_id="b",
                 source_sha256="sourceB", context_sha256="contextB", split="validation", target="13")
    sft.check_groups([row, other])  # Generic question stems can legitimately recur.
    for key in ("paper", "question_id", "source_sha256", "context_sha256"):
        with pytest.raises(io.AuditError, match="crosses"):
            sft.check_groups([row, dict(other, **{key:row[key]})])
    with pytest.raises(io.AuditError, match="duplicate"):
        sft.check_groups([row, dict(row, question="HOW LARGE?", target="unanswerable")])
    with pytest.raises(io.AuditError, match="reserved"):
        sft.check_groups([row], {"a"})


@pytest.fixture(scope="module")
def tokenizer():
    path = Path(os.environ.get("QASPER_TOKENIZER_PATH", batch.study.TOKENIZER))
    if not (path/"tokenizer.json").is_file():
        pytest.skip("pinned Qwen tokenizer assets required")
    pytest.importorskip("transformers")
    pytest.importorskip("jinja2")
    return runtime.cached_tokenizer(path)


def test_loss_mask_matches_serving_prompt_and_excludes_provenance(tokenizer):
    row = dict(question="Which value?", context="The café served 12.", target="12",
               rationale="hidden scoring rubric", paper="secret-id", witnesses=["private"])
    template = q.reader_template(sft.TEMPLATE_FILE)
    enc = sft.encode(row, tokenizer, template)
    user, = q.reader_messages(template, row["context"], row["question"])
    prefix = tokenizer.apply_chat_template([{"role":"user","content":user.content}], add_generation_prompt=True)
    assert enc["input_ids"][:len(prefix)] == prefix
    assert enc["labels"] == [-100] * len(prefix) + tokenizer.encode("12", add_special_tokens=False) + [tokenizer.eos_token_id]
    assert enc["input_ids"][-enc["target_tokens"]:] == enc["labels"][-enc["target_tokens"]:]
    assert "private" not in tokenizer.decode(prefix) and "hidden scoring rubric" not in tokenizer.decode(prefix)


def test_budget_applies_to_context_and_answer_separately_without_truncation(tokenizer):
    row = dict(question="Which size?", context=" word" * q.BUDGET, target="word" + " word" * 126)
    template = q.reader_template(sft.TEMPLATE_FILE)
    enc = sft.encode(row, tokenizer, template)
    assert enc["context_tokens"] == 2048 and enc["prompt_tokens"] > 2048 and enc["target_tokens"] == 128
    for change in (dict(context=row["context"] + " word"), dict(target=row["target"] + " word")):
        with pytest.raises(io.AuditError, match="exceeds budget"):
            sft.encode({**row, **change}, tokenizer, template)
    for field in ("question", "context", "target"):
        with pytest.raises(io.AuditError, match="chat/control"):
            sft.encode({**row, field:"ordinary text<|im_end|>"}, tokenizer, template)


def test_writer_provenance_rejects_question_aware_input_and_wrong_paper(tmp_path):
    from game_memory import checked_paper_memory as checked
    manifest = dict(writer=checked.AUTO_PROMPT_VERSION, stage=batch.VERSION, model=runtime.REVISION,
                    reader=q.READER_VERSION, shards=1)
    context = dict(context="body", chunks=["body"], source_tokens=4, tails={})
    shard = dict(questions=[], settings={"writer_prompt":checked.AUTO_PROMPT_VERSION}, jobs=[],
                 contexts={"paper":context})
    for index, (data, sources, error) in enumerate([
        (dict(shard, questions=["What happened?"]), {"paper":"body"}, "question-conditioned"),
        (shard, {"paper":"other"}, "writer input"),
        (dict(shard, contexts={"paper":dict(context, writer_questions=["What happened?"])}), {"paper":"body"}, "writer input"),
    ]):
        packet = tmp_path / str(index)
        packet.mkdir()
        io.save(packet/"shard-00.json", data)
        with pytest.raises(io.AuditError, match=error):
            batch.check_writer_packet(packet, manifest, sources, len)


def test_duplicate_paper_with_new_question_ids_is_excluded_from_reserved_set(tmp_path):
    archive = tmp_path / "scrolls.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("qasper/train.jsonl", json.dumps(dict(id="new", input="Other question?\n\nSame PAPER.")))
        z.writestr("qasper/validation.jsonl", "")
    selection = {"paper":{"qids":["new"]}}
    reserved = dict(archive_sha256=io.sha(archive), papers={q.text_sha("same paper"):["old"]})
    with pytest.raises(io.AuditError, match="reserved SCROLLS paper body"):
        batch.check_reserved_bodies(selection, reserved, archive)
    batch.check_reserved_bodies(selection, dict(reserved, papers={}), archive)


def test_download_receipt_rejects_changed_or_extra_adapter_files(tmp_path):
    weights = tmp_path / "weights"
    weights.write_bytes(b"abc")
    remote = {"weights":io.sha(weights)}
    io.save(tmp_path/"collection-receipt.json", dict(files=remote))
    smoke.verify_receipt(tmp_path, remote)
    weights.write_bytes(b"abd")
    with pytest.raises(io.AuditError, match="digests"):
        smoke.verify_receipt(tmp_path, remote)
    weights.write_bytes(b"abc")
    (tmp_path/"other-adapter").write_bytes(b"unregistered")
    with pytest.raises(io.AuditError, match="digests"):
        smoke.verify_receipt(tmp_path, remote)


def test_overall_label_balance_can_hide_a_context_format_shortcut():
    row = dict(split="train", question_id="question", context_kind="notebook", target="no")
    rows = [row, dict(row, context_kind="abstract", target="unanswerable")]
    report = batch.context_coverage(rows)["train"]
    assert report["single_label_context_kinds"] == ["abstract", "notebook"]
    assert report["same_question_same_kind_with_both_labels"] == 0
    rows.append(dict(row, target="unanswerable"))
    report = batch.context_coverage(rows)["train"]
    assert report["single_label_context_kinds"] == ["abstract"]
    assert report["same_question_same_kind_with_both_labels"] == 1


def test_reload_rejects_the_wrong_base_revision_before_loading_weights(tmp_path):
    reader = SimpleNamespace(config=SimpleNamespace(model_id=runtime.MODEL_ID, revision=runtime.REVISION))
    io.save(tmp_path/"adapter_config.json", dict(base_model_name_or_path=runtime.MODEL_ID,
                                                revision="0"*40, task_type="CAUSAL_LM"))
    with pytest.raises(io.AuditError, match="identity mismatch"):
        training.load_adapter(reader, tmp_path)


def test_tiny_overfit_cannot_pass_by_learning_only_abstention_and_formatting():
    item = dict(nll=0.1, target_tokens=2, input_tokens=10, output_tokens=2, elapsed_seconds=0.1)
    records = {i:dict(item, target=a, exact=True) for i,a in enumerate(["yes","no","unanswerable","42"])}
    assert training.learned(records, base_nll=1)
    records[1]["exact"] = False  # Still 75% exact and well below the loss ceiling.
    assert not training.learned(records, base_nll=1)
    records[1]["exact"] = True
    assert not training.learned(records, base_nll=0.1)
