"""Contracts for fresh model requests and bounded paper notebooks."""
from dataclasses import dataclass, field
import math
from typing import Protocol, Sequence

@dataclass(frozen=True)
class Message:
    """One role/content message sent in a single model request."""

    role: str
    content: str


@dataclass(frozen=True)
class Generation:
    """One response plus its reported usage; elapsed time is for that call only."""

    text: str
    input_tokens: int
    output_tokens: int
    elapsed_seconds: float
    # Optional backend evidence, e.g. finish reason and peak CUDA allocation.
    metadata: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Reject invalid usage records before they corrupt evaluation totals.
        if not isinstance(self.text, str):
            raise TypeError("generation text must be a string")
        for count in (self.input_tokens, self.output_tokens):
            if type(count) is not int or count < 0:
                raise ValueError("token counts must be nonnegative integers")
        if not math.isfinite(self.elapsed_seconds) or self.elapsed_seconds < 0:
            raise ValueError("elapsed_seconds must be finite and nonnegative")


class Model(Protocol):
    """Backend generation, token counting, and run metadata contract."""

    @property
    def metadata(self) -> dict:
        """JSON-compatible identity/settings; include is_fake explicitly."""
        ...

    def generate(self, messages: Sequence[Message], *, purpose: str) -> Generation:
        """Use only these messages; purpose labels reading/writing/repair usage."""
        ...

    def count_tokens(self, text: str) -> int:
        """Count exact rendered memory without adding chat-template tokens."""
        ...


@dataclass(frozen=True)
class MemoryUpdate:
    """Replacement state plus audit events, such as repair or fallback details."""

    # State is serialized text. Strategies may parse it internally to edit JSON.
    memory: str
    events: tuple[str, ...] = ()  # Logger-only details; not extra notebook memory.


@dataclass(frozen=True)
class MemoryContext:
    memory_token_limit: int
