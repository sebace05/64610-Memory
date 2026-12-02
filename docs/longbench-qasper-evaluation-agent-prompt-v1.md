# LongBench Qasper memory evaluation agent prompt v1

Implement and run the first frozen LongBench v1 Qasper comparison of bounded prose
and JSON memory using the stock Qwen checkpoint. Use all released questions and
accepted answers. The primary result is the paired difference in QA F1 under the
same persistent-memory allowance. This is a memory-strategy adaptation of
LongBench-Qasper, not a claim to reproduce the original QASPER evaluation or an
unmodified LongBench leaderboard protocol.

The research settings below are fixed. The 48-GPU-hour total ceiling is a proposed
operational default for the user to review before assigning this prompt. Once
assigned, proceed under the repository's standing GPU authorization; do not ask
again for routine authorized launches. Technical fit, actual A10G availability,
and the resource projection must pass before any test predictions.

## Read the existing workflow

Work in the existing isolated checkout of `64610-Memory`. Read `AGENTS.md` and
`README.md`, including the standing GPU authorization. Preserve historical
experiments, manifests, raw traces and unrelated changes. Do not create a worktree,
reset the checkout, or overwrite earlier results.

Read these implementation and calibration sources:

- `game_memory/paper_memory.py`: neutral paper writers and prior pilot.
- `game_memory/paper_calibration.py` and `tests/test_paper_calibration.py`:
  calibrated chunking, limits, accounting and audit behavior.
- `game_memory/memory.py`, `game_memory/transformers_model.py`, and the existing
  Modal transport helpers used by those experiments.
- `artifacts/longbench-qasper-calibration-v1/attempt-20261124T211316Z-cpu-preflight/calibration-decision.json`
  and `diagnostic-results.json` in the same directory.
- Its frozen `protocol.json`, `selection.json`, collected traces and shutdown
  records. The calibration completed two training papers with 101 actual A10G
  generations. The longer third paper was never inferred: all three allocations
  reported A10 and were rejected before weights. Do not describe it as completed.

The calibration module and tests may still be untracked in the shared checkout;
a fresh remote clone may not contain them. If needed, obtain the preserved bundle
`artifacts/longbench-qasper-calibration-v1/evidence-20261125T005709Z.zip`, SHA-256
`2cecc9d729d7b6888c2d294953c1c3c1f74077563c8864e76cae00a8711ed444`.
Verify its embedded manifest before reusing source. Do not invent missing evidence
or assume ignored artifacts have been pushed.

Reuse the existing backend, writers, validation, tracing and chunking helpers.
Add only the benchmark loading, controls, scoring, resume behavior and reports
this experiment needs. Put reusable logic in Python modules; notebooks, if any,
remain configuration and launchers. Use `.venv/bin/python` for project commands.

The calibration used Modal parent image `im-lpkpC3RDMdArh7s8umL14J`, read-only
cache volume `memory-research-cache`, and results volume `memory-research-results`.
Reuse them when available, verifying the pinned runtime and cached model before
weights. Write into a fresh study namespace and never modify the shared cache.

## Dataset and development boundary

Use only the `qasper` task from **LongBench v1**, not LongBench-E or LongBench v2.
Pin dataset `zai-org/LongBench` to revision
`5e628be450b7e67fb7ae6e201bd6d8f7056f7672`.

The preserved `data.zip` archive has SHA-256
`cb45b11a4133c6bc1d6a44b0f8e701335ff1e543195db1103472e575857f7f64`;
its member `data/qasper.jsonl` has SHA-256
`29aa07d2a63f36f4fb8e8cd200a3428ee3126d750bde6af1c8f9bc41c2366854`.
Read the cached archive when available; verify these identities before reuse.

Require all **200 released examples** and the expected **148 exact distinct
article contexts**. Preserve original IDs, questions, context text, answer aliases,
row order and metadata. Validate counts, unique IDs, nonempty contexts/questions
and nonempty accepted-answer lists; optional metadata may legitimately be empty.
Stop on a mismatch instead of choosing replacements. Keep labels in the scorer,
separate from model inputs.

