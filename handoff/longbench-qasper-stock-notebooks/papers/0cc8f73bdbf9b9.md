# Stock evaluation · QASPER paper 1908.07245

[All stock questions](../README.md) · [Exact case data](0cc8f73bdbf9b9.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/0cc8f73bdbf9b9.md) · [Original model calls](../raw/block-06.zip)

Stock Qwen3-4B-Instruct-2507 read 2,978 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-3bb91d7f22ae15ff9fc6475233052ad0981ad7e812f7eaa7"></a>

### Is SemCor3.0 reflective of English language data in general?

Question ID `3bb91d7f22ae15ff9fc6475233052ad0981ad7e812f7eaa7`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Yes
- Unanswerable

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | unanswerable | 100.00 |
| Recent text | unanswerable | 100.00 |
| Bullet notebook | unanswerable | 100.00 |
| JSON notebook | unanswerable | 100.00 |
| No context | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> Following previous work BIBREF13, BIBREF12, BIBREF10, BIBREF17, BIBREF9, BIBREF7, we choose SemCor3.0 as training corpus, which is the largest corpus manually annotated with WordNet sense for WSD.

**Annotation 2** · abstention

No cited passage in this annotation.


</details>

<a name="q-168484fbdc83fc2e0c374e1d92ed08edca0c33669cd88a33"></a>

### Do they use large or small BERT?

Question ID `168484fbdc83fc2e0c374e1d92ed08edca0c33669cd88a33`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- small BERT
- small BERT

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Small BERT. | 100.00 |
| Recent text | Small BERT. | 100.00 |
| Bullet notebook | uncased BERT_BASE (12 layers, 768 dim, 12 heads, 110M params) | 0.00 |
| JSON notebook | Pre-trained uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M params) | 0.00 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the batch size is 64.

**Annotation 2** · text

> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the batch size is 64.


</details>

## Full article

