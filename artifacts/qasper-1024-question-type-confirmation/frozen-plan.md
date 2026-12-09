# Native QASPER explanation and numeric comparison

The first Modal experiment is frozen and awaits compute authorization. It uses **19 unseen papers and 38 original QASPER questions**, with one explanation and one numeric question per paper. Nine papers come from native QASPER training and ten from native validation. The paper inventory is disjoint from the adapter training and selection sets, recorded earlier evaluations and the protected SCROLLS test identities. The protected test member stayed closed. “Unseen” refers to this project and the verified tuning lineage.

## Cohort and measurement

The high-recall screen yielded 81 possible papers. A matching numeric literal can denote a year, dataset name or different population. Source review admitted the pairs in the frozen roster after checking the required answer against the rendered paper. Two numeric questions can be answered by straightforward arithmetic from the rendered values, and one has its count in a body passage outside the original table annotation. Both formats receive the same source chunks. The writer receives one chunk and its previous notebook per update. Reader questions and scoring references never enter the writer prompt. Gold references and evidence-review records stay outside the remote packet.

Source lengths place five papers in the 1,025–4,096 band, thirteen in the 4,097–8,192 band and one in the 8,193–16,384 band. The budget is a hard **1,024 saved Qwen tokens** in both formats. The writer uses the same v4 prompt and existing validation, up to two repairs and previous-valid-state fallback. The reader uses the same v2 template, both prior 1,024-token LoRA checkpoints and the pinned Qwen3-4B-Instruct-2507 base and tokenizer. The source chunk cap is 2,048, model compute is FP16 and decoding is greedy with seed zero. The writer and reader generation caps are 10,240 and 128 tokens.

The primary estimate is one difference per paper. Subtract the numeric JSON-minus-prose token F1 gap from the explanation JSON-minus-prose gap, then average papers equally. Use 10,000 paired paper bootstrap draws within the source-length strata with seed zero. Report both format means for each question type, paired 95% intervals, false abstentions, actual stored tokens, repairs, fallbacks and elapsed times. An independent scorer replays every answer. Inspect completed chains for examples of evidence never captured, evidence lost in a later update and reader errors with sufficient evidence. The source cohort and results remain separate from the earlier 76-question run. The earlier planning variance implies a detectable difference of roughly 16 F1 points with 19 papers, so the observed interval will determine the precision of the result.

## Modal workload

One NVIDIA A10 at a time. Verify all 30 reader calibration outputs before starting the first block. Each next block requires the previous block's completed trace audit and verified shutdown. Stop if calibration, provenance, coverage, token limits, or allocation checks fail. Retain partial work and call receipts.

| Stage | Notebook updates | Reader calls | Calls before writer repairs |
| --- | ---: | ---: | ---: |
| Original-note calibration | 0 | 30 | 30 |
| Fresh block 0, 9 papers | 62 | 36 | 98 |
| Fresh block 1, 10 papers | 64 | 40 | 104 |
| **Total** | **126** | **106** | **232** |

The maximum is **484 model calls** including up to two repairs per write. The previous A10 allocation rate predicts about **87 minutes** including calibration. The proposed **3-hour aggregate hard cap** includes calibration, startup and shutdown. The launcher requires a new authority receipt tied to the runtime plan. First-stage runtime plan SHA-256 is `3f0656fa42c6e885eb531e0e93ee2d5df8ffe389ba5fbd943a94be99e1cd497f`.

## Same-facts control after the first experiment

The existing frozen control feeds Liam's same 1,024-trained reader identical source-backed passages and fact order as prose or JSON, in compact and expanded renderings. It covers 33 questions from 23 papers in the earlier held-out cohort and uses **132 reader calls**, zero writer calls and a separate **30-minute A10 cap**. The exact packet passed local checks of every source span, rendering, reader prompt, tokenizer length and adapter hash. The question roster differs from the native-pair study, so report the control as its own comparison.

The frozen reader-only runner requires explicit authorization and verified shutdown, accounting and independent scoring from the first experiment. Its primary estimate is the compact JSON-minus-prose F1 gap minus the expanded gap. It reports both gaps, false abstentions and whole-paper paired 95% intervals. Its runtime plan SHA-256 is `30d1f66f5dae6234188bbbd4d684808bd39dab91d1e661ee5201b481c0df0479`. Both stages share the approved serial order and have separate caps totaling **3.5 hours**.

[Native paper and question review](packet/source-review.json) · [Native study manifest](packet/manifest.json) · [First-stage A10 runtime plan](runtime/plan.json) · [Same-facts CPU verification](same-facts-preflight.json) · [Same-facts A10 runtime plan](same-facts-runtime/plan.json)
