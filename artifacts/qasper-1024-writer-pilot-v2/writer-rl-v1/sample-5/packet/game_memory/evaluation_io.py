"""Exclusive files, request accounting, and durable evaluation units."""
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
from typing import Sequence

from .components import Generation, Message, Model
from .memory import _InvalidMemory, _object, _serialize, _text

class StageTimeout(RuntimeError):
    """The soft stage deadline expired before a model request was sent."""


class AuditError(ValueError):
    """Evidence does not reconcile; the stage or family cannot be accepted."""

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    # The frozen experiment's convention, including default JSON separators.
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    path = Path(path)
    with path.open('x') as f:
        json.dump(value, f, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


file_sha256 = sha

class _LoggedModel:
    """Wrap a supplied model without adding conversation history.

    Reader and notebook modules receive this adapter instead of the underlying
    model, so their successful generations and repair calls share one ledger.
    emit writes trace events; step_number reads the runner's current turn.
    """

    def __init__(self, model: Model, emit, step_number) -> None:
        self._model = model
        self._emit = emit
        self._step_number = step_number
        self.input_tokens = 0
        self.output_tokens = 0
        self.elapsed_seconds = 0.0
        self.usage_complete = True
        self.by_purpose: dict[str, dict] = {}

    @property
    def metadata(self) -> dict:
        return self._model.metadata

    def count_tokens(self, text: str) -> int:
        # Counting memory uses the backend's tokenizer but performs no inference.
        count = self._model.count_tokens(text)
        if type(count) is not int or count < 0:
            raise ValueError("model tokenizer returned an invalid token count")
        return count

    def generate(self, messages: Sequence[Message], *, purpose: str) -> Generation:
        # Record the request before calling the model, so a failed call still
        # leaves its input and purpose in the trace. Tuple fixes message order.
        messages = tuple(messages)
        request = {"step": self._step_number(), "purpose": purpose,
                   "messages": [asdict(m) for m in messages]}
        self._emit("model_request", **request)
        try:
            result = self._model.generate(messages, purpose=purpose)
            if not isinstance(result, Generation):
                raise TypeError("model must return a Generation")
        except Exception as error:
            # A failed request may have consumed resources without returning
            # usage. Keep known totals, but mark them incomplete instead of zero.
            self.usage_complete = False
            self._emit("model_error", step=request["step"], purpose=purpose,
                       error_type=type(error).__name__, error_message=str(error))
            raise
        # Aggregate all successful calls, including any reader/memory repairs.
        # Per-purpose totals separate reading cost from memory-maintenance cost.
        self.input_tokens += result.input_tokens
        self.output_tokens += result.output_tokens
        self.elapsed_seconds += result.elapsed_seconds
        totals = self.by_purpose.setdefault(purpose, {
            "calls": 0, "input_tokens": 0, "output_tokens": 0, "elapsed_seconds": 0.0
        })
        totals["calls"] += 1
        totals["input_tokens"] += result.input_tokens
        totals["output_tokens"] += result.output_tokens
        totals["elapsed_seconds"] += result.elapsed_seconds
        self._emit("model_response", step=request["step"], purpose=purpose, **asdict(result))
        return result


class _CountLog:
    """Pass-through model that records every token count the writer requests."""

    def __init__(self, model):
        self._model = model
        self.counts = []

    @property
    def metadata(self):
        return self._model.metadata

    def count_tokens(self, text):
        count = self._model.count_tokens(text)
        self.counts.append({"text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                            "count": count})
        return count

    def generate(self, messages, *, purpose):
        return self._model.generate(messages, purpose=purpose)


def _write_line(handle, record) -> None:
    handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    handle.flush()


def _fsync_path(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def verify_completion(directory: Path) -> dict:
    record_path = directory / "completion.json"
    if not record_path.exists():
        raise AuditError(f"{directory.name}: no completion record")
    record = json.loads(record_path.read_text())
    for name, expected in record["files"].items():
        path = directory / name
        if not path.exists():
            raise AuditError(f"{directory.name}: missing {name}")
        if file_sha256(path) != expected:
            raise AuditError(f"{directory.name}: hash mismatch for {name}")
    return record


def _candidate(fmt: str, text: str) -> tuple[str | None, str | None]:
    """Independent acceptance routing under the declared p1 syntax/rendering policy.

    Returns (rendered, None) for a syntactically valid candidate, else (None, reason)."""
    try:
        if fmt == "prose":
            _text(text)
            return text, None
        return _serialize(_object(text)), None
    except _InvalidMemory as error:
        return None, str(error)


class Unit:
    """One durable notebook update or reader call: events, writes and assessments plus a completion record."""

    def __init__(self, directory: Path, model, deadline, clock):
        directory.mkdir(parents=True, exist_ok=False)
        self.dir = directory
        self.files = {n: (directory / n).open("x", encoding="utf-8")
                      for n in ("events.jsonl", "writes.jsonl", "assessments.jsonl")}
        self.counter = _CountLog(model)
        self.context: dict = {"step": 0}
        self.request_id = -1
        self.sequence = 0
        self.deadline, self.clock = deadline, clock
        self.logged = _LoggedModel(self.counter, self._emit, lambda: self.context["step"])

    def _emit(self, event: str, **data) -> None:
        if event == "model_request":
            if self.clock() > self.deadline:
                raise StageTimeout("soft stage deadline reached before a model request")
            self.request_id += 1
        record = {"event": event, "sequence": self.sequence, "request_id": self.request_id,
                  **{k: v for k, v in self.context.items() if k != "step"}, **data}
        _write_line(self.files["events.jsonl"], record)
        self.sequence += 1


    def complete(self, summary: dict, commit) -> dict:
        for handle in self.files.values():
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
        (self.dir / "summary.json").open("x").write(json.dumps(summary, indent=1, sort_keys=True))
        _fsync_path(self.dir / "summary.json")
        names = sorted([*self.files, "summary.json"])
        record = {"files": {n: file_sha256(self.dir / n) for n in names}, "complete": True}
        with (self.dir / "completion.json").open("x") as handle:
            handle.write(json.dumps(record, indent=1, sort_keys=True))
            handle.flush()
            os.fsync(handle.fileno())
        _fsync_path(self.dir)
        commit()  # Durable before any later unit starts.
        return record

    def close(self) -> None:
        for handle in self.files.values():
            if not handle.closed:
                handle.flush()
                handle.close()
