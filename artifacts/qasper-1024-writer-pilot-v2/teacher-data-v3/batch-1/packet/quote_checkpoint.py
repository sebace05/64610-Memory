"""Quote-cited teacher compiler: the teacher copies text and the CPU derives offsets.

Replaces the offset checkpoint's step logic after its review failed: 50 of 62
stored citations split a word, and 86 of 87 number rejections cited the wrong
place in a chunk that did contain the number. offset_checkpoint.py stays
unchanged so its sealed run still replays; each sealed packet keeps its own copy
of this file, and offset_report replays from that copy.

v3, after the quote-v2 checkpoint: valid facts the teacher retained or added but
left out of "priority" are appended at lowest priority instead of dropped (that
rule deleted entity tracking's aim and data facts), and small number words
match their digits ("three" = "3").

v3.1, after reviewing all 87 stored v3-checkpoint claims (same prompt): a claim
citing a bare question is rejected (the teacher stated three rhetorical research
questions as findings), and a quote that misses only on first-letter case or a
trailing period where the source continues is matched to the exact source slice.
"""
from dataclasses import asdict
import json
import re

from game_memory import checked_paper_memory as checked, evaluation_io as io
from game_memory import paper_memory as paper, qasper_writer_finetune as fit
from game_memory.components import Message
from game_memory.memory import _InvalidMemory, _object
from game_memory.notebook_check import check_notebook
from offset_checkpoint import FILLER, FORMATS, FULL, HARD, SOFT, training_tokens, validate_quantities

