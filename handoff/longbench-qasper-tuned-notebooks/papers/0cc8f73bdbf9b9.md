# QASPER paper 1908.07245

Public block 6 · 2 source chunks · [Exact data and annotations](0cc8f73bdbf9b9.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/0cc8f73bdbf9b9.md)

## Questions

<a name="q-3bb91d7f22ae15ff9fc6475233052ad0981ad7e812f7eaa7"></a>

### Is SemCor3.0 reflective of English language data in general?

Question ID `3bb91d7f22ae15ff9fc6475233052ad0981ad7e812f7eaa7`

<details><summary>References and reader answers</summary>

**Accepted references**

- Yes
- Unanswerable

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 100.00 |
| 512 original reader, JSON | unanswerable | 100.00 |
| 1,024 original reader, paragraphs | unanswerable | 100.00 |
| 1,024 original reader, JSON | unanswerable | 100.00 |
| 2,048 original reader, paragraphs | unanswerable | 100.00 |
| 2,048 original reader, JSON | unanswerable | 100.00 |
| 1,024 selected reader, paragraphs | unanswerable | 100.00 |
| 1,024 selected reader, JSON | unanswerable | 100.00 |
| Full paper, 1024 reader | unanswerable | 100.00 |
| Full paper, 1024 selected reader | unanswerable | 100.00 |
| Full paper, 2048 reader | unanswerable | 100.00 |
| Full paper, 512 reader | unanswerable | 100.00 |
| Full paper, stock reader | unanswerable | 100.00 |
| stock recent text | unanswerable | 100.00 |
| stock no context | unanswerable | 100.00 |
| stock bullet notebook | unanswerable | 100.00 |
| stock json | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> Following previous work BIBREF13, BIBREF12, BIBREF10, BIBREF17, BIBREF9, BIBREF7, we choose SemCor3.0 as training corpus, which is the largest corpus manually annotated with WordNet sense for WSD.

**Annotation 2** · abstention

This annotation has no cited passages.

</details>

<a name="q-168484fbdc83fc2e0c374e1d92ed08edca0c33669cd88a33"></a>

### Do they use large or small BERT?

Question ID `168484fbdc83fc2e0c374e1d92ed08edca0c33669cd88a33`

<details><summary>References and reader answers</summary>

**Accepted references**

- small BERT
- small BERT

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | BERT_BASE | 0.00 |
| 1,024 original reader, JSON | BERT base | 50.00 |
| 2,048 original reader, paragraphs | BERT base | 50.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | BERT_BASE | 0.00 |
| 1,024 selected reader, JSON | BERT BASE | 50.00 |
| Full paper, 1024 reader | small BERT | 100.00 |
| Full paper, 1024 selected reader | small BERT | 100.00 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | unanswerable | 0.00 |
| Full paper, stock reader | Small BERT. | 100.00 |
| stock recent text | Small BERT. | 100.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | uncased BERT_BASE (12 layers, 768 dim, 12 heads, 110M params) | 0.00 |
| stock json | Pre-trained uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M params) | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the batch size is 64.

**Annotation 2** · text

> We use the pre-trained uncased BERT$_\mathrm {BASE}$ model for fine-tuning, because we find that BERT$_\mathrm {LARGE}$ model performs slightly worse than BERT$_\mathrm {BASE}$ in this task. The number of Transformer blocks is 12, the number of the hidden layer is 768, the number of self-attention heads is 12, and the total number of parameters of the pre-trained model is 110M. When fine-tuning, we use the development set (SE07) to find the optimal settings for our experiments. We keep the dropout probability at 0.1, set the number of epochs to 4. The initial learning rate is 2e-5, and the batch size is 64.

</details>

## Notebook history

