# Completed public Qasper evaluations

The main notebook and full-article comparisons cover the same 200 questions on 148 papers. The [combined CSV](../predictions.csv) has one row per question and system, with 200 rows for each of 17 conditions. Public block numbers run from zero to seven. The 71 previously examined questions are in blocks zero through two. The other five blocks contain 129 questions.

| Data | What it contains |
|---|---|
| [All budgets](all-budgets.json) | Per-question predictions, format comparisons, paired intervals, and original scorer replay |
| [512](budgets/512), [1,024](budgets/1024), [2,048](budgets/2048) | Frozen protocol, per-question traces, notebook scores, and writer and reader accounting at each budget |
| [Selected reader](selected-reader) | Both 1,024-token readers on identical final notebooks, with reference-type and question-prefix controls |
| [Full-paper readers](full-paper) | All five reader checkpoints given the full article, and within-reader comparisons with notebooks |
| [Answerability](answerability.json) and [stock question types](stock-question-types) | Abstentions, question strata, and their denominators |
| [Source evidence](selected-source-evidence.json), [paired retention](paired-retention.json), and [format agreement](selected-format-agreement.json) | Supporting passages, changes across rewrites and prediction disagreements |
| [Stock and tuned JSON at 2,048 tokens](stock-versus-tuned-json-2048.json) and [matched system means](matched-system-means.json) | Same-budget and cross-budget comparisons on the release |
| [Additional controls](controls) | Fixed passages at 1,024 tokens on 200 questions, stock re-rendering of identical entries on 197, the reader source pilot, and the previously reviewed semantic panel |
| [Figure](longbench-qasper-tuned-budgets.pdf), [compute](allocation.json), and [protocols](protocols) | The report figure, allocation accounting and prespecified comparisons |
| [Provenance and checksums](files.json) | Each scored file’s original project path and SHA-256 |

The CSV uses a 0–100 F1 scale. In the per-paper JSON and original scored records, individual predictions use 0–1. The stock natural-language writer used bullets. The tuned natural-language writer was prompted for connected paragraphs. A budget comparison changes both the saved-text allowance and the fitted adapters. Counts for supplementary controls and reviewed panels are recorded in their own files.

The [raw traces](../raw) contain the original exported run bundles for eight blocks at each budget plus the reader-only allocations. The paired 1,024-token readers share writer histories. The full-paper run reused 67 earlier full-paper answers from the evidence-trained reader. The reader-only folder includes the run that produced them. Each [case page](../README.md#question-index) presents the reader-visible note. The raw bundles also retain failed drafts, retries and model token counts.
