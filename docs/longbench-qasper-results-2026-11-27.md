# LongBench Qasper memory comparison: findings and reliability

November 27, 2026. Completed primary evaluation; no additional training or inference was run for this report.

**This result is suitable for inclusion in the final research report as a complete, auditable comparison of two implemented memory strategies at one operating point. The primary prose-versus-JSON comparison is inconclusive.** It does not establish that the formats are equivalent, that either representation is intrinsically better, or that reader fine-tuning would improve either condition.

Prose scored **35.30 F1** and JSON **34.35 F1**. The prespecified JSON-minus-prose difference was **−0.96 percentage points**, with a paired context-bootstrap 95% interval of **[−5.93, +4.07]**. JSON had substantially more rejected updates and fallbacks under the frozen writers. These failures remain in the benchmark scores; they were not filtered away.

The authoritative numerical sources are the [audited report](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-report-v1/audited-report.json) and [completion report](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/completion-report-v1.json). Execution followed the [v2 specification](longbench-qasper-evaluation-agent-prompt-v2.md), with the two disclosed recovery exceptions described below.

## Experiment and scope

The evaluation used all **200 released LongBench v1 Qasper questions**, covering **148 exact distinct article contexts**. These are 148 document contexts, not 200 independent papers. Original questions, accepted-answer aliases, metadata and output order were preserved.

For each context, a writer read the article once in order, in losslessly packed chunks of at most **2,048 Qwen tokens**. Each update received only the previous valid notebook and the next chunk. Writers did not receive future questions, answer labels or future source chunks. One final notebook per context and format was reused for every question sharing that context. Memory reset between contexts and formats.

Both prose and free-form JSON notebooks had the same **2,048-token storage cap**. JSON keys and punctuation counted toward it. Rejected updates received one repair; if that also failed validation, the previous valid notebook was retained. Rejected candidates were not truncated into acceptable notes. This policy is part of the evaluated strategy.

Five reader conditions used the same upstream Qasper reader template and fresh question calls:

- Final prose notebook.
- Final JSON notebook.
- The most recent contiguous article suffix fitting the same 2,048-token allowance.
- The complete article, as a reference within the model context limit.
- No article or notebook context.

Every inference used the unchanged stock `Qwen/Qwen3-4B-Instruct-2507` checkpoint, revision `cdbee75f17c01a7cc42f958dc650907174af0554`, FP16, greedy decoding and actual **NVIDIA A10** hardware. The total context limit was 32,768 tokens; writer and repair output reserves were 5,120 tokens and reader reserves 128 tokens. No fine-tuning or adapters were used.

The CPU preflight established 447 source chunks, hence **894 writer updates** across the two formats, plus **1,000 reader calls**. Development used 16 new training-data reader checks and reused the earlier A10 writer calibration. The long-input development check covered a 24,649-token rendered prompt, exceeding the longest planned test prompt of 22,053 tokens. These checks established technical fit, not general reader or writer accuracy.

This is a **memory-strategy adaptation of LongBench v1 Qasper**, rather than the original QASPER evaluation or an unmodified leaderboard result. It should be named accordingly in the paper.

## Answer quality

Scores below use all 200 questions per condition. F1 is the question-weighted mean of the official-compatible English QA token-F1 score, taking the maximum over the unchanged accepted aliases, on a 0–100 scale. It is not the percentage of factually correct answers. Exact match uses the declared English normalization. Context-macro F1 averages the within-context question means and is descriptive.

| Reader context | QA F1 | Exact match (%) | Context-macro F1 |
|---|---:|---:|---:|
| Full article | 44.73 | 17.00 | 44.42 |
| Prose notebook | 35.30 | 16.50 | 35.69 |
| JSON notebook | 34.35 | 15.00 | 35.52 |
| Recent contiguous text | 33.24 | 13.50 | 33.03 |
| No context | 11.00 | 11.00 | 11.15 |

The primary estimand is **JSON F1 minus prose F1**, not the best-looking contrast among five conditions. Its observed value is −0.9583 points. The frozen uncertainty procedure uses **10,000 paired percentile bootstrap resamples, seed 0**, resampling whole exact-context groups with all their questions and conditions together. Each resample recomputes the question-weighted difference. The resulting interval, **[−5.9300, +4.0655]**, includes zero and effects of potentially meaningful size in either direction. A small observed difference is therefore insufficient evidence of equivalence or practical similarity.

