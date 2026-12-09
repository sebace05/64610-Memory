# QASPER reader rendering crossover

## What the archive establishes

The 2,048-token release budget applied to the exact saved state. Across 148 papers, 145 sources exceeded the cap. The median final notes were 760 prose tokens and 621.5 JSON tokens. One final note per format reached at least 90% of the cap. Four prose chains and one JSON chain ever reached that level. Only three prose notes and two JSON notes finished at 75% or above. Capacity use is descriptive. A rejected draft can encounter the cap even when the previous valid state has room. The audit checks the state hashes, predecessor order, duplicate chains, matched questions and stored token counts across all 296 histories. [Capacity audit](../artifacts/qasper-reader-rendering-v1/packet/capacity.json) · [Archived histories](../handoff/qasper-v4-notebooks/README.md)

The 40-paper replication also sliced results by whether the recent 2,048-token suffix contained the annotated evidence. On the 40 questions where it did, recent text scored 43.63 F1 against 29.08 for prose and 27.36 for JSON. On the 40 questions where it did not, recent text scored 14.38 against 21.59 and 21.81. These are descriptive slices. The annotated fact may recur elsewhere. [Evidence-position analysis](qasper-checked-writer-results-2026-12-01.md#results-on-the-40-fresh-articles)

## Reader-only experiment

The existing end-to-end study gives the reader different content from each writer format. This crossover asks what changes when the saved entries stay fixed and their representation changes. It tests newline-delimited text against a JSON array of the same strings. For prose-origin notebooks, the strings are the original lines. For JSON-origin notebooks, each string preserves a canonical key path and its literal value, including empty containers. Both reader-facing versions preserve the strings and their order. This isolates the effect of this serialization as a package, including its token overhead. A separate labeled-field ablation would be needed to test the effect of semantic keys.

| Frozen input | Setting |
| --- | --- |
| Cohort | Previously evaluated LongBench release contexts. Retain each context only when all four renderings fit 2,048 tokens. The count check excluded three of 148 contexts before any new predictions. The complete crossover has 145 contexts and 197 questions. |
| Cells per question | Prose-origin notes as lines and JSON array. JSON-origin notes as lines and JSON array. Each JSON array decodes to the same entries as its paired lines. |
| Reader | Stock Qwen3-4B-Instruct-2507 at revision cdbee75f17c01a7cc42f958dc650907174af0554, with the pinned v2 prompt and tokenizer. Greedy decoding, seed zero, one beam, maximum 128 new tokens. |
| Work | 788 reader calls, 786,423 input tokens, largest prompt 2,100 input tokens. No new writer calls or fitting. The longest rendered note in the included set has 1,917 tokens. |
| Token overhead | For these renderers, the median extra array tokens were 31 for prose-origin notes and 67 for JSON-origin notes, across retained question contexts. Keys, values, and their order are paired. The input lengths need not be equal under a common cap. |
| Primary result | For each question, average the two paired differences in alias-max token F1 between JSON array and lines. Report the mean in F1 points with a 95% percentile interval from 10,000 resamples of whole article contexts, seed zero. Show the two within-origin differences separately and check whether the result is similar on the non-binary/non-abstention question subset. |
| Validity | Verify public-packet and per-prompt hashes before launch. Keep aliases in the local scoring file. Reject missing or duplicate cells, prompt mismatches, and uncapped inputs. Keep actual prompt tokens, completion tokens, synchronized generation seconds, wall time and failed calls. Report partial work if the run cannot complete. |
| Compute proposal | At most one A10 and 2,700 allocation seconds total, including startup and shutdown. Use the first 32 planned calls as calibration within that same cap. Stop after calibration if the projection plus a shutdown allowance exceeds the cap. There are no extra calibration calls or automatic retries. |

This is a mechanism test on the same release, separate from a fresh replication of Liam's short-budget finding. If JSON wrapping consistently improves QA on identical entries, the result supports a reader-side representation effect for this renderer. If the paired estimate is near zero or uncertain, the end-to-end short-budget gap could involve what the writers saved, the richer original JSON organization, or the training setup.

The packet passed a second byte-for-byte offline preparation. CPU checks exercised a fake reader end to end and rejected a duplicate cell, missing cell, corrupt input hash, over-budget state, truncated trace, reordered trace and expired deadline. [Prepared manifest](../artifacts/qasper-reader-rendering-v1/packet/manifest.json) · [Offline preparer](../artifacts/qasper-reader-rendering-v1/prepare.py)


## Modal execution

The user authorized one A10 with a 2,700-second aggregate limit. The first App imported an incompatible package already on the base image before loading weights. It made zero reader calls and shut down with zero tasks after 18.405 seconds. The recovery worker clears that preloaded package, verifies the frozen import and retains the same input and scoring manifests. Its allocation is bounded by 2,681 seconds so both allocations stay within the original cap. [First attempt accounting](../artifacts/qasper-reader-rendering-v1/qasper-reader-rendering-v1-r01/accounting.json) · [Recovery run plan](../artifacts/qasper-reader-rendering-v1/qasper-reader-rendering-v1-r02/plan.json)

## Completed result

The stock reader answered all 788 cells on the verified NVIDIA A10. Scores use the 197 included LongBench questions across 145 article contexts. The estimates are JSON array minus plain text in F1 points on the 0–100 scale. The paired 95% interval resamples article contexts.

| Saved note origin | Plain-text F1 | JSON array F1 | Difference | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Both origins, primary | 30.66 | 31.03 | +0.37 | [−0.48, +1.18] |
| Prose writer | 32.11 | 32.93 | +0.82 | [−0.03, +1.87] |
| JSON writer | 29.22 | 29.13 | −0.08 | [−1.50, +1.14] |

Among the 155 questions whose aliases exclude yes, no and unanswerable, the difference was +0.74 [−0.04, +1.63]. The experiment left a small benefit or disadvantage plausible for this renderer. It tested JSON arrays of the same ordered strings with a stock reader under the 2,048-token cap. Meaningful JSON keys and budget-specific training at 512 or 1,024 tokens remain separate hypotheses.

In the primary question-level comparison, the array scored higher on 39 questions, plain text on 27, and 131 tied. Across 394 calls per rendering, the array used 404,036 input tokens and plain text used 382,387. The array required 5.7% more input tokens with these renderers.

The 788 calls processed 786,423 input and 11,849 generated tokens. No answer hit the generation cap. Synchronized generation took 469.05 seconds and the completed worker took 505.80 seconds. The successful allocation ran for 521.79 seconds. Including the failed pre-inference allocation, total reserved-to-stopped time was 540.20 seconds, below the 2,700-second cap. Modal verified the App stopped with zero tasks. The local output passed independent prompt-token replay, decoding from saved output token IDs, and rescoring against the pinned upstream LongBench F1 functions for all 788 predictions. [Results and predictions](../artifacts/qasper-reader-rendering-v1/qasper-reader-rendering-v1-r02/results.json) · [Independent verification](../artifacts/qasper-reader-rendering-v1/qasper-reader-rendering-v1-r02/independent-verification.json) · [Allocation accounting](../artifacts/qasper-reader-rendering-v1/qasper-reader-rendering-v1-r02/accounting.json)
