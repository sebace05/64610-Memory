# QASPER paper 1906.08593

Public block 5 · 2 source chunks · [Exact data and annotations](c51c7ae22cf7ea.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/c51c7ae22cf7ea.md)

## Questions

<a name="q-e57ea6390f796b88ab34da666c6576609db900eb9d0d9b24"></a>

### On which tasks do they test their conflict method?

Question ID `e57ea6390f796b88ab34da666c6576609db900eb9d0d9b24`

<details><summary>References and reader answers</summary>

**Accepted references**

- Task 1: Quora Duplicate Question Pair Detection, Task 2: Ranking questions
- Quora Duplicate Question Pair Detection, Ranking questions in Bing's People Also Ask

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | Bing’s People Also Ask task | 35.29 |
| 512 original reader, JSON | Quora duplicate detection, Bing People Also Ask ranking | 70.00 |
| 1,024 original reader, paragraphs | Quora Duplicate Question Pair Detection and ranking Bing’s People Also Ask questions | 83.33 |
| 1,024 original reader, JSON | Quora Duplicate Detection and Bing People Also Ask | 60.00 |
| 2,048 original reader, paragraphs | Quora Duplicate Question Detection and Bing’s People Also Ask ranking. | 72.73 |
| 2,048 original reader, JSON | Quora Duplicate Detection | 42.86 |
| 1,024 selected reader, paragraphs | Quora Duplicate Question Pair Detection | 62.50 |
| 1,024 selected reader, JSON | Quora Duplicate Question Pair Detection | 62.50 |
| Full paper, 1024 reader | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask | 96.00 |
| Full paper, 1024 selected reader | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask | 96.00 |
| Full paper, 2048 reader | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask | 96.00 |
| Full paper, 512 reader | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask | 96.00 |
| Full paper, stock reader | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask. | 96.00 |
| stock recent text | Quora Duplicate Question Pair Detection and Ranking questions in Bing's People Also Ask. | 96.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Quora Duplicate Detection and Bing People Also Ask. | 60.00 |
| stock json | Quora duplicate detection and Bing People Also Ask. | 60.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> Task 1: Quora Duplicate Question Pair Detection

> Task 2: Ranking questions in Bing's People Also Ask

**Annotation 2** · text

> Task 1: Quora Duplicate Question Pair Detection

> Task 2: Ranking questions in Bing's People Also Ask

</details>

## Notebook history

### Update 1 of 2

<details><summary>Source passage 1</summary>

