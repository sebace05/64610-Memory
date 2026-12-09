# QASPER writer preference pilot

**Goal.** Decide whether preferences between two edits of the same notebook are reliable and frequent enough to justify collecting training data for the question-blind writer. The benchmark objective is better single-trajectory LongBench Qasper token F1 with the stock v2 reader and a 2,048-token notebook.

**First stopping point.** Deliver the verified historical diagnostic, a frozen cohort, the proposed decision rule, and an itemized request for any further compute. This is the default offline assignment. After separately authorized candidate generation, the next stopping point is a decision on **collecting more data**. Six promising training examples would establish feasibility only.

The [current status and workload](../artifacts/qasper-writer-preference-v1/STATUS.md) give the next coordinator a starting point in this checkout. This pilot's local outputs live under the repository's existing ignored `artifacts/` directory. A separate checkout requires the evidence inputs and prepared packet or an offline reproduction.

## Coordinator instructions

> Use this workflow in the existing checkout. Delegate data preparation, audit and evaluation design to separate subagents. Complete the available offline stage, run the checks, and reconcile the outputs. Before repeating work, read the latest record and verify its input hashes. Return one decision with denominators, exceptions and the next action that needs my authority. Keep every paid stage within its separately recorded authorization.

The coordinator owns the attempt directory, protocol version, status record and final decision. For each task record the owner, dependencies, inputs and hashes, output path, state, verification result and next action. One agent writes each output. On restart, reconcile existing local and remote receipts before assigning unfinished work. Reproduce failures and retain their original exit status. Use a new version and directory when changing settings.

For the next engineering assignment, delegate the writer-only sampler, independent raw-trace replay, and failure-case tests to separate workers with disjoint edit ownership. Use fake model outputs to exercise accepted, repaired, duplicate, interrupted and mismatched-prefix cases. The coordinator integrates these paths and prepares the smallest bounded real-hardware calibration request. Stop there until compute authority is recorded.

### Offline commands

Run from the repository root. The historical audit prints JSON. Preparation uses the cached native training set and pinned tokenizer, and writes an immutable packet to a fresh directory. A coordinator resuming the prepared pilot should verify the [packet manifest](../artifacts/qasper-writer-preference-v1/preparation/manifest.json) and use that packet. For a reproduction, give the preparation command a new directory.

```sh
.venv/bin/python -m scripts.qasper_writer_preference_audit
.venv/bin/python -m scripts.qasper_writer_preference_prepare NEW_PREPARATION_DIRECTORY
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q tests/test_qasper_writer_preference_*.py
```

After an authorized run is reconciled and the two reviews have been sealed, run the decision tally. Its [input contract](../scripts/qasper_writer_preference_decision.py) describes the four required files. The tally recomputes scores from reader predictions and native aliases, checks the sealed file hashes and reviewer choices, and accounts for the full roster. Raw trace replay and review blinding are upstream auditor responsibilities. An audit receipt records those findings. An incomplete or inconsistent handoff exits with an error.

```sh
.venv/bin/python -m scripts.qasper_writer_preference_decision artifacts/qasper-writer-preference-v1/preparation RESULTS_DIRECTORY
```

| Assignment | Deliverable | Hand off when |
| --- | --- | --- |
| Data agent | Training-paper roster stratified by source length, ordered chunks, source identities, private question roster and historical exclusions | The coordinator verifies the manifest, reconstructs the sources, and accounts for all 24 papers. |
| Audit agent | Historical F1-margin diagnostic, then an audit of requests, responses, complete chains, accepted state and usage for each candidate in an authorized run | Every planned unit has an audited result, a recorded failure, or an explicitly unresolved outcome. |
| Evaluation agent | Freeze the rubric, scoring rule, F1 aggregation, reviewer assignments and go/stop thresholds before scores exist | The coordinator records the protocol and exact source version for that attempt. |
| Two blind reviewers, second wave | Separate first judgments for each reviewable pair, including ties and small margins | Each reviewer seals their own judgments before unblinding. The coordinator alone joins the keys, scores and reviews. |

Reviewer contexts start fresh. Give each reviewer an independently shuffled, opaque left/right packet, the exact contexts and the source material needed to check claims, including the question and source-supported answer criteria for each question. Withhold candidate seeds, provenance clues, F1, reader predictions, prior reviews and the other reviewer's judgments. Each reviewer chooses a preferred edit or records a tie or uncertainty. They cite exact text for better evidence coverage or clearer equally supported evidence, and identify unsupported material claims on each side. Review agreement between agents is labeled as such. Sample agreements and disagreements for independent human review before using those labels at scale.