The 2 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](0cc8f73bdbf9b9.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 2</summary>

> Introduction
> Word Sense Disambiguation (WSD) is a fundamental task and long-standing challenge in Natural Language Processing (NLP), which aims to find the exact sense of an ambiguous word in a particular context BIBREF0. Previous WSD approaches can be grouped into two main categories: knowledge-based and supervised methods.
> Knowledge-based WSD methods rely on lexical resources like WordNet BIBREF1 and usually exploit two kinds of lexical knowledge. The gloss, which defines a word sense meaning, is first utilized in Lesk algorithm BIBREF2 and then widely taken into account in many other approaches BIBREF3, BIBREF4. Besides, structural properties of semantic graphs are mainly used in graph-based algorithms BIBREF5, BIBREF6.
> Traditional supervised WSD methods BIBREF7, BIBREF8, BIBREF9 focus on extracting manually designed features and then train a dedicated classifier (word expert) for every target lemma.
> Although word expert supervised WSD methods perform better, they are less flexible than knowledge-based methods in the all-words WSD task BIBREF10. Recent neural-based methods are devoted to dealing with this problem. BIBREF11 present a supervised classifier based on Bi-LSTM, which shares parameters among all word types except the last layer. BIBREF10 convert WSD task to a sequence labeling task, thus building a unified model for all polysemous words. However, neither of them can totally beat the best word expert supervised methods.
> More recently, BIBREF12 propose to leverage the gloss information from WordNet and model the semantic relationship between the context and gloss in an improved memory network. Similarly, BIBREF13 introduce a (hierarchical) co-attention mechanism to generate co-dependent representations for the context and gloss. Their attempts prove that incorporating gloss knowledge into supervised WSD approach is helpful, but they still have not achieved much improvement, because they may not make full use of gloss knowledge.
> In this paper, we focus on how to better leverage gloss information in a supervised neural WSD system. Recently, the pre-trained language models, such as ELMo BIBREF14 and BERT BIBREF15, have shown their effectiveness to alleviate the effort of feature engineering. Especially, BERT has achieved excellent results in question answering (QA) and natural language inference (NLI). We construct context-gloss pairs from glosses of all possible senses (in WordNet) of the target word, thus treating WSD task as a sentence-pair classification problem. We fine-tune the pre-trained BERT model and achieve new state-of-the-art results on WSD task. In particular, our contribution is two-fold:
> 1. We construct context-gloss pairs and propose three BERT-based models for WSD.
> 2. We fine-tune the pre-trained BERT model, and the experimental results on several English all-words WSD benchmark datasets show that our approach significantly outperforms the state-of-the-art systems.
> Methodology
> In this section, we describe our method in detail.
> Methodology ::: Task Definition
> In WSD, a sentence $s$ usually consists of a series of words: $\lbrace w_1,\cdots ,w_m\rbrace $, and some of the words $\lbrace w_{i_1},\cdots ,w_{i_k}\rbrace $ are targets $\lbrace t_1,\cdots ,t_k\rbrace $ need to be disambiguated. For each target $t$, its candidate senses $\lbrace c_1,\cdots ,c_n\rbrace $ come from entries of its lemma in a pre-defined sense inventory (usually WordNet). Therefore, WSD task aims to find the most suitable entry (symbolized as unique sense key) for each target in a sentence. See a sentence example in Table TABREF1.
> Methodology ::: BERT
> BERT BIBREF15 is a new language representation model, and its architecture is a multi-layer bidirectional Transformer encoder. BERT model is pre-trained on a large corpus and two novel unsupervised prediction tasks, i.e., masked language model and next sentence prediction tasks are used in pre-training. When incorporating BERT into downstream tasks, the fine-tuning procedure is recommended. We fine-tune the pre-trained BERT model on WSD task.
> Methodology ::: BERT ::: BERT(Token-CLS)
> Since every target in a sentence needs to be disambiguated to find its exact sense, WSD task can be regarded as a token-level classification task. To incorporate BERT to WSD task, we take the final hidden state of the token corresponding to the target word (if more than one token, we average them) and add a classification layer for every target lemma, which is the same as the last layer of the Bi-LSTM model BIBREF11.
> Methodology ::: GlossBERT
> BERT can explicitly model the relationship of a pair of texts, which has shown to be beneficial to many pair-wise natural language understanding tasks. In order to fully leverage gloss information, we propose GlossBERT to construct context-gloss pairs from all possible senses of the target word in WordNet, thus treating WSD task as a sentence-pair classification problem.
> We describe our construction method with an example (See Table TABREF1). There are four targets in this sentence, and here we take target word research as an example:
> Methodology ::: GlossBERT ::: Context-Gloss Pairs
> The sentence containing target words is denoted as context sentence. For each target word, we extract glosses of all $N$ possible senses (here $N=4$) of the target word (research) in WordNet to obtain the gloss sentence. [CLS] and [SEP] marks are added to the context-gloss pairs to make it suitable for the input of BERT model. A similar idea is also used in aspect-based sentiment analysis BIBREF16.
> Methodology ::: GlossBERT ::: Context-Gloss Pairs with Weak Supervision
> Based on the previous construction method, we add weak supervised signals to the context-gloss pairs (see the highlighted part in Table TABREF1). The signal in the gloss sentence aims to point out the target word, and the signal in the context sentence aims to emphasize the target word considering the situation that a target word may occur more than one time in the same sentence.
> Therefore, each target word has $N$ context-gloss pair training instances ($label\in \lbrace yes, no\rbrace $). When testing, we output the probability of $label=yes$ of each context-gloss pair and choose the sense corresponding to the highest probability as the prediction label of the target word. We experiment with three GlossBERT models:
> Methodology ::: GlossBERT ::: GlossBERT(Token-CLS)
> We use context-gloss pairs as input. We highlight the target word by taking the final hidden state of the token corresponding to the target word (if more than one token, we average them) and add a classification layer ($label\in \lbrace yes, no\rbrace $).
> Methodology ::: GlossBERT ::: GlossBERT(Sent-CLS)
> We use context-gloss pairs as input. We take the final hidden state of the first token [CLS] as the representation of the whole sequence and add a classification layer ($label\in \lbrace yes, no\rbrace $), which does not highlight the target word.
> Methodology ::: GlossBERT ::: GlossBERT(Sent-CLS-WS)
> We use context-gloss pairs with weak supervision as input. We take the final hidden state of the first token [CLS] and add a classification layer ($label\in \lbrace yes, no\rbrace $), which weekly highlight the target word by the weak supervision.
> Experiments ::: Datasets
> The statistics of the WSD datasets are shown in Table TABREF12.
> Experiments ::: Datasets ::: Training Dataset
> Following previous work BIBREF13, BIBREF12, BIBREF10, BIBREF17, BIBREF9, BIBREF7, we choose SemCor3.0 as training corpus, which is the largest corpus manually annotated with WordNet sense for WSD.
> Experiments ::: Datasets ::: Evaluation Datasets
> We evaluate our method on several English all-words WSD datasets. For a fair comparison, we use the benchmark datasets proposed by BIBREF17 which include five standard all-words fine-grained WSD datasets from the Senseval and SemEval competitions: Senseval-2 (SE2), Senseval-3 (SE3), SemEval-2007 (SE07), SemEval-2013 (SE13) and SemEval-2015 (SE15). Following BIBREF13, BIBREF12 and BIBREF10, we choose SE07, the smallest among these test sets, as the development set.
> Experiments ::: Datasets ::: WordNet
> Since BIBREF17 map all the sense annotations in these datasets from their original versions to WordNet 3.0, we extract word sense glosses from WordNet 3.0.
> Experiments ::: Settings
> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 2</summary>

> batch size is 64.
> Experiments ::: Results
> Table TABREF19 shows the performance of our method on the English all-words WSD benchmark datasets. We compare our approach with previous methods.
> The first block shows the MFS baseline, which selects the most frequent sense in the training corpus for each target word.
> The second block shows two knowledge-based systems. Lesk$_{ext+emb}$ BIBREF4 is a variant of Lesk algorithm BIBREF2 by calculating the gloss-context overlap of the target word. Babelfy BIBREF6 is a unified graph-based approach which exploits the semantic network structure from BabelNet.
> The third block shows two word expert traditional supervised systems. IMS BIBREF7 is a flexible framework which trains SVM classifiers and uses local features. And IMS$_{+emb}$ BIBREF9 is the best configuration of the IMS framework, which also integrates word embeddings as features.
> The fourth block shows several recent neural-based methods. Bi-LSTM BIBREF11 is a baseline for neural models. Bi-LSTM$_{+ att. + LEX + POS}$ BIBREF10 is a multi-task learning framework for WSD, POS tagging, and LEX with self-attention mechanism, which converts WSD to a sequence learning task. GAS$_{ext}$ BIBREF12 is a variant of GAS which is a gloss-augmented variant of the memory network by extending gloss knowledge. CAN$^s$ and HCAN BIBREF13 are sentence-level and hierarchical co-attention neural network models which leverage gloss knowledge.
> In the last block, we report the performance of our method. BERT(Token-CLS) is our baseline, which does not incorporate gloss information, and it performs slightly worse than previous traditional supervised methods and recent neural-based methods. It proves that directly using BERT cannot obtain performance growth. The other three methods outperform other models by a substantial margin, which proves that the improvements come from leveraging BERT to better exploit gloss information. It is worth noting that our method achieves significant improvements in SE07 and Verb over previous methods, which have the highest ambiguity level among all datasets and all POS tags respectively according to BIBREF17.
> Moreover, GlossBERT(Token-CLS) performs better than GlossBERT(Sent-CLS), which proves that highlighting the target word in the sentence is important. However, the weakly highlighting method GlossBERT(Sent-CLS-WS) performs best in most circumstances, which may result from its combination of the advantages of the other two methods.
> Experiments ::: Discussion
> There are two main reasons for the great improvements of our experimental results. First, we construct context-gloss pairs and convert WSD problem to a sentence-pair classification task which is similar to NLI tasks and train only one classifier, which is equivalent to expanding the corpus. Second, we leverage BERT BIBREF15 to better exploit the gloss information. BERT model shows its advantage in dealing with sentence-pair classification tasks by its amazing improvement on QA and NLI tasks. This advantage comes from both of its two novel unsupervised prediction tasks.
> Compared with traditional word expert supervised methods, our GlossBERT shows its effectiveness to alleviate the effort of feature engineering and does not require training a dedicated classifier for every target lemma. Up to now, it can be said that the neural network method can totally beat the traditional word expert method. Compared with recent neural-based methods, our solution is more intuitive and can make better use of gloss knowledge. Besides, our approach demonstrates that when we fine-tune BERT on a downstream task, converting it into a sentence-pair classification task may be a good choice.
> Conclusion
> In this paper, we seek to better leverage gloss knowledge in a supervised neural WSD system. We propose a new solution to WSD by constructing context-gloss pairs and then converting WSD to a sentence-pair classification task. We fine-tune the pre-trained BERT model and achieve new state-of-the-art results on WSD task.
> Acknowledgments
> We would like to thank the anonymous reviewers for their valuable comments. The research work is supported by National Natural Science Foundation of China (No. 61751201 and 61672162), Shanghai Municipal Science and Technology Commission (16JC1420401 and 17JC1404100), Shanghai Municipal Science and Technology Major Project (No.2018SHZDZX01) and ZJLab.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

>  token-level classification task. To incorporate BERT to WSD task, we take the final hidden state of the token corresponding to the target word (if more than one token, we average them) and add a classification layer for every target lemma, which is the same as the last layer of the Bi-LSTM model BIBREF11.
> Methodology ::: GlossBERT
> BERT can explicitly model the relationship of a pair of texts, which has shown to be beneficial to many pair-wise natural language understanding tasks. In order to fully leverage gloss information, we propose GlossBERT to construct context-gloss pairs from all possible senses of the target word in WordNet, thus treating WSD task as a sentence-pair classification problem.
> We describe our construction method with an example (See Table TABREF1). There are four targets in this sentence, and here we take target word research as an example:
> Methodology ::: GlossBERT ::: Context-Gloss Pairs
> The sentence containing target words is denoted as context sentence. For each target word, we extract glosses of all $N$ possible senses (here $N=4$) of the target word (research) in WordNet to obtain the gloss sentence. [CLS] and [SEP] marks are added to the context-gloss pairs to make it suitable for the input of BERT model. A similar idea is also used in aspect-based sentiment analysis BIBREF16.
> Methodology ::: GlossBERT ::: Context-Gloss Pairs with Weak Supervision
> Based on the previous construction method, we add weak supervised signals to the context-gloss pairs (see the highlighted part in Table TABREF1). The signal in the gloss sentence aims to point out the target word, and the signal in the context sentence aims to emphasize the target word considering the situation that a target word may occur more than one time in the same sentence.
> Therefore, each target word has $N$ context-gloss pair training instances ($label\in \lbrace yes, no\rbrace $). When testing, we output the probability of $label=yes$ of each context-gloss pair and choose the sense corresponding to the highest probability as the prediction label of the target word. We experiment with three GlossBERT models:
> Methodology ::: GlossBERT ::: GlossBERT(Token-CLS)
> We use context-gloss pairs as input. We highlight the target word by taking the final hidden state of the token corresponding to the target word (if more than one token, we average them) and add a classification layer ($label\in \lbrace yes, no\rbrace $).
> Methodology ::: GlossBERT ::: GlossBERT(Sent-CLS)
> We use context-gloss pairs as input. We take the final hidden state of the first token [CLS] as the representation of the whole sequence and add a classification layer ($label\in \lbrace yes, no\rbrace $), which does not highlight the target word.
> Methodology ::: GlossBERT ::: GlossBERT(Sent-CLS-WS)
> We use context-gloss pairs with weak supervision as input. We take the final hidden state of the first token [CLS] and add a classification layer ($label\in \lbrace yes, no\rbrace $), which weekly highlight the target word by the weak supervision.
> Experiments ::: Datasets
> The statistics of the WSD datasets are shown in Table TABREF12.
> Experiments ::: Datasets ::: Training Dataset
> Following previous work BIBREF13, BIBREF12, BIBREF10, BIBREF17, BIBREF9, BIBREF7, we choose SemCor3.0 as training corpus, which is the largest corpus manually annotated with WordNet sense for WSD.
> Experiments ::: Datasets ::: Evaluation Datasets
> We evaluate our method on several English all-words WSD datasets. For a fair comparison, we use the benchmark datasets proposed by BIBREF17 which include five standard all-words fine-grained WSD datasets from the Senseval and SemEval competitions: Senseval-2 (SE2), Senseval-3 (SE3), SemEval-2007 (SE07), SemEval-2013 (SE13) and SemEval-2015 (SE15). Following BIBREF13, BIBREF12 and BIBREF10, we choose SE07, the smallest among these test sets, as the development set.
> Experiments ::: Datasets ::: WordNet
> Since BIBREF17 map all the sense annotations in these datasets from their original versions to WordNet 3.0, we extract word sense glosses from WordNet 3.0.
> Experiments ::: Settings
> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the batch size is 64.
> Experiments ::: Results
> Table TABREF19 shows the performance of our method on the English all-words WSD benchmark datasets. We compare our approach with previous methods.
> The first block shows the MFS baseline, which selects the most frequent sense in the training corpus for each target word.
> The second block shows two knowledge-based systems. Lesk$_{ext+emb}$ BIBREF4 is a variant of Lesk algorithm BIBREF2 by calculating the gloss-context overlap of the target word. Babelfy BIBREF6 is a unified graph-based approach which exploits the semantic network structure from BabelNet.
> The third block shows two word expert traditional supervised systems. IMS BIBREF7 is a flexible framework which trains SVM classifiers and uses local features. And IMS$_{+emb}$ BIBREF9 is the best configuration of the IMS framework, which also integrates word embeddings as features.
> The fourth block shows several recent neural-based methods. Bi-LSTM BIBREF11 is a baseline for neural models. Bi-LSTM$_{+ att. + LEX + POS}$ BIBREF10 is a multi-task learning framework for WSD, POS tagging, and LEX with self-attention mechanism, which converts WSD to a sequence learning task. GAS$_{ext}$ BIBREF12 is a variant of GAS which is a gloss-augmented variant of the memory network by extending gloss knowledge. CAN$^s$ and HCAN BIBREF13 are sentence-level and hierarchical co-attention neural network models which leverage gloss knowledge.
> In the last block, we report the performance of our method. BERT(Token-CLS) is our baseline, which does not incorporate gloss information, and it performs slightly worse than previous traditional supervised methods and recent neural-based methods. It proves that directly using BERT cannot obtain performance growth. The other three methods outperform other models by a substantial margin, which proves that the improvements come from leveraging BERT to better exploit gloss information. It is worth noting that our method achieves significant improvements in SE07 and Verb over previous methods, which have the highest ambiguity level among all datasets and all POS tags respectively according to BIBREF17.
> Moreover, GlossBERT(Token-CLS) performs better than GlossBERT(Sent-CLS), which proves that highlighting the target word in the sentence is important. However, the weakly highlighting method GlossBERT(Sent-CLS-WS) performs best in most circumstances, which may result from its combination of the advantages of the other two methods.
> Experiments ::: Discussion
> There are two main reasons for the great improvements of our experimental results. First, we construct context-gloss pairs and convert WSD problem to a sentence-pair classification task which is similar to NLI tasks and train only one classifier, which is equivalent to expanding the corpus. Second, we leverage BERT BIBREF15 to better exploit the gloss information. BERT model shows its advantage in dealing with sentence-pair classification tasks by its amazing improvement on QA and NLI tasks. This advantage comes from both of its two novel unsupervised prediction tasks.
> Compared with traditional word expert supervised methods, our GlossBERT shows its effectiveness to alleviate the effort of feature engineering and does not require training a dedicated classifier for every target lemma. Up to now, it can be said that the neural network method can totally beat the traditional word expert method. Compared with recent neural-based methods, our solution is more intuitive and can make better use of gloss knowledge. Besides, our approach demonstrates that when we fine-tune BERT on a downstream task, converting it into a sentence-pair classification task may be a good choice.
> Conclusion
> In this paper, we seek to better leverage gloss knowledge in a supervised neural WSD system. We propose a new solution to WSD by constructing context-gloss pairs and then converting WSD to a sentence-pair classification task. We fine-tune the pre-trained BERT model and achieve new state-of-the-art results on WSD task.
> Acknowledgments
> We would like to thank the anonymous reviewers for their valuable comments. The research work is supported by National Natural Science Foundation of China (No. 61751201 and 61672162), Shanghai Municipal Science and Technology Commission (16JC1420401 and 17JC1404100), Shanghai Municipal Science and Technology Major Project (No.2018SHZDZX01) and ZJLab.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 2

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 452 stored tokens · 0 repairs · accepted</summary>

> - WSD: task of identifying the correct sense of an ambiguous word in context.
> - Two main WSD approaches: knowledge-based (e.g., WordNet glosses, semantic graphs) and supervised (e.g., classifiers trained on features).
> - Supervised methods: traditional ones use hand-crafted features; neural methods (e.g., Bi-LSTM) share parameters across word types but still underperform best word-expert models.
> - Gloss information from WordNet improves supervised WSD when properly integrated.
> - BERT-based models show promise: pre-trained BERT excels in NLP tasks like QA and NLI, reducing need for manual feature engineering.
> - Key contribution: treat WSD as a sentence-pair classification problem by constructing context-gloss pairs from all WordNet senses of a target word.
> - Context-gloss pairs: context sentence + gloss sentence (with [CLS] and [SEP]) for BERT input.
> - Weak supervision: highlight target word in gloss (label=yes/no) to guide model; used in training and testing.
> - Three GlossBERT models:
>   - Token-CLS: uses target token’s hidden state; highlights target.
>   - Sent-CLS: uses [CLS] token; no target highlighting.
>   - Sent-CLS-WS: uses [CLS] with weak supervision to emphasize target.
> - Training: SemCor3.0 (largest manually annotated WSD corpus).
> - Evaluation: five benchmark datasets (SE2, SE3, SE07, SE13, SE15); SE07 used as development set.
> - Glosses sourced from WordNet 3.0.
> - Model setup: fine-tune uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M params).
> - Hyperparameters: dropout=0.1, 4 epochs, learning rate=2e-5, optimized on SE07.
> - Results: outperform state-of-the-art systems on all English all-words WSD benchmarks.
> - Key insight: full use of gloss knowledge via context-gloss pairs and weak supervision improves performance.

