# Can a question-blind notebook writer preserve the facts a QA reader needs?

**Decision.** Keep the current v4 writer and the most recent 2,048 source tokens as baselines. The extractive writer improved grounded QA by 5.3 percentage points over v4 on 24 new papers. The paired 95% interval ranged from −4.6 to +15.1. It scored 1.5 points below recent text. Prioritize a reader experiment on verified evidence. The strongest remaining writer target is the order in which statements claim space in a full notebook.

## Fixed-reader comparison

Each of 24 previously unused QASPER training papers supplied every one of its questions, 78 in total. Eight papers came from each of the three source-length groups spanning 2,049 to 12,288 tokens. All three arms saw the same paper. Both learned writers updated one shared notebook per paper, 87 updates each, with no access to the questions. The copy writer selected IDs from the old notebook and current chunk. The host copied those statements in priority order until they fit, kept additional old statements where possible and rendered the result in source order. The recent-text control used the contiguous source tail. Every QA call used the same v2 prompt, pinned stock Qwen3-4B-Instruct-2507, greedy decoding and verified NVIDIA A10 hardware. The 397 reserved test papers remained untouched. [Frozen protocol](../artifacts/qasper-source-copy-v1/protocol.json) · [Paper selection](../artifacts/qasper-source-copy-v1/selection.json)

| Notebook | Grounded QA, % | Original-reference token F1 | Unsupported assertions, % | Median final tokens |
| --- | ---: | ---: | ---: | ---: |
| Current v4 prose | 39.8 | 20.2 | 11.1 | 892.5 |
| Source-copy prose | 45.2 | 23.5 | 8.7 | 2,043 |
| Most recent source text | 46.7 | 19.0 | 7.2 | 2,048 |

These headline scores give each paper equal weight. Grounded QA credits a complete source-correct answer when the final notebook supports it, or an appropriate abstention when the rendered paper cannot supply the answer. The original annotations are used unchanged for token F1. The paired intervals use 10,000 whole-paper resamples within the three length groups. Copy versus recent text was −1.5 points in grounded QA (95% interval −17.2 to +14.1). Copy gained 3.2 F1 points over v4 (−2.7 to +8.9). The interval for grounded QA versus v4 crossed zero, so the copy writer missed the promotion rule set before inference. [Paired results and intervals](../artifacts/qasper-source-copy-v1/metrics.json)

## Where information goes missing

The source review identified 62 questions answerable from the rendered paper, 14 with incomplete material and two unanswerable. For each answerable question we reviewed every update in all three trajectories before opening any reader predictions. Capture means a notebook offers enough evidence to recover the answer with the correct entities and qualifiers. A question can lose that evidence and regain it later. Counts below give each question equal weight. [Source decisions](../artifacts/qasper-source-copy-v1/source-review.json) · [Sealed trajectory ratings](../artifacts/qasper-source-copy-v1/final-evidence.json)

| Notebook | Ever captured / 62 | Never captured | Captured then absent at end | Sufficient at end | Reader correct with sufficient final note |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current v4 prose | 57 | 5 | 3 | 54 | 23 / 54 |
| Source-copy prose | 55 | 7 | 6 | 49 | 25 / 49 |
| Most recent source text | 62 | 0 | 19 | 43 | 26 / 43 |

The copy notebook first captured 37 questions on update 1, 11 on update 2, one on update 3 and six on update 4. Nine questions lost sufficient evidence at least once, and three of those had recovered it by the end. On the 38 questions where **all three** final notes were sufficient, the reader answered 19 correctly from copy, 13 from v4 and 22 from recent text. Note presentation affects what the fixed reader can use. That subset is selected by the resulting notes and cannot establish the overall effect of changing writers. [Question-level answers and trajectories](../artifacts/qasper-source-copy-v1/observations.json)

**The two writers discarded facts for different reasons.** V4 lost six previously supported answers across five distinct updates. On each update the union of the old and new note lines would have fit in 2,048 tokens. The copy writer dropped old lines on 56 updates. In all 56 the union exceeded the limit. On 41 of its 87 updates, selected statements had to be excluded during packing. On 34 of those 41, the model listed its selections in ascending candidate-ID order even though it had been asked to rank importance. Old candidates were displayed first. The median proposal included 80% of all candidates. This gives a specific training target for the copy writer: rank competing statements under the actual space constraint. [Packing audit](../artifacts/qasper-source-copy-v1/packing-audit.json)

