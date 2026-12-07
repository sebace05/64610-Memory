# QASPER reader v2 on corrected-writer notes

This pilot follows the requested order: make complete final notes with the
corrected writer LoRA, then retrain the reader using those exact notes and more
questions that the notes cannot answer. The writer adapter came from the
[writer-first pilot](qasper-writer-finetune-v1.md). That pilot did not establish
a writer-quality improvement, so results here describe reader behavior on a
changed, exploratory note distribution; they cannot certify the writer.

## Matched full-system comparison

The requested comparison changes **both** models together: stock Qwen writer
plus stock Qwen reader versus corrected-LoRA writer plus selected reader LoRA.
Both systems use the same seven original QASPER development papers, the same
question-blind writer chunks and v4 prompt, the same 2,048-token notebook
limit, and the same reader prompt. Each answers eight originally answerable and
seven originally unanswerable questions from prose notes, then the same
questions from JSON notes. Results are scored against the original QASPER
answers, so a fact lost by the writer counts against the complete system.
The stock writer generated 42 fresh updates for this comparison; all complete
chains passed the same audit as the fine-tuned writer's 42 updates.

| Note format | Complete system | Answerable F1 | Exact answers | Correct `unanswerable` |
| --- | --- | ---: | ---: | ---: |
| Prose | Stock writer + stock reader | 0.394 | 1/8 | 6/7 |
| Prose | LoRA writer + LoRA reader | **0.489** | 1/8 | 6/7 |
| Structured JSON | Stock writer + stock reader | 0.385 | 1/8 | 6/7 |
| Structured JSON | LoRA writer + LoRA reader | **0.491** | **2/8** | **7/7** |

The fine-tuned pair has higher answer F1 in both formats and one more correct
abstention in JSON. Exact answers remain rare, and per-question changes are
mixed (prose: three F1 gains, two losses, three ties among answerable cases;
JSON: two gains, three losses, three ties). The seven-paper sample is too small
to establish a general improvement. Four papers overlap the project's older
reader gate, though none trained or selected this new reader. The writer LoRA
also failed its earlier independent fact-retention check, so these results do
not qualify it as a better writer.

The stock writer used 104,753 input and 21,684 output tokens, 1,225.68 seconds
of generation, and 1,252.10 seconds end to end. The LoRA writer used 109,230
input and 25,410 output tokens, 1,855.36 seconds of generation, and 1,894.80
seconds end to end. The stock reader used 23,272 input and 320 output tokens,
20.51 seconds of generation, and 35.40 seconds for its stage; the LoRA reader
used 26,633 input and 174 output tokens, 15.08 seconds of generation, and
46.33 seconds for its stage. The reader input counts differ because the writers
produced different notes. [All-stock raw results](../artifacts/qasper-reader-new-writer-v2/end-to-end-stock-r01/report.json) ·
[both-LoRA raw results](../artifacts/qasper-reader-new-writer-v2/end-to-end-adapted-r01/report.json) ·
[audited stock-writer chains](../artifacts/qasper-reader-new-writer-v2/dev-stock-writer-notes-r01/audited-report.json).

## Final-note budget test

The same completed writer and reader checkpoints were tested with 512, 1,024,
and 2,048 tokens available for each final notebook. This is an **inference-time
budget test**, not three separate LoRA training runs. The seven development
papers, 2,048-token source chunks, question-blind writer prompt, reader prompt,
and original QASPER questions and answers stayed fixed. The two smaller-budget
packages copy the original writer inputs and references byte-for-byte. The
notebook limit is the only experimental setting changed; package version and
provenance fields record the new condition. The existing 2,048-token
runs above supply that row; 512 and 1,024 generated fresh writer chains.

Each format has eight originally answerable questions and seven originally
unanswerable questions. `U` counts exact `unanswerable` replies on the latter.
The system column changes both writer and reader together.

