# QASPER reader LoRA and evidence gate v1

The implementation compares stock Qwen3-4B, a passage-trained LoRA reader,
and a passage-plus-v4-notebook LoRA reader. A reader must pass a separate
evidence-availability gate before its feedback can rank candidate writer
notebooks. Both LoRA arms and matched stock validation have run on the local
RTX 5070 Ti. The fresh-development evidence gate has run and the mixed reader
has **not qualified to supervise the writer**. Writer fine-tuning was not run.

## Frozen data and information boundary

The [published v4 handoff](../handoff/qasper-v4-notebooks/README.md) contains
exact question-blind notebook chains. This pilot uses the 8-paper replication
development cohort, 40-paper replication fresh cohort, and 12-paper fresh
confirmation cohort. It excludes the LongBench release, which is the published
evaluation set, and the prose-only reader smoke cohorts from this two-format
comparison. The importer verifies the handoff manifest, file checksums,
original QASPER source and question IDs, every step hash and token count, and
the final state used by the reader. It never reconstructs a notebook from a
summary. The v4 notebook limit is 2,048 pinned Qwen tokens.

Original QASPER v0.3 training articles provide reader training and model
selection data. The first 20 sorted paper IDs in the 40-paper replication
cohort form the fixed, paper-disjoint reader validation fold; the other
eligible original-training papers stay in training. At least ten independently
labeled notebooks per fold are required. The original QASPER v0.3 development
split supplies the **separate evidence gate**. Previously inspected development
papers and any article overlapping the LongBench release are excluded. The gate
needs at least 20 fresh development papers with matched prose and JSON pairs.

The QASPER train and dev JSON files and pinned tokenizer are cached locally
under `artifacts/qasper-reader-v1/source/` and verified by SHA-256. The local
training source has 888 articles; the development source has 281. Preparation
uses the existing article renderer, eligible-question filter, LongBench reader
prompt, and alias-max English QA scorer. No hidden answer or evidence label is
placed in a reader prompt or writer input.

Notebook text alone does not establish whether a question is answerable. Each
training example needs an **independent review label** with the answer supported
by that exact notebook, or `null` when it lacks enough evidence. A label joins
to the immutable notebook using its cohort, paper/question/format IDs, and
final-state SHA-256. For example:

```json
{"cohort":"replication-fresh","article_id":"...","question_id":"...","format":"prose","state_sha256":"...","supported_answer":"... or null","reviewer":"review-id"}
```

For each development question and format, the gate file supplies independently
reviewed sufficient and missing notes. The quoted evidence must occur in the
sufficient note and be absent from the missing note. The reviewer must also
check that no other fact in the missing note supports the answer. Both notes
must be valid under the same 2,048-token notebook rule.

```json
{"article_id":"...","question_id":"...","format":"json","source_sha256":"...","sufficient":"...","missing":"...","evidence_quote":"...","reviewer":"review-id"}
```

## Fixed reader comparison

The LoRA updates Qwen query and value projections only (rank 8, alpha 16),
with a frozen FP16 base and FP32 adapter. Supervised loss covers the complete
answer plus EOS and masks the prompt. The two arms each run two epochs,
AdamW at 1e-4, accumulation 16, seed 0, and no truncation. The mixed arm gives
passage, prose, and JSON equal total training weight. Each arm selects epoch
1 or 2 by held-out F1 macro-averaged across its input sources, with epoch 1
winning a tie. This is one fixed pilot, not a tuning sweep.
The `qasper-reader-lora-fp16-retry-v2` training recipe records and retries any
FP16 loss-scale overflow on the same batch, with a maximum of 16 attempts.
The first run stopped visibly at a nonfinite gradient; the retry run retains
both the overflow event and its successful recomputation.

The gate scores supported-answer exact match, appropriate abstention on the
missing note, and both correct on the same pair, separately for prose and JSON.
For this gate, an original QASPER answer with a `BIBREF` citation placeholder
also accepts the same answer without that non-answer marker. Other scoring
uses the frozen LongBench exact-match normalizer.
The prespecified minimums per format are 90%, 90%, and 80%, with at least 20
distinct development papers. All three readers must use identical cases.
Request/response traces retain raw predictions, token counts, generation time,
and errors. These thresholds are a pilot qualification rule, not a statistical
guarantee.

## First reader result, December 4, 2026

The passage-only package has 445 training examples and 46 validation questions
from 20 paper-disjoint original QASPER training articles. Both readers saw the
same validation passages. The LoRA adapter selected epoch 1 by the rule above.

