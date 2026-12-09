# Diagnosing the QASPER notebook writer and reader

**Test source-backed evidence capture before fine-tuning either model. Validate free-form scores with human readers.** On the 40 previously studied papers, the scorer with deterministic checks estimated that giving the writer every question changed grounded QA from 49.3% to 53.9%. On 12 fresh papers the change was -3.0 points (95% interval -19.0 to +11.2). Adding the missing source statement to a blind note provided the strongest direct evidence about what fixes an answer. Both evidence omission and reader interpretation contributed to failures. [Presentation brief](../output/pdf/qasper-notebook-diagnosis.pdf)

**The automated scorer misclassified explicit abstentions.** It marked 380 of 510 literal ‘unanswerable’ outputs as another answer category, including 232 as fully correct. Counts are question/condition outputs and can include identical text. The frozen automated endpoint gave blind versus all-question scores of 50.0% vs 55.1% on development and 44.6% vs 48.5% on fresh papers. The corrected cohort estimates apply post hoc deterministic rules to explicit abstentions and unambiguous bare yes/no answers. They preserve all raw outputs. The remaining free-text and note-sufficiency grades still rely on the automated reviewer. [Guard implementation](../scripts/qasper_deterministic_grades.py) · [Rescored development observations](../artifacts/qasper-all-questions-diagnostic/report-guarded/observations.json) · [Rescored fresh observations](../artifacts/qasper-all-questions-diagnostic/fresh-report-guarded/observations.json)

## One shared notebook for every question on a paper

| Reader input | Development grounded % after checks | Development token F1 | Fresh grounded % after checks | Fresh token F1 |
| --- | ---: | ---: | ---: | ---: |
| Blind v4 notebook | 49.3 | 24.9 | 51.5 | 32.8 |
| All questions shown to writer | 53.9 | 32.9 | 48.5 | 31.8 |
| Most recent source text | 48.1 | 28.6 | 40.1 | 36.5 |
| Shared lexical sentence extractor | 46.5 | 30.4 | 44.7 | 31.8 |
| Shared annotated source excerpts | 66.8 | 49.2 | 55.6 | 40.7 |
| Four selected entries from blind notes | 37.1 | 20.3 | 40.8 | 30.1 |
| Four selected entries from question-aware notes | 54.9 | 32.2 | 45.7 | 29.1 |

The paired gain from advance questions was +4.6 points (95% interval -2.5 to +12.0) for development grounded QA and +8.0 points (95% interval +3.1 to +13.0) for token F1. On the fresh papers token F1 changed by -1.0 points (95% interval -17.7 to +15.0). The recent window had the highest fresh token F1 among inputs available without evidence annotations. The shared annotated packet and single-question source passage use evidence annotations as diagnostic controls. [Guarded development estimates](../artifacts/qasper-all-questions-diagnostic/report-guarded/metrics.json) · [Guarded fresh estimates](../artifacts/qasper-all-questions-diagnostic/fresh-report-guarded/metrics.json)

### What varies with the scoring rule

| Paired comparison or subset | Development | Fresh |
| --- | ---: | ---: |
| Grounded gain, all questions shown minus blind | +4.6 [-2.5, +12.0] | -3.0 [-19.0, +11.2] |
| Grounded gain, source-answerable questions only | +11.1 [+4.0, +18.4] | +9.4 [-3.5, +21.2] |
| Complete-evidence rate, all questions shown minus blind | +15.7 [+9.9, +21.5] | +22.4 [+9.4, +34.7] |
| Unsupported assertions, all questions shown minus blind | +4.2 [+0.3, +8.2] | +8.5 [-5.4, +22.7] |
| Grounded change, four-entry reader minus full blind note | -12.3 [-18.7, -6.1] | -10.7 [-17.2, -4.0] |

Entries are percentage-point differences with paired 95% intervals. The source-answerable slice uses 150 development questions and 35 fresh questions. As a further sensitivity check, I reviewed all four learned-writer answers for five fresh questions whose bodies support a natural answer despite an unanswerable reference. After revising those 20 decisions the fresh grounded scores were 56.9% blind and 54.9% all-questions, a difference of −2.1 points [−18.8, +12.5]. This exploratory re-reading changes the absolute scores more than the difference between writers. [Five-question source adjudication](../artifacts/qasper-all-questions-diagnostic/fresh-body-adjudication/guarded-sensitivity.json)