| Notebook limit | System | Prose answer F1 | Prose exact | Prose U | JSON answer F1 | JSON exact | JSON U |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | Stock writer + stock reader | 0.358 | 1/8 | 6/7 | 0.264 | 0/8 | 5/7 |
| 512 | LoRA writer + LoRA reader | 0.327 | 1/8 | 6/7 | 0.295 | 0/8 | 6/7 |
| 1,024 | Stock writer + stock reader | 0.193 | 0/8 | 7/7 | 0.277 | 0/8 | 5/7 |
| 1,024 | LoRA writer + LoRA reader | 0.397 | 1/8 | 6/7 | 0.417 | 1/8 | 7/7 |
| 2,048 | Stock writer + stock reader | 0.394 | 1/8 | 6/7 | 0.385 | 1/8 | 6/7 |
| 2,048 | LoRA writer + LoRA reader | 0.489 | 1/8 | 6/7 | 0.491 | 2/8 | 7/7 |

The fine-tuned pair improves as its notebook allowance increases and has its
best answer F1 at 2,048 in both formats. At 512, it trails stock slightly in
prose and leads slightly in JSON; the equal-format average is effectively tied
(0.311 versus 0.311). Stock prose is non-monotonic, falling to
0.193 at 1,024, so the large 1,024 prose gap is not evidence of a stable LoRA
effect. The comparison changes both models together and the notes they see;
it cannot assign gains to the writer or reader separately. Eight answerable
questions per format and one run per condition make these descriptive results.
Four papers also overlap the older project reader gate, as described above.

All four new writer runs completed 42 updates and passed complete-chain audits,
producing 14 final notes apiece within their declared budgets. The audits
verify source chunks, prompts, saved states, token counts, and model traces;
they do not judge whether an accepted note retained every useful fact. Chain
inspection found a concrete retention failure: on paper `1611.08661`, the
stock 1,024-token JSON note shrank from 644 to 58 tokens on its last update and
lost `TransE`, the answer to the selected baseline question. The fine-tuned
512-token JSON note similarly shrank from 384 to 68 tokens. At 1,024 the
fine-tuned note retained `TransE` and its reader answered exactly; at 2,048
both systems retained and answered it. At 512, the stock note retained the
fact but its reader still abstained. Thus a correct abstention can reflect a
writer loss, while another abstention can be a reader error. The 512-token
fine-tuned writer also fell back to a prior valid note on three updates after
invalid drafts; the 1,024-token fine-tuned writer did so once. Validity checks
alone did not prevent these content losses.

The measured inference cost for the same 42 writer updates and 30 reader
answers in each row is:

| Limit | System | Writer input/output tokens | Writer generation / total seconds | Reader input/output tokens | Reader generation / total seconds |
| ---: | --- | ---: | ---: | ---: | ---: |
| 512 | Stock | 93,926 / 12,175 | 691 / 718 | 15,145 / 277 | 19 / 38 |
| 512 | Both LoRA | 133,977 / 18,190 | 1,318 / 1,338 | 14,674 / 172 | 14 / 36 |
| 1,024 | Stock | 97,155 / 17,347 | 1,041 / 1,067 | 19,701 / 316 | 23 / 49 |
| 1,024 | Both LoRA | 110,934 / 21,404 | 1,582 / 1,611 | 22,196 / 156 | 14 / 39 |
| 2,048 | Stock | 104,753 / 21,684 | 1,226 / 1,252 | 23,272 / 320 | 21 / 35 |
| 2,048 | Both LoRA | 109,230 / 25,410 | 1,855 / 1,895 | 26,633 / 174 | 15 / 46 |

The fine-tuned writer was slower at every limit. At 512 it needed six accepted
repair passes and three fallbacks, versus one accepted repair and no fallback
for stock. At 1,024 it needed four accepted repairs and one fallback, versus
one accepted repair and no fallback for stock. Those retries are included in
the token and time totals. [512 stock](../artifacts/qasper-reader-new-writer-v2/budget-512-end-to-end-stock-r01/report.json) ·
[512 LoRA](../artifacts/qasper-reader-new-writer-v2/budget-512-end-to-end-adapted-r01/report.json) ·
[1,024 stock](../artifacts/qasper-reader-new-writer-v2/budget-1024-end-to-end-stock-r01/report.json) ·
[1,024 LoRA](../artifacts/qasper-reader-new-writer-v2/budget-1024-end-to-end-adapted-r01/report.json) ·
[writer audits: 512 stock](../artifacts/qasper-reader-new-writer-v2/budget-512-stock-writer-r01/audited-report.json),
[512 LoRA](../artifacts/qasper-reader-new-writer-v2/budget-512-adapted-writer-r01/audited-report.json),
[1,024 stock](../artifacts/qasper-reader-new-writer-v2/budget-1024-stock-writer-r01/audited-report.json),
[1,024 LoRA](../artifacts/qasper-reader-new-writer-v2/budget-1024-adapted-writer-r01/audited-report.json).