| Reader | Validation F1 | Exact match | Input / output tokens | Generation time |
| --- | ---: | ---: | ---: | ---: |
| Stock Qwen | 0.5128 | 10/46 | 14,976 / 484 | 31.12 s |
| Passage LoRA, epoch 1 | 0.6897 | 16/46 | 14,976 / 406 | 30.18 s |
| Passage LoRA, epoch 2 | 0.6891 | — | 14,976 / 339 | 25.13 s |

The selected adapter improved F1 on 23 questions, worsened it on 7, and tied
on 16; the mean paired question difference is +0.1769. Epoch 1 used 156,028
training input tokens, 178.22 seconds of training, and one logged overflow
retry. Epoch 2 used 150,438 training input tokens and 170.75 seconds. The
complete two-epoch run took 433.22 seconds including model load, training,
validation, and artifact writing. [Selected checkpoint and raw traces](../artifacts/qasper-reader-v1/passage-lora-20261204-r02/selection.json) ·
[stock validation report](../artifacts/qasper-reader-v1/stock-validation-20261204-r01/report.json).
The first failed run remains at `artifacts/qasper-reader-v1/passage-lora-20261204-r01/`.

These are passage-reading validation results from the same fold used to choose
the epoch. They do not show whether the adapted reader uses v4 notebooks or
recognizes missing evidence. The published LongBench release was untouched.

The second frozen package adds 20 independently reviewed notebook training
rows and 20 held-out notebook rows, equally divided between prose and JSON.
The review used the first eligible question on the first ten sorted papers of
each precommitted replication fold. Codex reviewed the notebook text separately
from Qwen; 32 of 40 notes supported an answer and 8 did not. This is a
single-reviewer pilot, not a double-reviewed benchmark. The selected mixed
adapter is epoch 1 (three-source validation mean 0.4572; epoch 2: 0.4466).

| Validation input | Questions | Stock F1 | Passage LoRA F1 | Mixed LoRA F1 |
| --- | ---: | ---: | ---: | ---: |
| Verified passage | 46 | 0.5128 | **0.6897** | 0.6561 |
| Prose notebook | 10 | 0.2952 | 0.2333 | **0.3094** |
| JSON notebook | 10 | 0.3176 | 0.3226 | **0.4060** |

The mixed reader improved notebook F1 over passage-only LoRA by 0.0761 for
prose and 0.0833 for JSON. It answered **all three** held-out notes labeled
as lacking necessary evidence; stock abstained on one and passage-only LoRA on
none. These ten-question format slices cannot establish reliable evidence
recognition. The planned fresh-development sufficient/missing gate is still
required before writer feedback can be used.

Two trace checks show the distinction. For paper `1701.03214`, the prose
notebook describes domain adaptation but omits the LSTM architecture; the
mixed reader answered “neural machine translation.” For paper `1808.02113`,
the prose and JSON notebooks discuss reviewers rating visualizations but omit
the requested human representative reviewing failed IVA chats; the mixed
reader answered with visualization ratings in both formats. A writer that
omitted those facts should not receive a positive preservation score merely
because the reader produced a fluent answer.

The mixed two-epoch run took 476.51 seconds. Epoch 1 trained for 206.00
seconds on 188,038 input tokens, including four logged FP16 scale-overflow
retries; epoch 2 trained for 178.55 seconds on 166,059 input tokens with no
overflows. In the matched standalone 66-input validation, stock, passage LoRA,
and mixed LoRA used 31,541 input tokens each and 737, 627, and 455 output
tokens, with 46.61, 47.58, and 35.73 seconds of generation time respectively.
[Three-way comparison and raw-trace hashes](../artifacts/qasper-reader-v1/reader-validation-comparison-20261204-r01.json) ·
[mixed adapter selection](../artifacts/qasper-reader-v1/mixed-lora-20261204-r01/selection.json) ·
[label review audit](../artifacts/qasper-reader-v1/review/reviewed-labels-20261204-r01-audit.json).

## Fresh development evidence gate, December 4, 2026

Before reader predictions, the offline selector froze the first 20 eligible,
previously unused original QASPER development papers with 2–4 source chunks
each. The length restriction kept this local pilot feasible and limits its
generality. The pinned v4 writer received only source chunks and its prior
notebook. It generated 55 chunks × two formats = 110 checked updates under
the original 2,048-token notebook/source limits, 10,240-token writer cap, and
65,536-token context. The run took 3,555.69 seconds end to end, with 273,511
input tokens, 62,204 output tokens, 3,535.68 seconds of model generation, and
three recorded fallbacks after unsuccessful checks. All 110 complete chains
passed the prompt, hash, token, source-continuity, and request/response audit.

