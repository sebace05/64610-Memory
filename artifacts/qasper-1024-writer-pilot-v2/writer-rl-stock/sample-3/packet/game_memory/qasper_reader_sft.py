"""Context-grounded reader targets and completion-only causal-LM encoding."""
from dataclasses import asdict
from pathlib import Path

from . import evaluation_io as io
from . import longbench_qasper as q
from .qasper_pilot_sample import normalized


ABSTAIN = "unanswerable"
TEMPLATE_FILE = Path("data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json")
TOKENIZER_HASHES = {
    "tokenizer.json": "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4",
    "tokenizer_config.json": "a62ff0a2472a0fa1b8eaabcb57c59b58afa42a22831dc141400b6e0cf2b65ce3",
}


def native_answer(answer):
    spans = [s.strip() for s in answer["extractive_spans"]]
    free = answer["free_form_answer"].strip()
    binary = answer["yes_no"]
    if (type(answer["unanswerable"]) is not bool or binary is not None and type(binary) is not bool
            or sum([answer["unanswerable"], binary is not None, bool(free), bool(spans)]) != 1
            or any(not s for s in spans)):
        raise io.AuditError("ambiguous or empty native answer")
    if answer["unanswerable"]:
        return "unanswerable", [ABSTAIN]
    if binary is not None:
        return "yes_no", ["yes" if binary else "no"]
    if free:
        return "free_form", [free]
    return ("single_span" if len(spans) == 1 else "multiple_spans"), spans


def reviewed_target(case, review, source):
    """Verify a sealed semantic decision against the exact source, annotation and reader view."""
    if (review["case_sha256"] != io.digest(case) or q.text_sha(source) != case["source_sha256"]
            or q.text_sha(case["context"]) != case["context_sha256"]):
        raise io.AuditError("reviewed case changed")
    verdict = review["verdict"]
    if not review["reason"].strip() or verdict not in {"supported", "insufficient", "quarantine"}:
        raise io.AuditError("undocumented review")
    if verdict == "quarantine":
        return None
    context = case["context"]
    if not context.strip() or case["native_disagreement"]:
        raise io.AuditError("empty context or disputed native target needs adjudication")
    witnesses = review["witnesses"]
    if verdict == "insufficient":
        if (review.get("whole_context_reviewed") is not True or witnesses
                or not review.get("distractor") or review["distractor"] not in context
                or case["context_kind"] == "evidence" and case["missing_citations"]):
            raise io.AuditError("abstention requires review of the complete, available context")
        if case["answer_type"] in {"free_form", "single_span", "multiple_spans"} and all(
                " " + normalized(p) + " " in " " + normalized(context) + " " for p in case["parts"]):
            raise io.AuditError("reference present in proposed insufficient context; adjudicate")
        return ABSTAIN
    if case["answer_type"] == "unanswerable" or case["context_kind"] == "evidence" and case["missing_citations"]:
        raise io.AuditError("unavailable native evidence cannot establish a positive")
    if {w["part"] for w in witnesses} != set(range(len(case["parts"]))):
        raise io.AuditError("missing evidence for a required answer part")
    for w in witnesses:
        if (type(w["part"]) is not int or not w["source"].strip() or not w["shown"].strip()
                or w["source"] not in source or w["shown"] not in context):
            raise io.AuditError("witness does not occur in the claimed source and reader view")
    return ", ".join(case["parts"])


def check_groups(rows, reserved_qids=()):
    """Reject duplicate model inputs and paper, question-ID or text leakage between folds."""
    owners = {}
    seen = set()
    for row in rows:
        if row["split"] not in {"train", "validation"} or row["question_id"] in reserved_qids:
            raise io.AuditError("ineligible fold or reserved question")
        key = (normalized(row["context"]), normalized(row["question"]))
        if key in seen:
            raise io.AuditError("duplicate reader input, including conflicting targets")
        seen.add(key)
        for group in ("paper", "question_id", "source_sha256", "context_sha256"):
            owner = owners.setdefault((group, row[group]), row["split"])
            if owner != row["split"]:
                raise io.AuditError(f"{group} crosses splits")


def check_abstentions(pairs):
    """A previously verified whole set of supporting quotes invalidates a negative on that input."""
    support = {}
    for case, review in pairs:
        if review["verdict"] == "supported":
            for field in ("source", "shown"):
                support.setdefault(case["question_id"], []).append([w[field] for w in review["witnesses"]])
    for case, review in pairs:
        if review["verdict"] == "insufficient" and any(
                all(quote in case["context"] for quote in group) for group in support.get(case["question_id"], [])):
            raise io.AuditError("a reviewed support set survives in an abstention row")


def encode(row, tokenizer, template):
    """Exactly the serving prefix; supervise the assistant answer and a single turn terminator."""
    question, context, target = (row[k] for k in ("question", "context", "target"))
    if any(not isinstance(x, str) or not x.strip() for x in (question, context, target)):
        raise io.AuditError("blank reader field")
    if any(t in value for t in tokenizer.get_added_vocab() for value in (question, context, target)):
        raise io.AuditError("embedded chat/control token")
    messages = [asdict(m) for m in q.reader_messages(template, context, question)]
    prefix_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    prefix = tokenizer.encode(prefix_text, add_special_tokens=False)
    full = tokenizer.apply_chat_template([*messages, {"role": "assistant", "content": target}],
                                          tokenize=True, add_generation_prompt=False)
    answer = tokenizer.encode(target, add_special_tokens=False)
    end = tokenizer.eos_token_id
    sequence = prefix + answer + [end]
    if (tokenizer.eos_token != "<|im_end|>" or not answer or end in answer
            or list(full) != sequence + tokenizer.encode("\n", add_special_tokens=False)
            or tokenizer.decode(answer, clean_up_tokenization_spaces=False) != target):
        raise io.AuditError("serving prefix or assistant token boundary differs from the chat template")
    context_tokens = len(tokenizer.encode(context, add_special_tokens=False))
    if context_tokens > q.BUDGET or len(answer) + 1 > q.READER_CAP or len(prefix) + q.READER_CAP > q.CONTEXT:
        raise io.AuditError("reader example exceeds budget; truncation is forbidden")
    return dict(input_ids=sequence, labels=[-100] * len(prefix) + answer + [end],
                prompt_tokens=len(prefix), context_tokens=context_tokens, target_tokens=len(answer) + 1)
