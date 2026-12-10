# QASPER paper 1906.00790

Public block 5 · 3 source chunks · [Exact data and annotations](0c1be0a4bce3ab.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/0c1be0a4bce3ab.md)

## Questions

<a name="q-c109a25d23a8c5c95af8697ef1ac51cd3bee93c67521af6d"></a>

### Do the hashtag and SemEval datasets contain only English data?

Question ID `c109a25d23a8c5c95af8697ef1ac51cd3bee93c67521af6d`

<details><summary>References and reader answers</summary>

**Accepted references**

- Yes
- Yes

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | unanswerable | 0.00 |
| 1,024 original reader, JSON | unanswerable | 0.00 |
| 2,048 original reader, paragraphs | unanswerable | 0.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | yes | 100.00 |
| 1,024 selected reader, JSON | unanswerable | 0.00 |
| Full paper, 1024 reader | unanswerable | 0.00 |
| Full paper, 1024 selected reader | yes | 100.00 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | unanswerable | 0.00 |
| Full paper, stock reader | Yes | 100.00 |
| stock recent text | unanswerable | 0.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | unanswerable | 0.00 |
| stock json | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We use two datasets for experiments (Table TABREF29 ): (a) STAN INLINEFORM0 , created by BIBREF10 BansalBV15, which consists of 1,108 unique English hashtags from 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36 along with their crowdsourced segmentations and our additional corrections; and (b) STAN INLINEFORM1 , our new expert curated dataset, which includes all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset.

**Annotation 2** · text

> We use two datasets for experiments (Table TABREF29 ): (a) STAN INLINEFORM0 , created by BIBREF10 BansalBV15, which consists of 1,108 unique English hashtags from 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36 along with their crowdsourced segmentations and our additional corrections; and (b) STAN INLINEFORM1 , our new expert curated dataset, which includes all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset.

</details>

<a name="q-3278efeb1fb7f569dfd6ef8627cdefb5955b93b612fe2902"></a>

### How is the dataset of hashtags sourced?

Question ID `3278efeb1fb7f569dfd6ef8627cdefb5955b93b612fe2902`

<details><summary>References and reader answers</summary>

**Accepted references**

- 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36, all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset
- Stanford Sentiment Analysis Dataset BIBREF36

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | Stanford Sentiment Analysis Dataset | 88.89 |
| 1,024 original reader, JSON | unanswerable | 0.00 |
| 2,048 original reader, paragraphs | unanswerable | 0.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | Stanford Sentiment Analysis Dataset | 88.89 |
| 1,024 selected reader, JSON | unanswerable | 0.00 |
| Full paper, 1024 reader | Stanford Sentiment Analysis Dataset | 88.89 |
| Full paper, 1024 selected reader | Stanford Sentiment Analysis Dataset | 88.89 |
| Full paper, 2048 reader | The Stanford Sentiment Analysis Dataset | 88.89 |
| Full paper, 512 reader | the Stanford Sentiment Analysis Dataset | 88.89 |
| Full paper, stock reader | The dataset of hashtags is sourced from the Stanford Sentiment Analysis Dataset. | 53.33 |
| stock recent text | The dataset of hashtags is sourced from the STAN INLINEFORM2 dataset, which includes 2,518 manually segmented hashtags. | 21.05 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | The STAN0 dataset is crowdsourced and corrected, while STAN1 is expert-curated. | 13.33 |
| stock json | The dataset of hashtags is expert-curated and consists of 12,594 unique hashtags from STAN1. | 33.33 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We use two datasets for experiments (Table TABREF29 ): (a) STAN INLINEFORM0 , created by BIBREF10 BansalBV15, which consists of 1,108 unique English hashtags from 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36 along with their crowdsourced segmentations and our additional corrections; and (b) STAN INLINEFORM1 , our new expert curated dataset, which includes all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset.

**Annotation 2** · text

> We use two datasets for experiments (Table TABREF29 ): (a) STAN INLINEFORM0 , created by BIBREF10 BansalBV15, which consists of 1,108 unique English hashtags from 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36 along with their crowdsourced segmentations and our additional corrections; and (b) STAN INLINEFORM1 , our new expert curated dataset, which includes all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset.

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

