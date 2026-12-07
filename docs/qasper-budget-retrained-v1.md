# QASPER writer and reader retrained for notebook budgets

This pilot tests whether training the writer and reader for the same final-note
limit changes the earlier [inference-only budget comparison](qasper-reader-new-writer-v2.md#final-note-budget-test).
The 512- and 1,024-token systems get separate adapters trained from the pinned
base Qwen checkpoint. The existing writer and reader adapters trained on
2,048-token notes supply the 2,048 condition. Stock writer plus stock reader
results from the earlier matched test remain the baseline.

The notebook limit is the capacity of the writer's saved note. All source
chunks remain 2,048 tokens; the reader sees only the final saved note and the
question. Every system uses the same question-blind v4 writer prompt, reader
prompt, seven held-out QASPER development papers, and original QASPER answers.
No test question, answer, or evidence paragraph is passed to the writer.

## Budget-specific training inputs

The writer training source is the corrected, source-checked v4 package used by
the 2,048-token pilot. For each smaller limit, retain only examples whose prior
note and reviewed target both fit that limit; render the writer prompt with
the corresponding limit. Each new adapter starts from base Qwen and follows
the existing one-epoch rank-8 query/value LoRA recipe. This filter changes the
number of training examples, so any difference across budgets also reflects
which valid examples were available for training.

| Limit | Writer training updates | Validation updates | Training input/target tokens | Training seconds |
| ---: | ---: | ---: | ---: | ---: |
| 512 | 47 | 8 | 119,957 | 165.84 |
| 1,024 | 58 | 11 | 148,036 | 152.60 |
| 2,048 | 64 | 11 | 161,079 | 149.70 |

The two new writer fits completed without gradient overflows. Their frozen
packages and raw fit logs are under
`artifacts/qasper-budget-retrain-v1/writer-package-{512,1024}` and
`writer-train-{512,1024}-r01`. The writer-training papers have no article
overlap with the reader-training or held-out test papers.

Each new writer must then produce complete prose and JSON notebook chains for
the same 26 original QASPER training papers used in the 2,048-token reader
pilot: 19 for reader training and seven for reader validation. The writer
inputs and review references are copied byte-for-byte from that pilot; only
the saved notebook limit and its versioned provenance change. After auditing
the complete chains, review every question against the actual final note.
An answerable source question becomes a no-answer reader example when its
needed fact did not survive the note. Ambiguous cases are excluded. Labels
are bound to the exact note SHA-256, so old 2,048-token labels cannot be
silently reused for shorter notes.

Each reader will train from base Qwen on its own reviewed final notes plus the
same verified source-passage anchors. The existing two-epoch, full-answer
loss recipe and paper-disjoint validation selection are retained. Its package
records the notebook limit, writer adapter, note hashes, reviewed labels,
examples, and tokenizer. The selected reader and its matching writer will then
answer the same 30 held-out question/format cases used by the earlier budget
test. Raw predictions, tokens, generation time, total time, and complete note
chains are retained per condition.

The 512-token writer completed 108 updates on the 26 reader-training papers.
The chain audit verified 52 final notes, all at or below the limit. Generation
used 310,522 input tokens and 62,157 output tokens over 4,654.94 seconds
(4,740.07 seconds including setup and artifact writing). Five updates fell
back to the previous valid note after failed writes or repairs, including four
at the last chunk of their paper. The final-note review therefore used the
actual saved state after fallback. Of 148 question/format cases, 136 received
reviewed labels and 12 ambiguous or partially supported cases were excluded.
The 512-token reader package is frozen at manifest SHA-256
`88475b66b2c613059b2b5e71867b1e427eb8ebdeee3311596567402f67e6ea9b`.

The 1,024-token writer completed the same 108 updates. Its chain audit
verified 52 final notes, all at or below 1,024 tokens. Generation used
250,180 input tokens and 65,081 output tokens over 4,843.08 seconds
(4,960.62 seconds end to end). Four updates fell back to the previous valid
note, including two at the last chunk. Of the same 148 question/format cases,
131 received reviewed labels and 17 ambiguous or partially supported cases
were excluded. The separate reader package binds these labels to the
1,024-token writer adapter and audited final notes; its manifest SHA-256 is
`c99c3b69a342b3a415e7d567d403666c6a21b97188e2eaeec8e76b9ceb2cacf0`.

The 512-token mixed reader fit trained on 577 examples per epoch. Epoch 1
used 229,829 input tokens, took 250.07 training seconds, and had two recorded
gradient-overflow retries; epoch 2 used 218,353 tokens, took 233.56 seconds,
and had no overflows. Validation F1 rose from 0.501 to 0.672, so the frozen
selection rule chose epoch 2. Total fit time was 586.49 seconds. This
validation set selected the adapter and is not the held-out test.

The 1,024-token mixed reader fit trained on 573 examples per epoch. Epoch 1
used 245,484 input tokens, took 393.41 training seconds, and had two
gradient-overflow retries; epoch 2 used 230,869 tokens, took 228.73 seconds,
and had no overflows. Validation F1 rose from 0.561 to 0.636, so the same
selection rule chose epoch 2. Total fit time was 696.88 seconds.

The 512-token held-out writer completed 42 updates on seven test papers and
passed the full chain audit: 14 final notes, 165,775 input tokens, 29,964
output tokens, 2,209.02 generation seconds, and 2,278.85 total seconds.
Four updates fell back to the previous valid note. A separate final-note
review found sufficient evidence for 14 of the 16 originally answerable
question/format cases. Both notes for paper `1707.06806` named NowThisNews
but omitted that its videos came from the NowThisNews Facebook page, the
required source for that question. The other 14 cases retained the selected
answer fact, including `TransE` in both final notes for paper `1611.08661`.

The 1,024-token held-out writer completed the same 42 updates and passed the
full chain audit: 14 final notes, 164,134 input tokens, 39,083 output tokens,
2,952.87 generation seconds, and 3,091.89 total seconds. The final-note
review found sufficient evidence in 14 of 16 originally answerable
question/format cases. As at 512 tokens, both `1707.06806` notes omitted the
specific NowThisNews Facebook page source. The other final notes retained the
selected answer facts, including `TransE`, the two text-model experiment
tasks, and the result favoring CJFA. The review rows are tied to the audited
final-note hashes in `coverage-{512,1024}-r01.jsonl`.

## Results

Each format has eight originally answerable questions and seven originally
unanswerable questions from the same seven held-out papers. Answer F1 is
computed against the original QASPER answers; the no-answer column counts
correct abstentions on the seven originally unanswerable questions. “Trained
pair” means a writer adapter and a reader adapter, both trained for the listed
note limit. The 2,048-token row reuses the existing trained pair; the stock
rows reuse the earlier tests at each limit.

| Final-note limit | System | Prose answer F1 | Prose no-answer | JSON answer F1 | JSON no-answer |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 512 | Stock Qwen writer + reader | 0.358 | 6/7 | 0.264 | 5/7 |
| 512 | Trained pair for 512 | 0.308 | 7/7 | 0.459 | 6/7 |
| 1,024 | Stock Qwen writer + reader | 0.193 | 7/7 | 0.277 | 5/7 |
| 1,024 | Trained pair for 1,024 | 0.249 | 6/7 | 0.547 | 6/7 |
| 2,048 | Stock Qwen writer + reader | 0.394 | 6/7 | 0.385 | 6/7 |
| 2,048 | Trained pair for 2,048 | 0.489 | 6/7 | 0.491 | 7/7 |

At both shorter limits, the trained pair improved answer F1 on JSON notes
relative to the matching stock system: +0.195 at 512 and +0.270 at 1,024.
On prose notes, the 512 trained pair fell by 0.050; the 1,024 pair gained
0.056. The 1,024 JSON score is numerically above the 2,048 trained pair's
score on these questions, but the 16 answerable format cases are too few to
establish a general ranking across budgets or formats.

The held-out note review found the needed answer fact in 14/16 format cases
for each newly trained writer. For the `1707.06806` question, the final notes
omitted the specific Facebook page source, so the writer failed to retain the
full answer. Reader errors remain even when a note contains the fact: at 512,
the trained prose reader abstained on both answerable questions from
`1709.10367` and on the `TransE` question; at 1,024, the JSON reader gave a
template-synthesis answer to the summarization question although its note
explicitly named PG-net. The 1,024 JSON reader received partial F1 for
“NowThisNews” despite the note lacking the full “NowThisNews Facebook page”
answer. These examples show why token-overlap F1 and note sufficiency should
be read together.

The reported `r02` 512 reader test consumed 18,738 input and 149 output
tokens, with 15.54 seconds of synchronized generation and 87.06 seconds
total. The `r02` 1,024 reader test consumed 26,912 input and 176 output
tokens, with 19.45 seconds of generation and 143.67 seconds total. The latter
overlapped a CPU test-suite run, so these timings do not establish a speed
ranking. Both `r02` runs reproduce the `r01` scores and token counts; `r01`
is retained because its report used a generic writer-version label although
its package and adapter hashes correctly identify the budget-trained writer.
The earlier [inference-only budget report](qasper-reader-new-writer-v2.md#final-note-budget-test)
retains the corresponding stock and 2,048-token accounting.

Raw runs and reports are under `artifacts/qasper-budget-retrain-v1/`:
`dev-notes-{512,1024}-r01` contains complete writer chains, audits, and
final notes; `coverage-{512,1024}-r01.jsonl` contains the hash-bound evidence
review; `end-to-end-{512,1024}-r02` contains the reported reader requests,
predictions, timing, token counts, and reports; the original `r01` traces
remain preserved. Existing stock and 2,048-token reports are
under `artifacts/qasper-reader-new-writer-v2/`. Writer and reader both change
between the stock and trained rows, so this comparison does not isolate the
effect of either adapter by itself. The separate note limits also changed
the available writer-training rows and reader-training note contents.
