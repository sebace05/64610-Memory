# Native QASPER question-type comparison at 1,024 tokens

The evaluation covered 19 papers with one original explanation and one original numeric question apiece.

| Question type | Prose F1 | JSON F1 | JSON minus prose | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Explanation | 11.36 | 14.06 | +2.70 | [-2.95, +8.59] |
| Numeric | 29.51 | 16.85 | -12.65 | [-27.95, +0.39] |

The primary difference between the two gaps was **+15.35 F1 points** with a paired paper-resampled 95% interval of [+0.43, +32.92].

Total A10 allocation including calibration and shutdown was 1.45 hours. The independent scorer reproduced 76 fresh F1 values.

The result applies to papers with both native question types and source-supported answers. The smaller paper count limits precision.