> Introduction
> Modelling the relationship between sequences is extremely significant in most retrieval or classification problems involving two sequences. Traditionally, in Siamese networks, Hadamard product or concatenation have been used to fuse two vector representations of two input sequences to form a final representation for tasks like semantic similarity, passage retrieval. This representation, subsequently, has been used to compute similarity scores which has been used in a variety of training objectives like margin loss for ranking or cross-entropy error in classification.
> We have also witnessed word or phrase level similarity to create alignment matrices between two sequences BIBREF0 , BIBREF1 . These alignment matrices has proved to be very useful to model the relationship between two word representations as well fuse the relevant information of one sequence into another. Empirical evidences have shown this alignment procedures have significantly performed better then simple concatenation or element-wise multiplication, especially for long sentences or paragraphs.
> Attention works on creating neural alignment matrix using learnt weights without pre-computing alignment matrix and using them as features. The main objective of any attentive or alignment process is to look for matching words or phrases between two sequences and assign a high weight to the most similar pairs and vice-versa. The notion of matching or similarity maybe not semantic similarity but based on whatever task we have at hand. For example, for a task that requires capturing semantic similarity between two sequences like "how rich is tom cruise" and "how much wealth does tom cruise have", an attentive model shall discover the high similarity between "rich" and "wealthy" and assign a high weight value to the pair. Likewise, for a different task like question answering, a word "long" in a question like "how long does it take to recover from a mild fever" might be aligned with the phrase "a week" from the candidate answer "it takes almost a week to recover fully from a fever". Thus, attention significantly aids in better understanding the relevance of a similar user query in a similar measurement task or a candidate answer in a question answering task. The final prediction score is dependent on how well the relationship between two sequences are modeled and established.
> The general process of matching one sequence with another through attention includes computing the alignment matrix containing weight value between every pair of word representations belonging to both of the sequences. Subsequently, softmax function is applied on all the elements of one of the two dimensions of the matrix to represent the matching probabilities of all the word of a sequence with respect to one particular word in the other sequence.
> Since attention always looks for matching word representations, it operates under the assumption that there is always a match to be found inside the sequences. We provide a theoretical limitation to it and propose another technique called conflict that looks for contrasting relationship between words in two sequences. We empirically verify that our proposed conflict mechanism combined with attention can outperform the performance of attention working solely.
> Related Work
> Bahdanau et al. BIBREF2 introduced attention first in neural machine translation. It used a feed-forward network over addition of encoder and decoder states to compute alignment score. Our work is very similar to this except we use element wise difference instead of addition to build our conflict function. BIBREF3 came up with a scaled dot-product attention in their Transformer model which is fast and memory-efficient. Due to the scaling factor, it didn't have the issue of gradients zeroing out. On the other hand, BIBREF4 has experimented with global and local attention based on the how many hidden states the attention function takes into account. Their experiments have revolved around three attention functions - dot, concat and general. Their findings include that dot product works best for global attention. Our work also belongs to the global attention family as we consider all the hidden states of the sequence.
> Attention has been widely used in pair-classification problems like natural language inference. Wang et al. BIBREF5 introduced BIMPM which matched one sequence with another in four different fashion but one single matching function which they used as cosine. Liu et al. BIBREF6 proposed SAN for language inference which also used dot-product attention between the sequences.
> Summarizing, attention has helped in achieving state-of-the-art results in NLI and QA. Prior work in attention has been mostly in similarity based approaches while our work focuses on non-matching sequences.
> How attention works
> Let us consider that we have two sequences INLINEFORM0 and INLINEFORM1 each with M and N words respectively. The objective of attention is two-fold: compute alignment scores (or weight) between every word representation pairs from INLINEFORM2 and INLINEFORM3 and fuse the matching information of INLINEFORM4 with INLINEFORM5 thus computing a new representation of INLINEFORM6 conditioned on INLINEFORM7 .
> The word representations that attention operates on can be either embeddings like GloVe or hidden states from any recurrent neural network. We denote these representations as u = INLINEFORM0 and v = INLINEFORM1 . We provide a mathematical working of how a general attention mechanism works between two sequences, followed by a explanation in words: DISPLAYFORM0
> Explanation: Both are sequences are non-linearly projected into two different spaces (eqn.1) and each word representation in INLINEFORM0 is matched with that in INLINEFORM1 by computing a dot-product (eqn.2). INLINEFORM2 is a M X N matrix that stores the alignment scores between word INLINEFORM3 and INLINEFORM4 (eqn.2). Since, the scores are not normalized, a softmax function is applied on each row to convert them to probabilities (eqn. 3). Thus, each row contains relative importance of words in INLINEFORM5 to a particular word INLINEFORM6 . Weighted sum of INLINEFORM7 is taken (eqn. 4) and fused with the word representation INLINEFORM8 using concatenation (eqn.5).
> Limits of using only Attention
> Attention operates by using dot product or sometimes addition followed by linear projection to a scalar which models the similarity between two vectors. Subsequently, softmax is applied which gives high probabilities to most matching word representations. This assumes that there is some highly matched word pairs already existing and high scores will be assigned to them. Given a vector INLINEFORM0 =( INLINEFORM1 ,..., INLINEFORM2 ) on which softmax function is applied, each INLINEFORM3 INLINEFORM4 (0, 1). It is observable that the average value of INLINEFORM5 is always INLINEFORM6 . In other words, it is impossible to produce a vector having all INLINEFORM7 &lt; INLINEFORM8 when two sequences have no matching at all.
> In cases, where one or more word pairs from two different sequences are highly dissimilar, it is impossible to assign a very low probability to it without increasing the probability of some other pair somewhere else since INLINEFORM0 = 1.
> For example, when we consider two sequences "height of tom cruise" and "age of sun", while computing the attention weights between the word "height" and all the words in the second sequence it can be observed that their no matching word in the latter. In this case, a standard dot-product based attention with softmax won't be able to produce weights which is below 0.33 (=1/3) for all the words in the second sequence with respect to the word "height" in the first sequence.
> Conflict model
> We propose a different mechanism that does the opposite of what attention does that is computing how much two sequences repel each other. This works very similar to how attention works but inversely.
> We demonstrate a general model but we also realize that there can be other variants of it which may be worked out to perform better. Our approach consists of using element wise difference between two vectors followed by a linear transformation to produce a scalar weight. The remaining of the process acts similar to how attention works. Mathematically, we can express it as: DISPLAYFORM0
> where INLINEFORM0 INLINEFORM1 INLINEFORM2 is a parameter that we introduce to provide a weight for the pair. The two word representations INLINEFORM3 and INLINEFORM4 are projected to a space where their element wise difference can be used to model their dissimilarity and softmax applied on them can produce high probability to more dissimilar word pairs.
> It is good to note that conflict suffers from the same limitation that attention suffers from. This is when a pair of sentences are highly matching especially with multiple associations. But when the two methods work together, each compensates for the other's shortcomings.
> Combination of attention and conflict
> We used two weighted representations of INLINEFORM0 using weights of attention and conflict as computed in Eqn. (4) and (8) respectively. Our final representation of a word representation INLINEFORM1 conditioned on INLINEFORM2 can be expressed as: DISPLAYFORM0
> where A and C denote that they are from attention and conflict models respectively.
> Relation to Multi-Head attention
> Multi-head attention, as introduced in BIBREF3 , computes multiple identical attention mechanism parallelly on multiple linear projections of same inputs. The parameters of each attention and projections are different in each head. Finally, they concatenate all the attentions which is similar to how we concatenate conflict and attention. However, they use dot-product to compute each of the attention.
> Our combined model that contains both attention and conflict can be thought of as a 2-head attention model but both heads are different. Our conflict head explicitly captures difference between the inputs.
> Visualizing attention and conflict
> We observe how our conflict model learns the dissimilarities between word representations. We achieve that by visualizing the heatmap of the weight matrix INLINEFORM0 for both attention and conflict from eqns. (3) and (8). While attention successfully learns the alignments, conflict matrix also shows that our approach models the contradicting associations like "animal" and "lake" or "australia" and "world". These two associations are the unique pairs which are instrumental in determining that the two queries are not similar.
> The model
> We create two models both of which constitutes of three main parts: encoder, interaction and classifier and take two sequences as input. Except interaction, all the other parts are exactly

