# QASPER 1,024-token writer fine-tune: handoff

December 9, 2026. Everything below lives in `artifacts/qasper-1024-writer-pilot-v2/`. Liam's
writer and reader adapters were never loaded for training or modified.

## Result in one paragraph

A writer fine-tuned from stock Qwen3-4B-Instruct-2507 (rank-8 q/v LoRA, the same shape as
Liam's) by SFT on quote-grounded teacher notebooks and then on-policy DPO is clearly more
reliable than Liam's writer, with fewer fallbacks, fewer writer calls and less generation time.
Paired with a reader trained by Liam's recipe on its notebooks, its QA F1 is statistically tied
with Liam's pair over 150 questions, so it does not beat it. Under the owner's rule ("use mine
only if it gets higher F1"), the 1,024-token experiment should use Liam's pair.

| Readout | Liam's pair | This pair |
| --- | ---: | ---: |
| Fixed eval, 27 papers, 76 primary questions: F1 JSON / prose | 19.44 / 19.71 | 11.81 / 17.08 |
| Dev set, 32 new papers, 74 primary questions: F1 JSON / prose | 12.99 / 16.33 | 14.62 / 17.82 |
| Pooled, 150 questions: this minus Liam's (95% paper bootstrap) | | JSON −3.1 [−8.2, +2.1]; prose −0.6 [−5.5, +4.7] |
| Writer fallbacks / calls / generation seconds (fixed eval, 194 updates) | 7 / 245 / 6,659 | 2 / 205 / 4,158 |

Why: F1 is 24.7 when the answer is in the final notebook and 7.0 when it is not. This writer's
notebooks are the easiest to answer from (F1 30–34 when the answer is present, against 21–24 for
Liam's), but they keep the answer less often (JSON 39% vs 69%). The teacher data taught a compact
style, and the JSON notebooks use about half the budget (median 383 vs 809 tokens). With about 75
questions per set, the intervals are ±6–8 points, wider than any change these methods produced.

## Adapters

| Role | Path | SHA-256 (prefix) |
| --- | --- | --- |
| Final writer (SFT v1 epoch 2, then DPO epoch 2) | `writer-rl-v1/train-dpo/run/raw/epoch-2.safetensors` | `7859b0eb` |
| Matched reader (Liam's recipe, arm "mixed", epoch 2) | `writer-pair-v1/train/run/raw/train/epoch-2.safetensors` | `928da024` |

Load either as Liam's adapters are loaded: `qasper_reader_finetune.attach_lora(model)` then
`load_adapter(model, path)` on the pinned FP16 base.

## Running the 1,024-token eval locally

`pair-eval-v1/block-{0,1,2}/packet/` is Liam's frozen replication worker packet (code, prompts,
papers, questions, decoding limits) with only `writer.safetensors` and `reader.safetensors`
replaced and `manifest.json` adapter hashes updated. `writer-swap-v1/` is the same with only the
writer replaced (this writer plus Liam's reader). Each block runs with

```python
from replication_worker import worker   # with the packet directory first on sys.path
worker(packet, out_dir, block, deadline, commit=lambda: None)
```

Note that `game_memory.longbench_qasper.load_model` in the packet requires an NVIDIA A10 before it loads
weights. A local RTX 5070 Ti run needs that guard relaxed, and decoding numerics may differ slightly
from the A10 runs. Scoring: `writer_swap.py score` / `score-pair` replay the units with the frozen code
and pair them against `qasper-1024-heldout-replication/results.json`. Posed with Liam's own blocks,
the scorer reproduces his published F1 exactly (19.44 / 19.71).

## What was tried (all records kept, failures included)

| Stage | Module / directory | Outcome |
| --- | --- | --- |
| Teacher data (quote-v3, forgetting rule) | `teacher_dataset.py`, `teacher-data-v3/package-v2` | 179 train / 20 validation matched pairs |
| SFT v1 (3 epochs) | `writer_train.py`, `writer-sft-v1` | NLL 0.953 → 0.192; greedy drafts loop; epoch 2 best by draft check |
| SFT v2 (new-token weight 4) | `writer-sft-v2` | more loops; rejected |
| On-policy sampling, RFT, DPO from SFT | `writer_rl.py`, `writer-rl-v1` | DPO removed loops (held-out 48/48 chains, 0 cap hits); RFT barely helped |
| Same recipe from stock weights | `writer-rl-stock` | never loops, but notebooks drop facts (recall 0.18) |
| Writer swap on the fixed eval | `writer_swap.py`, `writer-swap-v1` | JSON 13.5 / prose 16.2 with Liam's reader |
| QA dev set (32 disjoint QASPER-train papers) | `writer_dev.py`, `writer-dev-v1` | dev ranking reverses the eval ranking; all writers within noise |
| Matched reader + pair eval | `writer_pair.py`, `writer-pair-v1`, `pair-eval-v1` | tied with Liam's pair (above) |
| QA-answer reward round (98 papers) | `writer-rl-qa` | 4 epochs, none above the DPO writer on dev |
| Stock drafts at DPO-writer states | `writer-rl-mix` | stopped by the owner after sampling began (three cancelled shards, shutdown verified) |

Deviations to note in the report: the matched reader trained on an A10, not Liam's RTX 5070 Ti, and
its notebook labels are automatic. On Liam's own notes, the coverage rule agreed with his review on
61/61 unanswerable and 55/67 supported rows, and uncovered answerable rows were dropped. The dev check
writes chains with batched first drafts plus checked-writer retries, not the exact eval loop.

GPU spend for this work was about 150,000 A10 seconds (about $58).
