"""CPU-only validation of the exact notebook text that a reader would receive."""
from dataclasses import asdict, dataclass
import hashlib

from .memory import ProseMemory, StructuredMemory, _InvalidMemory

TOOL_VERSION = "check-notebook-v1"


@dataclass(frozen=True)
class NotebookCheck:
    format: str
    limit_tokens: int
    valid: bool
    reason: str | None
    stored_tokens: int | None
    remaining_tokens: int | None
    over_by: int | None
    rendered_sha256: str | None
    state: str | None

    def feedback(self):
        # The caller already has its candidate. Do not duplicate article state
        # in tool feedback or expose evaluation/scoring information.
        return {"tool": "check_notebook", "version": TOOL_VERSION,
                **{k: v for k, v in asdict(self).items() if k != "state"}}


def check_notebook(notebook, *, format, limit, count_tokens):
    """Validate/render first, then count with the serving model's tokenizer.

    Prose is verbatim. JSON uses the existing strict, compact, sorted UTF-8
    renderer. Tokenization errors propagate; they must never look like model
    syntax failures or trustworthy size measurements. No generation occurs.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError("limit must be a positive integer")
    if format not in ("prose", "json"):
        raise ValueError("format must be prose or json")
    renderer = ProseMemory() if format == "prose" else StructuredMemory()
    try:
        state, rendered = renderer._prepare(notebook)
    except _InvalidMemory as error:
        return NotebookCheck(format, limit, False, str(error), None, None, None, None, None)
    count = count_tokens(rendered)
    if type(count) is not int or count < 0:
        raise ValueError("model tokenizer returned an invalid token count")
    over_by = max(0, count - limit)
    return NotebookCheck(format, limit, not over_by,
                         f"over_budget:{count}>{limit}" if over_by else None,
                         count, max(0, limit - count), over_by,
                         hashlib.sha256(rendered.encode("utf-8")).hexdigest(), state)