### Update 1 of 2

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 452 stored · 1 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) identifies the correct meaning of an ambiguous word in context. It is a core challenge in NLP, traditionally approached through knowledge-based methods—like using WordNet glosses or semantic graph structures—and supervised methods that train classifiers on manually crafted features. While supervised methods often outperform knowledge-based ones, they lack flexibility in all-words WSD tasks. Recent neural approaches, such as Bi-LSTM models and memory networks, have improved performance by incorporating gloss information, but gains remain limited. This paper proposes a novel method to better leverage gloss data in supervised neural WSD using pre-trained BERT.
>
> The approach transforms WSD into a sentence-pair classification problem by constructing context-gloss pairs from all senses of a target word in WordNet. Each pair includes a context sentence and a gloss sentence derived from WordNet’s sense definitions, with [CLS] and [SEP] tokens added for BERT input. A weak supervision signal highlights the target word in both context and gloss, improving alignment. Three BERT-based models are developed: GlossBERT(Token-CLS), which focuses on the target token; GlossBERT(Sent-CLS), which uses the [CLS] token for full sequence representation; and GlossBERT(Sent-CLS-WS), which combines [CLS] with weak supervision.
>
> Experiments use SemCor3.0 as the training dataset and evaluate on five standard English WSD benchmarks: Senseval-2, Senseval-3, SemEval-2007, SemEval-2013, and SemEval-2015. The development set is SE07, the smallest and most consistent. Glosses are extracted from WordNet 3.0. The model is fine-tuned on uncased BERT_BASE (12 layers, 768 hidden units, 12 heads, 110M parameters) with a learning rate of 2e-5, 4 epochs, and dropout at 0.1. Results show significant improvements over prior state-of-the-art systems, especially on fine-grained all-words WSD tasks. The method demonstrates that integrating gloss information through context-gloss pairs enhances neural WSD performance.

</details>