The full-article reference had the highest aggregate F1 in this run. Its differences from the notebook conditions are descriptive here; no additional baseline contrast was promoted to the primary hypothesis or given a new inferential test. Full article is also not an oracle: it can make reader errors even when the source contains the answer.

The no-context reader answered **“unanswerable” on all 200 questions**, exactly matching the 22 rows with that accepted answer. Its 11.00 score is thus an abstention-label baseline under this prompt, not evidence of factual recall. It also does not establish that the checkpoint lacks pretrained knowledge of these papers. These counts were derived after the run without changing scores; see the [descriptive analysis](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/findings-analysis-v1/derived.json).

## Update failures and notebook staleness

Both formats attempted the same 447 scheduled updates. Counts concern the canonical completed update chains, including recovered units. Percentages below use the denominator shown; repeated updates within one article are not independent experimental samples.

| Diagnostic | Prose | JSON |
|---|---:|---:|
| Primary updates rejected / 447 | 27 (6.04%) | 187 (41.83%) |
| Repair calls | 27 | 187 |
| Repairs accepted / repairs attempted | 8/27 (29.63%) | 49/187 (26.20%) |
| Fallbacks to previous valid note / 447 | 19 (4.25%) | 138 (30.87%) |
| Repairs repeating rejected text verbatim / repairs attempted | 10/27 (37.04%) | 50/187 (26.74%) |
| Chains ending in fallback / 148 | 4 (2.70%) | 52 (35.14%) |
| Maximum consecutive trailing fallback updates | 2 | 6 |
| Median final stored tokens | 1,057.5 | 1,706.5 |

All prose primary rejections were over budget. JSON primary rejection reasons were **135 over-budget candidates, 40 malformed JSON candidates and 12 duplicate-key candidates**. Every context-format chain accepted at least one update. Final stored notes remained within the cap: maximum 2,043 tokens for prose and 2,048 for JSON.

The defensible finding is that **this JSON writer/validator/repair combination had more update failures and more chains ending with stale notebooks than this prose combination**. This is not a demonstration that JSON syntax universally causes worse retention. The formats produced different content, used different fractions of their allowance and encountered different validation constraints. A fallback can preserve useful earlier facts while preventing incorporation of later ones; an accepted rewrite can also lose earlier facts. Neither update acceptance nor notebook length is a factual-coverage metric.

All 200 question outcomes remain in each condition, including those using fallback chains. No “successful-updates-only” benchmark score replaces the primary result.

## Computation and efficiency

Completed primary outputs comprised **894 initial writer generations, 214 repairs and 1,000 answers: 2,108 returned generations**. The two interrupted attempts add two physical requests with unknown output usage. Including 16 development calls, the assigned evaluation made **2,126 physical request attempts**. Wrong-hardware allocations rejected before model loading made zero model calls.

The following measurements sum the returned writer-call receipts, including repairs. Generation time is the synchronized generation measurement, not billed time or an isolated per-condition end-to-end measurement.

| Writer measurement | Prose | JSON |
|---|---:|---:|
| Completed writer calls | 474 | 634 |
| Input tokens | 1,356,654 | 2,496,065 |
| Output tokens | 557,808 | 1,478,373 |
| Known generation seconds | 17,426.1 | 47,367.0 |

In this run, JSON writing used **2.72 times** the known generation time of prose writing. This includes the different repair frequencies and output lengths; it is not an intrinsic complexity estimate for the representations.

Bounded notes reduced reader input, from 1,040,084 total tokens for the full-article readers to 266,676 for prose readers and 358,468 for JSON readers. However, that saving did not repay writing cost on this workload of roughly 1.35 questions per context. Full-article reader generation totaled **304.0 seconds**, compared with **17,554.2 seconds for prose writing plus reading** and **47,504.5 seconds for JSON writing plus reading**. These descriptive totals exclude startup, model loading, storage I/O and the unknown interrupted generation time. The interleaved workers shared allocations, so separate end-to-end worker costs cannot be attributed to each condition. This experiment does **not** demonstrate an overall compute-efficiency advantage for notebook preprocessing.

