# LongBench Qasper memory evaluation

The current measured checkpoint uses **v4 automatically checked notebook writers
and the v2 reader** at 2,048 Qwen tokens. It covers the complete LongBench v1
Qasper release (200 questions across 148 exact contexts), 40 fresh QASPER
training articles, and the eight original development articles.
The stock model is `Qwen/Qwen3-4B-Instruct-2507`, pinned to
`cdbee75f17c01a7cc42f958dc650907174af0554`, with FP16, greedy decoding,
seed 0 and verified NVIDIA A10 hardware.
[Results, qualitative examples, figure and execution flow](docs/qasper-checked-writer-results-2026-12-01.md)

A separate [reader LoRA and evidence-gate pilot](docs/qasper-reader-finetune-v1.md)
compares stock Qwen, passage-only LoRA, and passage-plus-notebook LoRA on the
local RTX 5070 Ti. On 20 fresh QASPER development papers, the mixed reader
abstained on only 7/20 missing prose notes and 8/20 missing JSON notes. It
failed the prespecified gate, so reader feedback is not qualified to train the
writer. The v4 writer chains, reviewed gate pairs, raw predictions, and the
failed stock report assembly with its audited recovery are retained.

A [writer-first LoRA pilot](docs/qasper-writer-finetune-v1.md) tested
source-checked writer corrections on the local GPU and audited complete
held-out notebook chains. This small adapter did not improve the checked
fact retention and lost one stock JSON fact. A subsequent exploratory
[reader retraining pilot on its final notes](docs/qasper-reader-new-writer-v2.md)
tests whether more checked no-answer examples improve the reader; it does
not qualify the writer adapter or reader feedback for writer training.
The [matched 512/1,024/2,048-token retraining test](docs/qasper-budget-retrained-v1.md)
trains separate writer and reader adapters for the two shorter note limits
and compares all three limits with stock writer plus stock reader.

The reader fine-tuning pipeline now has a GPU regression checkpoint. A LoRA
adapter trained on 20 reviewed rows and reproduced every generated token on
32 inputs after reload. The row audit and held-out errors identify which
matched notebook examples the larger reader pilot needs.
[Reader training verification, audited rows and adapter](docs/qasper-reader-finetuning-verification-2026-12-03.md)

The [writer preference pilot workflow](docs/qasper-writer-preference-workflow.md)
defines the offline checks, subagent assignments and stopping rules for deciding
whether to collect same-prompt writer edits for fine-tuning.

On 24 additional papers (78 questions), the fixed reader scored 45.2% grounded
QA with a question-blind source-copy writer, 39.8% with current v4 prose and
46.7% with the most recent 2,048 source tokens. Copy notes retained sufficient
evidence for 49 of 62 answerable questions, and the reader answered 25 of those
correctly. The comparison supports a reader-training pilot while retaining v4
and recent text as baselines.
[Full source-copy diagnosis](docs/qasper-source-copy-results-2026-12-02.md) ·
[Three-page research brief](output/pdf/qasper-source-copy-results.pdf)

Showing the writer every question for its paper improved token F1 by 8.01 points on
40 development papers and changed it by −1.02 points on 12 fresh papers. In a
second masked review of 33 incomplete notes, inserting a missing source statement
yielded 28 correct answers. A matched unrelated insertion yielded zero.
[All-questions diagnosis and recommendations](docs/qasper-all-questions-results-2026-12-02.md) ·
[Three-page presentation brief](output/pdf/qasper-notebook-diagnosis.pdf)

Showing the writer one of two questions per paper raised F1 on that question from
26.64 to 34.39 and lowered F1 on the other from 23.29 to 17.84. On the original
blind notebooks, 33 source-answerable cases had incomplete evidence and the reader
missed another 30 despite sufficient evidence. Counts include both notebook formats.
[Question-aware evaluation and tuning recommendation](docs/qasper-question-aware-writer-2026-12-02.md)

