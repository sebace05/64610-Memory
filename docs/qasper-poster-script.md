# PABLO poster presentation

Five minutes of presentation and two minutes of Q&A.

## Layout and handoffs

Follow the poster from left to right. Introduce the question and method on the left, point to the example and chart in the center, and explain the comparison and conclusion on the right.

| Time | Point to | Three presenters | Two presenters |
| --- | --- | --- | --- |
| 0:00–1:30 | Sections 1–2, project question and pipeline | A | A |
| 1:30–2:45 | Sections 3–4, example notes and chart | B | A |
| 2:45–4:20 | Section 5, compare the two training setups | C | B |
| 4:20–5:00 | Section 6, answer the research question | C | B |
| 5:00–7:00 | Q&A | A fields methods, B scoring, C interpretation | A fields methods and scores, B interpretation |

## Read-aloud script

### 0:00–1:30 · Project question and method

“Imagine reading a research paper, making a short notebook, and only then finding out what questions you need to answer. Would you rather have prose notes or structured JSON if both had the same token limit?

That’s what we tested with PABLO. The writer reads a QASPER paper in chunks. At each step, it sees the new chunk and its previous notebook and writes the next notebook. We cap the saved note at 512, 1,024, or 2,048 tokens. JSON keys and punctuation count toward the cap. The writer never sees the questions. Only the reader gets a question, along with the final note.

Both roles use fine-tuned Qwen. Within each test condition, the same writer produces notes in either format and the same reader answers from both. We tested 15 distinct questions across seven held-out papers. The chart averages word-overlap F1 on the eight answerable questions. We scored abstention separately on the other seven.”

### 1:30–2:45 · Example notes and main chart

“Here’s what the two formats look like. In this example, both notes record how often evaluators preferred the tuned PG-net summaries: 49 percent on one dataset and 41 percent on the other. Prose puts the result in a sentence. JSON puts the dataset names and percentages in labeled fields.

This chart shows the writer and reader trained for each budget. At 1,024 tokens, JSON scored about 55 F1 points out of 100 and prose about 25. JSON also led at 512. At 2,048, both scored about 49.

Those bars show what happened when the models were trained for the limit they were tested at. We also wanted to know what happens when we change the limit and keep the models the same.”

### 2:45–4:20 · What the comparison tells us

“For our second comparison, we used the same writer and reader originally trained for 2,048-token notes. We gave the writer a smaller limit and asked it to write fresh notes. The reader stayed the same.

With that pair, both formats improved as we gave the writer more room. Their scores stayed within about three F1 points at every limit.

The most revealing comparison is at 512 tokens. With the models trained for 2,048, prose was ahead. With the models trained for 512, JSON was ahead. The test limit was 512 in both cases.

At 1,024 we saw another change. JSON led by two points with the 2,048-token models and almost 30 points with the models trained for 1,024. That gap widened in both directions: JSON improved, and prose fell. So knowing the notebook limit alone was insufficient to predict which format would score higher.”

### 4:20–5:00 · Conclusion

“Our answer is that the format ranking depended on how we trained the writer and reader. In this pilot, JSON led at the shorter limits when we trained both models for those limits.

We also reviewed the short notes. Both formats preserved enough evidence for the same subset of questions. To test why their answers still differed, we’d give the same tuned reader the same verified facts in prose and JSON. A larger evaluation on unseen papers would tell us whether the short-budget result holds.”

## Two-minute Q&A

Plan for two questions. Give the result in the first sentence and leave room for a follow-up.

- **Did JSON win overall?** In the budget-trained pilot JSON led at 512 and 1,024 tokens. At 512, the 2,048-trained pair favored prose under the same cap. The shared 2,048-token pair scored nearly the same in both formats.
- **What did you keep fixed?** Within each comparison, we held the papers, questions, token allowance, and writer and reader checkpoints fixed across formats. Both writers took source chunks of up to 2,048 tokens. Across the two training setups, both adapters and some training examples changed.
- **What does the big F1 gap mean?** F1 measures word overlap with reference answers, with partial credit for partial matches. At 1,024, budget-specific training raised JSON F1 from 41.7 to 54.7 and lowered prose from 39.7 to 24.9. The mean is over eight answerable questions, so it is a pilot estimate.
- **Can you tell if the JSON structure helped?** We compared notes the writers generated independently, so their wording and organization could differ. Our review found that both formats supported the same subset of questions. A direct format test would use the same facts with the same tuned reader.
- **Why compare at equal token caps?** Tokens approximate how much text the model can store. Both formats pay for every stored token. Equal caps allow the actual note lengths to differ.
- **What would you run next?** Freeze the 1,024-token writer and reader, then run both notebook formats on more unseen papers. Report the paired F1 difference with an interval that resamples whole papers.

[Fixed-checkpoint results](qasper-reader-new-writer-v2.md#final-note-budget-test) · [Budget-trained results](qasper-budget-retrained-v1.md#results)