</details>

<details><summary>512 tokens · Paragraphs · 414 stored · 1 attempt(s) · accepted</summary>

> Modelling relationships between sequences is crucial in tasks like semantic similarity and passage retrieval. Traditional methods such as concatenation or Hadamard product fuse sequence representations, but they often fail to capture nuanced alignments—especially in long texts. Alignment matrices, which map word-level correspondences, have proven more effective, particularly when pre-computed. Attention mechanisms automate this by learning alignment weights through neural networks, assigning high scores to similar word pairs. For instance, "rich" and "wealthy" are matched in queries about Tom Cruise’s wealth, while "long" aligns with "a week" in a question about fever recovery. These weights are derived via dot products or additions, then normalized with softmax, producing probabilities that sum to one per row. This forces every word pair to have a non-zero weight, limiting attention’s ability to detect complete mismatches—such as between "height of Tom Cruise" and "age of Sun"—where no meaningful alignment exists. In such cases, all weights for a given word must average above 0.33, preventing true dissimilarity detection.
>
> To address this, we introduce a conflict model that measures dissimilarity instead of similarity. It computes element-wise differences between word representations, projects them, and applies softmax to assign high weights to mismatched pairs. This allows the model to detect contradictions like "animal" and "lake" or "Australia" and "world," which signal non-similarity. Like attention, conflict suffers when sequences are highly aligned, but together they compensate: attention captures matches, conflict highlights mismatches. The combined representation fuses both outputs using weighted sums, improving overall performance. Structurally, the model includes an encoder, interaction layer (with attention and conflict heads), and a classifier. While multi-head attention uses multiple dot-product heads, our approach uses two distinct heads—one for alignment, one for conflict—offering a more balanced view of sequence relationships. Visualizations of the attention and conflict heatmaps confirm that conflict effectively identifies contradictory pairs, enabling better discrimination between similar and dissimilar sequences.

</details>

<details><summary>512 tokens · JSON · 288 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights between word pairs via dot-product, applies softmax to normalize scores, and fuses matched information using weighted sum; assumes matching exists and cannot assign low weights to dissimilar pairs.",
  "combination": "fuses attention and conflict outputs using weighted representations; improves performance by capturing both matching and contrasting relationships between sequences.",
  "conflict": "models dissimilarity by computing element-wise difference between word representations, followed by linear transformation and softmax; assigns high weights to mismatched pairs; suffers same limitation as attention when sequences are highly similar.",
  "limitations": "attention cannot assign weights below 1/3 to all pairs when no matches exist; conflict has same limitation in high-similarity cases; both fail when sequences have no semantic overlap.",
  "model_structure": "encoder, interaction (attention + conflict), classifier; interaction computes dual representations from two sequences",
  "relation_to_multihead": "similar to 2-head attention: two distinct heads (attention and conflict) with different projections, concatenated outputs; conflict head explicitly captures dissimilarity",
  "use_cases": "semantic similarity, passage retrieval, question answering; attention finds matching terms (e.g., 'rich' ↔ 'wealth'), conflict detects contradictions (e.g., 'animal' ↔ 'lake')",
  "visualization": "heatmaps show attention (alignments) and conflict (dissimilarities); conflict highlights unique contradictory pairs (e.g., 'australia' vs 'world') that indicate non-similarity"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 525 stored · 1 attempt(s) · accepted</summary>

> Modelling relationships between sequences is crucial in tasks like semantic similarity and passage retrieval. Traditional methods such as concatenation or Hadamard product fuse sequence representations, but they often fail to capture nuanced alignments—especially in long texts. Alignment matrices, which map word-level correspondences, have proven more effective than simple fusion, particularly for complex or lengthy sequences. Attention mechanisms automate this process by learning alignment weights through neural computation, assigning high scores to similar word pairs. For instance, in comparing "how rich is tom cruise" and "how much wealth does tom cruise have," attention identifies the semantic match between "rich" and "wealthy." Similarly, in question answering, "long" in a query may align with "a week" in a candidate answer, improving relevance detection.
>
> Attention computes a matrix of pairwise scores using dot products or additions, then applies softmax to normalize these into probabilities. This results in a weighted average of one sequence’s representations, conditioned on the other. However, attention assumes that matching pairs always exist. Due to the softmax constraint, it's mathematically impossible to assign low weights to all word pairs when no matches exist—such as between "height of tom cruise" and "age of sun." In such cases, every row must have an average of 1/3, meaning at least one weight exceeds 0.33. This limitation highlights a blind spot in purely attention-based models.
>
> To address this, a conflict model is proposed that instead of seeking matches, identifies dissimilarities between sequences. It computes element-wise differences between word representations, projects them into a shared space, and applies softmax to highlight mismatched pairs. This allows the model to detect contradictions—like "animal" and "lake" or "australia" and "world"—which are critical in determining non-similarity. While conflict shares the same softmax limitation when sequences are highly aligned, it compensates for attention’s shortcomings by capturing negative associations.
>
> The combined model fuses both attention and conflict outputs using weighted sums, creating a richer representation of sequence relationships. This dual approach outperforms attention alone, especially in cases where semantic similarity is absent or contradicted. Structurally, the model consists of an encoder, an interaction layer (combining attention and conflict), and a classifier. The interaction layer mirrors multi-head attention in design—using parallel projections and concatenation—but differs by including a conflict head that explicitly models dissimilarity. Visualizations of attention and conflict heatmaps show that while attention highlights matches, conflict reveals key contradictions that drive accurate classification. Together, they provide a more complete picture of sequence relationships.

