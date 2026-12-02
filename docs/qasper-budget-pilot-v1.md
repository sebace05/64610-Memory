# Qasper v2 budget pilot: revision 2 execution handoff

Study: `qasper-v2-budget-pilot-v2`. The owner approved two original questions per
article after the three-question design could not fill the long stratum. Revision
1 shortage reports and source archives remain preserved; no inference occurred
under that design. Each article now supplies the earliest and latest eligible
questions with evidence in both source halves. The 2/3/3 article strata and all
model, memory, scoring, and aggregate spending limits are unchanged. This handoff prepares software only. No Modal
compute or stock-model inference was launched for implementation. The older agent
prompt's execution wording does not grant authority. Start paid work only after a
separate owner instruction, recorded in `authority.json`.

## Fixed protocol and schemas

`game_memory.qasper_budget_pilot.PilotConfig` is immutable. Its serialized settings
are exact-match guarded. The schema is
[`qasper-budget-pilot-v1.schema.json`](qasper-budget-pilot-v1.schema.json); preparation
copies it to `schemas.json` and snapshots this guide and the current source/tests.
The full-evaluation loader still requires 200 questions / 148 contexts and its
2048 notebook / 5120 output / 32768 context defaults are unchanged.

All pilot arms use stock pinned Qwen3-4B-Instruct-2507, FP16, actual A10, seed 0,
greedy decoding, one beam and batch size one. Budgets are 2048/4096/8192; source
chunks are 2048; writer and repair caps are 10240; reader cap is 128; complete
context cap is 65536. Existing v2 prompts, strict canonical JSON, one repair and
exact previous-valid-state fallback are reused. Only the numerical allowance
changes between main writer arms. Every actual request reserves its complete
output cap and fails on overflow. No input padding is used.