## Frozen design proposed for the first paid stage

1. Select 24 fresh native QASPER training papers, eight in each existing token-length stratum. Exclude prior experimental papers, released LongBench contexts and protected SCROLLS identities using the existing paper, body and question checks. Keep the reserved 397-paper set for final confirmation. Each pilot paper supplies exactly one final-update comparison and every original question.
2. Generate the question-blind prefix once per paper with the pinned greedy v4 prose writer. Replay every preceding write, including repairs and fallbacks. Fork the final update into two candidates with an identical rendered prompt and different predeclared seeds. Proposed sampling settings are temperature 0.8, full-distribution sampling (top-p 1, top-k disabled), and seeds 0 and 1 for the two siblings. Retain the v4 draft and repair caps, the current chunker and exact tokenizer. Record effective settings and finish reasons. Score the two deployed final states with identical FP16 stock v2 greedy reader settings. Reviewable training candidates must be distinct accepted first drafts; duplicate text, repairs, or fallbacks consume the planned slot.
3. The current production generator and real-unit auditor explicitly require greedy decoding. Before any pilot launch, implement and test a separately versioned writer-only sampling path and matching audit. Keep the reader and prefix greedy. Reconstruct each candidate's exact tokenized prompt from the audited prefix and frozen final chunk. Verify the model, prompt, template and tokenizer revisions, request/response identities, exact checker result, charged attempts, and frozen reader inputs against raw receipts. A valid 2,048-token notebook is eligible. A length finish needs explicit review for incompleteness. Training examples must contain only the production writer input and its admitted completion.
4. For each pair, use the mean of alias-max token F1 over the same complete question roster on both sides. Keep per-question results and their denominators. Let **M** count distinct-paper, eligible pairs with an absolute mean F1 gap of at least 0.15 on the 0–1 scale. Let **A** count members of M for which both blind reviewers favor the F1 winner, identify a grounded advantage and clear that candidate of material unsupported claims. Review all available pairs before releasing scores. Keep every scheduled paper in the yield denominator, including ties and failures.
5. Recommend a larger collection only if **M ≥ 8, A ≥ 6 and A/M ≥ 0.75**. Otherwise stop this protocol and report which condition failed. With unresolved receipts or incomplete required judgments, report an incomplete decision. Publish the distribution of margins, reviewer disagreements, harmful winners, usable pairs per 24 scheduled papers, and measured GPU-seconds per usable pair. Record zero yield directly. No redraws, threshold changes or extra papers within this pilot. These thresholds are proposed operational choices; they carry no claim of statistical significance.

## Compute boundary and later stages

Only the coordinator may submit jobs under actual owner authorization for the named frozen attempt, permitted hardware and jobs, aggregate GPU-time cap and maximum attempts. Build the estimate from all prefix writes, 48 final branches, the checker retry ceiling, two reader calls per original question, calibration, startup, saving and confirmed shutdown. Verify longest-case memory and end-to-end timing on the actual authorized hardware. Stop new submissions on exhausted authority, a settings mismatch or an unknown remote outcome. Keep the reservation until reconciled. Historical authority strings in earlier scripts apply only to those runs.

| Subsequent decision | Evidence required |
| --- | --- |
| Collect and train an SFT writer | Obtain a bounded collection/training authorization. Freeze paper-disjoint train and development cohorts before scoring, collect enough admitted edits across papers and update positions, and retain failures. For earlier edits, branch from identical states and use a common frozen greedy continuation on the remaining chunks. Mask loss to the accepted completion and its terminator. |
| Add offline DPO | Compare against SFT alone after a worst-case fit check. Precompute reference log probabilities using the frozen SFT writer on the exact prompt/completion token IDs. Use only audited same-state preferred/rejected pairs. Preserve a no-adapter same-prompt baseline. |
| Promote a writer | Predeclare a minimum useful F1 gain, acceptable increase in unsupported answers and development sample size before opening development scores. On identical unseen papers use one deployed rollout per writer, the same reader and budget, current v4 and recent text as controls, question-average official F1 and paired paper-level intervals. Report evidence sufficiency, grounded QA, unsupported answers and cost. Lock the selected writer before the reserved evaluation. |

The [archived comparison](qasper-source-copy-results-2026-12-02.md) supplies the historical diagnostic. Source-copy and v4 writers use different prompts. Their paired scores can test the proposed reward rule, while training pairs require new evidence of identical writer inputs.