On the 80 original short-answer questions, averaged over prose and JSON, token F1 was 24.96 for blind notes, 33.18 for all-question notes, 29.00 for recent text, 53.99 for shared annotated excerpts and 52.64 for isolated annotated passages. The full-inventory result includes 91 additional questions. [Per-question data](../artifacts/qasper-all-questions-diagnostic/report/observations.json)

## Which intervention fixed a failed answer?

| Previously reviewed failure group | Paired test with the stock reader | Original automated grade | After deterministic checks | Second AI review |
| --- | --- | ---: | ---: | ---: |
| 33 incomplete blind notes, 24 questions | Relevant source statement / matched unrelated addition | 30/33 vs 24/33 | 29/33 vs 12/33 | 28/33 vs 0/33 |
| 30 misses with sufficient notes, 22 questions | Selected existing lines / entire original note | 13/30 vs 13/30 | 8/30 vs 9/30 | 4/30 vs 1/30 |

The source statement and unrelated statement came from the same paper, occupied the same position and differed in length by a median of zero tokens (maximum 11). Both edited versions fit the original budget. Under the original automated rubric, 8 cases succeeded only with relevant evidence and 2 only with the unrelated addition. The original sets were selected from earlier misses. The current reviewer regraded all answers, including the unchanged inputs. The grades diverged even after handling abstentions. For example, the automated scorer accepted a sham-edited abbreviation answer that confused embedding-based expansion with regex detection. The second review examined both shuffled responses against the source. I had previously inspected several illustrative responses. [Pair definitions](../artifacts/qasper-all-questions-diagnostic/qasper-allq-rescues-r01/cases.json) · [Second review of all 63 pairs](../artifacts/qasper-all-questions-diagnostic/intervention-second-review/summary.json)

On the same selected notes, token F1 was 54.7 with the source statement and 4.3 with the unrelated addition. The paper-paired difference was +52.3 points [41.1, 63.3]. Selecting the relevant lines from sufficient notes gave 8.3 F1 against 4.6 on whole notes, a paper-paired difference of +3.5 [−1.1, 9.3]. The intervention used annotated source evidence to select the sentence. A blind writer must still select it during ingestion. The automatic reader-side four-entry selector also reduced grounded accuracy on the complete blind cohorts. [Intervention F1 and intervals](../artifacts/qasper-all-questions-diagnostic/intervention-token-f1.json)

### First capture and later loss

I inspected the complete successful notebook chains for the 33 originally incomplete question/format cases, covering 24 questions on 18 papers. Each condition contributed 118 intermediate states. A fact counted as complete when its relation and material qualifiers could be recovered, including from a paraphrase. In the blind writer, 23 facts never reached that standard and 10 appeared and later disappeared. Among the 23 never-complete cases, one JSON update fell back when the annotated source chunk arrived. The other 22 processed the designated evidence through accepted updates. In the all-questions writer, 28 were complete at the end, four were never complete and one was lost. These counts describe deliberately selected failures. Estimating a population-wide omission rate would require a representative sample. [State-by-state review](../artifacts/qasper-all-questions-diagnostic/chain-review/summary.json) · [Source-chunk fallbacks](../artifacts/qasper-all-questions-diagnostic/chain-review/source-chunk-fallbacks.json)

Ten distinct notebook updates accounted for 11 observed fact losses. One question/format case lost its fact twice, and one update affected two questions. At every loss, the new note and the entire prior note fit in the budget together. The largest pair took 1,724 of 2,048 tokens. This is an exact token-count counterfactual. Extra text can still distract the reader, and a guard that reserves too much space for old notes can reduce capture of new evidence. The earlier additions-first and strict carry-forward experiments measured that tradeoff. [Transition sizes](../artifacts/qasper-all-questions-diagnostic/chain-review/summary.json) · [Earlier guard tests](qasper-writer-reliability-2026-12-02.md)

