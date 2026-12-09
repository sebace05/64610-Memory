# Held-out 1,024-token prose versus JSON

**Format difference uncertain.** The interval includes zero. The comparison leaves the direction of the difference uncertain. A claim of practical equivalence would require a prespecified margin and tighter uncertainty.

Both formats used the same pair of budget-trained adapters on **27 papers**. The primary analysis used **76 originally answerable questions from 26 papers**. The separate A10 calibration matched all 30 original answers after normalization.

| Reader input | Answer F1 |
| --- | ---: |
| Prose | 19.71 |
| JSON | 19.44 |
| JSON minus prose | -0.27 |

The paired 95% interval was **[-7.30, +6.06] F1 points**. The interval resamples whole papers within source-length strata and weights questions equally.

## How to use this result

The original 1,024-token pilot observed a +29.8-point JSON advantage on eight selected extractive questions. This held-out cohort covers a broader mix of answer types, so compare the direction and uncertainty of the estimates. Cite the new gap and interval for the larger cohort.

The comparison measures the two complete memory workflows at one shared budget. The writer can retain different facts in each format. The result therefore speaks to the practical choice of format at 1,024 tokens with these adapters. An experiment that renders the same facts in both formats would isolate the effect of how the reader sees those facts.

## Answer behavior and usage

On the primary questions, JSON scored higher on 20, prose scored higher on 17, and 39 tied.

Correct abstentions on the 12 unanswerable questions were 11 for prose and 11 for JSON.
False abstentions on the 76 answerable questions were 32 for prose and 30 for JSON.

| Format | Median final notebook tokens | Fallbacks / updates | Writer calls | Writer generation seconds | Reader generation seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prose | 795 | 5 / 97 | 124 | 3638.0 | 38.1 |
| JSON | 809 | 2 / 97 | 121 | 3021.0 | 44.9 |

Aggregate allocation was 2.21 A10 hours including calibration, startup and shutdown. The independent scorer reproduced all 176 fresh F1 values.

[Machine-readable results](results.json) · [Independent verification](independent-verification.json) · [Frozen manifest](packet/manifest.json)
