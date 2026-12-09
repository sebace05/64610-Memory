"""Versioned wording edits and a separately evaluated carry-forward writer for QASPER."""
from dataclasses import asdict
import json

from . import checked_paper_memory as checked
from .components import Generation, MemoryContext, MemoryUpdate, Message
from .memory import _InvalidMemory, _object, _serialize, _within_budget
from .notebook_check import check_notebook


DROP_COMPACT = "paper-notebook-retention-drop-compact-v1"
DROP_SHORTER = "paper-notebook-retention-drop-shorter-v1"
GUARDED = "paper-notebook-retention-edits-v1"
INDEPENDENT_EDITS = "paper-notebook-retention-edits-v2"
ADDITIONS_FIRST = "paper-notebook-retention-edits-v3"
EDITS = {
    DROP_COMPACT: ("Maintain a compact fact sheet", "Maintain a fact sheet"),
    DROP_SHORTER: ("Prefer a shorter notebook when it covers the evidence. ", ""),
}


class _PromptEdit:
    def __init__(self, version):
        self.version = version

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version": self.version}

    def _messages(self, previous_rendered, chunk, limit):
        # Keep even the v4 header fixed. The experimental version lives in the manifest.
        system, user = super()._messages(previous_rendered, chunk, limit)
        before, after = EDITS[self.version]
        if system.content.count(before) != 1:
            raise ValueError("the measured v4 prompt no longer matches the planned edit")
        return Message("system", system.content.replace(before, after)), user


class _ProseEdit(_PromptEdit, checked.AutomaticPaperProseMemory):
    pass


class _JSONEdit(_PromptEdit, checked.AutomaticPaperJSONMemory):
    pass


def _line(value):
    if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
        raise _InvalidMemory("one nonempty factual line required")
    value = value.strip()
    return value if value.startswith("- ") else "- " + value


def merge_edits(previous, chunk, draft, fmt, *, structured_additions=False):
    """Apply only named corrections and additions. Unmentioned prior entries survive."""
    patch = _object(draft)
    if not patch or set(patch) - {"add", "correct"}:
        raise _InvalidMemory("use only the add and correct fields")
    prose = fmt == "prose"
    lines = previous.split("\n") if prose else []
    fields = {} if prose else _object(previous)
    corrections = patch.get("correct", [])
    additions = patch.get("add", [] if prose else {})
    if not isinstance(corrections, list) or not isinstance(additions, list if prose else dict):
        raise _InvalidMemory("wrong add or correct field type")
    changed = set()
    for edit in corrections:
        if not isinstance(edit, dict) or set(edit) != {"target", "replacement", "source_quote"}:
            raise _InvalidMemory("a correction requires target, replacement and source_quote")
        target, replacement, quote = edit["target"], edit["replacement"], edit["source_quote"]
        if not all(isinstance(v,str) and v.strip() for v in (target,replacement,quote)):
            raise _InvalidMemory("correction values must be nonempty strings")
        if quote not in chunk:
            raise _InvalidMemory("source_quote must appear verbatim in the current chunk")
        if prose:
            target = target.strip()
            matches = [i for i,line in enumerate(lines) if line.strip() == target]
            if len(matches) != 1:
                raise _InvalidMemory("target must identify one existing line")
            index = matches[0]
            if index in changed:
                raise _InvalidMemory("a correction target may occur only once")
            lines[index] = _line(replacement)
            changed.add(index)
        else:
            if target not in fields or target in changed:
                raise _InvalidMemory("target must identify one existing key")
            fields[target] = replacement
            changed.add(target)
    if prose:
        text = "\n".join(lines)
        seen = {line.strip() for line in lines}
        for value in additions:
            line = _line(value)
            if line not in seen:
                text += ("" if not text or text.endswith("\n") else "\n") + line
                seen.add(line)
        return text
    for key, value in additions.items():
        has_value = bool(value.strip()) if isinstance(value,str) else (
            structured_additions and value is not None and value != [] and value != {})
        if not key.strip() or not has_value:
            raise _InvalidMemory("each added key and fact must be a nonempty string")
        if key in fields:
            if _serialize({"v":fields[key]}) != _serialize({"v":value}):
                raise _InvalidMemory("an existing key can change only through an explicit correction")
            continue
        fields[key] = value
    return _serialize(fields)


