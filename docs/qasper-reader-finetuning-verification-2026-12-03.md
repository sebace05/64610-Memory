# QASPER reader fine-tuning verification

**The training pipeline passed its first GPU test.** A LoRA adapter learned from 20 audited rows on six papers. Loading it onto a fresh copy of the pinned Qwen reader reproduced every generated token on all 32 training and validation inputs. Keep this batch as a regression test. For the reader experiment, build a larger batch with both answerable and insufficient examples in the same notebook format. [Verified adapter, data and run records](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01.zip)

## What qualified a row

The paper split was frozen before reviewing answers. Nine previously unused papers came from native QASPER train, three per source-length stratum. Six went to training and three to validation. We checked question IDs and normalized paper bodies against the 397 reserved SCROLLS paper identities using only the published training and validation records for lookup. We also checked earlier development cohorts and the released LongBench contexts. All 34 native question IDs on the nine papers reconciled. Six papers supplied new question-blind v4 prose notebooks. We replayed the complete 22-write history and checked each source, predecessor, stored state, token count and raw request. [Paper split](../artifacts/qasper-reader-sft-v1/split.json) · [Writer and row audit](../artifacts/qasper-reader-sft-v1/batch/manifest.json)

I reviewed 47 candidate contexts from 26 questions, using the native human annotations and the exact text the reader would receive. Twenty-one supported the full answer, 11 supported an abstention and 15 went into quarantine. The 32 admitted rows cover 20 different questions. These counts describe a deliberately chosen verification batch. Each disposition records its rationale. Context sufficiency received a Codex review and awaits independent human adjudication. [Decisions and supporting quotations](../data/qasper-reader-sft-smoke-v1/reviews.json) · [QASPER annotation method](https://aclanthology.org/2021.naacl-main.365/)

| Check | Evidence required for admission |
| --- | --- |
| Target and source | The target comes from a specific native annotation. Each required extractive span has a witness in both the rendered paper and the displayed context. Review covers entities, measurement units, population, direction, split and qualifiers. A paraphrased note can qualify. |
| Abstention | Review the entire displayed context and record what is missing. A negative yes/no answer requires evidence for “no.” A missing table, a missing literal phrase, conflicting annotations or a partially supported target goes to review. The verifier also catches surviving known sets of supporting quotes. |
| Identity and leakage | Reconstruct the context from native text or verified writer output. Bind the decision to the paper, annotation and exact bytes. Reject duplicate model inputs, contradictory targets for an identical input and paper, source or question-ID leakage across folds. |
| Training objective | Rebuild the production v2 serving prefix using the pinned Qwen chat template. Only the answer and one assistant end-of-turn token contribute to loss. Check the complete tokenized conversation against that construction. The 2,048-token allowance applies to the context. The 128-token answer cap includes its terminator. Oversize inputs and embedded chat-control tokens fail verification. |

For example, a question asks whether a dataset is balanced across four languages. The source passage specifies that the available amounts differ. The final notebook also preserves the imbalance. Both receive the target `no`. An abstract listing the languages gives no relative sizes and receives `unanswerable`. On the same paper, the answer “weighted F1-score” is present verbatim, but the passage also names Exact-Accuracy and Micro F1 for official testing. We quarantined the incomplete reference for both the passage and the notebook. [Audited rows](../artifacts/qasper-reader-sft-v1/batch/rows.jsonl)

## What the GPU test established

The frozen protocol used Qwen3-4B-Instruct-2507 at revision `cdbee75f17c01a7cc42f958dc650907174af0554`, FP16 base weights, FP32 LoRA parameters, rank 16, alpha 32, four attention projections and AdamW at 0.0001. Each step used one unpadded row. The first check was after two epochs. Passing required training loss at most 55% of stock, at least 75% strict exact matches and an exact answer in each of the yes, no, abstention and text categories. Only training rows determined stopping. [Frozen run plan](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/plan.json)

| Measurement | Stock reader | Reloaded adapter |
| --- | ---: | ---: |
| Training strict exact match | 5/20 | 15/20 |
| Training loss per supervised token | 3.380 | 0.343 |
| Validation strict exact match | 4/12 | 5/12 |
| Validation loss per supervised token | 3.225 | 1.178 |
| Validation abstentions on supported contexts | 1/8 | 1/8 |
| Validation answers on insufficient contexts | 0/4 | 1/4 |

The test passed after 40 updates. All 11,796,480 trainable parameters belonged to the adapter. Hashes covering every frozen base parameter agreed before training, after training and after loading the saved adapter onto a fresh base. Both passes through a full 2,048-token context produced a finite, nonzero gradient. Greedy continuation token IDs matched on 32/32 inputs before and after reload. The maximum observed difference in per-row loss was zero. The locally downloaded weights matched the remote SHA-256. [Gate results](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/raw/verification.json) · [Per-row outputs](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/raw/reloaded.json)

The training and reload worker ran for 127.5 seconds on an NVIDIA A10. The two optimizer epochs used 21.1 seconds, processed 21,962 sequence tokens and supervised 394 target tokens. Peak training allocation was 12.0 GiB. Stock, trained and reloaded generation together used 51,894 input tokens and 1,041 generated tokens in 48.3 seconds. Reservation to confirmed shutdown took 407.3 seconds. Separately, the data preparation writers used 52,194 input tokens and 13,354 generated tokens in 417.6 summed generation seconds across three workers. [Training traces](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/raw/) · [Notebook accounting](../artifacts/qasper-reader-sft-v1/batch/manifest.json)

## What to change before the larger run

**Context format predicts the training labels in this batch.** All seven training abstentions came from abstracts. All three notebook rows used for training supported an answer. On validation, a notebook gave a single training duration and mentioned a filter optimization. Asked whether the two softmax variants had been compared on computational time, stock correctly abstained and the adapter answered “no.” Both readers also abstained on a separate passage that explicitly described plotting the two methods. Strict exact match measures wiring and imitation here. It also counts a complete paraphrase or a change in capitalization as a miss. [Coverage by fold and context type](../artifacts/qasper-reader-sft-v1/context-coverage.json) · [Stock predictions](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/raw/stock.json) · [Adapter predictions](../artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01/raw/reloaded.json)

1. **Build matched examples inside each intended training format.** For the same question, pair two same-paper passages or two notebook states of comparable length. Verify which state supplies every necessary fact and which one lacks it. Include both supported “no” and insufficient-context cases, multi-part questions and numerical qualifiers. Look for paraphrases and indirect clues before certifying a removal. Audit coverage by paper, format and answerability before launching.
2. **Independently audit the labels.** Have a second reviewer answer from the displayed context first, record the supporting words and mark complete, partial, insufficient or ambiguous. Then compare with the source and the proposed target. Adjudicate disagreements and sample accepted rows as well as quarantined ones. The blind worksheet and its separate key are ready for all 47 cases. [Blind worksheet](../artifacts/qasper-reader-sft-v1/human-review/blind.jsonl) · [Review key](../artifacts/qasper-reader-sft-v1/human-review/key.jsonl)
3. **Measure reading on unseen papers.** Compare stock, passage-trained and mixed-context readers using the same frozen writer outputs. Score complete grounded answers and false abstentions on sufficient inputs, and unsupported answers on insufficient inputs. Use paired, paper-level uncertainty estimates with promotion and unsupported-answer tolerances set in advance. Reserve the 397-paper set for the final evaluation.

## Offline reproduction

These commands regenerate the row and coverage checks and verify the saved adapter against the GPU records. The second command checks the SHA-256 of every member of the portable ZIP. The ZIP contains standard PEFT files under `adapter/`, paired predictions, the training batch, reviews and their source identities. The base model is required to load the adapter. [Production reader loader](../game_memory/qasper_reader_training.py) · [Regression tests](../tests/test_qasper_reader_sft.py)

```sh
.venv/bin/python -m scripts.qasper_reader_rows coverage
.venv/bin/python -m scripts.qasper_reader_smoke package artifacts/qasper-reader-sft-v1/qasper-reader-lora-smoke-r01
```

The row file SHA-256 is `0e1710808f21c21399322b2e58c6ee4ccf949746178c9e6637c058218190be89`. The adapter weights SHA-256 is `fd5477553130091dea3922af7effea8c8aff44386bc59a0f9b0f2b0039ebd2f5`.

All 289 repository tests passed with the pinned local tokenizer and optional CPU model dependencies available. The regression cases include swapped development and test values, missing evidence for a required part, surviving evidence in a proposed abstention, a reserved paper under a different question ID, chat-token injection and a changed adapter file.

To repeat the bounded GPU check in an authorized run, `scripts.qasper_reader_smoke prepare NEW_RUN_DIRECTORY` first verifies the native data and original writer traces and freezes a new packet. Invoke it with `.venv/bin/python -m`. The same module's `run NEW_RUN_DIRECTORY` trains the adapter, reloads it on a fresh base, downloads the results and verifies them. Every new run uses a fresh directory. The data and training commands use the repository's existing cache locations. [Training dependencies](../requirements-reader-training.txt) · [Runner](../scripts/qasper_reader_smoke.py)
