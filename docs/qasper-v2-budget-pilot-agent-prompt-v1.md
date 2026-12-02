# Qasper v2 memory budget pilot agent prompt

Implement and run a small development pilot to study how notebook capacity changes
prose/JSON factual retention, question answering, update failures, and cost. Its
purpose is to inform a later full evaluation. This assignment stops after the
pilot report; it does not authorize the 200-question benchmark, fine-tuning,
other models, extra budgets, or another prompt search.

This is an execution handoff, not a launch triggered by writing or reading this
file. Begin Modal execution only when the owner explicitly assigns this prompt
to be run. Record that instruction with the study. The owner has specified the
existing Modal workspace/cache and permits paid usage if credits are exhausted,
within **$15 total additional Modal usage for this assignment**. Do not request
repeated launch permission within that expressly assigned scope. Do not infer
execution authority from an old study, old GPU authorization, or old free credits.

## Read and extend the current code

Use the existing isolated checkout. Read `AGENTS.md`, `README.md`,
`game_memory/longbench_qasper.py`, `paper_memory.py`, `memory.py`,
`transformers_model.py`, `evaluation_io.py`, `model_runtime.py`, and
`longbench_qasper_modal.py`, plus their current tests. Use `.venv/bin/python`.
Preserve the uncommitted cleanup, unrelated work, datasets, and historical evidence.
Do not reset/pull over this checkout, create a worktree, or restore retired runners.
The revised code is not necessarily present in a remote clone yet.

Create a fresh study identity `qasper-v2-budget-pilot-v1`. Snapshot its source,
requirements, data, renderer, sample, prompts, settings, jobs, and authority before
pilot predictions. Reuse current writers, validation, backend, ledger, scorer,
and shutdown helpers. Add only the pilot-specific loader, immutable configuration,
paired budget scheduling, shared cost accounting, and reporting this study needs.

The current CLI is not a ready-made sweep: its real loader requires all 200
LongBench rows, settings use module constants, and resource reservations are tied
to one manifest. Implement a clearly versioned training-pilot path without
weakening the original loader, manifest guards, or full-evaluation defaults. Do
not use fixture flags or `real=False` to bypass real-data checks: the pilot needs
its own verified real-source identity and exact sample coverage. Do
not monkey-patch module globals, edit a budget between jobs, fabricate gates,
or give each budget an independent copy of the spending allowance. Use frozen
per-job budget values under one immutable parent sweep identity. State and unit
IDs must distinguish article, format, and notebook budget during execution,
resumption, auditing, and reporting.

## Fixed model and limits

- Stock `Qwen/Qwen3-4B-Instruct-2507`, model/tokenizer revision
  `cdbee75f17c01a7cc42f958dc650907174af0554`; no training or adapters.
- Actual NVIDIA A10, FP16, greedy decoding, one beam, seed 0, batch size one.
  Keep the explicit backend generation settings and fresh requests. Verify the
  device before weights; do not substitute A10G or mix GPU types.
- Notebook allowances: **2,048, 4,096, and 8,192 Qwen tokens**, for both prose
  and JSON. Count complete stored renderings, including keys, punctuation,
  whitespace, and any stored plans.
- Source chunks: **2,048 Qwen tokens**, identical lossless chunks in every arm,
  source order, no overlap, and exact concatenation to the article.
- Writer/repair generation cap: **10,240 newly generated tokens per call**,
  common to all budgets and formats. The existing 5,120 cap cannot provide full
  generation capacity for an 8,192-token notebook. This is an execution cap, not
  extra persistent memory or a scratchpad.
- Complete context limit: **65,536 tokens**, common to all arms, subject to
  actual tokenizer/model and A10 fit checks. Reserve the output cap in every
  actual request, including repairs. This is a maximum; do not pad inputs to it.
- Reader generation cap: **128 new tokens**, common to every condition.
- Use the current writer v2 instruction, numerical allowance, readable verbatim
  sections, cumulative-retention wording, and current format instructions.
  Use the current common reader with the completeness instruction. Change only
  the declared notebook allowance between budget arms.