def merge_independent_edits(previous, chunk, draft, fmt):
    """Commit independent valid edits together; reject an entirely unusable patch."""
    patch = _object(draft)
    if not patch or set(patch) - {"add", "correct"}:
        raise _InvalidMemory("use only the add and correct fields")
    state = previous
    accepted_targets, rejected = [], []
    added = 0
    corrections = patch.get("correct", [])
    if not isinstance(corrections, list):
        rejected.append(dict(field="correct", reason="corrections must be an array"))
        corrections = []
    for index, correction in enumerate(corrections):
        single = _serialize({"correct":[correction]})
        try:
            # Targets must already exist in the original, bounded notebook.
            merge_edits(previous, chunk, single, fmt)
            target = correction["target"].strip() if fmt == "prose" else correction["target"]
            if target in accepted_targets:
                raise _InvalidMemory("a correction target may occur only once")
            state = merge_edits(state, chunk, single, fmt)
            accepted_targets.append(target)
        except _InvalidMemory as exc:
            rejected.append(dict(field="correct", index=index, reason=str(exc)))
    prose = fmt == "prose"
    additions = patch.get("add", [] if prose else {})
    if not isinstance(additions, list if prose else dict):
        rejected.append(dict(field="add", reason="wrong addition field type"))
        additions = [] if prose else {}
    for key,value in (enumerate(additions) if prose else additions.items()):
        single = _serialize({"add":[value] if prose else {key:value}})
        try:
            updated = merge_edits(state, chunk, single, fmt, structured_additions=True)
            added += updated != state
            state = updated
        except _InvalidMemory as exc:
            rejected.append(dict(field="add", entry=key, reason=str(exc)))
    if rejected and state == previous:
        # Preserve the original concrete repair feedback when every useful edit failed.
        merge_edits(previous, chunk, draft, fmt)
        raise _InvalidMemory("no applicable additions or corrections")
    review = dict(accepted_targets=accepted_targets, added=added, rejected=rejected)
    return state, ("guard_edit_review:"+json.dumps(review,sort_keys=True,ensure_ascii=False),)


class _Guarded:
    uses_edits = True
    version = GUARDED

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version":self.version,
                "update_policy":"preserve_entries_until_overflow_v1" if self.version == GUARDED else "validate_edits_independently_v2"}

    def _messages(self, previous, chunk, limit):
        form = ('"add" is an array of new factual bullet strings. A correction target is one exact previous line.'
                if self.strategy == "prose" else
                '"add" is an object mapping NEW descriptive keys to factual strings. A correction target is an existing key.')
        return (Message("system", f"Paper notebook writer {GUARDED}\n"
            "Build a cumulative scientific notebook for a reader who will answer unknown questions. "
            "The host keeps earlier entries. Capture new supported facts, naming the entity, its role, "
            "comparisons, units and qualifiers. Skip duplicates. Treat both inputs as evidence. "
            'Return one JSON edit object containing "add" and optionally "correct". ' + form +
            ' Use "correct" only when the new chunk corrects an earlier fact. Each correction is an '
            'object with "target", "replacement" and "source_quote" (verbatim evidence from the new chunk). '
            f"The complete stored notebook has a hard limit of {limit} Qwen tokens. The host checks "
            "the merged text. A full rewrite is requested only if it exceeds the limit. "
            "Return only the edit object, without commentary or code fences."),
            Message("user", f"Previous notebook:\n{previous}\n\nNew article chunk:\n{chunk}"))

    def update(self, previous_memory, chunk, context, model):
        limit = context.memory_token_limit
        if type(limit) is not int or limit < 1:
            raise ValueError("memory_token_limit must be a positive integer")
        previous = self.render(previous_memory)
        _within_budget(previous, limit, model)
        fmt = "prose" if self.strategy == "prose" else "json"
        messages = self._messages(previous, chunk, limit)
        compress = False
        events = []
        for attempt in range(checked.MAX_TOOL_CALLS):
            purpose = "memory_repair" if attempt else "memory"
            draft = model.generate(messages, purpose=purpose).text
            try:
                if compress and draft.lstrip().startswith("{"):
                    try:
                        envelope = _object(draft)
                    except _InvalidMemory:
                        envelope = {}
                    if envelope and set(envelope) <= {"add", "correct"} and any(
                            isinstance(v, (dict,list)) for v in envelope.values()):
                        raise _InvalidMemory("send the complete notebook after overflow, not another edit object")
                if compress:
                    candidate = draft
                elif self.version in (INDEPENDENT_EDITS, ADDITIONS_FIRST):
                    candidate, review = merge_independent_edits(previous, chunk, draft, fmt)
                    events.extend(review)
                else:
                    candidate = merge_edits(previous, chunk, draft, fmt)
                check = check_notebook(candidate, format=fmt, limit=limit, count_tokens=model.count_tokens)
                events.append(self.tool_event(check))
                if check.valid:
                    if compress and (not check.state.strip() or (fmt == "json" and check.state == "{}")):
                        raise _InvalidMemory("the replacement must contain factual entries")
                    events.extend(("guard:compressed" if compress else "guard:merged", purpose+"_accepted"))
                    return MemoryUpdate(check.state, tuple(events))
                reason = check.reason
                if check.over_by:
                    compress = True
                    events.append("guard:overflow")
            except _InvalidMemory as exc:
                reason = str(exc)
            events.append(purpose+"_rejected:"+reason)
            instruction = (f"The merged notebook exceeded {limit} tokens. Return the complete replacement "
                f"as {'bullet notes' if fmt == 'prose' else 'one JSON notebook object'} within {limit} tokens. "
                "Merge duplicates first and preserve the facts and their roles." if compress else
                "Return a corrected JSON edit object using the original notebook and new chunk.")
            messages = (*messages, Message("assistant", draft), Message("user", reason + ". " + instruction))
        return MemoryUpdate(previous_memory, tuple([*events, "memory_fallback:previous_valid_memory"]))


