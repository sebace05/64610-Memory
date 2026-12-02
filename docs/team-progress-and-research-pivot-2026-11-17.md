# Memory project: progress, research pivot, and paper context

Team handoff — November 17, 2026

## The main point

We started with a question about memory, but our initial experiment also required a reliable autonomous game-playing agent. Those problems became tangled together. We are narrowing the experiment so we can distinguish failures to retain information from failures to use information that is already available.

The latest proposed research question is:

**Does task-specific reader fine-tuning change how effectively a model uses model-written prose versus JSON memory?**

This document summarizes the saved project notes and verified paper details. It does not reproduce other chat transcripts. Status below is a snapshot of the repository documentation, not a live GPU-job report.

## 1. What we originally wanted to do

The original direction was to compare prose and structured JSON memory under token constraints in CookingWorld, using full public history as a reference. We wanted to examine task success and the cost of recovering forgotten information, including rereading the recipe.

There are two model roles:

- **Writer:** updates a bounded notebook from its previous notebook and new public observations.
- **Reader/actor:** uses the supplied notebook and current public context to choose a decision or action.

The notebook is text supplied to the model. Updating it does not update model weights. In the original implementation, both roles used the off-the-shelf Qwen3-4B-Instruct-2507 checkpoint without additional project-specific training.

## 2. Why the original scope was too ambitious

Game success required many abilities at once: understanding cooking instructions, mapping them to appliances, tracking inventory and progress, planning actions, writing truthful memory, respecting its size limit, and reading it correctly. A failed game could reflect any combination of those problems.

That would be a valid comparison of complete agents, but it would not by itself establish that JSON is a better representation or that a smaller memory caused a failure. Independently generated prose and JSON can contain different facts before the reader ever sees them.

The environment also combined irreversible mistakes with opportunities for long, unproductive loops. Making a wrong cut or choosing the wrong cooking method could end a game before memory was meaningfully stressed. Repeated inspections could instead consume the action budget without demonstrating useful long-term retention.

## 3. Why change now: what the evidence showed

The pivot follows concrete observations:

- **Full history did not eliminate decision errors.** In the four-seed v31 baseline, three games succeeded and one failed. The failed game chose the oven despite a visible grilling requirement and an available appropriate action. Missing history was not the demonstrated cause.
- **Bounded runs failed with substantial space remaining.** In the inspected v31/v17 games at a 512-token allowance, stored memories remained below the limit. Failures included lost recipe facts, invented completion, malformed updates, and repeated inspections. These do not establish unavoidable capacity loss. Spare space also does not prove that the declared allowance had no influence on writing.
- **Early apparent format advantages were not clean evidence.** An older prose configuration used programmed factual fallbacks. Its wins cannot establish superiority of model-written prose over model-written JSON.
- **Repeated prompt debugging did not establish general capability.** Familiar development seeds and selected replays are useful diagnostics, but they are not a fresh held-out evaluation.

More runs of the same setup could measure overall unreliability without resolving the intended memory question. CookingWorld remains useful as a later integration test.

Evidence and trace references: [design critique](design-critique-2026-11-17.md).

## 4. How the new direction evolved

### First change: replace autonomous cooking with a controlled memory task

The controlled task presents randomized entity-to-destination assignments, then updates or revocations. A writer maintains either prose or JSON notes through subsequent observations that explicitly introduce no assignment changes. A reader later answers a factual question from its supplied context.

For example, an entity might initially be assigned to violet and later reassigned to green. After twelve no-change rewrites, the reader must report the current destination. The writer does not receive the future question or answer options.

Matched counterfactual worlds have identical terminal questions and options but different correct answers determined by earlier observations. This makes retained information necessary while removing navigation and cooking mechanics.

### Second change: make reader adaptation part of the question

The initial controlled-task qualification produced:

| Reader context | Correct / 16 |
| --- | ---: |
| Full public history | 15 |
| Scripted sufficient prose | 16 |
| Scripted sufficient JSON | 13 |
| Missing-fact prose | 16 justified abstentions |
| Missing-fact JSON | 16 justified abstentions |
| No memory | 0 correct factual answers; 16 abstentions |