</details>

<details><summary>JSON notebook · 425 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "bert_model": "Pre-trained uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M params)",
  "context_gloss_pairs": "Built by pairing a sentence context with glosses of all possible WordNet senses; [CLS] and [SEP] tokens added for BERT input.",
  "datasets": [
    "SemCor3.0 (training)",
    "SE2, SE3, SE07, SE13, SE15 (evaluation)",
    "SE07 used as development set"
  ],
  "gloss_role": "Defines word senses; used in Lesk algorithm and modern models to improve sense disambiguation.",
  "glossbert": "Proposes GlossBERT to create context-gloss pairs from all WordNet senses of a target word, using BERT for sentence-pair classification.",
  "glossbert_models": [
    "Token-CLS: highlights target token, classifies per sense with yes/no label",
    "Sent-CLS: uses [CLS] token, no target highlighting",
    "Sent-CLS-WS: uses [CLS] with weak supervision to highlight target"
  ],
  "key_contribution": "Effective use of gloss information in supervised neural WSD via BERT-based models, achieving new state-of-the-art results.",
  "neural_wsd": "Recent neural methods use BERT to model context-gloss relationships, treating WSD as a sentence-pair classification problem.",
  "performance": "Outperforms state-of-the-art methods on all English all-words WSD benchmarks, especially with gloss integration.",
  "training_settings": "Dropout: 0.1, epochs: 4, learning rate: 2e-5, optimized on SE07",
  "weak_supervision": "Adds signals in context and gloss to point to target word, enabling better alignment during training.",
  "wordnet_source": "Glosses extracted from WordNet 3.0",
  "wsd_approaches": [
    "knowledge-based (uses lexical resources like WordNet, relies on gloss and semantic graph structures)",
    "supervised (uses classifiers trained on features, including word experts)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context."
}
~~~~