<details><summary>512 tokens · JSON · 408 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert_use": "Pre-trained BERT model fine-tuned for WSD; uses masked language modeling and next sentence prediction during pre-training.",
  "context_gloss_pairs": "Each target word generates N pairs (N = number of senses), with [CLS] and [SEP] tokens; pairs include context and gloss sentences.",
  "datasets": [
    "SemCor3.0 (training)",
    "SE07, SE3, SE13, SE15 (evaluation)",
    "all from Senseval/SemEval competitions"
  ],
  "gloss_role": "Defines word senses; used in Lesk algorithm and graph-based methods; incorporated in neural models to improve sense prediction.",
  "glossbert_method": "Constructs context-gloss pairs from all WordNet senses of a target word; treats WSD as sentence-pair classification.",
  "glossbert_models": [
    "Token-CLS: uses target token's hidden state with classification layer",
    "Sent-CLS: uses [CLS] token representation",
    "Sent-CLS-WS: uses [CLS] with weak supervision to highlight target"
  ],
  "key_contributions": [
    "Construct context-gloss pairs for all senses",
    "Propose three BERT-based GlossBERT models",
    "Achieve state-of-the-art performance on all-words WSD benchmarks"
  ],
  "model_settings": {
    "bert_variant": "uncased BERT_BASE",
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "learning_rate": "2e-5",
    "params": "110M"
  },
  "performance": "Outperforms previous state-of-the-art systems on English all-words WSD datasets",
  "weak_supervision": "Adds signals in gloss and context to highlight target word; improves focus during training and testing.",
  "wordnet_version": "3.0",
  "wsd_approaches": [
    "knowledge-based (uses lexical resources like WordNet, relies on gloss and semantic graph structures)",
    "supervised (uses classifiers trained on features, including word experts)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 673 stored · 1 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) is a core challenge in Natural Language Processing, aiming to identify the correct meaning of an ambiguous word in a given context. It is traditionally approached through knowledge-based methods, which use lexical resources like WordNet, and supervised methods, which rely on manually designed features and classifiers. Knowledge-based approaches leverage two types of lexical knowledge: glosses—definitions of word senses—used in algorithms like Lesk, and structural properties of semantic graphs in graph-based models. Supervised methods, especially those using classifiers such as Bi-LSTM, have shown better performance but lack flexibility in handling all-words WSD tasks. Recent neural methods have attempted to improve this by incorporating gloss information, such as in memory networks and co-attention models, but improvements remain limited due to inefficient use of gloss data.
>
> This paper introduces a novel approach to better leverage gloss information in supervised neural WSD systems. It builds on pre-trained language models like BERT, which have proven effective in tasks like question answering and natural language inference. The method constructs context-gloss pairs by combining a sentence containing a target word with its glosses from all possible WordNet senses. This transforms the WSD task into a sentence-pair classification problem. The pre-trained BERT model is fine-tuned on these pairs, achieving state-of-the-art results on several English all-words WSD benchmarks. The key contributions are: (1) constructing context-gloss pairs and proposing three BERT-based models—GlossBERT(Token-CLS), GlossBERT(Sent-CLS), and GlossBERT(Sent-CLS-WS)—and (2) demonstrating significant performance gains over existing systems.
>
> The WSD task is defined as identifying the most suitable sense key for each target word in a sentence, with candidate senses drawn from WordNet. The proposed GlossBERT model uses BERT’s ability to model text pairs, with context-gloss pairs formed by adding [CLS] and [SEP] tokens. For each target, all possible glosses are used to generate N context-gloss pairs, where N is the number of WordNet senses. Weak supervision is introduced to highlight the target word in both the context and gloss sentences, improving alignment. During training, each target has N labeled instances (yes/no), and during testing, the sense with the highest probability of "yes" is selected.
>
> Experiments are conducted on five standard English WSD datasets from Senseval and SemEval: SE2, SE3, SE07, SE13, and SE15. The training dataset is SemCor3.0, the largest manually annotated corpus for WSD. The evaluation set includes SE07 as the development set, chosen for its size and representativeness. Glosses are extracted from WordNet 3.0, which aligns with the annotations in the datasets. The model uses uncased BERT_BASE, with 12 Transformer blocks, 768 hidden units, and 12 attention heads. Fine-tuning is performed for 4 epochs with a learning rate of 2e-5, dropout at 0.1, and hyperparameters optimized using the SE07 development set. Results show that the proposed method significantly outperforms prior state-of-the-art systems, especially in leveraging gloss information through structured context-gloss pair modeling.

</details>

<details><summary>1,024 tokens · JSON · 460 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert_in_wsd": "BERT is fine-tuned for WSD by treating it as a sentence-pair classification task using context-gloss pairs.",
  "bert_settings": {
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "lr": "2e-5",
    "model": "uncased BERT_BASE",
    "params": "110M"
  },
  "context_gloss_pairs": "For each target word, generate N pairs (N = number of WordNet senses), each with a context sentence and gloss sentence, marked with [CLS] and [SEP] for BERT input.",
  "contribution": [
    "Construct context-gloss pairs from all WordNet senses",
    "Propose three BERT-based GlossBERT models",
    "Achieve new SOTA on English all-words WSD datasets"
  ],
  "datasets": [
    "SemCor3.0 (training)",
    "SE2, SE3, SE07, SE13, SE15 (evaluation)",
    "SE07 (development set)"
  ],
  "gloss_usage": "Glosses from WordNet define word senses and are used to model context-sense relationships.",
  "glossbert_models": [
    "GlossBERT(Token-CLS): uses target token's hidden state, adds classification layer",
    "GlossBERT(Sent-CLS): uses [CLS] token, no target highlighting",
    "GlossBERT(Sent-CLS-WS): uses [CLS] with weak supervision to highlight target"
  ],
  "key_methods": [
    "Lesk algorithm (uses gloss for sense matching)",
    "graph-based methods (use semantic graph structure)",
    "supervised classifiers (train per lemma)"
  ],
  "performance": "Our approach achieves state-of-the-art results on all-words WSD benchmarks by better leveraging gloss information in neural models.",
  "weak_supervision": "Adds signals in gloss and context to highlight target word; during testing, selects sense with highest 'yes' probability.",
  "wordnet_version": "WordNet 3.0 used for gloss extraction",
  "wsd_approaches": [
    "knowledge-based (e.g., WordNet glosses, semantic graphs)",
    "supervised (manual features + classifier)",
    "neural-based (e.g., Bi-LSTM, BERT)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context using lexical or contextual cues."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 567 stored · 1 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) identifies the correct meaning of an ambiguous word in context. It is a core challenge in natural language processing, traditionally approached through knowledge-based and supervised methods. Knowledge-based methods use lexical resources like WordNet, leveraging glosses—definitions of word senses—to guide disambiguation, as seen in the Lesk algorithm. They also exploit semantic graph structures in graph-based models. Supervised methods, especially those using manually designed features and classifiers (word experts), often outperform knowledge-based approaches but lack flexibility in handling all words uniformly. Recent neural methods, such as Bi-LSTM models, share parameters across word types to build unified systems, though they still fall short of the best word expert models. Incorporating gloss information into supervised neural WSD has shown promise, but prior efforts have not fully exploited gloss potential.
>
> This paper proposes a novel approach to better leverage gloss information using pre-trained BERT. It transforms the WSD task into a sentence-pair classification problem by constructing context-gloss pairs from all possible WordNet senses of a target word. Each pair consists of a context sentence and a gloss sentence derived from the target’s senses, with [CLS] and [SEP] markers added for BERT input. A weak supervision signal is introduced to highlight the target word in both context and gloss, improving alignment. Three BERT-based models are developed: GlossBERT(Token-CLS), which focuses on the target token’s hidden state; GlossBERT(Sent-CLS), which uses the [CLS] token for full sequence representation; and GlossBERT(Sent-CLS-WS), which combines [CLS] representation with weak supervision. These models are fine-tuned on the pre-trained BERT base model, which has 12 layers, 768 hidden units, and 12 attention heads, with 110 million parameters.
>
> Experiments are conducted on five standard English all-words WSD datasets from Senseval and SemEval: SE2, SE3, SE07, SE13, and SE15. The training data comes from SemCor3.0, the largest manually annotated corpus linking words to WordNet senses. The development set is SE07, chosen for its size and representativeness. All glosses are extracted from WordNet 3.0. Fine-tuning uses a learning rate of 2e-5, 4 epochs, and a dropout rate of 0.1, with hyperparameters optimized on SE07. Results show that the proposed method significantly outperforms existing state-of-the-art systems, particularly on fine-grained disambiguation tasks. The integration of gloss information through context-gloss pairs, combined with weak supervision, enables more effective modeling of semantic relationships, leading to improved accuracy across benchmarks.

</details>

<details><summary>2,048 tokens · JSON · 398 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert_in_wsd": "BERT is fine-tuned for WSD by treating it as a sentence-pair classification task using context-gloss pairs.",
  "context_gloss_pairs": "For each target word, all its WordNet senses generate a gloss sentence; paired with context to form input for BERT.",
  "datasets": [
    "SemCor3.0 (training)",
    "SE07, SE3, SE13, SE15 (evaluation)",
    "all from Senseval/SemEval competitions"
  ],
  "gloss_usage": "Glosses from WordNet define word senses and are used to model context-sense relationships in supervised neural models.",
  "glossbert_models": [
    "GlossBERT(Token-CLS): uses target token's hidden state with classification layer",
    "GlossBERT(Sent-CLS): uses [CLS] token representation",
    "GlossBERT(Sent-CLS-WS): uses [CLS] with weak supervision to highlight target"
  ],
  "key_contribution": "Proposes GlossBERT to fully leverage gloss knowledge via context-gloss pairs and weak supervision in BERT-based WSD.",
  "model_settings": {
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "lr": "2e-5",
    "model": "uncased BERT_BASE",
    "params": "110M"
  },
  "performance": "Our approach achieves state-of-the-art results on all-words WSD benchmarks, outperforming prior neural and supervised methods.",
  "weak_supervision": "Adds signals in context and gloss to highlight target word, improving focus during training and testing.",
  "wordnet_version": "WordNet 3.0 used for gloss extraction",
  "wsd_approaches": [
    "knowledge-based (e.g., WordNet glosses, semantic graphs)",
    "supervised (manual features + classifier)",
    "neural-based (e.g., Bi-LSTM, BERT)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context using lexical or contextual cues."
}
~~~~

</details>

### Update 2 of 2

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 328 stored · 2 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) identifies correct word meanings in context. This paper improves supervised neural WSD by using gloss data via context-gloss pairs from WordNet. Each pair includes a context sentence and a gloss sentence, with [CLS] and [SEP] tokens. A weak supervision signal highlights the target word in both, improving alignment. Three BERT models are built: GlossBERT(Token-CLS), GlossBERT(Sent-CLS), and GlossBERT(Sent-CLS-WS). Experiments use SemCor3.0, evaluate on five WSD benchmarks, and test on SE07 (development set). Training uses uncased BERT_BASE (12 layers, 768 units, 12 heads, 110M params) with batch size 64, learning rate 2e-5, 4 epochs, dropout 0.1. Results show significant gains over MFS, Lesk_ext+emb, Babelfy, IMS, IMS+emb, Bi-LSTM, Bi-LSTM+att+LEX+POS, GAS_ext, CAN^s, and HCAN. GlossBERT(Token-CLS) outperforms Sent-CLS, proving target highlighting matters. Sent-CLS-WS performs best overall, combining strengths. Improvements come from converting WSD to a sentence-pair task, expanding effective corpus, and leveraging BERT’s strength in sentence-level reasoning. The method avoids per-lemma classifier training, reducing feature engineering. It surpasses traditional and recent neural methods, achieving top results on SE07 and Verb, the most ambiguous datasets.

