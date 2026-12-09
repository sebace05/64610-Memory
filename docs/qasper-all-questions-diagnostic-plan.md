# A diagnostic plan for the QASPER notebook

**Give the writer every original question for its paper together, keep one shared notebook per format, and test the same reader on that notebook.** Compare it with the saved question-blind notebooks and with a notebook containing verified source evidence. The comparison measures how much knowing the intended uses helps the writer. The evidence control tests what the reader can recover when the relevant information survives.

For a notebook meant to answer questions that arrive later, the main research objective is grounded QA on unseen questions after one pass through the paper. The all-questions condition measures the benefit of advance knowledge and can supply examples of what the blind writer missed. For an application that receives its questions upfront, the all-questions condition is itself the task. Its evaluation still needs new papers with their own complete question sets.

## What the existing data establish

The 40 development papers contain **171 original QASPER questions**, with 2–12 questions per paper. The earlier study selected 80 single-span questions with evidence in opposite halves of each paper. Twelve of the 171 have unanimous unanswerable annotations and three have disagreement about answer type. The complete question inventory preserves each original ID and text and fixes the order using paper and question IDs. [Question-only inventory](../artifacts/qasper-all-questions-design/paper-questions.json) · [Scope and token audit](../artifacts/qasper-all-questions-design/scope-audit.json) · [Original selection](../game_memory/qasper_pilot_sample.py)

On the earlier subset, one reviewer found 33 incomplete notes and 30 misses on sufficient notes among 154 source-answerable question/format pairs. A further 20 source-correct blind-notebook answers earned zero token F1. These observations support investigating evidence selection, reader interpretation and scoring. They give little basis for choosing a component to fine-tune from the counts alone. The same reader scored 24.96 token F1 on the blind notes, 29.00 on the recent 2,048 source tokens and 52.64 on the annotated passage for each question. [Previous diagnosis](qasper-question-aware-writer-2026-12-02.md) · [Matched controls](../artifacts/qasper-writer-reliability/qasper-retention-full-r01/report/reference-controls.json)

## 1. Run one paired comparison

Use the same 40 papers, paper text, chunk order, 2,048-token notebook budget, format checks, stock Qwen checkpoint and reader prompt. In the all-questions condition, pass the complete, fixed list of question texts at every write and repair. Keep answers, annotations and evidence locations on the evaluator side. Count the supplied questions in writer input usage. Any questions the writer copies into persistent memory consume notebook space. After the final update, ask the reader each question in isolation using the same final notebook for every question on that paper.

| What the reader receives | What the comparison tests |
| --- | --- |
| Saved blind v4 notebook | Current performance when future questions are unknown. Reuse the existing predictions on the original 80 and score the other 91 from the saved notes. |
| A notebook written with all questions visible | How advance knowledge changes evidence coverage and downstream QA on the exact same questions. |
| One shared 2,048-token collection of verified source excerpts per paper | Whether the reader can answer from the necessary facts with the other questions' evidence present. The evaluator uses QASPER evidence annotations to construct this diagnostic control. |
| Most recent 2,048 source tokens | What a simple question-blind memory achieves at the same storage budget. |

Build the shared evidence control in source order, deduplicate excerpts, and include no question-to-passage mapping or reference answers. For the original 80 questions, each paper's two selected passages together take **87–616 Qwen tokens**, with a median of **253** before any format overhead. For the full 171, 137 questions have answerable annotations whose evidence strings all match body paragraphs exactly. Some other annotations refer to material outside those paragraphs, and two answerable questions have no annotated evidence. Verify those against the actual rendered input. Record absent evidence, disputed readings or budget overflow per question. Report a common verified denominator for comparisons with this control. QASPER supplies independent answer and evidence annotations that make this check possible. [Offline feasibility audit](../artifacts/qasper-all-questions-design/scope-audit.json) · [QASPER paper](https://aclanthology.org/2021.naacl-main.365/)

The two learned-writer conditions alone require 244 new primary writer updates across 80 prose/JSON chains, 342 reader answers on new notes and 182 additional reader answers on saved blind notes. Repairs and control-condition answers are additional. These are planned counts.

## 2. Locate the failure and change one input

First establish what each question asks and whether the rendered paper supports an answer. Before viewing predictions, have a reviewer identify the minimal sufficient evidence and judge each final note against it. Accept paraphrases and require the correct entity, relation, qualifiers and units. Have a second reviewer independently assess disputed cases and a sample of apparent successes.

| Observation | Paired test with the same reader | First remediation to try |
| --- | --- | --- |
| The paper supports the answer, but the note omits a necessary fact | Inspect every update after the supporting text arrives. Record first capture, later loss, recovery, check rejection and fallback. Add the missing source statement to a copy of the final note and compare with a same-position, similar-length irrelevant edit inside the same budget. | If the fact never enters, try selecting a source sentence at ingestion. If it enters and later disappears, test a carry-forward rule for supported entries while space remains. Measure new capture as well as retention. |
| The note contains enough evidence, but the reader misses | Compare the whole note with just the sufficient lines from that same note, preserving their wording. If the reader still fails, try the verified source excerpt alone. | If isolation recovers the answer, try evidence selection before answering. If the reader also misses on a clear source excerpt, inspect role confusion, multi-part answers and abstention before testing a reader change on frozen inputs. |
| A supported answer earns a low benchmark score, or the source is ambiguous | Compare the answer with independent source judgments and the original annotation. Preserve the benchmark score and record the disagreement. | Improve the evaluation rubric and report both measures. |

An all-questions writer can put an answer directly in its notebook or make existing evidence more prominent. Its QA score reflects both evidence selection and presentation. The paired edits test whether a specific change to the evidence a reader sees actually recovers the answer.

## 3. Choose a fix on new papers

Use the **per-paper fraction of questions answered correctly with source and notebook support** as the main outcome. Count a correct abstention for a genuinely unanswerable question. An abstention on a paper-answerable question counts as an end-to-end miss even when the notebook omitted the evidence. Report benchmark F1 on the fixed 80 for continuity, and give evidence coverage, reader accuracy on sufficient notes, unsupported answers and results by answer type across all 171. Keep the formats paired and use whole-paper bootstrap intervals. Track generated tokens and wall time for each intervention.

Advance the smallest change that recovers a repeatable class of misses. For questions known in advance, compare a learned writer with a simple extractor that retains high-overlap source sentences for the full question list under one shared budget. For future questions, compare the improved blind system with both v4 and recent text. Confirm the chosen change on fresh development papers against its matched baseline and check for increased unsupported answers. If both components show gains, run both readers on both writers' saved notes to see whether the gains combine. Fine-tune the component with demonstrated recoverable errors if the simpler intervention leaves a material gap. Use paper-disjoint training data and evaluate the chosen system once on the 397 reserved papers after model selection. [Reserved evaluation](../artifacts/qasper-writer-reliability/reserved-scrolls-qasper-test.json)
