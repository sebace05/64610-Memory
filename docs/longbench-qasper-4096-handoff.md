# LongBench Qasper 4096 token follow-up handoff

This handoff is for a teammate using **their own Modal account and credits**. The completed 2,048-token evaluation is preserved. The next proposed experiment changes notebook capacity to **4,096 Qwen tokens**, while retaining **2,048-token source chunks** and actual **NVIDIA A10** inference.

**Readiness:** the verified 2,048-token implementation, tests, pinned inputs and evidence are supplied. A fresh-account, versioned 4,096-token launcher still needs implementation and technical validation. There is deliberately no command here that claims the historical recovery controller can launch this new study unchanged. Hand this document to the receiving coding agent; its implementation task is specified below. No 4,096-token model calls have been made.

## Start from a fresh clone

Use branch `codex/long-context-paper-memory` of `https://github.com/sebace05/64610-Memory`:

```sh
git clone --branch codex/long-context-paper-memory https://github.com/sebace05/64610-Memory.git
cd 64610-Memory
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-modal.txt
.venv/bin/python scripts/restore_longbench_qasper_handoff.py --verify-only
.venv/bin/python scripts/restore_longbench_qasper_handoff.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
```

The restore command validates the archive checksum, every transferred file and all existing-file conflicts before writing. Identical files are skipped; conflicting files are never overwritten. It restores only selected `artifacts/` evidence, not archived source over the checkout. Add `--with-raw` to verify and unpack all final request/update traces as well. Java 17 is needed for the existing simulator integration tests; the targeted paper/Qasper fixtures need no GPU:

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q tests/test_longbench_qasper.py tests/test_longbench_qasper_recovery.py tests/test_longbench_qasper_remote.py tests/test_longbench_qasper_handoff.py tests/test_paper_calibration.py
```

The prepared handoff passed **703 tests, 26 skipped** in the originating checkout. The approximately 59 MiB transfer contains 313 selected files, including the complete final raw archive; the restore script also verifies the nested trace inventory with `--with-raw`. The original execution report's 694-test count remains its historical pre-handoff result.

Authenticate locally to the teammate's account:

```sh
.venv/bin/modal setup
.venv/bin/modal token info
```

Verify the intended workspace/profile and credit balance in Modal. Keep tokens and any Hugging Face secrets in the local credential store or Modal Secrets; never commit or copy another person's credentials.

## What the completed baseline establishes

Read [the findings and reliability report](longbench-qasper-results-2026-11-27.md). All 200 questions and 148 exact contexts completed, with 894 writer updates and 1,000 answers. Prose/JSON QA F1 was 35.30/34.35; JSON minus prose was −0.96 percentage points, paired 95% context-bootstrap interval [−5.93, +4.07]. The comparison is inconclusive.

JSON fell back on 138/447 updates versus 19/447 for prose. Of 187 JSON primary rejections, 135 were over budget, 40 malformed and 12 duplicate-key outputs. An offline size check of the saved over-budget primary candidates found JSON minimum/median/maximum 2,054/2,381/3,455 tokens; 124/135 fit 3,072 tokens and all 135 fit 4,096. All 27 over-budget prose candidates also fit 4,096. This motivates the follow-up; it does not predict a new rollout, because changing earlier notes changes later generations.

The same test benchmark and its failure traces have already been inspected. Describe the follow-up as an **exploratory budget comparison**, not an untouched confirmatory test or an independent inference replication. Keep the original scores, failed chains, two authorized interrupted-request recoveries, accounting and shutdown evidence unchanged.

## Receiving agent task

Implement the smallest portable extension needed for a **fresh** `longbench-qasper-memory-a10-b4096-v1` study, run offline checks, then perform the technical gates and primary evaluation only after the account owner supplies the execution authorization below. Preserve the existing 2,048-token implementation and archives. Use the existing checkout; do not reset it or create a worktree.

Read `AGENTS.md`, the findings report, and `docs/longbench-qasper-evaluation-agent-prompt-v2.md`. V2 is the completed 2,048-token specification, not an instruction to resume or rerun that study. This handoff changes only the follow-up's declared allowance/control, study identity and account setup. Do not follow the older v1 prompt or earlier CookingWorld/reader-training launch instructions.

Read the real implementation and its callers before editing:

- `game_memory/longbench_qasper.py`: fixed scientific runner, audit and scoring.
- `game_memory/longbench_qasper_modal.py`: durable packets, hardware guard integration, usage reservations, observation and SDK-only shutdown.
- `game_memory/longbench_qasper_remote.py`: working cloud CPU-to-GPU orchestration pattern; its current `prepare/start` functions are specifically for the old recovery, not this new study.
- `game_memory/longbench_qasper_recovery.py`: historical exceptions only. Do not copy its authorizations into a fresh run.
- `game_memory/paper_calibration.py`, `paper_memory.py`, `memory.py`, `transformers_model.py` and corresponding tests.

Some historical calibration helpers retain A10G constants. Reuse their CPU chunk/tokenizer utilities where appropriate, but route new development inference through the new actual-A10 guard; do not launch a historical calibration script unchanged.

### Implement these portability changes before launch

1. **Explicit new scientific version.** The old module has `BUDGET = CHUNK = 2048`; increasing one shared constant would incorrectly enlarge source chunks. Add an explicit versioned 4,096-memory/2,048-chunk path, with audits, suffix construction, manifests, reports and tests using the correct separate settings. Do not monkey-patch shared module globals or relabel old outputs. Reuse existing helpers and retain their 2,048 defaults and regression behavior. Preserve the old scientific source snapshot inside the evidence archive.
2. **Fresh account resources.** The image `im-lpkpC3RDMdArh7s8umL14J`, old App/function IDs and existing cache/results volumes belong to the originating workspace. Rebuild an image and create cache/results volumes in the recipient workspace; record actual new IDs. Never require access to the old account. Replace the Mac-specific SDK search path with the recipient's installed SDK/environment discovery. Retain reviewed Modal SDK 1.6.4 unless a separately tested transport revision is necessary.
3. **Pinned runtime and model bootstrap.** Build/verify Python 3.12.10, torch 2.8.0, CUDA runtime 12.8, transformers 4.57.6, tokenizers 0.22.1, safetensors 0.6.2 and huggingface-hub 0.36.0. Use `requirements-model.txt` as the model dependency starting point; record the complete resolved environment. Bootstrap the pinned model/tokenizer from Hugging Face on **CPU**, revision `cdbee75f17c01a7cc42f958dc650907174af0554`, into the new account's cache. Record an asset inventory, then mount that cache read-only for evaluation with offline/local-files-only loading. No model weights or environment are shipped in GitHub.
4. **Portable paths and new state.** Existing code assumes `/opt/memory/.venv` and old artifact/recovery roots. Make the new image and worker paths agree, and give all Apps, packets, output roots and manifests fresh identities. Start a new study ledger; do not resume old 2,048 units or inherit their recovery journals. Budget authority must explicitly distinguish this new follow-up from the old assignment ceiling.
5. **Independent cloud controller.** Reuse the durable cloud handoff design with one GPU worker at a time. The CPU controller is non-preemptible; GPU Functions cannot use that flag. Keep zero configured inference retries and input-before-generation receipts. A controller/network interruption must retain and observe the saved child call, not stop a healthy GPU or submit a duplicate. Stop/verify before final receipt collection; preserve the original error if cleanup also fails. An unknown started request is not unstarted work and must not be silently replayed.

The new CLI should expose CPU preparation/bootstrap, preflight, bounded development, freeze, asynchronous start, read-only status, collection/audit and verified shutdown. Document the commands you actually implement and test. Do not present the historical `longbench_qasper_remote start` command as the new entry point.

### Freeze these scientific settings

- All 200 released rows, all 148 exact contexts, unchanged accepted aliases and original row order. The committed data and upstream files have their own [provenance](../data/longbench-qasper-memory-a10-v1/README.md).
- Stock Qwen3-4B-Instruct-2507 and the pinned revision above; CUDA FP16, greedy decoding, generation seed 0, actual NVIDIA A10 consistently across conditions. Reject A10G before weights. Do not pin unsupported `cloud="oci"`; the historical backend rejected it, while automatic placement did obtain actual A10.
- **4,096 stored Qwen tokens for both prose and JSON; 2,048-token lossless source chunks.** Keep neutral writer instructions and JSON canonicalization/validation, changing only the declared allowance. Questions and labels stay out of writer inputs. JSON punctuation counts. No new schema, patch-based writer, constrained decoder, scripted factual fallback or prompt selection in this budget comparison.
- Same one-repair policy; after a failed repair retain the previous valid bounded note. Include all failed chains and answers in main scores. Do not truncate invalid candidates to make them fit.
- Context 32,768 tokens; initially retain writer/repair output cap 5,120 and reader cap 128. Validate whether the writer cap gives sufficient technical headroom at the new allowance. If a changed cap is necessary, resolve and declare it **before test inference**, explaining that this also changes generation headroom. Do not silently change caps mid-run or tune against test QA scores.
- Five conditions: fresh final prose, fresh final JSON, recent contiguous suffix fitting **4,096** tokens, full article and no context. Regenerate the writer chains and all 1,000 answers under the new manifest. Do not relabel old 2,048 notes or answers as new-condition outputs.
- Preserve the same upstream reader template, fresh single-question calls, notebook reuse across questions sharing a context, source ordering, resets and official-compatible alias-max QA F1. Report normalized EM, context-macro F1, existing answer-type/length slices and compliance diagnostics separately.

Increasing only the notebook allowance leaves 447 source chunks, 894 scheduled writer units and 1,000 readers: 1,894 calls before repairs and at most 2,788 with one repair per update. Count development and interrupted/failed allocation work separately in usage.

### Technical preflights and development timing

Run the full offline suite after implementation; add meaningful tests for budget/chunk separation, 4,096-token recent suffixes, token recounts, resume identity, failure retention and unchanged 2,048 behavior. Do not weaken assertions to pass. From the new account, verify CPU nesting, volume persistence, SDK-only stop/stat verification and zero-model-call health checks before starting GPU work.

Run an actual cached-Qwen-tokenizer CPU preflight over every released context, preserving exact 2,048-token chunks and calculating bounds for the new notebooks/readers/repairs. Verify actual A10 identity before loading weights in every GPU allocation. Retain at most three documented fresh placement attempts per shard only after proved wrong-GPU rejection before weights with zero model calls; stop each before the next. Do not substitute another GPU.

Use original QASPER **training** data for the bounded 4,096-token timing/fit check; retain training IDs `2003.05377`, `1910.03814`, `1912.05066` as development-only. The supplied S02 A10 calibration includes source/questions and historical traces. The earlier A10G preservation bundle referenced by v2 is not supplied; do not assume its old path exists or create a fake receipt for it. The supplied final A10 S02 evidence is sufficient historical writer-fit evidence, not a 4,096 performance measurement.

Exercise both new-budget writers and their repair/fallback logging, the final reader template, and a non-overlapping long training reader input at least as long as the longest planned test prompt. Select inputs using training metadata/length, not desired answers. Save all attempts and original exit statuses. Accuracy and update acceptance rate are measured behavior, not grounds to rewrite prompts after viewing test results.

Use the measured 4,096 timings, actual token sizes, repair rate, load/commit overhead and failed allocations to project the **entire fixed sample**. Freeze the source/prompt/data/runtime hashes, study identity, authority, resource ledger and projection before test inference. If fit or the projection fails, report the concrete blocker; do not shrink the sample or silently increase the ceiling.

### Resource authority and cost estimate

At the planning prices checked November 27, the previous configuration is approximately **$2.02 per active GPU-worker hour including worker CPU/RAM and the waiting cloud CPU controller**, before credits, taxes and incidental storage/CPU-only setup. A10 alone is about $1.10/hour. The controller requests 2 CPU cores/8 GiB at the non-preemptible 3× CPU/RAM rate; the worker requests 4 cores/32 GiB plus one A10. Check current [pricing](https://modal.com/pricing) and [preemption rules](https://modal.com/docs/guide/preemption) before freezing the new budget.

Planning scenarios for the full follow-up are about **20 hours/$40**, **27 hours/$55**, and **39 hours/$80**. The central assumption is 1.6× writer-call duration with half as many repairs; the cautious assumption doubles writer-call duration without reducing repair count. These are scenarios, not measured 4,096 throughput or a guaranteed upper bound. CPU image/cache bootstrap has additional cost but should not hold a GPU.

The completed assignment charged a conservative **21.91/48 GPU-worker hours**. Merely switching credit accounts does **not** replenish that original ceiling: 26.09 hours remain if it still applies across both studies. The central follow-up estimate is not reliably within that remainder. Have the account owner explicitly state whether a separate new follow-up ceiling is authorized. A proposed independent ceiling is **40 aggregate GPU-worker hours including a one-hour development sublimit**; this document does not itself authorize that spending. Retain a hard stop rather than promising completion if real throughput exceeds the projection.

Reserve startup, execution and cleanup capacity before each bounded shard; reconcile only after stopped-App and zero-running-work proof. Count failed allocations and unknown outcomes conservatively. Use two-hour maximum GPU shards with a soft deadline that finishes and commits the current writer-plus-repair unit or reader call. Do not leave an idle GPU allocated during local troubleshooting. If a request starts but its output is lost, reconcile receipts and stop visibly; the old two recovery exceptions do not authorize a new replay.

### Reporting and stopping point

Report the new JSON-minus-prose F1 difference and a paired 95% percentile bootstrap with 10,000 whole-context resamples, seed 0. Pair the same 200 IDs across formats. Also report the **change in the format gap** from 2,048 to 4,096, with all four memory cells kept together within the context bootstrap; label this budget-interaction analysis exploratory and prespecified before new predictions. Do not infer an interaction by whether separate intervals cross zero.

Retain primary rejection reasons, repairs/accepted repairs, fallbacks, verbatim repeated repairs, stored tokens, last accepted chunk and trailing fallback counts alongside unchanged scores. Report input/output tokens, returned-generation time and GPU-worker accounting; distinguish unknown token usage from zero. Increased acceptance alone is not proof of factual retention. Inspect a frozen error/disagreement selection rule and keep subjective judgments separate from official-compatible scoring.

Export five original-order 200-row `qasper.jsonl` files, independently re-audit prompts/token counts/completion hashes and replay scoring, then collect raw traces and verified shutdown proof for every owned App, including the CPU controller. Stop after this budget follow-up and report. No training, schema/patch-method sweep, new benchmark or evidence-distance claim is included.

## Copy into the teammate's agent session

Preparation-only prompt:

> Read `docs/longbench-qasper-4096-handoff.md` in full and follow its receiving-agent task. Verify and restore the committed evidence. Implement and offline-test the versioned, fresh-account 4096-memory/2048-source-chunk path and portable Modal bootstrap/controller, preserving the completed 2048 study. Inspect my installed SDK and authenticated workspace without printing secrets. Do not launch paid compute until I give the account/budget authorization. Document runnable commands, freeze requirements and any remaining technical blocker.

After choosing the budget, the account owner can separately send an execution instruction such as:

> I authorize this separate LongBench Qasper 4096-token follow-up on my authenticated Modal account, with a new 40 aggregate GPU-worker-hour ceiling including at most one hour of development GPU time. This is additional to the completed 2048-token assignment, whose original accounting remains unchanged. Use actual NVIDIA A10 consistently and 2048-token source chunks. CPU image/cache preparation and the bounded training-only timing check are authorized. Run the full fixed primary sample only after technical preflights, the full suite, manifest freeze and resource projection pass. Record this instruction with the manifest; do not request repeated launch permission within this scope. Preserve all failures and outputs, enforce the ceiling, and finish with audited results and verified shutdown of all owned Apps. No fine-tuning or additional sweeps.

Use that execution instruction only if it reflects the owner's actual decision; a different ceiling must be recorded explicitly. Pushing the handoff or discussing costs is not a model launch.

Official setup references: [Modal getting started](https://modal.com/docs/guide/getting-started), [images](https://modal.com/docs/guide/images), [volumes](https://modal.com/docs/guide/volumes). Review current SDK capabilities rather than copying an unverified image recipe. No access to the originating account is required after the new-account bootstrap is implemented.