Preparation verifies `model_runtime.TRAIN_SHA` before parsing original QASPER
v0.3 training JSON. It rejects the curated three-paper source. The execution preparation located and verified the cached training JSON at
`artifacts/paper-memory-v1/qasper-train-v0.3.json` and retrieved the exact pinned
tokenizer from its public model snapshot. Their hashes are retained in the
attempt asset/source receipts. Initial implementation had not located those
assets; that earlier limitation has been resolved. If the
training JSON must be fetched, obtain the official v0.3 archive identified in the
[pinned source declaration](https://huggingface.co/datasets/allenai/qasper/blob/7bde7e4a9f805bed6c6e79e664c37057263dbc1d/qasper.py),
then let the loader verify the extracted bytes. Fetching data does not require
weights or a paid worker.

The sampler scans sorted eligible IDs with `random.Random(0)`, shuffles separately
inside the fixed 2/3/3 length strata, and freezes eight articles and 16 original
questions. Selection is conservative: every annotator must supply one short
extractive span supported by one unambiguous body paragraph. Nested literal
variants in the same paragraph can be aliases; disjoint variants are rejected as
conflicting. Multiple required spans are rejected. Duplicate normalized questions
and answer sets are excluded, including across selected articles. Questions that explicitly request Table/Figure information are conservatively
excluded. An incidental visual reference elsewhere in a supporting body paragraph
does not disqualify a fact explicitly stated in that paragraph. Unselected
calibration candidate pools do not establish prior development use. This
`original-single-span-body-v2` eligibility correction precedes all inference;
the initial shortage and prior source archive are preserved. Earliest/latest selection uses answer token offsets, with
original question-ID ties, and requires evidence in both source halves. A
shortage writes `sample.json` before failing; it cannot create a runnable package.

Overlap checks use explicit historical IDs, normalized titles and 200-character
normalized paragraph anchors. Historical guides, curated source and available
selection/paper/input/development metadata contribute a hashed exclusion inventory.
Unavailable original benchmark article IDs leave residual uncertainty. This is a
targeted training retention pilot, not a full-benchmark performance estimate.

A prepared directory contains exclusive, hash-sealed files:

- `inference.json`: identity, settings, tokenizer hashes, lossless sources/chunks,
  per-budget contiguous suffixes, original question text without labels, and
  physical jobs. Each job identifies parent sweep, article, budget (or shared
  reference), format/condition and update or question index.
- `sample.json`: eligible pool, exclusions, shortage, selected IDs, original
  aliases, evidence character/token offsets and chunk indices. This private
  analysis file is never used to construct writer messages.
- Original training JSON, benchmark JSONL, pinned upstream reader config,
  tokenizer/source provenance, `preflight.json`, `schemas.json`, `source.zip` and
  `manifest.json`. Existing directories/settings are never overwritten.

`source.zip` includes the current uncommitted cleanup. Do not modify implementation
or tests after preparing a real study. Any source change needs fresh preparation.
The manifest verifies original training bytes, rendered selected sources and
original questions/aliases as well as archived/current source hashes.

## Local preparation and checks

Run from the repository root with its existing virtual environment. No new
packages are needed for software fixtures; real tokenization needs the existing
pinned model requirements and an offline snapshot under `snapshots/REVISION`.

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
.venv/bin/python -m game_memory.qasper_budget_pilot --help
.venv/bin/python -m game_memory.qasper_pilot_execution --help
.venv/bin/python -m game_memory.qasper_budget_pilot prepare \
  PATH_TO/qasper-train-v0.3.json \
  data/longbench-qasper-memory-a10-v1/qasper.jsonl \
  data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json \
  artifacts/qasper-budget-pilot/attempt-NEW/prepared \
  PATH_TO/snapshots/cdbee75f17c01a7cc42f958dc650907174af0554
```

Preflight checks real-tokenizer source/chunk/tail lengths and conservative formatted
writer/repair/reader envelopes, including output reservations. Those envelopes
are preparation bounds, not actual-A10 gates; actual generated requests are
checked again without truncation. All three budgets require fresh main chains.

## Separate authorized technical stage

The following commands are future execution commands. Use one controller and the
existing reviewed Modal image/cache/results volumes, never a new account or an
unbudgeted coordinator. No free credits are assumed. Keep the entire attempt
under one `execution.json` and `cost/` parent; do not initialize separate parents
per budget or phase, or initialize a new parent to replenish spent money. An
exclusive binding beside the prepared package prevents a second controller root
from opening another ledger for that parent.

After a separate owner instruction, `authority.json` records that actual text,
`"ceiling_dollars": 15` and `"plan_dollars": 13`. It grants no inference authority
merely by appearing in this guide. `rates.json` must contain current execution-time
`checked_utc`, published `source`, actual `verification`, and decimal-string
`a10_per_second`, `cpu_core_per_second`, `gib_per_second`. Recheck published rates
at execution time. `extras.json` explicitly bounds dollar costs for `build_cpu`,
`storage`, `egress`, `other_preparation`, and `cleanup`, even when some are zero.
Include attributable storage retained after worker shutdown; bound its lifetime
and later cleanup. Archive billing receipts and record higher bills through
`qasper_pilot_cost.settle(..., actual_microdollars=...)`. Do not assume build or
failed allocation costs are zero.

```sh
.venv/bin/python -m game_memory.qasper_pilot_execution init \
  STUDY_ROOT PREPARED_PACKAGE AUTHORITY.json
.venv/bin/python -m game_memory.qasper_pilot_execution packet STUDY_ROOT technical-000 \
  --technical --rates RATES.json --extras EXTRAS.json --seconds 3600 \
  --tokenizer-path PATH_TO_PINNED_TOKENIZER_SNAPSHOT
.venv/bin/python -m game_memory.qasper_pilot_execution launch STUDY_ROOT/technical-000
```

Packet construction is local. It reserves worst-case costs before launching and
rejects aggregate plans above $13, retaining $2 of the $15 hard allowance. The
technical aggregate limit is initially $2 and 3600 GPU-worker seconds, included in the same
parent. An explicit later user instruction to exceed budgets can be recorded with
`qasper_pilot_cost.amend_limits`: append the exact instruction and increased finite
limits to the same ledger. The original parent, all charges and every prior event
remain unchanged. Reservations and full-design projections then use the amended
limits; ordinary inference authorization cannot amend them. The ledger holds the full envelope before launch. After an App is verified
stopped with zero containers, it charges the conservative reservation-to-shutdown
wall-time bound plus every reserved nonworker extra (or a larger observed bill).
Legacy full-envelope settlements are corrected through appended proof-backed
reconciliation entries; original records are retained. This can stop the design early;
it never reallocates the contingency to unfinished conditions. Prepare explicit
extra-cost bounds conservatively. A pre-weight AWS A10G rejection motivated a frozen controller-only accounting
repair. The workspace rejected an OCI provider hint before Function creation;
subsequent attempts use the default allocator with actual A10 verification still
mandatory. A verified service lifecycle stop timestamp bounds billing when
observation happens later. Each controller recovery retains a frozen source
archive and the unchanged parent/sample/settings identity.
The parent manifest, sample, prompts and single spending ledger stay fixed.
The operator must monitor actual incremental
billing; code cannot guarantee provider charges stay below a nominal ceiling.

Technical inputs are selected by metadata from separate nonoverlapping original
training articles. They include both complete 8192-budget writer chains, near-8192
prose/JSON previous-note fit probes seeded exclusively with training text, and a
natural full reader at least as long as the largest main full-reader prompt. Both
formats also receive unscored repair-context fit requests with near-8192 previous
notes and a 10240-token training-text rejected candidate, reserving another 10240
output tokens. These fit probes test actual larger repair inputs without requiring
a model to reject a candidate spontaneously.
Seeded probes are explicitly fit-only, unscored, and cannot initialize main
notebooks. The initial technical finish margin reserves two 10240-token outputs
at a provisional 10 tokens/sec plus 120 seconds. This provisional envelope is not
measured fit evidence: a hard timeout is retained as an unknown failure. Subsequent technical shards use
audited actual throughput and saving overhead, reserving two full outputs for a
writer update, one full writer output for a repair-fit request, and 128 output
tokens for a reader. Each new unit checks its own finish margin; complete units
are audited and reused. The shared full-evaluation runner retains its default
fixed-deadline behavior. If setup
cannot finish under its aggregate limits, stop. Do not enlarge the setup budget.

Collect the namespace separately from a worker receipt (units are shared across
serial workers), then generate gates from real audited evidence:

```sh
.venv/bin/python -m game_memory.qasper_pilot_execution collect-units \
  STUDY_ROOT/technical-000 NEW_TECHNICAL_COLLECTION
.venv/bin/python -m game_memory.qasper_pilot_execution gates \
  STUDY_ROOT NEW_TECHNICAL_COLLECTION/units PATH_TO_PINNED_TOKENIZER_SNAPSHOT
.venv/bin/python -m game_memory.qasper_pilot_execution project \
  STUDY_ROOT RATES.json EXTRAS.json
```

Gates require complete raw technical units, actual pinned FP16 A10 model/runtime,
independent tokenizer recounts, positive measured timings and CUDA peaks, both
near-budget writer and repair-context probes, and reconciled technical charges/shutdown evidence.
Timing projections use separate observed seconds-per-output-token maxima for
writers/repairs and readers. A short reader answer includes substantial prefill
time and must not define writer decode throughput. Both purpose-specific bounds
retain the full output caps and 1.5x margin, including a full repair per write.
No fixture path generates real passed gates. Projection charges every remaining
update for a full-cap write plus full-cap repair, uses conservative measured
throughput, and includes startup, finish/save margins and extras for every shard.
The main finish margin is recalculated from two full 10240-token outputs, the
slowest observed seconds/token, a 1.5 factor, measured unit overhead and cleanup;
it does not retain the old 780-second constant. A measurement cannot guarantee a
future worst-case latency: retain hard timeouts and partial/unknown records.

Projection files are append-only revisions. If the complete fixed design fails
the $13 work test, stop with its estimate. Do not shrink the sample, drop a budget,
reuse old 2048 results, retune prompts or authorize a larger bill. Completion
within $15 is not promised.

## Main shards, observation and recovery

Only after audited technical gates and a fitting projection:

```sh
.venv/bin/python -m game_memory.qasper_pilot_execution packet STUDY_ROOT main-000 \
  --rates RATES.json --extras EXTRAS.json --seconds 7200 \
  --tokenizer-path PATH_TO_PINNED_TOKENIZER_SNAPSHOT
.venv/bin/python -m game_memory.qasper_pilot_execution launch STUDY_ROOT/main-000
.venv/bin/python -m game_memory.qasper_pilot_execution ledger STUDY_ROOT
.venv/bin/python -m game_memory.qasper_pilot_execution status STUDY_ROOT/main-000
.venv/bin/python -m game_memory.qasper_pilot_execution collect STUDY_ROOT/main-000
.venv/bin/python -m game_memory.qasper_pilot_execution collect-units \
  STUDY_ROOT/main-000 NEW_MAIN_COLLECTION
```

Each shard loads weights once, runs serially and audits completed units before
reuse. The first article's budgets are 8192,4096,2048; subsequent articles rotate
that order, with alternating first format. Article comparisons are interleaved.
Notebooks reset per article, format and budget; final notes serve two fresh
question readers. Full/no-context results are physical shared references, once
per question. If C is the source-chunk total, calls are 6C+176 before repairs and
at most 12C+176. There are 32 shared reference reader calls, referenced at every budget.

Before each additional shard, collect the latest complete namespace and rerun
`project`; it audits remaining coverage and considers already committed costs.
Use a fresh packet name. No loop automatically retries or expands this design.
Once coverage is complete, proceed to audit/report, never a full benchmark.

On a local observer/network interruption, reattach the *same saved child*:

```sh
.venv/bin/python -m game_memory.qasper_pilot_execution observe STUDY_ROOT/main-000
```

No call reference means unknown submission: inspect preserved App/submission
records and stop; never submit again. `shutdown PACKET` explicitly stops and
verifies stopped state plus zero runners, running inputs and backlog. It does not
release costs without reconciliation. After exceptional shutdown/collection,
`observe` can reobserve the same saved call and reconcile; pending reservations
block every new launch. A worker error propagates its original failure, with
cleanup errors attached. Startup streams and controller exit status are retained.

Inference retries are zero, max containers and inputs are one, and requests commit
before generation. Provider preemption can restart execution independently of
ordinary retries. The durable exclusive worker entry and unit directories make
such restarts fail closed; incomplete/unknown requests are never silently
regenerated. Completed units are replay-audited against exact prompts,
predecessors, budget and parent identity. Do not delete partial unit directories.
An unresolved unit stops the sweep and remains a missing outcome.

## Audit, report and diagnosis

```sh
.venv/bin/python -m game_memory.qasper_budget_pilot audit \
  PREPARED_PACKAGE NEW_MAIN_COLLECTION/units
.venv/bin/python -m game_memory.qasper_budget_pilot report \
  PREPARED_PACKAGE NEW_MAIN_COLLECTION/units NEW_REPORT --ledger STUDY_ROOT/cost
```

Reports preserve exact planned/completed/missing/partial/blocked coverage and
unknown physical requests. Partial rows remain available; aggregate scores never
use shorter denominators. Reports include unchanged alias-max QA F1 and normalized
EM with descriptive intervals, paired changes from fresh 2048, JSON-minus-prose at each budget, rejections,
repairs, fallback staleness, utilization, output-cap hits, measured tokens/time,
peak allocation and parent spending. Reference calls/tokens/time and measured generation dollar costs are separate;
unpriced references remain explicit when worker receipts are missing. Shared
startup/storage costs remain unallocated. Whole articles are resampled inside their length strata,
keeping all questions/arms together, for 10000 draws with seed 0. Intervals are
descriptive given eight development articles.

Every notebook state and preceding state is exported in the complete chain.
Literal-presence hints identify possible omissions, later losses, stale fallbacks
and reader errors; wording/label review stays explicitly pending. Inspect the
entire chain and original source before making semantic diagnoses. These hints
never change scores or labels. No optimum or automatic budget winner is selected.

## Unverified at implementation handoff

Actual training eligibility and the fixed sample; pinned Qwen tokenizer/format
bounds; current Modal rates/access/image/cache compatibility; actual A10/FP16
65536-context and near-8192-notebook fit; primary-plus-repair latency, startup,
saving, peak CUDA allocation, provider interruption behavior and complete-sweep
cost. Optional tiny-model tests, when skipped for absent Torch/Transformers, do
not establish any of these. No real gates, prediction results or paid usage were
created by implementation.