The conservative resource ledger charged **78,877 GPU-worker seconds, or 21.91 hours**, below the 48-hour ceiling. Development charged 262 seconds, below its three-hour sublimit. The ledger includes failed GPU allocations and conservatively charged interrupted work; it is not a monetary billing statement. All **34 recorded Apps**, including controllers and CPU archival work, were independently verified stopped with zero running work. See the [usage accounting](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-report-v1/recovery-and-usage.json) and [final shutdown audit](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-all-apps-shutdown-v1.json).

## What the qualitative review adds

The frozen selection rule—first errors by condition and the first five disagreements in each prose/JSON direction—yielded **ten unique questions**. The [agent review](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-report-v1/qualitative-review.json) inspected source passages, accepted notebook histories and reader answers. It illustrates several mechanisms:

- **Later loss despite accepted updates:** prose initially stored all fourteen Facebook page names, then replaced them with discussion/future-work notes and abstained when asked for the pages. JSON retained the list and answered exactly. Another prose chain similarly lost the sitcom/chat dataset-source mappings.
- **Information never stored:** accepted JSON notes omitted the paper's explicit disclaimer that its fake-news annotation was not ground truth. They also failed to preserve the complete evaluation-dataset list in a summarization paper.
- **Reader omissions with sufficient notes:** both formats retained the SCWS comparison and correlation finding, but both readers returned broader superiority claims without the requested benchmark details.
- **Wording and label limitations:** a substantively appropriate GhostVLAD explanation received low token F1. Another accepted answer explicitly says “Answer with content missing” and names metrics not fully present in the released text. Those rows and their aliases remained unchanged.

These are selected diagnostic cases reviewed by the agent, not an independent human annotation study or an estimate of the population frequency of each mechanism. The qualitative judgments do not adjust official-compatible scores or choose a format winner.

## Recovery exceptions and verification

The execution was **not an uninterrupted run under the original recovery rule**. Two exceptions must be disclosed in the research report:

1. A local DNS-handling bug treated loss of contact as remote failure and stopped a GPU during a JSON repair. The already returned primary candidate was preserved; only the exact interrupted repair input was re-executed under recorded authorization.
2. A remote CPU controller was interrupted while waiting for a later GPU call, and its cleanup stopped that worker during a prose primary request. The trigger for the CPU interruption was not established. The exact interrupted primary input was re-executed under a second recorded authorization, followed by the ordinary one-repair/fallback policy if needed. The successful replacement required one call.

Both aborted physical attempts remain archived. Their missing output-token and generation-time usage remains unknown, rather than counted as zero. Completed outputs were verified and reused; there was no selection between multiple returned candidates. Transport/controller fixes were versioned separately. Model-facing writer and reader behavior, model settings, sample, token allowance, chunks, aliases and scorer were preserved.

Technical verification provides substantial support for the reported finite-benchmark scores:

- Complete coverage of 894 writer units and all 200 IDs in each of five reader conditions, with original row order.
- Audit of actual prompt identities, predecessor notebooks, update decisions and recorded model settings; cached-tokenizer checks of storage and prompt bounds.
- A 9,912-file local evidence archive verified against its SHA-256 inventory.
- Local replay of coverage and scoring from raw traces reproduced the remote report exactly. All pre-continuation completed files and both aborted-request archives passed preservation checks.
- The final execution-package offline suite passed 694 tests, with 26 skipped.

These checks establish artifact integrity and scoring consistency. They do not independently regenerate model outputs, constitute a second evaluation implementation, or substitute for scientific replication.

A **post-hoc, inference-free recovery diagnostic** further limits the direct effect on the primary point difference. Each recovered notebook belongs to a context with one question, so only one JSON answer and one prose answer are directly affected. Holding every other recorded answer fixed and permitting each affected answer arbitrary F1 in [0,1] bounds JSON-minus-prose between **−1.66 and −0.66 points**. This conditional algebraic bound does not reconstruct the missing generations and is **not a confidence interval**. It does not change the primary scores or the inconclusive bootstrap result. Its derivation and assumptions are saved in the [descriptive analysis](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/findings-analysis-v1/derived.json).

## What can reliably appear in the final research report

**Yes: include the complete score table, the prespecified paired difference and its interval, and the operational failure diagnostics.** Present the run as a frozen stock-model baseline with disclosed execution amendments. A limited, inconclusive result is a valid research finding; statistical significance is not required to report it.