Group by SHA-256 of the exact UTF-8 context, verifying string equality within
each hash group. Build one independent notebook per context and format, then
reuse that frozen notebook for every question sharing the context. Reset memory
between contexts and formats. Do not rebuild or adapt a notebook for individual
questions. Describe the sample as 148 document contexts, not 200 independent papers.

Development calibration may use original QASPER training data only, excluding
test overlap. Reserve training IDs `2003.05377`, `1910.03814` and `1912.05066` as
development data for future fine-tuning/validation. Test input lengths have already
been inspected; no test predictions have been generated. Do not tune prompts,
allowances, aliases or failure handling on test predictions.

## Fixed model and memory settings

- Model: `Qwen/Qwen3-4B-Instruct-2507`, model and tokenizer revision
  `cdbee75f17c01a7cc42f958dc650907174af0554`. This is the unchanged stock
  instruction-tuned checkpoint; no additional training or adapters.
- Runtime: retain the calibrated pinned runtime, FP16, greedy decoding, seed 0,
  one beam, batch size one, and the backend's explicit generation settings.
  Record package versions, model/cache identity and actual device.
- Hardware: Modal `gpu="A10G"`; require the actual device to report
  **NVIDIA A10G before loading weights**. An A10 allocation is not accepted.
- Persistent memory: **2,048 Qwen tokens**, counting the complete reader-visible
  rendering, including JSON keys, punctuation and formatting. No extra persistent
  plans, summaries or scratchpads outside this allowance.
- Source chunks: at most **2,048 Qwen tokens**, using the calibrated lossless
  chunker. Preserve source order, prefer blank-line block boundaries, split
  oversized blocks losslessly, and use no overlap. Verify exact concatenation to
  the original context and record every boundary. Use the identical chunks for
  both formats; do not add pilot-style paragraph labels to released test text.
- Configured context: **32,768 tokens**. Reserve **5,120 output tokens** for
  each writer/repair and **128** for each reader call. Verify every actual
  rendered prompt plus its output reserve. Fail on overflow; never truncate.
- Writers: reuse the neutral `paper-memory-v1/writer-v1` instructions and v17
  prose/JSON validation. The only format difference is the required rendering.
  Writers receive only the previous notebook, current chunk, common instructions
  and allowance. No future chunks, questions, accepted answers, evidence labels,
  hidden source archive, retrieval tools or scoring state.
- One repair per rejected update, using the same supplied evidence. If that also
  fails, retain the exact previous valid notebook. Preserve both rejected outputs.
  Keep strict JSON parsing, exact-number handling and token counting. No clipping,
  arithmetic repair, factual correction, schema-specific hints or post-hoc fixes.

Give this experiment a fresh version such as `longbench-qasper-memory-v1`. Preserve
the calibration version and its result directories. Defer 4,096-token memory,
other chunk sizes, fine-tuning, hybrid memory and retrieval to separate studies.

## Conditions and reader

Run these five conditions on the identical 200 questions:

1. **Prose:** final bounded prose notebook.
2. **JSON:** final bounded canonical JSON notebook.
3. **Recent text:** a deterministic contiguous suffix of the original article,
   capped at 2,048 Qwen tokens. Preserve exact source characters and valid Unicode;
   fill the allowance as closely as the declared boundary policy permits. Do not
   substitute a possibly short last ingestion chunk for this control.
4. **Full article:** the complete original released context, without compression
   or truncation. This is an unrestricted-context reference, not a presumed ceiling.
5. **No context:** an empty context with the original question.