The first draft paired each final writer notebook with the original evidence
paragraph and removed literal answer facts from a matched missing note. A
single Codex review then removed equivalent wording, numbers, and cues from
the missing notes. For example, `1,500` and `1500`, `3` and `three`, and
`MTurk` and `Amazon Mechanical Turk` were treated as the same fact. The
sufficient note includes source evidence and the missing note omits it. These
are **reviewed perturbations of real writer notes**, not 40 natural writer
outputs. The review is single-reviewer and remains a pilot limitation. The
original chains, unreviewed drafts, edit script, final cases, and case-level
audit remain separately preserved under `artifacts/qasper-reader-v1/`.

Each reader received the same 40 cases, two arms per case. Counts below are
out of 20 papers **per format**. The gate requires at least 18 supported
answers, 18 correct missing-evidence abstentions, and 16 fully correct pairs
in both formats.

| Reader | Format | Supported correct | Missing abstained | Pair correct |
| --- | --- | ---: | ---: | ---: |
| Stock Qwen | Prose | 8/20 | 14/20 | 6/20 |
| Stock Qwen | JSON | 5/20 | 18/20 | 4/20 |
| Passage LoRA | Prose | 10/20 | 1/20 | 0/20 |
| Passage LoRA | JSON | 11/20 | 0/20 | 0/20 |
| Mixed LoRA | Prose | 13/20 | 7/20 | 5/20 |
| Mixed LoRA | JSON | 13/20 | 8/20 | 5/20 |

All three readers fail. Mixed LoRA answers more sufficient notes than stock,
but it frequently answers when the necessary fact is absent. On paper
`1603.08594`, after the 1,500-sentence training-corpus fact was removed, the
mixed reader answered with the **100-sentence test-corpus** size instead.
On `1906.06849`, it supplied a generic NMT baseline after the specific
transformer baseline was removed. Those errors make its feedback unsafe for
ranking writer candidates, so the conditional writer imitation and DPO stages
were not started.

The reader arms each used 61,679 input tokens. Stock, passage LoRA, and mixed
LoRA produced 596, 764, and 471 output tokens, with 37.62, 59.05, and 38.12
seconds of generation. Passage and mixed end-to-end gate stages took 82.04 and
61.26 seconds. Stock completed all 80 raw predictions but its report assembly
failed on a duplicate `version` field. The original nonzero exit and error
record are retained; a new audited recovery scored the complete frozen
request/response trace without rerunning inference. Stock end-to-end stage
time cannot be recovered exactly. The report bug is fixed for subsequent runs.
[Matched three-reader comparison](../artifacts/qasper-reader-v1/fresh-gate-comparison-20261204-r01.json) ·
[audited writer usage](../artifacts/qasper-reader-v1/fresh-gate-writer-20261204-r01/audited-report.json) ·
[gate review audit](../artifacts/qasper-reader-v1/review/reviewed-gate-cases-20261204-r01-audit.json) ·
[stock recovery](../artifacts/qasper-reader-v1/fresh-gate-stock-20261204-r01/recovered-report.json).

## Execution

`prepare` is offline. It requires reviewed `labels.jsonl` and `gate.jsonl`;
the pushed handoff contains notebooks, **not** these judgments. It writes a
new immutable package and rejects changed input bytes or existing output
directories.
`prepare-passage` froze the passage data first, so that arm could run before
the notebook and gate reviews. The adapter records a digest of its exact
passage prompts, targets, validation split, and tokenizer; the full package
must match that digest before it can use this adapter in the evidence gate.

```sh
.venv/bin/python -m game_memory.qasper_reader_finetune prepare-passage \
  artifacts/qasper-reader-v1/passage-prepared \
  artifacts/qasper-reader-v1/source/qasper-train-v0.3.json \
  handoff/qasper-v4-notebooks artifacts/qasper-reader-v1/source/tokenizer
```

The mixed validation package adds the reviewed pilot labels and is also
already frozen:

