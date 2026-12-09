# QASPER question types and notebook format

Both stages used Liam’s frozen reader. The first stage also used his frozen writer and a 1,024-token notebook cap.

## Native QASPER on unseen papers

The study paired one explanation and one numeric question on each of 19 papers.

| Native question type | Prose F1 | JSON F1 | JSON minus prose [95% interval] | Prose / JSON abstentions |
| --- | ---: | ---: | ---: | ---: |
| Explanation | 11.36 | 14.06 | +2.70 [-2.95, +8.59] | 8 / 6 |
| Numeric | 29.51 | 16.85 | -12.65 [-27.95, +0.39] | 6 / 10 |

The paper-paired explanation-minus-numeric change in the JSON gap was **+15.35 [+0.43, +32.92] F1 points**.
The interval supports a larger JSON advantage on explanations than on numeric questions in this cohort.

## Same source facts in both reader inputs

The control used 33 questions from 23 papers in the earlier cohort.

| Rendering length | Prose F1 | JSON F1 | JSON minus prose [95% interval] |
| --- | ---: | ---: | ---: |
| Compact | 40.12 | 38.22 | -1.90 [-4.96, +0.83] |
| Expanded | 35.66 | 41.24 | +5.58 [-0.21, +13.37] |

The compact-minus-expanded change in the JSON gap was **-7.49 [-14.82, -1.19] F1 points**.
The interval supports a larger JSON advantage under the expanded rendering for these supplied facts.
This comparison holds the source paragraphs and their factual content fixed. The rendering lengths and provenance wording vary.

## Execution

| Native format | Median final tokens | Writer repairs | Fallbacks | Writer generation min | Writer elapsed min |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prose | 809 | 15 | 2 | 38.38 | 40.52 |
| JSON | 743 | 16 | 2 | 35.17 | 37.39 |

Total reserved-to-stopped A10 time was **1.54 hours**.
The independent scorer replayed 76 native scores and 132 same-facts scores.

[Native predictions](results.json) · [Native paired estimates](question-type-results.json) · [Same-facts predictions and estimates](qasper-1024-same-facts-v1/results.json)

## Scoring and notebook evidence

The standalone number-word sensitivity changed 1 prediction score. The explanation-minus-numeric interaction became **+10.09 [-2.26, +24.95] F1 points**. The frozen LongBench score gives zero overlap to `3` against `three`.

For the prespecified review, I sealed the evidence labels before seeing any reader answers. For numeric questions, 4 of five prose notes and 4 of five JSON notes retained enough evidence. The five-paper review is a diagnostic sample.

The failure review found a false abstention on paper 1809.01060. Both readers abstained even though both final notes recorded an F-score of 0.72. The earlier states on the same paper show JSON initially captured a shift toward discourse coherence, then lost that explanation in a later rewrite.

[Scoring sensitivity](numeric-score-sensitivity.json) · [Evidence and answer review](diagnostics/summary.json)