</details>

<details><summary>512 tokens · JSON · 427 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "bert_use": "Fine-tuned BERT for WSD using masked LM and next sentence prediction",
  "comparison": "Token-CLS > Sent-CLS; Sent-CLS-WS best overall; gloss integration key",
  "conclusion": "GlossBERT improves WSD via gloss pairs and BERT fine-tuning",
  "context_gloss_pairs": "Built per sense; form context-gloss sentence pairs; convert WSD to sentence-pair classification",
  "datasets": [
    "SemCor3.0 (training)",
    "SE07, SE3, SE13, SE15 (evaluation)"
  ],
  "gloss_role": "Defines senses; used in Lesk, graph methods; enhances neural models",
  "glossbert_method": "Creates pairs from all WordNet senses; treats WSD as sentence-pair task",
  "glossbert_models": [
    "Token-CLS: target token hidden state",
    "Sent-CLS: [CLS] token",
    "Sent-CLS-WS: [CLS] with weak supervision"
  ],
  "key_contributions": [
    "Build context-gloss pairs for all senses",
    "Propose three BERT-based models",
    "Achieve state-of-the-art on all-words WSD"
  ],
  "model_settings": {
    "batch_size": 64,
    "bert_variant": "uncased BERT_BASE",
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "learning_rate": "2e-5",
    "params": "110M"
  },
  "performance": "Outperforms MFS, Lesk, Babelfy, IMS, Bi-LSTM, GAS, CAN$^s$, HCAN; best on SE07 and Verb",
  "reasons_for_improvement": [
    "Converts WSD to sentence-pair task (like NLI)",
    "Leverages BERT's strength in sentence-pair classification"
  ],
  "weak_supervision": "Highlights target word; Sent-CLS-WS performs best",
  "wordnet_version": "3.0",
  "wsd_approaches": [
    "knowledge-based (WordNet, gloss, graphs)",
    "supervised (feature-based classifiers)"
  ],
  "wsd_definition": "Identify correct sense of ambiguous word in context"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 572 stored · 1 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) aims to identify the correct meaning of an ambiguous word in context, traditionally using knowledge-based methods like WordNet glosses or supervised models with handcrafted features. Recent neural approaches have struggled to fully exploit gloss information, despite using models like BERT. This paper introduces GlossBERT, a novel method that transforms WSD into a sentence-pair classification task by constructing context-gloss pairs—combining a sentence with a target word and its gloss from all WordNet senses. Each pair includes [CLS] and [SEP] tokens, and weak supervision highlights the target word in both context and gloss, improving alignment. The model fine-tunes BERT_BASE on these pairs, achieving state-of-the-art results on English all-words WSD benchmarks including SE2, SE3, SE07, SE13, and SE15, with training on SemCor3.0 and evaluation on SE07 as the development set.