</details>

### Update 2 of 2

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 719 stored tokens · 0 repairs · accepted</summary>

> - WSD: task of identifying correct sense of ambiguous word in context.
> - Two main approaches: knowledge-based (e.g., WordNet, semantic graphs) and supervised (e.g., classifiers, neural models).
> - Supervised methods: traditional use hand-crafted features; neural (e.g., Bi-LSTM) underperform word-expert models despite parameter sharing.
> - Glosses from WordNet improve supervised WSD when properly integrated.
> - BERT-based models show promise: pre-trained BERT excels in NLI/QA, reduces need for manual features.
> - Key innovation: treat WSD as sentence-pair classification via context-gloss pairs (context + gloss with [CLS], [SEP]).
> - Weak supervision: highlight target word in gloss (yes/no) to guide training/testing.
> - Three GlossBERT variants:
>   - Token-CLS: uses target token’s hidden state; highlights target.
>   - Sent-CLS: uses [CLS]; no target highlighting.
>   - Sent-CLS-WS: uses [CLS] with weak supervision; best performance overall.
> - Training: on SemCor3.0 (largest manual WSD corpus).
> - Evaluation: five benchmarks (SE2, SE3, SE07, SE13, SE15); SE07 used for development.
> - Gloss source: WordNet 3.0.
> - Model: fine-tuned uncased BERT_BASE (12 layers, 768 dim, 12 heads, 110M params).
> - Hyperparams: dropout=0.1, 4 epochs, lr=2e-5, optimized on SE07.
> - Results: outperforms all prior methods on English all-words WSD benchmarks.
> - Key insight: full gloss utilization via context-gloss pairs + weak supervision drives gains.
> - Performance comparison:
>   - MFS baseline: selects most frequent sense; weak performance.
>   - Knowledge-based: Lesk_ext+emb (gloss-context overlap), Babelfy (BabelNet graph).
>   - Word expert: IMS (SVM + local features), IMS+emb (best IMS config with embeddings).
>   - Neural: Bi-LSTM (baseline), Bi-LSTM+att+LEX+POS (multi-task), GAS_ext (gloss-augmented memory), CANs/HCAN (co-attention).
>   - GlossBERT: BERT(Token-CLS) baseline performs worse than traditional/neural methods → gloss integration essential.
>   - GlossBERT(Token-CLS) &gt; GlossBERT(Sent-CLS) → target highlighting improves performance.
>   - GlossBERT(Sent-CLS-WS) best overall → combines strengths of others.
> - Why success?
>   1. Context-gloss pairs convert WSD to sentence-pair classification (like NLI), effectively expanding training data.
>   2. BERT excels at sentence-pair tasks due to unsupervised pre-training (NLI/QA).
> - Advantages over traditional methods: no need for per-lemma classifiers; reduces feature engineering.
> - Advantages over recent neural methods: more intuitive, better leverages gloss knowledge.
> - Conclusion: gloss knowledge + BERT + sentence-pair formulation achieves state-of-the-art WSD performance.
> - Batch size: 64.
> - Best results on SE07 and Verb (highest ambiguity in datasets and POS tags).