The evidence supports reporting that these two strategies achieved 35.30 and 34.35 F1 at a 2,048-token storage cap; that the primary interval includes zero; and that the implemented JSON strategy had more update rejections, fallbacks and known writing-generation cost in this run.

It does **not** support a universal prose/JSON ranking, equivalence, a causal claim about representation syntax, an optimal memory budget, a benefit from fine-tuning, or an overall compute-saving claim. This study supplies a stock-model baseline for the earlier reader-adaptation research direction; it does not test that adaptation hypothesis.

Remaining limitations materially constrain generalization:

- **One model, one allowance, one greedy trajectory per context and format.** There is no independent inference replication or estimate of variability across prompts, checkpoints, budgets or runs. A scoring replay is not such a replication.
- **Conditional uncertainty grouping.** Whole-context resampling respects shared questions, but original paper IDs are unavailable. If distinct released contexts share an underlying paper, additional dependence is not captured. The interval also does not cover model or protocol-selection uncertainty.
- **Format and content are coupled.** There is no matched-facts representation control or randomized assignment of identical facts to two renderings. Compliance, content selection, overwriting and reader use all contribute to the contrast.
- **Limited validation and interpretation.** Development reader accuracy came from three S02 questions concentrated in an early chunk. The ten-case qualitative review is agent-authored. Public-data pretraining overlap was not investigated, and uniform no-context abstention cannot rule it out.
- **Metric and benchmark scope.** Token F1 is sensitive to answer wording and incomplete labels. The findings concern this LongBench memory adaptation, not original QASPER performance or autonomous game behavior.

The larger benchmark result should be reported separately from the [November 18 nine-question pilot](paper-memory-results-2026-11-18.md). The sample, prompts, scoring and hardware differ; pooling those scores would not create a coherent larger experiment. Further inference is not necessary to honestly report this completed result. Independent replication would be needed to strengthen broader claims, and was not launched under this assignment.

## Suggested manuscript wording

> We evaluated stock Qwen3-4B-Instruct-2507 on all 200 LongBench v1 Qasper questions, grouped into 148 exact document contexts. Question-independent writers maintained prose or JSON notebooks under the same 2,048-token storage cap. Prose and JSON achieved 35.30 and 34.35 QA F1, respectively; the JSON-minus-prose difference was −0.96 percentage points (paired context-bootstrap 95% interval: −5.93 to +4.07). The comparison was inconclusive and did not establish equivalence. Under the frozen validation and one-repair policy, JSON fell back to its previous valid notebook on 138/447 updates, compared with 19/447 for prose; all such chains remained in the score. These results compare the implemented memory strategies, including writer compliance and reader behavior, rather than isolating an intrinsic representation effect. Two infrastructure-interrupted requests were re-executed with identical saved inputs under disclosed recovery exceptions; completed outputs were preserved.

## Reproducibility records

The [completed-deliverables inventory](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/completed-deliverables-v1.json) links file identities. The five original-order, 200-row prediction exports are in [the final report directory](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-report-v1/). The [raw evidence archive](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-evidence-v1.zip) and [local verification receipt](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/final-local-verification.json) preserve traces and audit results. These are local artifacts; their presence does not imply they have been published or pushed with the repository.

Important pinned identities:

- Dataset revision: `5e628be450b7e67fb7ae6e201bd6d8f7056f7672`.
- Model/tokenizer revision: `cdbee75f17c01a7cc42f958dc650907174af0554`.
- Original frozen protocol manifest: `0cc55bbe9f82c681a70f7f32e2f767f6e404eb10ecaa5c6211e693a31837fd73`.
- Final execution amendment manifest: `2144b8c1d5852ed72930f8fbdd44b3003a3ad833539220162ff5f7878833d579`.
- Final raw archive SHA-256: `eaeee676d9b61fba4ea8c2c0514c4dfde4198e7153fd5ec701e21266771b9ee1`.

The [post-run descriptive script](../artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z/findings-analysis-v1/analyze.py) derives call costs, abstention counts and the conditional recovery bound without inference or changes to the frozen primary analysis. The primary comparison, audited report, qualitative review and verified shutdown are complete. No sensitivity sweeps or training were started.