</details>

<details><summary>1,024 tokens · JSON · 431 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights between word pairs using dot product or addition, applies softmax to normalize scores into probabilities, and fuses matched information via weighted sum and concatenation; assumes matching exists between sequences, assigns high weights to similar word pairs, and cannot produce low weights for all pairs when no match exists.",
  "combination": "fuses attention and conflict outputs using weighted representations; improves performance by compensating for each other's shortcomings; final representation is a concatenation of attention and conflict-based weighted sums.",
  "conflict": "models dissimilarity between word pairs using element-wise difference of projections, followed by linear transformation and softmax; assigns high weights to dissimilar pairs, learns contrasting relationships like 'animal' vs 'lake' or 'australia' vs 'world'; suffers same limitation as attention when sequences are highly similar.",
  "how_it_works": "two sequences are projected into different spaces, alignment scores computed via dot product or difference, softmax applied per row to get match/dissimilarity probabilities, weighted sum of representations is formed and fused with original via concatenation.",
  "limitations": "attention cannot assign low probabilities to all word pairs when no match exists (e.g., 'height' vs 'age of sun'); due to softmax constraints, average weight is always 1/3; conflict shares same limitation in highly matching cases.",
  "model_structure": "three components: encoder, interaction (attention + conflict), classifier; takes two sequences as input; interaction layer computes both attention and conflict weights and fuses them into a final representation.",
  "relation_to_multi_head_attention": "similar to multi-head attention in that both use multiple parallel mechanisms (attention and conflict) and concatenate outputs; differs by using element-wise difference in conflict head to explicitly capture dissimilarity instead of dot-product.",
  "use_cases": "semantic similarity, passage retrieval, question answering; attention finds semantic matches (e.g., 'rich' ↔ 'wealthy'), conflict detects contradictions (e.g., 'long' ↔ 'a week')",
  "visualizations": "heatmaps of attention and conflict matrices show alignment and contradiction patterns; attention highlights matching pairs; conflict highlights non-matching, contrasting pairs that indicate sequence dissimilarity."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 495 stored · 1 attempt(s) · accepted</summary>

> Modelling relationships between sequences is crucial in tasks like semantic similarity and passage retrieval. Traditional methods such as concatenation or Hadamard product fuse sequence representations, but they often fail to capture nuanced alignments—especially in long texts. Alignment matrices, which map word-level correspondences, have proven more effective, particularly when pre-computed based on word or phrase similarity. Attention mechanisms automate this process by learning alignment weights through neural computation, assigning high scores to matching word pairs. For instance, in comparing "how rich is tom cruise" and "how much wealth does tom cruise have," attention identifies the semantic match between "rich" and "wealth." Similarly, in question answering, "long" in a query may align with "a week" in a candidate answer, improving relevance detection.
>
> Attention computes a matrix of pairwise scores using dot products or additions, then applies softmax to normalize scores per row, turning them into probabilities. These probabilities are used to weight and fuse representations, creating a new, context-aware vector. However, attention assumes matching always exists and cannot assign low weights to all pairs when no matches exist. For example, in "height of tom cruise" versus "age of sun," no meaningful alignment exists, yet softmax forces at least one weight to be above 1/3, violating the assumption of dissimilarity. To address this, a conflict model is proposed that instead measures dissimilarity by computing element-wise differences between word representations. This model assigns high weights to mismatched pairs, capturing contradictions like "animal" and "lake" or "australia" and "world," which are key in determining non-similarity.
>
> The conflict model uses a linear transformation of differences to generate scalar scores, followed by softmax, enabling it to highlight divergent word pairs. Like attention, it faces limitations when sequences are highly similar, but together, the two mechanisms compensate: attention captures matches, conflict highlights mismatches. Their combined output is a weighted fusion of both representations, improving overall performance. This dual approach resembles multi-head attention, where multiple projections are processed in parallel. However, unlike standard multi-head attention that uses dot-product, our model includes a distinct conflict head that explicitly models divergence. Visualizations of attention and conflict heatmaps show that while attention highlights alignments, conflict reveals critical contradictions that drive accurate classification. The full model consists of an encoder, an interaction layer combining attention and conflict, and a classifier, all processing two input sequences to produce a final decision.

</details>