On the translation paper, blind JSON retained “English-Japanese” at updates 1 and 2. Update 3 lost the language pair while using 797 tokens, leaving 1,251 free. The all-questions JSON kept the language pair at all four updates and ended at 42 tokens. The corresponding prose comparison also recovered it. The final aware notebook on the full development cohort was typically shorter than the blind notebook, at a median of 377 versus 602.5 tokens. The information selected mattered more here than filling the allowance. [All-questions chains](../artifacts/qasper-all-questions-diagnostic/qasper-allq-support-r01/writer-chains.json) · [Blind chains](../artifacts/qasper-writer-replication/attempt-20261201T2046Z/report/chains.json) · [Final note sizes](../artifacts/qasper-all-questions-diagnostic/final-note-sizes.json)

### Three ways to fail the same QA pipeline

- **Missing evidence.** On the clinical abbreviation paper, the blind prose reader credited word embeddings with detecting abbreviations. The paper uses regular expressions for detection and embeddings for a different step. Inserting the detection sentence recovered “regular expressions” in both notebook formats. The unrelated addition did not recover it.
- **Wrong role despite sufficient evidence.** The all-questions JSON note on the vaccination paper distinguished 8,259 annotated tweets from 6,472 annotated twice. Its reader returned 6,472. The all-questions prose reader and the shared-source reader both returned 8,259.
- **Reference error.** The annotation for that same question gives 27,534, the number of filtered tweets. A reader can earn exact match by choosing the wrong population. [Answers and notes](../artifacts/qasper-all-questions-diagnostic/report/observations.json) · [Verified source](../artifacts/qasper-all-questions-diagnostic/verified-source-amendment.json)

## What to do next

1. **For questions supplied upfront, keep the all-questions writer as the learned comparison.** Freeze the question order, one shared note per paper, and the lexical extractor. Repeat on a larger paper-disjoint development sample before adopting it. Performance on the 12 fresh papers leaves a meaningful gain or loss plausible.
2. **For questions that arrive later, prioritize evidence capture at ingestion.** Compare the current blind v4 writer and recent-text baseline with one change that copies a small number of source-backed factual statements into the note at each update. Select without the downstream questions, and store the entity, relation, value and units together. Keep source text and identifiers inside the same 2,048-token allowance. Record whether a needed fact was first captured, was later lost, or was present but misread. Test whether restoring old entries *after* accepting the new candidate, only when both fit, adds value. Evaluate new capture and grounded answers as well as retention.
3. **Use the next failure distribution to decide on training.** If source selection still misses recoverable evidence on new papers, use paper-disjoint QASPER evidence labels to supervise a writer or sentence selector. If independently verified notes consistently contain the right answers and the same errors persist with isolated evidence, build a reader training set from frozen notes, including role confusions, multi-part answers and appropriate abstentions. Advance a change on a positive paired grounded-QA result with an acceptable unsupported-answer rate and measured inference cost. Reserve the 397 test papers for the selected pipeline. The earlier QASPER-fine-tuned LED reader scored 10.09 F1 against stock Qwen's 24.96 on identical blind notes, so a generic checkpoint swap has already been tested. [Fine-tuned reader comparison](qasper-finetuned-reader-results-2026-12-02.md) · [Previous writer guard experiments](qasper-writer-reliability-2026-12-02.md)

## What was measured