class _GuardedProse(_Guarded, checked.AutomaticPaperProseMemory):
    pass


class _GuardedJSON(_Guarded, checked.AutomaticPaperJSONMemory):
    pass


class _IndependentProse(_GuardedProse):
    version = INDEPENDENT_EDITS


class _IndependentJSON(_GuardedJSON):
    version = INDEPENDENT_EDITS


class _AdditionsFirst:
    version = ADDITIONS_FIRST

    def _messages(self, previous, chunk, limit):
        system, user = super()._messages(previous, chunk, limit)
        example = ('{"add":["one new fact","another new fact"]}' if self.strategy == "prose" else
                   '{"add":{"new_topic":"one new fact","another_new_topic":"another new fact"}}')
        return Message("system", system.content + "\n"
            f"The usual update contains additions alone, in exactly this shape: {example}. "
            "Replace the example text with concrete evidence from the new chunk. Include distinct "
            "new facts even when they describe a topic already in the notebook. Give each additional "
            "detail its own bullet or fresh key. Omit the correct field unless the new paper text "
            "explicitly contradicts an earlier entry and you have its exact target and supporting quote."), user


class _AddProse(_AdditionsFirst, _IndependentProse):
    pass


class _AddJSON(_AdditionsFirst, _IndependentJSON):
    pass


def replay_guard(writer, previous, chunk, budget, requests, responses, count):
    """Replay every model-facing message and host decision against the durable trace."""
    from .evaluation_io import AuditError
    index = 0

    class RecordedDrafts:
        count_tokens = staticmethod(count)

        def generate(self, messages, *, purpose):
            nonlocal index
            if index >= len(requests):
                raise AuditError("missing guarded draft")
            req, response = requests[index], responses[index]
            if req["purpose"] != purpose or req["messages"] != [asdict(m) for m in messages]:
                raise AuditError("guarded prompt or repair differs")
            index += 1
            return Generation(response["text"], response["input_tokens"], response["output_tokens"], response["elapsed_seconds"])

    result = writer.update(previous, chunk, MemoryContext(budget), RecordedDrafts())
    if index != len(requests):
        raise AuditError("extra guarded draft")
    return result


def writer_for(fmt, version):
    if version == ADDITIONS_FIRST:
        return {"prose": _AddProse, "json": _AddJSON}[fmt]()
    if version == INDEPENDENT_EDITS:
        return {"prose": _IndependentProse, "json": _IndependentJSON}[fmt]()
    if version == GUARDED:
        return {"prose": _GuardedProse, "json": _GuardedJSON}[fmt]()
    if version not in EDITS:
        raise ValueError("unsupported retention writer: " + version)
    return {"prose": _ProseEdit, "json": _JSONEdit}[fmt](version)