The three sufficient-JSON mistakes occurred even though the correct facts were present in notes of only 47–48 tokens. No writer or compression experiment had run in that attempt. Its frozen qualification gate failed, and the attempt stopped as specified.

Rather than treating a nearly perfect stock reader as a universal prerequisite, the latest proposal counts ordinary reader mistakes as outcomes and asks whether reader training changes performance across the memory formats. The old failed gate remains part of the record.

## 5. What the latest proposed experiment compares

Keep the writer checkpoint and writing rules fixed. Generate each notebook chain once, then give its exact saved snapshots to both readers.

| Reader | Model-written prose | Model-written JSON |
| --- | --- | --- |
| Stock Qwen, no additional task training | Evaluate | Evaluate |
| Task-fine-tuned Qwen reader | Evaluate the same prose snapshots | Evaluate the same JSON snapshots |

Use one shared memory allowance, selected by a fixed development rule. Compare the immediate post-update snapshot (**P0**) with the snapshot after twelve no-change rewrites (**P12**), the primary endpoint. Full history, no memory, and equivalent sufficient notes provide controls.

The main question is whether fine-tuning changes the JSON-minus-prose accuracy gap. Absolute accuracy in all four cells still matters: a changed gap alone does not show that either system works well.

Inspect generated notes as well as answers. A wrong answer can result from an omitted, stale, incorrect, or ambiguous note—or from a reader misusing a supported fact. Accuracy alone cannot distinguish these mechanisms.

Important boundaries:

- The writer sees neither future queries nor hidden answers, and reader answers do not feed back into writing.
- All persistent notebook content, including stored plans and JSON punctuation, counts toward the allowance.
- Both readers receive identical notebook bytes for matched comparisons.
- Training, validation, and test families stay separate; sibling worlds stay in the same split.
- Twelve rewrites measure the configured rewrite process, not elapsed-time decay.
- This compares complete prose/JSON memory systems. It does not isolate a universal effect of JSON syntax.

Specification: [matched reader-training protocol](matched-reader-training-v1.md).

## 6. Did the original DSSR paper train its reader? Yes.