The development comparison covers all 171 original questions on 40 previously studied QASPER training papers, including the original 80 short-answer questions. The writer received all 2–12 question texts for its paper together, in fixed order, on every update and repair. Each paper produced one final prose notebook and one final JSON notebook per learned condition. The reader saw one question and one final note at a time. QASPER provides questions from people who read the title and abstract and answers and supporting passages from separate annotators. [QASPER paper](https://aclanthology.org/2021.naacl-main.365/) · [Frozen comparison](../artifacts/qasper-all-questions-diagnostic/qasper-allq-writers-r01/protocol.json) · [Question inventory](../artifacts/qasper-all-questions-design/paper-questions.json)

The stock Qwen3-4B-Instruct-2507 writer and reader used the pinned checkpoint, FP16, greedy decoding, seed 0 and verified NVIDIA A10 hardware. The two learned arms shared source order, chunks, a 2,048-token storage allowance, format checks and the v2 reader prompt. Only the question-aware writer received the question list. All its stored keys, questions and repeated instructions inside a note consumed notebook space. The evaluators kept answers and evidence annotations outside the writer inputs. The largest annotated shared packet was 1,776 tokens on development and 1,430 on fresh papers. [Model and execution manifest](../artifacts/qasper-all-questions-diagnostic/qasper-allq-writers-r01/packet/manifest.json) · [Measured final note sizes](../artifacts/qasper-all-questions-diagnostic/final-note-sizes.json)

Each shared evidence packet contained deduplicated excerpts ordered as in the source. The source-only control gave the reader the annotated passage for its particular question. Recent text retained the last 2,048 source tokens. The lexical extractor selected source sentences incrementally for the complete question list under one shared budget. The reader selector kept up to four existing lines or top-level JSON fields ranked by overlap with the current question, retaining source order. No annotations were used in those two lexical methods. [Control implementations](../scripts/qasper_notebook_diagnosis.py) · [Reader selector and rating prompts](../scripts/qasper_grounded_review.py)

We froze 12 further papers and their 46 original questions before examining new answers. They came from the native training split, four per paper-length group, with a deterministic selection order and checks against the earlier cohort and reserved IDs. This small confirmation has fewer original single-span questions and more questions with unanswerable annotations. The 397 reserved test papers remain available for a final, single evaluation after model selection. [Fresh selection](../artifacts/qasper-all-questions-diagnostic/fresh-selection.json) · [Reserved test inventory](../artifacts/qasper-writer-reliability/reserved-scrolls-qasper-test.json)

### How to read the scores

Grounded accuracy gives credit for a complete, source-correct answer when the actual reader input contains sufficient evidence. A question marked unavailable under the frozen rubric earns credit for an explicit abstention. An abstention on an answerable paper counts as a miss even if the writer left the fact out. We averaged questions within paper, weighted papers equally and averaged prose and JSON for learned-writer summaries. Intervals use 10,000 paired whole-paper resamples within length groups. LongBench-style token F1 takes the best reference and uses the pinned English scorer. The full-inventory F1 values use this scoring convention on native QASPER annotations. [Analysis code](../scripts/analyze_qasper_all_questions.py) · [LongBench paper](https://aclanthology.org/2024.acl-long.172/)

The development source audit classified 150 questions as answerable from the rendered paper, 12 as limited, often by an omitted table, and nine as unanswerable. One paper reported both 27,534 filtered tweets and 8,259 labeled tweets. The qualification and corrected shared evidence were frozen before examining the new answers. Grounded scoring uses 8,259 for the question about the labeled dataset. Reference F1 retains 27,534. [Source amendment](../artifacts/qasper-all-questions-diagnostic/verified-source-amendment.json) · [Evidence and source qualifications](../artifacts/qasper-all-questions-diagnostic/qasper-allq-controls-r01/evaluation-only.json)

The fresh endpoint retained the native answerability labels and original body alignment. Reviewing all 11 questions marked unavailable or limited found examples where the body supports a natural answer. The multimodal translation paper names its Calixto baseline, and the citation paper describes deriving its evaluation corpus from S2-GORC. The separate 35-question result restricts the comparison to fresh questions with a body-aligned, answerable annotation. [Fresh source review and passages](../artifacts/qasper-all-questions-diagnostic/fresh-source-sensitivity.json)

## Reviewer reliability and execution

The original semantic reviewer used the same Qwen checkpoint as the writer and reader. It rated notebook sufficiency without seeing the QA outputs, then graded shuffled answers in a separate pass. This can favor familiar phrasing and question-shaped notes. A separately masked Codex review sampled one case per paper and preferentially covered previously ungraded questions. The reviewers agreed on sufficient versus incomplete evidence in **31/52** cases and complete versus other answers in **30/52**, rising to **33/52** after deterministic scoring checks. Agreement on the 160 archived blind-note cases was 122/160 for sufficiency and 98/160 for correctness. A second post hoc paired check used the same one preselected question per paper, alternating notebook formats and masking the two writer conditions. It found 22/40 grounded with questions visible vs 18/40 blind on development, and 7/12 vs 7/12 on fresh papers. Some examples were familiar from the earlier reviews. Both reviews used AI. Human adjudication of notes and answers would provide an independent basis for training decisions. [Paired audit protocols and results](../artifacts/qasper-all-questions-diagnostic/paired-independent-review/summary.json) · [Independent ratings](../artifacts/qasper-all-questions-diagnostic/independent-review/comparison.json) · [Sealed evidence ratings](../artifacts/qasper-all-questions-diagnostic/qasper-allq-support-r01/sealed.json)

Across the two cohorts the study produced 2,700 scored QA outputs across all arms, including matched controls and reused answers. The upstream F1 replay had zero mismatches. The 320 historical control answers had byte-identical questions and contexts. When a batched reviewer returned too many or too few ratings, its original output was retained and each affected item was assessed separately. None of the writer/QA predictions was replaced on the basis of its score. [Reuse verification](../artifacts/qasper-all-questions-diagnostic/qasper-allq-controls-r01/reuse-verified.json) · [Fresh observations](../artifacts/qasper-all-questions-diagnostic/fresh-report/observations.json)

| Measured new inference | Calls | Input tokens | Output tokens | Summed generation time | Summed end-to-end unit time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Notebook writes and repairs | 410 | 921,713 | 148,797 | 77.6 min | 100.5 min |
| Research QA and interventions | 2,318 | 1,746,561 | 31,150 | 19.9 min | 147.2 min |
| Automated evaluation, including individual ratings | 2,708 | 1,578,865 | 11,627 | 9.6 min | 184.3 min |

Independent replay checked 5,436 rendered input prompts and token counts, model identity, budget checks, writer predecessors and collected unit coverage. The overlapping allocations spanned 83.4 minutes from first reservation to final service stop. Successful workers ran for a combined 7.56 hours. Four incompatible GPU placements exited before loading weights. One other initialization stopped with zero registered functions. Only unstarted work was replaced. Raw failures, checksums and zero-runner receipts are retained. [Measured accounting](../artifacts/qasper-all-questions-diagnostic/presentation-evidence.json) · [Per-stage audits](../artifacts/qasper-all-questions-diagnostic/audits) · [Original diagnostic plan](qasper-all-questions-diagnostic-plan.md)

Run `.venv/bin/python -m scripts.qasper_deterministic_grades` at the repository root to reproduce the corrected cohort metrics and intervals locally from the frozen observations. The audit records the original grade, replacement and rule for each changed answer.

## Answer types, sufficient notes and common evidence

| Native answer type | Development questions | Grounded blind / all % | Fresh questions | Grounded blind / all % |
| --- | ---: | ---: | ---: | ---: |
| free form | 21 | 51.3 / 34.6 | 6 | 37.5 / 68.8 |
| free form/multiple spans | 1 | 0.0 / 50.0 | 0 | — |
| multiple spans | 23 | 57.9 / 63.2 | 10 | 50.0 / 46.9 |
| single span | 100 | 49.9 / 59.3 | 14 | 56.0 / 69.0 |
| single span/unanswerable | 2 | 50.0 / 50.0 | 0 | — |
| unanswerable | 12 | 50.0 / 28.1 | 8 | 58.3 / 12.5 |
| unanswerable/yes no | 0 | — | 1 | 0.0 / 0.0 |
| yes no | 12 | 31.8 / 59.1 | 7 | 37.5 / 56.2 |

Development readers gave complete answers on 146/224 sufficient, source-answerable blind inputs and 180/270 sufficient all-questions inputs. These conditions have different denominators. Across the same 125 questions judged answerable with sufficient shared annotated evidence, paper-macro grounded accuracy was 54.0% for blind notes, 59.0% for all-question notes and 80.7% for the shared excerpts. The isolated-source reader's semantic answer correctness across all items was 72.0%.

Fresh readers gave complete answers on 33/52 sufficient, source-answerable blind inputs and 41/65 sufficient all-questions inputs. These conditions have different denominators. Across the same 30 questions judged answerable with sufficient shared annotated evidence, paper-macro grounded accuracy was 59.0% for blind notes, 62.2% for all-question notes and 65.0% for the shared excerpts. The isolated-source reader's semantic answer correctness across all items was 80.0%.

Within the prose format, showing all questions changed grounded accuracy by +1.8 points (95% interval -7.0 to +10.8) on development and +2.1 points (95% interval -15.3 to +19.4) on fresh papers. For JSON the corresponding differences were +7.3 points (95% interval -2.6 to +17.4) and -8.1 points (95% interval -29.2 to +11.1). Groups with few papers or a single mixed annotation are descriptive.