Before inspecting notes, we selected specific source statements for 58 answerable questions. Four questions about scope or absence lacked a definitive short excerpt. Across the 58, all 129 question–statement instances reached the candidate list, 128 were selected at least once, 91 were ever written and 56 survived to the end. All designated statements coexisted in a note at some point for 33 questions and remained together for 20. The semantic review found many other passages that supported the same answers. Exact matching diagnoses a specific lost statement. Its absence alone cannot establish that the writer lost the answer. [Predesignated statements](../artifacts/qasper-source-copy-v1/source-witnesses.json) · [Statement-by-update trace](../artifacts/qasper-source-copy-v1/selection-trace.json)

## What changed the reader's answers?

| Fixed-reader intervention | Questions | Correct with treatment | Correct with comparison | Paired difference in paper-average accuracy, 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Append designated source statements vs matched same-paper text | 58 | 39 | 24 | +25.7 pp (+12.0 to +39.5) |
| Same comparison where the original note lacked sufficient evidence | 12 | 8 | 0 | +70.0 pp (+40.0 to +100.0) |
| Same comparison where the original note had sufficient evidence | 46 | 31 | 24 | +15.6 pp (+3.6 to +28.3) |
| Show only supporting lines already present vs the whole sufficient notebook | 49 | 19 | 25 | −18.1 pp (−35.1 to −2.5) |

Matched additions occupied the same position and shared exactly the same retained prefix. The median difference in supplement length was one token, with a maximum of 11. Preserving the 2,048-token limit required removing trailing lines in 55 of 58 pairs. The comparison supplement was drawn from the same paper and could include related information. For example, a control described how to make a cloze question although it lacked the second task type. Across the 58 questions, the source addition alone succeeded on 16, and the comparison alone succeeded on one. The 12 incomplete cases are a subset of 13 final copy misses of evidence. Each of those 12 originally had an incorrect or incomplete answer. [Matched contexts](../artifacts/qasper-source-copy-v1/qasper-sourcecopy-edits-r01/cases.json) · [Intervention results](../artifacts/qasper-source-copy-v1/followup-metrics.json)

Isolating existing lines recovered four answers and lost ten that had been correct with the full notebook. On a multilingual parsing paper, the full copy notebook contained the test-language count but the reader answered “six.” The isolated sentence states seven and the reader then answered “seven.” On another paper, the full note elicited the correct three sequence architectures, while isolating the table description and result made the same reader abstain. These are within-question changes using identical model weights. [Source lines used for isolation](../artifacts/qasper-source-copy-v1/isolation-lines.json) · [Raw answers](../artifacts/qasper-source-copy-v1/followup-observations.json)

**Verified-source control.** The same reader received question-specific passages verified directly against the rendered paper. It produced 33 complete answers, 15 abstentions, 11 partial answers and three wrong answers across 62 questions. Ten of the 15 abstentions were on the 18 questions labeled yes/no in the native dataset. On native single-span questions it answered 12 of 14 correctly. Even with both reviewers independently calling a final copy note sufficient, both scoring passes marked the answer incomplete, wrong or an abstention in 13 of 37 cases. These are stronger reader-training candidates than misses inferred from a string search. [Control results](../artifacts/qasper-source-copy-v1/metrics.json) · [Independent check](../artifacts/qasper-source-copy-v1/second-grader-check.json)

**Does moving evidence help while retaining the entire notebook?** We ran this exploratory follow-up after analyzing the additions and isolation results. On all 78 questions we moved up to four existing lines to the end using question-word overlap. All original lines and the v2 reader were preserved. Grounded QA fell from 45.2% to 35.8% (−9.4 points, paired 95% interval −16.7 to −3.1). Seven previously correct answers were lost and none were gained. On the 49 source-sufficient questions a diagnostic version moved the reviewer-identified lines. The reader answered 20 correctly, compared with 25 after moving length-matched comparison lines and 25 in the original order. The oracle move versus the matched move changed paper-average accuracy by −7.2 points (−14.9 to −0.4). Both members of a matched pair used the original note if either move overflowed. The run used 167 new reads and reused nine byte-identical baseline inputs. New answers in this last follow-up received one masked review. [Reordering protocol](../artifacts/qasper-source-copy-v1/qasper-sourcecopy-position-r01/protocol.json) · [Position results](../artifacts/qasper-source-copy-v1/qasper-sourcecopy-position-r01/metrics.json)

## Which component should be trained first?

