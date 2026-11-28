# LongBench Qasper memory evaluation agent prompt v2

Implement and run the first frozen LongBench v1 Qasper comparison of bounded prose
and JSON memory using the stock Qwen checkpoint. Use all released questions and
accepted answers. The primary result is the paired difference in QA F1 under the
same persistent-memory allowance. This is a memory-strategy adaptation of
LongBench-Qasper, not a claim to reproduce the original QASPER evaluation or an
unmodified LongBench leaderboard protocol.

Assignment scope: implement, preflight and run one complete primary comparison on
**Modal NVIDIA A10**, with a hard ceiling of **48 aggregate GPU-worker hours**,
including a **three-hour development sublimit**. Assigning this prompt authorizes
those runs within these limits. Proceed under the repository's standing GPU
authorization without repeated launch-permission requests. Actual A10 identity,
technical correctness and the resource projection must pass before test inference.
Do not launch sensitivity sweeps, change prompts based on scores, or fine-tune.

This v2 handoff supersedes v1 for the next evaluation. It incorporates the completed
A10 longer-paper diagnostic and standardizes the new evaluation on A10. Historical
A10G experiments and their manifests remain unchanged.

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
  records. That original series completed two training papers with 101 actual A10G
  generations; its third-paper allocations rejected A10 before weights.
- `artifacts/longbench-qasper-calibration-v1/S02-a10-variant-20261125T164628Z/calibration-completion.json`
  and the collected report/traces it identifies. The separately authorized A10
  diagnostic completed training paper `1912.05066`: 7,873 source tokens, four
  chunks per format, 27 calls, about 19.3 worker minutes, no context overflow or
  output-cap hits. Both formats accepted their first two updates and fell back
  after their last two updates exceeded the 2,048-token budget, including repair.
  Final prose/JSON notes were 1,734/1,946 tokens. All Apps were verified stopped.

The completed A10 check establishes technical fit at this operating point, not
reliable update acceptance or an optimal budget. Its three questions all refer to
the first chunk; their wording-sensitive scores cannot diagnose missing late-chunk
facts or select a format winner. These are development observations, not test
results. Preserve the planned 2,048/2,048 comparison and measure its failure modes.

The calibration module and tests may still be untracked in the shared checkout;
a fresh remote clone may not contain them. If needed, obtain the preserved bundle
`artifacts/longbench-qasper-calibration-v1/evidence-20261125T005709Z.zip`, SHA-256
`2cecc9d729d7b6888c2d294953c1c3c1f74077563c8864e76cae00a8711ed444`.
The A10 follow-up and allocation-failure evidence are preserved separately in
`artifacts/longbench-qasper-calibration-v1/S02-a10-rerun-evidence-20261125T170940Z.zip`,
SHA-256 `c2e41b5a59c68cd8b512afb28c30447b2e423ad6c4231ecd303f9b8ef4c2a608`.
Verify embedded manifests before reusing source. The A10 copy changed only the
hardware admission/audit constant and its tests; model-facing writer and reader
settings were retained. Do not invent missing evidence or assume ignored artifacts
have been pushed. A remote agent needs these files or verified bundles supplied.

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
- Hardware: Modal `gpu="A10"`; require the actual device to report
  **NVIDIA A10 before loading weights**, for every condition and shard, including
  development checks. Do not mix A10G workers into this study or pool historical
  A10G timing with A10 measurements. Add this guard in the new study transport;
  preserve the historical calibration modules and their hardware targets.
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

Use study version `longbench-qasper-memory-a10-v1` and fresh result directories.
Preserve all calibration versions and results. Defer 4,096-token memory, other
chunk sizes, fine-tuning, hybrid memory and retrieval to separate studies. The
2,048-token allowance is a fixed operating point, not an empirically optimal one.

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
dataset, budget and protocol. The comparison measures these implemented memory
strategies, including writer compliance, validation and repair. A score gap cannot
by itself isolate an intrinsic advantage of the representation format.

Alongside unchanged answer scores, report per-format attempted updates, primary
rejections by reason, repairs, accepted repairs, and fallbacks, with denominators.
Record stored tokens, the last accepted chunk, trailing fallback updates, and
whether a repair repeated its rejected candidate verbatim. Derive these from raw
traces; do not add model calls or hidden writer information. These diagnostics
explain notebook staleness and cannot stand in for factual-coverage measurements.
Do not exclude fallback chains or adjust aliases to improve the main score.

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
3. Reuse the completed A10 S02 writer calibration as evidence for the unchanged
   writers; do not rerun it solely to replace the old incomplete status. Verify
   writer prompts and routing against the preserved implementation and fixtures.
   Before test inference, run a bounded smoke test of the **final upstream reader
   template** on actual A10: use the same three original S02 training questions
   with the existing final prose/JSON notebooks, a deterministically generated
   2,048-token recent-text tail, full paper and no context (15 reader calls).
   Save a new development manifest; preserve all original calibration artifacts.
   This reader differs from the adapted calibration reader, so the old answer
   scores do not validate the final reader integration.
   Separately exercise one full-reader training input with an actual rendered
   prompt at least as long as the longest planned test prompt, while fitting the
   32,768-token context including its output reserve. Released article text reaches
   21,879 Qwen tokens. Select a non-overlapping QASPER training paper by input length,
   without inspecting predictions, and retain one original question. If no natural
   training example meets the bound, use a documented concatenation of training
   text as a fit-only fixture; do not treat its answer as a scored QA example.
   Count these development calls and any genuinely necessary integration checks
   within the development sublimit. Verify fit, accounting, strict fallback and
   raw error retention. Accuracy is not a continuation gate. Budget rejections,
   factual omissions and malformed JSON remain measured writer behavior; do not
   rewrite prompts in response. Resolve genuine harness or transport bugs with
   versioned fixes before test inference; propose research changes separately.
4. Freeze the complete manifest and software/prompt hashes, then run the complete
   primary evaluation if the hardware, technical audit and resource estimate pass.
   Do not use initial test predictions as a prompt-selection pilot.

## Resource and recovery policy

Use one verified A10 worker at a time and reuse loaded weights across independent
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

Hard ceiling: **48 aggregate GPU-worker hours for this assignment, including
development checks**, with a **three-hour development sublimit**. Count GPU startup,
model loading, generation and save/cleanup time, including failed allocations while
holding a GPU. Reserve capacity before each launch and enforce each worker's limits
against the remaining total; reconcile actual usage before releasing reservations.
Do not assume an unknown worker outcome consumed zero time.

Before test inference, project the full fixed sample from exact chunk counts,
measured A10 writing throughput, repairs, reader time, loading and save overhead.
The completed A10 S02 run spent 1,080.5 generation seconds on eight writer updates,
including four repairs: about 135.1 seconds per update. This single-paper rate is a
rough planning input, not a general throughput claim. The earlier approximately
447-chunk estimate used whole-text lengths rather than exact packing; replace it
with CPU-preflight counts. Retain uncertainty about longer streams and repair
frequency. Do not label historical A10G timings as A10 measurements. Record the
estimate and hard accounting mechanism. If projected or actual usage exceeds the
ceiling, stop visibly with preserved evidence; do not shrink the sample or alter
settings. Report the concrete additional capacity needed rather than retrying
indefinitely.

Automatic Modal retries are zero. Allow at most three explicitly recorded fresh
allocation attempts per shard only after a documented wrong-GPU rejection before
weights with zero model calls, stopping each failed App before the next. If actual
A10 cannot be secured, report the hardware blocker. Do not substitute another GPU,
change numerical precision, or replay started inference to get a preferred result.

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