</details>

<details><summary>JSON notebook · 551 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "advantages": "Reduces feature engineering effort; avoids per-lemma classifier training; more intuitive than recent neural models; effective gloss utilization; fine-tuning BERT on sentence-pair task is beneficial",
  "batch_size": "64",
  "bert_model": "Pre-trained uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M params)",
  "comparison_results": "BERT(Token-CLS) baseline underperforms traditional and neural methods; gloss integration leads to significant gains; GlossBERT(Token-CLS) > GlossBERT(Sent-CLS); GlossBERT(Sent-CLS-WS) performs best overall",
  "context_gloss_pairs": "Built by pairing sentence context with all WordNet senses; [CLS] and [SEP] tokens added; used to convert WSD into sentence-pair classification task",
  "datasets": [
    "SemCor3.0 (training)",
    "SE2, SE3, SE07, SE13, SE15 (evaluation)",
    "SE07 used as development set"
  ],
  "gloss_role": "Defines word senses; enables sense disambiguation via Lesk and modern models",
  "glossbert": "Proposes GlossBERT to create context-gloss pairs from all WordNet senses using BERT for sentence-pair classification",
  "glossbert_models": [
    "Token-CLS: highlights target token, classifies per sense with yes/no label",
    "Sent-CLS: uses [CLS] token, no target highlighting",
    "Sent-CLS-WS: uses [CLS] with weak supervision to highlight target"
  ],
  "improvement_reasons": [
    "Converts WSD to sentence-pair classification, equivalent to expanding corpus",
    "Leverages BERT's strength in sentence-pair tasks via unsupervised prediction tasks"
  ],
  "key_contribution": "Effective integration of gloss information in supervised neural WSD via BERT, achieving state-of-the-art results",
  "neural_wsd": "Uses BERT to model context-gloss relationships, treats WSD as sentence-pair classification",
  "performance": "Outperforms all prior methods on English all-words WSD benchmarks, especially on SE07 and Verb (highest ambiguity datasets)",
  "training_settings": "Dropout: 0.1, epochs: 4, learning rate: 2e-5, optimized on SE07",
  "weak_supervision": "Adds context and gloss signals to target word, improves alignment during training",
  "wordnet_source": "Glosses from WordNet 3.0",
  "wsd_approaches": [
    "knowledge-based (e.g., Lesk, Babelfy, uses gloss and semantic graphs)",
    "supervised (e.g., IMS, IMS+emb, uses classifiers and features)"
  ],
  "wsd_definition": "Task of identifying correct sense of an ambiguous word in context"
}
~~~~

</details>