<details><summary>2,048 tokens · JSON · 357 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights between word pairs using dot product or addition, applies softmax to normalize scores into probabilities, and fuses matched information via weighted sum and concatenation; assumes matching exists and cannot assign low weights to all pairs when no matches exist.",
  "combination": "fuses attention and conflict outputs using weighted representations; improves performance by capturing both matching and contrasting relationships between sequences.",
  "comparison_to_multi_head": "like multi-head attention, combines multiple projections; differs by having two distinct heads (attention and conflict) with different objectives, where conflict explicitly captures dissimilarity.",
  "conflict": "models dissimilarity between word pairs using element-wise difference and linear projection, applies softmax to assign high weights to dissimilar pairs; suffers same limitation as attention when sequences are highly similar but complements it by capturing non-matching relationships.",
  "limitations": "attention cannot assign all weights below 1/3 when no word pairs match (e.g., 'height of tom cruise' vs 'age of sun'); conflict shares this limitation in highly similar cases but offsets attention's blind spots.",
  "model_structure": "three-part architecture: encoder, interaction (uses attention and conflict heads), classifier; interaction layer computes both alignment and dissimilarity scores.",
  "performance": "outperforms attention alone by modeling both matching and non-matching relationships, especially in long sequences or tasks requiring contrast detection.",
  "use_cases": "semantic similarity (e.g., 'rich' ↔ 'wealthy'), question answering (e.g., 'how long' ↔ 'a week'), and retrieval tasks where relevance is based on matching or contrasting phrases.",
  "visualizations": "heatmaps show attention aligning similar words and conflict highlighting contradictory pairs (e.g., 'animal' vs 'lake', 'australia' vs 'world') to indicate non-similarity."
}
~~~~

</details>

### Update 2 of 2

<details><summary>Source passage 2</summary>

> identical between the two models. The encoder is shared among the sequences simply uses two stacked GRU layers. The interaction part consists of only attention for one model while for the another one it consists of attention and conflict combined as shown in (eqn.11) . The classifier part is simply stacked fully-connected layers. Figure 3 shows a block diagram of how our model looks like.
> Task 1: Quora Duplicate Question Pair Detection
> The dataset includes pairs of questions labelled as 1 or 0 depending on whether a pair is duplicate or not respectively. This is a popular pair-level classification task on which extensive work has already been done before like BIBREF7 , BIBREF8 . For this task, we make the output layer of our model to predict two probabilities for non-duplicate and duplicate. We sample the data from the original dataset so that it contains equal positive and negative classes. Original dataset has some class imbalance but for sake simplicity we don't consider it. The final data that we use has roughly 400,000 question pairs and we split this data into train and test using 8:2 ratio.
> We train all our models for roughly 2 epochs with a batch size of 64. We use a hidden dimension of 150 throughout the model. The embedding layer uses ELMO BIBREF9 which has proven to be very useful in various downstream language understanding tasks. Our FC layers consists of four dense layers with INLINEFORM0 activation after each layer. The dropout rate is kept as 0.2 for every recurrent and FC linear layers. We use Adam optimizer in our experiment with epsilon=1e-8, beta=0.9 and learning rate=1e-3.
> Task 2: Ranking questions in Bing's People Also Ask
> People Also Ask is a feature in Bing search result page where related questions are recommended to the user. User may click on a question to view the answer. Clicking is a positive feedback that shows user's interest in the question. We use this click logs to build a question classifier using the same model in Figure 3. The problem statement is very similar to BIBREF10 where they use logistic regression to predict whether an user would click on ad. Our goal is to classify if a question is potential high-click question or not for a given query. For this, we first create a labelled data set using the click logs where any question having CTR lower than 0.3 is labelled as 0 and a question having CTR more than 0.7 as 1.
> Our final data resembles that of a pair-level classifier, as in Task 1, where user query and candidate questions are input. With these data set, we train a binary classifier to detect high-click and low-click questions.
> Quantitative Analysis
> For both tasks, we compute classification accuracy using three model variants and report the results in Table 1 and Table 2. We observe that model with both attention and conflict combined gives the best results.
> We also show the training loss curve for both the models having attention and attention combined with conflict respectively. Figure 4 and 5 shows these curves for Task 1 and Task 2 respectively. The curves are smoothed using moving average having an window size of 8. We notice that the conflict model has much steeper slope and converges to a much better minima in both the tasks. It can also be noticed that in the training procedure for the model which has both attention and conflict, the updates are much smoother.
> Qualitative Comparison
> We also show qualitative results where we can observe that our model with attention and conflict combined does better on cases where pairs are non-duplicate and has very small difference. We have observed that the conflict model is very sensitive to even minor differences and compensates in such cases where attention poses high bias towards similarities already there in the sequences.
> Sequence 1: What are the best ways to learn French ?
> Sequence 2: How do I learn french genders ?
> Attention only: 1
> Attention+Conflict: 0
> Ground Truth: 0
> Sequence 1: How do I prevent breast cancer ?
> Sequence 2: Is breast cancer preventable ?
> Attention only: 1
> Attention+Conflict: 0
> Ground Truth: 0
> We provide two examples with predictions from the models with only attention and combination of attention and conflict. Each example is accompanied by the ground truth in our data.
> Analyzing the gains
> We analyzed the gains in Task 1 which we get from the attention-conflict model in order to ensure that they are not due to randomness in weight initialization or simply additional parameters. We particularly focused on the examples which were incorrectly marked in attention model but correctly in attention-conflict model. We saw that 70% of those cases are the ones where the pair was incorrectly marked as duplicate in the previous model but our combined model correctly marked them as non-duplicate.
> Conclusion
> In this work, we highlighted the limits of attention especially in cases where two sequences have a contradicting relationship based on the task it performs. To alleviate this problem and further improve the performance, we propose a conflict mechanism that tries to capture how two sequences repel each other. This acts like the inverse of attention and, empirically, we show that how conflict and attention together can improve the performance.
> Future research work should be based on alternative design of conflict mechanism using other difference operators other than element wise difference which we use.