On 40 QASPER training papers, removing “compact” from the writer prompt scored
23.51 notebook QA F1 against 24.96 for v4. All 13 measured v4 phrase losses
fit back into their rewritten notes with at least 1,114 tokens still free.
The guarded writer preserved prior entries but captured fewer new answer phrases.
[Writer reliability pilot](docs/qasper-writer-reliability-2026-12-02.md)

On the identical v4 notes, stock Qwen scored 24.96 F1 and a QASPER-fine-tuned
LED scored 10.09. [Reader comparison](docs/qasper-finetuned-reader-results-2026-12-02.md)

The released v4 study is `longbench-qasper-release-checked-v4`. Its root Modal
entry point is `.venv/bin/python -m game_memory.qasper_release_v4 run PREPARED_DIRECTORY`.
The `prepare` action freezes the source, data and settings. The `report` action
audits the raw units and scores them locally. The writer sends every complete
draft directly to `check_notebook`. Prose is counted verbatim. JSON is checked
and counted in its canonical stored form. Every rejected draft and fallback
is part of the results. [Release manifest](artifacts/qasper-release-v4/attempt-20261201T2110Z/manifest.json)

## Shared design and v3 protocol

All 200 released questions are grouped into 148 exact article contexts. Independent
prose and JSON writers read each article once in lossless source order. They see
only the previous notebook, next chunk, format instructions, and token allowance;
questions, labels, future chunks, and hidden history stay out of writer requests.
Fresh readers answer from final prose, final JSON, recent contiguous text, the full
article, or no context. A final notebook is reused for questions sharing an article.

Writer v3 states the numerical allowance, asks for cumulative retention for later
factual questions, and supplies notebook and article text verbatim. Its prompt
explicitly grants access to `check_notebook` (`check-notebook-v1`). The writer calls
this CPU tool by emitting `check_notebook` on the first line, followed by the
complete notebook. This is a host-routed text protocol; the backend does not use
native function calling. The host supplies the frozen format and budget and uses
the serving model's tokenizer, without special tokens or a character estimate.

A successful check immediately saves exactly the checked notebook. The header is
removed; prose is otherwise verbatim, and JSON uses the existing strict compact,
sorted-key Unicode renderer. Every stored key, punctuation mark and whitespace
token counts. Failed checks return exact `stored_tokens`, `over_by`, and
`remaining_tokens`, or a syntax reason with no fabricated count. The writer can
revise and call again, with at most three attempts total. Exhaustion retains the
exact previous valid notebook. Tokenizer/transport errors propagate. No text is
clipped and no factual content is automatically repaired. The checker validates
syntax and size; it does not assess factual coverage or correctness.

All calls, feedback, decisions, rejections and fallbacks are preserved and replayed
by the unit audit. Generations remain charged under `memory`/`memory_repair`;
tool checks use no model generation. Preflight reserves space for both revision
transcripts and records the three-call ceiling. Extra revisions can increase
inference cost, so new timing/fit measurements are required before a full run.
The completed budget pilot explicitly retains writer v2 and its one-repair policy.
The common reader adds “Be concise, but include every item requested by the
question.” The pinned upstream template file remains unchanged.

The independent scientific settings in `game_memory/longbench_qasper.py` are:

- `BUDGET = 2048`: whole stored notebook, including punctuation and whitespace.
- `CHUNK = 2048`: maximum new source tokens per update.
- `WRITER_CAP = 5120`: generated tokens per write or repair.
- `READER_CAP = 128`: generated tokens per answer.
- `CONTEXT = 32768`: complete formatted input plus reserved output.

Real counts use the pinned Qwen tokenizer. Overflow raises an error without
truncation. Inference purposes are `reader`, `memory`, and `memory_repair`.
Scoring retains all answers and uses upstream-compatible alias-max English QA F1,
normalized exact match, and whole-context paired bootstrap. This is a comparison
of implemented memory strategies, including compliance and repair, rather than
identical facts rendered in two formats. No performance improvement is established
by this code change. Larger budgets require fresh settings/packages, not edits to
an existing run. The historical character-based `CHUNK_CHARS` pilot is retired.
V3 was designed after inspecting earlier results; evaluating the same benchmark again
is an adaptive follow-up rather than independent held-out confirmation.