>
> The method outperforms prior systems across the board. The MFS baseline selects the most frequent sense in training, while knowledge-based systems like Lesk$_{ext+emb}$ and Babelfy use gloss-context overlap or semantic graph structures. Traditional supervised methods such as IMS and IMS$_{+emb}$ rely on SVM classifiers with handcrafted features, while neural baselines like Bi-LSTM and Bi-LSTM$_{+att.+LEX+POS}$ use sequence modeling or multi-task learning. Recent neural models like GAS$_{ext}$, CAN$^s$, and HCAN incorporate gloss knowledge via memory networks or co-attention. Our approach, however, surpasses all of them, especially in SE07 and Verb—datasets with high ambiguity levels. GlossBERT(Token-CLS), which does not highlight the target, performs worse than the others, proving that gloss integration is essential. GlossBERT(Sent-CLS) improves upon this by highlighting the target in the sentence, while GlossBERT(Sent-CLS-WS), with weak highlighting, achieves the best performance overall, combining the strengths of both.
>
> The gains stem from two key innovations: first, converting WSD into a sentence-pair classification task mimics natural language inference, effectively expanding the training corpus and leveraging BERT’s strength in such tasks. Second, BERT’s ability to model complex sentence relationships allows it to better capture gloss-context alignment, surpassing traditional methods that require extensive feature engineering. Unlike word expert systems, GlossBERT uses a single classifier for all lemmas, eliminating the need for per-target training. It also outperforms recent neural models in usability and gloss utilization, showing that fine-tuning BERT on a sentence-pair task is a powerful strategy for WSD. The results confirm that structured gloss integration, combined with modern pre-trained language models, leads to significant performance improvements.

