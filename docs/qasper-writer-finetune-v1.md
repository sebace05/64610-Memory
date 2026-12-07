# QASPER writer-first LoRA pilot

The reader was previously trained on notes from the stock v4 writer. Its
answering improved when evidence was present, but it still answered many
questions when a matched note lacked the necessary fact. Changing the writer
changes the reader's input distribution. This pilot therefore tests a writer
change first. Reader training on new notes is conditional on the writer
passing a direct evidence check.

## Fixed experiment

- Base model: pinned Qwen3-4B-Instruct-2507, FP16, RTX 5070 Ti 16 GiB.
- Writer input: unchanged v4 question-blind prompt, previous bounded notebook,
  and one new source chunk. No question, answer, scoring label, or earlier
  source text enters the writer request.
- Stored notebook allowance and source-chunk allowance: 2,048 Qwen tokens each.
- Training: rank-8 query/value LoRA, one epoch, 40 ordinary v4 updates plus six
  reviewed corrections repeated four times (64 updates total). One correction
  and ten ordinary updates from separate training papers form the validation
  package. The corrections restore facts visible in the previous notebook or
  the current chunk, checked against full frozen source chains. Examples over
  3,000 total training tokens are excluded because a 3,442-token fit check
  nearly filled local VRAM.
- Held-out check: run *complete* adapted notebook chains for three original
  QASPER training papers reserved from adapter training, in both prose and
  JSON. Compare source-backed fact retention against the frozen stock v4
  chains. Keep all generated requests, responses, checker decisions, token
  counts, timings, and errors.

The selected corrections are a small feasibility pilot, not broad coverage
supervision. Exact fact-marker retention is a narrow diagnostic; a complete
quality judgment must inspect the whole chains for lost or invented facts.
The corrected local fit completed with 64 training updates, 161,079
input/target tokens, 149.7 seconds of fit time, mean teacher-forced loss 0.774,
and zero gradient overflows. These are training diagnostics, not evidence of
better notes. An earlier package accidentally gave one input both its original
and corrected target. That package and its results remain archived as `package`,
`train-r01`, and `holdout-r02`; the fixed package and adapter are `package-r02`
and `train-r02`. A preparation check now rejects conflicting targets.

## Held-out result

The complete-chain check **failed to establish a better writer**. It ran 16
updates across three held-out papers and both formats. The raw traces passed
the independent hash, prompt, token, checker, and chain audit. `holdout-r03`
is the run using the corrected training package. The first held-out attempt
stopped before a saved note because the logger was given the wrong step field;
its error record remains in `holdout-r01`.

| Source fact checked in final note | Stock prose | LoRA prose | Stock JSON | LoRA JSON |
| --- | --- | --- | --- | --- |
| Abbreviations identified with regular expressions | absent | absent | absent | absent |
| 4.8M upper end of the 50K–4.8M comment range | absent | absent | present | absent |
| Embeddings came from Common Crawl | absent | absent | absent | absent |

Neither version retained the full 50K–4.8M range in those final notes. The
LoRA prose notes were longer on the first two papers (507→704 and
829→1,000 tokens), but still missed the checked facts. The corrected adapter
also omitted the explicit `word2vec` name from the first prose note, where
the stock prose note retained it. All 16 corrected-run updates saved a valid
note without fallback. They used 36,725 input tokens and produced 11,316
output tokens, with 854.0 seconds of synchronized generation and 893.3 seconds
for the whole stage. The facts above are direct source-backed checks, but only
three papers were tested, so they do not estimate a population-wide change in
QA accuracy.

An offline [review packet](../artifacts/qasper-writer-lora-v1/review-packet.jsonl)
contains 246 question/format cases across 53 original QASPER training papers.
It includes source evidence, the writer-visible update, and all saved note
states so future corrections can be judged for genuine omissions. Questions
and answers remain review-only data, never writer input. Its SHA-256 is
`55c75abc8d4173588d18dff56e0fbe7c7e09eecca3111e17cd5522af5deb4154`.

The reader should continue to use the stock writer's notes while stronger,
broader writer targets are prepared. Do not train the reader on this adapter's
notes. Once a writer version passes a complete-chain evidence check and is
frozen, generate fresh complete notes from that version, add reviewed
answer-present and answer-missing reader examples, then compare the new reader
to stock on paper-disjoint notes. The earlier reader LoRA results apply to the
old v4 notes only.

Implementation: [writer pilot](../game_memory/qasper_writer_finetune.py).
Frozen input and training artifacts live under `artifacts/qasper-writer-lora-v1/`.