Freeze the reader before test inference. Use the upstream Qasper reader template
from `LongBench/config/dataset2prompt.json` at LongBench code revision
`2e00731f8d0bff23dc4325161044d0ed8af94c1e`. Materialize its Qasper text and record
the original file and extracted-template hashes. Resolve any configuration parsing
issue without changing the prompt text or relaxing model-output JSON validation.
Render it as the same user-message template for every condition, substituting only
the condition context and the original question; apply the pinned Qwen chat
template once. Record the full rendered prompt hash. Use its short-answer and
`yes`/`no`/`unanswerable` conventions. This reader differs from the calibration's
adapted reader and needs its own recorded prompt version.

Each reader call is fresh, with only its condition context and one question.
Reader answers never update the notebook. Do not give the reader format-specific
instructions or hidden earlier paper text. Expect **1,000 primary reader calls**.
No-context performance under this evidence-based instruction does not establish
that the model lacks pretrained knowledge of an answer.

## Scoring and uncertainty

Use the pinned LongBench `LongBench/metrics.py` English `qa_f1_score` and
`LongBench/eval.py` Qasper aggregation at the code revision above. For each question,
take maximum F1 over its released accepted answers; average across all 200
questions and report on the 0–100 scale. Preserve raw scores before final rounding.
Qasper has no first-line prediction truncation in this scorer. Do not add citation
stripping, number-unit conversions, new aliases or special answer-prefix cleanup.
An `unanswerable` prediction is scored against the released answers, not assigned
zero automatically. Empty generated answers remain in the denominator.

An attributed, frozen copy of the needed English QA functions is acceptable if
its behavior is verified against upstream software fixtures. Do not install
unrelated metric dependencies unnecessarily. Do not treat the old paper-pilot
grader as the official LongBench scorer.

Primary contrast: **JSON F1 minus prose F1, in percentage points**. Secondary:
normalized exact match using the same English normalization and maximum over
aliases, per-context results, answer-type slices and input-length slices. Freeze
slice definitions before predictions and retain every example in the main score.

Report a paired 95% percentile bootstrap interval with 10,000 resamples, seed 0.
Resample whole context groups with replacement, retaining all their questions and
all conditions together. Recompute the question-weighted F1 difference within each
resample; do not resample individual questions independently. If reliable original
paper IDs reveal multiple contexts from one paper, merge their uncertainty clusters
before predictions. Also report descriptive context-macro averages separately.
An interval spanning zero is inconclusive; conclusions apply to this model,
dataset, budget and protocol, not universal format superiority.

## Implementation and preflight gates

1. Implement loaders, grouping, chunk/tail policies, runner, official-compatible
   scorer, coverage checks and resumption using existing helpers. Add meaningful
   tests for question/label leakage, reset and notebook reuse, lossless limits,
   Unicode tails, scoring parity, incomplete coverage and failure preservation.
   Run relevant checks and the full suite:
   `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q`.
2. Run a CPU-only cached-tokenizer preflight over every released context. Save
   exact chunks, all intended IDs/conditions, input lengths, rendered-prompt bounds,
   and a cost estimate. If `C` is the total number of chunks over unique contexts,
   the primary workload has `2*C + 1000` calls before repairs and at most
   **`4*C + 1000` calls** with one repair per writer update. Software fixtures and
   development calls are counted separately.
3. Complete a bounded development smoke test on actual A10G, including the
   previously unrun longer training paper, both notebook formats, and the frozen
   reader. Separately exercise a full-reader training input at least as long as
   the longest planned test prompt: released article lengths reach 21,879 Qwen
   tokens. Verify fit, accounting, strict fallback and raw error retention. Accuracy
   is not a continuation gate; preserve wrong answers and do not tune against test
   performance. Budget rejections, factual omissions and malformed JSON are measured
   writer behavior, not reasons to rewrite the prompts. Resolve genuine harness or
   transport bugs with versioned fixes before test inference; propose research
   design changes separately instead of changing these frozen settings.
4. Freeze the complete manifest and software/prompt hashes, then run the complete
   primary evaluation if the hardware, technical audit and resource estimate pass.
   Do not use initial test predictions as a prompt-selection pilot.

## Resource and recovery policy