</details>

<details><summary>1,024 tokens · JSON · 608 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": [
    "Reduces need for per-lemma classifier training",
    "More intuitive than neural baselines",
    "Better utilizes gloss knowledge",
    "Outperforms traditional and recent neural methods on ambiguous datasets"
  ],
  "bert_in_wsd": "BERT is fine-tuned for WSD as a sentence-pair classification task using context-gloss pairs, improving gloss exploitation and achieving SOTA performance.",
  "bert_settings": {
    "batch_size": 64,
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "lr": "2e-5",
    "model": "uncased BERT_BASE",
    "params": "110M"
  },
  "comparison": "BERT(Token-CLS) baseline performs worse than traditional and neural methods, proving gloss integration is key; GlossBERT(Token-CLS) > GlossBERT(Sent-CLS); GlossBERT(Sent-CLS-WS) performs best overall due to combined strengths",
  "context_gloss_pairs": "Generated from WordNet senses; each pair includes a context sentence and gloss sentence, marked with [CLS] and [SEP] for BERT input.",
  "contribution": [
    "Construct context-gloss pairs from WordNet senses",
    "Propose three GlossBERT models",
    "Achieve SOTA on English all-words WSD datasets"
  ],
  "datasets": [
    "SemCor3.0 (training)",
    "SE2, SE3, SE07, SE13, SE15 (evaluation)",
    "SE07 (development set)"
  ],
  "gloss_usage": "WordNet glosses define word senses and are used to model context-sense relationships.",
  "glossbert_models": [
    "GlossBERT(Token-CLS): uses target token's hidden state, adds classification layer",
    "GlossBERT(Sent-CLS): uses [CLS] token, no target highlighting",
    "GlossBERT(Sent-CLS-WS): uses [CLS] with weak supervision to highlight target"
  ],
  "improvement_reasons": [
    "Convert WSD to sentence-pair classification task (like NLI), expanding effective corpus",
    "Leverage BERT's strength in sentence-pair tasks via unsupervised prediction tasks"
  ],
  "key_methods": [
    "Lesk algorithm (uses gloss for sense matching)",
    "graph-based methods (use semantic graph structure)",
    "supervised classifiers (train per lemma)"
  ],
  "performance": "Outperforms MFS, Lesk, Babelfy, IMS, Bi-LSTM, GAS$_{ext}$, CAN$^s$, HCAN; achieves significant gains on SE07 and Verb (highest ambiguity datasets)",
  "weak_supervision": "Adds gloss and context signals to highlight target; during testing, selects sense with highest 'yes' probability",
  "wordnet_version": "WordNet 3.0 used for gloss extraction",
  "wsd_approaches": [
    "knowledge-based (e.g., WordNet glosses, semantic graphs)",
    "supervised (manual features + classifier)",
    "neural-based (e.g., Bi-LSTM, BERT)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context using lexical or contextual cues"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 759 stored · 1 attempt(s) · accepted</summary>

> Word Sense Disambiguation (WSD) identifies the correct meaning of an ambiguous word in context, a core challenge in natural language processing. Traditional approaches rely on knowledge-based methods, such as the Lesk algorithm, which uses WordNet glosses and semantic overlap, or supervised models like word experts that leverage manually designed features and classifiers. While supervised methods often outperform knowledge-based ones, they require extensive feature engineering and are not scalable across all word forms. Recent neural models, including Bi-LSTM and attention-based frameworks, have improved performance but still fall short of the best word expert systems. This paper introduces a novel method that better leverages gloss information by transforming WSD into a sentence-pair classification task using pre-trained BERT.
>
> The approach constructs context-gloss pairs from all possible WordNet senses of a target word, combining a context sentence with a gloss sentence derived from the sense, and adding [CLS] and [SEP] markers for BERT input. A weak supervision signal highlights the target word in both sentences, improving alignment. Three BERT-based models are developed: GlossBERT(Token-CLS), which focuses on the target token’s hidden state; GlossBERT(Sent-CLS), which uses the [CLS] token for full sequence representation; and GlossBERT(Sent-CLS-WS), which combines both with weak supervision. These models are fine-tuned on BERT base, a 12-layer model with 768 hidden units, 12 attention heads, and 110 million parameters, using a batch size of 64, a learning rate of 2e-5, 4 epochs, and a dropout rate of 0.1.
>
> Experiments are conducted on five standard English all-words WSD datasets—SE2, SE3, SE07, SE13, and SE15—using SemCor3.0 for training and SE07 for development. Results show that the proposed method significantly outperforms prior state-of-the-art systems, especially on fine-grained disambiguation. The MFS baseline selects the most frequent sense in training, while knowledge-based systems like Lesk$_{ext+emb}$ and Babelfy use gloss-context overlap or semantic graph structures. Traditional word expert systems such as IMS and IMS$_{+emb}$ use SVM classifiers with local features, while neural methods like Bi-LSTM, Bi-LSTM$_{+att.+LEX+POS}$, GAS$_{ext}$, CAN$^s$, and HCAN incorporate gloss knowledge through various mechanisms. Our method, starting with BERT(Token-CLS) as a baseline, performs slightly worse than existing methods, proving that raw BERT alone does not yield performance gains. However, the gloss-informed variants—especially GlossBERT(Sent-CLS-WS)—outperform all others, demonstrating that leveraging gloss information through context-gloss pairs and weak supervision leads to substantial improvements.
>
> Notably, the method achieves significant gains on SE07 and Verb, datasets with the highest ambiguity levels in terms of sense diversity and POS complexity. GlossBERT(Token-CLS) outperforms GlossBERT(Sent-CLS), showing that highlighting the target word is important, while GlossBERT(Sent-CLS-WS) performs best overall, combining the strengths of both. The improvements stem from two key factors: first, converting WSD into a sentence-pair classification task—similar to natural language inference—effectively expands the training corpus by creating more diverse examples; second, BERT’s strong performance in sentence-level tasks enables better modeling of gloss-context relationships. This approach eliminates the need for per-lemma classifier training, reducing feature engineering effort and demonstrating that neural models can surpass traditional word expert systems in both performance and scalability.

</details>

<details><summary>2,048 tokens · JSON · 557 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": "Reduces feature engineering effort, avoids per-lemma classifier training, more intuitive than neural baselines, better uses gloss knowledge",
  "bert_in_wsd": "BERT is fine-tuned for WSD as a sentence-pair classification task using context-gloss pairs, improving gloss exploitation and performance.",
  "comparison": "GlossBERT outperforms MFS, Lesk$_{ext+emb}$, Babelfy, IMS, IMS$_{+emb}$, Bi-LSTM, Bi-LSTM$_{+att.+LEX+POS}$, GAS$_{ext}$, CAN$^s$, HCAN; BERT(Token-CLS) performs worse than traditional and neural methods, proving gloss integration is critical.",
  "context_gloss_pairs": "Each target word's WordNet senses generate gloss sentences paired with context to form input for BERT.",
  "datasets": [
    "SemCor3.0 (training)",
    "SE07, SE3, SE13, SE15 (evaluation)",
    "all from Senseval/SemEval competitions"
  ],
  "gloss_usage": "WordNet glosses define word senses and are used to model context-sense relationships in supervised neural models.",
  "glossbert_models": [
    "GlossBERT(Token-CLS): uses target token's hidden state",
    "GlossBERT(Sent-CLS): uses [CLS] token representation",
    "GlossBERT(Sent-CLS-WS): uses [CLS] with weak supervision"
  ],
  "improvement_reasons": [
    "Converts WSD to sentence-pair classification (like NLI), expanding effective corpus",
    "Leverages BERT's strength in sentence-pair tasks via unsupervised prediction tasks"
  ],
  "key_contribution": "Proposes GlossBERT to fully leverage gloss knowledge via context-gloss pairs and weak supervision in BERT-based WSD.",
  "model_settings": {
    "batch_size": 64,
    "dev_set": "SE07",
    "dropout": 0.1,
    "epochs": 4,
    "heads": 12,
    "hidden_size": 768,
    "layers": 12,
    "lr": "2e-5",
    "model": "uncased BERT_BASE",
    "params": "110M"
  },
  "performance": "Outperforms all prior methods, especially on SE07 and Verb (highest ambiguity datasets), achieving state-of-the-art results.",
  "weak_supervision": "Weak supervision in GlossBERT(Sent-CLS-WS) combines strengths of other methods and yields best performance in most cases.",
  "wordnet_version": "WordNet 3.0 used for gloss extraction",
  "wsd_approaches": [
    "knowledge-based (e.g., WordNet glosses, semantic graphs)",
    "supervised (manual features + classifier)",
    "neural-based (e.g., Bi-LSTM, BERT)"
  ],
  "wsd_definition": "Task of identifying the correct sense of an ambiguous word in context using lexical or contextual cues."
}
~~~~

</details>