## Offline checks and preparation

Use the existing virtual environment. No dependencies were added. The base
`requirements.txt` contains test dependencies; model and Modal requirements remain
separate and pinned. Java, TextWorldExpress, and Py4J are no longer required.

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
.venv/bin/python -m game_memory.longbench_qasper --help
.venv/bin/python -m game_memory.longbench_qasper_modal --help
```

For the optional real-tokenizer test, set `QASPER_TOKENIZER_PATH` to the pinned
local snapshot and run `tests/test_notebook_check.py` with model dependencies
available. The checker was tested **before writer integration**: 28 tests passed,
including the pinned Qwen tokenizer at exact and one-token-over boundaries for
2048/4096/8192. Replaying all 232 historical writer/repair candidates matched all
175 accepts and 57 rejects. The [validation receipt](artifacts/qasper-writer-tool-v3/check-20261201T151946Z/checker-validation-before-integration.json)
records source/tokenizer hashes and every decision. Subsequent real-model runs
measured tool use, fallbacks and QA scores on the original articles and the
larger samples. [Real-model comparison](docs/qasper-checked-writer-results-2026-12-01.md)

CPU-only preparation uses an existing cached tokenizer and creates a fresh package:

```sh
.venv/bin/python -m game_memory.longbench_qasper prepare \
  data/longbench-qasper-memory-a10-v1/qasper.jsonl \
  data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json \
  artifacts/qasper-v3/attempt-NEW/prepared \
  --tokenizer-path PATH_TO_PINNED_TOKENIZER_SNAPSHOT
```

This records exact chunks, tails, prompt bounds, intended jobs, settings, dataset
bytes, and a source snapshot. It loads no weights and launches no Modal worker.
Technical gates start unpassed. Existing directories are never overwritten.

## Execution after separate authorization

Before new test inference, retain actual-A10 development checks for the changed
writers/readers and long-input fit, using non-overlapping training articles.
Old calibrations do not establish v3 tool use, fit or accuracy. Measure writing, repairs,
reading, startup, and saving before projecting the entire fixed workload.

The offline `freeze` command requires reviewed JSON files:

- Technical gates: `passed: true` and `settings_sha256`, the digest of the prepared
  manifest's `settings`. Retain the supporting development evidence separately.
- Estimate: positive finite `writer_seconds_per_update`, `reader_seconds_per_call`,
  `save_seconds_per_unit`, `allocation_overhead_seconds`, `projected_gpu_seconds`.
- Authority: the owner's actual nonempty `instruction`, positive integer
  `total_gpu_seconds`, and `development_gpu_seconds` no greater than the total.
  New preparation does not replenish previously authorized spending.

```sh
.venv/bin/python -m game_memory.longbench_qasper freeze \
  artifacts/qasper-v3/attempt-NEW/prepared \
  artifacts/qasper-v3/attempt-NEW/frozen \
  --technical-gates REVIEWED_GATES.json \
  --estimate MEASURED_ESTIMATE.json \
  --authorization EXECUTION_AUTHORITY.json
```

Real execution uses the Modal command
`primary STUDY_ROOT` uses `STUDY_ROOT/frozen`, runs serial bounded shards, charges
against its explicit resource limits, and collects a report. It requires the
existing reviewed parent image and cache/results volumes in the authenticated
workspace. New-account image/cache provisioning is outside this cleanup.
Install the pinned SDK in the active environment, or supply an existing SDK
location through `MODAL_SDK_SITE_PACKAGES`; there is no fixed laptop SDK path.

Capture startup stdout, stderr, and the original exit status for real commands.
Requests are persisted before inference. Raw responses, rejections, repairs,
fallbacks, usage, timing, unknown outcomes, and partial failures remain recorded.
Completed units are audited before reuse; unknown or interrupted requests are
never automatically replayed. An observer interruption retains the existing child
call and its reservation. Reconcile its receipts before further work. Owned Apps
require stopped-state and zero-container verification. Historical one-off recovery
exceptions are neither active code nor new execution authority.

Read-only reporting writes to a fresh directory:

```sh
.venv/bin/python -m game_memory.longbench_qasper report \
  FROZEN_PACKAGE UNITS_DIRECTORY NEW_REPORT_DIRECTORY