# Alphabetical order equals reading order, so the runtime's sorted JSON
# serializer (memory._serialize) and the prose renderer keep the same order.
SECTIONS = ("aim", "data", "method", "results")
assert SECTIONS == tuple(sorted(SECTIONS))
FLOOR = ("aim", "data")
FLOOR_TOKENS = 80
NUMBER_WORDS = dict(zip(("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                         "fourteen fifteen sixteen seventeen eighteen nineteen twenty").split(), map(str, range(21))))
SMALL_NUMBER = re.compile(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", re.I)
PROSE_HEADER = re.compile(r"\[([A-Z][a-z]+)\]")


def messages(prior, chunk, prompt):
    """Only accepted claims and the current chunk enter the teacher request."""
    facts = [dict(id=f["id"], claim=f["claim"]) for f in prior]
    return [asdict(Message("system", prompt)),
            asdict(Message("user", json.dumps(dict(previous_facts=facts, current_chunk=chunk),
                                              ensure_ascii=False)))]


def locate(quote, chunk):
    """Exact span of a copied quote, tolerating whitespace; then first-letter case and a trailing stop."""
    words = quote.split()
    if not words:
        raise io.AuditError("quote_not_found")
    hits = [m.span() for m in re.finditer(r"\s+".join(map(re.escape, words)), chunk)]
    if not hits:
        last = words[-1].rstrip(".,;:") or words[-1]
        relaxed = [*words[:-1], last] if len(words) > 1 else [last]
        first = relaxed[0]
        head = f"[{first[0].lower()}{first[0].upper()}]{re.escape(first[1:])}" if first[0].isalpha() else re.escape(first)
        hits = [m.span() for m in re.finditer(r"\s+".join([head, *map(re.escape, relaxed[1:])]), chunk)]
    if not hits:
        raise io.AuditError("quote_not_found")
    if len(hits) > 1:
        raise io.AuditError("quote_ambiguous")
    return hits[0]


def splits_word(chunk, a, b):
    return ((a > 0 and chunk[a-1].isalnum() and chunk[a].isalnum()) or
            (b < len(chunk) and chunk[b-1].isalnum() and chunk[b].isalnum()))


def validate_new(entry, chunk, step, index):
    if not isinstance(entry, dict) or set(entry) != {"claim", "section", "quote"}:
        raise io.AuditError("invalid_claim_fields")
    claim, section, quote = (entry[k] for k in ("claim", "section", "quote"))
    if not isinstance(claim, str) or not claim.strip() or claim.strip() != claim or len(claim.splitlines()) != 1:
        raise io.AuditError("invalid_claim_text")
    if section not in SECTIONS:
        raise io.AuditError("invalid_section")
    if not isinstance(quote, str) or sum(c.isalpha() for c in quote) < 3:
        raise io.AuditError("empty_or_nontext_quote")
    a, b = locate(quote, chunk)
    if splits_word(chunk, a, b):
        raise io.AuditError("quote_splits_word")
    if (FILLER.search(claim) and not re.search(r"\d", FILLER.split(claim)[0])) or sum(c.isalpha() for c in claim) < 5:
        raise io.AuditError("pointer_or_notation_only_claim")
    source = chunk[a:b]
    if source.endswith("?"):
        raise io.AuditError("quote_is_a_question")
    digits = lambda text: SMALL_NUMBER.sub(lambda m: NUMBER_WORDS[m[1].lower()], text)
    validate_quantities(digits(claim), digits(source))
    return dict(id=f"c{step}:{a}:{b}:{index}", claim=claim, section=section,
                span=dict(chunk_index=step, start=a, end=b), quote=source)


def validate(raw, prior, chunk, step):
    """Return ranked valid facts, rejections, restated keeps, unranked appends, and proposal count."""
    rejections, remapped, appended = [], [], []
    known = {f["id"]: f for f in prior}
    by_claim = {f["claim"].casefold(): f for f in prior}
    try:
        output = _object(raw)
    except _InvalidMemory as error:
        return [], [dict(entry="response", reason=str(error))], [], [], 0
    if set(output) != {"retained", "new", "priority"} or not all(isinstance(v, list) for v in output.values()):
        return [], [dict(entry="response", reason="invalid_output_schema")], [], [], 0
    found = {}
    for tag in output["retained"]:
        if not isinstance(tag, str) or tag not in known or tag in found:
            rejections.append(dict(entry="retained", value=tag, reason="unknown_or_duplicate_retained_id"))
        else:
            found[tag] = known[tag]
    for i, value in enumerate(output["new"]):
        tag = f"new:{i}"
        claim = value.get("claim") if isinstance(value, dict) else None
        if isinstance(claim, str) and claim.casefold() in by_claim:
            # Restating an old fact is a keep; it never re-cites the old source.
            found[tag] = by_claim[claim.casefold()]
            remapped.append(dict(entry=tag, kept=found[tag]["id"]))
            continue
        try:
            found[tag] = validate_new(value, chunk, step, i)
        except io.AuditError as error:
            rejections.append(dict(entry=tag, value=value, reason=str(error)))
    order, seen, placed, claimed = [], set(), set(), set()
    for tag in output["priority"]:
        if not isinstance(tag, str) or tag in seen:
            rejections.append(dict(entry="priority", value=tag, reason="invalid_or_duplicate_priority_id"))
            continue
        seen.add(tag)
        if tag not in found:
            rejections.append(dict(entry="priority", value=tag, reason="priority_id_has_no_valid_fact"))
            continue
        fact = found[tag]
        if fact["id"] in placed:
            continue  # A restated keep listed next to its own ID.
        key = fact["claim"].casefold()
        if key in claimed:
            rejections.append(dict(entry=tag, value=fact, reason="duplicate_claim"))
            continue
        order.append(fact)
        placed.add(fact["id"])
        claimed.add(key)
    # Retained-then-new order. Listing a fact under "retained" or "new" states the
    # intent to keep it; only the packer may drop it, from the lowest priority.
    for tag, fact in found.items():
        if tag not in seen and fact["id"] not in placed and fact["claim"].casefold() not in claimed:
            order.append(fact)
            placed.add(fact["id"])
            claimed.add(fact["claim"].casefold())
            appended.append(dict(entry=tag, id=fact["id"]))
    return order, rejections, remapped, appended, len(output["retained"]) + len(output["new"])


def grouped(facts):
    values = {s: [f["claim"] for f in facts if f["section"] == s] for s in SECTIONS}
    return {s: v for s, v in values.items() if v}


def render(facts):
    fields = grouped(facts)
    prose = "\n".join(line for s, v in fields.items() for line in [f"[{s.title()}]", *(f"- {x}" for x in v)])
    # Same settings as memory._serialize, so the stored runtime state is identical.
    compact = json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return dict(prose=prose, json=compact)


def parse_prose(text):
    fields = {}
    for line in text.splitlines():
        if header := PROSE_HEADER.fullmatch(line):
            fields[header[1].lower()] = []
        elif line.startswith("- ") and fields:
            fields[next(reversed(fields))].append(line[2:])
        else:
            raise io.AuditError("prose_target_line_unparseable")
    return fields


def check_targets(facts, targets, count):
    """Both targets must be what the runtime stores and carry the same ordered facts."""
    for fmt in FORMATS:
        result = check_notebook(targets[fmt], format=fmt, limit=HARD, count_tokens=count)
        if not result.valid or result.state != targets[fmt]:
            raise io.AuditError(f"{fmt}_target_differs_from_runtime_notebook")
    expected = list(grouped(facts).items())
    if list(json.loads(targets["json"]).items()) != expected or list(parse_prose(targets["prose"]).items()) != expected:
        raise io.AuditError("rendering_changes_ordered_fact_list")


def floor_ids(facts, count):
    """The teacher's top short aim fact and top short data fact are never dropped."""
    protected = []
    for section in FLOOR:
        fact = next((f for f in facts if f["section"] == section and
                     all(count(t) <= FLOOR_TOKENS for t in render([f]).values())), None)
        if fact is not None:
            protected.append(fact["id"])
    return protected


def pack(ranked, count, sequence_tokens):
    """Drop the lowest-priority unprotected fact from both formats until both fit."""
    facts = list(ranked)
    protected = floor_ids(facts, count)
    dropped = []
    while facts:
        targets = render(facts)
        if max(count(t) for t in targets.values()) > SOFT:
            reason = "joint_960_token_target"
        elif max(sequence_tokens(fmt, targets[fmt]) for fmt in FORMATS) > FULL:
            reason = "full_sequence_4608_tokens"
        else:
            break
        victim = next((f for f in reversed(facts) if f["id"] not in protected), facts[-1])
        facts = [f for f in facts if f["id"] != victim["id"]]
        dropped.append(dict(fact=victim, reason=reason))
    return facts, render(facts), dropped, protected


def execute_step(previous, chunk, step, tok, prompt, generate, record_attempt):
    """One greedy teacher call. Keep independently valid facts; log every rejection."""
    request = messages(previous, chunk, prompt)
    raw, usage = generate(request)
    selected, rejections, remapped, appended, proposed = validate(raw, previous, chunk, step)
    event = dict(attempt=1, request=request, output=raw, usage=usage, rejections=rejections,
                 remapped=remapped, appended=appended, proposed=proposed)
    record_attempt(event)
    count = lambda s: len(tok.encode(s, add_special_tokens=False))
    fallback = not selected and bool(previous)
    prior = render(previous)
    prompt_tokens = {fmt: count(fit._prompt(tok, paper.writer_for(fmt, checked.AUTO_PROMPT_VERSION),
                                            prior[fmt], chunk, HARD)) for fmt in FORMATS}
    state, values, packed, protected = pack(previous if fallback else selected, count,
                                            lambda fmt, text: prompt_tokens[fmt] + count(text) + 1)
    check_targets(state, values, count)
    state_ids = {f["id"] for f in state}
    old_ids = {f["id"] for f in previous}
    packed_ids = {x["fact"]["id"] for x in packed}
    removals = [dict(fact=f, reason="omitted_by_teacher") for f in previous
                if f["id"] not in state_ids and f["id"] not in packed_ids]
    rows = [dict(format=fmt, previous=prior[fmt], chunk=chunk, target=values[fmt]) for fmt in FORMATS]
    for row in rows:
        row["full_sequence_tokens"] = len(training_tokens(tok, row)[0])
    return dict(index=step, attempts=[event], accepted=state, prior=previous, chunk=chunk, rows=rows,
                added=[f for f in state if f["id"] not in old_ids], dropped=packed + removals,
                protected_ids=protected, empty_target=not state, prior_fallback=fallback,
                trainable=bool(state) and not fallback, teacher_valid_claims=len(selected),
                stored_tokens={fmt: count(values[fmt]) for fmt in FORMATS})