1. **Start with the reader.** Freeze the current v4 writer, source-ordered copy notebooks and recent-text control. Compare the existing v2 reader with a reader trained on different QASPER training papers. Include verified answer passages and matched incomplete contexts for the same question, with correct, partial and unavailable answers distinguished during data preparation. Include yes/no questions and multi-part answers. QASPER supplies human-annotated evidence alongside answers. [QASPER dataset paper](https://aclanthology.org/2021.naacl-main.365/)
2. **Use two gates before adopting a trained reader.** On fresh papers, first measure complete answers and false abstentions on verified passages. Then evaluate grounded QA and unsupported assertions on the identical frozen notebooks. Require a positive paired lower 95% bound for grounded QA versus v2 and stable unsupported-answer rates before promoting the model. Use human reviewers for disputed cases, especially questions about scope or missing data. Keep the 24 study papers as diagnostic material and the 397 reserved papers for the final test.
3. **Give writer training a narrower target.** The reward-discount example illustrates it. The full copy note retained rewards of one and zero but omitted the turn discount. Adding the source statement yielded an answer that included 0.95. A writer pilot can train a question-blind selector to compare old and new claims by importance when they compete for space. Evaluate complete first captures, later losses and downstream QA separately. The current evidence supports this targeted objective alongside reader work. [Diagnostic casebook with sources, answers and both graders](../artifacts/qasper-source-copy-v1/triage-cases.json)

## Measurement and reproducibility

The source, trajectory and answer judgments use AI review. The primary reviewer saw masked system labels, graded trajectories before seeing predictions, then graded shuffled unique answers. Writing styles can still identify a system. A separate Qwen evaluator saw neither system labels nor primary grades. It agreed on final sufficient versus insufficient in 130 of 177 interpretable note judgments and on complete versus other in 169 of 217 distinct responses outside the deterministic rules. Of 669 evidence-grading calls, 513 returned a strictly valid label, 120 repeated only one label and 36 were ambiguous or unusable. The last group was excluded from the secondary comparison. [Masked evidence](../artifacts/qasper-source-copy-v1/final-evidence.json) · [All independent grades and parsing outcomes](../artifacts/qasper-source-copy-v1/second-grader-check.json)

On the 70 questions with interpretable secondary judgments for all arms, the primary grounded scores were 43.4% copy, 43.3% v4 and 47.1% recent text. The second reviewer scored the same cases at 44.5%, 44.4% and 43.3%. For source-versus-control additions on incomplete notes, it counted 8 versus 1. For isolated lines versus full notes, it counted 25 versus 27. It scored 44 of 62 verified-source answers complete, with 18 misses shared by both scoring passes. These include 15 abstentions graded by the same deterministic rule. The exact level depends on the grader. Both reviews leave room to improve reading even with supplied evidence, and neither justifies promoting the copy writer.

Some original references conflict with the rendered text. The paper on hybrid dialog networks describes evaluation on company support conversations, although its reference says “no” to testing outside bAbI. Another paper explicitly specifies 12 BERT blocks where the native answer is “unanswerable.” One article body consists mostly of conference formatting instructions, leaving its reported baseline margins unverifiable. The benchmark and source-based scores answer different questions. No human adjudication has been performed. This is a 24-paper development comparison of prose notebooks, and the copy condition changes selection, packing and rendering together. [Source audit with native references](../artifacts/qasper-source-copy-v1/source-review.json)

| Writer run, 87 updates and 78 QA calls each | Writer input / generated tokens | Writer generation time | Summed writer unit time | Run wall time including QA |
| --- | ---: | ---: | ---: | ---: |
| Current v4 prose | 210,614 / 61,523 | 1,921.4 s | 2,215.6 s | 834.0 s |
| Source-copy prose, including three repair calls | 309,421 / 35,442 | 1,153.4 s | 1,487.6 s | 911.9 s |

The copy run retained the full retry trail for one rejected accelerator placement before any generation. All logical writer updates succeeded. Parallel shards and startup delays contribute to wall time. The no-write recent-text baseline is paired with the annotated-source control in its run. Per-role token counts, generation times, end-to-end unit times and placement records are preserved for each stage. [Audited resource records](../artifacts/qasper-source-copy-v1/audits/)

Across the nine stages, the audits verified 1,720 completed units and independently recounted all 1,723 model requests, including the three repairs. The retained raw archives include the original prompts, outputs and completion records. Replaying the upstream F1 scorer returned zero differences over 374 primary/control predictions, 165 addition/isolation predictions and 176 position-test predictions. [Original-reference scoring implementation](https://github.com/THUDM/LongBench/blob/main/LongBench/metrics.py)

The following commands reproduce the tables from the sealed local artifacts without invoking a model.

```sh
.venv/bin/python -m scripts.analyze_qasper_source_copy
.venv/bin/python -m scripts.qasper_source_copy_interventions report
.venv/bin/python -m scripts.qasper_source_copy_position report
.venv/bin/python -m scripts.analyze_qasper_source_copy check-graders
.venv/bin/python -m scripts.analyze_qasper_source_copy cases
```