</details>

<details><summary>512 tokens · Paragraphs · 433 stored · 1 attempt(s) · accepted</summary>

> Modelling sequence relationships is essential for tasks like duplicate question detection and question ranking. Traditional attention mechanisms capture word-level similarities by learning alignment weights via dot products and softmax, assigning high scores to matching word pairs. However, they struggle to detect contradictions—such as between "height of Tom Cruise" and "age of Sun"—where no meaningful alignment exists, as all weights must remain above zero. To address this, we introduce a conflict model that measures dissimilarity by computing element-wise differences between word representations, projecting them, and applying softmax to highlight mismatched pairs. This enables detection of contradictory pairs like "animal" and "lake" or "Australia" and "world", which signal non-similarity.
>
> The model uses a shared encoder with two stacked GRU layers and an interaction layer. One variant uses only attention, while the other combines attention and conflict in a single interaction head. Both models end with stacked fully-connected layers using ReLU activation, dropout of 0.2, and Adam optimization (learning rate 1e-3, epsilon 1e-8). For training, we use 400,000 question pairs from Quora, balanced to 50% positive and negative classes, split 8:2 for train-test. In Bing’s People Also Ask task, we classify high-click questions using CTR thresholds (0.3 and 0.7), treating query and candidate as input pairs.
>
> Quantitative results show that the combined attention-conflict model outperforms both standalone models, achieving higher accuracy in both tasks. Training curves reveal that the conflict component converges faster and reaches a lower loss, with smoother updates when both mechanisms are active. Qualitatively, the combined model correctly identifies non-duplicate pairs with subtle differences—such as "best ways to learn French" vs. "how to learn French genders"—where attention falsely predicts similarity. In 70% of such cases, the attention-only model mislabels pairs as duplicates. The conflict mechanism acts as a corrective force, detecting minor discrepancies and reducing bias toward similarity. Future work will explore alternative difference operators to improve conflict detection.

</details>

<details><summary>512 tokens · JSON · 397 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights via dot-product, applies softmax, and fuses matched info using weighted sum; assumes matching exists, cannot assign low weights to dissimilar pairs",
  "combination": "fuses attention and conflict outputs using weighted representations; improves performance by capturing both matching and contrasting relationships; outperforms attention-only in non-duplicate, low-difference cases",
  "conflict": "models dissimilarity via element-wise difference and linear transformation, assigns high weights to mismatched pairs; sensitive to minor differences, compensates for attention's bias toward similarity",
  "future_work": "design alternative conflict mechanisms using non-element-wise difference operators",
  "limitations": "attention fails when sequences contradict or have no semantic overlap; conflict has same limitation in high-similarity cases; both fail without semantic alignment",
  "model_structure": "shared encoder (two stacked GRUs), interaction (attention only or attention+conflict), classifier (stacked FC layers with ReLU, dropout 0.2)",
  "qualitative": "in non-duplicate, low-difference cases, attention+conflict correctly predicts 0 (ground truth) where attention predicts 1; 70% of misclassified cases by attention are corrected by combined model",
  "quantitative": "combined model (attention+conflict) achieves best accuracy; conflict model converges faster and reaches better minima; smoother training updates",
  "task1": "duplicate question pairs; 400k samples, 8:2 train-test split, balanced classes, ELMO embeddings, 2 epochs, batch size 64, Adam optimizer (lr=1e-3)",
  "task2": "high-click question ranking; CTR >0.7 → label 1, <0.3 → label 0; same model structure, pair-level input",
  "use_cases": "Quora duplicate detection, Bing People Also Ask ranking; attention finds matching terms (e.g., 'rich' ↔ 'wealth'), conflict detects contradictions (e.g., 'animal' ↔ 'lake')"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 613 stored · 1 attempt(s) · accepted</summary>