- Keep strict JSON parsing/canonicalization and one repair followed by exact
  previous-valid-notebook fallback. Never truncate candidates, repair facts in
  Python, add a schema, enable constrained decoding, or add prompt-specific
  hints after observing pilot answers. Rejections and fallbacks are outcomes.

The 2,048 arm must run fresh under these same v2 prompts and common generation/
context settings. Do not reuse v1 benchmark answers or notes as a matched baseline.
Do not compare an old 5,120-output-cap arm with a new larger-cap arm and attribute
the difference solely to storage. New full evaluations informed by this pilot
should retain these common settings or explicitly document another protocol change.

## Development sample and questions

Use **8 distinct QASPER v0.3 training articles with 3 original factual questions
each: 24 questions**, shared by every arm. Use training data rather than a subset
of the 200 benchmark questions to choose the operating point. This is a targeted
retention pilot, not an estimate of full LongBench performance.

Find and verify the existing cached training JSON first. Its expected SHA-256 is
`9458bfe76074a8fa8d1685af02bcc73537aa6d338ad20591dfaff1946bc88bf4`.
If missing, fetch the [official v0.3 training archive](https://huggingface.co/datasets/allenai/qasper/blob/7bde7e4a9f805bed6c6e79e664c37057263dbc1d/qasper.py) on CPU and verify the
extracted training JSON against that identity. Preserve attribution and source
metadata. Do not substitute the old curated three-paper file for the full pool.

Exclude prior pilot/calibration IDs `1611.02550`, `1701.08118`, `1707.06939`,
`2003.05377`, `1910.03814`, and `1912.05066`. Also exclude every known prior
development article and any overlap with the released LongBench contexts, using
available original IDs, normalized titles, and sufficiently long body-text anchors.
Record overlap checks and their limitations; unavailable original benchmark paper
IDs are not proof of no overlap.

Use one frozen article renderer, reusing the current title/abstract/body helper
where suitable. Do not reconstruct absent tables/formulas or add gold evidence
annotations. Count every renderer marker in source length and all arm inputs.

Select with the actual pinned tokenizer and seed 0 from sorted eligible IDs:

- 2 articles with source length 2,049–4,096 tokens.
- 3 articles with source length 4,097–8,192 tokens.
- 3 articles with source length 8,193–12,288 tokens.

For eligibility, require at least three original answerable single-extractive-span
questions with distinct normalized answer sets and unambiguous body evidence
containing the answer. Deduplicate normalized question text as well.
Keep spans short: at most 100 characters and 15 whitespace-delimited words.
Exclude conflicting answer types, unsupported/table-dependent answers, and
duplicate question/fact pairs. Do not rewrite questions or create aliases from
model outputs. Freeze eligible source-provided aliases before inference; a list
of multiple required spans must not be treated as interchangeable answer aliases.

Each article must supply evidence in both source halves. Choose the earliest
eligible evidence question, the latest eligible evidence question with a distinct
fact, then the remaining distinct-fact question closest to the article midpoint;
break ties by original question ID. Record supporting evidence offsets and chunk
indices privately for analysis. These annotations and questions never enter
writer inputs. This avoids another pilot testing only first-chunk facts.

Save the eligible pool, exclusions, selection seed, exact article/question IDs,
aliases, source bytes, lengths, chunks, and evidence positions before predictions.
If a stratum cannot be filled under these rules, report it before inference;
do not silently change the sample or choose replacements based on predictions.

## Paired conditions and economical scheduling

For every article and each budget, build independent fresh prose and JSON
notebooks through the entire article. Reset state between articles, formats,
and budgets. The final saved notebook is shared across that article's three
questions; readers never update notebooks or see earlier raw chunks.

At each budget, evaluate final prose, final JSON, and the exact recent contiguous
article suffix fitting that budget. Also evaluate full article and no context.
Full-article and no-context requests do not depend on notebook budget: run each
once per question under the common reader settings and reference those same
physical results in every budget comparison. Do not triple-count their calls,
cost, or statistical independence. Do not reuse old v1 predictions. The suffix
control may equal the full article for a roomy budget; report that fact.

Freeze job order using only input metadata. Start the first article with budget
order 8,192, 4,096, 2,048, then rotate that order across subsequent articles to
balance timing/order effects. Alternate which format runs first across articles.
Interleave complete article comparisons rather than spending the whole
allowance on one budget first. Reuse loaded weights within bounded serial shards.

If C is the exact total source-chunk count across the 8 selected articles,
scheduled main writes are **6C**, with at most **6C additional repair calls**.
There are **264 primary reader calls**: 24 questions × (3 budget-dependent
conditions × 3 budgets + 2 shared references). Thus the main workload is
**6C + 264** calls before repairs, at most **12C + 264** with one repair each.
Count technical setup calls separately. Do not add exact-prompt repeats or
additional grading-model calls to this small pilot.

## Modal funding and one aggregate ceiling

Use the existing authenticated workspace, reviewed image, and cached assets after
verifying access and identity. Never print credentials. The owner reports that
the monthly $30 credit has been used: do not assume another $15 in free credit.
Available credits may offset usage; paid usage is permitted within the same cap.
Do not change plans, buy credits, or enable an unbounded top-up.

The ceiling is **$15 nominal incremental Modal usage for the entire assignment**,
including preparation/build work, startup, failed allocations, technical checks,
all budgets/formats, CPU/RAM, storage/egress attributable to this work, and cleanup.
It is not $15 per budget, phase, worker, or retry. Maintain one durable parent
study cost ledger with condition-specific identities beneath it.

Plan at most **$13 of projected work**, leaving **$2 of the $15 ceiling for
uncertainty and shutdown**. Technical GPU checks have a sublimit of **one aggregate
GPU-worker hour and $2**, counted inside the work/total ceilings. Show remaining
headroom before every launch and reserve worst-case bounded allocation costs.
Never spend the contingency simply because another budget has not finished.

Recheck [published Modal rates](https://modal.com/pricing) and the actual requested resources at execution time.
For orientation, rates checked November 30, 2026 imply approximately **$1.55 per
worker hour** for one A10 plus 4 CPU cores and 32 GiB RAM, before separate CPU
jobs, storage, egress, or any coordinator. This is a planning calculation, not
measured pilot cost or a completion guarantee. Prefer local/off-GPU preparation
and analysis; do not introduce an always-on paid coordinator for this pilot
without including its cost and demonstrating it is needed.

First run bounded technical checks on separate training material excluded from
the 8 selected articles. Choose setup input IDs by metadata before generation,
exercising both v2 writers, the largest allowance,
the common reader, actual long-input fit, and usage/failure accounting. Validate
repair/fallback mechanics with software fixtures; ordinary model rejection or
wrong answers are not technical reasons to tune the prompt or exclude an arm.
Measure v2 generation and end-to-end throughput. Do not use setup answers to
select prompts. Project the entire fixed sweep, including repair uncertainty,
larger-note rewriting, startup and save overhead, before starting main predictions.
If a natural training input cannot exercise a required length, a documented
training-text concatenation may serve as a fit-only fixture; never score it as
a normal QA example or substitute it for one of the 8 selected articles.

If the full sweep is not credibly within the work allowance, stop with the
projection and concrete blocker. Do not silently shrink the sample, omit 2,048,
drop a format/budget, switch hardware, or increase spending. The 8-article size
is a frugal starting design, not a promise that it will fit $15. Any redesign
must be made explicit and frozen before a newly assigned run.

## Technical gates and recovery

Implement and test parameterized budget/sample configuration, leakage prevention,
reset and notebook reuse, source/tail token limits, prompt identity, shared
reference accounting, paired coverage, aggregate-dollar reservations, failure
preservation, and resumed-unit identity. Run the complete offline suite. Skipped
local Torch tests do not establish A10 readiness. CPU-tokenizer preflight must
check every planned actual prompt/bound and output reservation without truncation.
Generate technical gates from preserved, audited evidence for these exact
settings; do not manually label an untested configuration as passed.

Use one actual A10 worker at a time, zero configured inference retries, bounded
shards no longer than two worker hours, and durable inputs before generation.
Recalculate soft-stop/finish/save margins for the 10,240-token cap: do not retain
the old 780-second margin without checking the longest write-plus-repair unit.
Stop starting new units early enough to finish and commit the current unit.

As described in [Modal's preemption documentation](https://modal.com/docs/guide/preemption), provider preemption may restart a Function independently of ordinary retry
settings. Verify behavior for the pinned SDK/platform and guard started requests
with durable exclusive identities. A lost acknowledgement or output is unknown,
not unstarted. Never silently replay started inference. Preserve partial calls
and charges. An observer/network interruption must retain and reobserve its saved
child rather than cancel a healthy GPU or submit a duplicate.

Only a proved wrong-GPU rejection before weights, with zero model calls, may
receive up to three explicitly recorded fresh allocation attempts within the
same remaining budget; stop and verify each owned App before another attempt.
Otherwise stop visibly on infrastructure failures. Reuse completed units only
after checking manifests, predecessor state, raw traces, and completion hashes.
Verify stopped Apps and zero running containers before releasing reservations.
Keep unknown usage conservative rather than assigning zero. Do analysis off GPU.

## Report and decision support

Deliver an immutable manifest, selection/provenance record, exact runnable
commands, source/runtime pins, complete raw requests/responses, rejected
candidates, repairs, accepted notebooks after every update, error/exit records,
token recounts, actual resource reservations/reconciliation, and shutdown proof.
Store raw evidence durably outside ephemeral containers. Prepare compact reports
and an evidence bundle suitable for later GitHub inclusion; do not push or
force-add all local artifacts as part of this assignment.

Report, with exact per-cell coverage:

- QA F1 and normalized exact match for every budget/condition, per-article results,
  and paired changes from the fresh 2,048 baseline within each format.
- JSON-minus-prose F1 at each budget and its change relative to 2,048. Compute
  paired differences directly, not by comparing whether separate intervals cross zero.
- Descriptive paired 95% bootstrap intervals: 10,000 resamples, seed 0, resampling
  whole articles within the fixed length strata. Keep all questions, budgets,
  and conditions for an article together. Eight articles provide limited precision;
  do not treat 24 questions or repeated controls as independent articles.
- Attempted/rejected updates by reason, repairs/accepted repairs, verbatim
  repeated repairs, fallbacks, last accepted chunk, trailing fallbacks, notebook
  sizes/utilization, and output-cap hits. Acceptance and length are not factual
  coverage. A roomy allowance that is unused does not establish a capacity effect.
- Actual input/output tokens and generation time by budget/format/purpose, shared
  reference costs separately, total worker/end-to-end time, peak CUDA allocation,
  and nominal dollars versus credits/cash where available. Shared allocation
  overhead is not a measured independent end-to-end cost for each arm.

Inspect complete update chains for a frozen diagnostic sample: first four
question IDs with any prose/JSON disagreement and first four with any within-format
budget disagreement, deduplicated. Use source/evidence and all relevant saved
snapshots to distinguish facts never stored, facts later lost, stale fallbacks,
reader errors on sufficient notes, and label/wording issues. Keep these agent
judgments separate from unchanged scores; add no aliases after predictions.

Compare the accuracy/retention/cost tradeoff and recommend which budget(s) merit
the later full evaluation, with uncertainty. Do not choose a budget merely because
it maximizes a preferred format's lead, claim an optimum from 8 articles, or
automatically launch the full benchmark. Single-span training questions and this
length mix do not represent every LongBench question type. V2 also follows prior
benchmark inspection, so later results on that same benchmark are adaptive
follow-ups rather than independent held-out confirmation.

If spending or infrastructure stops the run early, retain every planned ID,
finished unit, missing cell, failure, and charge. Label partial results explicitly;
do not silently reduce denominators or release a complete-sweep claim. Stop after
the pilot report and verified shutdown.

## Source references

- [Current repository workflow](../README.md).
- [Official QASPER v0.3 source declaration](https://huggingface.co/datasets/allenai/qasper/blob/7bde7e4a9f805bed6c6e79e664c37057263dbc1d/qasper.py).
- [Pinned model family documentation](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507).
- [Modal resource pricing](https://modal.com/pricing), checked November 30, 2026.
- [Modal preemption behavior](https://modal.com/docs/guide/preemption).