Use one verified A10G worker at a time and reuse loaded weights across independent
context chains within bounded shards. Reset experimental memory between contexts
and formats, and use a fresh reader call for every question. Plan shard order using
only input metadata. Cap each shard at two worker hours with a soft deadline that
leaves room to finish and save the current update or reader call. A schedulable
unit is one writer update including its permitted repair, or one reader call;
an entire long-context chain need not fit inside one shard. Save the exact valid
memory, consumed chunk index, prompt/manifest identity and predecessor hashes so
an unfinished chain can continue with its next unstarted chunk in a fresh shard.
Restore only the declared bounded memory, never extra source history. Do not start
readers until the complete chain is verified. Commit each completed unit before
the next and shut down every owned App.

Proposed ceiling: **48 aggregate GPU-worker hours for this assignment, including
development checks**, with a **three-hour development sublimit**. Before test
inference, project the full fixed sample from exact chunk counts, measured writing
throughput, repairs and overhead. A rough extrapolation from the two calibration
papers is about 32 hours of writing alone: approximately 447 chunks from whole-text
lengths, two formats, and 128.8 measured writer seconds per update. Paragraph
packing and longer streams can change this materially. Record the estimate and
the hard accounting mechanism. If projected or actual usage exceeds the ceiling,
stop visibly with preserved evidence; do not shrink the sample or alter settings.

Automatic Modal retries are zero. Allow at most three explicitly recorded fresh
allocation attempts per shard only after a documented wrong-GPU rejection before
weights with zero model calls, stopping each failed App before the next. If actual
A10G cannot be secured, report the hardware blocker. Do not silently substitute
A10, change numerical precision, or replay started inference to get a preferred
result.

For every request, persist its identity and exact input before generation; retain
raw outputs, candidates, repair/fallback events, failures and original exit status.
Save notebook snapshots and independent token recounts. Record actual input/output
tokens, generation time, end-to-end worker time, load time and peak CUDA allocation.
Treat unknown request outcomes as unknown, not zero calls. Reconcile remote
receipts before recovery. Resume completed units only by verifying and reusing
their artifacts; schedule unstarted work under the same frozen manifest. Never
overwrite or silently replay completed notebook chains or answers.

Expected wrong answers, empty answers and memory fallbacks remain measured data.
Unresolved infrastructure failures are not model predictions. Keep their IDs and
coverage explicit; do not let `zip`, missing files or filtered rows reduce the
denominator invisibly. Do not present a complete 200-question condition score until
its complete ID coverage is verified.

## Deliverables and stopping point

Deliver the minimal implementation and tests; a frozen protocol/manifest; source
and dependency pins; development/preflight results and resource estimate; complete
raw traces and snapshots; one 200-row upstream-compatible `qasper.jsonl` per
condition; audited scores, paired difference and interval; usage and failure
accounting; and verified shutdown records. Export predictions in released row
order and verify every condition has exactly the same 200 IDs.

Summarize results without selecting a format winner from anecdotes. Inspect a
predeclared sample of errors and both sides of prose/JSON disagreements, separating
facts never stored, facts later lost, reader errors on sufficient notes, and
wording/label issues. Keep qualitative judgments separate from unchanged official
scores. Report limitations, including the development sample and altered memory
interaction. Stop after the primary 2,048-token comparison and its report; do not
start sensitivity sweeps or fine-tuning under this assignment.

Upstream sources:

- [Pinned Qasper reader configuration](https://github.com/THUDM/LongBench/blob/2e00731f8d0bff23dc4325161044d0ed8af94c1e/LongBench/config/dataset2prompt.json)
- [Pinned metric implementation](https://github.com/THUDM/LongBench/blob/2e00731f8d0bff23dc4325161044d0ed8af94c1e/LongBench/metrics.py)
- [Pinned aggregation](https://github.com/THUDM/LongBench/blob/2e00731f8d0bff23dc4325161044d0ed8af94c1e/LongBench/eval.py)