> Modelling sequence relationships is essential for tasks like duplicate question detection and question ranking. Traditional fusion methods fail to capture nuanced alignments, especially in long or contradictory texts. Attention mechanisms improve by learning word-level correspondences through dot products or additions, then normalizing with softmax to produce weighted averages. However, due to the softmax constraint, attention cannot assign zero weights to all pairs when no match exists—such as between "height of tom cruise" and "age of sun"—forcing at least one weight to exceed 0.33. This blind spot limits its ability to detect non-similarity.
>
> To address this, a conflict model is introduced that identifies dissimilarities instead of matches. It computes element-wise differences between word representations, projects them into a shared space, and applies softmax to highlight mismatched pairs. This enables detection of contradictions like "animal" and "lake" or "australia" and "world," which are critical in determining non-similarity. While conflict shares the softmax limitation in highly aligned cases, it compensates for attention’s bias toward similarity by explicitly modeling negative associations.
>
> The combined model fuses attention and conflict outputs using weighted sums, creating a richer representation of sequence relationships. It outperforms attention alone, especially when similarity is absent or contradicted. Structurally, it uses a shared encoder with two stacked GRU layers, followed by an interaction layer that includes both attention and conflict heads. The classifier consists of stacked fully-connected layers with ReLU activation and dropout (0.2) applied to all layers. The model is trained with Adam optimizer (learning rate 1e-3, epsilon 1e-8), batch size 64, and 2 epochs on a dataset of 400,000 question pairs, split 8:2 for train-test.
>
> For Task 1—Quora Duplicate Question Pair Detection—the model predicts probabilities for duplicate and non-duplicate pairs. Data is balanced to avoid class imbalance. For Task 2—ranking Bing’s People Also Ask questions—the model classifies high-click (CTR &gt; 0.7) versus low-click (CTR &lt; 0.3) questions using the same architecture. Both tasks use ELMO embeddings and follow a pair-level classification format.
>
> Quantitative results show that the model combining attention and conflict achieves the highest accuracy. Training loss curves reveal that the conflict component converges faster and reaches a lower minimum, with smoother updates when both mechanisms are active. Qualitatively, the combined model correctly identifies non-duplicate pairs with minimal differences—such as "best ways to learn French" and "how to learn french genders"—where attention falsely predicts similarity. In 70% of such cases, the attention-only model mislabels pairs as duplicates, while the combined model correctly identifies them as non-duplicates.
>
> The gains are not due to random initialization or extra parameters. The conflict mechanism effectively detects subtle contradictions, reducing false positives in similarity detection. Future work will explore alternative difference operators to improve the conflict model’s sensitivity and robustness.

</details>

<details><summary>1,024 tokens · JSON · 667 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights via dot product or addition, applies softmax to normalize scores, assigns high weights to similar word pairs; limited when no match exists (e.g., 'height' vs 'age of sun'); average weight always 1/3 due to softmax; highlights semantic matches like 'rich' ↔ 'wealthy'",
  "combination": "fuses attention and conflict outputs using weighted sums and concatenation; compensates for each other's weaknesses; final representation combines both match and dissimilarity signals; outperforms attention-only in both tasks",
  "conclusion": "attention is limited in detecting contradictions; conflict mechanism captures repulsion between sequences; combined model improves performance by balancing similarity and dissimilarity; future work: explore alternative difference operators for conflict mechanism",
  "conflict": "models dissimilarity via element-wise difference of projections, followed by linear transformation and softmax; assigns high weights to dissimilar pairs; detects contradictions like 'long' ↔ 'a week' or 'animal' vs 'lake'; sensitive to minor differences; improves performance in non-duplicate or subtly contrasting cases",
  "how_it_works": "two sequences projected into different spaces; alignment/dissimilarity scores computed via dot product or element-wise difference; softmax applied per row to get match/dissimilarity probabilities; weighted sums formed and fused via concatenation",
  "limitations": "attention fails to assign low weights when no match exists; softmax forces average weight to 1/3; conflict shares same issue in highly similar cases; attention has bias toward similarity; conflict is sensitive to minor differences",
  "model_structure": "shared encoder with two stacked GRUs; interaction layer: attention-only or attention+conflict; classifier: stacked fully-connected layers with ReLU activation and 0.2 dropout; uses ELMO embeddings; trained with Adam optimizer (lr=1e-3, eps=1e-8)",
  "qualitative": "in non-duplicate pairs with small differences, attention+conflict correctly predicts 0 while attention predicts 1; e.g., 'best ways to learn French' vs 'how to learn french genders' → attention:1, conflict:0, GT:0; 'prevent breast cancer' vs 'is breast cancer preventable' → attention:1, conflict:0, GT:0; 70% of misclassified cases in attention model are corrected by conflict model",
  "quantitative": "attention+conflict model achieves best accuracy in both tasks; training loss curves show faster convergence and smoother updates; conflict model reaches better minima; combined model has smoother training dynamics",
  "task1": "Quora Duplicate Detection: 400k question pairs, balanced classes (8:2 train:test), output predicts duplicate/non-duplicate; attention+conflict model achieves best accuracy; trained for 2 epochs, batch size 64, hidden dim 150",
  "task2": "Bing People Also Ask: uses click logs; labels questions with CTR <0.3 as 0, >0.7 as 1; input: query and candidate question; trained as binary classifier; attention+conflict model performs best",
  "use_cases": "Quora Duplicate Question Pair Detection (predicts duplicate/non-duplicate), Bing People Also Ask (predicts high-click/low-click questions); attention finds semantic matches; conflict detects contradictions"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 673 stored · 1 attempt(s) · accepted</summary>

