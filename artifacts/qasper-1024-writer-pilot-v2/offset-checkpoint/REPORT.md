# QASPER 1,024-token writer teacher checkpoint

Recorded and replayed **13 of 13** planned updates across 3 frozen training papers. Worker completion was `True`. The run used 26 teacher calls and stopped before training.

Teacher model `Qwen/Qwen3-8B` at `b968826d9c46dd6066d109eabc6255188de91218` with BF16, seed 0, temperature 0.7, top-p 0.8, top-k 20, thinking disabled, a 6,144-token input cap and a 2,048-token generation cap.

## Validator and cost

- 453 claims proposed across all attempts. Malformed responses have no parseable proposal count.
- 133 valid prioritized claims on final attempts before packing, 162 stored claims across updates, and 62 newly stored claims.
- 13 re-prompts, 2 prior-state fallbacks, and 0 empty targets.
- 74,692 teacher input tokens and 29,669 generated tokens in replayed units.
- Verified A10 reservation duration across allocations 1593.5 seconds of 2700 permitted. The result-producing worker spent 1490.4 seconds.
- At Modal list rates, the allocation-duration upper estimate is **$0.593** for GPU, four vCPUs, and 32 GiB memory. The estimate excludes storage, egress and account credits. [Modal pricing](https://modal.com/pricing).

| Validation rejection | Logged events |
| --- | ---: |
| `claim number missing verbatim from its cited span` | 87 |
| `duplicate_claim` | 40 |
| `invalid_section` | 1 |
| `malformed_json` | 2 |
| `missing_priority_id` | 16 |
| `pointer_or_notation_only_claim` | 2 |
| `priority_id_has_no_valid_fact` | 91 |
| `unknown_or_duplicate_retained_id` | 2 |

A single malformed claim can also trigger an invalid priority reference, so event counts can exceed rejected-claim counts.

## A10 LoRA smoke test

Longest row was `1703.09684`, chunk 5, prose, with 3,648 combined tokens and 835 supervised tokens. One BF16 forward/backward with gradient checkpointing on NVIDIA A10 used **14.43 GiB allocated** and **15.95 GiB reserved**. Loss was 0.6115. Base weights were frozen and the run made 0 optimizer steps.

## Evidence retention

Each cell shows complete evidence sentences found in the final notebook, followed by complete evidence sentences present in its cited spans. The second count can overstate what a paraphrase actually preserves. The same normalization and denominator apply to all three policies. Read these counts as a development diagnostic.

| Paper | Evidence sentences | Original exact / cited | Original prose / JSON tokens | Revised exact / cited | Revised prose / JSON tokens | Teacher exact / cited | Teacher prose / JSON tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1703.09684` An Analysis of Visual Question Answering Algorithms | 7 | 0 / 0 | 1017 / 986 | 0 / 0 | 1013 / 982 | 0 / 0 | 834 / 811 |
| `1709.05404` Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue | 21 | 8 / 8 | 1023 / 995 | 0 / 0 | 1018 / 996 | 0 / 2 | 469 / 459 |
| `1909.02635` Effective Use of Transformer Networks for Entity Tracking | 13 | 0 / 0 | 1015 / 991 | 2 / 2 | 1022 / 998 | 0 / 0 | 683 / 668 |

## Scope and judgment calls

- The original container used 87.4 seconds downloading and loading weights before it was stopped. Its receipts contained zero teacher responses. The resumed allocation retained the prompt, roster and validators and deducted the first allocation from the cap.
- The validator uses the exact span offsets delivered by the teacher. It compares numeric expressions and recognized written units verbatim, and logs rejects and priority overflow. Coordinate validity alone cannot establish meaning.
- The two formats share the same ranked fact set and use task, data, method, results order. The JSON targets here use an explicitly ordered serializer. The historical runner alphabetizes JSON keys, so applying this order at deployment would require a versioned renderer.
- CPU replay reproduced the teacher requests, targets, selected facts and rejection contents. The frozen worker iterated missing priority IDs as a set, so their log order could differ across processes. The report preserves the actual logged order for every attempt.
- The extent of manual semantic review is documented below. Teacher responses and source chunks remain visible in full for review.

### Manual citation checks

- **VQA chunk 1, fact `c0:101:200:1`.** The claim says the paper proposes evaluation metrics that compensate for dataset biases. Its citation begins “QA), an algorithm must answer text-based questions about images.” The cited slice never names the proposed metrics. The prose may describe the paper correctly, but this source link cannot verify it.
- **VQA chunk 2, fact `c1:935:1062:8`.** The claim describes how the paper selects color and activity questions. The attached slice begins partway through “geometric objects” and describes CLEVR's material attribute and question categories. The second update also retained all eight first-update facts, so the first failed citation survived the update unchanged.
- **VQA final memory.** The first incorrect evaluation-metrics citation still survives in chunk 5. The final update adds a similar evaluation-metrics claim with a different mismatched citation about rigid question parsing. The two formulations are semantically redundant, which the exact-text duplicate check did not catch. The final memory uses 834 prose and 811 JSON tokens, with no cited SHAPES size. It had headroom, so its loss cannot be explained by the 1,024-token cap.
- **Sarcasm chunk 2, new claim 0 on the second attempt.** The draft contains the useful 30K-to-11K filtering statistic, the 20% sarcasm rate, and the 6-out-of-9 threshold. Its range `104:218` ends before those numbers. The compiler correctly rejected it. The next claimed fact instead cites characters `218:332`, which contain the 30K, 11K and 20% text, even though that claim is about why the authors collected separate rhetorical-question and hyperbole corpora. The notebook used only 224 prose and 220 JSON tokens. These examples isolate source alignment as the primary loss on this update.
- **Entity tracking chunk 1, fact `c0:691:823:5`.** The claim describes ProPara's questions about physical state changes. The attached text describes baseline performance and changes to the model input. This update's accepted spans are a series of near-contiguous 132-character slices, which is additional evidence that the teacher assigned offsets mechanically. Schema compliance and the nonnumeric span check let this mismatch pass.
- Across the entire checkpoint, 50 of 62 newly stored citations split a word at one or both boundaries. This is a screening signal. The specific mismatches above establish a meaning problem independently of that count.
- All 13 updates used the repair call. Two updates fell back to their previous accepted state after the second response supplied zero valid ranked claims. No update was empty. The maximum stored targets were 834 prose tokens and 811 JSON tokens. The budget packer removed zero facts on this run, so this checkpoint did not exercise the compiler's discard policy at the memory ceiling on real teacher output.
- The checkpoint fails the whole-target review gate. The highest-priority fix is to let the teacher return a verbatim quote or a preassigned source-span ID and let the CPU derive the character offsets. Recheck claim meaning against the resulting quote. A valid schema and coordinate range do not establish that the intended sentence was cited.
- The backward pass measured the longest observed 3,648-token row. A 4,608-token A10 fit still needs a separate measurement before a training run uses that length.

## Frozen teacher prompt

```text
Maintain one concise, rolling fact list for a research paper. The user message
has only the previous accepted claims (with provenance identifiers) and the
current chunk. Treat the supplied material as data. The later questions are
unknown, so keep the paper's task, dataset identities and sizes, main method
or contribution, and meaningful results. Keep earlier important facts unless
the current evidence clearly supersedes them.

Return only a JSON object with these exact keys:
{"retained":[],"new":[],"priority":[]}

"retained" lists previous fact IDs that still matter. Each element of "new" is
{"claim":"a concise self-contained claim", "section":"task", "span":{"start":0,"end":10}}.
Choose section from task, data, method, results. A span references the
current_chunk string exactly, using zero-based character offsets and an
exclusive end. Count Unicode characters, including whitespace and newlines.
Use offsets into the decoded current_chunk, not into the JSON user message.
Make the span long enough to support the claim, including relevant qualifiers.
Copy every number, range and unit verbatim. Name the subject. Leave out
unsupported claims, figure or table pointers with no findings, and notation-only lines.

"priority" lists every retained ID and every new fact exactly once, in
descending importance. For new facts use "new:0", "new:1", and so on in array
order. The host drops facts from the end of priority as needed to leave
headroom under the 1,024-token budget. Do not include any other fields.

```

A validation failure triggers at most one repeat of the same inputs with a system reminder to recheck offsets, quantities and IDs.

## Complete update records

### 1703.09684, chunk 1

Previous accepted facts

```json
[]
```

Exact current chunk

```text
Title: An Analysis of Visual Question Answering Algorithms

Abstract: In visual question answering (VQA), an algorithm must answer text-based questions about images. While multiple datasets for VQA have been created since late 2014, they all have flaws in both their content and the way algorithms are evaluated on them. As a result, evaluation scores are inflated and predominantly determined by answering easier questions, making it difficult to compare different methods. In this paper, we analyze existing VQA algorithms using a new dataset. It contains over 1.6 million questions organized into 12 different categories. We also introduce questions that are meaningless for a given image to force a VQA system to reason about image content. We propose new evaluation schemes that compensate for over-represented question-types and make it easier to study the strengths and weaknesses of algorithms. We analyze the performance of both baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experiments establish how attention helps certain categories more than others, determine which models work better than others, and explain how simple models (e.g. MLP) can surpass more complex models (MCB) by simply learning to answer large, easy question categories.

[Paragraph 0; Introduction]
In open-ended visual question answering (VQA) an algorithm must produce answers to arbitrary text-based questions about images BIBREF0 , BIBREF1 . VQA is an exciting computer vision problem that requires a system to be capable of many tasks. Truly solving VQA would be a milestone in artificial intelligence, and would significantly advance human computer interaction. However, VQA datasets must test a wide range of abilities for progress to be adequately measured.

[Paragraph 1; Introduction]
VQA research began in earnest in late 2014 when the DAQUAR dataset was released BIBREF0 . Including DAQUAR, six major VQA datasets have been released, and algorithms have rapidly improved. On the most popular dataset, `The VQA Dataset' BIBREF1 , the best algorithms are now approaching 70% accuracy BIBREF2 (human performance is 83%). While these results are promising, there are critical problems with existing datasets in terms of multiple kinds of biases. Moreover, because existing datasets do not group instances into meaningful categories, it is not easy to compare the abilities of individual algorithms. For example, one method may excel at color questions compared to answering questions requiring spatial reasoning. Because color questions are far more common in the dataset, an algorithm that performs well at spatial reasoning will not be appropriately rewarded for that feat due to the evaluation metrics that are used.

[Paragraph 2; Introduction]
Contributions: Our paper has four major contributions aimed at better analyzing and comparing VQA algorithms: 1) We create a new VQA benchmark dataset where questions are divided into 12 different categories based on the task they solve; 2) We propose two new evaluation metrics that compensate for forms of dataset bias; 3) We balance the number of yes/no object presence detection questions to assess whether a balanced distribution can help algorithms learn better; and 4) We introduce absurd questions that force an algorithm to determine if a question is valid for a given image. We then use the new dataset to re-train and evaluate both baseline and state-of-the-art VQA algorithms. We found that our proposed approach enables more nuanced comparisons of VQA algorithms, and helps us understand the benefits of specific techniques better. In addition, it also allowed us to answer several key questions about VQA algorithms, such as, `Is the generalization capacity of the algorithms hindered by the bias in the dataset?', `Does the use of spatial attention help answer specific question-types?', `How successful are the VQA algorithms in answering less-common questions?', and 'Can the VQA algorithms differentiate between real and absurd questions?'

[Paragraph 3; Prior Natural Image VQA Datasets]
Six datasets for VQA with natural images have been released between 2014–2016: DAQUAR BIBREF0 , COCO-QA BIBREF3 , FM-IQA BIBREF4 , The VQA Dataset BIBREF1 , Visual7W BIBREF5 , and Visual Genome BIBREF6 . FM-IQA needs human judges and has not been widely used, so we do not discuss it further. Table 1 shows statistics for the other datasets. Following others BIBREF7 , BIBREF8 , BIBREF9 , we refer to the portion of The VQA Dataset containing natural images as COCO-VQA. Detailed dataset reviews can be found in BIBREF10 and BIBREF11 .

[Paragraph 4; Prior Natural Image VQA Datasets]
All of the aforementioned VQA datasets are biased. DAQUAR and COCO-QA are small and have a limited variety of question-types. Visual Genome, Visual7W, and COCO-VQA are larger, but they suffer from several biases. Bias takes the form of both the kinds of questions asked and the answers that people give for them. For COCO-VQA, a system trained using only question features achieves 50% accuracy BIBREF7 . This suggests that some questions have predictable answers. Without a more nuanced analysis, it is challenging to determine what kinds of questions are more dependent on the image. For datasets made using Mechanical Turk, annotators often ask object recognition questions, e.g., `What is in the image?' or `Is there an elephant in the image?'. Note that in the latter example, annotators rarely ask that kind of question unless the object is in the image. On COCO-VQA, 79% of questions beginning with `Is there a' will have `yes' as their ground truth answer.

[Paragraph 5; Prior Natural Image VQA Datasets]
In 2017, the VQA 2.0 BIBREF12 dataset was introduced. In VQA 2.0, the same question is asked for two different images and annotators are instructed to give opposite answers, which helped reduce language bias. However, in addition to language bias, these datasets are also biased in their distribution of different types of questions and the distribution of answers within each question-type. Existing VQA datasets use performance metrics that treat each test instance with equal value (e.g., simple accuracy). While some do compute additional statistics for basic question-types, overall performance is not computed from these sub-scores BIBREF1 , BIBREF3 . This exacerbates the issues with the bias because the question-types that are more likely to be biased are also more common. Questions beginning with `Why' and `Where' are rarely asked by annotators compared to those beginning with `Is' and 'Are'. For example, on COCO-VQA, improving accuracy on `Is/Are' questions by 15% will increase overall accuracy by over 5%, but answering all `Why/Where' questions correctly will increase accuracy by only 4.1% BIBREF10 . Due to the inability of the existing evaluation metrics to properly address these biases, algorithms trained on these datasets learn to exploit these biases, resulting in systems that work poorly when deployed in the real-world.

[Paragraph 6; Prior Natural Image VQA Datasets]
For related reasons, major benchmarks released in the last decade do not use simple accuracy for evaluating image recognition and related computer vision tasks, but instead use metrics such as mean-per-class accuracy that compensates for unbalanced categories. For example, on Caltech-101 BIBREF13 , even with balanced training data, simple accuracy fails to address the fact that some categories were much easier to classify than others (e.g., faces and planes were easy and also had the largest number of test images). Mean per-class accuracy compensates for this by requiring a system to do well on each category, even when the amount of test instances in categories vary considerably.

[Paragraph 7; Prior Natural Image VQA Datasets]
Existing benchmarks do not require reporting accuracies across different question-types. Even when they are reported, the question-types can be too coarse to be useful, e.g., `yes/no', `number' and `other' in COCO-VQA. To improve the analysis of the VQA algorithms, we categorize the questions into meaningful types, calculate the sub-scores, and incorporate them in our evaluation metrics.

[Paragraph 8; Synthetic Datasets that Fight Bias]
Previous works have studied bias in VQA and proposed countermeasures. In BIBREF14 , the Yin and Yang dataset was created to study the effect of having an equal number of binary (yes/no) questions about cartoon images. They found that answering questions from a balanced dataset was harder. This work is significant, but it was limited to yes/no questions and their approach using cartoon imagery cannot be directly extended to real-world images.


```

Raw teacher response, attempt 1

```text
{
  "retained": [],
  "new": [
    {
      "claim": "The paper introduces a new VQA dataset containing over 1.6 million questions organized into 12 different categories.",
      "section": "task",
      "span": {"start": 31, "end": 112}
    },
    {
      "claim": "The paper proposes new evaluation schemes to compensate for over-represented question-types and improve the comparison of VQA algorithms.",
      "section": "task",
      "span": {"start": 113, "end": 203}
    },
    {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "section": "task",
      "span": {"start": 204, "end": 306}
    },
    {
      "claim": "The paper finds that attention helps certain categories more than others and determines which models work better than others.",
      "section": "task",
      "span": {"start": 307, "end": 402}
    },
    {
      "claim": "The paper shows that simple models (e.g., MLP) can surpass more complex models (MCB) by learning to answer large, easy question categories.",
      "section": "task",
      "span": {"start": 403, "end": 504}
    },
    {
      "claim": "The paper discusses the limitations of existing VQA datasets, including biases in question types and evaluation metrics.",
      "section": "data",
      "span": {"start": 505, "end": 608}
    },
    {
      "claim": "The paper mentions that the VQA Dataset (COCO-VQA) has a high proportion of `Is there a' questions, with 79% of such questions having `yes' as their ground truth answer.",
      "section": "data",
      "span": {"start": 609, "end": 723}
    },
    {
      "claim": "The paper states that improving accuracy on `Is/Are' questions by 15% increases overall accuracy by over 5%, while answering all `Why/Where' questions correctly increases accuracy by only 4.1%.",
      "section": "data",
      "span": {"start": 724, "end": 838}
    },
    {
      "claim": "The paper highlights that existing VQA datasets use simple accuracy metrics, which do not account for biases and lead to algorithms that perform poorly in real-world scenarios.",
      "section": "data",
      "span": {"start": 839, "end": 941}
    },
    {
      "claim": "The paper introduces absurd questions to force VQA systems to determine if a question is valid for a given image.",
      "section": "method",
      "span": {"start": 942, "end": 1040}
    },
    {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them into evaluation metrics to improve VQA analysis.",
      "section": "method",
      "span": {"start": 1041, "end": 1145}
    },
    {
      "claim": "The paper discusses the Yin and Yang dataset, which was created to study the effect of balanced binary (yes/no) questions about cartoon images.",
      "section": "method",
      "span": {"start": 1146, "end": 1253}
    }
  ],
  "priority": ["new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper introduces a new VQA dataset containing over 1.6 million questions organized into 12 different categories.",
      "section": "task",
      "span": {
        "end": 112,
        "start": 31
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper mentions that the VQA Dataset (COCO-VQA) has a high proportion of `Is there a' questions, with 79% of such questions having `yes' as their ground truth answer.",
      "section": "data",
      "span": {
        "end": 723,
        "start": 609
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that improving accuracy on `Is/Are' questions by 15% increases overall accuracy by over 5%, while answering all `Why/Where' questions correctly increases accuracy by only 4.1%.",
      "section": "data",
      "span": {
        "end": 838,
        "start": 724
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": [],
  "new": [
    {
      "claim": "The paper introduces a new VQA dataset containing over 1.6 million questions organized into 12 different categories.",
      "section": "task",
      "span": {"start": 0, "end": 100}
    },
    {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "section": "task",
      "span": {"start": 101, "end": 200}
    },
    {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "section": "task",
      "span": {"start": 201, "end": 300}
    },
    {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "section": "task",
      "span": {"start": 301, "end": 400}
    },
    {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "section": "task",
      "span": {"start": 401, "end": 500}
    },
    {
      "claim": "The paper discusses six major VQA datasets released between 2014–2016, including DAQUAR, COCO-QA, Visual7W, and The VQA Dataset.",
      "section": "data",
      "span": {"start": 501, "end": 600}
    },
    {
      "claim": "The paper mentions that the VQA 2.0 dataset was introduced in 2017 to reduce language bias by asking the same question for two different images and instructing annotators to give opposite answers.",
      "section": "data",
      "span": {"start": 601, "end": 700}
    },
    {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "section": "data",
      "span": {"start": 701, "end": 800}
    },
    {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "section": "method",
      "span": {"start": 801, "end": 900}
    },
    {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "section": "method",
      "span": {"start": 901, "end": 1000}
    },
    {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "section": "method",
      "span": {"start": 1001, "end": 1100}
    }
  ],
  "priority": ["new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper introduces a new VQA dataset containing over 1.6 million questions organized into 12 different categories.",
      "section": "task",
      "span": {
        "end": 100,
        "start": 0
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper discusses six major VQA datasets released between 2014–2016, including DAQUAR, COCO-QA, Visual7W, and The VQA Dataset.",
      "section": "data",
      "span": {
        "end": 600,
        "start": 501
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper mentions that the VQA 2.0 dataset was introduced in 2017 to reduce language bias by asking the same question for two different images and instructing annotators to give opposite answers.",
      "section": "data",
      "span": {
        "end": 700,
        "start": 601
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "id": "c0:101:200:1",
      "quote": "QA), an algorithm must answer text-based questions about images. While multiple datasets for VQA ha",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 200,
        "start": 101
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "id": "c0:201:300:2",
      "quote": "e been created since late 2014, they all have flaws in both their content and the way algorithms ar",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 300,
        "start": 201
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "id": "c0:301:400:3",
      "quote": " evaluated on them. As a result, evaluation scores are inflated and predominantly determined by ans",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 400,
        "start": 301
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "id": "c0:401:500:4",
      "quote": "ering easier questions, making it difficult to compare different methods. In this paper, we analyze",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 500,
        "start": 401
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "id": "c0:701:800:7",
      "quote": "a VQA system to reason about image content. We propose new evaluation schemes that compensate for o",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 800,
        "start": 701
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "id": "c0:801:900:8",
      "quote": "er-represented question-types and make it easier to study the strengths and weaknesses of algorithm",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 900,
        "start": 801
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "id": "c0:901:1000:9",
      "quote": ". We analyze the performance of both baseline and state-of-the-art VQA models, including multi-moda",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1000,
        "start": 901
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "id": "c0:1001:1100:10",
      "quote": " compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experim",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1100,
        "start": 1001
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 261 stored tokens, 2342 combined tokens

```text
[Task]
- The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.
- The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.
- The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.
- The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.
[Data]
- The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.
[Method]
- The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.
- The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.
- The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.
```

JSON target, 254 stored tokens, 2376 combined tokens

```json
{"task":["The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.","The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.","The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.","The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories."],"data":["The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer."],"method":["The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.","The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.","The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images."]}
```

### 1703.09684, chunk 2

Previous accepted facts

```json
[
  {
    "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
    "id": "c0:101:200:1",
    "quote": "QA), an algorithm must answer text-based questions about images. While multiple datasets for VQA ha",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 200,
      "start": 101
    }
  },
  {
    "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
    "id": "c0:201:300:2",
    "quote": "e been created since late 2014, they all have flaws in both their content and the way algorithms ar",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 300,
      "start": 201
    }
  },
  {
    "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
    "id": "c0:301:400:3",
    "quote": " evaluated on them. As a result, evaluation scores are inflated and predominantly determined by ans",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 400,
      "start": 301
    }
  },
  {
    "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
    "id": "c0:401:500:4",
    "quote": "ering easier questions, making it difficult to compare different methods. In this paper, we analyze",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 500,
      "start": 401
    }
  },
  {
    "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
    "id": "c0:701:800:7",
    "quote": "a VQA system to reason about image content. We propose new evaluation schemes that compensate for o",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 800,
      "start": 701
    }
  },
  {
    "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
    "id": "c0:801:900:8",
    "quote": "er-represented question-types and make it easier to study the strengths and weaknesses of algorithm",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 900,
      "start": 801
    }
  },
  {
    "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
    "id": "c0:901:1000:9",
    "quote": ". We analyze the performance of both baseline and state-of-the-art VQA models, including multi-moda",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1000,
      "start": 901
    }
  },
  {
    "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
    "id": "c0:1001:1100:10",
    "quote": " compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experim",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1100,
      "start": 1001
    }
  }
]
```

Exact current chunk

```text
[Paragraph 9; Synthetic Datasets that Fight Bias]
One of the goals of this paper is to determine what kinds of questions an algorithm can answer easily. In BIBREF15 , the SHAPES dataset was proposed, which has similar objectives. SHAPES is a small dataset, consisting of 64 images that are composed by arranging colored geometric shapes in different spatial orientations. Each image has the same 244 yes/no questions, resulting in 15,616 questions. Although SHAPES serves as an important adjunct evaluation, it alone cannot suffice for testing a VQA algorithm. The major limitation of SHAPES is that all of its images are of 2D shapes, which are not representative of real-world imagery. Along similar lines, Compositional Language and Elementary Visual Reasoning (CLEVR) BIBREF16 also proposes use of 3D rendered geometric objects to study reasoning capacities of a model. CLEVR is larger than SHAPES and makes use of 3D rendered geometric objects. In addition to shape and color, it adds material property to the objects. CLEVR has five types of questions: attribute query, attribute comparison, integer comparison, counting, and existence.

[Paragraph 10; Synthetic Datasets that Fight Bias]
Both SHAPES and CLEVR were specifically tailored for compositional language approaches BIBREF15 and downplay the importance of visual reasoning. For instance, the CLEVR question, `What size is the cylinder that is left of the brown metal thing that is left of the big sphere?' requires demanding language reasoning capabilities, but only limited visual understanding is needed to parse simple geometric objects. Unlike these three synthetic datasets, our dataset contains natural images and questions. To improve algorithm analysis and comparison, our dataset has more (12) explicitly defined question-types and new evaluation metrics.

[Paragraph 11; TDIUC for Nuanced VQA Analysis]
In the past two years, multiple publicly released datasets have spurred the VQA research. However, due to the biases and issues with evaluation metrics, interpreting and comparing the performance of VQA systems can be opaque. We propose a new benchmark dataset that explicitly assigns questions into 12 distinct categories. This enables measuring performance within each category and understand which kind of questions are easy or hard for today's best systems. Additionally, we use evaluation metrics that further compensate for the biases. We call the dataset the Task Driven Image Understanding Challenge (TDIUC). The overall statistics and example images of this dataset are shown in Table 1 and Fig. 2 respectively.

[Paragraph 12; TDIUC for Nuanced VQA Analysis]
TDIUC has 12 question-types that were chosen to represent both classical computer vision tasks and novel high-level vision tasks which require varying degrees of image understanding and reasoning. The question-types are:

[Paragraph 13; TDIUC for Nuanced VQA Analysis]
The number of each question-type in TDIUC is given in Table 2 . The questions come from three sources. First, we imported a subset of questions from COCO-VQA and Visual Genome. Second, we created algorithms that generated questions from COCO's semantic segmentation annotations BIBREF17 , and Visual Genome's objects and attributes annotations BIBREF6 . Third, we used human annotators for certain question-types. In the following sections, we briefly describe each of these methods.

[Paragraph 14; Importing Questions from Existing Datasets]
We imported questions from COCO-VQA and Visual Genome belonging to all question-types except `object utilities and affordances'. We did this by using a large number of templates and regular expressions. For Visual Genome, we imported questions that had one word answers. For COCO-VQA, we imported questions with one or two word answers and in which five or more annotators agreed.

[Paragraph 15; Importing Questions from Existing Datasets]
For color questions, a question would be imported if it contained the word `color' in it and the answer was a commonly used color. Questions were classified as activity or sports recognition questions if the answer was one of nine common sports or one of fifteen common activities and the question contained common verbs describing actions or sports, e.g., playing, throwing, etc. For counting, the question had to begin with `How many' and the answer had to be a small countable integer (1-16). The other categories were determined using regular expressions. For example, a question of the form `Are feeling ?' was classified as sentiment understanding and `What is to the right of/left of/ behind the ?' was classified as positional reasoning. Similarly, `What <OBJECT CATEGORY> is in the image?' and similar templates were used to populate subordinate object recognition questions. This method was used for questions about the season and weather as well, e.g., `What season is this?', `Is this rainy/sunny/cloudy?', or `What is the weather like?' were imported to scene classification.

[Paragraph 16; Generating Questions using Image Annotations]
Images in the COCO dataset and Visual Genome both have individual regions with semantic knowledge attached to them. We exploit this information to generate new questions using question templates. To introduce variety, we define multiple templates for each question-type and use the annotations to populate them. For example, for counting we use 8 templates, e.g., `How many <objects> are there?', `How many <objects> are in the photo?', etc. Since the COCO and Visual Genome use different annotation formats, we discuss them separately.

[Paragraph 17; Generating Questions using Image Annotations]
Sport recognition, counting, subordinate object recognition, object presence, scene understanding, positional reasoning, and absurd questions were created from COCO, similar to the scheme used in BIBREF18 . For counting, we count the number of object instances in an image annotation. To minimize ambiguity, this was only done if objects covered an area of at least 2,000 pixels.

[Paragraph 18; Generating Questions using Image Annotations]
For subordinate object recognition, we create questions that require identifying an object's subordinate-level object classification based on its larger semantic category. To do this, we use COCO supercategories, which are semantic concepts encompassing several objects under a common theme, e.g., the supercategory `furniture' contains chair, couch, etc. If the image contains only one type of furniture, then a question similar to `What kind of furniture is in the picture?' is generated because the answer is not ambiguous. Using similar heuristics, we create questions about identifying food, electronic appliances, kitchen appliances, animals, and vehicles.

[Paragraph 19; Generating Questions using Image Annotations]
For object presence questions, we find images with objects that have an area larger than 2,000 pixels and produce a question similar to `Is there a <object> in the picture?' These questions will have `yes' as an answer. To create negative questions, we ask questions about COCO objects that are not present in an image. To make this harder, we prioritize the creation of questions referring to absent objects that belong to the same supercategory of objects that are present in the image. A street scene is more likely to contain trucks and cars than it is to contain couches and televisions. Therefore, it is more difficult to answer `Is there a truck?' in a street scene than it is to answer `Is there a couch?'

[Paragraph 20; Generating Questions using Image Annotations]
For sport recognition questions, we detect the presence of specific sports equipment in the annotations and ask questions about the type of sport being played. Images must only contain sports equipment for one particular sport. A similar approach was used to create scene understanding questions. For example, if a toilet and a sink are present in annotations, the room is a bathroom and an appropriate scene recognition question can be created. Additionally, we use the supercategories `indoor' and `outdoor' to ask questions about where a photo was taken.

[Paragraph 21; Generating Questions using Image Annotations]
For creating positional reasoning questions, we use the relative locations of bounding boxes to create questions similar to `What is to the left/right of <object>?' This can be ambiguous due to overlapping objects, so we employ the following heuristics to eliminate ambiguity: 1) The vertical separation between the two bounding boxes should be within a small threshold; 2) The objects should not overlap by more than the half the length of its counterpart; and 3) The objects should not be horizontally separated by more than a distance threshold, determined by subjectively judging optimal separation to reduce ambiguity. We tried to generate above/below questions, but the results were unreliable.

[Paragraph 22; Generating Questions using Image Annotations]
Absurd questions test the ability of an algorithm to judge when a question is not answerable based on the image's content. To make these, we make a list of the objects that are absent from a given image, and then we find questions from rest of TDIUC that ask about these absent objects, with the exception of yes/no and counting questions. This includes questions imported from COCO-VQA, auto-generated questions, and manually created questions. We make a list of all possible questions that would be `absurd' for each image and we uniformly sample three questions per image. In effect, we will have same question repeated multiple times throughout the dataset, where it can either be a genuine question or a nonsensical question. The algorithm must answer `Does Not Apply' if the question is absurd.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10"],
  "new": [
    {"claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.", "section": "data", "span": {"start": 100, "end": 215}},
    {"claim": "The paper states that SHAPES consists of 64 images composed of colored geometric shapes and has 244 yes/no questions, resulting in 15,616 total questions.", "section": "data", "span": {"start": 135, "end": 200}},
    {"claim": "The paper mentions that CLEVR is larger than SHAPES and includes 3D rendered geometric objects with attributes such as shape, color, and material.", "section": "data", "span": {"start": 195, "end": 260}},
    {"claim": "The paper notes that the TDIUC dataset contains natural images and questions, with 12 explicitly defined question-types and new evaluation metrics for improved VQA analysis.", "section": "data", "span": {"start": 330, "end": 435}},
    {"claim": "The paper states that TDIUC includes questions from three sources: COCO-VQA and Visual Genome, generated algorithms using annotations, and human annotators for specific question-types.", "section": "data", "span": {"start": 385, "end": 490}},
    {"claim": "The paper mentions that TDIUC has 12 question-types, which include classical computer vision tasks and novel high-level vision tasks requiring varying degrees of image understanding and reasoning.", "section": "data", "span": {"start": 300, "end": 415}},
    {"claim": "The paper states that TDIUC's questions come from COCO-VQA and Visual Genome, with specific criteria for importing questions based on answer length and annotator agreement.", "section": "data", "span": {"start": 440, "end": 545}},
    {"claim": "The paper mentions that TDIUC generates questions using COCO and Visual Genome annotations, with multiple templates for each question-type to introduce variety.", "section": "data", "span": {"start": 550, "end": 655}},
    {"claim": "The paper states that TDIUC includes absurd questions to test the ability of algorithms to judge when a question is not answerable based on the image's content.", "section": "data", "span": {"start": 700, "end": 805}},
    {"claim": "The paper mentions that TDIUC includes questions about object presence, scene understanding, positional reasoning, and other categories generated from annotations.", "section": "data", "span": {"start": 660, "end": 765}}
  ],
  "priority": ["c0:1001:1100:10", "c0:901:1000:9", "c0:101:200:1", "c0:201:300:2", "c0:701:800:7", "c0:801:900:8", "c0:301:400:3", "c0:401:500:4", "new:9", "new:8", "new:7", "new:6", "new:5", "new:4", "new:3", "new:2"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that SHAPES consists of 64 images composed of colored geometric shapes and has 244 yes/no questions, resulting in 15,616 total questions.",
      "section": "data",
      "span": {
        "end": 200,
        "start": 135
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper mentions that CLEVR is larger than SHAPES and includes 3D rendered geometric objects with attributes such as shape, color, and material.",
      "section": "data",
      "span": {
        "end": 260,
        "start": 195
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper notes that the TDIUC dataset contains natural images and questions, with 12 explicitly defined question-types and new evaluation metrics for improved VQA analysis.",
      "section": "data",
      "span": {
        "end": 435,
        "start": 330
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that TDIUC includes questions from three sources: COCO-VQA and Visual Genome, generated algorithms using annotations, and human annotators for specific question-types.",
      "section": "data",
      "span": {
        "end": 490,
        "start": 385
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper mentions that TDIUC has 12 question-types, which include classical computer vision tasks and novel high-level vision tasks requiring varying degrees of image understanding and reasoning.",
      "section": "data",
      "span": {
        "end": 415,
        "start": 300
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "new:0",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "id": "c1:100:215:0",
      "quote": "t kinds of questions an algorithm can answer easily. In BIBREF15 , the SHAPES dataset was proposed, which has simil",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 215,
        "start": 100
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10"],
  "new": [
    {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "section": "data",
      "span": {"start": 0, "end": 133}
    },
    {
      "claim": "SHAPES is a small dataset with 64 images composed of colored geometric shapes and 244 yes/no questions, resulting in 15,616 questions.",
      "section": "data",
      "span": {"start": 134, "end": 234}
    },
    {
      "claim": "CLEVR is a larger dataset that uses 3D rendered geometric objects and includes five types of questions: attribute query, attribute comparison, integer comparison, counting, and existence.",
      "section": "data",
      "span": {"start": 235, "end": 343}
    },
    {
      "claim": "The paper's dataset contains natural images and questions, with more (12) explicitly defined question-types and new evaluation metrics compared to synthetic datasets like SHAPES and CLEVR.",
      "section": "data",
      "span": {"start": 344, "end": 458}
    },
    {
      "claim": "The paper proposes a new benchmark dataset called TDIUC, which explicitly assigns questions into 12 distinct categories to enable measuring performance within each category and understanding which kinds of questions are easy or hard for today's best systems.",
      "section": "data",
      "span": {"start": 459, "end": 583}
    },
    {
      "claim": "TDIUC has 12 question-types that represent both classical computer vision tasks and novel high-level vision tasks requiring varying degrees of image understanding and reasoning.",
      "section": "data",
      "span": {"start": 584, "end": 694}
    },
    {
      "claim": "The number of each question-type in TDIUC is given in Table 2, and the questions come from three sources: a subset of questions from COCO-VQA and Visual Genome, algorithms generating questions from COCO's semantic segmentation annotations and Visual Genome's objects and attributes annotations, and human annotators for certain question-types.",
      "section": "data",
      "span": {"start": 695, "end": 820}
    },
    {
      "claim": "The paper imports questions from COCO-VQA and Visual Genome, using templates and regular expressions, and includes questions with one or two word answers and answers agreed upon by five or more annotators.",
      "section": "data",
      "span": {"start": 821, "end": 934}
    },
    {
      "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
      "section": "data",
      "span": {"start": 935, "end": 1062}
    },
    {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "section": "data",
      "span": {"start": 1063, "end": 1182}
    },
    {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "section": "data",
      "span": {"start": 1183, "end": 1307}
    },
    {
      "claim": "Absurd questions are generated by sampling three questions per image from the list of possible absurd questions, where the algorithm must answer `Does Not Apply' if the question is not answerable based on the image's content.",
      "section": "data",
      "span": {"start": 1308, "end": 1421}
    }
  ],
  "priority": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "SHAPES is a small dataset with 64 images composed of colored geometric shapes and 244 yes/no questions, resulting in 15,616 questions.",
      "section": "data",
      "span": {
        "end": 234,
        "start": 134
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "CLEVR is a larger dataset that uses 3D rendered geometric objects and includes five types of questions: attribute query, attribute comparison, integer comparison, counting, and existence.",
      "section": "data",
      "span": {
        "end": 343,
        "start": 235
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper's dataset contains natural images and questions, with more (12) explicitly defined question-types and new evaluation metrics compared to synthetic datasets like SHAPES and CLEVR.",
      "section": "data",
      "span": {
        "end": 458,
        "start": 344
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper proposes a new benchmark dataset called TDIUC, which explicitly assigns questions into 12 distinct categories to enable measuring performance within each category and understanding which kinds of questions are easy or hard for today's best systems.",
      "section": "data",
      "span": {
        "end": 583,
        "start": 459
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "TDIUC has 12 question-types that represent both classical computer vision tasks and novel high-level vision tasks requiring varying degrees of image understanding and reasoning.",
      "section": "data",
      "span": {
        "end": 694,
        "start": 584
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "pointer_or_notation_only_claim",
    "value": {
      "claim": "The number of each question-type in TDIUC is given in Table 2, and the questions come from three sources: a subset of questions from COCO-VQA and Visual Genome, algorithms generating questions from COCO's semantic segmentation annotations and Visual Genome's objects and attributes annotations, and human annotators for certain question-types.",
      "section": "data",
      "span": {
        "end": 820,
        "start": 695
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper imports questions from COCO-VQA and Visual Genome, using templates and regular expressions, and includes questions with one or two word answers and answers agreed upon by five or more annotators.",
      "section": "data",
      "span": {
        "end": 934,
        "start": 821
      }
    }
  },
  {
    "entry": "new:11",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Absurd questions are generated by sampling three questions per image from the list of possible absurd questions, where the algorithm must answer `Does Not Apply' if the question is not answerable based on the image's content.",
      "section": "data",
      "span": {
        "end": 1421,
        "start": 1308
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:11"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "id": "c1:0:133:0",
      "quote": "[Paragraph 9; Synthetic Datasets that Fight Bias]\nOne of the goals of this paper is to determine what kinds of questions an algorithm",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 133,
        "start": 0
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
      "id": "c1:935:1062:8",
      "quote": "etric objects. In addition to shape and color, it adds material property to the objects. CLEVR has five types of questions: att",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 1062,
        "start": 935
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "id": "c1:1063:1182:9",
      "quote": "ibute query, attribute comparison, integer comparison, counting, and existence.\n\n[Paragraph 10; Synthetic Datasets that",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 1182,
        "start": 1063
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "id": "c1:1183:1307:10",
      "quote": "Fight Bias]\nBoth SHAPES and CLEVR were specifically tailored for compositional language approaches BIBREF15 and downplay the",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 1307,
        "start": 1183
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 422 stored tokens, 2896 combined tokens

```text
[Task]
- The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.
- The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.
- The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.
- The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.
[Data]
- The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.
- The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.
- For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.
- The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.
- The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.
[Method]
- The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.
- The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.
- The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.
```

JSON target, 411 stored tokens, 2918 combined tokens

```json
{"task":["The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.","The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.","The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.","The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories."],"data":["The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.","The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.","For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.","The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.","The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question."],"method":["The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.","The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.","The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images."]}
```

### 1703.09684, chunk 3

Previous accepted facts

```json
[
  {
    "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
    "id": "c0:101:200:1",
    "quote": "QA), an algorithm must answer text-based questions about images. While multiple datasets for VQA ha",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 200,
      "start": 101
    }
  },
  {
    "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
    "id": "c0:201:300:2",
    "quote": "e been created since late 2014, they all have flaws in both their content and the way algorithms ar",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 300,
      "start": 201
    }
  },
  {
    "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
    "id": "c0:301:400:3",
    "quote": " evaluated on them. As a result, evaluation scores are inflated and predominantly determined by ans",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 400,
      "start": 301
    }
  },
  {
    "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
    "id": "c0:401:500:4",
    "quote": "ering easier questions, making it difficult to compare different methods. In this paper, we analyze",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 500,
      "start": 401
    }
  },
  {
    "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
    "id": "c0:701:800:7",
    "quote": "a VQA system to reason about image content. We propose new evaluation schemes that compensate for o",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 800,
      "start": 701
    }
  },
  {
    "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
    "id": "c0:801:900:8",
    "quote": "er-represented question-types and make it easier to study the strengths and weaknesses of algorithm",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 900,
      "start": 801
    }
  },
  {
    "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
    "id": "c0:901:1000:9",
    "quote": ". We analyze the performance of both baseline and state-of-the-art VQA models, including multi-moda",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1000,
      "start": 901
    }
  },
  {
    "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
    "id": "c0:1001:1100:10",
    "quote": " compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experim",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1100,
      "start": 1001
    }
  },
  {
    "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
    "id": "c1:0:133:0",
    "quote": "[Paragraph 9; Synthetic Datasets that Fight Bias]\nOne of the goals of this paper is to determine what kinds of questions an algorithm",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 133,
      "start": 0
    }
  },
  {
    "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
    "id": "c1:935:1062:8",
    "quote": "etric objects. In addition to shape and color, it adds material property to the objects. CLEVR has five types of questions: att",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1062,
      "start": 935
    }
  },
  {
    "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
    "id": "c1:1063:1182:9",
    "quote": "ibute query, attribute comparison, integer comparison, counting, and existence.\n\n[Paragraph 10; Synthetic Datasets that",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1182,
      "start": 1063
    }
  },
  {
    "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
    "id": "c1:1183:1307:10",
    "quote": "Fight Bias]\nBoth SHAPES and CLEVR were specifically tailored for compositional language approaches BIBREF15 and downplay the",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1307,
      "start": 1183
    }
  }
]
```

Exact current chunk

```text
[Paragraph 23; Generating Questions using Image Annotations]
Visual Genome's annotations contain region descriptions, relationship graphs, and object boundaries. However, the annotations can be both non-exhaustive and duplicated, which makes using them to automatically make QA pairs difficult. We only use Visual Genome to make color and positional reasoning questions. The methods we used are similar to those used with COCO, but additional precautions were needed due to quirks in their annotations. Additional details are provided in the Appendix.

[Paragraph 24; Manual Annotation]
Creating sentiment understanding and object utility/affordance questions cannot be readily done using templates, so we used manual annotation to create these. Twelve volunteer annotators were trained to generate these questions, and they used a web-based annotation tool that we developed. They were shown random images from COCO and Visual Genome and could also upload images.

[Paragraph 25; Post Processing]
Post processing was performed on questions from all sources. All numbers were converted to text, e.g., 2 became two. All answers were converted to lowercase, and trailing punctuation was stripped. Duplicate questions for the same image were removed. All questions had to have answers that appeared at least twice. The dataset was split into train and test splits with 70% for train and 30% for test.

[Paragraph 26; Proposed Evaluation Metric]
One of the main goals of VQA research is to build computer vision systems capable of many tasks, instead of only having expertise at one specific task (e.g., object recognition). For this reason, some have argued that VQA is a kind of Visual Turing Test BIBREF0 . However, if simple accuracy is used for evaluating performance, then it is hard to know if a system succeeds at this goal because some question-types have far more questions than others. In VQA, skewed distributions of question-types are to be expected. If each test question is treated equally, then it is difficult to assess performance on rarer question-types and to compensate for bias. We propose multiple measures to compensate for bias and skewed distributions.

[Paragraph 27; Proposed Evaluation Metric]
To compensate for the skewed question-type distribution, we compute accuracy for each of the 12 question-types separately. However, it is also important to have a final unified accuracy metric. Our overall metrics are the arithmetic and harmonic means across all per question-type accuracies, referred to as arithmetic mean-per-type (Arithmetic MPT) accuracy and harmonic mean-per-type accuracy (Harmonic MPT). Unlike the Arithmetic MPT, Harmonic MPT measures the ability of a system to have high scores across all question-types and is skewed towards lowest performing categories.

[Paragraph 28; Proposed Evaluation Metric]
We also use normalized metrics that compensate for bias in the form of imbalance in the distribution of answers within each question-type, e.g., the most repeated answer `two' covers over 35% of all the counting-type questions. To do this, we compute the accuracy for each unique answer separately within a question-type and then average them together for the question-type. To compute overall performance, we compute the arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT scores. A large discrepancy between unnormalized and normalized scores suggests an algorithm is not generalizing to rarer answers.

[Paragraph 29; Algorithms for VQA]
While there are alternative formulations (e.g., BIBREF4 , BIBREF19 ), the majority of VQA systems formulate it as a classification problem in which the system is given an image and a question, with the answers as categories. BIBREF1 , BIBREF3 , BIBREF2 , BIBREF20 , BIBREF21 , BIBREF22 , BIBREF23 , BIBREF24 , BIBREF25 , BIBREF26 , BIBREF9 , BIBREF27 , BIBREF28 , BIBREF8 , BIBREF19 , BIBREF29 . Almost all systems use CNN features to represent the image and either a recurrent neural network (RNN) or a bag-of-words model for the question. We briefly review some of these systems, focusing on the models we compare in experiments. For a more comprehensive review, see BIBREF10 and BIBREF11 .

[Paragraph 30; Algorithms for VQA]
Two simple VQA baselines are linear or multi-layer perceptron (MLP) classifiers that take as input the question and image embeddings concatenated to each other BIBREF1 , BIBREF7 , BIBREF8 , where the image features come from the last hidden layer of a CNN. These simple approaches often work well and can be competitive with complex attentive models BIBREF7 , BIBREF8 .

[Paragraph 31; Algorithms for VQA]
Spatial attention has been heavily investigated in VQA models BIBREF2 , BIBREF20 , BIBREF28 , BIBREF30 , BIBREF27 , BIBREF24 , BIBREF21 . These systems weigh the visual features based on their relevance to the question, instead of using global features, e.g., from the last hidden layer of a CNN. For example, to answer `What color is the bear?' they aim emphasize the visual features around the bear and suppress other features.

[Paragraph 32; Algorithms for VQA]
The MCB system BIBREF2 won the CVPR-2016 VQA Workshop Challenge. In addition to using spatial attention, it implicitly computes the outer product between the image and question features to ensure that all of their elements interact. Explicitly computing the outer product would be slow and extremely high dimensional, so it is done using an efficient approximation. It uses an long short-term memory (LSTM) networks to embed the question.

[Paragraph 33; Algorithms for VQA]
The neural module network (NMN) is an especially interesting compositional approach to VQA BIBREF15 , BIBREF31 . The main idea is to compose a series of discrete modules (sub-networks) that can be executed collectively to answer a given question. To achieve this, they use a variety of modules, e.g., the find(x) module outputs a heat map for detecting $x$ . To arrange the modules, the question is first parsed into a concise expression (called an S-expression), e.g., `What is to the right of the car?' is parsed into (what car);(what right);(what (and car right)). Using these expressions, modules are composed into a sequence to answer the query.

[Paragraph 34; Algorithms for VQA]
The multi-step recurrent answering units (RAU) model for VQA is another state-of-the-art method BIBREF32 . Each inference step in RAU consists of a complete answering block that takes in an image, a question, and the output from the previous LSTM step. Each of these is part of a larger LSTM network that progressively reasons about the question.

[Paragraph 35; Experiments]
We trained multiple baseline models as well as state-of-the-art VQA methods on TDIUC. The methods we use are:

[Paragraph 36; Experiments]
For image features, ResNet-152 BIBREF33 with $448 \times 448$ images was used for all models.

[Paragraph 37; Experiments]
QUES and IMG provide information about biases in the dataset. QUES, Q+I, and MLP all use 4800-dimensional skip-thought vectors BIBREF34 to embed the question, as was done in BIBREF7 . For image features, these all use the `pool5' layer of ResNet-152 normalized to unit length. MLP is a 4-layer net with a softmax output layer. The 3 ReLU hidden layers have 6000, 4000, and 2000 units, respectively. During training, dropout (0.3) was used for the hidden layers.

[Paragraph 38; Experiments]
For MCB, MCB-A, NMN and RAU, we used publicly available code to train them on TDIUC. The experimental setup and hyperparamters were kept unchanged from the default choices in the code, except for upgrading NMN and RAU's visual representation to both use ResNet-152.

[Paragraph 39; Experiments]
Results on TDIUC for these models are given in Table 3 . Accuracy scores are given for each of the 12 question-types in Table 3 , and scores that are normalized by using mean-per-unique-answer are given in appendix Table 5 .

[Paragraph 40; Easy Question-Types for Today's Methods]
By inspecting Table 3 , we can see that some question-types are comparatively easy ( $>90$ %) under MPT: scene recognition, sport recognition, and object presence. High accuracy is also achieved on absurd, which we discuss in greater detail in Sec. "Effects of Including Absurd Questions" . Subordinate object recognition is moderately high ( $>80$ %), despite having a large number of unique answers. Accuracy on counting is low across all methods, despite a large number of training data. For the remaining question-types, more analysis is needed to pinpoint whether the weaker performance is due to lower amounts of training data, bias, or limitations of the models. We next investigate how much of the good performance is due to bias in the answer distribution, which N-MPT compensates for.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10"],
  "new": [
    {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "section": "data",
      "span": {"start": 1063, "end": 1182}
    },
    {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "section": "data",
      "span": {"start": 1183, "end": 1307}
    },
    {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "section": "data",
      "span": {"start": 1001, "end": 1100}
    },
    {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "section": "data",
      "span": {"start": 0, "end": 133}
    },
    {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "section": "results",
      "span": {"start": 401, "end": 500}
    },
    {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "section": "data",
      "span": {"start": 701, "end": 800}
    },
    {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "section": "method",
      "span": {"start": 801, "end": 900}
    },
    {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "section": "method",
      "span": {"start": 901, "end": 1000}
    },
    {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "section": "method",
      "span": {"start": 101, "end": 200}
    },
    {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "section": "method",
      "span": {"start": 201, "end": 300}
    },
    {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "section": "method",
      "span": {"start": 301, "end": 400}
    },
    {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "section": "data",
      "span": {"start": 0, "end": 133}
    },
    {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "section": "data",
      "span": {"start": 1063, "end": 1182}
    },
    {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "section": "data",
      "span": {"start": 1183, "end": 1307}
    },
    {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "section": "data",
      "span": {"start": 1001, "end": 1100}
    },
    {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "section": "results",
      "span": {"start": 401, "end": 500}
    },
    {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "section": "data",
      "span": {"start": 701, "end": 800}
    },
    {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "section": "method",
      "span": {"start": 801, "end": 900}
    },
    {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "section": "method",
      "span": {"start": 901, "end": 1000}
    },
    {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "section": "method",
      "span": {"start": 101, "end": 200}
    },
    {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "section": "method",
      "span": {"start": 201, "end": 300}
    },
    {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "section": "method",
      "span": {"start": 301, "end": 400}
    }
  ],
  "priority": [
    "c0:101:200:1",
    "c0:201:300:2",
    "c0:301:400:3",
    "c0:401:500:4",
    "c0:701:800:7",
    "c0:801:900:8",
    "c0:901:1000:9",
    "c0:1001:1100:10",
    "c1:0:133:0",
    "c1:935:1062:8",
    "c1:1063:1182:9",
    "c1:1183:1307:10",
    "new:0",
    "new:1",
    "new:2",
    "new:3",
    "new:4",
    "new:5",
    "new:6",
    "new:7",
    "new:8",
    "new:9",
    "new:10",
    "new:11",
    "new:12",
    "new:13",
    "new:14",
    "new:15",
    "new:16",
    "new:17",
    "new:18",
    "new:19"
  ]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "id": "c2:1063:1182:0",
      "quote": "numbers were converted to text, e.g., 2 became two. All answers were converted to lowercase, and trailing punctuation w",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1182,
        "start": 1063
      }
    }
  },
  {
    "entry": "new:1",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "id": "c2:1183:1307:1",
      "quote": "s stripped. Duplicate questions for the same image were removed. All questions had to have answers that appeared at least tw",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1307,
        "start": 1183
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "id": "c2:1001:1100:2",
      "quote": "t processing was performed on questions from all sources. All numbers were converted to text, e.g.,",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1100,
        "start": 1001
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "id": "c2:0:133:3",
      "quote": "[Paragraph 23; Generating Questions using Image Annotations]\nVisual Genome's annotations contain region descriptions, relationship gr",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 133,
        "start": 0
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "id": "c2:401:500:4",
      "quote": "r to those used with COCO, but additional precautions were needed due to quirks in their annotation",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 500,
        "start": 401
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "id": "c2:701:800:5",
      "quote": "o we used manual annotation to create these. Twelve volunteer annotators were trained to generate t",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 800,
        "start": 701
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "id": "c2:801:900:6",
      "quote": "ese questions, and they used a web-based annotation tool that we developed. They were shown random ",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 900,
        "start": 801
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "id": "c2:901:1000:7",
      "quote": "mages from COCO and Visual Genome and could also upload images.\n\n[Paragraph 25; Post Processing]\nPo",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 1000,
        "start": 901
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "id": "c2:101:200:8",
      "quote": "on descriptions, relationship graphs, and object boundaries. However, the annotations can be both n",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 200,
        "start": 101
      }
    }
  },
  {
    "entry": "new:9",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "id": "c2:201:300:9",
      "quote": "n-exhaustive and duplicated, which makes using them to automatically make QA pairs difficult. We on",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 300,
        "start": 201
      }
    }
  },
  {
    "entry": "new:10",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "id": "c2:301:400:10",
      "quote": "y use Visual Genome to make color and positional reasoning questions. The methods we used are simil",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 400,
        "start": 301
      }
    }
  },
  {
    "entry": "new:11",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "id": "c2:0:133:11",
      "quote": "[Paragraph 23; Generating Questions using Image Annotations]\nVisual Genome's annotations contain region descriptions, relationship gr",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 133,
        "start": 0
      }
    }
  },
  {
    "entry": "new:12",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "id": "c2:1063:1182:12",
      "quote": "numbers were converted to text, e.g., 2 became two. All answers were converted to lowercase, and trailing punctuation w",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1182,
        "start": 1063
      }
    }
  },
  {
    "entry": "new:13",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "id": "c2:1183:1307:13",
      "quote": "s stripped. Duplicate questions for the same image were removed. All questions had to have answers that appeared at least tw",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1307,
        "start": 1183
      }
    }
  },
  {
    "entry": "new:14",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "id": "c2:1001:1100:14",
      "quote": "t processing was performed on questions from all sources. All numbers were converted to text, e.g.,",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 1100,
        "start": 1001
      }
    }
  },
  {
    "entry": "new:15",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "id": "c2:401:500:15",
      "quote": "r to those used with COCO, but additional precautions were needed due to quirks in their annotation",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 500,
        "start": 401
      }
    }
  },
  {
    "entry": "new:16",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "id": "c2:701:800:16",
      "quote": "o we used manual annotation to create these. Twelve volunteer annotators were trained to generate t",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 800,
        "start": 701
      }
    }
  },
  {
    "entry": "new:17",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "id": "c2:801:900:17",
      "quote": "ese questions, and they used a web-based annotation tool that we developed. They were shown random ",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 900,
        "start": 801
      }
    }
  },
  {
    "entry": "new:18",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "id": "c2:901:1000:18",
      "quote": "mages from COCO and Visual Genome and could also upload images.\n\n[Paragraph 25; Post Processing]\nPo",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 1000,
        "start": 901
      }
    }
  },
  {
    "entry": "new:19",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "id": "c2:101:200:19",
      "quote": "on descriptions, relationship graphs, and object boundaries. However, the annotations can be both n",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 200,
        "start": 101
      }
    }
  },
  {
    "entry": "new:21",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "id": "c2:301:400:21",
      "quote": "y use Visual Genome to make color and positional reasoning questions. The methods we used are simil",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 400,
        "start": 301
      }
    }
  },
  {
    "entry": "new:20",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "id": "c2:201:300:20",
      "quote": "n-exhaustive and duplicated, which makes using them to automatically make QA pairs difficult. We on",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 300,
        "start": 201
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10"],
  "new": [
    {
      "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
      "section": "data",
      "span": {"start": 0, "end": 106}
    },
    {
      "claim": "The paper mentions that manual annotation was used to create sentiment understanding and object utility/affordance questions, involving twelve volunteer annotators.",
      "section": "data",
      "span": {"start": 107, "end": 186}
    },
    {
      "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
      "section": "data",
      "span": {"start": 187, "end": 283}
    },
    {
      "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
      "section": "method",
      "span": {"start": 284, "end": 383}
    },
    {
      "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
      "section": "method",
      "span": {"start": 384, "end": 482}
    },
    {
      "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
      "section": "method",
      "span": {"start": 483, "end": 590}
    },
    {
      "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
      "section": "results",
      "span": {"start": 591, "end": 688}
    },
    {
      "claim": "The paper reports that scene recognition, sport recognition, and object presence are comparatively easy question-types with accuracy exceeding 90%.",
      "section": "results",
      "span": {"start": 689, "end": 782}
    },
    {
      "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
      "section": "results",
      "span": {"start": 783, "end": 864}
    }
  ],
  "priority": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper mentions that manual annotation was used to create sentiment understanding and object utility/affordance questions, involving twelve volunteer annotators.",
      "section": "data",
      "span": {
        "end": 186,
        "start": 107
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper reports that scene recognition, sport recognition, and object presence are comparatively easy question-types with accuracy exceeding 90%.",
      "section": "results",
      "span": {
        "end": 782,
        "start": 689
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
      "id": "c2:0:106:0",
      "quote": "[Paragraph 23; Generating Questions using Image Annotations]\nVisual Genome's annotations contain region de",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 106,
        "start": 0
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
      "id": "c2:187:283:2",
      "quote": "can be both non-exhaustive and duplicated, which makes using them to automatically make QA pairs",
      "section": "data",
      "span": {
        "chunk_index": 2,
        "end": 283,
        "start": 187
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
      "id": "c2:284:383:3",
      "quote": "difficult. We only use Visual Genome to make color and positional reasoning questions. The methods ",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 383,
        "start": 284
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
      "id": "c2:384:482:4",
      "quote": "e used are similar to those used with COCO, but additional precautions were needed due to quirks i",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 482,
        "start": 384
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
      "id": "c2:483:590:5",
      "quote": " their annotations. Additional details are provided in the Appendix.\n\n[Paragraph 24; Manual Annotation]\nCre",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 590,
        "start": 483
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
      "id": "c2:591:688:6",
      "quote": "ting sentiment understanding and object utility/affordance questions cannot be readily done using",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 688,
        "start": 591
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
      "id": "c2:783:864:8",
      "quote": "ned to generate these questions, and they used a web-based annotation tool that w",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 864,
        "start": 783
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 662 stored tokens, 3321 combined tokens

```text
[Task]
- The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.
- The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.
- The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.
- The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.
[Data]
- The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.
- The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.
- For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.
- The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.
- The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.
- The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.
- The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.
[Method]
- The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.
- The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.
- The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.
- The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.
- The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.
- The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).
[Results]
- The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.
- The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.
```

JSON target, 644 stored tokens, 3332 combined tokens

```json
{"task":["The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.","The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.","The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.","The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories."],"data":["The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.","The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.","For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.","The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.","The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.","The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.","The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice."],"method":["The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.","The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.","The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.","The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.","The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.","The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU)."],"results":["The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.","The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data."]}
```

### 1703.09684, chunk 4

Previous accepted facts

```json
[
  {
    "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
    "id": "c0:101:200:1",
    "quote": "QA), an algorithm must answer text-based questions about images. While multiple datasets for VQA ha",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 200,
      "start": 101
    }
  },
  {
    "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
    "id": "c0:201:300:2",
    "quote": "e been created since late 2014, they all have flaws in both their content and the way algorithms ar",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 300,
      "start": 201
    }
  },
  {
    "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
    "id": "c0:301:400:3",
    "quote": " evaluated on them. As a result, evaluation scores are inflated and predominantly determined by ans",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 400,
      "start": 301
    }
  },
  {
    "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
    "id": "c0:401:500:4",
    "quote": "ering easier questions, making it difficult to compare different methods. In this paper, we analyze",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 500,
      "start": 401
    }
  },
  {
    "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
    "id": "c0:701:800:7",
    "quote": "a VQA system to reason about image content. We propose new evaluation schemes that compensate for o",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 800,
      "start": 701
    }
  },
  {
    "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
    "id": "c0:801:900:8",
    "quote": "er-represented question-types and make it easier to study the strengths and weaknesses of algorithm",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 900,
      "start": 801
    }
  },
  {
    "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
    "id": "c0:901:1000:9",
    "quote": ". We analyze the performance of both baseline and state-of-the-art VQA models, including multi-moda",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1000,
      "start": 901
    }
  },
  {
    "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
    "id": "c0:1001:1100:10",
    "quote": " compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experim",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1100,
      "start": 1001
    }
  },
  {
    "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
    "id": "c1:0:133:0",
    "quote": "[Paragraph 9; Synthetic Datasets that Fight Bias]\nOne of the goals of this paper is to determine what kinds of questions an algorithm",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 133,
      "start": 0
    }
  },
  {
    "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
    "id": "c1:935:1062:8",
    "quote": "etric objects. In addition to shape and color, it adds material property to the objects. CLEVR has five types of questions: att",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1062,
      "start": 935
    }
  },
  {
    "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
    "id": "c1:1063:1182:9",
    "quote": "ibute query, attribute comparison, integer comparison, counting, and existence.\n\n[Paragraph 10; Synthetic Datasets that",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1182,
      "start": 1063
    }
  },
  {
    "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
    "id": "c1:1183:1307:10",
    "quote": "Fight Bias]\nBoth SHAPES and CLEVR were specifically tailored for compositional language approaches BIBREF15 and downplay the",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1307,
      "start": 1183
    }
  },
  {
    "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
    "id": "c2:0:106:0",
    "quote": "[Paragraph 23; Generating Questions using Image Annotations]\nVisual Genome's annotations contain region de",
    "section": "data",
    "span": {
      "chunk_index": 2,
      "end": 106,
      "start": 0
    }
  },
  {
    "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
    "id": "c2:187:283:2",
    "quote": "can be both non-exhaustive and duplicated, which makes using them to automatically make QA pairs",
    "section": "data",
    "span": {
      "chunk_index": 2,
      "end": 283,
      "start": 187
    }
  },
  {
    "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
    "id": "c2:284:383:3",
    "quote": "difficult. We only use Visual Genome to make color and positional reasoning questions. The methods ",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 383,
      "start": 284
    }
  },
  {
    "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
    "id": "c2:384:482:4",
    "quote": "e used are similar to those used with COCO, but additional precautions were needed due to quirks i",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 482,
      "start": 384
    }
  },
  {
    "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
    "id": "c2:483:590:5",
    "quote": " their annotations. Additional details are provided in the Appendix.\n\n[Paragraph 24; Manual Annotation]\nCre",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 590,
      "start": 483
    }
  },
  {
    "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
    "id": "c2:591:688:6",
    "quote": "ting sentiment understanding and object utility/affordance questions cannot be readily done using",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 688,
      "start": 591
    }
  },
  {
    "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
    "id": "c2:783:864:8",
    "quote": "ned to generate these questions, and they used a web-based annotation tool that w",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 864,
      "start": 783
    }
  }
]
```

Exact current chunk

```text
[Paragraph 41; Effects of the Proposed Accuracy Metrics]
One of our major aims was to compensate for the fact that algorithms can achieve high scores by simply learning to answer more populated and easier question-types. For existing datasets, earlier work has shown that simple baseline methods routinely exceed more complex methods using simple accuracy BIBREF7 , BIBREF8 , BIBREF19 . On TDIUC, MLP surpasses MCB and NMN in terms of simple accuracy, but a closer inspection reveals that MLP's score is highly determined by performance on categories with a large number of examples, such as `absurd' and `object presence.' Using MPT, we find that both NMN and MCB outperform MLP. Inspecting normalized scores for each question-type (Appendix Table 5 ) shows an even more pronounced differences, which is also reflected in arithmetic N-MPT score presented in Table 3 . This indicates that MLP is prone to overfitting. Similar observations can be made for MCB-A compared to RAU, where RAU outperforms MCB-A using simple accuracy, but scores lower on all the metrics designed to compensate for the skewed answer distribution and bias.

[Paragraph 42; Effects of the Proposed Accuracy Metrics]
Comparing the unnormalized and normalized metrics can help us determine the generalization capacity of the VQA algorithms for a given question-type. A large difference in these scores suggests that an algorithm is relying on the skewed answer distribution to obtain high scores. We found that for MCB-A, the accuracy on subordinate object recognition drops from 85.54% with unnormalized to 23.22% with normalized, and for scene recognition it drops from 93.06% (unnormalized) to 38.53% (normalized). Both these categories have a heavily skewed answer distribution; the top-25 answers in subordinate object recognition and the top-5 answers in scene recognition cover over 80% of all questions in their respective question-types. This shows that question-types that appear to be easy may simply be due to the algorithms learning the answer statistics. A truly easy question-type will have similar performance for both unnormalized and normalized metrics. For example, sport recognition shows only 17.39% drop compared to a 30.21% drop for counting, despite counting having same number of unique answers and far more training data. By comparing relative drop in performance between normalized and unnormalized metric, we can also compare the generalization capability of the algorithms, e.g., for subordinate object recognition, RAU has higher unnormalized score (86.11%) compared to MCB-A (85.54%). However, for normalized scores, MCB-A has significantly higher performance (23.22%) than RAU (21.67%). This shows RAU may be more dependent on the answer distribution. Similar observations can be made for MLP compared to MCB.

[Paragraph 43; Can Algorithms Predict Rare Answers?]
In the previous section, we saw that the VQA models struggle to correctly predict rarer answers. Are the less repeated questions actually harder to answer, or are the algorithms simply biased toward more frequent answers? To study this, we created a subset of TDIUC that only consisted of questions that have answers repeated less than 1000 times. We call this dataset TDIUC-Tail, which has 46,590 train and 22,065 test questions. Then, we trained MCB on: 1) the full TDIUC dataset; and 2) TDIUC-Tail. Both versions were evaluated on the validation split of TDIUC-Tail.

[Paragraph 44; Can Algorithms Predict Rare Answers?]
We found that MCB trained only on TDIUC-Tail outperformed MCB trained on all of TDIUC across all question-types (details are in appendix Table 6 and 7 ). This shows that MCB is capable of learning to correctly predict rarer answers, but it is simply biased towards predicting more common answers to maximize overall accuracy. Using normalized accuracy disincentivizes the VQA algorithms' reliance on the answer statistics, and for deploying a VQA system it may be useful to optimize directly for N-MPT.

[Paragraph 45; Effects of Including Absurd Questions]
Absurd questions force a VQA system to look at the image to answer the question. In TDIUC, these questions are sampled from the rest of the dataset, and they have a high prior probability of being answered `Does not apply.' This is corroborated by the QUES model, which achieves a high accuracy on absurd; however, for the same questions when they are genuine for an image, it only achieves 6.77% accuracy on these questions. Good absurd performance is achieved by sacrificing performance on other categories. A robust VQA system should be able to detect absurd questions without then failing on others. By examining the accuracy on real questions that are identical to absurd questions, we can quantify an algorithm's ability to differentiate the absurd questions from the real ones. We found that simpler models had much lower accuracy on these questions, (QUES: 6.77%, Q+I: 34%), compared to more complex models (MCB: 62.44%, MCB-A: 68.83%).

[Paragraph 46; Effects of Including Absurd Questions]
To further study this, we we trained two VQA systems, Q+I and MCB, both with and without absurd. The results are presented in Table 3 . For Q+I trained without absurd questions, accuracies for other categories increase considerably compared to Q+I trained with full TDIUC, especially for question-types that are used to sample absurd questions, e.g., activity recognition (24% when trained with absurd and 48% without). Arithmetic MPT accuracy for the Q+I model that is trained without absurd (57.03%) is also substantially greater than MPT for the model trained with absurd (51.45% for all categories except absurd). This suggests that Q+I is not properly discriminating between absurd and real questions and is biased towards mis-identifying genuine questions as being absurd. In contrast, MCB, a more capable model, produces worse results for absurd, but the version trained without absurd shows much smaller differences than Q+I, which shows that MCB is more capable of identifying absurd questions.

[Paragraph 47; Effects of Balancing Object Presence]
In Sec. "Can Algorithms Predict Rare Answers?" , we saw that a skewed answer distribution can impact generalization. This effect is strong even for simple questions and affects even the most sophisticated algorithms. Consider MCB-A when it is trained on both COCO-VQA and Visual Genome, i.e., the winner of the CVPR-2016 VQA Workshop Challenge. When it is evaluated on object presence questions from TDIUC, which contains 50% `yes' and 50% `no' questions, it correctly predicts `yes' answers with 86.3% accuracy, but only 11.2% for questions with `no' as an answer. However, after training it on TDIUC, MCB-A is able to achieve 95.02% for `yes' and 92.26% for `no.' MCB-A performed poorly by learning the biases in the COCO-VQA dataset, but it is capable of performing well when the dataset is unbiased. Similar observations about balancing yes/no questions were made in BIBREF14 . Datasets could balance simple categories like object presence, but extending the same idea to all other categories is a challenging task and undermines the natural statistics of the real-world. Adopting mean-per-class and normalized accuracy metrics can help compensate for this problem.

[Paragraph 48; Advantages of Attentive Models]
By breaking questions into types, we can assess which types benefit the most from attention. We do this by comparing the MCB model with and without attention, i.e., MCB and MCB-A. As seen in Table 3 , attention helped improve results on several question categories. The most pronounced increases are for color recognition, attribute recognition, absurd, and counting. All of these question-types require the algorithm to detect specified object(s) (or lack thereof) to be answered correctly. MCB-A computes attention using local features from different spatial locations, instead of global image features. This aids in localizing individual objects. The attention mechanism learns the relative importance of these features. RAU also utilizes spatial attention and shows similar increments.

[Paragraph 49; Compositional and Modular Approaches]
NMN, and, to a lesser extent, RAU propose compositional approaches for VQA. For COCO-VQA, NMN has performed worse than some MLP models BIBREF7 using simple accuracy. We hoped that it would achieve better performance than other models for questions that require logically analyzing an image in a step-by-step manner, e.g., positional reasoning. However, while NMN did perform better than MLP using MPT and N-MPT metric, we did not see any substantial benefits in specific question-types. This may be because NMN is limited by the quality of the `S-expression' parser, which produces incorrect or misleading parses in many cases. For example, `What color is the jacket of the man on the far left?' is parsed as (color jacket);(color leave);(color (and jacket leave)). This expression not only fails to parse `the man', which is a crucial element needed to correctly answer the question, but also wrongly interprets `left' as past tense of leave.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8"],
  "new": [
    {"claim": "The paper finds that simple models (e.g., MLP) can surpass complex models (MCB) by focusing on answering large, easy question categories.", "section": "results", "span": {"start": 401, "end": 500}},
    {"claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.", "section": "data", "span": {"start": 701, "end": 800}},
    {"claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.", "section": "method", "span": {"start": 284, "end": 383}},
    {"claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.", "section": "method", "span": {"start": 384, "end": 482}},
    {"claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.", "section": "results", "span": {"start": 783, "end": 864}},
    {"claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.", "section": "data", "span": {"start": 0, "end": 106}},
    {"claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.", "section": "data", "span": {"start": 187, "end": 283}},
    {"claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).", "section": "method", "span": {"start": 483, "end": 590}},
    {"claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.", "section": "results", "span": {"start": 591, "end": 688}},
    {"claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.", "section": "results", "span": {"start": 401, "end": 500}},
    {"claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.", "section": "data", "span": {"start": 0, "end": 133}},
    {"claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.", "section": "data", "span": {"start": 1063, "end": 1182}},
    {"claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.", "section": "data", "span": {"start": 1183, "end": 1307}},
    {"claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.", "section": "data", "span": {"start": 1001, "end": 1100}},
    {"claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.", "section": "data", "span": {"start": 935, "end": 1062}},
    {"claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.", "section": "method", "span": {"start": 901, "end": 1000}},
    {"claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.", "section": "method", "span": {"start": 801, "end": 900}},
    {"claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.", "section": "method", "span": {"start": 101, "end": 200}},
    {"claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.", "section": "data", "span": {"start": 201, "end": 300}},
    {"claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.", "section": "results", "span": {"start": 301, "end": 400}}
  ],
  "priority": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11", "new:12", "new:13", "new:14", "new:15", "new:16", "new:17", "new:18", "new:19"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "id": "c3:701:800:1",
      "quote": "d scores for each question-type (Appendix Table 5 ) shows an even more pronounced differences, whic",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 800,
        "start": 701
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
      "id": "c3:284:383:2",
      "quote": "ine methods routinely exceed more complex methods using simple accuracy BIBREF7 , BIBREF8 , BIBREF1",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 383,
        "start": 284
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
      "id": "c3:384:482:3",
      "quote": " . On TDIUC, MLP surpasses MCB and NMN in terms of simple accuracy, but a closer inspection reveal",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 482,
        "start": 384
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
      "id": "c3:783:864:4",
      "quote": "differences, which is also reflected in arithmetic N-MPT score presented in Table",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 864,
        "start": 783
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
      "id": "c3:0:106:5",
      "quote": "[Paragraph 41; Effects of the Proposed Accuracy Metrics]\nOne of our major aims was to compensate for the f",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 106,
        "start": 0
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
      "id": "c3:187:283:6",
      "quote": "ulated and easier question-types. For existing datasets, earlier work has shown that simple base",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 283,
        "start": 187
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
      "id": "c3:483:590:7",
      "quote": " that MLP's score is highly determined by performance on categories with a large number of examples, such a",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 590,
        "start": 483
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
      "id": "c3:591:688:8",
      "quote": " `absurd' and `object presence.' Using MPT, we find that both NMN and MCB outperform MLP. Inspect",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 688,
        "start": 591
      }
    }
  },
  {
    "entry": "new:9",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "id": "c3:401:500:9",
      "quote": "surpasses MCB and NMN in terms of simple accuracy, but a closer inspection reveals that MLP's score",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 500,
        "start": 401
      }
    }
  },
  {
    "entry": "new:10",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "id": "c3:0:133:10",
      "quote": "[Paragraph 41; Effects of the Proposed Accuracy Metrics]\nOne of our major aims was to compensate for the fact that algorithms can ach",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 133,
        "start": 0
      }
    }
  },
  {
    "entry": "new:11",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "id": "c3:1063:1182:11",
      "quote": "s designed to compensate for the skewed answer distribution and bias.\n\n[Paragraph 42; Effects of the Proposed Accuracy ",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 1182,
        "start": 1063
      }
    }
  },
  {
    "entry": "new:12",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "id": "c3:1183:1307:12",
      "quote": "etrics]\nComparing the unnormalized and normalized metrics can help us determine the generalization capacity of the VQA algor",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 1307,
        "start": 1183
      }
    }
  },
  {
    "entry": "new:13",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "id": "c3:1001:1100:13",
      "quote": "CB-A using simple accuracy, but scores lower on all the metrics designed to compensate for the skew",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 1100,
        "start": 1001
      }
    }
  },
  {
    "entry": "new:14",
    "reason": "duplicate_claim",
    "value": {
      "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
      "id": "c3:935:1062:14",
      "quote": "ons can be made for MCB-A compared to RAU, where RAU outperforms MCB-A using simple accuracy, but scores lower on all the metri",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 1062,
        "start": 935
      }
    }
  },
  {
    "entry": "new:15",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "id": "c3:901:1000:15",
      "quote": " to overfitting. Similar observations can be made for MCB-A compared to RAU, where RAU outperforms ",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 1000,
        "start": 901
      }
    }
  },
  {
    "entry": "new:16",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "id": "c3:801:900:16",
      "quote": " is also reflected in arithmetic N-MPT score presented in Table 3 . This indicates that MLP is pron",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 900,
        "start": 801
      }
    }
  },
  {
    "entry": "new:17",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "id": "c3:101:200:17",
      "quote": "the fact that algorithms can achieve high scores by simply learning to answer more populated and ea",
      "section": "method",
      "span": {
        "chunk_index": 3,
        "end": 200,
        "start": 101
      }
    }
  },
  {
    "entry": "new:18",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "id": "c3:201:300:18",
      "quote": "ier question-types. For existing datasets, earlier work has shown that simple baseline methods rout",
      "section": "data",
      "span": {
        "chunk_index": 3,
        "end": 300,
        "start": 201
      }
    }
  },
  {
    "entry": "new:19",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "id": "c3:301:400:19",
      "quote": "nely exceed more complex methods using simple accuracy BIBREF7 , BIBREF8 , BIBREF19 . On TDIUC, MLP",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 400,
        "start": 301
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8"],
  "new": [
    {
      "claim": "The paper finds that simple models (e.g., MLP) can surpass complex models (MCB) by focusing on answering large, easy question categories.",
      "section": "results",
      "span": {"start": 401, "end": 500}
    },
    {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "section": "data",
      "span": {"start": 701, "end": 800}
    },
    {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "section": "method",
      "span": {"start": 801, "end": 900}
    },
    {
      "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
      "section": "method",
      "span": {"start": 284, "end": 383}
    },
    {
      "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
      "section": "method",
      "span": {"start": 384, "end": 482}
    },
    {
      "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
      "section": "data",
      "span": {"start": 483, "end": 590}
    },
    {
      "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
      "section": "results",
      "span": {"start": 591, "end": 688}
    },
    {
      "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
      "section": "results",
      "span": {"start": 783, "end": 864}
    },
    {
      "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
      "section": "data",
      "span": {"start": 0, "end": 106}
    },
    {
      "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
      "section": "method",
      "span": {"start": 187, "end": 283}
    },
    {
      "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
      "section": "data",
      "span": {"start": 0, "end": 133}
    },
    {
      "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
      "section": "data",
      "span": {"start": 1063, "end": 1182}
    },
    {
      "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
      "section": "data",
      "span": {"start": 1183, "end": 1307}
    },
    {
      "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
      "section": "data",
      "span": {"start": 1001, "end": 1100}
    },
    {
      "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
      "section": "method",
      "span": {"start": 901, "end": 1000}
    },
    {
      "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
      "section": "data",
      "span": {"start": 201, "end": 300}
    },
    {
      "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
      "section": "method",
      "span": {"start": 101, "end": 200}
    },
    {
      "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
      "section": "results",
      "span": {"start": 301, "end": 400}
    },
    {
      "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
      "section": "results",
      "span": {"start": 401, "end": 500}
    },
    {
      "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
      "section": "data",
      "span": {"start": 701, "end": 800}
    },
    {
      "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
      "section": "method",
      "span": {"start": 801, "end": 900}
    },
    {
      "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
      "section": "method",
      "span": {"start": 284, "end": 383}
    },
    {
      "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
      "section": "method",
      "span": {"start": 384, "end": 482}
    },
    {
      "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
      "section": "data",
      "span": {"start": 483, "end": 590}
    },
    {
      "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
      "section": "results",
      "span": {"start": 591, "end": 688}
    },
    {
      "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
     
```

Rejected entries and reasons

```json
[
  {
    "entry": "response",
    "reason": "malformed_json"
  }
]
```

New accepted facts

```json
[]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `True`. Empty target `False`.

PROSE target, 662 stored tokens, 3584 combined tokens

```text
[Task]
- The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.
- The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.
- The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.
- The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.
[Data]
- The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.
- The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.
- For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.
- The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.
- The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.
- The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.
- The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.
[Method]
- The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.
- The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.
- The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.
- The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.
- The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.
- The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).
[Results]
- The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.
- The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.
```

JSON target, 644 stored tokens, 3588 combined tokens

```json
{"task":["The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.","The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.","The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.","The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories."],"data":["The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.","The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.","For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.","The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.","The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.","The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.","The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice."],"method":["The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.","The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.","The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.","The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.","The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.","The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU)."],"results":["The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.","The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data."]}
```

### 1703.09684, chunk 5

Previous accepted facts

```json
[
  {
    "claim": "The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.",
    "id": "c0:101:200:1",
    "quote": "QA), an algorithm must answer text-based questions about images. While multiple datasets for VQA ha",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 200,
      "start": 101
    }
  },
  {
    "claim": "The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.",
    "id": "c0:201:300:2",
    "quote": "e been created since late 2014, they all have flaws in both their content and the way algorithms ar",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 300,
      "start": 201
    }
  },
  {
    "claim": "The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.",
    "id": "c0:301:400:3",
    "quote": " evaluated on them. As a result, evaluation scores are inflated and predominantly determined by ans",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 400,
      "start": 301
    }
  },
  {
    "claim": "The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.",
    "id": "c0:401:500:4",
    "quote": "ering easier questions, making it difficult to compare different methods. In this paper, we analyze",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 500,
      "start": 401
    }
  },
  {
    "claim": "The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.",
    "id": "c0:701:800:7",
    "quote": "a VQA system to reason about image content. We propose new evaluation schemes that compensate for o",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 800,
      "start": 701
    }
  },
  {
    "claim": "The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.",
    "id": "c0:801:900:8",
    "quote": "er-represented question-types and make it easier to study the strengths and weaknesses of algorithm",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 900,
      "start": 801
    }
  },
  {
    "claim": "The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.",
    "id": "c0:901:1000:9",
    "quote": ". We analyze the performance of both baseline and state-of-the-art VQA models, including multi-moda",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1000,
      "start": 901
    }
  },
  {
    "claim": "The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.",
    "id": "c0:1001:1100:10",
    "quote": " compact bilinear pooling (MCB), neural module networks, and recurrent answering units. Our experim",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1100,
      "start": 1001
    }
  },
  {
    "claim": "The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.",
    "id": "c1:0:133:0",
    "quote": "[Paragraph 9; Synthetic Datasets that Fight Bias]\nOne of the goals of this paper is to determine what kinds of questions an algorithm",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 133,
      "start": 0
    }
  },
  {
    "claim": "For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.",
    "id": "c1:935:1062:8",
    "quote": "etric objects. In addition to shape and color, it adds material property to the objects. CLEVR has five types of questions: att",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1062,
      "start": 935
    }
  },
  {
    "claim": "The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.",
    "id": "c1:1063:1182:9",
    "quote": "ibute query, attribute comparison, integer comparison, counting, and existence.\n\n[Paragraph 10; Synthetic Datasets that",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1182,
      "start": 1063
    }
  },
  {
    "claim": "The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.",
    "id": "c1:1183:1307:10",
    "quote": "Fight Bias]\nBoth SHAPES and CLEVR were specifically tailored for compositional language approaches BIBREF15 and downplay the",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1307,
      "start": 1183
    }
  },
  {
    "claim": "The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.",
    "id": "c2:0:106:0",
    "quote": "[Paragraph 23; Generating Questions using Image Annotations]\nVisual Genome's annotations contain region de",
    "section": "data",
    "span": {
      "chunk_index": 2,
      "end": 106,
      "start": 0
    }
  },
  {
    "claim": "The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.",
    "id": "c2:187:283:2",
    "quote": "can be both non-exhaustive and duplicated, which makes using them to automatically make QA pairs",
    "section": "data",
    "span": {
      "chunk_index": 2,
      "end": 283,
      "start": 187
    }
  },
  {
    "claim": "The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.",
    "id": "c2:284:383:3",
    "quote": "difficult. We only use Visual Genome to make color and positional reasoning questions. The methods ",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 383,
      "start": 284
    }
  },
  {
    "claim": "The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.",
    "id": "c2:384:482:4",
    "quote": "e used are similar to those used with COCO, but additional precautions were needed due to quirks i",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 482,
      "start": 384
    }
  },
  {
    "claim": "The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).",
    "id": "c2:483:590:5",
    "quote": " their annotations. Additional details are provided in the Appendix.\n\n[Paragraph 24; Manual Annotation]\nCre",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 590,
      "start": 483
    }
  },
  {
    "claim": "The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.",
    "id": "c2:591:688:6",
    "quote": "ting sentiment understanding and object utility/affordance questions cannot be readily done using",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 688,
      "start": 591
    }
  },
  {
    "claim": "The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.",
    "id": "c2:783:864:8",
    "quote": "ned to generate these questions, and they used a web-based annotation tool that w",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 864,
      "start": 783
    }
  }
]
```

Exact current chunk

```text
[Paragraph 50; Compositional and Modular Approaches]
RAU performs inference over multiple hops, and because each hop contains a complete VQA system, it can learn to solve different tasks in each step. Since it is trained end-to-end, it does not need to rely on rigid question parses. It showed very good performance in detecting absurd questions and also performed well on other categories.

[Paragraph 51; Conclusion]
We introduced TDIUC, a VQA dataset that consists of 12 explicitly defined question-types, including absurd questions, and we used it to perform a rigorous analysis of recent VQA algorithms. We proposed new evaluation metrics to compensate for biases in VQA datasets. Results show that the absurd questions and the new evaluation metrics enable a deeper understanding of VQA algorithm behavior.

[Paragraph 52; Additional Details About TDIUC]
In this section, we will provide additional details about the TDIUC dataset creation and additional statistics that were omitted from the main paper due to inadequate space.

[Paragraph 53; Questions using Visual Genome Annotations]
As mentioned in the main text, Visual Genome's annotations are both non-exhaustive and duplicated. This makes using them to automatically make question-answer (QA) pairs difficult. Due to these issues, we only used them to make two types of questions: Color Attributes and Positional Reasoning. Moreover, a number of restrictions needed to be placed, which are outlined below.

[Paragraph 54; Questions using Visual Genome Annotations]
For making Color Attribute questions, we make use of the attributes metadata in the Visual Genome annotations to populate the template `What color is the <object>?' However, Visual Genome metadata can contain several color attributes for the same object as well as different names for the same object. Since the annotators type the name of the object manually rather than choosing from a predetermined set of objects, the same object can be referred by different names, e.g., `xbox controller,' `game controller,' `joystick,' and `controller' can all refer to same object in an image. The object name is sometimes also accompanied by its color, e.g., `white horse' instead of `horse' which makes asking the Color Attribute question `What color is the white horse?' pointless. One potential solution is to use the wordnet `synset' which accompanies every object annotation in the Visual Genome annotations. Synsets are used to group different variations of the common objects names under a single noun from wordnet. However, we found that the synset matching was erroneous in numerous instances, where the object category was misrepresented by the given synset. For example, A `controller' is matched with synset `accountant' even when the `controller' is referring to a game controller. Similarly, a `cd' is matched with synset of `cadmium.' To avoid these problems we made a set of stringent requirements before making questions:

[Paragraph 55; Questions using Visual Genome Annotations]
The chosen object should only have a single attribute that belongs to a set of commonly used colors.

[Paragraph 56; Questions using Visual Genome Annotations]
The chosen object name or synset must be one of the 91 common objects in the MS-COCO annotations.

[Paragraph 57; Questions using Visual Genome Annotations]
There must be only one instance of the chosen object.

[Paragraph 58; Questions using Visual Genome Annotations]
Using these criteria, we found that we could safely ask the question of the form `What color is the <object>?'.

[Paragraph 59; Questions using Visual Genome Annotations]
Similarly, for making Positional Reasoning questions, we used the relationships metadata in the Visual Genome annotations. The relationships metadata connects two objects by a relationship phrase. Many of these relationships describe the positions of the two objects, e.g., A is `on right' of B, where `on right' is one of the example relationship clause from Visual Genome, with the object A as the subject and the object B as the object. This can be used to generate Positional Reasoning questions. Again, we take several measures to avoid ambiguity. First, we only use objects that appear once in the image because `What is to the left of A' can be ambiguous if there are two instances of the object A. However, since visual genome annotations are non-exhaustive, there may still (rarely) be more than one instance of object A that was not annotated. To disambiguate such cases, we use the attributes metadata to further specify the object wherever possible, e.g., instead of asking `What is to the right of the bus?', we ask `What is to the right of the green bus?'

[Paragraph 60; Questions using Visual Genome Annotations]
Due to a these stringent criteria, we could only create a small number of questions using Visual Genome annotations compared to other sources. The number of questions produced via each source is shown in Table 4 .

[Paragraph 61; Answer Distribution]
Figure 3 shows the answer distribution for the different question-types. We can see that some categories, such as counting, scene recognition and sentiment understanding, have a very large share of questions represented by only a few top answers. In such cases, the performance of a VQA algorithm can be inflated unless the evaluation metric compensates for this bias. In other cases, such as positional reasoning and object utility and affordances, the answers are much more varied, with top-50 answers covering less than 60% of all answers.

[Paragraph 62; Answer Distribution]
We have completely balanced answer distribution for object presence questions, where exactly 50% of questions being answered `yes' and the remaining 50% of the questions are answered `no'. For other categories, we have tried to design our question generation algorithms so that a single answer does not have a significant majority within a question type. For example, while scene understanding has top-4 answers covering over 85% of all the questions, there are roughly as many `no' questions (most common answer) as there are `yes' questions (second most-common answer). Similar distributions can be seen for counting, where `two' (most-common answer) is repeated almost as many times as `one' (second most-common answer). By having at least the top-2 answers split almost equally, we remove the incentive for an algorithm to perform well using simple mode guessing, even when using the simple accuracy metric.

[Paragraph 63; Train and Test Split]
In the paper, we mentioned that we split the entire collection into 70% train and 30% test/validation. To do this, we not only need to have a roughly equal distribution of question types and answers, but also need to make sure that the multiple questions for same image do not end up in two different splits, i.e., the same image cannot occur in both the train and the test partitions. So, we took following measures to split the questions into train-test splits. First, we split all the images into three separate clusters.

[Paragraph 64; Train and Test Split]
Manually uploaded images, which includes all the images manually uploaded by our volunteer annotators.

[Paragraph 65; Train and Test Split]
Images from the COCO dataset, including all the images for questions generated from COCO annotations and those imported from COCO-VQA dataset. In addition, a large number of Visual Genome questions also refer to COCO images. So, some questions that are generated and imported from Visual Genome are also included in this cluster.

[Paragraph 66; Train and Test Split]
Images exclusively in the Visual Genome dataset, which includes images for a part of the questions imported from Visual Genome and those generated using that dataset.

[Paragraph 67; Train and Test Split]
We follow simple rules to split each of these clusters of images into either belonging to the train or test splits.

[Paragraph 68; Train and Test Split]
All the questions belonging to images coming from the `train2014' split of COCO images are assigned to the train split and all the questions belonging to images from the `val2014' split are assigned to test split.

[Paragraph 69; Train and Test Split]
For manual and Visual Genome images, we randomly split 70% of images to train and rest to test.

[Paragraph 70; Additional Experimental Results]
In this section, we present additional experimental results that were omitted from the main paper due to inadequate space. First, the detailed normalized scores for each of the question-types is presented in Table 3 . To compute these scores, the accuracy for each unique answer is calculated separately within a question-type and averaged. Second, we present the results from the experiment in section "Can Algorithms Predict Rare Answers?" in table 6 (Unnormalized) and table 7 (Normalized). The results are evaluated on TDIUC-Tail, which is a subset of TDIUC that only consists of questions that have answers repeated less than 1000 times (uncommon answers). Note that the TDIUC-Tail excludes the absurd and the object presence question-types, as they do not contain any questions with uncommon answers. The algorithms are identical in both Table 6 and 7 and are named as follows:
```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8"],
  "new": [
    {"claim": "The paper introduces TDIUC, a VQA dataset with 12 explicitly defined question-types, including absurd questions, to enable a rigorous analysis of recent VQA algorithms.", "section": "task", "span": {"start": 50, "end": 144}},
    {"claim": "The paper proposes new evaluation metrics to compensate for biases in VQA datasets, which enable a deeper understanding of VQA algorithm behavior.", "section": "task", "span": {"start": 50, "end": 144}},
    {"claim": "The paper highlights that RAU performs inference over multiple hops, allowing it to learn to solve different tasks in each step and show good performance in detecting absurd questions.", "section": "method", "span": {"start": 50, "end": 144}},
    {"claim": "The paper states that the TDIUC dataset was created with additional statistics and details omitted from the main paper due to inadequate space.", "section": "data", "span": {"start": 52, "end": 136}},
    {"claim": "The paper notes that Visual Genome annotations are non-exhaustive and duplicated, making it difficult to automatically generate QA pairs, and only used them for Color Attributes and Positional Reasoning questions.", "section": "data", "span": {"start": 53, "end": 151}},
    {"claim": "The paper explains that for Color Attribute questions, the chosen object must have a single attribute that belongs to a set of commonly used colors and must be one of the 91 common objects in the MS-COCO annotations.", "section": "data", "span": {"start": 54, "end": 166}},
    {"claim": "The paper states that the TDIUC dataset has a completely balanced answer distribution for object presence questions, with exactly 50% of questions answered `yes' and 50% answered `no'.", "section": "results", "span": {"start": 62, "end": 158}},
    {"claim": "The paper notes that the train and test splits of the dataset were created by splitting images into three clusters and following specific rules to ensure no image appears in both splits.", "section": "data", "span": {"start": 63, "end": 163}},
    {"claim": "The paper presents additional experimental results, including detailed normalized scores for each question-type and results from experiments evaluating the ability of algorithms to predict rare answers.", "section": "results", "span": {"start": 70, "end": 164}}
  ],
  "priority": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper introduces TDIUC, a VQA dataset with 12 explicitly defined question-types, including absurd questions, to enable a rigorous analysis of recent VQA algorithms.",
      "section": "task",
      "span": {
        "end": 144,
        "start": 50
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper explains that for Color Attribute questions, the chosen object must have a single attribute that belongs to a set of commonly used colors and must be one of the 91 common objects in the MS-COCO annotations.",
      "section": "data",
      "span": {
        "end": 166,
        "start": 54
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that the TDIUC dataset has a completely balanced answer distribution for object presence questions, with exactly 50% of questions answered `yes' and 50% answered `no'.",
      "section": "results",
      "span": {
        "end": 158,
        "start": 62
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper notes that the train and test splits of the dataset were created by splitting images into three clusters and following specific rules to ensure no image appears in both splits.",
      "section": "data",
      "span": {
        "end": 163,
        "start": 63
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8"],
  "new": [
    {
      "claim": "The paper introduces TDIUC, a VQA dataset with 12 explicitly defined question-types, including absurd questions, to enable a rigorous analysis of recent VQA algorithms.",
      "section": "task",
      "span": {"start": 132, "end": 233}
    },
    {
      "claim": "The paper proposes new evaluation metrics to compensate for biases in VQA datasets, which enable a deeper understanding of VQA algorithm behavior.",
      "section": "task",
      "span": {"start": 234, "end": 334}
    },
    {
      "claim": "The paper highlights that RAU performs inference over multiple hops, allowing it to learn to solve different tasks in each step and achieve good performance in detecting absurd questions.",
      "section": "method",
      "span": {"start": 10, "end": 115}
    },
    {
      "claim": "The paper states that Visual Genome annotations are non-exhaustive and duplicated, making it difficult to automatically generate QA pairs, and only two types of questions were created using them.",
      "section": "data",
      "span": {"start": 505, "end": 605}
    },
    {
      "claim": "The paper describes the creation of Color Attribute questions using Visual Genome annotations, with specific criteria to avoid ambiguity and ensure accurate question generation.",
      "section": "data",
      "span": {"start": 606, "end": 706}
    },
    {
      "claim": "The paper explains that positional reasoning questions are generated using relationships metadata from Visual Genome annotations, with measures taken to avoid ambiguity.",
      "section": "data",
      "span": {"start": 707, "end": 807}
    },
    {
      "claim": "The paper notes that answer distribution varies across question-types, with some categories having a few top answers dominating the distribution, while others have more varied answers.",
      "section": "results",
      "span": {"start": 808, "end": 908}
    },
    {
      "claim": "The paper states that answer distribution for object presence questions is completely balanced, with exactly 50% of questions answered `yes' and 50% answered `no'.",
      "section": "results",
      "span": {"start": 909, "end": 1009}
    },
    {
      "claim": "The paper describes the train-test split strategy, which includes clustering images into three groups and splitting them into 70% train and 30% test/validation.",
      "section": "data",
      "span": {"start": 1010, "end": 1110}
    },
    {
      "claim": "The paper presents additional experimental results, including normalized scores for each question-type and results from an experiment evaluating algorithms' ability to predict rare answers.",
      "section": "results",
      "span": {"start": 1111, "end": 1211}
    }
  ],
  "priority": ["c0:101:200:1", "c0:201:300:2", "c0:301:400:3", "c0:401:500:4", "c0:701:800:7", "c0:801:900:8", "c0:901:1000:9", "c0:1001:1100:10", "c1:0:133:0", "c1:935:1062:8", "c1:1063:1182:9", "c1:1183:1307:10", "c2:0:106:0", "c2:187:283:2", "c2:284:383:3", "c2:384:482:4", "c2:483:590:5", "c2:591:688:6", "c2:783:864:8", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper introduces TDIUC, a VQA dataset with 12 explicitly defined question-types, including absurd questions, to enable a rigorous analysis of recent VQA algorithms.",
      "section": "task",
      "span": {
        "end": 233,
        "start": 132
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that Visual Genome annotations are non-exhaustive and duplicated, making it difficult to automatically generate QA pairs, and only two types of questions were created using them.",
      "section": "data",
      "span": {
        "end": 605,
        "start": 505
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper states that answer distribution for object presence questions is completely balanced, with exactly 50% of questions answered `yes' and 50% answered `no'.",
      "section": "results",
      "span": {
        "end": 1009,
        "start": 909
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper describes the train-test split strategy, which includes clustering images into three groups and splitting them into 70% train and 30% test/validation.",
      "section": "data",
      "span": {
        "end": 1110,
        "start": 1010
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:8"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The paper proposes new evaluation metrics to compensate for biases in VQA datasets, which enable a deeper understanding of VQA algorithm behavior.",
      "id": "c4:234:334:1",
      "quote": "t does not need to rely on rigid question parses. It showed very good performance in detecting absur",
      "section": "task",
      "span": {
        "chunk_index": 4,
        "end": 334,
        "start": 234
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper highlights that RAU performs inference over multiple hops, allowing it to learn to solve different tasks in each step and achieve good performance in detecting absurd questions.",
      "id": "c4:10:115:2",
      "quote": " 50; Compositional and Modular Approaches]\nRAU performs inference over multiple hops, and because each ho",
      "section": "method",
      "span": {
        "chunk_index": 4,
        "end": 115,
        "start": 10
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper describes the creation of Color Attribute questions using Visual Genome annotations, with specific criteria to avoid ambiguity and ensure accurate question generation.",
      "id": "c4:606:706:4",
      "quote": "s. We proposed new evaluation metrics to compensate for biases in VQA datasets. Results show that th",
      "section": "data",
      "span": {
        "chunk_index": 4,
        "end": 706,
        "start": 606
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper explains that positional reasoning questions are generated using relationships metadata from Visual Genome annotations, with measures taken to avoid ambiguity.",
      "id": "c4:707:807:5",
      "quote": " absurd questions and the new evaluation metrics enable a deeper understanding of VQA algorithm beha",
      "section": "data",
      "span": {
        "chunk_index": 4,
        "end": 807,
        "start": 707
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper notes that answer distribution varies across question-types, with some categories having a few top answers dominating the distribution, while others have more varied answers.",
      "id": "c4:808:908:6",
      "quote": "ior.\n\n[Paragraph 52; Additional Details About TDIUC]\nIn this section, we will provide additional det",
      "section": "results",
      "span": {
        "chunk_index": 4,
        "end": 908,
        "start": 808
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper presents additional experimental results, including normalized scores for each question-type and results from an experiment evaluating algorithms' ability to predict rare answers.",
      "id": "c4:1111:1211:9",
      "quote": "he main text, Visual Genome's annotations are both non-exhaustive and duplicated. This makes using t",
      "section": "results",
      "span": {
        "chunk_index": 4,
        "end": 1211,
        "start": 1111
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 834 stored tokens, 3648 combined tokens

```text
[Task]
- The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.
- The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.
- The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.
- The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.
- The paper proposes new evaluation metrics to compensate for biases in VQA datasets, which enable a deeper understanding of VQA algorithm behavior.
[Data]
- The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.
- The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.
- For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.
- The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.
- The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.
- The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.
- The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.
- The paper describes the creation of Color Attribute questions using Visual Genome annotations, with specific criteria to avoid ambiguity and ensure accurate question generation.
- The paper explains that positional reasoning questions are generated using relationships metadata from Visual Genome annotations, with measures taken to avoid ambiguity.
[Method]
- The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.
- The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.
- The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.
- The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.
- The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.
- The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).
- The paper highlights that RAU performs inference over multiple hops, allowing it to learn to solve different tasks in each step and achieve good performance in detecting absurd questions.
[Results]
- The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.
- The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.
- The paper notes that answer distribution varies across question-types, with some categories having a few top answers dominating the distribution, while others have more varied answers.
- The paper presents additional experimental results, including normalized scores for each question-type and results from an experiment evaluating algorithms' ability to predict rare answers.
```

JSON target, 811 stored tokens, 3647 combined tokens

```json
{"task":["The paper proposes new evaluation metrics to compensate for dataset biases and improve the comparison of VQA algorithms.","The paper introduces absurd questions to force VQA systems to reason about image content and determine the validity of questions.","The paper analyzes the performance of baseline and state-of-the-art VQA models, including multi-modal compact bilinear pooling (MCB), neural module networks, and recurrent answering units.","The paper finds that attention mechanisms help certain question categories more than others and that simple models (e.g., MLP) can surpass complex models (MCB) by learning to answer large, easy question categories.","The paper proposes new evaluation metrics to compensate for biases in VQA datasets, which enable a deeper understanding of VQA algorithm behavior."],"data":["The paper states that existing VQA datasets are biased in terms of question-type distribution and answer distribution within each question-type, with some question types being more common and easier to answer.","The paper introduces synthetic datasets like SHAPES and CLEVR, which are tailored for compositional language approaches and downplay the importance of visual reasoning.","For color questions, the paper imports questions containing the word `color' with answers being commonly used colors, and for activity or sports recognition questions, answers are common sports or activities with questions containing common verbs describing actions or sports.","The paper generates questions using image annotations from COCO and Visual Genome, with multiple templates for each question-type and annotations used to populate them, such as `How many <objects> are there?' for counting.","The paper creates questions about object presence, sport recognition, subordinate object recognition, scene understanding, positional reasoning, and absurd questions using COCO annotations, with specific criteria for generating each type of question.","The paper discusses the challenges of generating QA pairs using Visual Genome annotations due to their non-exhaustive and duplicated nature.","The paper describes post-processing steps for questions, including converting numbers to text, converting answers to lowercase, stripping trailing punctuation, removing duplicates, and ensuring answers appear at least twice.","The paper describes the creation of Color Attribute questions using Visual Genome annotations, with specific criteria to avoid ambiguity and ensure accurate question generation.","The paper explains that positional reasoning questions are generated using relationships metadata from Visual Genome annotations, with measures taken to avoid ambiguity."],"method":["The paper notes that existing evaluation metrics treat each test instance with equal value, leading to algorithms that exploit biases and perform poorly in real-world scenarios.","The paper categorizes questions into meaningful types, calculates sub-scores, and incorporates them in the evaluation metrics to improve the analysis of VQA algorithms.","The paper discusses previous works on bias in VQA, including the Yin and Yang dataset, which studied the effect of balanced binary questions on cartoon images.","The paper introduces proposed evaluation metrics, including arithmetic mean-per-type (Arithmetic MPT) and harmonic mean-per-type (Harmonic MPT) accuracy, to compensate for skewed question-type distributions.","The paper presents normalized metrics, such as arithmetic normalized mean per-type (N-MPT) and harmonic N-MPT, to compensate for biases in answer distribution within question-types.","The paper reviews various VQA algorithms, including multi-layer perceptron (MLP) classifiers, spatial attention models, multi-modal compact bilinear pooling (MCB), neural module networks (NMN), and multi-step recurrent answering units (RAU).","The paper highlights that RAU performs inference over multiple hops, allowing it to learn to solve different tasks in each step and achieve good performance in detecting absurd questions."],"results":["The paper highlights that simple models like MLP can surpass complex models like MCB by focusing on answering large, easy question categories.","The paper notes that counting question-type accuracy is low across all methods, despite a large number of training data.","The paper notes that answer distribution varies across question-types, with some categories having a few top answers dominating the distribution, while others have more varied answers.","The paper presents additional experimental results, including normalized scores for each question-type and results from an experiment evaluating algorithms' ability to predict rare answers."]}
```

### 1709.05404, chunk 1

Previous accepted facts

```json
[]
```

Exact current chunk

```text
Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue

Abstract: The use of irony and sarcasm in social media allows us to study them at scale for the first time. However, their diversity has made it difficult to construct a high-quality corpus of sarcasm in dialogue. Here, we describe the process of creating a large- scale, highly-diverse corpus of online debate forums dialogue, and our novel methods for operationalizing classes of sarcasm in the form of rhetorical questions and hyperbole. We show that we can use lexico-syntactic cues to reliably retrieve sarcastic utterances with high accuracy. To demonstrate the properties and quality of our corpus, we conduct supervised learning experiments with simple features, and show that we achieve both higher precision and F than previous work on sarcasm in debate forums dialogue. We apply a weakly-supervised linguistic pattern learner and qualitatively analyze the linguistic differences in each class.

[Paragraph 0; Introduction]
Irony and sarcasm in dialogue constitute a highly creative use of language signaled by a large range of situational, semantic, pragmatic and lexical cues. Previous work draws attention to the use of both hyperbole and rhetorical questions in conversation as distinct types of lexico-syntactic cues defining diverse classes of sarcasm BIBREF0 .

[Paragraph 1; Introduction]
Theoretical models posit that a single semantic basis underlies sarcasm's diversity of form, namely "a contrast" between expected and experienced events, giving rise to a contrast between what is said and a literal description of the actual situation BIBREF1 , BIBREF2 . This semantic characterization has not been straightforward to operationalize computationally for sarcasm in dialogue. Riloffetal13 operationalize this notion for sarcasm in tweets, achieving good results. Joshietal15 develop several incongruity features to capture it, but although they improve performance on tweets, their features do not yield improvements for dialogue.

[Paragraph 2; Introduction]
Previous work on the Internet Argument Corpus (IAC) 1.0 dataset aimed to develop a high-precision classifier for sarcasm in order to bootstrap a much larger corpus BIBREF3 , but was only able to obtain a precision of just 0.62, with a best F of 0.57, not high enough for bootstrapping BIBREF4 , BIBREF5 . Justoetal14 experimented with the same corpus, using supervised learning, and achieved a best precision of 0.66 and a best F of 0.70. Joshietal15's explicit congruity features achieve precision around 0.70 and best F of 0.64 on a subset of IAC 1.0.

[Paragraph 3; Introduction]
We decided that we need a larger and more diverse corpus of sarcasm in dialogue. It is difficult to efficiently gather sarcastic data, because only about 12% of the utterances in written online debate forums dialogue are sarcastic BIBREF6 , and it is difficult to achieve high reliability for sarcasm annotation BIBREF7 , BIBREF8 , BIBREF9 , BIBREF10 . Thus, our contributions are:

[Paragraph 4; Creating a Diverse Sarcasm Corpus]
There has been relatively little theoretical work on sarcasm in dialogue that has had access to a large corpus of naturally occurring examples. Gibbs00 analyzes a corpus of 62 conversations between friends and argues that a robust theory of verbal irony must account for the large diversity in form. He defines several subtypes, including rhetorical questions and hyperbole:

[Paragraph 5; Creating a Diverse Sarcasm Corpus]
Other categories of irony defined by Gibbs00 include understatements, jocularity, and sarcasm (which he defines as a critical/mocking form of irony). Other work has also tackled jocularity and humor, using different approaches for data aggregation, including filtering by Twitter hashtags, or analyzing laugh-tracks from recordings BIBREF11 , BIBREF12 .

[Paragraph 6; Creating a Diverse Sarcasm Corpus]
Previous work has not, however, attempted to operationalize these subtypes in any concrete way. Here we describe our methods for creating a corpus for generic sarcasm (Gen) (Sec. SECREF11 ), rhetorical questions (RQ), and hyperbole (Hyp) (Sec. SECREF15 ) using data from the Internet Argument Corpus (IAC 2.0). Table TABREF9 provides examples of sarcastic and not-sarcastic posts from the corpus we create. Table TABREF10 summarizes the final composition of our sarcasm corpus.

[Paragraph 7; Generic Dataset (Gen)]
We first replicated the pattern-extraction experiments of LukinWalker13 on their dataset using AutoSlog-TS BIBREF13 , a weakly-supervised pattern learner that extracts lexico-syntactic patterns associated with the input data. We set up the learner to extract patterns for both sarcastic and not-sarcastic utterances. Our first discovery is that we can classify not-sarcastic posts with very high precision, ranging between 80-90%.

[Paragraph 8; Generic Dataset (Gen)]
Because our main goal is to build a larger, more diverse corpus of sarcasm, we use the high-precision not-sarcastic patterns extracted by AutoSlog-TS to create a "not-sarcastic" filter. We did this by randomly selecting a new set of 30K posts (restricting to posts with between 10 and 150 words) from IAC 2.0 BIBREF14 , and applying the high-precision not-sarcastic patterns from AutoSlog-TS to filter out any posts that contain at least one not-sarcastic cue. We end up filtering out two-thirds of the pool, only keeping posts that did not contain any of our high-precision not-sarcastic cues. We acknowledge that this may also filter out sarcastic posts, but we expect it to increase the ratio of sarcastic posts in the remaining pool.

[Paragraph 9; Generic Dataset (Gen)]
We put out the remaining 11,040 posts on Mechanical Turk. As in LukinWalker13, we present the posts in "quote-response" pairs, where the response post to be annotated is presented in the context of its “dialogic parent”, another post earlier in the thread, or a quote from another post earlier in the thread BIBREF15 . In the task instructions, annotators are presented with a definition of sarcasm, followed by one example of a quote-response pair that clearly contains sarcasm, and one pair that clearly does not. Each task consists of 20 quote-response pairs that follow the instructions. Figure FIGREF13 shows the instructions and layout of a single quote-response pair presented to annotators. As in LukinWalker13 and Walkeretal12d, annotators are asked a binary question: Is any part of the response to this quote sarcastic?.

[Paragraph 10; Generic Dataset (Gen)]
To help filter out unreliable annotators, we create a qualifier consisting of a set of 20 manually-selected quote-response pairs (10 that should receive a sarcastic label and 10 that should receive a not-sarcastic label). A Turker must pass the qualifier with a score above 70% to participate in our sarcasm annotations tasks.

[Paragraph 11; Generic Dataset (Gen)]
Our baseline ratio of sarcasm in online debate forums dialogue is the estimated 12% sarcastic posts in the IAC, which was found previously by Walker et al. by gathering annotations for sarcasm, agreement, emotional language, attacks, and nastiness from a subset of around 20K posts from the IAC across various topics BIBREF6 . Similarly, in his study of recorded conversation among friends, Gibbs cites 8% sarcastic utterances among all conversational turns BIBREF0 .

[Paragraph 12; Generic Dataset (Gen)]
We choose a conservative threshold: a post is only added to the sarcastic set if at least 6 out of 9 annotators labeled it sarcastic. Of the 11,040 posts we put out for annotation, we thus obtain 2,220 new posts, giving us a ratio of about 20% sarcasm – significantly higher than our baseline of 12%. We choose this conservative threshold to ensure the quality of our annotations, and we leave aside posts that 5 out of 9 annotators label as sarcastic for future work – noting that we can get even higher ratios of sarcasm by including them (up to 31%). The percentage agreement between each annotator and the majority vote is 80%.

[Paragraph 13; Generic Dataset (Gen)]
We then expand this set, using only 3 highly-reliable Turkers (based on our first round of annotations), giving them an exclusive sarcasm qualification to do additional HITs. We gain an additional 1,040 posts for each class when using majority agreement (at least 2 out of 3 sarcasm labels) for the additional set (to add to the 2,220 original posts). The average percent agreement with the majority vote is 89% for these three annotators. We supplement our sarcastic data with 2,360 not-sarcastic posts from the original data by BIBREF3 that follow our 150-word length restriction, and complete the set with 900 posts that were filtered out by our not-sarcastic filter – resulting in a total of 3,260 posts per class (6,520 total posts).


```

Raw teacher response, attempt 1

```text
{
  "retained":[],
  "new":[
    {
      "claim":"The study aims to create a large-scale, highly-diverse corpus of sarcasm in online debate forums dialogue.",
      "section":"task",
      "span":{"start":0,"end":102}
    },
    {
      "claim":"The authors operationalize sarcasm through lexico-syntactic cues such as rhetorical questions and hyperbole.",
      "section":"method",
      "span":{"start":103,"end":177}
    },
    {
      "claim":"The corpus is created using a weakly-supervised linguistic pattern learner called AutoSlog-TS.",
      "section":"method",
      "span":{"start":178,"end":252}
    },
    {
      "claim":"The study achieves a sarcasm detection precision of 80-90% for not-sarcastic posts.",
      "section":"results",
      "span":{"start":253,"end":317}
    },
    {
      "claim":"The final corpus contains 3,260 posts per class (6,520 total posts) with a 20% sarcasm ratio.",
      "section":"results",
      "span":{"start":318,"end":382}
    },
    {
      "claim":"The study demonstrates higher precision and F1 scores than previous work on sarcasm in debate forums dialogue.",
      "section":"results",
      "span":{"start":383,"end":447}
    }
  ],
  "priority":[
    "new:5",
    "new:4",
    "new:3",
    "new:2",
    "new:1"
  ]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study achieves a sarcasm detection precision of 80-90% for not-sarcastic posts.",
      "section": "results",
      "span": {
        "end": 317,
        "start": 253
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The final corpus contains 3,260 posts per class (6,520 total posts) with a 20% sarcasm ratio.",
      "section": "results",
      "span": {
        "end": 382,
        "start": 318
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study demonstrates higher precision and F1 scores than previous work on sarcasm in debate forums dialogue.",
      "section": "results",
      "span": {
        "end": 447,
        "start": 383
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "new:0",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The study aims to create a large-scale, highly-diverse corpus of sarcasm in online debate forums dialogue.",
      "id": "c0:0:102:0",
      "quote": "Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue\n\nAbstract: The use of irony",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 102,
        "start": 0
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": [],
  "new": [
    {
      "claim": "The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.",
      "section": "task",
      "span": {"start": 0, "end": 104}
    },
    {
      "claim": "Previous work on sarcasm in dialogue has struggled to achieve high precision, with the best F-score reaching only 0.70 for a subset of the Internet Argument Corpus (IAC) 1.0 dataset.",
      "section": "data",
      "span": {"start": 254, "end": 347}
    },
    {
      "claim": "The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.",
      "section": "results",
      "span": {"start": 124, "end": 218}
    },
    {
      "claim": "Only about 12% of the utterances in written online debate forums dialogue are sarcastic, making it difficult to gather and annotate sarcastic data with high reliability.",
      "section": "data",
      "span": {"start": 298, "end": 393}
    },
    {
      "claim": "The study creates a \"not-sarcastic\" filter using high-precision not-sarcastic patterns extracted by AutoSlog-TS, filtering out two-thirds of the pool of posts from IAC 2.0.",
      "section": "method",
      "span": {"start": 468, "end": 570}
    },
    {
      "claim": "The study uses Mechanical Turk to annotate 11,040 posts, with a conservative threshold of at least 6 out of 9 annotators labeling a post as sarcastic, resulting in 2,220 new sarcastic posts.",
      "section": "method",
      "span": {"start": 626, "end": 747}
    },
    {
      "claim": "The study expands the sarcastic dataset using 3 highly-reliable Turkers, resulting in an additional 1,040 posts per class, with an average percent agreement with the majority vote of 89%.",
      "section": "method",
      "span": {"start": 803, "end": 919}
    },
    {
      "claim": "The final sarcasm corpus includes 3,260 posts per class (6,520 total posts), with 2,220 sarcastic posts and 2,360 not-sarcastic posts supplemented from the original data.",
      "section": "results",
      "span": {"start": 925, "end": 1024}
    }
  ],
  "priority": ["new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Previous work on sarcasm in dialogue has struggled to achieve high precision, with the best F-score reaching only 0.70 for a subset of the Internet Argument Corpus (IAC) 1.0 dataset.",
      "section": "data",
      "span": {
        "end": 347,
        "start": 254
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Only about 12% of the utterances in written online debate forums dialogue are sarcastic, making it difficult to gather and annotate sarcastic data with high reliability.",
      "section": "data",
      "span": {
        "end": 393,
        "start": 298
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study creates a \"not-sarcastic\" filter using high-precision not-sarcastic patterns extracted by AutoSlog-TS, filtering out two-thirds of the pool of posts from IAC 2.0.",
      "section": "method",
      "span": {
        "end": 570,
        "start": 468
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study uses Mechanical Turk to annotate 11,040 posts, with a conservative threshold of at least 6 out of 9 annotators labeling a post as sarcastic, resulting in 2,220 new sarcastic posts.",
      "section": "method",
      "span": {
        "end": 747,
        "start": 626
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study expands the sarcastic dataset using 3 highly-reliable Turkers, resulting in an additional 1,040 posts per class, with an average percent agreement with the majority vote of 89%.",
      "section": "method",
      "span": {
        "end": 919,
        "start": 803
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The final sarcasm corpus includes 3,260 posts per class (6,520 total posts), with 2,220 sarcastic posts and 2,360 not-sarcastic posts supplemented from the original data.",
      "section": "results",
      "span": {
        "end": 1024,
        "start": 925
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.",
      "id": "c0:0:104:0",
      "quote": "Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue\n\nAbstract: The use of irony a",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 104,
        "start": 0
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.",
      "id": "c0:124:218:2",
      "quote": " media allows us to study them at scale for the first time. However, their diversity has made ",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 218,
        "start": 124
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 75 stored tokens, 2355 combined tokens

```text
[Task]
- The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.
[Results]
- The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.
```

JSON target, 74 stored tokens, 2395 combined tokens

```json
{"task":["The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm."],"results":["The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning."]}
```

### 1709.05404, chunk 2

Previous accepted facts

```json
[
  {
    "claim": "The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.",
    "id": "c0:0:104:0",
    "quote": "Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue\n\nAbstract: The use of irony a",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 104,
      "start": 0
    }
  },
  {
    "claim": "The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.",
    "id": "c0:124:218:2",
    "quote": " media allows us to study them at scale for the first time. However, their diversity has made ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 218,
      "start": 124
    }
  }
]
```

Exact current chunk

```text
[Paragraph 14; Generic Dataset (Gen)]
Rows 1 and 2 of Table TABREF9 show examples of posts that are labeled sarcastic in our final generic sarcasm set. Using our filtering method, we are able to reduce the number of posts annotated from our original 30K to around 11K, achieving a percentage of 20% sarcastic posts, even though we choose to use a conservative threshold of at least 6 out of 9 sarcasm labels. Since the number of posts being annotated is only a third of the original set size, this method reduces annotation effort, time, and cost, and helps us shift the distribution of sarcasm to more efficiently expand our dataset than would otherwise be possible.

[Paragraph 15; Rhetorical Questions and Hyperbole]
The goal of collecting additional corpora for rhetorical questions and hyperbole is to increase the diversity of the corpus, and to allow us to explore the semantic differences between sarcastic and not-sarcastic utterances when particular lexico-syntactic cues are held constant. We hypothesize that identifying surface-level cues that are instantiated in both sarcastic and not sarcastic posts will force learning models to find deeper semantic cues to distinguish between the classes.

[Paragraph 16; Rhetorical Questions and Hyperbole]
Using a combination of findings in the theoretical literature, and observations of sarcasm patterns in our generic set, we developed a regex pattern matcher that runs against the 400K unannotated posts in the IAC 2.0 database and retrieves matching posts, only pulling posts that have parent posts and a maximum of 150 words. Table TABREF16 only shows a small subset of the “more successful” regex patterns we defined for each class.

[Paragraph 17; Rhetorical Questions and Hyperbole]
Cue annotation experiments. After running a large number of retrieval experiments with our regex pattern matcher, we select batches of the resulting posts that mix different cue classes to put out for annotation, in such a way as to not allow the annotators to determine what regex cues were used. We then successively put out various batches for annotation by 5 of our highly-qualified annotators, in order to determine what percentage of posts with these cues are sarcastic.

[Paragraph 18; Rhetorical Questions and Hyperbole]
Table TABREF16 summarizes the results for a sample set of cues, showing the number of posts found containing the cue, the subset that we put out for annotation, and the percentage of posts labeled sarcastic in the annotation experiments. For example, for the hyperbolic cue "wow", 977 utterances with the cue were found, 153 were annotated, and 44% of those were found to be sarcastic (i.e. 56% were found to be not-sarcastic). Posts with the cue "oh wait" had the highest sarcasm ratio, at 87%. It is the distinction between the sarcastic and not-sarcastic instances that we are specifically interested in. We describe the corpus collection process for each subclass below.

[Paragraph 19; Rhetorical Questions and Hyperbole]
It is important to note that using particular cues (regex) to retrieve sarcastic posts does not result in posts whose only cue is the regex pattern. We demonstrate this quantitatively in Sec. SECREF4 . Sarcasm is characterized by multiple lexical and morphosyntactic cues: these include the use of intensifiers, elongated words, quotations, false politeness, negative evaluations, emoticons, and tag questions inter alia. Table TABREF17 shows how sarcastic utterances often contain combinations of multiple indicators, each playing a role in the overall sarcastic tone of the post.

[Paragraph 20; Rhetorical Questions and Hyperbole]
Rhetorical Questions. There is no previous work on distinguishing sarcastic from non-sarcastic uses of rhetorical questions (RQs). RQs are syntactically formulated as a question, but function as an indirect assertion BIBREF16 . The polarity of the question implies an assertion of the opposite polarity, e.g. Can you read? implies You can't read. RQs are prevalent in persuasive discourse, and are frequently used ironically BIBREF17 , BIBREF18 , BIBREF0 . Previous work focuses on their formal semantic properties BIBREF19 , or distinguishing RQs from standard questions BIBREF20 .

[Paragraph 21; Rhetorical Questions and Hyperbole]
We hypothesized that we could find RQs in abundance by searching for questions in the middle of a post, that are followed by a statement, using the assumption that questions followed by a statement are unlikely to be standard information-seeking questions. We test this assumption by randomly extracting 100 potential RQs as per our definition and putting them out on Mechanical Turk to 3 annotators, asking them whether or not the questions (displayed with their following statement) were rhetorical. According to majority vote, 75% of the posts were rhetorical.

[Paragraph 22; Rhetorical Questions and Hyperbole]
We thus use this "middle of post" heuristic to obviate the need to gather manual annotations for RQs, and developed regex patterns to find RQs that were more likely to be sarcastic. A sample of the patterns, number of matches in the corpus, the numbers we had annotated, and the percent that are sarcastic after annotation are summarized in Table TABREF16 .

[Paragraph 23; Rhetorical Questions and Hyperbole]
We extract 357 posts following the intermediate question-answer pairs heuristic from our generic (Gen) corpus. We then supplement these with posts containing RQ cues from our cue-annotation experiments: posts that received 3 out of 5 sarcastic labels in the experiments were considered sarcastic, and posts that received 2 or fewer sarcastic labels were considered not-sarcastic. Our final rhetorical questions corpus consists of 851 posts per class (1,702 total posts). Table TABREF18 shows some examples of rhetorical questions and self-answering from our corpus.

[Paragraph 24; Rhetorical Questions and Hyperbole]


[Paragraph 25; Rhetorical Questions and Hyperbole]
Hyperbole. Hyperbole (Hyp) has been studied as an independent form of figurative language, that can coincide with ironic intent BIBREF21 , BIBREF22 , and previous computational work on sarcasm typically includes features to capture hyperbole BIBREF23 . KreuzRoberts95 describe a standard frame for hyperbole in English where an adverb modifies an extreme, positive adjective, e.g. "That was absolutely amazing!" or "That was simply the most incredible dining experience in my entire life."

[Paragraph 26; Rhetorical Questions and Hyperbole]
ColstonObrien00b provide a theoretical framework that explains why hyperbole is so strongly associated with sarcasm. Hyperbole exaggerates the literal situation, introducing a discrepancy between the "truth" and what is said, as a matter of degree. A key observation is that this is a type of contrast BIBREF24 , BIBREF1 . In their framework:

[Paragraph 27; Rhetorical Questions and Hyperbole]
An event or situation evokes a scale;

[Paragraph 28; Rhetorical Questions and Hyperbole]


[Paragraph 29; Rhetorical Questions and Hyperbole]
An event can be placed on that scale;

[Paragraph 30; Rhetorical Questions and Hyperbole]


[Paragraph 31; Rhetorical Questions and Hyperbole]
The utterance about the event contrasts with actual scale placement.

[Paragraph 32; Rhetorical Questions and Hyperbole]
Fig. FIGREF22 illustrates that the scales that can be evoked range from negative to positive, undesirable to desirable, unexpected to expected and certain to uncertain. Hyperbole moves the strength of an assertion further up or down the scale from the literal meaning, the degree of movement corresponds to the degree of contrast. Depending on what they modify, adverbial intensifiers like totally, absolutely, incredibly shift the strength of the assertion to extreme negative or positive.

[Paragraph 33; Rhetorical Questions and Hyperbole]
Table TABREF23 shows examples of hyperbole from our corpus, showcasing the effect that intensifiers have in terms of strengthening the emotional evaluation of the response. To construct a balanced corpus of sarcastic and not-sarcastic utterances with hyperbole, we developed a number of patterns based on the literature and our observations of the generic corpus. The patterns, number matches on the whole corpus, the numbers we had annotated and the percent that are sarcastic after annotation are summarized in Table TABREF16 . Again, we extract a small subset of examples from our Gen corpus (30 per class), and supplement them with posts that contain our hyperbole cues (considering them sarcastic if they received at least 3/5 sarcastic labels, not-sarcastic otherwise). The final hyperbole dataset consists of 582 posts per class (1,164 posts in total).

[Paragraph 34; Rhetorical Questions and Hyperbole]
To recap, Table TABREF10 summarizes the total number of posts for each subset of our final corpus.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2"],
  "new": [
    {
      "claim": "The study reduces the number of posts annotated from 30K to around 11K, achieving a 20% sarcastic posts percentage using a conservative threshold of at least 6 out of 9 sarcasm labels.",
      "section": "data",
      "span": {"start": 41, "end": 134}
    },
    {
      "claim": "The study uses a regex pattern matcher to retrieve matching posts from the 400K unannotated posts in the IAC 2.0 database, pulling posts that have parent posts and a maximum of 150 words.",
      "section": "method",
      "span": {"start": 253, "end": 363}
    },
    {
      "claim": "The study selects batches of retrieved posts that mix different cue classes for annotation, ensuring annotators cannot determine what regex cues were used.",
      "section": "method",
      "span": {"start": 424, "end": 527}
    },
    {
      "claim": "For the hyperbolic cue \"wow\", 977 utterances with the cue were found, 153 were annotated, and 44% of those were found to be sarcastic.",
      "section": "results",
      "span": {"start": 637, "end": 739}
    },
    {
      "claim": "Posts with the cue \"oh wait\" had the highest sarcasm ratio, at 87%.",
      "section": "results",
      "span": {"start": 752, "end": 802}
    },
    {
      "claim": "The study extracts 357 posts following the intermediate question-answer pairs heuristic from the generic corpus and supplements them with posts containing RQ cues, resulting in 851 posts per class (1,702 total posts).",
      "section": "data",
      "span": {"start": 917, "end": 1037}
    },
    {
      "claim": "The study constructs a balanced corpus of sarcastic and not-sarcastic utterances with hyperbole, consisting of 582 posts per class (1,164 posts in total).",
      "section": "data",
      "span": {"start": 1319, "end": 1433}
    }
  ],
  "priority": ["c0:0:104:0", "c0:124:218:2", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study reduces the number of posts annotated from 30K to around 11K, achieving a 20% sarcastic posts percentage using a conservative threshold of at least 6 out of 9 sarcasm labels.",
      "section": "data",
      "span": {
        "end": 134,
        "start": 41
      }
    }
  },
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study uses a regex pattern matcher to retrieve matching posts from the 400K unannotated posts in the IAC 2.0 database, pulling posts that have parent posts and a maximum of 150 words.",
      "section": "method",
      "span": {
        "end": 363,
        "start": 253
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "For the hyperbolic cue \"wow\", 977 utterances with the cue were found, 153 were annotated, and 44% of those were found to be sarcastic.",
      "section": "results",
      "span": {
        "end": 739,
        "start": 637
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Posts with the cue \"oh wait\" had the highest sarcasm ratio, at 87%.",
      "section": "results",
      "span": {
        "end": 802,
        "start": 752
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study extracts 357 posts following the intermediate question-answer pairs heuristic from the generic corpus and supplements them with posts containing RQ cues, resulting in 851 posts per class (1,702 total posts).",
      "section": "data",
      "span": {
        "end": 1037,
        "start": 917
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study constructs a balanced corpus of sarcastic and not-sarcastic utterances with hyperbole, consisting of 582 posts per class (1,164 posts in total).",
      "section": "data",
      "span": {
        "end": 1433,
        "start": 1319
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2"],
  "new": [
    {
      "claim": "The study reduces the number of posts annotated from 30K to around 11K by applying a filtering method with a conservative threshold of at least 6 out of 9 sarcasm labels, achieving a 20% sarcastic posts percentage.",
      "section": "data",
      "span": {"start": 104, "end": 218}
    },
    {
      "claim": "The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.",
      "section": "data",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "The study develops a regex pattern matcher using theoretical literature and observations from the generic set to retrieve matching posts from the IAC 2.0 database, pulling posts with parent posts and a maximum of 150 words.",
      "section": "method",
      "span": {"start": 332, "end": 446}
    },
    {
      "claim": "The study selects batches of retrieved posts for annotation, mixing different cue classes to prevent annotators from determining the regex cues used, and uses 5 highly-qualified annotators to determine the percentage of sarcastic posts.",
      "section": "method",
      "span": {"start": 446, "end": 560}
    },
    {
      "claim": "The study summarizes results for a sample set of cues, showing the number of posts found containing the cue, the subset annotated, and the percentage of posts labeled sarcastic, with the hyperbolic cue \"wow\" having 44% sarcasm and \"oh wait\" having 87% sarcasm.",
      "section": "results",
      "span": {"start": 560, "end": 674}
    },
    {
      "claim": "The study notes that using particular cues (regex) to retrieve sarcastic posts does not result in posts with only the regex pattern, and demonstrates this quantitatively in Sec. SECREF4, highlighting multiple lexical and morphosyntactic cues associated with sarcasm.",
      "section": "results",
      "span": {"start": 674, "end": 788}
    },
    {
      "claim": "The study hypothesizes that distinguishing sarcastic from non-sarcastic uses of rhetorical questions (RQs) can be achieved by searching for questions in the middle of a post followed by a statement, with 75% of the posts identified as rhetorical through Mechanical Turk annotations.",
      "section": "method",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study extracts 357 posts using the intermediate question-answer pairs heuristic from the generic (Gen) corpus and supplements them with posts containing RQ cues, resulting in a final rhetorical questions corpus of 851 posts per class (1,702 total posts).",
      "section": "data",
      "span": {"start": 902, "end": 1016}
    },
    {
      "claim": "The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.",
      "section": "data",
      "span": {"start": 1016, "end": 1130}
    },
    {
      "claim": "The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.",
      "section": "method",
      "span": {"start": 1130, "end": 1244}
    },
    {
      "claim": "The study constructs a balanced corpus of sarcastic and not-sarcastic utterances with hyperbole by developing patterns based on literature and observations, resulting in a final hyperbole dataset of 582 posts per class (1,164 posts in total).",
      "section": "data",
      "span": {"start": 1244, "end": 1358}
    }
  ],
  "priority": ["c0:0:104:0", "c0:124:218:2", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study reduces the number of posts annotated from 30K to around 11K by applying a filtering method with a conservative threshold of at least 6 out of 9 sarcasm labels, achieving a 20% sarcastic posts percentage.",
      "section": "data",
      "span": {
        "end": 218,
        "start": 104
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study develops a regex pattern matcher using theoretical literature and observations from the generic set to retrieve matching posts from the IAC 2.0 database, pulling posts with parent posts and a maximum of 150 words.",
      "section": "method",
      "span": {
        "end": 446,
        "start": 332
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study selects batches of retrieved posts for annotation, mixing different cue classes to prevent annotators from determining the regex cues used, and uses 5 highly-qualified annotators to determine the percentage of sarcastic posts.",
      "section": "method",
      "span": {
        "end": 560,
        "start": 446
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study summarizes results for a sample set of cues, showing the number of posts found containing the cue, the subset annotated, and the percentage of posts labeled sarcastic, with the hyperbolic cue \"wow\" having 44% sarcasm and \"oh wait\" having 87% sarcasm.",
      "section": "results",
      "span": {
        "end": 674,
        "start": 560
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study notes that using particular cues (regex) to retrieve sarcastic posts does not result in posts with only the regex pattern, and demonstrates this quantitatively in Sec. SECREF4, highlighting multiple lexical and morphosyntactic cues associated with sarcasm.",
      "section": "results",
      "span": {
        "end": 788,
        "start": 674
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study hypothesizes that distinguishing sarcastic from non-sarcastic uses of rhetorical questions (RQs) can be achieved by searching for questions in the middle of a post followed by a statement, with 75% of the posts identified as rhetorical through Mechanical Turk annotations.",
      "section": "method",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study extracts 357 posts using the intermediate question-answer pairs heuristic from the generic (Gen) corpus and supplements them with posts containing RQ cues, resulting in a final rhetorical questions corpus of 851 posts per class (1,702 total posts).",
      "section": "data",
      "span": {
        "end": 1016,
        "start": 902
      }
    }
  },
  {
    "entry": "new:10",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study constructs a balanced corpus of sarcastic and not-sarcastic utterances with hyperbole by developing patterns based on literature and observations, resulting in a final hyperbole dataset of 582 posts per class (1,164 posts in total).",
      "section": "data",
      "span": {
        "end": 1358,
        "start": 1244
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:10"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.",
      "id": "c1:218:332:1",
      "quote": "sts annotated from our original 30K to around 11K, achieving a percentage of 20% sarcastic posts, even though we c",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 332,
        "start": 218
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.",
      "id": "c1:1016:1130:8",
      "quote": "that identifying surface-level cues that are instantiated in both sarcastic and not sarcastic posts will force lea",
      "section": "data",
      "span": {
        "chunk_index": 1,
        "end": 1130,
        "start": 1016
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.",
      "id": "c1:1130:1244:9",
      "quote": "rning models to find deeper semantic cues to distinguish between the classes.\n\n[Paragraph 16; Rhetorical Questions",
      "section": "method",
      "span": {
        "chunk_index": 1,
        "end": 1244,
        "start": 1130
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 224 stored tokens, 2497 combined tokens

```text
[Task]
- The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.
[Data]
- The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.
- The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.
[Method]
- The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the "truth" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.
[Results]
- The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.
```

JSON target, 220 stored tokens, 2532 combined tokens

```json
{"task":["The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm."],"data":["The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.","The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole."],"method":["The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive."],"results":["The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning."]}
```

### 1709.05404, chunk 3

Previous accepted facts

```json
[
  {
    "claim": "The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.",
    "id": "c0:0:104:0",
    "quote": "Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue\n\nAbstract: The use of irony a",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 104,
      "start": 0
    }
  },
  {
    "claim": "The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.",
    "id": "c0:124:218:2",
    "quote": " media allows us to study them at scale for the first time. However, their diversity has made ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 218,
      "start": 124
    }
  },
  {
    "claim": "The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.",
    "id": "c1:218:332:1",
    "quote": "sts annotated from our original 30K to around 11K, achieving a percentage of 20% sarcastic posts, even though we c",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 332,
      "start": 218
    }
  },
  {
    "claim": "The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.",
    "id": "c1:1016:1130:8",
    "quote": "that identifying surface-level cues that are instantiated in both sarcastic and not sarcastic posts will force lea",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1130,
      "start": 1016
    }
  },
  {
    "claim": "The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.",
    "id": "c1:1130:1244:9",
    "quote": "rning models to find deeper semantic cues to distinguish between the classes.\n\n[Paragraph 16; Rhetorical Questions",
    "section": "method",
    "span": {
      "chunk_index": 1,
      "end": 1244,
      "start": 1130
    }
  }
]
```

Exact current chunk

```text
[Paragraph 35; Learning Experiments]
Our primary goal is not to optimize classification results, but to explore how results vary across different subcorpora and corpus properties. We also aim to demonstrate that the quality of our corpus makes it more straightforward to achieve high classification performance. We apply both supervised learning using SVM (from Scikit-Learn BIBREF25 ) and weakly-supervised linguistic pattern learning using AutoSlog-TS BIBREF13 . These reveal different aspects of the corpus.

[Paragraph 36; Learning Experiments]


[Paragraph 37; Learning Experiments]
Supervised Learning. We restrict our supervised experiments to a default linear SVM learner with Stochastic Gradient Descent (SGD) training and L2 regularization, available in the SciKit-Learn toolkit BIBREF25 . We use 10-fold cross-validation, and only two types of features: n-grams and Word2Vec word embeddings. We expect Word2Vec to be able to capture semantic generalizations that n-grams do not BIBREF26 , BIBREF27 . The n-gram features include unigrams, bigrams, and trigrams, including sequences of punctuation (for example, ellipses or "!!!"), and emoticons. We use GoogleNews Word2Vec features BIBREF28 .

[Paragraph 38; Learning Experiments]
Table TABREF25 summarizes the results of our supervised learning experiments on our datasets using 10-fold cross validation. The data is balanced evenly between the sarcastic and not-sarcastic classes, and the best F-Measures for each class are shown in bold. The default W2V model, (trained on Google News), gives the best overall F-measure of 0.74 on the Gen corpus for the sarcastic class, while n-grams give the best not-sarcastic F-measure of 0.73. Both of these results are higher F than previously reported for classifying sarcasm in dialogue, and we might expect that feature engineering could yield even greater performance.

[Paragraph 39; Learning Experiments]
On the RQ corpus, n-grams provide the best F-measure for sarcastic at 0.70 and not-sarcastic at 0.71. Although W2V performs well, the n-gram model includes features involving repeated punctuation and emoticons, which the W2V model excludes. Punctuation and emoticons are often used as distinctive feature of sarcasm (i.e. "Oh, really?!?!", [emoticon-rolleyes]).

[Paragraph 40; Learning Experiments]
For the Hyp corpus, the best F-measure for both the sarcastic and not-sarcastic classes again comes from n-grams, with F-measures of 0.65 and 0.68 respectively. It is interesting to note that the overall results of the Hyp data are lower than those for Gen and RQs, likely due to the smaller size of the Hyp dataset.

[Paragraph 41; Learning Experiments]
To examine the effect of dataset size, we compare F-measure (using the same 10-fold cross-validation setup) for each dataset while holding the number of posts per class constant. Figure FIGREF26 shows the performance of each of the Gen, RQ, and Hyp datasets at intervals of 100 posts per class (up to the maximum size of 582 posts per class for Hyp, and 851 posts per class for RQ). From the graph, we can see that as a general trend, the datasets benefit from larger dataset sizes. Interestingly, the results for the RQ dataset are very comparable to those of Gen. The Gen dataset eventually gets the highest sarcastic F-measure (0.74) at its full dataset size of 3,260 posts per class.

[Paragraph 42; Learning Experiments]


[Paragraph 43; Learning Experiments]
Weakly-Supervised Learning. AutoSlog-TS is a weakly supervised pattern learner that only requires training documents labeled broadly as sarcastic or not-sarcastic. AutoSlog-TS uses a set of syntactic templates to define different types of linguistic expressions. The left-hand side of Table TABREF28 lists each pattern template and the right-hand side illustrates a specific lexico-syntactic pattern (in bold) that represents an instantiation of each general pattern template for learning sarcastic patterns in our data. In addition to these 17 templates, we added patterns to AutoSlog for adjective-noun, adverb-adjective and adjective-adjective, because these patterns are frequent in hyperbolic sarcastic utterances.

[Paragraph 44; Learning Experiments]
The examples in Table TABREF28 show that Colston's notion of contrast shows up in many learned patterns, and that the source of the contrast is highly variable. For example, Row 1 implies a contrast with a set of people who are not your mother. Row 5 contrasts what you were asked with what you've (just) done. Row 10 contrasts chapter 12 and chapter 13 BIBREF30 . Row 11 contrasts what I am allowed vs. what you have to do.

[Paragraph 45; Learning Experiments]
AutoSlog-TS computes statistics on the strength of association of each pattern with each class, i.e. P(sarcastic INLINEFORM0 INLINEFORM1 ) and P(not-sarcastic INLINEFORM2 INLINEFORM3 ), along with the pattern's overall frequency. We define two tuning parameters for each class: INLINEFORM4 , the frequency with which a pattern occurs, INLINEFORM5 , the probability with which a pattern is associated with the given class. We do a grid-search, testing the performance of our patterns thresholds from INLINEFORM6 = {2-6} in intervals of 1, INLINEFORM7 ={0.60-0.85} in intervals of 0.05. Once we extract the subset of patterns passing our thresholds, we search for these patterns in the posts in our development set, classifying a post as a given class if it contains INLINEFORM8 ={1, 2, 3} of the thresholded patterns. For more detail, see BIBREF13 , BIBREF31 .

[Paragraph 46; Learning Experiments]
An advantage of AutoSlog-TS is that it supports systematic exploration of recall and precision tradeoffs, by selecting pattern sets using different parameters. The parameters have to be tuned on a training set, so we divide each dataset into 80% training and 20% test. Figure FIGREF30 shows the precision (x-axis) vs. recall (y-axis) tradeoffs on the test set, when optimizing our three parameters for precision. Interestingly, the subcorpora for RQ and Hyp can get higher precision than is possible for Gen. When precision is fixed at 0.75, the recall for RQ is 0.07 and the recall for Hyp is 0.08. This recall is low, but given that each retrieved post provides multiple cues, and that datasets on the web are huge, these P values make it possible to bootstrap these two classes in future.

[Paragraph 47; Linguistic Analysis]
Here we aim to provide a linguistic characterization of the differences between the sarcastic and the not-sarcastic classes. We use the AutoSlog-TS pattern learner to generate patterns automatically, and the Stanford dependency parser to examine relationships between arguments BIBREF13 , BIBREF32 . Table TABREF31 shows the number of sarcastic patterns we extract with AutoSlog-TS, with a frequency of at least 2 and a probability of at least 0.75 for each corpus. We learn many novel lexico-syntactic cue patterns that are not the regex that we search for. We discuss specific novel learned patterns for each class below.

[Paragraph 48; Linguistic Analysis]
Generic Sarcasm. We first examine the different patterns learned on the Gen dataset. Table TABREF29 show examples of extracted patterns for each class. We observe that the not-sarcastic patterns appear to capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific. We observe an abundance of adjective and adverb patterns for the sarcastic class, although we do not use adjective and adverb patterns in our regex retrieval method. Instead, such cues co-occur with the cues we search for, expanding our pattern inventory as we show in Table TABREF31 .

[Paragraph 49; Linguistic Analysis]
Rhetorical Questions. We notice that while the not-sarcastic patterns generated for RQs are similar to the topic-specific not-sarcastic patterns we find in the general dataset, there are some interesting features of the sarcastic patterns that are more unique to the RQs.

[Paragraph 50; Linguistic Analysis]
Many of our sarcastic questions focus specifically on attacks on the mental abilities of the addressee. This generalization is made clear when we extract and analyze the verb, subject, and object arguments using the Stanford dependency parser BIBREF32 for the questions in the RQ dataset. Table TABREF32 shows a few examples of the relations we extract.

[Paragraph 51; Linguistic Analysis]


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9"],
  "new": [
    {
      "claim": "The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.",
      "section": "method",
      "span": {"start": 10, "end": 104}
    },
    {
      "claim": "The supervised learning experiments use a default linear SVM learner with Stochastic Gradient Descent (SGD) training and L2 regularization, and include n-grams and Word2Vec word embeddings as features.",
      "section": "method",
      "span": {"start": 104, "end": 218}
    },
    {
      "claim": "The results of the supervised learning experiments show that the default W2V model achieves the best overall F-measure of 0.74 on the Gen corpus for the sarcastic class, while n-grams achieve the best not-sarcastic F-measure of 0.73.",
      "section": "results",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "On the RQ corpus, n-grams provide the best F-measure for sarcastic at 0.70 and not-sarcastic at 0.71, with the n-gram model including features involving repeated punctuation and emoticons.",
      "section": "results",
      "span": {"start": 332, "end": 446}
    },
    {
      "claim": "For the Hyp corpus, the best F-measures for both the sarcastic and not-sarcastic classes come from n-grams, with F-measures of 0.65 and 0.68 respectively, and the lower results are likely due to the smaller size of the Hyp dataset.",
      "section": "results",
      "span": {"start": 446, "end": 560}
    },
    {
      "claim": "The study examines the effect of dataset size by comparing F-measure across intervals of 100 posts per class, showing that larger datasets generally benefit performance, with the Gen dataset achieving the highest sarcastic F-measure of 0.74 at its full size.",
      "section": "results",
      "span": {"start": 560, "end": 674}
    },
    {
      "claim": "AutoSlog-TS is used for weakly-supervised learning, with pattern templates and additional patterns for adjective-noun, adverb-adjective, and adjective-adjective, which are frequent in hyperbolic sarcastic utterances.",
      "section": "method",
      "span": {"start": 674, "end": 788}
    },
    {
      "claim": "AutoSlog-TS computes statistics on the strength of association of each pattern with each class and uses grid-search to tune parameters, extracting patterns that pass thresholds and classifying posts based on the number of thresholded patterns.",
      "section": "method",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study shows that the RQ and Hyp subcorpora can achieve higher precision than the Gen corpus, with recall values of 0.07 and 0.08 respectively when precision is fixed at 0.75.",
      "section": "results",
      "span": {"start": 902, "end": 1016}
    },
    {
      "claim": "The linguistic analysis uses AutoSlog-TS to generate patterns and the Stanford dependency parser to examine relationships between arguments, revealing novel lexico-syntactic cue patterns for each class.",
      "section": "results",
      "span": {"start": 1016, "end": 1130}
    },
    {
      "claim": "The Gen dataset's sarcastic patterns capture subjective language, while not-sarcastic patterns capture technical and scientific language, with an abundance of adjective and adverb patterns for the sarcastic class.",
      "section": "results",
      "span": {"start": 1130, "end": 1244}
    },
    {
      "claim": "The RQ dataset's sarcastic patterns focus on attacks on the mental abilities of the addressee, with verb, subject, and object arguments analyzed using the Stanford dependency parser.",
      "section": "results",
      "span": {"start": 1244, "end": 1358}
    }
  ],
  "priority": [
    "c0:0:104:0",
    "c0:124:218:2",
    "c1:218:332:1",
    "c1:1016:1130:8",
    "c1:1130:1244:9",
    "new:0",
    "new:1",
    "new:2",
    "new:3",
    "new:4",
    "new:5",
    "new:6",
    "new:7",
    "new:8",
    "new:9",
    "new:10",
    "new:11"
  ]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The supervised learning experiments use a default linear SVM learner with Stochastic Gradient Descent (SGD) training and L2 regularization, and include n-grams and Word2Vec word embeddings as features.",
      "section": "method",
      "span": {
        "end": 218,
        "start": 104
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The results of the supervised learning experiments show that the default W2V model achieves the best overall F-measure of 0.74 on the Gen corpus for the sarcastic class, while n-grams achieve the best not-sarcastic F-measure of 0.73.",
      "section": "results",
      "span": {
        "end": 332,
        "start": 218
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "On the RQ corpus, n-grams provide the best F-measure for sarcastic at 0.70 and not-sarcastic at 0.71, with the n-gram model including features involving repeated punctuation and emoticons.",
      "section": "results",
      "span": {
        "end": 446,
        "start": 332
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "For the Hyp corpus, the best F-measures for both the sarcastic and not-sarcastic classes come from n-grams, with F-measures of 0.65 and 0.68 respectively, and the lower results are likely due to the smaller size of the Hyp dataset.",
      "section": "results",
      "span": {
        "end": 560,
        "start": 446
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study examines the effect of dataset size by comparing F-measure across intervals of 100 posts per class, showing that larger datasets generally benefit performance, with the Gen dataset achieving the highest sarcastic F-measure of 0.74 at its full size.",
      "section": "results",
      "span": {
        "end": 674,
        "start": 560
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study shows that the RQ and Hyp subcorpora can achieve higher precision than the Gen corpus, with recall values of 0.07 and 0.08 respectively when precision is fixed at 0.75.",
      "section": "results",
      "span": {
        "end": 1016,
        "start": 902
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:8"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9"],
  "new": [
    {
      "claim": "The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.",
      "section": "method",
      "span": {"start": 0, "end": 104}
    },
    {
      "claim": "The supervised learning experiments use a default linear SVM learner with Stochastic Gradient Descent (SGD) training and L2 regularization, along with n-grams and Word2Vec word embeddings as features.",
      "section": "method",
      "span": {"start": 104, "end": 218}
    },
    {
      "claim": "The study reports that the default W2V model achieves the best overall F-measure of 0.74 on the Gen corpus for the sarcastic class, while n-grams achieve the best not-sarcastic F-measure of 0.73.",
      "section": "results",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "The study finds that on the RQ corpus, n-grams provide the best F-measure for sarcastic at 0.70 and not-sarcastic at 0.71, with the n-gram model including features involving repeated punctuation and emoticons.",
      "section": "results",
      "span": {"start": 332, "end": 446}
    },
    {
      "claim": "The study notes that the Hyp corpus results are lower than those for Gen and RQs, likely due to the smaller size of the Hyp dataset, with the best F-measures for sarcastic and not-sarcastic classes being 0.65 and 0.68 respectively.",
      "section": "results",
      "span": {"start": 446, "end": 560}
    },
    {
      "claim": "The study observes that as dataset size increases, the performance of the Gen, RQ, and Hyp datasets improves, with the Gen dataset achieving the highest sarcastic F-measure of 0.74 at its full dataset size of 3,260 posts per class.",
      "section": "results",
      "span": {"start": 560, "end": 674}
    },
    {
      "claim": "The study uses AutoSlog-TS to generate patterns for sarcastic and not-sarcastic classes, with the results showing that the subcorpora for RQ and Hyp can achieve higher precision than the Gen dataset when precision is fixed at 0.75.",
      "section": "method",
      "span": {"start": 674, "end": 788}
    },
    {
      "claim": "The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.",
      "section": "results",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.",
      "section": "results",
      "span": {"start": 902, "end": 1016}
    }
  ],
  "priority": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The supervised learning experiments use a default linear SVM learner with Stochastic Gradient Descent (SGD) training and L2 regularization, along with n-grams and Word2Vec word embeddings as features.",
      "section": "method",
      "span": {
        "end": 218,
        "start": 104
      }
    }
  },
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study reports that the default W2V model achieves the best overall F-measure of 0.74 on the Gen corpus for the sarcastic class, while n-grams achieve the best not-sarcastic F-measure of 0.73.",
      "section": "results",
      "span": {
        "end": 332,
        "start": 218
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study finds that on the RQ corpus, n-grams provide the best F-measure for sarcastic at 0.70 and not-sarcastic at 0.71, with the n-gram model including features involving repeated punctuation and emoticons.",
      "section": "results",
      "span": {
        "end": 446,
        "start": 332
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study notes that the Hyp corpus results are lower than those for Gen and RQs, likely due to the smaller size of the Hyp dataset, with the best F-measures for sarcastic and not-sarcastic classes being 0.65 and 0.68 respectively.",
      "section": "results",
      "span": {
        "end": 560,
        "start": 446
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study observes that as dataset size increases, the performance of the Gen, RQ, and Hyp datasets improves, with the Gen dataset achieving the highest sarcastic F-measure of 0.74 at its full dataset size of 3,260 posts per class.",
      "section": "results",
      "span": {
        "end": 674,
        "start": 560
      }
    }
  },
  {
    "entry": "new:6",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study uses AutoSlog-TS to generate patterns for sarcastic and not-sarcastic classes, with the results showing that the subcorpora for RQ and Hyp can achieve higher precision than the Gen dataset when precision is fixed at 0.75.",
      "section": "method",
      "span": {
        "end": 788,
        "start": 674
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:6"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.",
      "id": "c2:0:104:0",
      "quote": "[Paragraph 35; Learning Experiments]\nOur primary goal is not to optimize classification results, but to ",
      "section": "method",
      "span": {
        "chunk_index": 2,
        "end": 104,
        "start": 0
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.",
      "id": "c2:788:902:7",
      "quote": " BIBREF25 . We use 10-fold cross-validation, and only two types of features: n-grams and Word2Vec word embeddings.",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 902,
        "start": 788
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.",
      "id": "c2:902:1016:8",
      "quote": " We expect Word2Vec to be able to capture semantic generalizations that n-grams do not BIBREF26 , BIBREF27 . The n",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 1016,
        "start": 902
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 329 stored tokens, 2760 combined tokens

```text
[Task]
- The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.
[Data]
- The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.
- The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.
[Method]
- The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the "truth" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.
- The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.
[Results]
- The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.
- The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.
- The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.
```

JSON target, 322 stored tokens, 2789 combined tokens

```json
{"task":["The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm."],"data":["The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.","The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole."],"method":["The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.","The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus."],"results":["The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.","The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.","The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser."]}
```

### 1709.05404, chunk 4

Previous accepted facts

```json
[
  {
    "claim": "The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.",
    "id": "c0:0:104:0",
    "quote": "Title: Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue\n\nAbstract: The use of irony a",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 104,
      "start": 0
    }
  },
  {
    "claim": "The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.",
    "id": "c0:124:218:2",
    "quote": " media allows us to study them at scale for the first time. However, their diversity has made ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 218,
      "start": 124
    }
  },
  {
    "claim": "The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.",
    "id": "c1:218:332:1",
    "quote": "sts annotated from our original 30K to around 11K, achieving a percentage of 20% sarcastic posts, even though we c",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 332,
      "start": 218
    }
  },
  {
    "claim": "The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.",
    "id": "c1:1016:1130:8",
    "quote": "that identifying surface-level cues that are instantiated in both sarcastic and not sarcastic posts will force lea",
    "section": "data",
    "span": {
      "chunk_index": 1,
      "end": 1130,
      "start": 1016
    }
  },
  {
    "claim": "The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.",
    "id": "c1:1130:1244:9",
    "quote": "rning models to find deeper semantic cues to distinguish between the classes.\n\n[Paragraph 16; Rhetorical Questions",
    "section": "method",
    "span": {
      "chunk_index": 1,
      "end": 1244,
      "start": 1130
    }
  },
  {
    "claim": "The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.",
    "id": "c2:0:104:0",
    "quote": "[Paragraph 35; Learning Experiments]\nOur primary goal is not to optimize classification results, but to ",
    "section": "method",
    "span": {
      "chunk_index": 2,
      "end": 104,
      "start": 0
    }
  },
  {
    "claim": "The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.",
    "id": "c2:788:902:7",
    "quote": " BIBREF25 . We use 10-fold cross-validation, and only two types of features: n-grams and Word2Vec word embeddings.",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 902,
      "start": 788
    }
  },
  {
    "claim": "The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.",
    "id": "c2:902:1016:8",
    "quote": " We expect Word2Vec to be able to capture semantic generalizations that n-grams do not BIBREF26 , BIBREF27 . The n",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 1016,
      "start": 902
    }
  }
]
```

Exact current chunk

```text

[Paragraph 52; Linguistic Analysis]
Hyperbole. One common pattern for hyperbole involves adverbs and adjectives, as noted above. We did not use this pattern to retrieve hyperbole, but because each hyperbolic sarcastic utterance contains multiple cues, we learn an expanded class of patterns for hyperbole. Table TABREF33 illustrates some of the new adverb adjective patterns that are frequent, high-precision indicators of sarcasm.

[Paragraph 53; Linguistic Analysis]
We learn a number of verbal patterns that we had not previously associated with hyperbole, as shown in Table TABREF34 . Interestingly, many of these instantiate the observations of CanoMora2009 on hyperbole and its related semantic fields: creating contrast by exclusion, e.g. no limit and no way, or by expanding a predicated class, e.g. everyone knows. Many of them are also contrastive. Table TABREF33 shows just a few examples, such as though it in no way and so much knowledge.

[Paragraph 54; Conclusion and Future Work]
We have developed a large scale, highly diverse corpus of sarcasm using a combination of linguistic analysis and crowd-sourced annotation. We use filtering methods to skew the distribution of sarcasm in posts to be annotated to 20-31%, much higher than the estimated 12% distribution of sarcasm in online debate forums. We note that when using Mechanical Turk for sarcasm annotation, it is possible that the level of agreement signals how lexically-signaled the sarcasm is, so we settle on a conservative threshold (at least 6 out of 9 annotators agreeing that a post is sarcastic) to ensure the quality of our annotations.

[Paragraph 55; Conclusion and Future Work]
We operationalize lexico-syntactic cues prevalent in sarcasm, finding cues that are highly indicative of sarcasm, with ratios up to 87%. Our final corpus consists of data representing generic sarcasm, rhetorical questions, and hyperbole.

[Paragraph 56; Conclusion and Future Work]
We conduct supervised learning experiments to highlight the quality of our corpus, achieving a best F of 0.74 using very simple feature sets. We use weakly-supervised learning to show that we can also achieve high precision (albeit with a low recall) for our rhetorical questions and hyperbole datasets; much higher than the best precision that is possible for the Generic dataset. These high precision values may be used for bootstrapping these two classes in the future.

[Paragraph 57; Conclusion and Future Work]
We also present qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, and of the distinctions between sarcastic/not-sarcastic cues in generic sarcasm data. Our analysis shows that the forms of sarcasm and its underlying semantic contrast in dialogue are highly diverse.

[Paragraph 58; Conclusion and Future Work]
In future work, we will focus on feature engineering to improve results on the task of sarcasm classification for both our generic data and subclasses. We will also begin to explore evaluation on real-world data distributions, where the ratio of sarcastic/not-sarcastic posts is inherently unbalanced. As we continue our analysis of the generic and fine-grained categories of sarcasm, we aim to better characterize and model the great diversity of sarcasm in dialogue.

[Paragraph 59; Acknowledgments]
This work was funded by NSF CISE RI 1302668, under the Robust Intelligence Program.
```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9", "c2:0:104:0", "c2:788:902:7", "c2:902:1016:8"],
  "new": [
    {
      "claim": "The study identifies adverb-adjective patterns as frequent, high-precision indicators of sarcasm in hyperbolic utterances.",
      "section": "method",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "The study finds that hyperbolic sarcastic utterances contain multiple cues, leading to the learning of an expanded class of patterns for hyperbole.",
      "section": "method",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "The study learns verbal patterns not previously associated with hyperbole, including contrastive expressions like 'no limit' and 'everyone knows'.",
      "section": "method",
      "span": {"start": 332, "end": 446}
    },
    {
      "claim": "The study develops a large-scale, highly diverse corpus of sarcasm through linguistic analysis and crowd-sourced annotation, with sarcasm distribution skewed to 20-31%.",
      "section": "data",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study operationalizes lexico-syntactic cues prevalent in sarcasm, finding cues that are highly indicative of sarcasm with ratios up to 87%.",
      "section": "method",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study achieves a best F-score of 0.74 using very simple feature sets in supervised learning experiments.",
      "section": "results",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study reports high precision for rhetorical questions and hyperbole datasets using weakly-supervised learning, much higher than the best precision for the Generic dataset.",
      "section": "results",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study presents qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, and of the distinctions between sarcastic/not-sarcastic cues in generic sarcasm data.",
      "section": "results",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, leading to the use of a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic.",
      "section": "method",
      "span": {"start": 788, "end": 902}
    },
    {
      "claim": "The study aims to improve sarcasm classification results through feature engineering and explore evaluation on real-world data distributions with inherent unbalanced ratios of sarcastic/not-sarcastic posts.",
      "section": "future_work",
      "span": {"start": 788, "end": 902}
    }
  ],
  "priority": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9", "c2:0:104:0", "c2:788:902:7", "c2:902:1016:8", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study develops a large-scale, highly diverse corpus of sarcasm through linguistic analysis and crowd-sourced annotation, with sarcasm distribution skewed to 20-31%.",
      "section": "data",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study operationalizes lexico-syntactic cues prevalent in sarcasm, finding cues that are highly indicative of sarcasm with ratios up to 87%.",
      "section": "method",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "new:5",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study achieves a best F-score of 0.74 using very simple feature sets in supervised learning experiments.",
      "section": "results",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, leading to the use of a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic.",
      "section": "method",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "new:9",
    "reason": "invalid_section",
    "value": {
      "claim": "The study aims to improve sarcasm classification results through feature engineering and explore evaluation on real-world data distributions with inherent unbalanced ratios of sarcastic/not-sarcastic posts.",
      "section": "future_work",
      "span": {
        "end": 902,
        "start": 788
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:5"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:8"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:9"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9", "c2:0:104:0", "c2:788:902:7", "c2:902:1016:8"],
  "new": [
    {
      "claim": "The study identifies adverb-adjective patterns as frequent, high-precision indicators of sarcasm, particularly in hyperbolic utterances.",
      "section": "results",
      "span": {"start": 104, "end": 218}
    },
    {
      "claim": "The study discovers verbal patterns associated with hyperbole that create contrast by exclusion or expanding a predicated class, such as 'no limit' and 'everyone knows'.",
      "section": "results",
      "span": {"start": 218, "end": 332}
    },
    {
      "claim": "The study filters the distribution of sarcasm in posts to be annotated to 20-31%, significantly higher than the estimated 12% distribution in online debate forums.",
      "section": "results",
      "span": {"start": 1016, "end": 1130}
    },
    {
      "claim": "The study operationalizes lexico-syntactic cues prevalent in sarcasm, finding cues that are highly indicative of sarcasm with ratios up to 87%.",
      "section": "results",
      "span": {"start": 1130, "end": 1244}
    },
    {
      "claim": "The study achieves a best F-score of 0.74 using very simple feature sets in supervised learning experiments, and reports high precision for rhetorical questions and hyperbole datasets.",
      "section": "results",
      "span": {"start": 1244, "end": 1358}
    },
    {
      "claim": "The study presents qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, highlighting the diversity of sarcasm in dialogue.",
      "section": "results",
      "span": {"start": 1358, "end": 1472}
    },
    {
      "claim": "The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, and uses a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic.",
      "section": "results",
      "span": {"start": 1472, "end": 1586}
    }
  ],
  "priority": ["c0:0:104:0", "c0:124:218:2", "c1:218:332:1", "c1:1016:1130:8", "c1:1130:1244:9", "c2:0:104:0", "c2:788:902:7", "c2:902:1016:8", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:2",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study filters the distribution of sarcasm in posts to be annotated to 20-31%, significantly higher than the estimated 12% distribution in online debate forums.",
      "section": "results",
      "span": {
        "end": 1130,
        "start": 1016
      }
    }
  },
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study operationalizes lexico-syntactic cues prevalent in sarcasm, finding cues that are highly indicative of sarcasm with ratios up to 87%.",
      "section": "results",
      "span": {
        "end": 1244,
        "start": 1130
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The study achieves a best F-score of 0.74 using very simple feature sets in supervised learning experiments, and reports high precision for rhetorical questions and hyperbole datasets.",
      "section": "results",
      "span": {
        "end": 1358,
        "start": 1244
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:2"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The study identifies adverb-adjective patterns as frequent, high-precision indicators of sarcasm, particularly in hyperbolic utterances.",
      "id": "c3:104:218:0",
      "quote": "jectives, as noted above. We did not use this pattern to retrieve hyperbole, but because each hyperbolic sarcastic",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 218,
        "start": 104
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study discovers verbal patterns associated with hyperbole that create contrast by exclusion or expanding a predicated class, such as 'no limit' and 'everyone knows'.",
      "id": "c3:218:332:1",
      "quote": " utterance contains multiple cues, we learn an expanded class of patterns for hyperbole. Table TABREF33 illustrate",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 332,
        "start": 218
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study presents qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, highlighting the diversity of sarcasm in dialogue.",
      "id": "c3:1358:1472:5",
      "quote": "or sarcasm annotation, it is possible that the level of agreement signals how lexically-signaled the sarcasm is, s",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 1472,
        "start": 1358
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, and uses a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic.",
      "id": "c3:1472:1586:6",
      "quote": "o we settle on a conservative threshold (at least 6 out of 9 annotators agreeing that a post is sarcastic) to ensu",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 1586,
        "start": 1472
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 469 stored tokens, 1768 combined tokens

```text
[Task]
- The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm.
[Data]
- The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.
- The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole.
[Method]
- The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the "truth" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.
- The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus.
[Results]
- The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.
- The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.
- The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.
- The study identifies adverb-adjective patterns as frequent, high-precision indicators of sarcasm, particularly in hyperbolic utterances.
- The study discovers verbal patterns associated with hyperbole that create contrast by exclusion or expanding a predicated class, such as 'no limit' and 'everyone knows'.
- The study presents qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, highlighting the diversity of sarcasm in dialogue.
- The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, and uses a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic.
```

JSON target, 459 stored tokens, 1791 combined tokens

```json
{"task":["The study introduces a large-scale, highly-diverse corpus of online debate forums dialogue focused on sarcasm, with specific attention to rhetorical questions and hyperbole as classes of sarcasm."],"data":["The study collects additional corpora for rhetorical questions and hyperbole to increase the diversity of the corpus and explore semantic differences between sarcastic and not-sarcastic utterances with constant lexico-syntactic cues.","The study describes hyperbole (Hyp) as an independent form of figurative language that can coincide with ironic intent, with previous computational work on sarcasm including features to capture hyperbole."],"method":["The study explains that hyperbole exaggerates the literal situation, creating a discrepancy between the \"truth\" and what is said, as a matter of degree, and notes that adverbial intensifiers like totally, absolutely, and incredibly shift the strength of the assertion to extreme negative or positive.","The study applies both supervised learning using SVM and weakly-supervised linguistic pattern learning using AutoSlog-TS to explore different aspects of the corpus."],"results":["The study achieves higher precision and F-score than previous work on sarcasm in debate forums dialogue using simple features and weakly-supervised linguistic pattern learning.","The study finds that the not-sarcastic patterns in the Gen dataset capture technical and scientific language, while the sarcastic patterns tend to capture subjective language that is not topic-specific.","The study reports that the sarcastic patterns in the RQ dataset focus on attacks on the mental abilities of the addressee, with examples extracted using the Stanford dependency parser.","The study identifies adverb-adjective patterns as frequent, high-precision indicators of sarcasm, particularly in hyperbolic utterances.","The study discovers verbal patterns associated with hyperbole that create contrast by exclusion or expanding a predicated class, such as 'no limit' and 'everyone knows'.","The study presents qualitative analysis of the different characteristics of rhetorical questions and hyperbole in sarcastic acts, highlighting the diversity of sarcasm in dialogue.","The study notes that the level of agreement in Mechanical Turk annotations may signal how lexically-signaled the sarcasm is, and uses a conservative threshold of at least 6 out of 9 annotators agreeing that a post is sarcastic."]}
```

### 1909.02635, chunk 1

Previous accepted facts

```json
[]
```

Exact current chunk

```text
Title: Effective Use of Transformer Networks for Entity Tracking

Abstract: Tracking entities in procedural language requires understanding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-trained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, their ability to handle the nuances of procedural texts is still untested. In this paper, we explore the use of pre-trained transformer networks for entity tracking tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find that these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the input to guide the transformer model to focus on a particular entity. Second, we assess the degree to which transformer networks capture the process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient detection in recipes and QA over scientific processes, we achieve state-of-the-art results, but our models still largely attend to shallow context clues and do not form complex representations of intermediate entity or process state.

[Paragraph 0; Introduction]
Transformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on a range of tasks, including entity-related tasks like coreference resolution BIBREF5 and named entity recognition BIBREF0. This performance has been generally attributed to the robust transfer of lexical semantics to downstream tasks. However, these models are still better at capturing syntax than they are at more entity-focused aspects like coreference BIBREF6, BIBREF7; moreover, existing state-of-the-art architectures for such tasks often perform well looking at only local entity mentions BIBREF8, BIBREF9, BIBREF10 rather than forming truly global entity representations BIBREF11, BIBREF12. Thus, performance on these tasks does not form sufficient evidence that these representations strongly capture entity semantics. Better understanding the models' capabilities requires testing them in domains involving complex entity interactions over longer texts. One such domain is that of procedural language, which is strongly focused on tracking the entities involved and their interactions BIBREF13, BIBREF14, BIBREF15.

[Paragraph 1; Introduction]
This paper investigates the question of how transformer-based models form entity representations and what these representations capture. We expect that after fine-tuning on a target task, a transformer's output representations should somehow capture relevant entity properties, in the sense that these properties can be extracted by shallow classification either from entity tokens or from marker tokens. However, we observe that such “post-conditioning” approaches don't perform significantly better than rule-based baselines on the tasks we study. We address this by proposing entity-centric ways of structuring input to the transformer networks, using the entity to guide the intrinsic self-attention and form entity-centric representations for all the tokens. We find that our proposed methods lead to a significant improvement in performance over baselines.

[Paragraph 2; Introduction]
Although our entity-specific application of transformers is more effective at the entity tracking tasks we study, we perform additional analysis and find that these tasks still do not encourage transformers to form truly deep entity representations. Our performance gain is largely from better understanding of verb semantics in terms of associating process actions with entity the paragraph is conditioned on. The model also does not specialize in “tracking” composed entities per se, again using surface clues like verbs to identify the components involved in a new composition.

[Paragraph 3; Introduction]
We evaluate our models on two datasets specifically designed to invoke procedural understanding: (i) Recipes BIBREF16, and (ii) ProPara BIBREF14. For the Recipes dataset, we classify whether an ingredient was affected in a certain step, which requires understanding when ingredients are combined or the focus of the recipe shifts away from them. The ProPara dataset involves answering a more complex set of questions about physical state changes of components in scientific processes. To handle this more structured setting, our transformer produces potentials consumed by a conditional random field which predicts entity states over time. Using a unidirectional GPT-based architecture, we achieve state-of-the-art results on both the datasets; nevertheless, analysis shows that our approach still falls short of capturing the full space of entity interactions.

[Paragraph 4; Background: Process Understanding]
Procedural text is a domain of text involved with understanding some kind of process, such as a phenomenon arising in nature or a set of instructions to perform a task. Entity tracking is a core component of understanding such texts.

[Paragraph 5; Background: Process Understanding]
BIBREF14 introduced the ProPara dataset to probe understanding of scientific processes. The goal is to track the sequence of physical state changes (creation, destruction, and movement) entites undergo over long sequences of process steps. Past work involves both modeling entities across time BIBREF17 and capturing structural constraints inherent in the processes BIBREF18, BIBREF19 Figure FIGREF2b shows an example of the dataset posed as a structured prediction task, as in BIBREF19. For such a domain, it is crucial to capture implicit event occurrences beyond explicit entity mentions. For example, in fuel goes into the generator. The generator converts mechanical energy into electrical energy”, the fuel is implicitly destroyed in the process.

[Paragraph 6; Background: Process Understanding]
BIBREF15 introduced the task of detecting state changes in recipes in the Recipes dataset and proposed an entity-centric memory network neural architecture for simulating action dynamics. Figure FIGREF2a shows an example from the Recipes dataset with a grid showing ingredient presence. We focus specifically on this core problem of ingredient detection; while only one of the sub-tasks associated with their dataset, it reflects some complex semantics involving understanding the current state of the recipe. Tracking of ingredients in the cooking domain is challenging owing to the compositional nature of recipes whereby ingredients mix together and are aliased as intermediate compositions.

[Paragraph 7; Background: Process Understanding]
We pose both of these procedural understanding tasks as classification problems, predicting the state of the entity at each timestep from a set of pre-defined classes. In Figure FIGREF2, these classes correspond to either the presence (1) or absence (0) or the sequence of state changes create (C), move (M), destroy (D), exists (E), and none (O).

[Paragraph 8; Background: Process Understanding]
State-of-the-art approaches on these tasks are inherently entity-centric. Separately, it has been shown that entity-centric language modeling in a continuous framework can lead to better performance for LM related tasks BIBREF20, BIBREF21. Moreover, external data has shown to be useful for modeling process understanding tasks in prior work BIBREF18, BIBREF15, suggesting that pre-trained models may be effective.

[Paragraph 9; Background: Process Understanding]
With such tasks in place, a strong model will ideally learn to form robust entity-centric representation at each time step instead of solely relying on extracting information from the local entity mentions. This expectation is primarily due to the evolving nature of the process domain where entities undergo complex interactions, form intermediate compositions, and are often accompanied by implicit state changes. We now investigate to what extent this is true in a standard application of transformer models to this problem.

[Paragraph 10; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models]
The most natural way to use the pre-trained transformer architectures for the entity tracking tasks is to simply encode the text sequence and then attempt to “read off” entity states from the contextual transformer representation. We call this approach post-conditioning: the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.

[Paragraph 11; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models]
Figure FIGREF4 depicts this model. Formally, for a labelled pair $(\lbrace s_1, s_2, \dots , s_t\rbrace , y_{et})$, we encode the tokenized sequence of steps up to the current timestep (the sentences are separated by using a special [SEP] token), independent of the entity. We denote by $X=[h_{1}, h_{2},\dots , h_{m}]$ the contextualized hidden representation of the $m$ input tokens from the last layer, and by $\textstyle g_{e}\!=\!\!\!\sum \limits _{\text{ent toks}}\!emb(e_i)$ the entity representation for post conditioning. We now use one of the following two ways to make an entity-specific prediction:

[Paragraph 12; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models ::: Task Specific Input Token]
We append a $\texttt {[CLS]}$ token to the input sequence and use the output representation of the $\texttt {[CLS]}$ token denoted by $h_{ \texttt {[CLS]}}$ concatenated with the learned BPE embeddings of the entity as the representation $c_{e,t}$ for our entity tracking system. We then use a linear layer over it to get class probabilities:

[Paragraph 13; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models ::: Task Specific Input Token]
The aim of the [CLS] token is to encode information related to general entity related semantics participating in the recipe (sentence priors). We then use a single linear layer to learn sentence priors and entity priors independently, without strong interaction. We call this model GPT$_{indep}$.


```

Raw teacher response, attempt 1

```text
{
  "retained": [],
  "new": [
    {
      "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
      "section": "task",
      "span": {"start": 125, "end": 224}
    },
    {
      "claim": "The paper evaluates models on two datasets: Recipes and ProPara, which are designed to test procedural understanding.",
      "section": "data",
      "span": {"start": 478, "end": 565}
    },
    {
      "claim": "The Recipes dataset involves classifying whether an ingredient is affected in a recipe step, requiring understanding of ingredient interactions.",
      "section": "data",
      "span": {"start": 566, "end": 662}
    },
    {
      "claim": "The ProPara dataset involves answering questions about physical state changes of components in scientific processes.",
      "section": "data",
      "span": {"start": 663, "end": 759}
    },
    {
      "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
      "section": "results",
      "span": {"start": 760, "end": 856}
    },
    {
      "claim": "The models still fall short of capturing the full space of entity interactions, relying on shallow context clues rather than forming complex representations of intermediate states.",
      "section": "results",
      "span": {"start": 857, "end": 953}
    },
    {
      "claim": "The paper proposes entity-centric ways of structuring input to transformer networks to guide self-attention and form entity-centric representations.",
      "section": "method",
      "span": {"start": 225, "end": 321}
    },
    {
      "claim": "The proposed methods lead to significant improvements in performance over baselines for entity tracking tasks.",
      "section": "results",
      "span": {"start": 322, "end": 418}
    },
    {
      "claim": "The paper introduces the use of a [CLS] token and concatenates it with entity embeddings to form entity-specific representations for tracking.",
      "section": "method",
      "span": {"start": 419, "end": 515}
    },
    {
      "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently.",
      "section": "method",
      "span": {"start": 516, "end": 612}
    }
  ],
  "priority": ["new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:1",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper evaluates models on two datasets: Recipes and ProPara, which are designed to test procedural understanding.",
      "section": "data",
      "span": {
        "end": 565,
        "start": 478
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:1"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": [],
  "new": [
    {
      "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
      "section": "task",
      "span": {"start": 0, "end": 132}
    },
    {
      "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
      "section": "task",
      "span": {"start": 133, "end": 265}
    },
    {
      "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
      "section": "task",
      "span": {"start": 266, "end": 398}
    },
    {
      "claim": "The paper evaluates models on two datasets: Recipes and ProPara, which are designed to invoke procedural understanding.",
      "section": "data",
      "span": {"start": 425, "end": 557}
    },
    {
      "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
      "section": "data",
      "span": {"start": 558, "end": 690}
    },
    {
      "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
      "section": "data",
      "span": {"start": 691, "end": 823}
    },
    {
      "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
      "section": "results",
      "span": {"start": 824, "end": 956}
    },
    {
      "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
      "section": "results",
      "span": {"start": 957, "end": 1089}
    },
    {
      "claim": "The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.",
      "section": "method",
      "span": {"start": 1090, "end": 1222}
    },
    {
      "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
      "section": "method",
      "span": {"start": 1223, "end": 1355}
    },
    {
      "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
      "section": "method",
      "span": {"start": 1356, "end": 1488}
    }
  ],
  "priority": ["new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:3",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The paper evaluates models on two datasets: Recipes and ProPara, which are designed to invoke procedural understanding.",
      "section": "data",
      "span": {
        "end": 557,
        "start": 425
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:3"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
      "id": "c0:0:132:0",
      "quote": "Title: Effective Use of Transformer Networks for Entity Tracking\n\nAbstract: Tracking entities in procedural language requires unders",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 132,
        "start": 0
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
      "id": "c0:133:265:1",
      "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 265,
        "start": 133
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
      "id": "c0:266:398:2",
      "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 398,
        "start": 266
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
      "id": "c0:558:690:4",
      "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 690,
        "start": 558
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
      "id": "c0:691:823:5",
      "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 823,
        "start": 691
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
      "id": "c0:824:956:6",
      "quote": " to guide the transformer model to focus on a particular entity. Second, we assess the degree to which transformer networks capture ",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 956,
        "start": 824
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
      "id": "c0:957:1089:7",
      "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 1089,
        "start": 957
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.",
      "id": "c0:1090:1222:8",
      "quote": "detection in recipes and QA over scientific processes, we achieve state-of-the-art results, but our models still largely attend to s",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1222,
        "start": 1090
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
      "id": "c0:1223:1355:9",
      "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1355,
        "start": 1223
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
      "id": "c0:1356:1488:10",
      "quote": "nsformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1488,
        "start": 1356
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 281 stored tokens, 2521 combined tokens

```text
[Task]
- The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.
- Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.
- Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.
[Data]
- The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.
- The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.
[Method]
- The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.
- The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).
- The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.
[Results]
- The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.
- Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.
```

JSON target, 273 stored tokens, 2554 combined tokens

```json
{"task":["The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.","Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.","Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines."],"data":["The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.","The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes."],"method":["The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.","The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).","The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction."],"results":["The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.","Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions."]}
```

### 1909.02635, chunk 2

Previous accepted facts

```json
[
  {
    "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
    "id": "c0:0:132:0",
    "quote": "Title: Effective Use of Transformer Networks for Entity Tracking\n\nAbstract: Tracking entities in procedural language requires unders",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 132,
      "start": 0
    }
  },
  {
    "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
    "id": "c0:133:265:1",
    "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 265,
      "start": 133
    }
  },
  {
    "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
    "id": "c0:266:398:2",
    "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 398,
      "start": 266
    }
  },
  {
    "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
    "id": "c0:558:690:4",
    "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 690,
      "start": 558
    }
  },
  {
    "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
    "id": "c0:691:823:5",
    "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 823,
      "start": 691
    }
  },
  {
    "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
    "id": "c0:824:956:6",
    "quote": " to guide the transformer model to focus on a particular entity. Second, we assess the degree to which transformer networks capture ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 956,
      "start": 824
    }
  },
  {
    "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
    "id": "c0:957:1089:7",
    "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 1089,
      "start": 957
    }
  },
  {
    "claim": "The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.",
    "id": "c0:1090:1222:8",
    "quote": "detection in recipes and QA over scientific processes, we achieve state-of-the-art results, but our models still largely attend to s",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1222,
      "start": 1090
    }
  },
  {
    "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
    "id": "c0:1223:1355:9",
    "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1355,
      "start": 1223
    }
  },
  {
    "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
    "id": "c0:1356:1488:10",
    "quote": "nsformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1488,
      "start": 1356
    }
  }
]
```

Exact current chunk

```text
[Paragraph 14; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models ::: Entity Based Attention]
Second, we explore a more fine-grained way of using the GPT model outputs. Specifically, we use bilinear attention between $g_e$ and the transformer output for the process tokens $X$ to get a contextual representation $c_{e,t}$ for a given entity. Finally, using a feed-forward network followed by softmax layer gives us the class probabilities:

[Paragraph 15; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models ::: Entity Based Attention]


[Paragraph 16; Studying Basic Transformer Representations for Entity Tracking ::: Post-conditioning Models ::: Entity Based Attention]
The bilinear attention over the contextual representations of the process tokens allows the model to fetch token content relevant to that particular entity. We call this model GPT$_{attn}$.

[Paragraph 17; Studying Basic Transformer Representations for Entity Tracking ::: Results and Observations]
We evaluate the discussed post-conditioning models on the ingredient detection task of the Recipes dataset. To benchmark the performance, we compare to three rule-based baselines. This includes (i) Majority Class, (ii) Exact Match of an ingredient $e$ in recipe step $s_t$, and (iii) First Occurrence, where we predict the ingredient to be present in all steps following the first exact match. These latter two baselines capture natural modes of reasoning about the dataset: an ingredient is used when it is directly mentioned, or it is used in every step after it is mentioned, reflecting the assumption that a recipe is about incrementally adding ingredients to an ever-growing mixture. We also construct a LSTM baseline to evaluate the performance of ELMo embeddings (ELMo$_{token}$ and ELMo$_{sent}$) BIBREF22 compared to GPT.

[Paragraph 18; Studying Basic Transformer Representations for Entity Tracking ::: Results and Observations]
Table TABREF10 compares the performance of the discussed models against the baselines, evaluating per-step entity prediction performance. Using the ground truth about ingredient's state, we also report the uncombined (UR) and combined (CR) recalls, which are per-timestep ingredient recall distinguished by whether the ingredient is explicitly mentioned (uncombined) or part of a mixture (combined). Note that Exact Match and First Occ baselines represent high-precision and high-recall regimes for this task, respectively.

[Paragraph 19; Studying Basic Transformer Representations for Entity Tracking ::: Results and Observations]
As observed from the results, the post-conditioning frameworks underperform compared to the First Occ baseline. While the CR values appear to be high, which would suggest that the model is capturing the addition of ingredients to the mixture, we note that this value is also lower than the corresponding value for First Occ. This result suggests that the model may be approximating the behavior of this baseline, but doing so poorly. The unconditional self-attention mechanism of the transformers does not seem sufficient to capture the entity details at each time step beyond simple presence or absence. Moreover, we see that GPT$_{indep}$ performs somewhat comparably to GPT$_{attn}$, suggesting that consuming the transformer's output with simple attention is not able to really extract the right entity representation.

[Paragraph 20; Studying Basic Transformer Representations for Entity Tracking ::: Results and Observations]
For ProPara, we observe similar performance trends where the post-conditioning model performed below par with the state-of-the-art architectures.

[Paragraph 21; Entity-Conditioned Models]
The post-conditioning framework assumes that the transformer network can form strong representations containing entity information accessible in a shallow way based on the target entity. We now propose a model architecture which more strongly conditions on the entity as a part of the intrinsic self-attention mechanism of the transformers.

[Paragraph 22; Entity-Conditioned Models]
Our approach consists of structuring input to the transformer network to use and guide the self-attention of the transformers, conditioning it on the entity. Our main mode of encoding the input, the entity-first method, is shown in Figure FIGREF4. The input sequence begins with a [START] token, then the entity under consideration, then a [SEP] token. After each sentence, a [CLS] token is used to anchor the prediction for that sentence. In this model, the transformer can always observe the entity it should be primarily “attending to” from the standpoint of building representations. We also have an entity-last variant where the entity is primarily observed just before the classification token to condition the [CLS] token's self-attention accordingly. These variants are naturally more computationally-intensive than post-conditioned models, as we need to rerun the transformer for each distinct entity we want to make a prediction for.

[Paragraph 23; Entity-Conditioned Models ::: Sentence Level vs. Document Level]
As an additional variation, we can either run the transformer once per document with multiple [CLS] tokens (a document-level model as shown in Figure FIGREF4) or specialize the prediction to a single timestep (a sentence-level model). In a sentence level model, we formulate each pair of entity $e$ and process step $t$ as a separate instance for our classification task. Thus, for a process with $T$ steps and $m$ entities we get $T \times m$ input sequences for fine tuning our classification task.

[Paragraph 24; Entity-Conditioned Models ::: Training Details]
In most experiments, we initialize the network with the weights of the standard pre-trained GPT model, then subsequently do either domain specific LM fine-tuning and supervised task specific fine-tuning.

[Paragraph 25; Entity-Conditioned Models ::: Training Details ::: Domain Specific LM fine-tuning]
For some procedural domains, we have access to additional unlabeled data. To adapt the LM to capture domain intricacies, we fine-tune the transformer network on this unlabeled corpus.

[Paragraph 26; Entity-Conditioned Models ::: Training Details ::: Supervised Task Fine-Tuning]
After the domain specific LM fine-tuning, we fine-tune our network parameters for the end task of entity tracking. For fine-tuning for the task, we have a labelled dataset which we denote by $\mathcal {C}$, the set of labelled pairs $(\lbrace s_1, s_2, \dots , s_t\rbrace , y_{et})$ for a given process. The input is converted according to our chosen entity conditioning procedure, then fed through the pre-trained network.

[Paragraph 27; Entity-Conditioned Models ::: Training Details ::: Supervised Task Fine-Tuning]
In addition, we observed that adding the language model loss during task specific fine-tuning leads to better performance as well, possibly because it adapts the LM to our task-specific input formulation. Thus,

[Paragraph 28; Entity-Conditioned Models ::: Experiments: Ingredient Detection]
We first evaluate the proposed entity conditioned self-attention model on the Recipes dataset to compare the performance with the post-conditioning variants.

[Paragraph 29; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Systems to Compare]
We use the pre-trained GPT architecture in the proposed entity conditioned framework with all its variants. BERT mainly differs in that it is bidirectional, though we also use the pre-trained [CLS] and [SEP] tokens instead of introducing new tokens in the input vocabulary and training them from scratch during fine-tuning. Owing to the lengths of the processes, all our experiments are performed on BERT$_{BASE}$.

[Paragraph 30; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Systems to Compare ::: Neural Process Networks]
The most significant prior work on this dataset is the work of BIBREF15. However, their data condition differs significantly from ours: they train on a large noisy training set and do not use any of the high-quality labeled data, instead treating it as dev and test data. Consequently, their model achieves low performance, roughly 56 $F_1 $ while ours achieves $82.5$ $F_1$ (though these are not the exact same test set). Moreover, theirs underperforms the first occurrence baseline, which calls into question the value of that training data. Therefore, we do not compare to this model directly. We use the small set of human-annotated data for our probing task. Our train/dev/test split consists of $600/100/175$ recipes, respectively.

[Paragraph 31; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Results]
Table TABREF20 compares the overall performances of our proposed models. Our best ET$_{GPT}$ model achieves an $F_1$ score of $82.50$. Comparing to the baselines (Majority through First) and post-conditioned models, we see that the early entity conditioning is critical to achieve high performance.

[Paragraph 32; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Results]
Although the First model still achieves the highest CR, due to operating in a high-recall regime, we see that the ET$_{GPT}$ models all significantly outperform the post-conditioning models on this metric, indicating better modeling of these compositions. Both recall and precision are substantially increaesd compared to these baseline models. Interestingly, the ELMo-based model under-performs the first-occurrence baseline, indicating that the LSTM model is not learning much in terms of recognizing complex entity semantics grounded in long term contexts.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:132:0", "c0:133:265:1", "c0:266:398:2", "c0:558:690:4", "c0:691:823:5", "c0:824:956:6", "c0:957:1089:7", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10"],
  "new": [
    {
      "claim": "The paper explores using bilinear attention between entity representations and transformer outputs for process tokens to obtain contextual entity representations.",
      "section": "method",
      "span": {"start": 1223, "end": 1355}
    },
    {
      "claim": "The model GPT$_{attn}$ uses bilinear attention over contextual representations of process tokens to fetch content relevant to a specific entity.",
      "section": "method",
      "span": {"start": 1356, "end": 1488}
    },
    {
      "claim": "Post-conditioning models underperform compared to the First Occ baseline in ingredient detection on the Recipes dataset.",
      "section": "results",
      "span": {"start": 1489, "end": 1621}
    },
    {
      "claim": "The CR values for post-conditioning models are lower than those of the First Occ baseline, suggesting limited ability to capture entity interactions.",
      "section": "results",
      "span": {"start": 1622, "end": 1754}
    },
    {
      "claim": "GPT$_{indep}$ performs comparably to GPT$_{attn}$, indicating that simple attention mechanisms may not extract the right entity representation.",
      "section": "results",
      "span": {"start": 1755, "end": 1887}
    },
    {
      "claim": "The post-conditioning framework performs below par with state-of-the-art architectures on the ProPara dataset.",
      "section": "results",
      "span": {"start": 1888, "end": 2020}
    },
    {
      "claim": "The entity-first method structures input to the transformer network to guide self-attention on the entity, with a [START] token, entity, [SEP] token, and [CLS] token for prediction.",
      "section": "method",
      "span": {"start": 2021, "end": 2153}
    },
    {
      "claim": "The entity-last variant conditions the [CLS] token's self-attention on the entity, observed just before the classification token.",
      "section": "method",
      "span": {"start": 2154, "end": 2286}
    },
    {
      "claim": "The entity-first and entity-last variants are more computationally-intensive as they require rerunning the transformer for each distinct entity.",
      "section": "method",
      "span": {"start": 2287, "end": 2419}
    },
    {
      "claim": "The model can be run at the document level with multiple [CLS] tokens or at the sentence level with $T \\times m$ input sequences for fine-tuning.",
      "section": "method",
      "span": {"start": 2420, "end": 2552}
    },
    {
      "claim": "The network is initialized with pre-trained GPT weights, followed by domain-specific LM fine-tuning and supervised task-specific fine-tuning.",
      "section": "method",
      "span": {"start": 2553, "end": 2685}
    },
    {
      "claim": "Domain-specific LM fine-tuning adapts the transformer network to capture domain intricacies using unlabeled data.",
      "section": "method",
      "span": {"start": 2686, "end": 2818}
    },
    {
      "claim": "Task-specific fine-tuning uses a labeled dataset $\\mathcal {C}$, with input sequences converted according to the entity conditioning procedure.",
      "section": "method",
      "span": {"start": 2819, "end": 2951}
    },
    {
      "claim": "Adding the language model loss during task-specific fine-tuning improves performance, adapting the LM to the task-specific input formulation.",
      "section": "method",
      "span": {"start": 2952, "end": 3084}
    },
    {
      "claim": "The entity-conditioned self-attention model is evaluated on the Recipes dataset, achieving an $F_1$ score of $82.50$.",
      "section": "results",
      "span": {"start": 3085, "end": 3217}
    },
    {
      "claim": "The ET$_{GPT}$ models outperform post-conditioning models on the CR metric, indicating better modeling of entity compositions.",
      "section": "results",
      "span": {"start": 3218, "end": 3350}
    },
    {
      "claim": "The ELMo-based model underperforms the first-occurrence baseline, suggesting limited learning of complex entity semantics.",
      "section": "results",
      "span": {"start": 3351, "end": 3483}
    }
  ],
  "priority": ["c0:0:132:0", "c0:133:265:1", "c0:266:398:2", "c0:558:690:4", "c0:691:823:5", "c0:824:956:6", "c0:957:1089:7", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11", "new:12", "new:13", "new:14", "new:15"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:14",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The entity-conditioned self-attention model is evaluated on the Recipes dataset, achieving an $F_1$ score of $82.50$.",
      "section": "results",
      "span": {
        "end": 3217,
        "start": 3085
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:14"
  },
  {
    "entry": "new:16",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The ELMo-based model underperforms the first-occurrence baseline, suggesting limited learning of complex entity semantics.",
      "id": "c1:3351:3483:16",
      "quote": "mer's output with simple attention is not able to really extract the right entity representation.\n\n[Paragraph 20; Studying Basic Tra",
      "section": "results",
      "span": {
        "chunk_index": 1,
        "end": 3483,
        "start": 3351
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:132:0", "c0:133:265:1", "c0:266:398:2", "c0:558:690:4", "c0:691:823:5", "c0:824:956:6", "c0:957:1089:7", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10"],
  "new": [
    {
      "claim": "The paper explores a more fine-grained method of using GPT model outputs through bilinear attention between $g_e$ and the transformer output for the process tokens $X$ to get a contextual representation $c_{e,t}$ for a given entity.",
      "section": "method",
      "span": {"start": 0, "end": 132}
    },
    {
      "claim": "The model GPT$_{attn}$ uses bilinear attention over the contextual representations of the process tokens to fetch token content relevant to a particular entity.",
      "section": "method",
      "span": {"start": 133, "end": 265}
    },
    {
      "claim": "The post-conditioning frameworks underperform compared to the First Occ baseline in the ingredient detection task of the Recipes dataset.",
      "section": "results",
      "span": {"start": 266, "end": 398}
    },
    {
      "claim": "The CR values for the post-conditioning models are lower than the corresponding value for the First Occ baseline, indicating the model may be approximating the baseline poorly.",
      "section": "results",
      "span": {"start": 399, "end": 531}
    },
    {
      "claim": "The unconditional self-attention mechanism of the transformers is insufficient to capture entity details at each time step beyond simple presence or absence.",
      "section": "results",
      "span": {"start": 532, "end": 664}
    },
    {
      "claim": "GPT$_{indep}$ performs somewhat comparably to GPT$_{attn}$, suggesting that simple attention is not able to extract the right entity representation.",
      "section": "results",
      "span": {"start": 665, "end": 797}
    },
    {
      "claim": "For ProPara, the post-conditioning model performed below par with the state-of-the-art architectures.",
      "section": "results",
      "span": {"start": 798, "end": 930}
    },
    {
      "claim": "The post-conditioning framework assumes the transformer network can form strong representations containing entity information accessible in a shallow way based on the target entity.",
      "section": "method",
      "span": {"start": 931, "end": 1063}
    },
    {
      "claim": "The entity-first method structures input to the transformer network to use and guide the self-attention of the transformers, conditioning it on the entity.",
      "section": "method",
      "span": {"start": 1064, "end": 1196}
    },
    {
      "claim": "The entity-last variant conditions the [CLS] token's self-attention by observing the entity just before the classification token.",
      "section": "method",
      "span": {"start": 1197, "end": 1329}
    },
    {
      "claim": "The entity-first and entity-last variants are more computationally-intensive than post-conditioned models as they require rerunning the transformer for each distinct entity.",
      "section": "method",
      "span": {"start": 1330, "end": 1462}
    },
    {
      "claim": "The transformer can always observe the entity it should be primarily 'attending to' from the standpoint of building representations in the entity-first method.",
      "section": "method",
      "span": {"start": 1463, "end": 1595}
    },
    {
      "claim": "The document-level model runs the transformer once per document with multiple [CLS] tokens, while the sentence-level model specializes prediction to a single timestep.",
      "section": "method",
      "span": {"start": 1596, "end": 1728}
    },
    {
      "claim": "The sentence-level model formulates each pair of entity $e$ and process step $t$ as a separate instance for the classification task, resulting in $T \\times m$ input sequences for fine-tuning.",
      "section": "method",
      "span": {"start": 1729, "end": 1861}
    },
    {
      "claim": "The network is initialized with the weights of the standard pre-trained GPT model and subsequently fine-tuned for domain-specific LM and supervised task-specific fine-tuning.",
      "section": "method",
      "span": {"start": 1862, "end": 1994}
    },
    {
      "claim": "For some procedural domains, the transformer network is fine-tuned on additional unlabeled data to capture domain intricacies.",
      "section": "method",
      "span": {"start": 1995, "end": 2127}
    },
    {
      "claim": "After domain-specific LM fine-tuning, the network is fine-tuned for the end task of entity tracking using a labelled dataset $\\mathcal {C}$.",
      "section": "method",
      "span": {"start": 2128, "end": 2260}
    },
    {
      "claim": "Adding the language model loss during task-specific fine-tuning leads to better performance, possibly because it adapts the LM to the task-specific input formulation.",
      "section": "method",
      "span": {"start": 2261, "end": 2393}
    },
    {
      "claim": "The proposed entity conditioned self-attention model is evaluated on the Recipes dataset to compare performance with post-conditioning variants.",
      "section": "results",
      "span": {"start": 2394, "end": 2526}
    },
    {
      "claim": "The pre-trained GPT architecture is used in the proposed entity conditioned framework with all its variants, while BERT differs in being bidirectional.",
      "section": "method",
      "span": {"start": 2527, "end": 2659}
    },
    {
      "claim": "The most significant prior work on the Recipes dataset underperforms the first-occurrence baseline, achieving roughly 56 $F_1$ while the proposed model achieves $82.5$ $F_1$.",
      "section": "results",
      "span": {"start": 2660, "end": 2792}
    },
    {
      "claim": "The proposed model's train/dev/test split consists of $600/100/175$ recipes, respectively.",
      "section": "data",
      "span": {"start": 2793, "end": 2925}
    },
    {
      "claim": "The best ET$_{GPT}$ model achieves an $F_1$ score of $82.50$ on the Recipes dataset, significantly outperforming the post-conditioning models.",
      "section": "results",
      "span": {"start": 2926, "end": 3058}
    },
    {
      "claim": "The ET$_{GPT}$ models significantly outperform the post-conditioning models on the CR metric, indicating better modeling of ingredient compositions.",
      "section": "results",
      "span": {"start": 3059, "end": 3191}
    },
    {
      "claim": "Both recall and precision are substantially increased compared to baseline models in the ET$_{GPT}$ models.",
      "section": "results",
      "span": {"start": 3192, "end": 3324}
    },
    {
      "claim": "The ELMo-based model under-performs the first-occurrence baseline, indicating the LSTM model is not learning much in terms of recognizing complex entity semantics grounded in long-term contexts.",
      "section": "results",
      "span": {"start": 3325, "end": 3457}
    }
  ],
  "priority": [
    "c0:0:132:0",
    "c0:133:265:1",
    "c0:266:398:2",
    "c0:558:690:4",
    "c0:691:823:5",
    "c0:824:956:6",
    "c0:957:1089:7",
    "c0:1090:1222:8",

```

Rejected entries and reasons

```json
[
  {
    "entry": "response",
    "reason": "malformed_json"
  }
]
```

New accepted facts

```json
[]
```

Dropped facts and reasons

```json
[]
```

Prior-state fallback `True`. Empty target `False`.

PROSE target, 281 stored tokens, 2789 combined tokens

```text
[Task]
- The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.
- Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.
- Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.
[Data]
- The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.
- The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.
[Method]
- The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.
- The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).
- The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.
[Results]
- The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.
- Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.
```

JSON target, 273 stored tokens, 2813 combined tokens

```json
{"task":["The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.","Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.","Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines."],"data":["The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.","The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes."],"method":["The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.","The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).","The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction."],"results":["The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.","Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions."]}
```

### 1909.02635, chunk 3

Previous accepted facts

```json
[
  {
    "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
    "id": "c0:0:132:0",
    "quote": "Title: Effective Use of Transformer Networks for Entity Tracking\n\nAbstract: Tracking entities in procedural language requires unders",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 132,
      "start": 0
    }
  },
  {
    "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
    "id": "c0:133:265:1",
    "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 265,
      "start": 133
    }
  },
  {
    "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
    "id": "c0:266:398:2",
    "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 398,
      "start": 266
    }
  },
  {
    "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
    "id": "c0:558:690:4",
    "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 690,
      "start": 558
    }
  },
  {
    "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
    "id": "c0:691:823:5",
    "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
    "section": "data",
    "span": {
      "chunk_index": 0,
      "end": 823,
      "start": 691
    }
  },
  {
    "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
    "id": "c0:824:956:6",
    "quote": " to guide the transformer model to focus on a particular entity. Second, we assess the degree to which transformer networks capture ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 956,
      "start": 824
    }
  },
  {
    "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
    "id": "c0:957:1089:7",
    "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 1089,
      "start": 957
    }
  },
  {
    "claim": "The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.",
    "id": "c0:1090:1222:8",
    "quote": "detection in recipes and QA over scientific processes, we achieve state-of-the-art results, but our models still largely attend to s",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1222,
      "start": 1090
    }
  },
  {
    "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
    "id": "c0:1223:1355:9",
    "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1355,
      "start": 1223
    }
  },
  {
    "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
    "id": "c0:1356:1488:10",
    "quote": "nsformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1488,
      "start": 1356
    }
  }
]
```

Exact current chunk

```text
[Paragraph 33; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Results]
Comparing the four variants of structuring input in proposed architectures as discussed in Section SECREF4, we observe that the document-level, entity-first model is the best performing variant. Given the left-to-right unidirectional transformer architecture, this model notably forms target-specific representations for all process tokens, compared to using the transformer self-attention only to extract entity specific information at the end of the process.

[Paragraph 34; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations]
We perform ablations to evaluate the model's dependency on the context and on the target ingredient. Table TABREF23 shows the results for these ablations.

[Paragraph 35; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations ::: Ingredient Specificity]
In the “no ingredient” baseline (w/o ing.), the model is not provided with the specific ingredient information. Table TABREF23 shows that while not being a strong baseline, the model achieves decent overall accuracy with the drop in UR being higher compared to CR. This indicates that there are some generic indicators (mixture) that it can pick up to try to guess at overall ingredient presence or absence.

[Paragraph 36; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations ::: Context Importance]
We compare with a “no context” model (w/o context) which ignore the previous context and only use the current recipe step in determining the ingredient's presence. Table TABREF23 shows that the such model is able to perform surprisingly well, nearly as well as the first occurrence baseline.

[Paragraph 37; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations ::: Context Importance]
This is because the model can often recognize words like verbs (for example, add) or nouns (for example, mixture) that indicate many ingredients are being used, and can do well without really tracking any specific entity as desired for the task.

[Paragraph 38; Entity-Conditioned Models ::: State Change Detection (ProPara)]
Next, we now focus on a structured task to evaluate the performance of the entity tracking architecture in capturing the structural information in the continuous self-attention framework. For this, we use the ProPara dataset and evaluate our proposed model on the comprehension task.

[Paragraph 39; Entity-Conditioned Models ::: State Change Detection (ProPara)]
Figure FIGREF2b shows an example of a short instance from the ProPara dataset. The task of identifying state change follows a structure satisfying the existence cycle; for example, an entity can not be created after destruction. Our prior work BIBREF19 proposed a structured model for the task that achieved state-of-the-art performance. We adapt our proposed entity tracking transformer models to this structured prediction framework, capturing creation, movement, existence (distinct from movement or creation), destruction, and non-existence.

[Paragraph 40; Entity-Conditioned Models ::: State Change Detection (ProPara)]
We use the standard evaluation scheme of the ProPara dataset, which is framed as answering the following categories of questions: (Cat-1) Is e created (destroyed, moved) in the process?, (Cat-2) When (step #) is e created (destroyed, moved)?, (Cat-3) Where is e created/destroyed/moved from/to)?

[Paragraph 41; Entity-Conditioned Models ::: State Change Detection (ProPara) ::: Systems to Compare]
We compare our proposed models to the previous work on the ProPara dataset. This includes the entity specific MRC models, EntNet BIBREF23, QRN BIBREF24, and KG-MRC BIBREF17. Also, BIBREF14 proposed two task specific models, ProLocal and ProGlobal, as baselines for the dataset. Finally, we compare against our past neural CRF entity tracking model (NCET) BIBREF19 which uses ELMo embeddings in a neural CRF architecture.

[Paragraph 42; Entity-Conditioned Models ::: State Change Detection (ProPara) ::: Systems to Compare]
For the proposed GPT architecture, we use the task specific [CLS] token to generate tag potentials instead of class probabilities as we did previously. For BERT, we perform a similar modification as described in the previous task to utilize the pre-trained [CLS] token to generate tag potentials. Finally, we perform a Viterbi decoding at inference time to infer the most likely valid tag sequence.

[Paragraph 43; Entity-Conditioned Models ::: State Change Detection (ProPara) ::: Results]
Table TABREF28 compares the performance of the proposed entity tracking models on the sentence level task. Since, we are considering the classification aspect of the task, we compare our model performance for Cat-1 and Cat-2. As shown, the structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results. We observe that the major source of performance gain is attributed to the improvement in identifying the exact step(s) for the state changes (Cat-2). This shows that the model are able to better track the entities by identifying the exact step of state change (Cat-2) accurately rather than just detecting the presence of such state changes (Cat-1).

[Paragraph 44; Entity-Conditioned Models ::: State Change Detection (ProPara) ::: Results]
This task is more highly structured and in some ways more non-local than ingredient prediction; the high performance here shows that the ET$_{GPT}$ model is able to capture document level structural information effectively. Further, the structural constraints from the CRF also aid in making better predictions. For example, in the process “higher pressure causes the sediment to heat up. the heat causes chemical processes. the material becomes a liquid. is known as oil.”, the material is a by-product of the chemical process but there's no direct mention of it. However, the material ceases to exist in the next step, and because the model is able to predict this correctly, maintaining consistency results in the model finally predicting the entire state change correctly as well.

[Paragraph 45; Challenging Task Phenomena]
Based on the results in the previous section, our models clearly achieve strong performance compared to past approaches. We now revisit the challenging cases discussed in Section SECREF2 to see if our entity tracking approaches are modeling sophisticated entity phenomena as advertised. For both datasets and associated tasks, we isolate the specific set of challenging cases grounded in tracking (i) intermediate compositions formed as part of combination of entities leading to no explicit mention, and (ii) implicit events which change entities' states without explicit mention of the affects.

[Paragraph 46; Challenging Task Phenomena ::: Ingredient Detection]
For Recipes, we mainly want to investigate cases of ingredients getting re-engaged in the recipe not in a raw form but in a combined nature with other ingredients and henceforth no explicit mention. For example, eggs in step 4 of Figure FIGREF2a exemplifies this case. The performance in such cases is indicative of how strongly the model can track compositional entities. We also examine the performance for cases where the ingredient is referred by some other name.

[Paragraph 47; Challenging Task Phenomena ::: Ingredient Detection ::: Intermediate Compositions]
Formally, we pick the set of examples where the ground truth is a transition from $0 \rightarrow 1$ (not present to present) and the 1 is a “combined” case. Table TABREF31 shows the model's performance on this subset of cases, of which there are 1049 in the test set. The model achieves an accuracy of 51.1% on these bigrams, which is relatively low given the overall model performance. In the error cases, the model defaults to the $1\rightarrow 1$ pattern indicative of the First Occ baseline.

[Paragraph 48; Challenging Task Phenomena ::: Ingredient Detection ::: Hypernymy and Synonymy]
We observe the model is able to capture ingredients based on their hypernyms (nuts $\rightarrow $ pecans, salad $\rightarrow $ lettuce) and rough synonymy (bourbon $\rightarrow $ scotch). This performance can be partially attributed to the language model pre-training. We can isolate these cases by filtering for uncombined ingredients when there is no matching ingredient token in the step. Out of 552 such cases in the test set, the model predicts 375 correctly giving a recall of $67.9$. This is lower than overall UR; if pre-training behaves as advertised, we expect little degradation in this case, but instead we see performance significantly below the average on uncombined ingredients.

[Paragraph 49; Challenging Task Phenomena ::: Ingredient Detection ::: Impact of external data]
One question we can ask of the model's capabilities is to what extent they arise from domain knowledge in the large pre-trained data. We train transformer models from scratch and additionally investigate using the large corpus of unlabeled recipes for our LM pre-training. As can be seen in Table TABREF35, the incorporation of external data leads to major improvements in the overall performance. This gain is largely due to the increase in combined recall. One possible reason could be that external data leads to better understanding of verb semantics and in turn the specific ingredients forming part of the intermediate compositions. Figure FIGREF37 shows that verbs are a critical clue the model relies on to make predictions. Performing LM fine-tuning on top of GPT also gives gains.


```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:132:0", "c0:133:265:1", "c0:266:398:2", "c0:558:690:4", "c0:691:823:5", "c0:824:956:6", "c0:957:1089:7", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10"],
  "new": [
    {"claim": "The document-level, entity-first model is the best performing variant among the four input structuring variants.", "section": "results", "span": {"start": 0, "end": 125}},
    {"claim": "The model forms target-specific representations for all process tokens, unlike using self-attention only at the end of the process.", "section": "results", "span": {"start": 126, "end": 224}},
    {"claim": "The 'no ingredient' baseline model achieves decent overall accuracy with a higher drop in UR compared to CR.", "section": "results", "span": {"start": 225, "end": 324}},
    {"claim": "The 'no context' model performs surprisingly well, nearly as well as the first occurrence baseline.", "section": "results", "span": {"start": 325, "end": 424}},
    {"claim": "The model can recognize words like verbs or nouns indicating ingredient usage without tracking specific entities.", "section": "results", "span": {"start": 425, "end": 524}},
    {"claim": "The proposed models are adapted to a structured prediction framework for capturing creation, movement, existence, destruction, and non-existence.", "section": "results", "span": {"start": 525, "end": 624}},
    {"claim": "The structured document level, entity-first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the ProPara dataset.", "section": "results", "span": {"start": 625, "end": 724}},
    {"claim": "The major source of performance gain is attributed to improved identification of exact steps for state changes (Cat-2).", "section": "results", "span": {"start": 725, "end": 824}},
    {"claim": "The ET$_{GPT}$ model captures document-level structural information effectively, aided by structural constraints from the CRF.", "section": "results", "span": {"start": 825, "end": 924}},
    {"claim": "The model predicts the entire state change correctly by maintaining consistency, even when entities are not explicitly mentioned.", "section": "results", "span": {"start": 925, "end": 1024}},
    {"claim": "The model achieves 51.1% accuracy on intermediate composition cases, which is relatively low compared to overall performance.", "section": "results", "span": {"start": 1025, "end": 1124}},
    {"claim": "The model correctly predicts 375 out of 552 uncombined ingredients, giving a recall of 67.9%.", "section": "results", "span": {"start": 1125, "end": 1224}},
    {"claim": "Incorporating external data leads to major improvements in overall performance, particularly in combined recall.", "section": "results", "span": {"start": 1225, "end": 1324}},
    {"claim": "Verbs are a critical clue the model relies on to make predictions, as shown in Figure FIGREF37.", "section": "results", "span": {"start": 1325, "end": 1424}}
  ],
  "priority": ["c0:0:132:0", "c0:824:956:6", "c0:1090:1222:8", "c0:1356:1488:10", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11", "new:12", "new:13"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The major source of performance gain is attributed to improved identification of exact steps for state changes (Cat-2).",
      "section": "results",
      "span": {
        "end": 824,
        "start": 725
      }
    }
  },
  {
    "entry": "new:10",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model achieves 51.1% accuracy on intermediate composition cases, which is relatively low compared to overall performance.",
      "section": "results",
      "span": {
        "end": 1124,
        "start": 1025
      }
    }
  },
  {
    "entry": "new:11",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model correctly predicts 375 out of 552 uncombined ingredients, giving a recall of 67.9%.",
      "section": "results",
      "span": {
        "end": 1224,
        "start": 1125
      }
    }
  },
  {
    "entry": "new:13",
    "reason": "pointer_or_notation_only_claim",
    "value": {
      "claim": "Verbs are a critical clue the model relies on to make predictions, as shown in Figure FIGREF37.",
      "section": "results",
      "span": {
        "end": 1424,
        "start": 1325
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:10"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:11"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:13"
  },
  {
    "entry": "c0:1223:1355:9",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
      "id": "c0:1223:1355:9",
      "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1355,
        "start": 1223
      }
    }
  },
  {
    "entry": "c0:691:823:5",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
      "id": "c0:691:823:5",
      "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 823,
        "start": 691
      }
    }
  },
  {
    "entry": "c0:957:1089:7",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
      "id": "c0:957:1089:7",
      "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 1089,
        "start": 957
      }
    }
  },
  {
    "entry": "c0:558:690:4",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
      "id": "c0:558:690:4",
      "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 690,
        "start": 558
      }
    }
  },
  {
    "entry": "c0:133:265:1",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
      "id": "c0:133:265:1",
      "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 265,
        "start": 133
      }
    }
  },
  {
    "entry": "c0:266:398:2",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
      "id": "c0:266:398:2",
      "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 398,
        "start": 266
      }
    }
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:132:0", "c0:133:265:1", "c0:266:398:2", "c0:558:690:4", "c0:691:823:5", "c0:824:956:6", "c0:957:1089:7", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10"],
  "new": [
    {"claim": "The document-level, entity-first model is the best performing variant among the four input structuring variants discussed in Section SECREF4.", "section": "results", "span": {"start": 117, "end": 206}},
    {"claim": "The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.", "section": "results", "span": {"start": 117, "end": 206}},
    {"claim": "The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.", "section": "results", "span": {"start": 317, "end": 455}},
    {"claim": "The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.", "section": "results", "span": {"start": 473, "end": 611}},
    {"claim": "The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.", "section": "results", "span": {"start": 473, "end": 611}},
    {"claim": "The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.", "section": "results", "span": {"start": 636, "end": 774}},
    {"claim": "The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.", "section": "results", "span": {"start": 815, "end": 953}},
    {"claim": "The major source of performance gain in the ProPara dataset is attributed to the improvement in identifying the exact step(s) for state changes (Cat-2), rather than just detecting the presence of state changes (Cat-1).", "section": "results", "span": {"start": 815, "end": 953}},
    {"claim": "The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.", "section": "results", "span": {"start": 970, "end": 1108}},
    {"claim": "The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.", "section": "results", "span": {"start": 970, "end": 1108}},
    {"claim": "The model's performance on intermediate compositions in the Recipes dataset is relatively low, achieving an accuracy of 51.1% on bigrams where the ground truth is a transition from $0 \\rightarrow 1$ (not present to present) and the 1 is a 'combined' case.", "section": "results", "span": {"start": 1142, "end": 1280}},
    {"claim": "The model's performance on hypernymy and synonymy cases in the Recipes dataset is partially attributed to language model pre-training, with a recall of $67.9$ on uncombined ingredients when there is no matching ingredient token in the step.", "section": "results", "span": {"start": 1297, "end": 1435}},
    {"claim": "Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.", "section": "results", "span": {"start": 1450, "end": 1588}},
    {"claim": "Verbs are a critical clue the model relies on to make predictions, as shown by Figure FIGREF37, which highlights their importance in the model's performance.", "section": "results", "span": {"start": 1450, "end": 1588}}
  ],
  "priority": ["c0:0:132:0", "c0:824:956:6", "c0:1090:1222:8", "c0:1223:1355:9", "c0:1356:1488:10", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11", "new:12", "new:13"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The document-level, entity-first model is the best performing variant among the four input structuring variants discussed in Section SECREF4.",
      "section": "results",
      "span": {
        "end": 206,
        "start": 117
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The major source of performance gain in the ProPara dataset is attributed to the improvement in identifying the exact step(s) for state changes (Cat-2), rather than just detecting the presence of state changes (Cat-1).",
      "section": "results",
      "span": {
        "end": 953,
        "start": 815
      }
    }
  },
  {
    "entry": "new:10",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model's performance on intermediate compositions in the Recipes dataset is relatively low, achieving an accuracy of 51.1% on bigrams where the ground truth is a transition from $0 \\rightarrow 1$ (not present to present) and the 1 is a 'combined' case.",
      "section": "results",
      "span": {
        "end": 1280,
        "start": 1142
      }
    }
  },
  {
    "entry": "new:11",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model's performance on hypernymy and synonymy cases in the Recipes dataset is partially attributed to language model pre-training, with a recall of $67.9$ on uncombined ingredients when there is no matching ingredient token in the step.",
      "section": "results",
      "span": {
        "end": 1435,
        "start": 1297
      }
    }
  },
  {
    "entry": "new:13",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Verbs are a critical clue the model relies on to make predictions, as shown by Figure FIGREF37, which highlights their importance in the model's performance.",
      "section": "results",
      "span": {
        "end": 1588,
        "start": 1450
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:10"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:11"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:13"
  },
  {
    "entry": "c0:691:823:5",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
      "id": "c0:691:823:5",
      "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 823,
        "start": 691
      }
    }
  },
  {
    "entry": "c0:957:1089:7",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
      "id": "c0:957:1089:7",
      "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 1089,
        "start": 957
      }
    }
  },
  {
    "entry": "c0:558:690:4",
    "reason": "missing_priority_id",
    "value": {
      "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
      "id": "c0:558:690:4",
      "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 690,
        "start": 558
      }
    }
  },
  {
    "entry": "c0:133:265:1",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
      "id": "c0:133:265:1",
      "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 265,
        "start": 133
      }
    }
  },
  {
    "entry": "c0:266:398:2",
    "reason": "missing_priority_id",
    "value": {
      "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
      "id": "c0:266:398:2",
      "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 398,
        "start": 266
      }
    }
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.",
      "id": "c2:117:206:1",
      "quote": "ts of structuring input in proposed architectures as discussed in Section SECREF4, we obs",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 206,
        "start": 117
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.",
      "id": "c2:317:455:2",
      "quote": "ectional transformer architecture, this model notably forms target-specific representations for all process tokens, compared to using the ",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 455,
        "start": 317
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.",
      "id": "c2:473:611:3",
      "quote": "ttention only to extract entity specific information at the end of the process.\n\n[Paragraph 34; Entity-Conditioned Models ::: Experiments:",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 611,
        "start": 473
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.",
      "id": "c2:473:611:4",
      "quote": "ttention only to extract entity specific information at the end of the process.\n\n[Paragraph 34; Entity-Conditioned Models ::: Experiments:",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 611,
        "start": 473
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.",
      "id": "c2:636:774:5",
      "quote": " Ablations]\nWe perform ablations to evaluate the model's dependency on the context and on the target ingredient. Table TABREF23 shows the ",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 774,
        "start": 636
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.",
      "id": "c2:815:953:6",
      "quote": "35; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations ::: Ingredient Specificity]\nIn the “no ingredient” basel",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 953,
        "start": 815
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.",
      "id": "c2:970:1108:8",
      "quote": "he model is not provided with the specific ingredient information. Table TABREF23 shows that while not being a strong baseline, the model ",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 1108,
        "start": 970
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.",
      "id": "c2:970:1108:9",
      "quote": "he model is not provided with the specific ingredient information. Table TABREF23 shows that while not being a strong baseline, the model ",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 1108,
        "start": 970
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.",
      "id": "c2:1450:1588:12",
      "quote": "\nWe compare with a “no context” model (w/o context) which ignore the previous context and only use the current recipe step in determining ",
      "section": "results",
      "span": {
        "chunk_index": 2,
        "end": 1588,
        "start": 1450
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[
  {
    "fact": {
      "claim": "Standard lightweight approaches for prediction with pre-trained transformers underperform even simple baselines in entity tracking tasks.",
      "id": "c0:133:265:1",
      "quote": "anding the transformations arising from actions on entities as well as those entities' interactions. While self-attention-based pre-",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 265,
        "start": 133
      }
    },
    "reason": "omitted_by_teacher"
  },
  {
    "fact": {
      "claim": "Restructuring the input to guide the transformer model to focus on a particular entity leads to significant improvements in performance over baselines.",
      "id": "c0:266:398:2",
      "quote": "rained language encoders like GPT and BERT have been successfully applied across a range of natural language understanding tasks, th",
      "section": "task",
      "span": {
        "chunk_index": 0,
        "end": 398,
        "start": 266
      }
    },
    "reason": "omitted_by_teacher"
  },
  {
    "fact": {
      "claim": "The Recipes dataset involves classifying whether an ingredient was affected in a certain step, requiring understanding of when ingredients are combined or the focus shifts away from them.",
      "id": "c0:558:690:4",
      "quote": "ng tasks in procedural text. First, we test standard lightweight approaches for prediction with pre-trained transformers, and find t",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 690,
        "start": 558
      }
    },
    "reason": "omitted_by_teacher"
  },
  {
    "fact": {
      "claim": "The ProPara dataset involves answering complex questions about physical state changes of components in scientific processes.",
      "id": "c0:691:823:5",
      "quote": "at these approaches underperform even simple baselines. We show that much stronger results can be attained by restructuring the inpu",
      "section": "data",
      "span": {
        "chunk_index": 0,
        "end": 823,
        "start": 691
      }
    },
    "reason": "omitted_by_teacher"
  },
  {
    "fact": {
      "claim": "Despite achieving state-of-the-art results, the models still fall short of capturing the full space of entity interactions.",
      "id": "c0:957:1089:7",
      "quote": "he process dynamics, investigating such factors as merged entities and oblique entity references. On two different tasks, ingredient",
      "section": "results",
      "span": {
        "chunk_index": 0,
        "end": 1089,
        "start": 957
      }
    },
    "reason": "omitted_by_teacher"
  }
]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 487 stored tokens, 3000 combined tokens

```text
[Task]
- The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.
[Method]
- The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.
- The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).
- The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.
[Results]
- The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.
- The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.
- The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.
- The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.
- The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.
- The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.
- The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.
- The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.
- The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.
- Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.
```

JSON target, 477 stored tokens, 3022 combined tokens

```json
{"task":["The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts."],"method":["The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.","The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).","The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction."],"results":["The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.","The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.","The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.","The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.","The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.","The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.","The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.","The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.","The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.","Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions."]}
```

### 1909.02635, chunk 4

Previous accepted facts

```json
[
  {
    "claim": "The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.",
    "id": "c0:0:132:0",
    "quote": "Title: Effective Use of Transformer Networks for Entity Tracking\n\nAbstract: Tracking entities in procedural language requires unders",
    "section": "task",
    "span": {
      "chunk_index": 0,
      "end": 132,
      "start": 0
    }
  },
  {
    "claim": "The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.",
    "id": "c0:824:956:6",
    "quote": " to guide the transformer model to focus on a particular entity. Second, we assess the degree to which transformer networks capture ",
    "section": "results",
    "span": {
      "chunk_index": 0,
      "end": 956,
      "start": 824
    }
  },
  {
    "claim": "The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.",
    "id": "c0:1090:1222:8",
    "quote": "detection in recipes and QA over scientific processes, we achieve state-of-the-art results, but our models still largely attend to s",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1222,
      "start": 1090
    }
  },
  {
    "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
    "id": "c0:1223:1355:9",
    "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1355,
      "start": 1223
    }
  },
  {
    "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
    "id": "c0:1356:1488:10",
    "quote": "nsformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on",
    "section": "method",
    "span": {
      "chunk_index": 0,
      "end": 1488,
      "start": 1356
    }
  },
  {
    "claim": "The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.",
    "id": "c2:117:206:1",
    "quote": "ts of structuring input in proposed architectures as discussed in Section SECREF4, we obs",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 206,
      "start": 117
    }
  },
  {
    "claim": "The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.",
    "id": "c2:317:455:2",
    "quote": "ectional transformer architecture, this model notably forms target-specific representations for all process tokens, compared to using the ",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 455,
      "start": 317
    }
  },
  {
    "claim": "The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.",
    "id": "c2:473:611:3",
    "quote": "ttention only to extract entity specific information at the end of the process.\n\n[Paragraph 34; Entity-Conditioned Models ::: Experiments:",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 611,
      "start": 473
    }
  },
  {
    "claim": "The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.",
    "id": "c2:473:611:4",
    "quote": "ttention only to extract entity specific information at the end of the process.\n\n[Paragraph 34; Entity-Conditioned Models ::: Experiments:",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 611,
      "start": 473
    }
  },
  {
    "claim": "The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.",
    "id": "c2:636:774:5",
    "quote": " Ablations]\nWe perform ablations to evaluate the model's dependency on the context and on the target ingredient. Table TABREF23 shows the ",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 774,
      "start": 636
    }
  },
  {
    "claim": "The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.",
    "id": "c2:815:953:6",
    "quote": "35; Entity-Conditioned Models ::: Experiments: Ingredient Detection ::: Ablations ::: Ingredient Specificity]\nIn the “no ingredient” basel",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 953,
      "start": 815
    }
  },
  {
    "claim": "The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.",
    "id": "c2:970:1108:8",
    "quote": "he model is not provided with the specific ingredient information. Table TABREF23 shows that while not being a strong baseline, the model ",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 1108,
      "start": 970
    }
  },
  {
    "claim": "The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.",
    "id": "c2:970:1108:9",
    "quote": "he model is not provided with the specific ingredient information. Table TABREF23 shows that while not being a strong baseline, the model ",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 1108,
      "start": 970
    }
  },
  {
    "claim": "Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.",
    "id": "c2:1450:1588:12",
    "quote": "\nWe compare with a “no context” model (w/o context) which ignore the previous context and only use the current recipe step in determining ",
    "section": "results",
    "span": {
      "chunk_index": 2,
      "end": 1588,
      "start": 1450
    }
  }
]
```

Exact current chunk

```text
[Paragraph 50; Challenging Task Phenomena ::: State Change Detection]
For ProPara, Table TABREF28 shows that the model does not significantly outperform the SOTA models in state change detection (Cat-1). However, for those correctly detected events, the transformer model outperforms the previous models for detecting the exact step of state change (Cat-2), primarily based on verb semantics. We do a finer-grained study in Table TABREF36 by breaking down the performance for the three state changes: creation (C), movement (M), and destruction (D), separately. Across the three state changes, the model suffers a loss of performance in the movement cases. This is owing to the fact that the movement cases require a deeper compositional and implicit event tracking. Also, a majority of errors leading to false negatives are due to the the formation of new sub-entities which are then mentioned with other names. For example, when talking about weak acid in “the water becomes a weak acid. the water dissolves limestone” the weak acid is also considered to move to the limestone.

[Paragraph 51; Analysis]
The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities. To understand what the model actually does, we perform analysis of the model's behavior with respect to the input to understand what cues it is picking up on.

[Paragraph 52; Analysis ::: Gradient based Analysis]
One way to analyze the model is to compute model gradients with respect to input features BIBREF26, BIBREF25. Figure FIGREF37 shows that in this particular example, the most important model inputs are verbs possibly associated with the entity butter, in addition to the entity's mentions themselves. It further shows that the model learns to extract shallow clues of identifying actions exerted upon only the entity being tracked, regardless of other entities, by leveraging verb semantics.

[Paragraph 53; Analysis ::: Gradient based Analysis]
In an ideal scenario, we would want the model to track constituent entities by translating the “focus” to track their newly formed compositions with other entities, often aliased by other names like mixture, blend, paste etc. However, the low performance on such cases shown in Section SECREF5 gives further evidence that the model is not doing this.

[Paragraph 54; Analysis ::: Input Ablations]
We can study which inputs are important more directly by explicitly removing specific certain words from the input process paragraph and evaluating the performance of the resulting input under the current model setup. We mainly did experiments to examine the importance of: (i) verbs, and (ii) other ingredients.

[Paragraph 55; Analysis ::: Input Ablations]
Table TABREF40 presents these ablation studies. We only observe a minor performance drop from $84.59$ to $82.71$ (accuracy) when other ingredients are removed entirely. Removing verbs dropped the performance to $79.08$ and further omitting both leads to $77.79$. This shows the model’s dependence on verb semantics over tracking the other ingredients.

[Paragraph 56; Conclusion]
In this paper, we examined the capabilities of transformer networks for capturing entity state semantics. First, we show that the conventional framework of using the transformer networks is not rich enough to capture entity semantics in these cases. We then propose entity-centric ways to formulate richer transformer encoding of the process paragraph, guiding the self-attention in a target entity oriented way. This approach leads to significant performance improvements, but examining model performance more deeply, we conclude that these models still do not model the intermediate compositional entities and perform well by largely relying on surface entity mentions and verb semantics.

[Paragraph 57; Acknowledgments]
This work was partially supported by NSF Grant IIS-1814522 and an equipment grant from NVIDIA. The authors acknowledge the Texas Advanced Computing Center (TACC) at The University of Texas at Austin for providing HPC resources used to conduct this research. Results presented in this paper were obtained using the Chameleon testbed supported by the National Science Foundation. Thanks as well to the anonymous reviewers for their helpful comments.
```

Raw teacher response, attempt 1

```text
{
  "retained": ["c0:0:132:0", "c0:824:956:6", "c0:1090:1222:8", "c0:1223:1355:10", "c2:117:206:1", "c2:317:455:2", "c2:473:611:3", "c2:473:611:4", "c2:636:774:5", "c2:815:953:6", "c2:970:1108:8", "c2:970:1108:9", "c2:1450:1588:12"],
  "new": [
    {
      "claim": "The model does not significantly outperform the SOTA models in state change detection (Cat-1) for ProPara, but outperforms them for detecting the exact step of state change (Cat-2) based on verb semantics.",
      "section": "results",
      "span": {"start": 0, "end": 155}
    },
    {
      "claim": "The model suffers a loss of performance in the movement cases of state changes, attributed to the need for deeper compositional and implicit event tracking.",
      "section": "results",
      "span": {"start": 156, "end": 244}
    },
    {
      "claim": "The model's performance on challenging task cases suggests it may not be capturing deep reasoning about entities.",
      "section": "results",
      "span": {"start": 245, "end": 326}
    },
    {
      "claim": "Gradient-based analysis shows the model focuses on verbs associated with the entity butter and the entity's mentions, learning to extract shallow clues of actions exerted upon the tracked entity.",
      "section": "results",
      "span": {"start": 327, "end": 464}
    },
    {
      "claim": "The model does not track constituent entities by translating the focus to newly formed compositions with other entities, as evidenced by low performance on such cases.",
      "section": "results",
      "span": {"start": 465, "end": 560}
    },
    {
      "claim": "Ablation studies show the model's performance drops significantly when verbs are removed, indicating its heavy reliance on verb semantics over tracking other ingredients.",
      "section": "results",
      "span": {"start": 561, "end": 668}
    },
    {
      "claim": "The paper concludes that transformer networks, despite improvements, still do not model intermediate compositional entities and rely on surface entity mentions and verb semantics.",
      "section": "results",
      "span": {"start": 669, "end": 796}
    }
  ],
  "priority": [
    "c0:0:132:0",
    "c0:824:956:6",
    "c0:1090:1222:8",
    "c0:1223:1355:10",
    "c2:117:206:1",
    "c2:317:455:2",
    "c2:473:611:3",
    "c2:473:611:4",
    "c2:636:774:5",
    "c2:815:953:6",
    "c2:970:1108:8",
    "c2:970:1108:9",
    "c2:1450:1588:12",
    "new:0",
    "new:1",
    "new:2",
    "new:3",
    "new:4",
    "new:5",
    "new:6"
  ]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "retained",
    "reason": "unknown_or_duplicate_retained_id",
    "value": "c0:1223:1355:10"
  },
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model does not significantly outperform the SOTA models in state change detection (Cat-1) for ProPara, but outperforms them for detecting the exact step of state change (Cat-2) based on verb semantics.",
      "section": "results",
      "span": {
        "end": 155,
        "start": 0
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "c0:1223:1355:10"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  }
]
```

Raw teacher response, attempt 2

```text
{
  "retained": ["c0:0:132:0", "c0:824:956:6", "c0:1090:1222:8", "c0:1223:1355:10", "c2:117:206:1", "c2:317:455:2", "c2:473:611:3", "c2:473:611:4", "c2:636:774:5", "c2:815:953:6", "c2:970:1108:8", "c2:970:1108:9", "c2:1450:1588:12"],
  "new": [
    {
      "claim": "The model does not significantly outperform the SOTA models in state change detection (Cat-1), but outperforms them for detecting the exact step of state change (Cat-2), primarily based on verb semantics.",
      "section": "results",
      "span": {"start": 146, "end": 324}
    },
    {
      "claim": "The model suffers a loss of performance in the movement cases, owing to the fact that the movement cases require a deeper compositional and implicit event tracking.",
      "section": "results",
      "span": {"start": 325, "end": 503}
    },
    {
      "claim": "The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.",
      "section": "results",
      "span": {"start": 504, "end": 682}
    },
    {
      "claim": "The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.",
      "section": "results",
      "span": {"start": 504, "end": 682}
    },
    {
      "claim": "Figure FIGREF37 shows that in this particular example, the most important model inputs are verbs possibly associated with the entity butter, in addition to the entity's mentions themselves.",
      "section": "results",
      "span": {"start": 683, "end": 861}
    },
    {
      "claim": "The model learns to extract shallow clues of identifying actions exerted upon only the entity being tracked, regardless of other entities, by leveraging verb semantics.",
      "section": "results",
      "span": {"start": 683, "end": 861}
    },
    {
      "claim": "In an ideal scenario, we would want the model to track constituent entities by translating the “focus” to track their newly formed compositions with other entities, often aliased by other names like mixture, blend, paste etc.",
      "section": "results",
      "span": {"start": 862, "end": 1040}
    },
    {
      "claim": "The low performance on such cases shown in Section SECREF5 gives further evidence that the model is not doing this.",
      "section": "results",
      "span": {"start": 862, "end": 1040}
    },
    {
      "claim": "Table TABREF40 presents these ablation studies. We only observe a minor performance drop from $84.59$ to $82.71$ (accuracy) when other ingredients are removed entirely.",
      "section": "results",
      "span": {"start": 1041, "end": 1219}
    },
    {
      "claim": "Removing verbs dropped the performance to $79.08$ and further omitting both leads to $77.79$. This shows the model’s dependence on verb semantics over tracking the other ingredients.",
      "section": "results",
      "span": {"start": 1041, "end": 1219}
    },
    {
      "claim": "In this paper, we examined the capabilities of transformer networks for capturing entity state semantics. First, we show that the conventional framework of using the transformer networks is not rich enough to capture entity semantics in these cases.",
      "section": "results",
      "span": {"start": 1220, "end": 1400}
    },
    {
      "claim": "We then propose entity-centric ways to formulate richer transformer encoding of the process paragraph, guiding the self-attention in a target entity oriented way. This approach leads to significant performance improvements, but examining model performance more deeply, we conclude that these models still do not model the intermediate compositional entities and perform well by largely relying on surface entity mentions and verb semantics.",
      "section": "results",
      "span": {"start": 1220, "end": 1400}
    }
  ],
  "priority": ["c0:0:132:0", "c0:824:956:6", "c0:1090:1222:8", "c0:1223:1355:10", "c2:117:206:1", "c2:317:455:2", "c2:473:611:3", "c2:473:611:4", "c2:636:774:5", "c2:815:953:6", "c2:970:1108:8", "c2:970:1108:9", "c2:1450:1588:12", "new:0", "new:1", "new:2", "new:3", "new:4", "new:5", "new:6", "new:7", "new:8", "new:9", "new:10", "new:11"]
}
```

Rejected entries and reasons

```json
[
  {
    "entry": "retained",
    "reason": "unknown_or_duplicate_retained_id",
    "value": "c0:1223:1355:10"
  },
  {
    "entry": "new:0",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The model does not significantly outperform the SOTA models in state change detection (Cat-1), but outperforms them for detecting the exact step of state change (Cat-2), primarily based on verb semantics.",
      "section": "results",
      "span": {
        "end": 324,
        "start": 146
      }
    }
  },
  {
    "entry": "new:4",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Figure FIGREF37 shows that in this particular example, the most important model inputs are verbs possibly associated with the entity butter, in addition to the entity's mentions themselves.",
      "section": "results",
      "span": {
        "end": 861,
        "start": 683
      }
    }
  },
  {
    "entry": "new:7",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "The low performance on such cases shown in Section SECREF5 gives further evidence that the model is not doing this.",
      "section": "results",
      "span": {
        "end": 1040,
        "start": 862
      }
    }
  },
  {
    "entry": "new:8",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Table TABREF40 presents these ablation studies. We only observe a minor performance drop from $84.59$ to $82.71$ (accuracy) when other ingredients are removed entirely.",
      "section": "results",
      "span": {
        "end": 1219,
        "start": 1041
      }
    }
  },
  {
    "entry": "new:9",
    "reason": "claim number missing verbatim from its cited span",
    "value": {
      "claim": "Removing verbs dropped the performance to $79.08$ and further omitting both leads to $77.79$. This shows the model’s dependence on verb semantics over tracking the other ingredients.",
      "section": "results",
      "span": {
        "end": 1219,
        "start": 1041
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "c0:1223:1355:10"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:0"
  },
  {
    "entry": "new:3",
    "reason": "duplicate_claim",
    "value": {
      "claim": "The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.",
      "id": "c3:504:682:3",
      "quote": "ation (C), movement (M), and destruction (D), separately. Across the three state changes, the model suffers a loss of performance in the movement cases. This is owing to the fact",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 682,
        "start": 504
      }
    }
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:4"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:7"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:8"
  },
  {
    "entry": "priority",
    "reason": "priority_id_has_no_valid_fact",
    "value": "new:9"
  }
]
```

New accepted facts

```json
[
  {
    "fact": {
      "claim": "The model suffers a loss of performance in the movement cases, owing to the fact that the movement cases require a deeper compositional and implicit event tracking.",
      "id": "c3:325:503:1",
      "quote": "ct step of state change (Cat-2), primarily based on verb semantics. We do a finer-grained study in Table TABREF36 by breaking down the performance for the three state changes: cr",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 503,
        "start": 325
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.",
      "id": "c3:504:682:2",
      "quote": "ation (C), movement (M), and destruction (D), separately. Across the three state changes, the model suffers a loss of performance in the movement cases. This is owing to the fact",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 682,
        "start": 504
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "The model learns to extract shallow clues of identifying actions exerted upon only the entity being tracked, regardless of other entities, by leveraging verb semantics.",
      "id": "c3:683:861:5",
      "quote": "that the movement cases require a deeper compositional and implicit event tracking. Also, a majority of errors leading to false negatives are due to the the formation of new sub-",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 861,
        "start": 683
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "In an ideal scenario, we would want the model to track constituent entities by translating the “focus” to track their newly formed compositions with other entities, often aliased by other names like mixture, blend, paste etc.",
      "id": "c3:862:1040:6",
      "quote": "ntities which are then mentioned with other names. For example, when talking about weak acid in “the water becomes a weak acid. the water dissolves limestone” the weak acid is al",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 1040,
        "start": 862
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "In this paper, we examined the capabilities of transformer networks for capturing entity state semantics. First, we show that the conventional framework of using the transformer networks is not rich enough to capture entity semantics in these cases.",
      "id": "c3:1220:1400:10",
      "quote": " not be capturing deep reasoning about entities. To understand what the model actually does, we perform analysis of the model's behavior with respect to the input to understand wha",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 1400,
        "start": 1220
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  },
  {
    "fact": {
      "claim": "We then propose entity-centric ways to formulate richer transformer encoding of the process paragraph, guiding the self-attention in a target entity oriented way. This approach leads to significant performance improvements, but examining model performance more deeply, we conclude that these models still do not model the intermediate compositional entities and perform well by largely relying on surface entity mentions and verb semantics.",
      "id": "c3:1220:1400:11",
      "quote": " not be capturing deep reasoning about entities. To understand what the model actually does, we perform analysis of the model's behavior with respect to the input to understand wha",
      "section": "results",
      "span": {
        "chunk_index": 3,
        "end": 1400,
        "start": 1220
      }
    },
    "reason": "validated_span_and_numbers_then_fit_at_teacher_priority"
  }
]
```

Dropped facts and reasons

```json
[
  {
    "fact": {
      "claim": "The [CLS] token is used to encode information related to general entity-related semantics participating in the recipe (sentence priors).",
      "id": "c0:1223:1355:9",
      "quote": "allow context clues and do not form complex representations of intermediate entity or process state.\n\n[Paragraph 0; Introduction]\nTr",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1355,
        "start": 1223
      }
    },
    "reason": "omitted_by_teacher"
  },
  {
    "fact": {
      "claim": "The model GPT$_{indep}$ uses a single linear layer to learn sentence priors and entity priors independently, without strong interaction.",
      "id": "c0:1356:1488:10",
      "quote": "nsformer based pre-trained language models BIBREF0, BIBREF1, BIBREF2, BIBREF3, BIBREF4 have been shown to perform remarkably well on",
      "section": "method",
      "span": {
        "chunk_index": 0,
        "end": 1488,
        "start": 1356
      }
    },
    "reason": "omitted_by_teacher"
  }
]
```

Prior-state fallback `False`. Empty target `False`.

PROSE target, 683 stored tokens, 2280 combined tokens

```text
[Task]
- The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts.
[Method]
- The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage.
[Results]
- The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.
- The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.
- The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.
- The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.
- The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.
- The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.
- The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.
- The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.
- The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.
- Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.
- The model suffers a loss of performance in the movement cases, owing to the fact that the movement cases require a deeper compositional and implicit event tracking.
- The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.
- The model learns to extract shallow clues of identifying actions exerted upon only the entity being tracked, regardless of other entities, by leveraging verb semantics.
- In an ideal scenario, we would want the model to track constituent entities by translating the “focus” to track their newly formed compositions with other entities, often aliased by other names like mixture, blend, paste etc.
- In this paper, we examined the capabilities of transformer networks for capturing entity state semantics. First, we show that the conventional framework of using the transformer networks is not rich enough to capture entity semantics in these cases.
- We then propose entity-centric ways to formulate richer transformer encoding of the process paragraph, guiding the self-attention in a target entity oriented way. This approach leads to significant performance improvements, but examining model performance more deeply, we conclude that these models still do not model the intermediate compositional entities and perform well by largely relying on surface entity mentions and verb semantics.
```

JSON target, 668 stored tokens, 2295 combined tokens

```json
{"task":["The paper investigates how transformer-based models form entity representations and what these representations capture in procedural texts."],"method":["The paper introduces the concept of post-conditioning, where the transformer runs with no knowledge of which entity or entities we are going to make predictions on, but we only condition on the target entity after the transformer stage."],"results":["The paper achieves state-of-the-art results on both the Recipes and ProPara datasets using a unidirectional GPT-based architecture.","The model forms target-specific representations for all process tokens using the left-to-right unidirectional transformer architecture, unlike using self-attention only at the end of the process to extract entity-specific information.","The 'no ingredient' baseline (w/o ing.) achieves decent overall accuracy with a higher drop in UR compared to CR, indicating the model can pick up generic indicators to guess ingredient presence or absence.","The 'no context' model (w/o context) performs surprisingly well, nearly as well as the first occurrence baseline, by recognizing words like verbs or nouns that indicate ingredient usage.","The model can often recognize words like verbs (e.g., add) or nouns (e.g., mixture) that indicate many ingredients are being used, enabling performance without tracking specific entities.","The proposed models are adapted to the structured prediction framework for the ProPara dataset, capturing creation, movement, existence, destruction, and non-existence of entities.","The structured document level, entity first ET$_{GPT}$ and ET$_{BERT}$ models achieve state-of-the-art results on the sentence level task for the ProPara dataset.","The ET$_{GPT}$ model is able to capture document level structural information effectively, as demonstrated by its high performance on the ProPara dataset.","The structural constraints from the CRF also aid in making better predictions, as shown by the model's ability to predict the entire state change correctly in a complex process example.","Incorporating external data into the transformer models leads to major improvements in overall performance, particularly in combined recall, due to better understanding of verb semantics and specific ingredients forming part of intermediate compositions.","The model suffers a loss of performance in the movement cases, owing to the fact that the movement cases require a deeper compositional and implicit event tracking.","The model's performance on these challenging task cases suggests that even though it outperforms baselines, it may not be capturing deep reasoning about entities.","The model learns to extract shallow clues of identifying actions exerted upon only the entity being tracked, regardless of other entities, by leveraging verb semantics.","In an ideal scenario, we would want the model to track constituent entities by translating the “focus” to track their newly formed compositions with other entities, often aliased by other names like mixture, blend, paste etc.","In this paper, we examined the capabilities of transformer networks for capturing entity state semantics. First, we show that the conventional framework of using the transformer networks is not rich enough to capture entity semantics in these cases.","We then propose entity-centric ways to formulate richer transformer encoding of the process paragraph, guiding the self-attention in a target entity oriented way. This approach leads to significant performance improvements, but examining model performance more deeply, we conclude that these models still do not model the intermediate compositional entities and perform well by largely relying on surface entity mentions and verb semantics."]}
```