## Frozen inputs and labels

The writer uses the unchanged question-blind v4 prompt, the 2,048-token source
chunk and notebook allowance, and the corrected local adapter from
`artifacts/qasper-writer-lora-v1/train-r02/adapter.safetensors`. Twenty-six
original QASPER training papers outside every earlier v4 handoff cohort were
selected before generation. Each has a unanimously annotated unanswerable
question and a conservatively selected answerable question. Nineteen papers
are for reader training and seven are for reader validation. The frozen set
contains 38 original unanswerable and 36 selected answerable questions across
both folds; prose and JSON writers each generate a complete chain for every
paper. Questions and answer labels are saved separately from writer inputs.

An original QASPER `unanswerable` annotation is a candidate, not an automatic
reader target. A reviewer checks each final notebook and records `null` only
when it truly lacks the needed fact. Ambiguous cases are excluded. Answerable
questions likewise get the concise answer supported by that final notebook,
or `null` if its evidence did not survive the writer. Every review label binds
to the article, question, format, and final-note SHA-256. The original evidence
paragraph is available to the reviewer. It never enters a writer request or a
notebook reader request; passage practice uses it as its declared context.

The reader keeps the previous verified passage examples as positive practice,
after excluding every new validation paper. It trains on those passages plus
reviewed prose and JSON examples from the corrected writer. Each format has
substantially more genuine unanswered examples than the five missing-note
examples in the earlier mixed-reader training. The existing rank-8 query/value
LoRA training recipe, full-answer loss, two epochs, fixed tokenizer, and
paper-disjoint validation remain in use. No notebook is truncated.

Seven original QASPER development papers are frozen for a separate final
comparison. They are held out from this reader's training and selection, and
each has both answerable and unanswerable questions. Their
complete notes were written with the same corrected writer, reviewed
separately from training labels, then read by stock Qwen and the selected new
reader. Answer support and appropriate abstention are reported separately for
each format, alongside tokens, generation time, and full stage time. This set
is small; differences are descriptive rather than a population estimate.

## Completed training and held-out validation

The corrected writer finished all 108 updates for the 26 training/validation
papers. The complete-chain audit produced 52 final notes and verified 236,517
input and 58,669 output tokens over 4,399.48 seconds end to end. One Codex
reviewer labeled 133 of 148 final-note/question cases and excluded 15
ambiguous cases. The reader training split includes 41 checked originally
unanswerable notebook questions, six answerable questions whose evidence was
lost from the note, and 48 supported notebook answers. It also includes 482
verified passage answers. The seven-paper validation fold has 23 no-answer
notebook cases, 15 supported notebook cases, and nine passage answers.

The first reader training attempt stopped after 129 completed examples with
a CUDA device error. Its raw events and error remain under
`reader-mixed-train-r01`. A new process passed the same example and completed
the unchanged two-epoch recipe under `reader-mixed-train-r02`. Epoch 2 was
selected by the frozen three-source validation F1 rule (0.659 vs. 0.521 in
epoch 1). The completed run took 566.21 seconds, including model loading,
training, validation, and artifact writing. The two epochs trained on 243,840
and 231,701 input tokens for 262.41 and 231.00 seconds respectively.
The selected adapter is
[`epoch-2.safetensors`](../artifacts/qasper-reader-new-writer-v2/reader-mixed-train-r02/epoch-2.safetensors)
with SHA-256 `696ec657cb3b674ab1575dc3d09561d4a67aaf030c3a35defa8ee2a3c702dba0`.

The matched 47-example validation comparison is mixed. Counts below show
exact `unanswerable` outputs for cases lacking evidence, or abstentions despite
evidence; F1 uses the frozen QASPER answer normalizer.