```

## Active code and preserved history

- `longbench_qasper.py`: preparation, version/settings guards, execution, audits, scoring, CLI.
- `checked_paper_memory.py` implements the v3 header and v4 automatic submission protocols. `notebook_check.py` validates the exact stored text.
- `qasper_replication.py` runs the 48-article training comparison and supplies the partition controller. `qasper_release_v4.py` prepares, runs and reports the complete released benchmark.
- `paper_memory.py`: frozen v2 pilot prompts, explicit writer selection and lossless token chunking.
- `memory.py`: strict syntax, canonical JSON, budget validation, repair/fallback.
- `transformers_model.py`: pinned inference and input/output limits.
- `components.py`, `evaluation_io.py`, `model_runtime.py`: contracts, durable ledgers, cached assets.
- `longbench_qasper_modal.py`: packets, serial shards, resource accounting and shutdown.

The retired game, synthetic studies, old paper pilot/calibration, notebook launcher,
and one-off recovery/controllers were verified before removal in
[the pre-cleanup archive](artifacts/current-evaluation-v2-cleanup-v1/20261130T193220Z/source-before.zip).
Its adjacent `inventory.json` contains per-file hashes. Archive SHA-256:
`94595eaafbd0a5d32ad6d444408cb4b83ed9196ab5c7c7a6fdecbaa857cbd58b`.
It includes the pre-existing uncommitted source/test changes and historical guides.
Restore historical source into a separate directory rather than mixing versions.
Existing results, data, handoff archives, and raw traces remain unchanged.
Historical `docs/` files are research records rather than current launch instructions;
see the [completed November 27 comparison](docs/longbench-qasper-results-2026-11-27.md).

## Qasper v2 budget pilot implementation

The separate `qasper-v2-budget-pilot-v2` path (two original questions per article) compares fresh 2048/4096/8192 prose
and JSON notebooks on a verified, stratified QASPER training sample. This completed
pilot uses writer v2. The separate `longbench_qasper prepare` entry point creates
v3 packages, and `qasper_release_v4 prepare` creates v4 packages. The pilot has one parent dollar ledger, shared physical
references, audited resume, measured execution gates and paired article reporting.
See [the implementation handoff](docs/qasper-budget-pilot-v1.md) for schemas,
preparation, guarded execution, collection, recovery and reporting commands.
Implementation does not authorize new Modal compute or stock-model inference.

## Same-article v3 tool development pilot

`game_memory.qasper_tool_pilot` is the separately authorized `qasper-tool-pilot-v1`
follow-up: reuse the completed pilot's exact eight training articles, original
sixteen questions and chunk boundaries; rerun only the 2048 prose/JSON arms.
It uses the production v3 writer/checker and shared durable runner/Modal transport,
while retaining the baseline's 10240 writer cap, 128 reader cap and 65536 context.
The main full-evaluation defaults are unchanged. Fresh notebooks and readers run
under a new namespace and manifest. Original results and ledgers remain intact.
The manifest records three tool attempts, compared with two v2 attempts; report
tool compliance, syntax/overflow feedback, third-attempt acceptances, fallbacks,
complete chains, timing/token usage and paired question scores. This is adaptive
development evidence on reused articles, not independent accuracy confirmation.
Preparation audits the original raw units and snapshots source before launch.
The controller reserves bounded serial workers, commits raw requests, verifies
shutdown, and refuses to replay unknown inference. It allows a retry only for a
proved wrong-GPU rejection before weights with zero delegated calls. A 2700-second
finish margin covers three full outputs using the prior measured writer rate
with a 1.5 factor and saving overhead. The agent-selected operational bound is
21600 aggregate allocation seconds for the fixed 96-unit development workload.
