# Held-out replication of the 1,024-token QASPER pilot

**Status.** All three blocks passed their audits and verified shutdown checks. The evaluation covered 27 held-out papers and used 2.21 A10 hours including calibration, startup, and shutdown. On 76 answerable questions from 26 papers, JSON scored 19.44 F1 and prose scored 19.71 F1. The paired JSON-minus-prose gap was −0.27 F1 points, with a 95% interval from −7.30 to +6.06. [Verified report](../artifacts/qasper-1024-heldout-replication/report.md)

Liam's handoff ZIP matches the file checksum and all 856 internal member hashes. Both adapters match the training and original evaluation receipts. The 27-paper cohort and runtime bundle remained frozen. The user approved an 8-hour aggregate cap. The A10 calibration matched all 30 original predictions after normalization.

## Question and comparison

Does the JSON advantage from the seven-paper pilot repeat at a 1,024-token saved-notebook cap? Use the same budget-trained writer and selected reader adapters in both conditions. Run fresh prose and JSON chains from the same question-blind inputs, with 2,048-token source chunks, pinned Qwen3-4B base weights and tokenizer, the original v4 writer and v2 reader prompts, and the documented greedy decoding limits. The reader receives the actual final note after accepted updates and fallbacks. Keep questions out of writer inputs and gold answers out of both model calls.

The previous candidate inventory had 48 training-split papers reserved for evaluation. Liam's denylist excluded 21, leaving 27 papers across the same three source-length strata (8, 11 and 8). The screen checked IDs, question IDs, exact source digests, normalized titles and bodies and shared long paragraph anchors. The original 1,024-token fit and selection records are covered by the denylist. Neither the LongBench release nor the protected final test set enters the fresh comparison.

## Checkpoint and execution checks

| Artifact | Verified identity |
| --- | --- |
| Writer adapter | 1a5c7d85ca0478d58b0d64fd8282ef62b49e555a1c916de4b1d67a5db8e9bd53 |
| Reader adapter, selected epoch 2 | 69e93721f5af56b09601a7503bf0ffd842605fd55786e9d6c74ada8c5cbdf659 |
| Reader package | c99c3b69a342b3a415e7d567d403666c6a21b97188e2eaeec8e76b9ceb2cacf0 |

Both adapters matched the original pilot run identities. The reader manifest also binds it to the same writer adapter and 1,024-token notes. CPU checks reproduced all 30 original reader prompt lengths. A fake model exercised writer-chain replay and reader coverage. Replaying original notes with the pinned tuned reader is the first A10 calibration. A mismatch in normalized predictions pauses the fresh run for review.

## Frozen workload and cap for approval

| Item | Frozen workload |
| --- | ---: |
| Writer updates, both formats | 194 |
| Fresh reader calls | 176 |
| Original pilot reader calibration calls | 30 |
| Total model calls before repairs | 400 |
| Maximum model calls with repairs | 788 |

One Modal A10 at a time, with an **8-hour aggregate cap** including startup, calibration, and shutdown. The 27 papers are split into three serial blocks, balanced at 33, 32 and 32 source chunks. The original pilot's observed writer time scales to roughly four hours of writer work. That estimate comes from a different GPU and cohort. The worker verifies the actual NVIDIA A10 and the runtime requires a plan-bound approval before activation.


## Readout

The primary statistic is JSON minus prose answer F1 on 76 questions whose original annotations agree that an answer exists. The pilot specifically screened for short extractive answers. The larger replication includes other answer types and preserves the pilot’s citation-alias treatment. Report the 12 originally unanswerable questions separately. Resample entire paired papers within length strata for a 95% interval. Record actual stored tokens, fallbacks, model calls, generation time, end-to-end time and disagreements. Publish matched predictions and analysis regardless of whether the pilot's advantage repeats.

## Completion report

After all three blocks pass their audits and shutdown checks, the controller and its standby produce a [results file](../artifacts/qasper-1024-heldout-replication/results.json) and a [verified report](../artifacts/qasper-1024-heldout-replication/report.md). The completion hook independently replays the F1 scores and checks both formats are present for every question before publishing. The report gives the gap with its paired interval, correct and false abstentions, actual notebook usage, and how the larger cohort relates to the original pilot. It records uncertainty when the interval includes zero.

The hook requests a macOS notification with the observed gap and interval after saving the report. Mac notification settings control whether the banner is visible. The report stays in the workspace and the notification text is also written to the [standby log](../artifacts/qasper-1024-heldout-replication/standby.log).

[Frozen input manifest](../artifacts/qasper-1024-heldout-replication/packet/manifest.json) · [Frozen runtime plan](../artifacts/qasper-1024-heldout-replication/runtime/plan.json) · [Candidate inventory](../artifacts/qasper-reader-budget-v1/cohort/selection.json) · [Original 1,024-token report](qasper-budget-retrained-v1.md) · [Writer logic](../game_memory/qasper_new_writer_notes.py) · [Reader comparison](../game_memory/qasper_reader_new_writer.py)

[Calibration receipt](../artifacts/qasper-1024-heldout-replication/qasper-1024-heldout-v1-calibration/calibration-verified.json) · [Calibration GPU accounting](../artifacts/qasper-1024-heldout-replication/qasper-1024-heldout-v1-calibration/allocation.json)