```sh
.venv/bin/python -m game_memory.qasper_reader_finetune prepare-mixed \
  artifacts/qasper-reader-v1/mixed-prepared-20261204-r01 \
  artifacts/qasper-reader-v1/source/qasper-train-v0.3.json \
  handoff/qasper-v4-notebooks \
  artifacts/qasper-reader-v1/review/reviewed-labels-20261204-r01.jsonl \
  artifacts/qasper-reader-v1/source/tokenizer
```

The offline `review-packet` command has already produced
`artifacts/qasper-reader-v1/review/notebook-label-candidates.jsonl` on this
workstation: 246 notebook/question/format rows across 53 papers. It contains
the note, question, original paper answer for review, and final-state hash;
none of its rows is a verified target. A reviewer must produce `labels.jsonl`
with only the reviewed fields shown above. The pushed notebooks cover original
QASPER **training** papers only, so the fresh development gate also needs
reviewed sufficient/missing notebook pairs.
The 40-row pilot label file and its audit are preserved under
`artifacts/qasper-reader-v1/review/`; the remaining packet rows are unlabeled.

```sh
.venv/bin/python -m game_memory.qasper_reader_finetune review-packet \
  artifacts/qasper-reader-v1/source/qasper-train-v0.3.json \
  handoff/qasper-v4-notebooks artifacts/qasper-reader-v1/source/tokenizer \
  NEW_REVIEW_PACKET.jsonl
```

```sh
.venv/bin/python -m game_memory.qasper_reader_finetune prepare \
  artifacts/qasper-reader-v1/prepared \
  artifacts/qasper-reader-v1/source/qasper-train-v0.3.json \
  artifacts/qasper-reader-v1/source/qasper-dev-v0.3.json \
  handoff/qasper-v4-notebooks labels.jsonl gate.jsonl \
  artifacts/qasper-reader-v1/source/tokenizer
```

The local RTX 5070 Ti has 16 GiB VRAM. A measured Qwen FP16 plus LoRA
forward/backward fit check on a 2,090-token QASPER input peaked at 11.50 GiB
allocated (12.38 GiB reserved); model load took 88.00 seconds and the
forward/backward pass took 15.08 seconds. It made **no optimizer step or answer
prediction**. The completed passage and mixed runs above establish local
training times for those fixed arms. The loader
requires at least 14 GiB free VRAM before starting.

This branch's `AGENTS.md` requires separate authorization for new real
inference. Each `train` or `gate` invocation requires an authorization JSON
with `scope: "qasper-reader-lora-v1"`, a nonempty `instruction`, and a positive
`max_gpu_seconds`. The authorization should name this local GPU pilot and its
stage ceiling. Commands fail before loading weights if the GPU, pinned
libraries, tokenizer, or checkpoint differ.

```sh
.venv/bin/python -m game_memory.qasper_reader_finetune train PREPARED PINNED_MODEL_CACHE \
  NEW_PASSAGE_RUN --arm passage --authorization AUTHORITY.json
.venv/bin/python -m game_memory.qasper_reader_finetune train PREPARED PINNED_MODEL_CACHE \
  NEW_MIXED_RUN --arm mixed --authorization AUTHORITY.json
.venv/bin/python -m game_memory.qasper_reader_finetune gate PREPARED PINNED_MODEL_CACHE \
  NEW_STOCK_GATE --arm stock --authorization AUTHORITY.json
.venv/bin/python -m game_memory.qasper_reader_finetune gate PREPARED PINNED_MODEL_CACHE \
  NEW_PASSAGE_GATE --arm passage --adapter NEW_PASSAGE_RUN/epoch-N.safetensors \
  --authorization AUTHORITY.json
.venv/bin/python -m game_memory.qasper_reader_finetune gate PREPARED PINNED_MODEL_CACHE \
  NEW_MIXED_GATE --arm mixed --adapter NEW_MIXED_RUN/epoch-N.safetensors \
  --authorization AUTHORITY.json
.venv/bin/python -m game_memory.qasper_reader_finetune compare-gates \
  NEW_STOCK_GATE/report.json NEW_PASSAGE_GATE/report.json NEW_MIXED_GATE/report.json \
  NEW_COMPARISON.json
```

Use each run's `selection.json` to choose `N`. This gate rejected the mixed
reader, so the separate writer pilot was not launched. A future reader that
passes could start a writer pilot: at one write point, sample several
question-blind notebooks under the same 2,048-token limit, continue each
through the remaining paper chunks, score grounded answers to every question,
and imitate the best candidates. DPO additionally requires independent
evidence judgments to agree with those rankings. Candidate generation and
writer adaptation remain conditional on that measured gate result.
