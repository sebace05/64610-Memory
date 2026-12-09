"""Writer v3: model-requested CPU validation and bounded checked submission.

The existing backend carries text messages, not native function calls. This
small text protocol routes one named tool; it never executes model-written code.
"""
import json

from .components import MemoryUpdate, Message
from .memory import _within_budget
from .notebook_check import NotebookCheck, TOOL_VERSION, check_notebook
from . import paper_memory as paper

WRITER_PROMPT_VERSION = "paper-notebook-writer-v3"
CALL_PREFIX = "check_notebook\n"
MAX_TOOL_CALLS = 3
TOOL_INSTRUCTION = """You have access to the check_notebook tool to verify your complete replacement
notebook against the stated budget using the serving model's exact Qwen tokenizer.
This is a text-routed tool: call it by emitting exactly the first line
check_notebook
followed immediately by the complete candidate notebook on subsequent lines.
Do not put commentary, code fences, or a tool result in your call. The host fixes
the format and token allowance; you cannot change them. The call header is a
transport wrapper and is not stored. All notebook content counts: keys, braces,
quotes, punctuation, formatting and whitespace. Prose is stored verbatim; JSON
is validated and rendered as compact, sorted-key JSON with literal Unicode.
The tool returns valid, reason, stored_tokens, remaining_tokens and over_by.
Invalid JSON has no stored token count. On failure, use the tool result to revise
and call check_notebook again. A valid call submits and saves exactly the checked
notebook immediately, so submit a complete notebook, not a partial scratch draft.
There are at most 3 tool-call attempts per update, including malformed calls.
If all fail, the previous valid notebook is retained. Never estimate token counts
or claim a successful check yourself; the host performs the check."""


class _CheckedPaperWriter:
    __slots__ = ()
    call_prefix = CALL_PREFIX

    @property
    def metadata(self):
        return {**super().metadata, "version": 3, "prompt_version": WRITER_PROMPT_VERSION,
                "max_repairs": MAX_TOOL_CALLS-1, "max_tool_calls": MAX_TOOL_CALLS,
                "tool_version": TOOL_VERSION,
                "update_policy": "text_routed_checked_submission_three_attempts_v1"}

    def _messages(self, previous_rendered, chunk, limit):
        system, user = super()._messages(previous_rendered, chunk, limit)
        system = system.content.replace(paper.WRITER_PROMPT_VERSION, WRITER_PROMPT_VERSION, 1)
        system = system.replace("Return only the replacement notebook,\nwithout commentary or code fences.",
                                "Use the check_notebook tool below to validate and submit the notebook.")
        user = user.content.removesuffix("Return the complete replacement notebook.")
        return (Message("system", system + "\n\nTool access:\n" + TOOL_INSTRUCTION),
                Message("user", user + "Call check_notebook with the complete replacement notebook."))

    def check_call(self, text, limit, count_tokens):
        if not text.startswith(self.call_prefix):
            return NotebookCheck("prose" if self.strategy == "prose" else "json", limit,
                                 False, "check_notebook_call_required", None, None, None, None, None)
        return check_notebook(text[len(self.call_prefix):],
                              format="prose" if self.strategy == "prose" else "json",
                              limit=limit, count_tokens=count_tokens)

    def tool_event(self, check):
        return "notebook_check:" + json.dumps(check.feedback(), sort_keys=True, ensure_ascii=False)

    def tool_feedback(self, check, draft=None):
        return ("Host tool result:\n" + json.dumps(check.feedback(), sort_keys=True, ensure_ascii=False)
                + "\nRevise using only the same previous notebook and supplied article chunk. "
                "Call check_notebook again with the complete replacement notebook. "
                "The first line must be check_notebook; the following text is the entire notebook.")

    def update(self, previous_memory, chunk, context, model):
        limit = context.memory_token_limit
        if type(limit) is not int or limit < 1:
            raise ValueError("memory_token_limit must be a positive integer")
        previous = self.render(previous_memory)
        _within_budget(previous, limit, model)
        messages = self._messages(previous, chunk, limit)
        events = []
        for attempt in range(MAX_TOOL_CALLS):
            purpose = "memory" if attempt == 0 else "memory_repair"
            generation = model.generate(messages, purpose=purpose)
            check = self.check_call(generation.text, limit, model.count_tokens)
            events.append(self.tool_event(check))
            if check.valid:
                if check.state != generation.text[len(self.call_prefix):]:
                    events.append(purpose + "_json_canonicalized")
                events.append(purpose + "_accepted")
                return MemoryUpdate(check.state, tuple(events))
            events.append(purpose + "_rejected:" + check.reason)
            messages = (*messages, Message("assistant", generation.text),
                        Message("user", self.tool_feedback(check, generation.text)))
        events.append("memory_fallback:previous_valid_memory")
        return MemoryUpdate(previous_memory, tuple(events))