The reference paper is [Decision-Sufficient State Representations: Measuring and Reducing Write-Time Regret (DSSR)](https://arxiv.org/html/2609.32805v2).

Its reader was trained before being frozen. “Frozen reader” did not mean an untouched off-the-shelf model. The study then trained a separate writer using that reader's decisions as the learning signal. It reports 97.8% full-history validation success for the adapted Qwen reader; that is not an expected success rate for our unadapted checkpoint. See the paper's §5.1 and Appendix B.

### Reader training details

The following details are transcribed from the paper's Appendix B, rather than inferred from our implementation:

```text
Base reader: Qwen3-4B-Instruct, separate reader LoRA adapter
Supervision: reference actions from the game's optimal policy
Training games: 240
Collection: two DAgger iterations, 6,000 sampled decisions per iteration
Iteration 1: expert-driven trajectories
Iteration 2: reader-driven trajectories, epsilon-greedy exploration at 0.1,
             relabeled with expert actions for states actually reached
Final training data: union of both iterations

Context mixture: 19 variants
  - full history: 25% of examples
  - lastk, summary, belief, slots, guide, oracle-b at 64/128/256 tokens:
    remaining 75% uniformly
  - recursive notes supplied by untrained writers

Loss: full-vocabulary cross-entropy on the final action-label token only
Adaptation: LoRA rank 32 on all linear layers
Precision: bf16 base; gradient checkpointing
Effective batch size: 16
Optimizer: AdamW; learning rate 1e-4
Schedule: 3% warm-up followed by linear decay
Epochs: 2
After adaptation: reader frozen for writer experiments
```

At inference, the reader scores the shown action labels in one forward pass and selects the highest-scoring option. These setup details and the reported result are documented in [DSSR, Appendix B](https://arxiv.org/html/2609.32805v2#A2).

### Writer training was a separate contribution

DSSR scores candidate notes by rolling them through future recursive rewrites and measuring the frozen reader's reference-action likelihood. It first distills selected candidates with supervised training, then applies preference training. Our current direction does not reproduce that writer-training program. See [DSSR, §4](https://arxiv.org/html/2609.32805v2#S4).

### Other important differences from our original setup

The paper uses original TextWorld rather than our TextWorldExpress CookingWorld configuration. It supplies inventory in every observation, scripts exploration before autonomous decisions, and filters the action set. Those choices reduce burdens we initially left to the agent. See [DSSR, Appendix A](https://arxiv.org/html/2609.32805v2#A1).

The lesson is not that we must reproduce every detail. It is that using the same base-model family does not reproduce the paper's trained reader or its experimental controls.

## 7. What our proposed reader training would do

Our proposed adaptation is smaller and targets the controlled assignment task:

- One shared reader LoRA adapter across prose and JSON, rank 8 on query/value projections, alpha 16, dropout 0.
- Label-token cross-entropy, AdamW at 1e-4, two epochs, effective batch size 16.
- 768 training examples and 192 validation examples, combining actual writer notes with explicitly labeled auxiliary controls.
- Targets based on the evidence supplied in the note. Missing or unresolved evidence teaches abstention, rather than guessing a hidden true answer.
- Checkpoint selection on validation data; evaluation on separate held-out families.
- Writer weights remain unadapted, with reader and writer execution isolated.

Training a reader to follow a self-consistent but factually wrong note does not make that note correct: final world-answer scoring still counts the resulting wrong answer as a system failure. This distinction separates reader supervision from factual evaluation.

These are protocol specifications, not completed training results. Full details: [matched reader-training protocol](matched-reader-training-v1.md).

## 8. Progress so far and what comes next

| Stage | Documented status |
| --- | --- |
| CookingWorld runner, memory writers, traces, and historical pilots | Implemented; successes and failures preserved |
| Controlled assignment-task harness and execution path | Implemented |
| Initial stock-reader qualification | Completed; frozen gate failed before writer calibration |
| Reader diagnostic | Completed: 312 requests; all 104 production/reference scoring pairs agreed exactly |
| Diagnostic interpretation | Selected errors reproduced; sensitivity to entity order observed; no general format winner established |
| Writer-only collection and snapshot export | Implemented |
| Four-family budget calibration | README reports in progress; this handoff does not certify completion or a selected budget |
| Reader training and matched evaluation | Specified; training driver and final comparison remain future work in the documented checkpoint |

The diagnostic also found that ordinary generated answers often violated its strict bare-letter parser. Its formal zero parse-success score is not zero semantic accuracy. Some focal wrong JSON answers nevertheless appeared in both generated output and restricted scoring.

Next steps are to finish and audit the bounded writer calibration, choose the allowance using the frozen size rule, collect training/validation notebooks, annotate their supported answers, implement and verify reader-only training, and then run the matched held-out comparison after development decisions are frozen.

Latest implementation references: [README](../README.md), [reader diagnostic results](reader-diagnostic-results-2026-11-17.md), and [writer collection guide](writer-collection-v1.md).

## 9. How to frame the introduction and related work

The introduction should motivate a specific distinction: a memory system can fail because its writer discards or corrupts information, or because its reader fails to use retained information. A representation comparison can depend on both components.

A suitable working framing is:

> We study whether task-specific reader adaptation changes the effectiveness of model-written prose and JSON memory on controlled delayed factual questions. By holding generated notebooks fixed across stock and adapted readers, we distinguish changes in downstream reading from changes in memory writing.

DSSR is the central starting point because it separates the writer and reader and explicitly trains the reader before studying writer quality. Additional related work should support a concrete part of our argument—recursive memory, reader adaptation, or evaluation controls. A larger bibliography should not imply a larger experimental scope.

We should not yet claim that JSON is superior, fine-tuning fixes the observed errors, a particular token allowance causes forgetting, or the controlled-task result transfers to autonomous gameplay.