> Introduction
> A hashtag is a keyphrase represented as a sequence of alphanumeric characters plus underscore, preceded by the # symbol. Hashtags play a central role in online communication by providing a tool to categorize the millions of posts generated daily on Twitter, Instagram, etc. They are useful in search, tracking content about a certain topic BIBREF0 , BIBREF1 , or discovering emerging trends BIBREF2 .
> Hashtags often carry very important information, such as emotion BIBREF3 , sentiment BIBREF4 , sarcasm BIBREF5 , and named entities BIBREF6 , BIBREF7 . However, inferring the semantics of hashtags is non-trivial since many hashtags contain multiple tokens joined together, which frequently leads to multiple potential interpretations (e.g., lion head vs. lionhead). Table TABREF3 shows several examples of single- and multi-token hashtags. While most hashtags represent a mix of standard tokens, named entities and event names are prevalent and pose challenges to both human and automatic comprehension, as these are more likely to be rare tokens. Hashtags also tend to be shorter to allow fast typing, to attract attention or to satisfy length limitations imposed by some social media platforms. Thus, they tend to contain a large number of abbreviations or non-standard spelling variations (e.g., #iloveu4eva) BIBREF8 , BIBREF9 , which hinders their understanding.
> The goal of our study is to build efficient methods for automatically splitting a hashtag into a meaningful word sequence. Our contributions are:
> Our new dataset includes segmentation for 12,594 unique hashtags and their associated tweets annotated in a multi-step process for higher quality than the previous dataset of 1,108 hashtags BIBREF10 . We frame the segmentation task as a pairwise ranking problem, given a set of candidate segmentations. We build several neural architectures using this problem formulation which use corpus-based, linguistic and thesaurus based features. We further propose a multi-task learning approach which jointly learns segment ranking and single- vs. multi-token hashtag classification. The latter leads to an error reduction of 24.6% over the current state-of-the-art. Finally, we demonstrate the utility of our method by using hashtag segmentation in the downstream task of sentiment analysis. Feeding the automatically segmented hashtags to a state-of-the-art sentiment analysis method on the SemEval 2017 benchmark dataset results in a 2.6% increase in the official metric for the task.
> Background and Preliminaries
> Current approaches for hashtag segmentation can be broadly divided into three categories: (a) gazeteer and rule based BIBREF11 , BIBREF12 , BIBREF13 , (b) word boundary detection BIBREF14 , BIBREF15 , and (c) ranking with language model and other features BIBREF16 , BIBREF10 , BIBREF0 , BIBREF17 , BIBREF18 . Hashtag segmentation approaches draw upon work on compound splitting for languages such as German or Finnish BIBREF19 and word segmentation BIBREF20 for languages with no spaces between words such as Chinese BIBREF21 , BIBREF22 . Similar to our work, BIBREF10 BansalBV15 extract an initial set of candidate segmentations using a sliding window, then rerank them using a linear regression model trained on lexical, bigram and other corpus-based features. The current state-of-the-art approach BIBREF14 , BIBREF15 uses maximum entropy and CRF models with a combination of language model and hand-crafted features to predict if each character in the hashtag is the beginning of a new word.
> Generating Candidate Segmentations. Microsoft Word Breaker BIBREF16 is, among the existing methods, a strong baseline for hashtag segmentation, as reported in BIBREF14 and BIBREF10 . It employs a beam search algorithm to extract INLINEFORM0 best segmentations as ranked by the n-gram language model probability: INLINEFORM1
> where INLINEFORM0 is the word sequence of segmentation INLINEFORM1 and INLINEFORM2 is the window size. More sophisticated ranking strategies, such as Binomial and word length distribution based ranking, did not lead to a further improvement in performance BIBREF16 . The original Word Breaker was designed for segmenting URLs using language models trained on web data. In this paper, we reimplemented and tailored this approach to segmenting hashtags by using a language model specifically trained on Twitter data (implementation details in § SECREF26 ). The performance of this method itself is competitive with state-of-the-art methods (evaluation results in § SECREF46 ). Our proposed pairwise ranking method will effectively take the top INLINEFORM3 segmentations generated by this baseline as candidates for reranking.
> However, in prior work, the ranking scores of each segmentation were calculated independently, ignoring the relative order among the top INLINEFORM0 candidate segmentations. To address this limitation, we utilize a pairwise ranking strategy for the first time for this task and propose neural architectures to model this.
> Multi-task Pairwise Neural Ranking
> We propose a multi-task pairwise neural ranking approach to better incorporate and distinguish the relative order between the candidate segmentations of a given hashtag. Our model adapts to address single- and multi-token hashtags differently via a multi-task learning strategy without requiring additional annotations. In this section, we describe the task setup and three variants of pairwise neural ranking models (Figure FIGREF11 ).
> Segmentation as Pairwise Ranking
> The goal of hashtag segmentation is to divide a given hashtag INLINEFORM0 into a sequence of meaningful words INLINEFORM1 . For a hashtag of INLINEFORM2 characters, there are a total of INLINEFORM3 possible segmentations but only one, or occasionally two, of them ( INLINEFORM4 ) are considered correct (Table TABREF9 ).
> We transform this task into a pairwise ranking problem: given INLINEFORM0 candidate segmentations { INLINEFORM1 }, we rank them by comparing each with the rest in a pairwise manner. More specifically, we train a model to predict a real number INLINEFORM2 for any two candidate segmentations INLINEFORM3 and INLINEFORM4 of hashtag INLINEFORM5 , which indicates INLINEFORM6 is a better segmentation than INLINEFORM7 if positive, and vice versa. To quantify the quality of a segmentation in training, we define a gold scoring function INLINEFORM8 based on the similarities with the ground-truth segmentation INLINEFORM9 : INLINEFORM10
> We use the Levenshtein distance (minimum number of single-character edits) in this paper, although it is possible to use other similarity measurements as alternatives. We use the top INLINEFORM0 segmentations generated by Microsoft Word Breaker (§ SECREF2 ) as initial candidates.
> Pairwise Neural Ranking Model
> For an input candidate segmentation pair INLINEFORM0 , we concatenate their feature vectors INLINEFORM1 and INLINEFORM2 , and feed them into a feedforward network which emits a comparison score INLINEFORM3 . The feature vector INLINEFORM4 or INLINEFORM5 consists of language model probabilities using Good-Turing BIBREF23 and modified Kneser-Ney smoothing BIBREF24 , BIBREF25 , lexical and linguistic features (more details in § SECREF23 ). For training, we use all the possible pairs INLINEFORM6 of the INLINEFORM7 candidates as the input and their gold scores INLINEFORM8 as the target. The training objective is to minimize the Mean Squared Error (MSE): DISPLAYFORM0
> where INLINEFORM0 is the number of training examples.
> To aggregate the pairwise comparisons, we follow a greedy algorithm proposed by BIBREF26 cohen1998learning and used for preference ranking BIBREF27 . For each segmentation INLINEFORM0 in the candidate set INLINEFORM1 , we calculate a single score INLINEFORM2 , and find the segmentation INLINEFORM3 corresponding to the highest score. We repeat the same procedure after removing INLINEFORM4 from INLINEFORM5 , and continue until INLINEFORM6 reduces to an empty set. Figure FIGREF11 (a) shows the architecture of this model.
> Margin Ranking (MR) Loss
> As an alternative to the pairwise ranker (§ SECREF15 ), we propose a pairwise model which learns from candidate pairs INLINEFORM0 but ranks each individual candidate directly rather than relatively. We define a new scoring function INLINEFORM1 which assigns a higher score to the better candidate, i.e., INLINEFORM2 , if INLINEFORM3 is a better candidate than INLINEFORM4 and vice-versa. Instead of concatenating the features vectors INLINEFORM5 and INLINEFORM6 , we feed them separately into two identical feedforward networks with shared parameters. During testing, we use only one of the networks to rank the candidates based on the INLINEFORM7 scores. For training, we add a ranking layer on top of the networks to measure the violations in the ranking order and minimize the Margin Ranking Loss (MR): DISPLAYFORM0
> where INLINEFORM0 is the number of training samples. The architecture of this model is presented in Figure FIGREF11 (b).
> Adaptive Multi-task Learning
> Both models in § SECREF15 and § SECREF17 treat all the hashtags uniformly. However, different features address different types of hashtags. By design, the linguistic features capture named entities and multi-word hashtags that exhibit word shape patterns, such as camel case. The ngram probabilities with Good-Turing smoothing gravitate towards multi-word segmentations with known words, as its estimate for unseen ngrams depends on the fraction of ngrams seen once which can be very low BIBREF28 . The modified Kneser-Ney smoothing is more likely to favor segmentations that contain rare words, and single-word segmentations in particular. Please refer to § SECREF46 for a more detailed quantitative and qualitative analysis.
> To leverage this intuition, we introduce a binary classification task to help the model differentiate single-word from multi-word hashtags.

</details>

<details><summary>512 tokens · Paragraphs · 372 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a #, used to categorize and track content on social media platforms. It serves as a key tool for search, trend discovery, and sentiment analysis. Hashtags often encode emotional tone, sentiment, sarcasm, and named entities, but their meaning is complex due to abbreviations, non-standard spellings (e.g., #iloveu4eva), and ambiguous multi-token forms like "lion head" vs. "lionhead." These challenges make automatic segmentation difficult, especially for rare or compound terms.
>
> This study introduces a new dataset with segmentation annotations for 12,594 unique hashtags—significantly larger and more accurate than prior datasets of 1,108. The segmentation task is framed as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split. A neural model is trained to predict which segmentation is better by comparing pairs, using features derived from language models, lexical patterns, and linguistic rules.
>
> The approach improves upon existing methods by using a multi-task learning framework that simultaneously performs segmentation ranking and classifies hashtags as single- or multi-token. This dual task reduces errors by 24.6% compared to current state-of-the-art techniques. The model leverages a greedy aggregation strategy to select the best segmentation from a set of candidates, initially generated by a tailored version of Microsoft Word Breaker, trained on Twitter data.
>
> A margin ranking loss variant directly scores each candidate, improving efficiency. The model adapts to hashtag type: linguistic features help with named entities and camel-case patterns, while smoothing techniques favor known or rare word combinations. When applied to sentiment analysis on the SemEval 2017 benchmark, the segmented hashtags improve performance by 2.6% in the official metric.

</details>

<details><summary>512 tokens · JSON · 310 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "baseline": "Microsoft Word Breaker (reimplemented with Twitter-trained language model)",
  "challenges": [
    "multiple interpretations (e.g., lion head vs. lionhead)",
    "abbreviations and non-standard spellings (e.g., #iloveu4eva)",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": "12,594 unique hashtags with annotations, significantly larger than prior dataset (1,108)",
  "feature_types": [
    "language model (Good-Turing, modified Kneser-Ney)",
    "lexical",
    "linguistic"
  ],
  "hashtag_definition": "A sequence of alphanumeric characters and underscores preceded by #, used to categorize posts and track topics on social media.",
  "innovations": [
    "pairwise ranking strategy",
    "neural architectures with corpus, linguistic, and thesaurus features",
    "multi-task learning for segmentation and single-vs-multi-token classification"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "methodology": "framed as a pairwise ranking problem using candidate segmentations",
  "model_architectures": [
    "pairwise neural ranking",
    "margin ranking (MR) loss",
    "adaptive multi-task learning"
  ],
  "multi_task_benefit": "improves segmentation by distinguishing single- and multi-token hashtags without extra annotations",
  "performance": {
    "error_reduction": "24.6% over state-of-the-art",
    "sentiment_analysis_gain": "2.6% improvement on SemEval 2017 benchmark"
  },
  "segmentation_goal": "Split a hashtag into a meaningful word sequence"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 450 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a # symbol, used to categorize and organize content on social media platforms like Twitter and Instagram. It serves as a key tool for search, trend discovery, and content tracking. Hashtags often carry rich semantic information, including emotion, sentiment, sarcasm, and named entities, but their meaning is difficult to infer due to ambiguous or abbreviated forms. Many hashtags are short, designed for quick typing or platform length limits, and frequently include non-standard spellings or abbreviations—such as #iloveu4eva—making automatic understanding challenging.
>
> Our study focuses on automatically splitting hashtags into meaningful word sequences. We introduce a new dataset of 12,594 unique hashtags, significantly larger and more accurate than prior datasets with only 1,108 entries. We frame the segmentation task as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split. This approach improves upon traditional methods that rank segmentations independently, by considering the relative order between them. We develop neural architectures that use corpus-based, linguistic, and thesaurus-derived features to model these comparisons.
>
> We propose a multi-task learning framework that jointly learns segmentation ranking and single- vs. multi-token classification. This allows the model to adapt to different hashtag types without extra annotations. For instance, linguistic features help identify named entities and camel-case patterns, while language model features—using Good-Turing and modified Kneser-Ney smoothing—favor known word combinations or rare word segments. The multi-task approach reduces error by 24.6% compared to current state-of-the-art methods.
>
> We demonstrate the practical value of our segmentation method by applying it to sentiment analysis. When used with a state-of-the-art sentiment analysis model on the SemEval 2017 benchmark, our segmented hashtags improve performance by 2.6% in the official evaluation metric. This shows that accurate hashtag splitting enhances downstream natural language understanding tasks. Our method builds on and improves upon existing approaches like Microsoft Word Breaker, which uses a beam search and n-gram language model, but we tailor it to Twitter data and enhance it with a pairwise ranking strategy and neural modeling.

</details>

<details><summary>1,024 tokens · JSON · 357 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "baseline": "Microsoft Word Breaker (reimplemented with Twitter-trained language model) generates top candidates",
  "challenges": [
    "multiple interpretations (e.g., lion head vs. lionhead)",
    "abbreviations and non-standard spellings (e.g., #iloveu4eva)",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": "12,594 unique hashtags with annotations, significantly larger than prior dataset of 1,108",
  "downstream_utility": "improves sentiment analysis by 2.6% on SemEval 2017 benchmark when using segmented hashtags",
  "features_used": [
    "language model probabilities (Good-Turing, modified Kneser-Ney)",
    "lexical and linguistic features"
  ],
  "hashtag_definition": "A sequence of alphanumeric characters and underscores preceded by #, used to categorize posts and track topics on social media.",
  "innovations": [
    "pairwise ranking strategy to model relative order of segmentations",
    "multi-task learning to jointly learn segmentation ranking and single-vs-multi-token classification",
    "error reduction of 24.6% over state-of-the-art"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "loss_functions": [
    "Mean Squared Error (MSE)",
    "Margin Ranking Loss (MR)"
  ],
  "methodology": "framed as a pairwise ranking problem using candidate segmentations",
  "model_architectures": [
    "pairwise neural ranking (greedy aggregation)",
    "margin ranking (direct candidate scoring)"
  ],
  "multi-task_benefit": "distinguishes single- and multi-token hashtags without extra annotations",
  "segmentation_goal": "Automatically split a hashtag into a meaningful word sequence",
  "training_approach": "pairwise comparisons using Levenshtein distance to measure similarity to ground truth"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 490 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a # symbol, used to categorize and organize content on social media platforms like Twitter and Instagram. It serves as a key tool for search, trend discovery, and content tracking. Hashtags often carry rich semantic information, including emotion, sentiment, sarcasm, and named entities, but their meaning is difficult to infer due to ambiguous or abbreviated forms. Many hashtags are short, designed for quick typing or platform constraints, and frequently include non-standard spellings or abbreviations—such as #iloveu4eva—making automatic understanding challenging.
>
> Our study focuses on automatically splitting hashtags into meaningful word sequences. We introduce a new dataset of 12,594 unique hashtags, significantly larger and more accurate than prior datasets with only 1,108 entries. We frame the segmentation task as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split. This approach improves upon traditional methods that rank segmentations independently, by considering the relative order between them. We develop neural architectures that use corpus-based, linguistic, and thesaurus-derived features to model these comparisons.
>
> We propose a multi-task learning framework that jointly learns segmentation ranking and classification of single- versus multi-token hashtags. This dual-task setup allows the model to better distinguish between different types of hashtags without requiring extra annotations. The multi-task approach reduces error rates by 24.6% compared to current state-of-the-art methods. We also demonstrate the practical value of our segmentation by applying it to sentiment analysis on the SemEval 2017 benchmark, achieving a 2.6% improvement in performance.
>
> Existing methods fall into three categories: rule-based gazetteers, word boundary detection, and language model-based ranking. The state-of-the-art uses maximum entropy or CRF models with hand-crafted features. Microsoft Word Breaker, a baseline method, generates top candidate segmentations using an n-gram language model. We reimplement it with a Twitter-specific model, achieving competitive results. Our pairwise ranking models outperform this by evaluating candidate pairs and using a greedy aggregation strategy to select the best segmentation. Two neural variants are proposed: one based on pairwise comparison with mean squared error, and another using margin ranking loss to directly rank candidates. These models leverage linguistic and probabilistic features, with the multi-task component enhancing performance for rare or named entity-heavy hashtags.

</details>

<details><summary>2,048 tokens · JSON · 363 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "baseline_method": "Microsoft Word Breaker (reimplemented with Twitter-trained language model)",
  "candidate_generation": "top K segmentations from Word Breaker used as initial candidates",
  "challenges": [
    "multiple interpretations (e.g., lion head vs. lionhead)",
    "abbreviations and non-standard spellings (e.g., #iloveu4eva)",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": {
    "annotation": "multi-step process for higher quality",
    "improvement": "24.6% error reduction over prior dataset of 1108 hashtags",
    "size": 12594
  },
  "design_advantage": "differentiates single- and multi-token hashtags without extra annotations",
  "feature_types": [
    "language model (Good-Turing, modified Kneser-Ney)",
    "lexical",
    "linguistic"
  ],
  "greedy_aggregation": "iteratively selects best segmentation by comparing pairs, removing selected one each time",
  "hashtag_definition": "A sequence of alphanumeric characters and underscores preceded by #, used to categorize posts and track topics on social media.",
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "model_types": [
    "pairwise neural ranking",
    "margin ranking (MR) loss",
    "adaptive multi-task learning"
  ],
  "multi_task_learning": "jointly learns segmentation ranking and single-vs-multi-token classification to improve accuracy",
  "performance_impact": "2.6% increase in sentiment analysis accuracy on SemEval 2017 benchmark",
  "ranking_method": "uses pairwise comparisons to rank segmentations, with gold score based on Levenshtein distance to ground truth",
  "segmentation_approach": "framed as a pairwise ranking problem using candidate segmentations",
  "training_objective": "minimize Mean Squared Error (MSE) or Margin Ranking Loss (MR)"
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

> The binary classifier takes hashtag features INLINEFORM0 as the input and outputs INLINEFORM1 , which represents the probability of INLINEFORM2 being a multi-word hashtag. INLINEFORM3 is used as an adaptive gating value in our multi-task learning setup. The gold labels for this task are obtained at no extra cost by simply verifying whether the ground-truth segmentation has multiple words. We train the pairwise segmentation ranker and the binary single- vs. multi-token hashtag classifier jointly, by minimizing INLINEFORM4 for the pairwise ranker and the Binary Cross Entropy Error ( INLINEFORM5 ) for the classifier: DISPLAYFORM0
> where INLINEFORM0 is the adaptive gating value, INLINEFORM1 indicates if INLINEFORM2 is actually a multi-word hashtag and INLINEFORM3 is the number of training examples. INLINEFORM4 and INLINEFORM5 are the weights for each loss. For our experiments, we apply equal weights.
> More specifically, we divide the segmentation feature vector INLINEFORM0 into two subsets: (a) INLINEFORM1 with modified Kneser-Ney smoothing features, and (b) INLINEFORM2 with Good-Turing smoothing and linguistic features. For an input candidate segmentation pair INLINEFORM3 , we construct two pairwise vectors INLINEFORM4 and INLINEFORM5 by concatenation, then combine them based on the adaptive gating value INLINEFORM6 before feeding them into the feedforward network INLINEFORM7 for pairwise ranking: DISPLAYFORM0
> We use summation with padding, as we find this simple ensemble method achieves similar performance in our experiments as the more complex multi-column networks BIBREF29 . Figure FIGREF11 (c) shows the architecture of this model. An analogue multi-task formulation can also be used for the Margin Ranking loss as: DISPLAYFORM0
> Features
> We use a combination of corpus-based and linguistic features to rank the segmentations. For a candidate segmentation INLINEFORM0 , its feature vector INLINEFORM1 includes the number of words in the candidate, the length of each word, the proportion of words in an English dictionary or Urban Dictionary BIBREF30 , ngram counts from Google Web 1TB corpus BIBREF31 , and ngram probabilities from trigram language models trained on the Gigaword corpus BIBREF32 and 1.1 billion English tweets from 2010, respectively. We train two language models on each corpus: one with Good-Turing smoothing using SRILM BIBREF33 and the other with modified Kneser-Ney smoothing using KenLM BIBREF34 . We also add boolean features, such as if the candidate is a named-entity present in the list of Wikipedia titles, and if the candidate segmentation INLINEFORM2 and its corresponding hashtag INLINEFORM3 satisfy certain word-shapes (more details in appendix SECREF61 ).
> Similarly, for hashtag INLINEFORM0 , we extract the feature vector INLINEFORM1 consisting of hashtag length, ngram count of the hashtag in Google 1TB corpus BIBREF31 , and boolean features indicating if the hashtag is in an English dictionary or Urban Dictionary, is a named-entity, is in camel case, ends with a number, and has all the letters as consonants. We also include features of the best-ranked candidate by the Word Breaker model.
> Implementation Details
> We use the PyTorch framework to implement our multi-task pairwise ranking model. The pairwise ranker consists of an input layer, three hidden layers with eight nodes in each layer and hyperbolic tangent ( INLINEFORM0 ) activation, and a single linear output node. The auxiliary classifier consists of an input layer, one hidden layer with eight nodes and one output node with sigmoid activation. We use the Adam algorithm BIBREF35 for optimization and apply a dropout of 0.5 to prevent overfitting. We set the learning rate to 0.01 and 0.05 for the pairwise ranker and auxiliary classifier respectively. For each experiment, we report results obtained after 100 epochs.
> For the baseline model used to extract the INLINEFORM0 initial candidates, we reimplementated the Word Breaker BIBREF16 as described in § SECREF2 and adapted it to use a language model trained on 1.1 billion tweets with Good-Turing smoothing using SRILM BIBREF33 to give a better performance in segmenting hashtags (§ SECREF46 ). For all our experiments, we set INLINEFORM1 .
> Hashtag Segmentation Data
> We use two datasets for experiments (Table TABREF29 ): (a) STAN INLINEFORM0 , created by BIBREF10 BansalBV15, which consists of 1,108 unique English hashtags from 1,268 randomly selected tweets in the Stanford Sentiment Analysis Dataset BIBREF36 along with their crowdsourced segmentations and our additional corrections; and (b) STAN INLINEFORM1 , our new expert curated dataset, which includes all 12,594 unique English hashtags and their associated tweets from the same Stanford dataset.
> Experiments
> In this section, we present experimental results that compare our proposed method with the other state-of-the-art approaches on hashtag segmentation datasets. The next section will show experiments of applying hashtag segmentation to the popular task of sentiment analysis.
> Existing Methods
> We compare our pairwise neural ranker with the following baseline and state-of-the-art approaches:
> The original hashtag as a single token;
> A rule-based segmenter, which employs a set of word-shape rules with an English dictionary BIBREF13 ;
> A Viterbi model which uses word frequencies from a book corpus BIBREF0 ;
> The specially developed GATE Hashtag Tokenizer from the open source toolkit, which combines dictionaries and gazetteers in a Viterbi-like algorithm BIBREF11 ;
> A maximum entropy classifier (MaxEnt) trained on the STAN INLINEFORM0 training dataset. It predicts whether a space should be inserted at each position in the hashtag and is the current state-of-the-art BIBREF14 ;
> Our reimplementation of the Word Breaker algorithm which uses beam search and a Twitter ngram language model BIBREF16 ;
> A pairwise linear ranker which we implemented for comparison purposes with the same features as our neural model, but using perceptron as the underlying classifier BIBREF38 and minimizing the hinge loss between INLINEFORM0 and a scoring function similar to INLINEFORM1 . It is trained on the STAN INLINEFORM2 dataset.
> Evaluation Metrics
> We evaluate the performance by the top INLINEFORM0 ( INLINEFORM1 ) accuracy (A@1, A@2), average token-level F INLINEFORM2 score (F INLINEFORM3 @1), and mean reciprocal rank (MRR). In particular, the accuracy and MRR are calculated at the segmentation-level, which means that an output segmentation is considered correct if and only if it fully matches the human segmentation. Average token-level F INLINEFORM4 score accounts for partially correct segmentation in the multi-token hashtag cases.
> Results
> Tables TABREF32 and TABREF33 show the results on the STAN INLINEFORM0 and STAN INLINEFORM1 datasets, respectively. All of our pairwise neural rankers are trained on the 2,518 manually segmented hashtags in the training set of STAN INLINEFORM2 and perform favorably against other state-of-the-art approaches. Our best model (MSE+multitask) that utilizes different features adaptively via a multi-task learning procedure is shown to perform better than simply combining all the features together (MR and MSE). We highlight the 24.6% error reduction on STAN INLINEFORM3 and 16.5% on STAN INLINEFORM4 of our approach over the previous SOTA BIBREF14 on the Multi-token hashtags, and the importance of having a separate evaluation of multi-word cases as it is trivial to obtain 100% accuracy for Single-token hashtags. While our hashtag segmentation model is achieving a very high accuracy@2, to be practically useful, it remains a challenge to get the top one predication exactly correct. Some hashtags are very difficult to interpret, e.g., #BTVbrownSMB refers to the Social Media Breakfast (SMB) in Burlington, Vermont (BTV).
> The improved Word Breaker with our addition of a Twitter-specific language model is a very strong baseline, which echos the findings of the original Word Breaker paper BIBREF16 that having a large in-domain language model is extremely helpful for word segmentation tasks. It is worth noting that the other state-of-the-art system BIBREF14 also utilized a 4-gram language model trained on 476 million tweets from 2009.
> Analysis and Discussion
> To empirically illustrate the effectiveness of different features on different types of hashtags, we show the results for models using individual feature sets in pairwise ranking models (MSE) in Table TABREF45 . Language models with modified Kneser-Ney smoothing perform best on single-token hashtags, while Good-Turing and Linguistic features work best on multi-token hashtags, confirming our intuition about their usefulness in a multi-task learning approach. Table TABREF47 shows a qualitative analysis with the first column ( INLINEFORM0 INLINEFORM1 INLINEFORM2 ) indicating which features lead to correct or wrong segmentations, their count in our data and illustrative examples with human segmentation.
> As expected, longer hashtags with more than three tokens pose greater challenges and the segmentation-level accuracy of our best model (MSE+multitask) drops to 82.1%. For many error cases, our model predicts a close-to-correct segmentation, e.g., #youbrownknowyoubrownupttoobrownearly, #iseebrownlondoniseebrownfrance, which is also reflected by the higher token-level F INLINEFORM0 scores across hashtags with different lengths (Figure FIGREF51 ).
> Since our approach heavily relies on building a Twitter language model, we experimented with its sizes and show

</details>

<details><summary>512 tokens · Paragraphs · 399 stored · 2 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by #, used to categorize and track content. It encodes sentiment, sarcasm, and named entities, but meaning is complex due to abbreviations, non-standard spellings, and ambiguous forms like "lion head" vs. "lionhead."
>
> This study introduces a dataset with segmentation annotations for 12,594 unique hashtags—larger and more accurate than prior datasets of 1,108. The segmentation task is framed as a pairwise ranking problem, where candidate splits are compared and ranked. A neural model predicts the best segmentation using language model, lexical, and linguistic features.
>
> The model uses multi-task learning to jointly perform segmentation ranking and classify hashtags as single- or multi-token. This reduces errors by 24.6% compared to state-of-the-art methods. It uses a greedy aggregation strategy to select the best split from candidates generated by a Word Breaker model trained on 1.1 billion tweets with Good-Turing smoothing.
>
> Features include word count, length, dictionary matches (English, Urban Dictionary), ngram counts from Google Web 1TB and Gigaword, trigram probabilities, and boolean features like camel case, named entities, or ending with numbers. The binary classifier uses an adaptive gating value to determine if a hashtag is multi-word. The model jointly minimizes margin ranking loss and binary cross-entropy error with equal weights.
>
> A feedforward network with three hidden layers and hyperbolic tangent activation processes concatenated feature vectors. The model is trained on 2,518 manually segmented hashtags from STAN INLINEFORM1. It reduces multi-token error by 24.6% on STAN INLINEFORM0 and 16.5% on STAN INLINEFORM1. Accuracy drops to 82.1% for hashtags with more than three tokens. Long, complex hashtags often yield close-to-correct but not exact segmentations.

</details>

<details><summary>512 tokens · JSON · 388 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "baseline": "Word Breaker (Twitter-trained, Good-Turing, SRILM)",
  "challenges": [
    "ambiguous forms (e.g., lion head vs. lionhead)",
    "abbreviations (e.g., #iloveu4eva)",
    "rare tokens in named entities",
    "short length"
  ],
  "dataset": "12,594 unique hashtags (STAN1, expert-curated)",
  "evaluation": "A@1, A@2, F1@1, MRR",
  "feature_details": {
    "corpus": "Google 1TB, Gigaword, 1.1B tweets",
    "gating": "adaptive weighting of feature subsets",
    "language_models": "Good-Turing (SRILM), modified Kneser-Ney (KenLM)",
    "linguistic": "dictionary matches, named entities, word shapes"
  },
  "feature_types": [
    "language model (Good-Turing, modified Kneser-Ney)",
    "lexical",
    "linguistic"
  ],
  "hashtag_definition": "alphanumeric sequence preceded by #, used for topic tracking",
  "innovations": [
    "pairwise ranking",
    "multi-task learning",
    "adaptive gating for feature weighting"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "detect sentiment, sarcasm",
    "identify named entities"
  ],
  "methodology": "pairwise ranking of candidate segmentations",
  "model_architectures": [
    "feedforward network (3 hidden layers, 8 nodes, tanh)",
    "margin ranking loss",
    "binary cross-entropy loss",
    "equal weights"
  ],
  "notable_findings": "modified Kneser-Ney best for single-token; Good-Turing + linguistic best for multi-token; longer hashtags (>3 tokens) harder; model predicts close-to-correct for ambiguous cases like #BTVbrownSMB",
  "performance": {
    "a1_accuracy": "high, but top-1 often incorrect",
    "error_reduction": "24.6% over SOTA",
    "segmentation_accuracy": "82.1% on 3+ token hashtags"
  },
  "segmentation_goal": "split into meaningful word sequence"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 664 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a #, used to categorize and organize content on social media platforms. It carries semantic richness—such as emotion, sentiment, and named entities—but its meaning is often ambiguous due to abbreviations, non-standard spellings, or context-dependent forms like #iloveu4eva. Our work focuses on automatically splitting hashtags into meaningful word sequences, addressing the challenge of interpreting these short, often irregular forms.
>
> We introduce a new dataset of 12,594 unique English hashtags, significantly larger and more accurate than prior datasets with only 1,108 entries. This dataset, derived from the Stanford Sentiment Analysis Dataset, includes expert-curated segmentations and is used to train and evaluate our models. We frame hashtag segmentation as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split, improving upon traditional methods that evaluate segmentations in isolation.
>
> Our model uses a multi-task learning framework that jointly learns segmentation ranking and single- vs. multi-token classification. It takes hashtag features as input and outputs a probability indicating whether a hashtag is multi-word. A binary classifier uses this to determine if a hashtag should be split, with the decision based on features like word length, dictionary presence, camel case, and named-entity matches. The model applies adaptive gating to balance the influence of different feature sets—modified Kneser-Ney smoothing for single-token cases and Good-Turing smoothing with linguistic features for multi-token cases.
>
> The architecture includes a feedforward network with three hidden layers (eight nodes each, hyperbolic tangent activation) and a linear output, trained using Adam optimization with dropout of 0.5. We train both the pairwise ranker and the binary classifier jointly, minimizing a weighted combination of pairwise ranking loss and binary cross-entropy error, with equal weights applied. The model is implemented in PyTorch and trained for 100 epochs on the STAN dataset, using a reimplementation of Word Breaker with a Twitter-specific language model trained on 1.1 billion tweets.
>
> We compare our method to several baselines: the original hashtag as a single token, rule-based segmenters, Viterbi models, MaxEnt classifiers, and the GATE Hashtag Tokenizer. Our approach reduces error by 24.6% on the STAN dataset and 16.5% on our new dataset compared to the previous state-of-the-art. It achieves high accuracy at the top two predictions (A@2), though top-one accuracy remains challenging, especially for long hashtags with more than three tokens, where segmentation-level accuracy drops to 82.1%.
>
> The model performs best when features are adapted to hashtag type: modified Kneser-Ney smoothing excels in single-token cases, while Good-Turing and linguistic features improve multi-token segmentation. Qualitative analysis shows that the model often produces near-correct splits, such as #youbrownknowyoubrownupttoobrownearly, which reflects in higher token-level F-scores across lengths. Despite its strengths, some hashtags remain ambiguous—like #BTVbrownSMB, which refers to a local breakfast in Burlington, Vermont—highlighting the ongoing difficulty in fully automating semantic interpretation.

</details>

<details><summary>1,024 tokens · JSON · 744 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "baseline": "Microsoft Word Breaker (reimplemented with Twitter-trained language model) generates top candidates",
  "challenges": [
    "multiple interpretations (e.g., lion head vs. lionhead)",
    "abbreviations and non-standard spellings (e.g., #iloveu4eva)",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": "12,594 unique hashtags with annotations (STAN1), significantly larger than prior dataset of 1,108 (STAN0)",
  "difficult_cases": "e.g., #BTVbrownSMB refers to Social Media Breakfast in Burlington, Vermont",
  "downstream_utility": "improves sentiment analysis by 2.6% on SemEval 2017 benchmark when using segmented hashtags",
  "epochs": "100",
  "error_reduction": "24.6% over state-of-the-art on STAN1 (multi-token), 16.5% on STAN0",
  "evaluation_metrics": [
    "top-1 and top-2 accuracy (A@1, A@2)",
    "average token-level F1 score (F1@1)",
    "mean reciprocal rank (MRR)",
    "segmentation-level accuracy (full match required)"
  ],
  "feature_analysis": "modified Kneser-Ney smoothing effective for single-token; Good-Turing + linguistic features optimal for multi-token hashtags",
  "features_used": [
    "Good-Turing and modified Kneser-Ney language model probabilities",
    "lexical features: word length, ngram counts (Google 1TB, Gigaword, tweets)",
    "linguistic features: dictionary matches (Urban/English), camel case, consonant-only, named entities",
    "boolean features: word shapes, dictionary presence"
  ],
  "implementation": "PyTorch framework",
  "innovations": [
    "pairwise ranking strategy to model relative order of segmentations",
    "multi-task learning to jointly learn segmentation ranking and single-vs-multi-token classification",
    "adaptive gating value to dynamically weight features",
    "feature subset selection: modified Kneser-Ney for single-token, Good-Turing + linguistic for multi-token"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "language_model": "trained on 1.1 billion tweets (Good-Turing with SRILM, modified Kneser-Ney with KenLM)",
  "learning_rate": "0.01 (pairwise ranker), 0.05 (auxiliary classifier)",
  "loss_functions": [
    "Mean Squared Error (MSE)",
    "Margin Ranking Loss (MR)",
    "Binary Cross Entropy Error (BCE)",
    "adaptive weighting of losses"
  ],
  "methodology": "framed as a pairwise ranking problem using candidate segmentations",
  "model_architectures": [
    "pairwise neural ranking (greedy aggregation)",
    "margin ranking (direct candidate scoring)",
    "feedforward network with 3 hidden layers (8 nodes, tanh activation)",
    "auxiliary binary classifier (1 hidden layer, sigmoid output)"
  ],
  "model_comparison": [
    "original Word Breaker (baseline)",
    "rule-based segmenter",
    "Viterbi model",
    "MaxEnt classifier",
    "GATE Hashtag Tokenizer",
    "pairwise linear ranker (perceptron, hinge loss)"
  ],
  "multi_task_benefit": "distinguishes single- and multi-token hashtags without extra annotations",
  "optimization": "Adam algorithm with 0.5 dropout",
  "performance_notes": "high A@2 accuracy, but top-1 prediction remains challenging; longer hashtags (>3 tokens) reduce segmentation-level accuracy to 82.1%; model performs best on multi-token cases with linguistic and Good-Turing features",
  "segmentation_goal": "Automatically split a hashtag into a meaningful word sequence",
  "training_approach": "pairwise comparisons using Levenshtein distance to measure similarity to ground truth"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 680 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a #, used to categorize and organize content on social media platforms. It carries semantic richness—such as emotion, sentiment, and named entities—but its meaning is often ambiguous due to abbreviations, non-standard spellings, or context-dependent forms like #iloveu4eva. Our study focuses on automatically splitting hashtags into meaningful word sequences, using a new dataset of 12,594 unique English hashtags—significantly larger and more accurate than prior datasets with only 1,108 entries.
>
> We frame the segmentation task as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split. This approach improves upon traditional methods by evaluating relative orderings between segmentations. We develop neural models that use corpus-based, linguistic, and thesaurus-derived features to model these comparisons. A multi-task learning framework jointly trains a pairwise ranker and a binary classifier to distinguish single- from multi-token hashtags, reducing error rates by 24.6% compared to state-of-the-art methods.
>
> The binary classifier takes hashtag features as input and outputs a probability indicating whether the hashtag is multi-word. This label is derived from the ground-truth segmentation, requiring no extra annotations. The model uses an adaptive gating value to balance the influence of features during training. We train both components jointly by minimizing a weighted combination of mean squared error for the pairwise ranker and binary cross-entropy for the classifier, with equal weights applied in experiments.
>
> Input features include word count, length, dictionary matches (English or Urban Dictionary), n-gram counts from Google Web 1TB and Gigaword corpora, and trigram language model probabilities trained on tweets. Two language models are used: one with Good-Turing smoothing and another with modified Kneser-Ney smoothing. Boolean features such as named-entity presence in Wikipedia, camel case, number endings, and consonant-only patterns are also included. The model architecture consists of three hidden layers with eight nodes each and hyperbolic tangent activation, followed by a linear output. An auxiliary classifier with one hidden layer and sigmoid activation handles the binary classification.
>
> We reimplement Word Breaker with a Twitter-specific language model trained on 1.1 billion tweets, achieving strong baseline performance. Our neural models outperform this baseline and other state-of-the-art methods, including MaxEnt, rule-based systems, and Viterbi models. Experiments on STAN and our curated STAN1 datasets show our best model (MSE+multitask) achieves 24.6% and 16.5% error reduction on multi-token hashtags, respectively. Accuracy drops to 82.1% for hashtags with more than three tokens, reflecting the difficulty of long, ambiguous forms.
>
> Longer hashtags remain challenging, with some cases like #BTVbrownSMB referring to a specific location. While top-1 accuracy is high, achieving exact correctness remains difficult. Our analysis shows that modified Kneser-Ney smoothing works best for single-token hashtags, while Good-Turing and linguistic features improve performance on multi-token cases. The model performs well in token-level F-scores, indicating strong partial correctness. The approach is validated through sentiment analysis on SemEval 2017, where it improves performance by 2.6%.

</details>

<details><summary>2,048 tokens · JSON · 536 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "architecture": "3 hidden layers (8 nodes, tanh), linear output; auxiliary classifier with 1 hidden layer (8 nodes, sigmoid)",
  "baseline_method": "Microsoft Word Breaker (reimplemented with Twitter-trained language model)",
  "candidate_generation": "top K segmentations from Word Breaker used as initial candidates",
  "challenges": [
    "multiple interpretations",
    "abbreviations and non-standard spellings",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": {
    "annotation": "multi-step process for higher quality",
    "improvement": "24.6% error reduction over prior dataset",
    "size": 12594
  },
  "design_advantage": "differentiates single- and multi-token hashtags without extra annotations",
  "evaluation_metrics": [
    "A@1",
    "A@2",
    "F1@1",
    "MRR"
  ],
  "feature_types": [
    "language model (Good-Turing, modified Kneser-Ney)",
    "lexical",
    "linguistic",
    "boolean (named-entity, camel case, consonant-only)",
    "ngram counts",
    "ngram probabilities"
  ],
  "greedy_aggregation": "iteratively selects best segmentation by comparing pairs",
  "hashtag_definition": "A sequence of alphanumeric characters and underscores preceded by #, used to categorize posts and track topics on social media.",
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "loss_weights": "equal",
  "model_types": [
    "pairwise neural ranking",
    "margin ranking",
    "adaptive multi-task learning"
  ],
  "multi_task_learning": "jointly learns segmentation ranking and single-vs-multi-token classification",
  "optimization": "Adam, learning rate 0.01 (ranker), 0.05 (classifier), dropout 0.5",
  "performance_impact": "2.6% increase in sentiment analysis accuracy",
  "ranking_method": "pairwise comparisons with Levenshtein distance",
  "results": {
    "STAN_0": {
      "accuracy@2": "high",
      "error_reduction": "24.6%",
      "multi_token_performance": "16.5% error reduction",
      "segmentation_accuracy": "82.1% for >3-token hashtags"
    },
    "STAN_1": {
      "accuracy@2": "high",
      "error_reduction": "24.6%",
      "multi_token_performance": "16.5% error reduction",
      "segmentation_accuracy": "82.1% for >3-token hashtags"
    },
    "error_cases": [
      "#BTVbrownSMB",
      "#youbrownknowyoubrownupttoobrownearly"
    ],
    "feature_analysis": {
      "Good_Turing": "multi-token",
      "linguistic": "multi-token",
      "modified_Kneser_Ney": "single-token"
    }
  },
  "segmentation_approach": "framed as pairwise ranking problem",
  "training_objective": "minimize MSE or Margin Ranking Loss"
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

> the results in Figure FIGREF52 . Our approach can perform well even with access to a smaller amount of tweets. The drop in F INLINEFORM0 score for our pairwise neural ranker is only 1.4% and 3.9% when using the language models trained on 10% and 1% of the total 1.1 billion tweets, respectively.
> Language use in Twitter changes with time BIBREF9 . Our pairwise ranker uses language models trained on the tweets from the year 2010. We tested our approach on a set of 500 random English hashtags posted in tweets from the year 2019 and show the results in Table TABREF55 . With a segmentation-level accuracy of 94.6% and average token-level F INLINEFORM0 score of 95.6%, our approach performs favorably on 2019 hashtags.
> Extrinsic Evaluation: Twitter Sentiment Analysis
> We attempt to demonstrate the effectiveness of our hashtag segmentation system by studying its impact on the task of sentiment analysis in Twitter BIBREF39 , BIBREF40 , BIBREF41 . We use our best model (MSE+multitask), under the name HashtagMaster, in the following experiments.
> Experimental Setup
> We compare the performance of the BiLSTM+Lex BIBREF42 sentiment analysis model under three configurations: (a) tweets with hashtags removed, (b) tweets with hashtags as single tokens excluding the # symbol, and (c) tweets with hashtags as segmented by our system, HashtagMaster. BiLSTM+Lex is a state-of-the-art open source system for predicting tweet-level sentiment BIBREF43 . It learns a context-sensitive sentiment intensity score by leveraging a Twitter-based sentiment lexicon BIBREF44 . We use the same settings as described by BIBREF42 teng-vo-zhang:2016:EMNLP2016 to train the model.
> We use the dataset from the Sentiment Analysis in Twitter shared task (subtask A) at SemEval 2017 BIBREF41 . Given a tweet, the goal is to predict whether it expresses POSITIVE, NEGATIVE or NEUTRAL sentiment. The training and development sets consist of 49,669 tweets and we use 40,000 for training and the rest for development. There are a total of 12,284 tweets containing 12,128 hashtags in the SemEval 2017 test set, and our hashtag segmenter ended up splitting 6,975 of those hashtags present in 3,384 tweets.
> Results and Analysis
> In Table TABREF59 , we report the results based on the 3,384 tweets where HashtagMaster predicted a split, as for the rest of tweets in the test set, the hashtag segmenter would neither improve nor worsen the sentiment prediction. Our hashtag segmenter successfully improved the sentiment analysis performance by 2% on average recall and F INLINEFORM0 comparing to having hashtags unsegmented. This improvement is seemingly small but decidedly important for tweets where sentiment-related information is embedded in multi-word hashtags and sentiment prediction would be incorrect based only on the text (see Table TABREF60 for examples). In fact, 2,605 out of the 3,384 tweets have multi-word hashtags that contain words in the Twitter-based sentiment lexicon BIBREF44 and 125 tweets contain sentiment words only in the hashtags but not in the rest of the tweet. On the entire test set of 12,284 tweets, the increase in the average recall is 0.5%.
> Other Related Work
> Automatic hashtag segmentation can improve the performance of many applications besides sentiment analysis, such as text classification BIBREF13 , named entity linking BIBREF10 and modeling user interests for recommendations BIBREF45 . It can also help in collecting data of higher volume and quality by providing a more nuanced interpretation of its content, as shown for emotion analysis BIBREF46 , sarcasm and irony detection BIBREF11 , BIBREF47 . Better semantic analysis of hashtags can also potentially be applied to hashtag annotation BIBREF48 , to improve distant supervision labels in training classifiers for tasks such as sarcasm BIBREF5 , sentiment BIBREF4 , emotions BIBREF3 ; and, more generally, as labels for pre-training representations of words BIBREF49 , sentences BIBREF50 , and images BIBREF51 .
> Conclusion
> We proposed a new pairwise neural ranking model for hashtag segmention and showed significant performance improvements over the state-of-the-art. We also constructed a larger and more curated dataset for analyzing and benchmarking hashtag segmentation methods. We demonstrated that hashtag segmentation helps with downstream tasks such as sentiment analysis. Although we focused on English hashtags, our pairwise ranking approach is language-independent and we intend to extend our toolkit to languages other than English as future work.
> Acknowledgments
> We thank Ohio Supercomputer Center BIBREF52 for computing resources and the NVIDIA for providing GPU hardware. We thank Alan Ritter, Quanze Chen, Wang Ling, Pravar Mahajan, and Dushyanta Dhyani for valuable discussions. We also thank the annotators: Sarah Flanagan, Kaushik Mani, and Aswathnarayan Radhakrishnan. This material is based in part on research sponsored by the NSF under grants IIS-1822754 and IIS-1755898, DARPA through the ARO under agreement number W911NF-17-C-0095, through a Figure-Eight (CrowdFlower) AI for Everyone Award and a Criteo Faculty Research Award to Wei Xu. The views and conclusions contained in this publication are those of the authors and should not be interpreted as representing official policies or endorsements of the U.S. Government.
> Word-shape rules
> Our model uses the following word shape rules as boolean features. If the candidate segmentation INLINEFORM0 and its corresponding hashtag INLINEFORM1 satisfies a word shape rule, then the boolean feature is set to True.

</details>

<details><summary>512 tokens · Paragraphs · 399 stored · 3 attempt(s) · carried forward after failed attempts</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by #, used to categorize and track content. It encodes sentiment, sarcasm, and named entities, but meaning is complex due to abbreviations, non-standard spellings, and ambiguous forms like "lion head" vs. "lionhead."
>
> This study introduces a dataset with segmentation annotations for 12,594 unique hashtags—larger and more accurate than prior datasets of 1,108. The segmentation task is framed as a pairwise ranking problem, where candidate splits are compared and ranked. A neural model predicts the best segmentation using language model, lexical, and linguistic features.
>
> The model uses multi-task learning to jointly perform segmentation ranking and classify hashtags as single- or multi-token. This reduces errors by 24.6% compared to state-of-the-art methods. It uses a greedy aggregation strategy to select the best split from candidates generated by a Word Breaker model trained on 1.1 billion tweets with Good-Turing smoothing.
>
> Features include word count, length, dictionary matches (English, Urban Dictionary), ngram counts from Google Web 1TB and Gigaword, trigram probabilities, and boolean features like camel case, named entities, or ending with numbers. The binary classifier uses an adaptive gating value to determine if a hashtag is multi-word. The model jointly minimizes margin ranking loss and binary cross-entropy error with equal weights.
>
> A feedforward network with three hidden layers and hyperbolic tangent activation processes concatenated feature vectors. The model is trained on 2,518 manually segmented hashtags from STAN INLINEFORM1. It reduces multi-token error by 24.6% on STAN INLINEFORM0 and 16.5% on STAN INLINEFORM1. Accuracy drops to 82.1% for hashtags with more than three tokens. Long, complex hashtags often yield close-to-correct but not exact segmentations.

</details>

<details><summary>512 tokens · JSON · 402 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "applications": [
    "sentiment analysis",
    "text classification",
    "named entity linking",
    "user interest modeling",
    "sarcasm detection",
    "distant supervision",
    "pre-training"
  ],
  "baseline": "Word Breaker (Twitter-trained, Good-Turing, SRILM)",
  "challenges": [
    "ambiguous forms",
    "abbreviations",
    "rare tokens",
    "short length"
  ],
  "dataset": "12,594 unique hashtags (STAN1)",
  "evaluation": "A@1, A@2, F1@1, MRR, F score, recall",
  "extrinsic_impact": "+2% recall/F1 in sentiment analysis on multi-word hashtags with sentiment words",
  "feature_details": {
    "corpus": "1.1B tweets",
    "gating": "adaptive",
    "language_models": "Good-Turing, modified Kneser-Ney",
    "linguistic": "word shapes, named entities",
    "word_shapes": "boolean rules for valid patterns"
  },
  "feature_types": [
    "language model",
    "lexical",
    "linguistic"
  ],
  "future_work": "extend to non-English languages",
  "hashtag_definition": "alphanumeric sequence preceded by #",
  "innovations": [
    "pairwise ranking",
    "multi-task learning",
    "adaptive gating"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "detect sentiment",
    "identify entities"
  ],
  "methodology": "pairwise ranking",
  "model_architectures": [
    "3-layer feedforward (8 nodes, tanh)",
    "margin ranking loss",
    "binary cross-entropy"
  ],
  "notable_findings": "modified Kneser-Ney best for single-token; Good-Turing + linguistic best for multi-token; longer hashtags harder; accurate on ambiguous cases like #BTVbrownSMB",
  "performance": {
    "2019_accuracy": "94.6%",
    "a1_accuracy": "high but top-1 often wrong",
    "error_reduction": "24.6% over SOTA",
    "segmentation_accuracy": "82.1% on 3+ token",
    "sentiment_improvement": "+2% recall/F1 on multi-word hashtags",
    "token_f_score": "95.6%"
  },
  "segmentation_goal": "split into meaningful words"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 814 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a #, used to categorize and organize content on social media. It carries semantic richness—such as emotion, sentiment, and named entities—but its meaning is often ambiguous due to abbreviations, non-standard spellings, or context-dependent forms like #iloveu4eva. Our work focuses on automatically splitting hashtags into meaningful word sequences, addressing the challenge of interpreting these short, often irregular forms.
>
> We introduce a new dataset of 12,594 unique English hashtags, significantly larger and more accurate than prior datasets with only 1,108 entries. Derived from the Stanford Sentiment Analysis Dataset, it includes expert-curated segmentations and is used to train and evaluate our models. We frame hashtag segmentation as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split, improving upon traditional methods that evaluate segmentations in isolation.
>
> Our model uses a multi-task learning framework that jointly learns segmentation ranking and single- vs. multi-token classification. It takes hashtag features as input and outputs a probability indicating whether a hashtag is multi-word. A binary classifier uses this to determine if a hashtag should be split, based on features like word length, dictionary presence, camel case, and named-entity matches. Adaptive gating balances feature influence—modified Kneser-Ney smoothing for single-token cases and Good-Turing smoothing with linguistic features for multi-token cases.
>
> The architecture includes a feedforward network with three hidden layers (eight nodes each, hyperbolic tangent activation) and a linear output, trained using Adam optimization with 50% dropout. We train both the pairwise ranker and the binary classifier jointly, minimizing a weighted combination of pairwise ranking loss and binary cross-entropy, with equal weights. The model is implemented in PyTorch and trained for 100 epochs on the STAN dataset, using a reimplementation of Word Breaker with a Twitter-specific language model trained on 1.1 billion tweets.
>
> Our approach reduces error by 24.6% on the STAN dataset and 16.5% on our new dataset compared to prior state-of-the-art methods. It achieves high accuracy at the top two predictions (A@2), though top-one accuracy remains challenging, especially for long hashtags with more than three tokens, where segmentation-level accuracy drops to 82.1%. The model performs best when features are adapted to hashtag type: modified Kneser-Ney smoothing excels in single-token cases, while Good-Turing and linguistic features improve multi-token segmentation.
>
> The pairwise neural ranker maintains strong performance even with limited training data—only 1.4% and 3.9% drop in F-score when trained on 10% and 1% of the 1.1 billion tweets, respectively. It also performs well on modern language: when tested on 500 random English hashtags from 2019, it achieves 94.6% segmentation-level accuracy and 95.6% average token-level F-score.
>
> We demonstrate extrinsic benefits in sentiment analysis using the BiLSTM+Lex model. On the SemEval 2017 test set, our HashtagMaster system improves average recall and F-score by 2% compared to unsegmented hashtags. This gain is especially meaningful for tweets where sentiment is embedded in multi-word hashtags. In 2,605 tweets, sentiment words appear only in the hashtags, and in 125, they appear only in hashtags, not in the main text. Across the full test set, average recall increases by 0.5%.
>
> Hashtag segmentation also benefits text classification, named entity linking, user interest modeling, and emotion, sarcasm, and irony detection. It improves distant supervision in training classifiers for sentiment, emotions, and sarcasm and can serve as labels for pre-training word, sentence, and image representations. The model is language-independent and can be extended to other languages.

</details>

<details><summary>1,024 tokens · JSON · 929 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "baseline": "Microsoft Word Breaker (reimplemented with Twitter-trained language model) generates top candidates",
  "challenges": [
    "multiple interpretations (e.g., lion head vs. lionhead)",
    "abbreviations and non-standard spellings (e.g., #iloveu4eva)",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": "12,594 unique hashtags with annotations (STAN1), significantly larger than prior dataset of 1,108 (STAN0)",
  "difficult_cases": "e.g., #BTVbrownSMB refers to Social Media Breakfast in Burlington, Vermont",
  "downstream_tasks": [
    "sentiment analysis (improves recall and F1 by 2% on average)",
    "text classification",
    "named entity linking",
    "user interest modeling",
    "emotion, sarcasm, irony detection",
    "hashtag annotation",
    "distant supervision for sentiment and sarcasm",
    "pre-training of word, sentence, and image representations"
  ],
  "downstream_utility": "improves sentiment analysis by 2.6% on SemEval 2017 benchmark when using segmented hashtags; additional 2% average recall and F1 gain in extrinsic evaluation on 2019 hashtags",
  "epochs": "100",
  "error_reduction": "24.6% over state-of-the-art on STAN1 (multi-token), 16.5% on STAN0",
  "evaluation_metrics": [
    "top-1 and top-2 accuracy (A@1, A@2)",
    "average token-level F1 score (F1@1)",
    "mean reciprocal rank (MRR)",
    "segmentation-level accuracy (full match required)"
  ],
  "feature_analysis": "modified Kneser-Ney smoothing effective for single-token; Good-Turing + linguistic features optimal for multi-token hashtags",
  "features_used": [
    "Good-Turing and modified Kneser-Ney language model probabilities",
    "lexical features: word length, ngram counts (Google 1TB, Gigaword, tweets)",
    "linguistic features: dictionary matches (Urban/English), camel case, consonant-only, named entities",
    "boolean features: word shapes, dictionary presence"
  ],
  "implementation": "PyTorch framework",
  "innovations": [
    "pairwise ranking strategy to model relative order of segmentations",
    "multi-task learning to jointly learn segmentation ranking and single-vs-multi-token classification",
    "adaptive gating value to dynamically weight features",
    "feature subset selection: modified Kneser-Ney for single-token, Good-Turing + linguistic for multi-token"
  ],
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "language_model": "trained on 1.1 billion tweets (Good-Turing with SRILM, modified Kneser-Ney with KenLM)",
  "learning_rate": "0.01 (pairwise ranker), 0.05 (auxiliary classifier)",
  "loss_functions": [
    "Mean Squared Error (MSE)",
    "Margin Ranking Loss (MR)",
    "Binary Cross Entropy Error (BCE)",
    "adaptive weighting of losses"
  ],
  "methodology": "framed as a pairwise ranking problem using candidate segmentations",
  "model_architectures": [
    "pairwise neural ranking (greedy aggregation)",
    "margin ranking (direct candidate scoring)",
    "feedforward network with 3 hidden layers (8 nodes, tanh activation)",
    "auxiliary binary classifier (1 hidden layer, sigmoid output)"
  ],
  "model_comparison": [
    "original Word Breaker (baseline)",
    "rule-based segmenter",
    "Viterbi model",
    "MaxEnt classifier",
    "GATE Hashtag Tokenizer",
    "pairwise linear ranker (perceptron, hinge loss)"
  ],
  "multi_task_benefit": "distinguishes single- and multi-token hashtags without extra annotations",
  "optimization": "Adam algorithm with 0.5 dropout",
  "performance_notes": "high A@2 accuracy, but top-1 prediction remains challenging; longer hashtags (>3 tokens) reduce segmentation-level accuracy to 82.1%; model performs best on multi-token cases with linguistic and Good-Turing features",
  "robustness": "performs well even with 10% or 1% of tweets (F1 drop: 1.4% and 3.9% respectively)",
  "segmentation_goal": "Automatically split a hashtag into a meaningful word sequence",
  "temporal_performance": "achieves 94.6% segmentation-level accuracy and 95.6% average token-level F1 on 2019 English hashtags",
  "training_approach": "pairwise comparisons using Levenshtein distance to measure similarity to ground truth",
  "word_shape_rules": "boolean features based on candidate segmentation and hashtag shape (e.g., camel case, consonant-only)"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 862 stored · 1 attempt(s) · accepted</summary>

> A hashtag is a sequence of alphanumeric characters and underscores, preceded by a #, used to categorize and organize content on social media. It carries semantic richness—such as emotion, sentiment, and named entities—but its meaning is often ambiguous due to abbreviations, non-standard spellings, or context-dependent forms like #iloveu4eva. Our study focuses on automatically splitting hashtags into meaningful word sequences using a new dataset of 12,594 unique English hashtags—significantly larger and more accurate than prior datasets with only 1,108 entries.
>
> We frame the segmentation task as a pairwise ranking problem, where candidate segmentations are compared and ranked based on their similarity to the correct split. This approach improves upon traditional methods by evaluating relative orderings between segmentations. Neural models use corpus-based, linguistic, and thesaurus-derived features to model these comparisons. A multi-task learning framework jointly trains a pairwise ranker and a binary classifier to distinguish single- from multi-token hashtags, reducing error rates by 24.6% compared to state-of-the-art methods.
>
> The binary classifier takes hashtag features as input and outputs a probability indicating whether the hashtag is multi-word. This label is derived from ground-truth segmentation, requiring no extra annotations. The model uses an adaptive gating value to balance feature influence during training. Both components are trained jointly by minimizing a weighted combination of mean squared error for the ranker and binary cross-entropy for the classifier, with equal weights applied.
>
> Input features include word count, length, dictionary matches (English or Urban Dictionary), n-gram counts from Google Web 1TB and Gigaword corpora, and trigram language model probabilities trained on tweets. Two language models are used: one with Good-Turing smoothing and another with modified Kneser-Ney smoothing. Boolean features such as named-entity presence in Wikipedia, camel case, number endings, and consonant-only patterns are also included. The model architecture consists of three hidden layers with eight nodes each and hyperbolic tangent activation, followed by a linear output. An auxiliary classifier with one hidden layer and sigmoid activation handles binary classification.
>
> We reimplement Word Breaker with a Twitter-specific language model trained on 1.1 billion tweets, achieving strong baseline performance. Our neural models outperform this baseline and other state-of-the-art methods, including MaxEnt, rule-based systems, and Viterbi models. Experiments on STAN and our curated STAN1 datasets show our best model (MSE+multitask) achieves 24.6% and 16.5% error reduction on multi-token hashtags, respectively. Accuracy drops to 82.1% for hashtags with more than three tokens, reflecting the difficulty of long, ambiguous forms.
>
> Our approach performs well even with limited training data—F-score drops only 1.4% and 3.9% when using language models trained on 10% and 1% of the 1.1 billion tweets, respectively. Despite using a 2010-trained language model, our system achieves 94.6% segmentation-level accuracy and 95.6% average token-level F-score on 500 randomly selected 2019 English hashtags, showing robustness across time.
>
> We demonstrate the impact of our segmentation on sentiment analysis using the SemEval 2017 dataset. By applying our best model, HashtagMaster, we improve sentiment prediction by 2% in average recall and F-score on tweets with multi-word hashtags. This improvement is critical when sentiment is embedded in hashtags, as shown in examples where sentiment words appear only in the hashtag. On the full test set, average recall increases by 0.5%. The system successfully identifies 2,605 tweets with multi-word hashtags containing sentiment lexicon terms and 125 where sentiment words appear only in hashtags.
>
> Hashtag segmentation enhances downstream tasks such as text classification, named entity linking, and user interest modeling. It improves emotion analysis, sarcasm detection, and distant supervision in training classifiers for sentiment, emotions, and sarcasm. The approach is language-independent and can be extended to other languages. Our work provides a robust, scalable toolkit for semantic interpretation of social media content.

</details>

<details><summary>2,048 tokens · JSON · 733 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "architecture": "3 hidden layers (8 nodes, tanh), linear output; auxiliary classifier with 1 hidden layer (8 nodes, sigmoid)",
  "baseline_method": "Microsoft Word Breaker (reimplemented with Twitter-trained language model)",
  "candidate_generation": "top K segmentations from Word Breaker used as initial candidates",
  "challenges": [
    "multiple interpretations",
    "abbreviations and non-standard spellings",
    "rare tokens in named entities and events",
    "short length due to typing or platform limits"
  ],
  "dataset": {
    "annotation": "multi-step process for higher quality",
    "improvement": "24.6% error reduction over prior dataset",
    "size": 12594
  },
  "design_advantage": "differentiates single- and multi-token hashtags without extra annotations",
  "evaluation_metrics": [
    "A@1",
    "A@2",
    "F1@1",
    "MRR"
  ],
  "feature_types": [
    "language model (Good-Turing, modified Kneser-Ney)",
    "lexical",
    "linguistic",
    "boolean (named-entity, camel case, consonant-only)",
    "ngram counts",
    "ngram probabilities"
  ],
  "greedy_aggregation": "iteratively selects best segmentation by comparing pairs",
  "hashtag_definition": "A sequence of alphanumeric characters and underscores preceded by #, used to categorize posts and track topics on social media.",
  "key_functions": [
    "categorize content",
    "enable search",
    "discover trends",
    "identify emotion, sentiment, sarcasm, named entities"
  ],
  "loss_weights": "equal",
  "model_types": [
    "pairwise neural ranking",
    "margin ranking",
    "adaptive multi-task learning"
  ],
  "multi_task_learning": "jointly learns segmentation ranking and single-vs-multi-token classification",
  "optimization": "Adam, learning rate 0.01 (ranker), 0.05 (classifier), dropout 0.5",
  "performance_impact": "2.6% increase in sentiment analysis accuracy",
  "ranking_method": "pairwise comparisons with Levenshtein distance",
  "results": {
    "STAN_0": {
      "accuracy@2": "high",
      "error_reduction": "24.6%",
      "multi_token_performance": "16.5% error reduction",
      "segmentation_accuracy": "82.1% for >3-token hashtags"
    },
    "STAN_1": {
      "accuracy@2": "high",
      "error_reduction": "24.6%",
      "multi_token_performance": "16.5% error reduction",
      "segmentation_accuracy": "82.1% for >3-token hashtags"
    },
    "downstream_applications": [
      "text classification",
      "named entity linking",
      "user interest modeling",
      "emotion analysis",
      "sarcasm detection",
      "distant supervision for sentiment and emotion models",
      "pre-training representations for words, sentences, images"
    ],
    "error_cases": [
      "#BTVbrownSMB",
      "#youbrownknowyoubrownupttoobrownearly"
    ],
    "feature_analysis": {
      "Good_Turing": "multi-token",
      "linguistic": "multi-token",
      "modified_Kneser_Ney": "single-token"
    },
    "future_work": "extend to non-English languages",
    "language_independence": "yes",
    "model_resilience": "performs well with 10% and 1% of training tweets (F1 drop: 1.4% and 3.9%)",
    "segmentation_accuracy_2019": "94.6% (tweet-level)",
    "sentiment_analysis_examples": "2,605 tweets with sentiment words in multi-word hashtags; 125 tweets with sentiment words only in hashtags",
    "sentiment_analysis_full_set": "+0.5% average recall on entire test set",
    "sentiment_analysis_impact": "+2% average recall and F1 on tweets with multi-word hashtags",
    "token_level_f1_2019": "95.6%"
  },
  "segmentation_approach": "framed as pairwise ranking problem",
  "training_objective": "minimize MSE or Margin Ranking Loss"
}
~~~~

</details>