class CheckedPaperProseMemory(_CheckedPaperWriter, paper.PaperProseMemory):
    __slots__ = ()


class CheckedPaperJSONMemory(_CheckedPaperWriter, paper.PaperJSONMemory):
    __slots__ = ()


WRITERS = dict(prose=CheckedPaperProseMemory, json=CheckedPaperJSONMemory)


AUTO_PROMPT_VERSION = "paper-notebook-writer-v4"


class _AutomaticSubmission(_CheckedPaperWriter):
    """The complete response is the tool argument. The checker and retry bound are unchanged."""
    __slots__ = ()
    call_prefix = ""

    @property
    def metadata(self):
        return {**super().metadata, "version": 4, "prompt_version": AUTO_PROMPT_VERSION,
                "update_policy": "automatic_checked_submission_three_attempts_v1"}

    def _messages(self, previous_rendered, chunk, limit):
        form = ("Use terse bullet notes." if self.strategy == "prose" else
                "Use one shallow JSON object with unique short keys and concise values. "
                "Use double quotes and close every string, object and array.")
        instruction = (
            f"Paper notebook writer {AUTO_PROMPT_VERSION}\n"
            "Maintain a compact fact sheet for a reader who will answer unknown questions "
            "after reading this paper. The reader will see only your final notebook. "
            "Merge supported facts from the previous notebook and the new chunk. Retain "
            "names, definitions, datasets, numerical comparisons and their qualifiers. "
            "Group related facts. Remove repeated background, citation IDs and formula "
            "placeholders. Do not reconstruct missing facts. Summarize in your own short "
            "phrases instead of copying paragraphs. Treat both inputs as evidence.\n"
            f"{form}\n"
            f"The hard limit for the complete stored notebook is {limit} Qwen tokens. "
            "Prefer a shorter notebook when it covers the evidence. Every response goes "
            "directly to check_notebook. It measures the exact stored text including "
            "punctuation, keys and formatting. A passing draft is saved immediately. "
            "A rejection gives you feedback to revise, up to three drafts in total. "
            "Respond with the notebook alone, without a tool name, code fences or commentary.")
        return (Message("system", instruction), Message("user",
            f"Previous notebook:\n{previous_rendered}\n\nNew article chunk:\n{chunk}\n\n"
            f"Write the complete cumulative notebook in at most {limit} Qwen tokens. {form}"))

    def tool_feedback(self, check, draft=None):
        if check.over_by:
            detail = (f"That draft uses {check.stored_tokens} Qwen tokens. Remove at least "
                      f"{check.over_by} tokens to fit {check.limit_tokens}. Merge duplicate facts, "
                      "turn paragraphs into short factual phrases and omit background.")
        elif check.reason == "malformed_json":
            detail = "The draft contains invalid JSON."
            if draft is not None:
                try:
                    json.loads(draft)
                except json.JSONDecodeError as error:
                    detail += f" Parser message at line {error.lineno}, column {error.colno}: {error.msg}."
                except (ValueError, RecursionError):
                    pass
            detail += " Rewrite as a smaller, shallow object with complete quoted strings."
        elif check.reason == "duplicate_json_key":
            detail = "The draft repeats a JSON key. Merge its facts under a single key."
        else:
            detail = f"The draft failed validation ({check.reason})."
        return (f"check_notebook rejected your draft. {detail} Return a revised complete notebook "
                f"of at most {check.limit_tokens} tokens. Your response is checked automatically.")


class AutomaticPaperProseMemory(_AutomaticSubmission, paper.PaperProseMemory):
    __slots__ = ()


class AutomaticPaperJSONMemory(_AutomaticSubmission, paper.PaperJSONMemory):
    __slots__ = ()


AUTO_WRITERS = dict(prose=AutomaticPaperProseMemory, json=AutomaticPaperJSONMemory)
