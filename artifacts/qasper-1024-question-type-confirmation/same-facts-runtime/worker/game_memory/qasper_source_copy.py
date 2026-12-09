"""Question-blind selection of verbatim source statements into a bounded prose notebook."""

import re

from . import checked_paper_memory as checked
from .components import MemoryUpdate, Message
from .memory import _within_budget


VERSION = "paper-notebook-source-copy-v1"


def statements(chunk):
    """Split the visible chunk into addressable source spans. The notebook stores those exact spans."""
    result = []
    for line in chunk.splitlines():
        line = line.strip()
        if not line or (line.startswith("[Paragraph ") and line.endswith("]")):
            continue
        # Keep abbreviations and decimals with their following text. No rewriting of a selected span.
        cuts = [
            m.end()
            for m in re.finditer(r'[.!?](?=\s+[A-Z“"])', line)
            if not re.search(r"(?:\b[A-Z]|\bet al|\bFig|\bEq|\bMr|\bDr|\be\.g|\bi\.e)\.$", line[: m.end()])
        ]
        start = 0
        for end in [*cuts, len(line)]:
            part = line[start:end].strip()
            if part:
                result.append(part)
            start = end
    return result


def candidates(previous, chunk):
    old = previous.splitlines()
    return list(dict.fromkeys([*old, *statements(chunk)])), len(old)


def copy_ranked(entries, previous_count, response, budget, count):
    """Prioritize requested spans, backfill surviving old spans and render in source order."""
    if not re.fullmatch(r"\s*[0-9]+(?:\s*[,\s]\s*[0-9]+)*\s*", response):
        if response.strip().casefold() == "none":
            ranks = []
        else:
            raise ValueError("Use only integer IDs separated by commas, or NONE.")
    else:
        ranks = [int(x) - 1 for x in re.findall(r"[0-9]+", response)]
    if any(index < 0 or index >= len(entries) for index in ranks):
        raise ValueError("An ID was outside the displayed list.")
    kept = []
    for index in dict.fromkeys([*ranks, *range(previous_count)]):
        trial = sorted([*kept, index])
        if count("\n".join(entries[i] for i in trial)) <= budget:
            kept = trial
    return "\n".join(entries[i] for i in kept)


class SourceCopyWriter(checked.AutomaticPaperProseMemory):
    uses_edits = True

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version": VERSION, "update_policy": VERSION}

    def _messages(self, previous, chunk, limit):
        entries, old = candidates(previous, chunk)
        rows = [f"{i + 1} [{'old' if i < old else 'new'}] {text}" for i, text in enumerate(entries)]
        return (
            Message(
                "system",
                f"Scientific paper notebook writer {VERSION}. Future questions are unknown. "
                "Select short source statements useful for answering factual questions about this paper. "
                "Keep the entity, its role, the measured value, units, comparison and qualifiers together. "
                "Include neighboring statements when needed to identify a referent. Cover methods, data, "
                "settings, definitions, results and limitations. Favor specific claims over repeated background. "
                "Rank useful old and new statements together from most to least important. The host copies "
                "your selected statements verbatim as space allows, then retains any other old statements "
                "that fit. Only the copied text persists, in original order. "
                f"The notebook holds {limit} tokens. Return only the integer IDs in priority order, "
                "separated by commas. Use NONE if no statement warrants selection.",
            ),
            Message("user", "Available source statements:\n" + "\n".join(rows)),
        )

    def update(self, previous_memory, chunk, context, model):
        budget = context.memory_token_limit
        previous = self.render(previous_memory)
        _within_budget(previous, budget, model)
        entries, old = candidates(previous, chunk)
        messages = self._messages(previous, chunk, budget)
        events = []
        for attempt in range(checked.MAX_TOOL_CALLS):
            purpose = "memory_repair" if attempt else "memory"
            draft = model.generate(messages, purpose=purpose).text
            try:
                note = copy_ranked(entries, old, draft, budget, model.count_tokens)
            except ValueError as error:
                events.append(purpose + "_rejected:" + str(error))
                messages = (*messages, Message("assistant", draft), Message("user", str(error)))
                continue
            events.append(purpose + "_accepted")
            return MemoryUpdate(note, tuple(events))
        return MemoryUpdate(previous_memory, (*events, "memory_fallback:previous_valid_memory"))