> Modelling sequence relationships is essential for tasks like duplicate question detection and question ranking. Traditional methods such as concatenation or Hadamard products fail to capture nuanced alignments, especially in long or semantically divergent texts. Attention mechanisms improve alignment by learning pairwise weights through neural computation, assigning high scores to matching word pairs—such as "rich" and "wealth" or "long" and "a week." However, attention assumes some form of similarity exists and forces at least one alignment weight above 1/3 even when no meaningful match exists, as in "height of tom cruise" versus "age of sun." This limitation leads to biased similarity judgments in divergent cases.
>
> To address this, a conflict model is introduced that measures dissimilarity by computing element-wise differences between word representations. It assigns high weights to mismatched pairs, capturing contradictions like "animal" and "lake" or "australia" and "world." Unlike attention, which emphasizes alignment, conflict highlights divergence, making it sensitive to minor semantic differences. When combined, attention and conflict create a balanced representation: attention captures matches, conflict exposes mismatches, enabling more accurate classification. This dual mechanism resembles multi-head attention but includes a distinct conflict head that explicitly models repulsion.
>
> The model architecture consists of a shared encoder with two stacked GRU layers, followed by an interaction layer and a classifier. The encoder uses ELMO embeddings, which provide rich contextual representations. The interaction layer varies between models: one uses only attention, while the other combines attention and conflict as defined in equation (11). The classifier features four fully connected layers with ReLU activation and dropout of 0.2, trained with Adam optimizer (learning rate 1e-3, epsilon 1e-8, beta 1e-1). All models are trained for two epochs with a batch size of 64 on a dataset of 400,000 question pairs, split 8:2 for training and testing.
>
> The models are evaluated on two tasks: Quora Duplicate Question Detection and Bing’s People Also Ask ranking. In Quora, pairs are labeled as duplicate (1) or non-duplicate (0), with CTR-based thresholds used for the ranking task. The combined attention-conflict model consistently outperforms the attention-only model, achieving higher accuracy and faster convergence. Training loss curves show that the conflict model converges to a lower minimum with a steeper slope, and the combined model exhibits smoother updates.
>
> Qualitative analysis reveals that the attention-conflict model correctly identifies non-duplicates in cases where attention falsely predicts similarity. For example, in "best ways to learn French" vs. "how to learn french genders," and in "prevent breast cancer" vs. "is breast cancer preventable," the attention-only model assigns a match (1), while the combined model correctly labels them as non-duplicate (0), matching ground truth. These cases show that conflict detects subtle contradictions, reducing false positives. Analysis of misclassified examples shows that 70% of errors corrected by the combined model stem from pairs incorrectly marked as duplicates in the attention-only model.
>
> The gains are not due to random initialization or extra parameters, as verified through targeted case studies. Future work will explore alternative difference operators for the conflict mechanism to improve sensitivity and robustness in diverse semantic contexts.

</details>

<details><summary>2,048 tokens · JSON · 503 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "computes alignment weights via dot product or addition, applies softmax to normalize, and fuses matched information; assumes matching exists and cannot assign low weights when no matches exist.",
  "combination": "fuses attention and conflict outputs using weighted representations; improves performance by capturing both matching and contrasting relationships; outperforms attention alone, especially in long sequences or contrast-sensitive tasks.",
  "conclusion": "attention alone fails in detecting contradicting relationships; conflict mechanism acts as inverse to attention, capturing repulsion; combined model improves performance by modeling both alignment and dissimilarity.",
  "conflict": "models dissimilarity using element-wise difference and linear projection, assigns high weights to dissimilar pairs; sensitive to minor differences and compensates for attention's bias toward similarity.",
  "limitations": "attention cannot assign low weights when sequences are highly similar; conflict shares this limitation in extreme similarity but excels in detecting subtle dissimilarity; future work may explore alternative difference operators.",
  "model_structure": "shared encoder with two stacked GRU layers; interaction layer includes attention only or attention + conflict; classifier uses stacked fully-connected layers with ReLU activation and 0.2 dropout; all models use ELMO embeddings.",
  "performance": "attention+conflict model achieves best accuracy; converges faster with smoother training loss; outperforms attention in cases of subtle differences or contradicting sequences.",
  "qualitative_results": "in non-duplicate pairs with small differences, attention+conflict correctly predicts 0 (ground truth) while attention often predicts 1; 70% of misclassified cases where attention failed were corrected by combined model; conflict mechanism detects minor contradictions that attention ignores.",
  "training": "trained for 2 epochs with batch size 64, hidden dim 150, Adam optimizer (lr=1e-3, epsilon=1e-8, beta=0.9), balanced dataset (≈400k pairs, 8:2 train:test); data sampled to equal positive/negative classes.",
  "use_cases": "Quora Duplicate Detection (predicts duplicate/non-duplicate pairs), Bing People Also Ask (classifies high-click vs low-click questions using CTR thresholds: <0.3→0, >0.7→1).",
  "visualizations": "heatmaps show attention aligning similar words and conflict highlighting contradictory pairs (e.g., 'animal' vs 'lake', 'australia' vs 'world'); training loss curves (smoothed with 8-window moving average) show faster convergence and lower final loss for combined model."
}
~~~~

</details>