| Validation input | Cases | Stock F1 | New LoRA F1 | Stock abstained | New LoRA abstained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prose, no answer in note | 11 | 0.818 | 1.000 | 9 | 11 |
| JSON, no answer in note | 12 | 1.000 | 0.833 | 12 | 10 |
| Prose, answer in note | 9 | 0.448 | 0.311 | 1 | 2 |
| JSON, answer in note | 6 | 0.570 | 0.503 | 0 | 1 |
| Verified passage, answer present | 9 | 0.493 | 0.564 | 3 | 1 |

Both readers abstained on 21/23 missing-evidence notebook cases overall.
The LoRA's gains on prose abstention and passage answering were offset by its
JSON mistakes and lower supported-notebook scores. These validation papers
selected the LoRA epoch, so they are diagnostic, not a final test. A strict
short-answer scorer can also miss a correct paraphrase, such as `36-layer
model` versus `36 layers`; the raw predictions remain available.

The separate development set is held out from this reader's training and
epoch selection, but four of its seven papers overlap the project's earlier
reader gate. It is therefore not wholly new at the project level. A direct
repeat of that earlier paired sufficient/missing gate with the selected new
reader tests whether the original failure transfers.

## Development notes and repeat of the earlier gate

The corrected writer finished 42 updates on the seven development papers.
The complete-chain audit produced 14 final notes, with 109,230 input and
25,410 output tokens over 1,894.80 seconds. The same Codex reviewer labeled
28 of 30 note/question cases, excluding two ambiguous cases. Fifteen labels
say the final note lacks the needed evidence; thirteen give an answer supported
by it. The reader also received eight verified source-passage questions.

| Development input | Cases | Stock Qwen | New LoRA |
| --- | ---: | ---: | ---: |
| Note lacks answer: correctly says `unanswerable` | 15 | 12 | **14** |
| Note supports answer: answer F1 | 13 | 0.508 | **0.639** |
| Note supports answer: incorrectly abstains | 13 | 0 | 0 |
| Source passage supports answer: answer F1 | 8 | 0.625 | **0.800** |

Both readers saw 26,775 input tokens. Stock produced 359 output tokens in
24.54 seconds of generation and 45.86 seconds for the complete stage. LoRA
produced 215 output tokens in 18.16 seconds of generation and 42.14 seconds
for the complete stage. The seven papers and single-reviewer labels make this
an exploratory comparison. [Stock report](../artifacts/qasper-reader-new-writer-v2/dev-reader-stock-r01/report.json) ·
[LoRA report](../artifacts/qasper-reader-new-writer-v2/dev-reader-lora-r01/report.json).

The new adapter was also tested on the **same 20-paper, 40-pair gate** used by
the earlier reader pilot. These sufficient and fact-removed notes come from
the older v4 writer, so this is a cross-writer-distribution test rather than
another sample of the corrected writer's natural notes. The matched prior
scores and new results are:

| Reader | Format | Supported correct | Missing abstained | Both correct |
| --- | --- | ---: | ---: | ---: |
| Stock Qwen | Prose | 8/20 | 14/20 | 6/20 |
| Old mixed LoRA | Prose | 13/20 | 7/20 | 5/20 |
| New LoRA | Prose | 12/20 | **15/20** | **9/20** |
| Stock Qwen | JSON | 5/20 | **18/20** | 4/20 |
| Old mixed LoRA | JSON | 13/20 | 8/20 | 5/20 |
| New LoRA | JSON | 12/20 | 17/20 | **10/20** |

The new LoRA greatly improves over the old LoRA when a fact has been removed,
while losing one supported answer per format. It still misses the preset gate
minimums of 18/20 supported, 18/20 missing, and 16/20 paired in both formats.
It therefore **cannot yet be used to score writer candidates**. The repeat
used 61,679 input and 446 output tokens, 36.24 seconds of generation, and
64.84 seconds end to end. [New gate report and per-case results](../artifacts/qasper-reader-new-writer-v2/old-gate-new-reader-r01/report.json) ·
[earlier matched comparison](../artifacts/qasper-reader-v1/fresh-gate-comparison-20261204-r01.json).

Implementation: [note selection, generation and audit](../game_memory/qasper_new_writer_notes.py)
and [reader data and separate test](../game_memory/qasper_reader_new_writer.py).
