# Proposed test of whether JSON fields help the tuned reader

The held-out replication asks whether the 1,024-token end-to-end gap repeats. This follow-up asks whether an explicit JSON structure helps the reader use the same facts in a compact note, and whether that benefit shrinks when the relationships are spelled out. It uses Liam's frozen 1,024-token reader in every condition, so a change in the estimated gap cannot come from switching adapters.

## Comparison

Use the same question, fact inventory, fact order, reader prompt, tokenizer and decoding in all four cells. An offline reviewer builds a list of facts from verified excerpts in the rendered paper. Each fact retains its entity, relation, value, units, and any qualifiers. Include comparable background facts in the same order for every rendering. Keep references out of the scoring prompt. Supplied facts are an intentional intervention on what the writer would have saved.

| What the reader sees | Prose | JSON |
| --- | --- | --- |
| Compact note, up to 1,024 tokens | Short prose | Labeled fields |
| Expanded note, up to 2,048 tokens | Full sentences that spell out the relationships | An expanded rendering of the same fields and facts |

Compact and expanded versions preserve the same meaning. Actual stored lengths matter. Exclude a case before scoring if either compact version exceeds 1,024 or either expanded version exceeds 2,048. For a claim about available space, require both expanded versions to exceed 1,024 without padding. If the eligible notes remain below 1,024, report a comparison of wording and structure. Record all measured lengths. Source-ground the fact list and check that the expanded versions add no new facts or answer cues. The pilot is a reader test with supplied evidence.

**Readout.** For each question, subtract prose F1 from JSON F1 at each length. Subtract the expanded gap from the compact gap, using both conditions from the same question. Average those differences and use a paired whole-paper bootstrap for the 95% interval. A positive difference supports the predicted pattern. Report the four raw cell means, both gaps, actual stored tokens and any coverage exclusions. The cohort supplies multiple questions about some papers, so resampling keeps each paper's outcomes together.

## Assets and proposed work

The exact selected reader adapter has SHA-256 `69e93721f5af56b09601a7503bf0ffd842605fd55786e9d6c74ada8c5cbdf659`. It matched 30 of 30 original predictions after normalization in the verified A10 calibration of the held-out replication. The new candidate inventory reuses the replication's disjoint evaluation cohort, keeps the protected test set closed, and selects at most two answerable non-binary questions per paper by a salted hash of their IDs. That leaves 44 candidate questions on 24 papers. It is a follow-up on the same held-out cohort, so use neither the running replication's answers nor its scores to construct the versions or select cases. The exact runnable question roster is frozen after the source and rendering audit.

Proposed ceiling is **176 reader calls** and **30 allocation minutes on one NVIDIA A10**, including startup and shutdown, with zero writer calls or training. The prior tuned A10 calibration used 92.5 allocation seconds for 30 reader calls including startup. The longer proposed inputs make that an imperfect runtime reference. This protocol requires its own authorization, separate from the ongoing 1,024-token end-to-end replication. No new GPU jobs were submitted for this test.

## Offline preflight

Matched native QASPER evidence to exact source offsets for 39 of the 44 candidates. Eight candidates have at least one annotation that does not match the rendered source, including five with no exact anchor. The review queue records each source hash, start and end offsets, verbatim excerpt, and unmatched annotations. A matched excerpt is a starting point for fact review.

A four-way rendering prototype used the audio-transcript validation rules from paper `1912.06670`. The same source-backed rules appeared in the 38-token compact JSON, 41-token compact prose, 62-token expanded JSON and 64-token expanded prose. All four passed the tuned reader prompt-length check and illustrated the wording comparison below 1,024 tokens.

[Candidate inventory](../artifacts/qasper-tuned-format-mechanism/candidates.json) · [Source-review queue](../artifacts/qasper-tuned-format-mechanism/source-review.json) · [CPU prototype](../artifacts/qasper-tuned-format-mechanism/rendering-prototype-v2.json) · [Verified adapter and calibration](qasper-1024-heldout-replication.md) · [Earlier stock-reader wrapping experiment](qasper-reader-rendering-v1.md)

## Frozen source-excerpt packet

The packet contains **33 answerable questions from 23 papers**, with four versions per question. The builder uses reviewed evidence paragraphs and additional paragraphs from the same paper. Every version preserves the same verbatim text in source order. It uses prose lead-ins or JSON fields for section headings, paragraph numbers, and dataset names where the source explicitly labels them. Eleven candidate questions were excluded during source review, including cases with missing table values or evidence that could not be preserved as a single source block. The provenance file records every inclusion and exclusion.

| Condition | Minimum stored tokens | Median | Maximum |
| --- | ---: | ---: | ---: |
| Compact prose | 858 | 939 | 1,017 |
| Compact JSON | 859 | 944 | 1,021 |
| Expanded prose | 1,025 | 1,054 | 1,113 |
| Expanded JSON | 1,074 | 1,154 | 1,214 |

The expanded versions spell out source labels while holding the factual text fixed. This is a test of how the tuned reader uses the same supplied evidence under these renderings. The longer notes reach about 1,200 tokens, and expanded JSON is longer than expanded prose. Interpret any difference as an effect of these specific representations, including their token overhead. The packet does not test how much evidence a writer could retain by filling a 2,048-token budget.

The frozen workload is **132 reader calls**, totaling 159,847 prefill tokens with at most 128 generated tokens per call. The requested allocation cap remains **30 minutes on one A10**, with zero writer calls or training. The manifest records the adapter, decoding settings, file hashes, and stored-token ranges. The model-facing packet includes the rendered notes, exact questions, frozen prompt template and prompt hashes. Scoring references and evidence provenance are stored in their own local files.

[Reader inputs](../artifacts/qasper-tuned-format-mechanism/frozen-excerpts-v1/public.json) · [Run manifest](../artifacts/qasper-tuned-format-mechanism/frozen-excerpts-v1/manifest.json) · [Source provenance and exclusions](../artifacts/qasper-tuned-format-mechanism/frozen-excerpts-v1/provenance.json) · [Local scoring references](../artifacts/qasper-tuned-format-mechanism/frozen-excerpts-v1/local-scoring.json) · [Deterministic builder](../artifacts/qasper-tuned-format-mechanism/build_notes.py)
