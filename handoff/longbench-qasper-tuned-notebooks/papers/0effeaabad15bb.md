# QASPER paper 1909.01383

Public block 6 · 3 source chunks · [Exact data and annotations](0effeaabad15bb.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/0effeaabad15bb.md)

## Questions

<a name="q-04af9dc96013a1bc7faecbc589f7ea5c207e92c7d9a3495e"></a>

### what was the baseline?

Question ID `04af9dc96013a1bc7faecbc589f7ea5c207e92c7d9a3495e`

<details><summary>References and reader answers</summary>

**Accepted references**

-  MT system on the data released by BIBREF11
- Transformer base, two-pass CADec model

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | a standard MT system | 40.00 |
| 1,024 original reader, JSON | baseline MT | 22.22 |
| 2,048 original reader, paragraphs | unanswerable | 0.00 |
| 2,048 original reader, JSON | baseline MT (6m pairs, 0.9 time overlap) | 14.29 |
| 1,024 selected reader, paragraphs | sentence-level translation | 0.00 |
| 1,024 selected reader, JSON | baseline MT | 22.22 |
| Full paper, 1024 reader | a context-agnostic MT system | 40.00 |
| Full paper, 1024 selected reader | a context-agnostic MT system | 40.00 |
| Full paper, 2048 reader | a context-agnostic MT system | 40.00 |
| Full paper, 512 reader | context-agnostic MT | 22.22 |
| Full paper, stock reader | The baseline was a context-agnostic sentence-level machine translation model trained on 6 million sentence pairs with high time overlap. | 9.09 |
| stock recent text | The baseline was the context-agnostic sentence-level translation used as input for the DocRepair model. | 12.50 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | The baseline was the standard machine translation system used for comparison, specifically the initial MT system before applying DocRepair. | 17.39 |
| stock json | The baseline was the initial sentence-level translations produced by the monolingual translation system before context-aware correction. | 20.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We use the publicly available OpenSubtitles2018 corpus BIBREF12 for English and Russian. For a fair comparison with previous work, we train the baseline MT system on the data released by BIBREF11. Namely, our MT system is trained on 6m instances. These are sentence pairs with a relative time overlap of subtitle frames between source and target language subtitles of at least $0.9$.

**Annotation 2** · text

> The baseline model, the model used for back-translation, and the DocRepair model are all Transformer base models BIBREF15. More precisely, the number of layers is $N=6$ with $h = 8$ parallel attention layers, or heads. The dimensionality of input and output is $d_{model} = 512$, and the inner-layer of a feed-forward networks has dimensionality $d_{ff}=2048$. We use regularization as described in BIBREF15.

> As a second baseline, we use the two-pass CADec model BIBREF11. The first pass produces sentence-level translations. The second pass takes both the first-pass translation and representations of the context sentences as input and returns contextualized translations. CADec requires document-level parallel training data, while DocRepair only needs monolingual training data.

</details>

<a name="q-ea58638e132307bb3f2c24abeb0e2d07eaf162e3e1d12b57"></a>

### how many humans evaluated the results?

Question ID `ea58638e132307bb3f2c24abeb0e2d07eaf162e3e1d12b57`

<details><summary>References and reader answers</summary>

**Accepted references**

- Unanswerable
- Unanswerable

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 100.00 |
| 512 original reader, JSON | unanswerable | 100.00 |
| 1,024 original reader, paragraphs | unanswerable | 100.00 |
| 1,024 original reader, JSON | 700 | 0.00 |
| 2,048 original reader, paragraphs | unanswerable | 100.00 |
| 2,048 original reader, JSON | unanswerable | 100.00 |
| 1,024 selected reader, paragraphs | 700 | 0.00 |
| 1,024 selected reader, JSON | 700 | 0.00 |
| Full paper, 1024 reader | unanswerable | 100.00 |
| Full paper, 1024 selected reader | 700 | 0.00 |
| Full paper, 2048 reader | unanswerable | 100.00 |
| Full paper, 512 reader | unanswerable | 100.00 |
| Full paper, stock reader | 700 humans evaluated the results. | 0.00 |
| stock recent text | unanswerable | 100.00 |
| stock no context | unanswerable | 100.00 |
| stock bullet notebook | Unanswerable | 100.00 |
| stock json | 700 humans evaluated the results. | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · abstention

This annotation has no cited passages.

**Annotation 2** · abstention

This annotation has no cited passages.

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

> Introduction
> Machine translation has made remarkable progress, and studies claiming it to reach a human parity are starting to appear BIBREF0. However, when evaluating translations of the whole documents rather than isolated sentences, human raters show a stronger preference for human over machine translation BIBREF1. These findings emphasize the need to shift towards context-aware machine translation both from modeling and evaluation perspective.
> Most previous work on context-aware NMT assumed that either all the bilingual data is available at the document level BIBREF2, BIBREF3, BIBREF4, BIBREF5, BIBREF6, BIBREF7, BIBREF8, BIBREF9, BIBREF10 or at least its fraction BIBREF11. But in practical scenarios, document-level parallel data is often scarce, which is one of the challenges when building a context-aware system.
> We introduce an approach to context-aware machine translation using only monolingual document-level data. In our setting, a separate monolingual sequence-to-sequence model (DocRepair) is used to correct sentence-level translations of adjacent sentences. The key idea is to use monolingual data to imitate typical inconsistencies between context-agnostic translations of isolated sentences. The DocRepair model is trained to map inconsistent groups of sentences into consistent ones. The consistent groups come from the original training data; the inconsistent groups are obtained by sampling round-trip translations for each isolated sentence.
> To validate the performance of our model, we use three kinds of evaluation: the BLEU score, contrastive evaluation of translation of several discourse phenomena BIBREF11, and human evaluation. We show strong improvements for all metrics.
> We analyze which discourse phenomena are hard to capture using monolingual data only. Using contrastive test sets for targeted evaluation of several contextual phenomena, we compare the performance of the models trained on round-trip translations and genuine document-level parallel data. Among the four phenomena in the test sets we use (deixis, lexical cohesion, VP ellipsis and ellipsis which affects NP inflection) we find VP ellipsis to be the hardest phenomenon to be captured using round-trip translations.
> Our key contributions are as follows:
> we introduce the first approach to context-aware machine translation using only monolingual document-level data;
> our approach shows substantial improvements in translation quality as measured by BLEU, targeted contrastive evaluation of several discourse phenomena and human evaluation;
> we show which discourse phenomena are hard to capture using monolingual data only.
> Our Approach: Document-level Repair
> We propose a monolingual DocRepair model to correct inconsistencies between sentence-level translations of a context-agnostic MT system. It does not use any states of a trained MT model whose outputs it corrects and therefore can in principle be trained to correct translations from any black-box MT system.
> The DocRepair model requires only monolingual document-level data in the target language. It is a monolingual sequence-to-sequence model that maps inconsistent groups of sentences into consistent ones. Consistent groups come from monolingual document-level data. To obtain inconsistent groups, each sentence in a group is replaced with its round-trip translation produced in isolation from context. More formally, forming a training minibatch for the DocRepair model involves the following steps (see also Figure FIGREF9):
> sample several groups of sentences from the monolingual data;
> for each sentence in a group, (i) translate it using a target-to-source MT model, (ii) sample a translation of this back-translated sentence in the source language using a source-to-target MT model;
> using these round-trip translations of isolated sentences, form an inconsistent version of the initial groups;
> use inconsistent groups as input for the DocRepair model, consistent ones as output.
> At test time, the process of getting document-level translations is two-step (Figure FIGREF10):
> produce translations of isolated sentences using a context-agnostic MT model;
> apply the DocRepair model to a sequence of context-agnostic translations to correct inconsistencies between translations.
> In the scope of the current work, the DocRepair model is the standard sequence-to-sequence Transformer. Sentences in a group are concatenated using a reserved token-separator between sentences. The Transformer is trained to correct these long inconsistent pseudo-sentences into consistent ones. The token-separator is then removed from corrected translations.
> Evaluation of Contextual Phenomena
> We use contrastive test sets for evaluation of discourse phenomena for English-Russian by BIBREF11. These test sets allow for testing different kinds of phenomena which, as we show, can be captured from monolingual data with varying success. In this section, we provide test sets statistics and briefly describe the tested phenomena. For more details, the reader is referred to BIBREF11.
> Evaluation of Contextual Phenomena ::: Test sets
> There are four test sets in the suite. Each test set contains contrastive examples. It is specifically designed to test the ability of a system to adapt to contextual information and handle the phenomenon under consideration. Each test instance consists of a true example (a sequence of sentences and their reference translation from the data) and several contrastive translations which differ from the true one only in one specific aspect. All contrastive translations are correct and plausible translations at the sentence level, and only context reveals the inconsistencies between them. The system is asked to score each candidate translation, and we compute the system accuracy as the proportion of times the true translation is preferred to the contrastive ones. Test set statistics are shown in Table TABREF15. The suites for deixis and lexical cohesion are split into development and test sets, with 500 examples from each used for validation purposes and the rest for testing. Convergence of both consistency scores on these development sets and BLEU score on a general development set are used as early stopping criteria in models training. For ellipsis, there is no dedicated development set, so we evaluate on all the ellipsis data and do not use it for development.
> Evaluation of Contextual Phenomena ::: Phenomena overview
> Deixis Deictic words or phrases, are referential expressions whose denotation depends on context. This includes personal deixis (“I”, “you”), place deixis (“here”, “there”), and discourse deixis, where parts of the discourse are referenced (“that's a good question”). The test set examples are all related to person deixis, specifically the T-V distinction between informal and formal you (Latin “tu” and “vos”) in the Russian translations, and test for consistency in this respect.
> Ellipsis Ellipsis is the omission from a clause of one or more words that are nevertheless understood in the context of the remaining elements. In machine translation, elliptical constructions in the source language pose a problem in two situations. First, if the target language does not allow the same types of ellipsis, requiring the elided material to be predicted from context. Second, if the elided material affects the syntax of the sentence. For example, in Russian the grammatical function of a noun phrase, and thus its inflection, may depend on the elided verb, or, conversely, the verb inflection may depend on the elided subject.
> There are two different test sets for ellipsis. One contains examples where a morphological form of a noun group in the last sentence can not be understood without context beyond the sentence level (“ellipsis (infl.)” in Table TABREF15). Another includes cases of verb phrase ellipsis in English, which does not exist in Russian, thus requires predicting the verb when translating into Russian (“ellipsis (VP)” in Table TABREF15).
> Lexical cohesion The test set focuses on reiteration of named entities. Where several translations of a named entity are possible, a model has to prefer consistent translations over inconsistent ones.
> Experimental Setup ::: Data preprocessing
> We use the publicly available OpenSubtitles2018 corpus BIBREF12 for English and Russian. For a fair comparison with previous work, we train the baseline MT system on the data released by BIBREF11. Namely, our MT system is trained on 6m instances. These are sentence pairs with a relative time overlap of subtitle frames between source and target language subtitles of at least $0.9$.
> We gathered 30m groups of 4 consecutive sentences as our monolingual data. We used only documents not containing groups of sentences from general development and test sets as well as from contrastive test sets. The main results we report are for the model trained on all 30m fragments.
> We use the tokenization provided by the corpus and use multi-bleu.perl on lowercased data to compute BLEU score. We use beam search with a beam of 4.
> Sentences were encoded using byte-pair encoding BIBREF13, with source and target vocabularies of about 32000 tokens. Translation pairs were batched together by approximate sequence length. Each training batch contained a set of translation pairs containing approximately 15000 source tokens. It has been shown that Transformer's performance depends heavily on batch size BIBREF14, and we chose a large batch size to ensure the best performance. In training context-aware models, for early stopping we use both convergence in BLEU score on the general development set and scores on the consistency development sets. After training, we average the 5 latest checkpoints.
> Experimental Setup ::: Models
> The baseline model, the model used for back-translation, and the DocRepair model are all Transformer base models BIBREF15. More precisely, the number of layers is $N=6$ with $h = 8$ parallel attention layers, or heads. The dimensionality of input and output is $d_{model} = 512$, and the inner-layer of a feed-forward networks has dimensionality $d_{ff}=2048$. We use regularization as described in BIBREF15.
> As a second baseline, we use the two-pass CADec model BIBREF11.

</details>

<details><summary>512 tokens · Paragraphs · 409 stored · 1 attempt(s) · accepted</summary>

> Machine translation has advanced significantly, yet human raters consistently prefer human over machine translations when evaluating full documents, highlighting the need for context-aware systems. Most prior approaches require full document-level parallel data, which is often unavailable in practice. We introduce a novel method using only monolingual document-level data to achieve context-aware translation. Our approach employs a monolingual DocRepair model—a sequence-to-sequence Transformer—that corrects inconsistencies in sentence-level translations by mapping inconsistent groups of sentences into consistent ones. Inconsistent groups are created by performing round-trip translations: each sentence is translated to the source language and then back to the target, disrupting coherence. Consistent groups come from original monolingual documents. The model is trained to fix these pseudo-inconsistent sequences, without relying on any specific MT system. At test time, it corrects outputs from a context-agnostic MT model.
>
> We evaluate performance using BLEU scores, contrastive tests for discourse phenomena, and human evaluation. The contrastive test sets focus on four phenomena: deixis (especially T-V forms), lexical cohesion (consistent naming), VP ellipsis, and ellipsis affecting noun inflection. Among these, VP ellipsis is the most difficult to capture using only round-trip translations. Our method outperforms baseline models on all metrics, including BLEU and targeted evaluations. We train on 30 million groups of four consecutive sentences from OpenSubtitles2018, excluding data from development and test sets. The baseline MT system is trained on 6 million sentence pairs with at least 0.9 time overlap. All models use Transformer base configurations with 6 layers, 8 heads, 512-dimensional embeddings, and 2048 hidden dimensions. Training uses large batches of ~15,000 source tokens, with early stopping based on BLEU and consistency scores. Final results are averaged from the last five checkpoints. Our work demonstrates that monolingual data can effectively support context-aware translation, though some discourse phenomena remain challenging.

</details>

<details><summary>512 tokens · JSON · 336 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects inconsistencies in sentence-level translations by using round-trip back-translations to create pseudo-inconsistent groups, trained to map them to consistent ones from monolingual data",
  "comparison": "DocRepair outperforms baseline MT and two-pass CADec on all metrics, especially in discourse phenomena",
  "data": {
    "monolingual_data": "30M groups of 4 consecutive sentences, excluding development/test sets",
    "mt_training": "6M sentence pairs with ≥0.9 time overlap",
    "source": "OpenSubtitles2018"
  },
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, ellipsis affecting NP inflection",
    "human evaluation"
  ],
  "key_contributions": [
    "First approach to context-aware MT using only monolingual document-level data",
    "Strong improvements in BLEU, discourse phenomenon evaluation, and human evaluation",
    "Identify VP ellipsis as hardest phenomenon to capture with monolingual data only"
  ],
  "model_setup": {
    "architecture": "Transformer base (6 layers, 8 heads, 512 dim, 2048 ff)",
    "batch_size": "15k source tokens per batch",
    "training": "early stopping via BLEU and consistency convergence; final model averaged from 5 latest checkpoints"
  },
  "phenomena": {
    "deixis": "tests T-V distinction (formal/informal 'you') in Russian",
    "lexical_cohesion": "tests consistent naming of entities across sentences",
    "np_ellipsis": "omission affecting noun inflection; requires context to resolve",
    "vp_ellipsis": "omission of verb phrases; hard to capture with monolingual data"
  }
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 531 stored · 1 attempt(s) · accepted</summary>

> Machine translation has advanced significantly, with some studies claiming human parity. However, human raters consistently prefer human translations over machine-generated ones when evaluating full documents, highlighting the need for context-aware systems. Most prior approaches to context-aware machine translation rely on full document-level parallel data, which is often unavailable in real-world scenarios. To address this gap, we introduce a novel method using only monolingual document-level data to achieve context-aware translation.
>
> Our approach centers on a monolingual DocRepair model, a sequence-to-sequence Transformer that corrects inconsistencies in sentence-level translations by leveraging context. It does not depend on any specific MT model and can be applied to any black-box system. The model is trained on monolingual documents, where inconsistent sentence groups are created by translating each sentence in isolation and then back-translating it. These round-trip translations produce pseudo-inconsistent sequences, which the model learns to correct into consistent ones. At test time, the process involves first generating sentence-level translations using a standard MT system, then applying DocRepair to fix contextual inconsistencies.
>
> We evaluate performance using BLEU scores, targeted contrastive tests for discourse phenomena, and human evaluation. The contrastive test sets focus on four key phenomena: deixis (especially the T-V distinction in Russian), lexical cohesion (consistent naming of entities), VP ellipsis, and ellipsis affecting noun inflection. Among these, VP ellipsis proves the most difficult to capture using only round-trip translations. The test sets are designed so that each example includes a true translation and several plausible, contextually inconsistent alternatives—only context reveals the errors.
>
> We train on the OpenSubtitles2018 corpus, using 6 million sentence pairs with high temporal overlap as baseline data. Our monolingual training data consists of 30 million groups of four consecutive sentences, carefully filtered to exclude content from development and test sets. All models use the same Transformer architecture with 6 layers, 8 attention heads, 512-dimensional embeddings, and 2048-dimensional feed-forward layers. Training uses a large batch size of approximately 15,000 source tokens to ensure optimal performance. Early stopping is based on BLEU convergence and consistency scores. Final results are averaged from the last five checkpoints.
>
> Our key contributions are: the first context-aware MT method using only monolingual document-level data; strong improvements across BLEU, targeted discourse evaluation, and human judgment; and a clear identification of which discourse phenomena remain challenging under monolingual training. The method demonstrates that even without parallel data, context-aware translation can be effectively achieved through monolingual repair.

</details>

<details><summary>1,024 tokens · JSON · 396 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects inconsistencies in sentence-level translations by using round-trip translations of isolated sentences. Trained on inconsistent pseudo-groups (from round-trip translations) and consistent groups (from monolingual data). At test time, it corrects context-agnostic translations of adjacent sentences.",
  "comparison": "DocRepair outperforms baseline MT and two-pass CADec on BLEU and targeted discourse phenomena. VP ellipsis remains the most challenging phenomenon to handle with monolingual data.",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018 (English-Russian). Excludes documents from development/test sets and contrastive test sets. Baseline MT trained on 6m sentence pairs with ≥0.9 time overlap.",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, and ellipsis affecting NP inflection",
    "human evaluation"
  ],
  "key_contributions": [
    "First approach to context-aware MT using only monolingual document-level data",
    "Strong improvements in BLEU, contrastive evaluation of discourse phenomena, and human evaluation",
    "Identification of VP ellipsis as the hardest phenomenon to capture with monolingual data only"
  ],
  "model_setup": "All models are Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner dim. Batch size ~15k source tokens. Training uses BLEU and consistency convergence for early stopping. Final model averaged from 5 latest checkpoints.",
  "phenomena": {
    "deixis": "tests T-V distinction (formal/informal 'you') in Russian; context-dependent",
    "ellipsis_infl": "noun inflection depends on elided verb; requires context beyond sentence level",
    "lexical_cohesion": "tests consistent naming of entities across sentences",
    "vp_ellipsis": "omission of verb phrases; requires prediction in target language; hardest to capture with monolingual data"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 488 stored · 1 attempt(s) · accepted</summary>

> Machine translation has advanced significantly, with some studies claiming human parity. However, human raters consistently prefer human translations over machine-generated ones when evaluating full documents, highlighting the need for context-aware systems. Most prior approaches to context-aware machine translation rely on full document-level parallel data, which is often unavailable in real-world scenarios. To address this gap, we introduce a novel method using only monolingual document-level data. Our approach employs a monolingual sequence-to-sequence model called DocRepair, which corrects inconsistencies in sentence-level translations by detecting and fixing mismatches between isolated sentences. The model is trained on inconsistent groups formed by round-trip translations—each sentence is first translated to the source language and then back to the target—creating pseudo-inconsistencies that the model learns to resolve. Consistent groups come from original monolingual documents. The DocRepair model does not depend on any specific MT system and can be applied to any black-box translation model. At test time, it processes a sequence of isolated sentence translations and produces a coherent, context-aware output.
>
> We evaluate our method using BLEU scores, targeted contrastive tests for discourse phenomena, and human judgment. Results show strong improvements across all metrics. The test sets focus on four key discourse phenomena: deixis (especially the T-V distinction in Russian), lexical cohesion (consistent naming of entities), VP ellipsis, and ellipsis affecting noun inflection. Among these, VP ellipsis proves the most difficult to capture using only round-trip translations. The evaluation reveals that while monolingual data enables progress in handling many contextual features, certain syntactic and morphological dependencies remain challenging. Our experiments use the OpenSubtitles2018 corpus, training on 6 million sentence pairs with high temporal overlap. We use 30 million groups of four consecutive sentences as monolingual data, excluding those from development or test sets. All models are based on the Transformer architecture with 6 layers, 8 attention heads, 512-dimensional embeddings, and 2048-dimensional feed-forward layers. Training uses a large batch size of approximately 15,000 source tokens to optimize performance. Early stopping is based on BLEU convergence and consistency scores. Final results are averaged from the last five checkpoints. Our work presents the first context-aware MT system trained solely on monolingual data, demonstrating significant gains in translation quality and contextual coherence.

</details>

<details><summary>2,048 tokens · JSON · 378 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects inconsistencies in sentence-level translations by using round-trip translations of isolated sentences. Trained on inconsistent pseudo-groups (from back-translations) and consistent groups (from monolingual data). Applied after context-agnostic MT to produce document-level translations.",
  "comparison_baseline": "baseline MT trained on 6m pairs with 0.9 time overlap; second baseline: two-pass CADec model",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; trained on 6m sentence pairs with ≥0.9 time overlap; excludes documents from development/test/contrastive sets",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, ellipsis affecting NP inflection",
    "human evaluation"
  ],
  "key_contributions": [
    "First approach to context-aware MT using only monolingual document-level data",
    "Strong improvements in BLEU, contrastive evaluation of discourse phenomena, and human evaluation",
    "Identification of VP ellipsis as the hardest phenomenon to capture with monolingual data only"
  ],
  "model_setup": "all models are Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner FF dim; batch size ~15k source tokens; beam search with beam=4; early stopping via BLEU and consistency convergence; final model averaged from 5 latest checkpoints",
  "phenomena": {
    "deixis": "tests T-V distinction (formal/informal 'you') in Russian; context-dependent",
    "lexical_cohesion": "tests consistent naming of entities across sentences",
    "np_inflection_ellipsis": "elliptical constructions affecting noun phrase inflection; context-dependent",
    "vp_ellipsis": "omission of verb phrases; requires prediction in target language; hardest to capture with monolingual data"
  }
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

> The first pass produces sentence-level translations. The second pass takes both the first-pass translation and representations of the context sentences as input and returns contextualized translations. CADec requires document-level parallel training data, while DocRepair only needs monolingual training data.
> Experimental Setup ::: Generating round-trip translations
> On the selected 6m instances we train sentence-level translation models in both directions. To create training data for DocRepair, we proceed as follows. The Russian monolingual data is first translated into English, using the Russian$\rightarrow $English model and beam search with beam size of 4. Then, we use the English$\rightarrow $Russian model to sample translations with temperature of $0{.}5$. For each sentence, we precompute 20 sampled translations and randomly choose one of them when forming a training minibatch for DocRepair. Also, in training, we replace each token in the input with a random one with the probability of $10\%$.
> Experimental Setup ::: Optimizer
> As in BIBREF15, we use the Adam optimizer BIBREF16, the parameters are $\beta _1 = 0{.}9$, $\beta _2 = 0{.}98$ and $\varepsilon = 10^{-9}$. We vary the learning rate over the course of training using the formula:
> where $warmup\_steps = 16000$ and $scale=4$.
> Results ::: General results
> The BLEU scores are provided in Table TABREF24 (we evaluate translations of 4-sentence fragments). To see which part of the improvement is due to fixing agreement between sentences rather than simply sentence-level post-editing, we train the same repair model at the sentence level. Each sentence in a group is now corrected separately, then they are put back together in a group. One can see that most of the improvement comes from accounting for extra-sentential dependencies. DocRepair outperforms the baseline and CADec by 0.7 BLEU, and its sentence-level repair version by 0.5 BLEU.
> Results ::: Consistency results
> Scores on the phenomena test sets are provided in Table TABREF26. For deixis, lexical cohesion and ellipsis (infl.) we see substantial improvements over both the baseline and CADec. The largest improvement over CADec (22.5 percentage points) is for lexical cohesion. However, there is a drop of almost 5 percentage points for VP ellipsis. We hypothesize that this is because it is hard to learn to correct inconsistencies in translations caused by VP ellipsis relying on monolingual data alone. Figure FIGREF27(a) shows an example of inconsistency caused by VP ellipsis in English. There is no VP ellipsis in Russian, and when translating auxiliary “did” the model has to guess the main verb. Figure FIGREF27(b) shows steps of generating round-trip translations for the target side of the previous example. When translating from Russian, main verbs are unlikely to be translated as the auxiliary “do” in English, and hence the VP ellipsis is rarely present on the English side. This implies the model trained using the round-trip translations will not be exposed to many VP ellipsis examples in training. We discuss this further in Section SECREF34.
> Table TABREF28 provides scores for deixis and lexical cohesion separately for different distances between sentences requiring consistency. It can be seen, that the performance of DocRepair degrades less than that of CADec when the distance between sentences requiring consistency gets larger.
> Results ::: Human evaluation
> We conduct a human evaluation on random 700 examples from our general test set. We picked only examples where a DocRepair translation is not a full copy of the baseline one.
> The annotators were provided an original group of sentences in English and two translations: baseline context-agnostic one and the one corrected by the DocRepair model. Translations were presented in random order with no indication which model they came from. The task is to pick one of the three options: (1) the first translation is better, (2) the second translation is better, (3) the translations are of equal quality. The annotators were asked to avoid the third answer if they are able to give preference to one of the translations. No other guidelines were given.
> The results are provided in Table TABREF30. In about $52\%$ of the cases annotators marked translations as having equal quality. Among the cases where one of the translations was marked better than the other, the DocRepair translation was marked better in $73\%$ of the cases. This shows a strong preference of the annotators for corrected translations over the baseline ones.
> Varying Training Data
> In this section, we discuss the influence of the training data chosen for document-level models. In all experiments, we used the DocRepair model.
> Varying Training Data ::: The amount of training data
> Table TABREF33 provides BLEU and consistency scores for the DocRepair model trained on different amount of data. We see that even when using a dataset of moderate size (e.g., 5m fragments) we can achieve performance comparable to the model trained on a large amount of data (30m fragments). Moreover, we notice that deixis scores are less sensitive to the amount of training data than lexical cohesion and ellipsis scores. The reason might be that, as we observed in our previous work BIBREF11, inconsistencies in translations due to the presence of deictic words and phrases are more frequent in this dataset than other types of inconsistencies. Also, as we show in Section SECREF7, this is the phenomenon the model learns faster in training.
> Varying Training Data ::: One-way vs round-trip translations
> In this section, we discuss the limitations of using only monolingual data to model inconsistencies between sentence-level translations. In Section SECREF25 we observed a drop in performance on VP ellipsis for DocRepair compared to CADec, which was trained on parallel data. We hypothesized that this is due to the differences between one-way and round-trip translations, and now we test this hypothesis. To do so, we fix the dataset and vary the way in which the input for DocRepair is generated: round-trip or one-way translations. The latter assumes that document-level data is parallel, and translations are sampled from the source side of the sentences in a group rather than from their back-translations. For parallel data, we take 1.5m parallel instances which were used for CADec training and add 1m instances from our monolingual data. For segments in the parallel part, we either sample translations from the source side or use round-trip translations. The results are provided in Table TABREF35.
> The model trained on one-way translations is slightly better than the one trained on round-trip translations. As expected, VP ellipsis is the hardest phenomena to be captured using round-trip translations, and the DocRepair model trained on one-way translated data gains 6% accuracy on this test set. This shows that the DocRepair model benefits from having access to non-synthetic English data. This results in exposing DocRepair at training time to Russian translations which suffer from the same inconsistencies as the ones it will have to correct at test time.
> Varying Training Data ::: Filtering: monolingual (no filtering) or parallel
> Note that the scores of the DocRepair model trained on 2.5m instances randomly chosen from monolingual data (Table TABREF33) are different from the ones for the model trained on 2.5m instances combined from parallel and monolingual data (Table TABREF35). For convenience, we show these two in Table TABREF36.
> The domain, the dataset these two data samples were gathered from, and the way we generated training data for DocRepair (round-trip translations) are all the same. The only difference lies in how the data was filtered. For parallel data, as in the previous work BIBREF6, we picked only sentence pairs with large relative time overlap of subtitle frames between source-language and target-language subtitles. This is necessary to ensure the quality of translation data: one needs groups of consecutive sentences in the target language where every sentence has a reliable translation.
> Table TABREF36 shows that the quality of the model trained on data which came from the parallel part is worse than the one trained on monolingual data. This indicates that requiring each sentence in a group to have a reliable translation changes the distribution of the data, which might be not beneficial for translation quality and provides extra motivation for using monolingual data.
> Learning Dynamics
> Let us now look into how the process of DocRepair training progresses. Figure FIGREF38 shows how the BLEU scores with the reference translation and with the baseline context-agnostic translation (i.e. the input for the DocRepair model) are changing during training. First, the model quickly learns to copy baseline translations: the BLEU score with the baseline is very high. Then it gradually learns to change them, which leads to an improvement in BLEU with the reference translation and a drop in BLEU with the baseline. Importantly, the model is reluctant to make changes: the BLEU score between translations of the converged model and the baseline is 82.5. We count the number of changed sentences in every 4-sentence fragment in the test set and plot the histogram in Figure FIGREF38. In over than 20$\%$ of the cases the model has not changed base translations at all. In almost $40\%$, it modified only one sentence and left the remaining 3 sentences unchanged. The model changed more than half sentences in a group in only $14\%$ of the cases. Several examples of the DocRepair translations are shown in Figure FIGREF43.
> Figure FIGREF42 shows how consistency scores are changing in training.

</details>

<details><summary>512 tokens · Paragraphs · 387 stored · 2 attempt(s) · accepted</summary>

> Machine translation still lags behind human translations in full documents. DocRepair uses only monolingual document-level data to enable context-aware translation, unlike CADec which requires parallel data. It trains a sequence-to-sequence Transformer to correct sentence-level inconsistencies by mapping pseudo-inconsistent groups—created via round-trip translations—into consistent ones. Round-trip translations involve translating sentences back and forth, disrupting coherence; consistent groups come from original monolingual documents.
>
> Training uses 30M four-sentence fragments from OpenSubtitles2018, with 10% token replacement and temperature 0.5 sampling. Adam optimizer (β₁=0.9, β₂=0.98, ε=10⁻⁹) with warmup_steps=16,000 and scale=4. BLEU scores improve by 0.7 over baseline and 0.5 over sentence-level repair. Most gains stem from fixing extra-sentential dependencies.
>
> DocRepair improves on deixis, lexical cohesion, and ellipsis (infl.) over baseline and CADec, with 22.5 pp gain in lexical cohesion. VP ellipsis scores drop by 5 pp—due to lack of VP ellipsis in Russian, making round-trip translations rare. One-way translation training gains 6% accuracy on VP ellipsis, showing benefit from real source data.
>
> Human evaluation on 700 cases shows 73% of preference for DocRepair over baseline. In 52% of cases, translations were rated equal. Performance degrades less with distance than CADec. Even with 5M fragments, performance matches 30M. Model initially copies baseline translations, then gradually modifies them—changing more than half sentences in only 14% of cases. Final BLEU with reference improves; with baseline, it drops to 82.5.

</details>

<details><summary>512 tokens · JSON · 449 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual model using round-trip back-translations to create pseudo-inconsistent sentence groups, trained to map them to consistent translations",
  "comparison": "Outperforms baseline and CADec in BLEU (+0.7), discourse, and human evaluation; VP ellipsis performance drops due to lack of exposure",
  "data": {
    "filtering": "monolingual (no filter) > parallel (filtered) in quality",
    "monolingual_data": "30M 4-sentence groups",
    "mt_training": "6M pairs with ≥0.9 time overlap",
    "one_way": "parallel data (1.5M+1M) with source-side translations",
    "round_trip": "Russian→English (beam=4) → English→Russian (temp=0.5); 20 samples, one selected"
  },
  "evaluation": [
    "BLEU",
    "deixis, lexical cohesion, NP/VP ellipsis",
    "human eval: 73% prefer DocRepair, 52% rate as equal"
  ],
  "insights": [
    "One-way translations improve VP ellipsis by 6%",
    "Monolingual data without filtering performs better",
    "Model rarely changes baseline (20% no change, 40% one change)",
    "Gains from extra-sentential dependencies",
    "Deixis and lexical cohesion improve more than VP ellipsis"
  ],
  "key_contributions": [
    "First monolingual context-aware MT",
    "Strong gains in BLEU, discourse, human eval",
    "VP ellipsis hardest to capture"
  ],
  "model_setup": {
    "architecture": "Transformer base (6 layers, 8 heads, 512 dim, 2048 ff)",
    "batch_size": "15k tokens",
    "optimizer": "Adam (β₁=0.9, β₂=0.98, ε=1e-9)",
    "training": "early stopping; averaged from 5 checkpoints"
  },
  "phenomena": {
    "deixis": "T-V distinction; strong improvement",
    "distance": "DocRepair degrades less than CADec with distance",
    "lexical_cohesion": "consistent naming; +22.5 pp over CADec",
    "np_ellipsis": "improved",
    "vp_ellipsis": "hardest; 5 pp drop; no VP ellipsis in Russian; one-way training gains 6%"
  }
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 757 stored · 1 attempt(s) · accepted</summary>

> Machine translation has advanced, with some claiming human parity, yet human raters consistently prefer human translations over machine-generated ones, especially in full documents. This highlights the need for context-aware systems that preserve discourse coherence. Most prior methods rely on full document-level parallel data, which is often unavailable in real-world settings. To address this, we introduce DocRepair—a monolingual, document-level context-aware translation method that requires no parallel data. It uses a sequence-to-sequence Transformer trained on monolingual documents to correct sentence-level inconsistencies by leveraging contextual information.
>
> The model works in two stages: first, a sentence-level translation is generated using a standard MT system. Then, DocRepair takes this translation and context representations to produce contextualized, consistent outputs. It is trained on monolingual data by creating pseudo-inconsistent sequences through round-trip translation—translating Russian to English with beam search (beam size 4), then back-translating with temperature 0.5, and randomly selecting one of 20 sampled outputs per sentence. During training, 10% of input tokens are replaced with random ones to improve robustness. The model uses Adam optimizer with β₁=0.9, β₂=0.98, ε=10⁻⁹, and a learning rate schedule based on warmup steps (16,000) and scale (4).
>
> DocRepair outperforms baseline and CADec by 0.7 BLEU on 4-sentence fragments, with a 0.5 BLEU advantage over its sentence-level repair version. This shows that most gains come from resolving extra-sentential dependencies. On discourse phenomena tests, it achieves strong improvements in deixis, lexical cohesion, and ellipsis (infl.), with a 22.5-point gain over CADec in lexical cohesion. However, VP ellipsis scores drop by nearly 5 percentage points—likely because round-trip translations rarely produce VP ellipsis in English, as Russian lacks this structure. When translating auxiliary verbs like “did,” the model often fails to infer the main verb, leading to missing ellipsis in training data.
>
> Human evaluations on 700 test examples show that in 52% of cases, annotators rated both translations as equal quality. In 73% of cases where a preference was given, the DocRepair translation was chosen over the baseline. This indicates strong human preference for context-aware corrections. Performance degrades less with distance between sentences requiring consistency compared to CADec, suggesting better contextual propagation.
>
> Training data size matters: even with 5 million fragments, DocRepair achieves performance close to that of models trained on 30 million. Deixis is less sensitive to data size than lexical cohesion or ellipsis. The model trained on one-way translations (using direct source-side translations) outperforms the round-trip version by 6% on VP ellipsis, showing that access to real, non-synthetic translations improves performance. In contrast, filtering monolingual data to match parallel data quality (e.g., large time overlap) harms performance, suggesting that strict filtering may distort the natural inconsistency distribution.
>
> Training dynamics show the model initially copies baseline translations (high BLEU with baseline), then gradually improves BLEU with the reference translation while reducing baseline BLEU. Despite convergence, the final model still retains baseline translations in over 80% of cases—only changing more than half the sentences in a group in 14% of fragments. Consistency scores improve steadily during training, reflecting the model’s gradual learning of discourse patterns. These results confirm that DocRepair effectively achieves context-aware translation using only monolingual data, with clear limitations in capturing certain discourse phenomena like VP ellipsis.

</details>

<details><summary>1,024 tokens · JSON · 783 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies via round-trip translations. First pass generates sentence-level translations; second pass uses context representations to produce contextualized outputs. Trained on pseudo-groups from round-trip translations (Russian→English→Russian) with beam search (beam=4) and temperature=0.5, sampling 20 options per sentence and randomly selecting one. 10% token replacement during training. At test time, corrects context-agnostic translations of adjacent sentences.",
  "comparison": "Outperforms baseline MT and two-pass CADec on BLEU (+0.7) and discourse phenomena. Sentence-level repair version gains +0.5 BLEU. Stronger than CADec on deixis, lexical cohesion, and ellipsis (infl.), with 22.5 pp improvement on lexical cohesion. VP ellipsis shows drop of ~5 pp vs CADec; remains hardest to capture with monolingual data.",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018 (English-Russian). Baseline MT trained on 6m sentence pairs with ≥0.9 time overlap. Training uses round-trip translations with 10% token replacement. One-way translations (parallel data) improve VP ellipsis performance by 6% compared to round-trip.",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, ellipsis affecting NP inflection",
    "human evaluation"
  ],
  "human_evaluation": "700 test examples; translations presented in random order; annotators pick better translation or mark equal quality. 52% marked equal quality; DocRepair marked better in 73% of cases where preference was given.",
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong BLEU and discourse improvements over baseline and CADec",
    "VP ellipsis remains hardest to capture with monolingual data",
    "Model benefits from non-synthetic English data via one-way translations"
  ],
  "learning_dynamics": "Model initially copies baseline translations (high baseline BLEU), then gradually improves reference BLEU while reducing baseline BLEU. Converged model has 82.5 BLEU with baseline. Over 20% of test groups have no changes; 40% modify only one sentence; changes in >50% of sentences in only 14% of cases. Consistency scores improve steadily during training.",
  "model_setup": "Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner dim. Batch size ~15k source tokens. Adam optimizer: β₁=0.9, β₂=0.98, ε=1e-9. Learning rate scaled with warmup_steps=16000 and scale=4. Final model averaged from 5 latest checkpoints.",
  "phenomena": {
    "deixis": "tests T-V distinction; context-dependent; improves with monolingual data",
    "ellipsis_infl": "noun inflection depends on elided verb; requires context; improves with monolingual data",
    "lexical_cohesion": "consistent entity naming across sentences; largest gain (22.5 pp) over CADec",
    "vp_ellipsis": "omission of verb phrases; no VP ellipsis in Russian; model lacks exposure during training; hardest to capture with monolingual data"
  },
  "training_variations": {
    "data_amount": "5m fragments achieve performance comparable to 30m; deixis less sensitive to data size",
    "filtering": "parallel data filtered by time overlap leads to worse performance than monolingual data; suggests filtering harms data distribution",
    "one_way_vs_round_trip": "one-way translations (parallel data) improve VP ellipsis by 6% vs round-trip; model benefits from real English data"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 790 stored · 1 attempt(s) · accepted</summary>

> Machine translation has made strides toward human parity, yet human raters consistently prefer human translations over machine-generated ones, especially in full documents. This highlights the importance of context-aware systems that preserve discourse coherence. Most prior methods rely on full document-level parallel data, which is often unavailable in real-world settings. To address this, we introduce DocRepair—a monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies without requiring parallel data. It works by detecting and fixing mismatches between isolated sentences using pseudo-inconsistencies generated through round-trip translations: each sentence is first translated from source to target, then back to source, creating artificial inconsistencies the model learns to resolve. The model is trained on monolingual document-level data and can be applied to any black-box translation system. At test time, it takes a sequence of isolated sentence translations and produces a coherent, context-aware output.
>
> DocRepair is trained on 6 million sentence pairs from the OpenSubtitles2018 corpus with high temporal overlap, using 30 million groups of four consecutive sentences. The model uses a Transformer architecture with 6 layers, 8 attention heads, 512-dimensional embeddings, and 2048-dimensional feed-forward layers. Training employs a large batch size of ~15,000 source tokens, with early stopping based on BLEU convergence and consistency scores. Final results are averaged from the last five checkpoints. The model uses Adam optimizer with β₁=0.9, β₂=0.98, ε=10⁻⁹, and a learning rate schedule that warms up over 16,000 steps with a scale of 4. During training, each token is replaced with a random one with 10% probability to improve robustness.
>
> Evaluation shows strong gains across BLEU, discourse phenomena, and human judgment. DocRepair outperforms both baseline and CADec by 0.7 BLEU, and its sentence-level repair version by 0.5 BLEU. Improvements are most pronounced in deixis and lexical cohesion, with a 22.5-point gain over CADec in lexical cohesion. However, VP ellipsis shows a drop of nearly 5 percentage points, as the model struggles to learn corrections due to the absence of VP ellipsis in Russian—when translating auxiliary verbs like “did,” the model must guess the main verb, which is rarely present in round-trip translations. This suggests that monolingual training limits exposure to such syntactic patterns.
>
> Human evaluations on 700 test examples show that in 52% of cases, annotators rated the translations as equal quality. In 73% of cases where a preference was given, the DocRepair translation was selected as better. This indicates a strong preference for context-aware outputs. Performance degrades less with distance between sentences requiring consistency compared to CADec, suggesting better handling of long-range dependencies. Training on smaller datasets (e.g., 5 million fragments) still achieves performance close to larger-scale models, with deixis being more robust to data size than lexical cohesion or ellipsis. The model trained on one-way translations—using direct source-side translations—performs slightly better than on round-trip translations, especially on VP ellipsis, gaining 6% accuracy. This shows that access to non-synthetic, parallel data helps expose the model to real-world inconsistencies.
>
> Training dynamics reveal that the model initially copies baseline translations, achieving high BLEU with the baseline, then gradually improves BLEU with the reference translation while reducing baseline alignment. Despite convergence, over 20% of test cases show no changes, and only 14% involve changes to more than half the sentences. This reflects the model’s reluctance to modify translations, prioritizing stability. Consistency scores improve steadily during training, confirming the model’s growing ability to resolve contextual mismatches.

</details>

<details><summary>2,048 tokens · JSON · 730 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies using round-trip translations of isolated sentences. First pass generates sentence-level translations; second pass uses context representations to produce contextualized outputs. Trained on monolingual data only, unlike CADec which requires parallel data.",
  "comparison_baseline": "baseline MT (6m pairs, 0.9 time overlap); two-pass CADec model",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; trained on 6m sentence pairs with ≥0.9 time overlap; excludes dev/test/contrastive docs; uses monolingual data only",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, NP inflection ellipsis",
    "human evaluation"
  ],
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong BLEU gains and improvements in discourse phenomena and human evaluation",
    "VP ellipsis is hardest to capture with monolingual data; model underperforms on it vs. CADec",
    "Model benefits from non-synthetic English data via one-way translations"
  ],
  "model_setup": "Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner FF dim; batch size ~15k source tokens; beam search (beam=4); early stopping via BLEU and consistency; final model averaged from 5 latest checkpoints",
  "notes": "VP ellipsis is absent in Russian; translation of auxiliary 'did' forces model to guess main verb; round-trip training lacks VP ellipsis examples; one-way translations expose model to real inconsistencies; monolingual data yields better consistency scores than filtered parallel data",
  "phenomena": {
    "deixis": "context-dependent T-V distinction in Russian; improved by DocRepair",
    "lexical_cohesion": "consistent entity naming across sentences; largest gain over CADec (22.5 pp)",
    "np_inflection_ellipsis": "context-dependent noun phrase inflection; improved",
    "vp_ellipsis": "omission of verb phrases; hardest to capture with monolingual data; performance drops 5 pp vs. CADec; due to lack of VP ellipsis in Russian source; round-trip translations rarely generate it; one-way translations improve accuracy by 6%"
  },
  "results": {
    "bleu": "outperforms baseline and CADec by 0.7 BLEU; sentence-level repair version gains 0.5 BLEU",
    "consistency": "strong gains on deixis and lexical cohesion; VP ellipsis drops 5 pp vs. CADec; performance degrades less than CADec with increasing sentence distance",
    "human_eval": "52% of cases rated as equal quality; 73% of cases where preference was given, DocRepair was better"
  },
  "training_details": {
    "data_filtering": "parallel data requires high time overlap; filtering reduces data quality; monolingual-only data performs better than filtered parallel data",
    "learning_dynamics": "initially copies baseline translations (high baseline BLEU); gradually improves reference BLEU; final baseline BLEU = 82.5; >20% of test groups have no changes; ~40% modify only one sentence; only 14% change >half sentences",
    "one_way": "uses parallel data (1.5m) + monolingual (1m); translations sampled from source side; improves VP ellipsis performance by 6%",
    "round_trip": "Russian→English→Russian; 20 sampled translations per sentence; one randomly selected; 10% token replacement during training"
  }
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

> For deixis, the model achieves the final quality quite quickly; for the rest, it needs a large number of training steps to converge.
> Related Work
> Our work is most closely related to two lines of research: automatic post-editing (APE) and document-level machine translation.
> Related Work ::: Automatic post-editing
> Our model can be regarded as an automatic post-editing system – a system designed to fix systematic MT errors that is decoupled from the main MT system. Automatic post-editing has a long history, including rule-based BIBREF17, statistical BIBREF18 and neural approaches BIBREF19, BIBREF20, BIBREF21.
> In terms of architectures, modern approaches use neural sequence-to-sequence models, either multi-source architectures that consider both the original source and the baseline translation BIBREF19, BIBREF20, or monolingual repair systems, as in BIBREF21, which is concurrent work to ours. True post-editing datasets are typically small and expensive to create BIBREF22, hence synthetic training data has been created that uses original monolingual data as output for the sequence-to-sequence model, paired with an automatic back-translation BIBREF23 and/or round-trip translation as its input(s) BIBREF19, BIBREF21.
> While previous work on automatic post-editing operated on the sentence level, the main novelty of this work is that our DocRepair model operates on groups of sentences and is thus able to fix consistency errors caused by the context-agnostic baseline MT system. We consider this strategy of sentence-level baseline translation and context-aware monolingual repair attractive when parallel document-level data is scarce.
> For training, the DocRepair model only requires monolingual document-level data. While we create synthetic training data via round-trip translation similarly to earlier work BIBREF19, BIBREF21, note that we purposefully use sentence-level MT systems for this to create the types of consistency errors that we aim to fix with the context-aware DocRepair model. Not all types of consistency errors that we want to fix emerge from a round-trip translation, so access to parallel document-level data can be useful (Section SECREF34).
> Related Work ::: Document-level NMT
> Neural models of MT that go beyond the sentence-level are an active research area BIBREF2, BIBREF3, BIBREF4, BIBREF5, BIBREF6, BIBREF7, BIBREF8, BIBREF10, BIBREF9, BIBREF11. Typically, the main MT system is modified to take additional context as its input. One limitation of these approaches is that they assume that parallel document-level training data is available.
> Closest to our work are two-pass models for document-level NMT BIBREF24, BIBREF11, where a second, context-aware model takes the translation and hidden representations of the sentence-level first-pass model as its input. The second-pass model can in principle be trained on a subset of the parallel training data BIBREF11, somewhat relaxing the assumption that all training data is at the document level.
> Our work is different from this previous work in two main respects. Firstly, we show that consistency can be improved with only monolingual document-level training data. Secondly, the DocRepair model is decoupled from the first-pass MT system, which improves its portability.
> Conclusions
> We introduce the first approach to context-aware machine translation using only monolingual document-level data. We propose a monolingual DocRepair model to correct inconsistencies between sentence-level translations. The model performs automatic post-editing on a sequence of sentence-level translations, refining translations of sentences in context of each other. Our approach results in substantial improvements in translation quality as measured by BLEU, targeted contrastive evaluation of several discourse phenomena and human evaluation. Moreover, we perform error analysis and detect which discourse phenomena are hard to capture using only monolingual document-level data. While in the current work we used text fragments of 4 sentences, in future work we would like to consider longer contexts.
> Acknowledgments
> We would like to thank the anonymous reviewers for their comments. The authors also thank David Talbot and Yandex Machine Translation team for helpful discussions and inspiration. Ivan Titov acknowledges support of the European Research Council (ERC StG BroadSem 678254) and the Dutch National Science Foundation (NWO VIDI 639.022.518). Rico Sennrich acknowledges support from the Swiss National Science Foundation (105212_169888), the European Union’s Horizon 2020 research and innovation programme (grant agreement no 825460), and the Royal Society (NAF\R1\180122).

</details>

<details><summary>512 tokens · Paragraphs · 434 stored · 1 attempt(s) · accepted</summary>

> Machine translation still lags behind human translations in full documents. DocRepair addresses this by using only monolingual document-level data to enable context-aware translation, unlike prior methods that require parallel data. It operates as an automatic post-editing system, refining sentence-level translations by fixing inconsistencies through context-aware repair. The model trains a sequence-to-sequence Transformer on 30M four-sentence fragments from OpenSubtitles2018, with 10% token replacement and temperature 0.5 sampling. Training uses Adam optimizer (β₁=0.9, β₂=0.98, ε=10⁻⁹) with warmup_steps=16,000 and scale=4. BLEU improves by 0.7 over baseline and 0.5 over sentence-level repair, primarily due to better handling of extra-sentential dependencies.
>
> DocRepair outperforms baseline and CADec in deixis, lexical cohesion, and ellipsis (infl.), with a 22.5 pp gain in lexical cohesion. VP ellipsis scores drop by 5 pp because round-trip translations rarely produce VP ellipsis in Russian, making it underrepresented in training. One-way translation training improves VP ellipsis accuracy by 6%, showing the benefit of real source data. The model achieves high quality quickly for deixis but requires many training steps for other discourse phenomena.
>
> Human evaluation on 700 cases shows 73% preference for DocRepair over baseline, with 52% rated equal. Performance degrades less with distance than CADec, and even with 5M fragments, results match those from 30M. The model initially copies baseline translations, gradually modifying them—changing more than half sentences in only 14% of cases. Final BLEU with reference improves; with baseline, it drops to 82.5. DocRepair is decoupled from the first-pass MT system, enhancing portability and enabling use without parallel data. It is the first approach to context-aware machine translation using only monolingual document-level data. Future work will explore longer contexts.

</details>

<details><summary>512 tokens · JSON · 472 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual model using round-trip back-translations to create pseudo-inconsistent sentence groups, trained to map them to consistent translations",
  "comparison": "Outperforms baseline and CADec in BLEU (+0.7), discourse, human eval; VP ellipsis drops 5 pp",
  "context": "Decoupled from baseline MT; operates on sentence groups; acts as automatic post-editing; requires only monolingual document-level data",
  "data": {
    "filtering": "monolingual (no filter) > parallel (filtered)",
    "monolingual_data": "30M 4-sentence groups",
    "mt_training": "6M pairs with ≥0.9 time overlap",
    "one_way": "parallel data (1.5M+1M) with source-side translations",
    "round_trip": "Russian→English (beam=4) → English→Russian (temp=0.5); 20 samples, one selected"
  },
  "evaluation": [
    "BLEU",
    "deixis, lexical cohesion, NP/VP ellipsis",
    "human eval: 73% prefer DocRepair, 52% rate as equal"
  ],
  "future_work": "Extend to longer contexts (>4 sentences)",
  "insights": [
    "One-way training improves VP ellipsis by 6%",
    "Monolingual data without filtering better",
    "Model rarely changes baseline (20% no change, 40% one change)",
    "Gains from extra-sentential dependencies",
    "Deixis and lexical cohesion improve more than VP ellipsis"
  ],
  "key_contributions": [
    "First monolingual context-aware MT",
    "Strong gains in BLEU, discourse, human eval",
    "VP ellipsis hardest to capture"
  ],
  "model_setup": {
    "architecture": "Transformer base (6 layers, 8 heads, 512 dim, 2048 ff)",
    "batch_size": "15k tokens",
    "optimizer": "Adam (β₁=0.9, β₂=0.98, ε=1e-9)",
    "training": "early stopping; averaged from 5 checkpoints"
  },
  "phenomena": {
    "deixis": "T-V distinction; strong improvement; converges quickly",
    "distance": "DocRepair degrades less than CADec",
    "lexical_cohesion": "+22.5 pp over CADec",
    "np_ellipsis": "improved",
    "vp_ellipsis": "hardest; 5 pp drop; no VP ellipsis in Russian"
  }
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 787 stored · 1 attempt(s) · accepted</summary>

> Machine translation has made significant progress, yet human raters consistently prefer human translations over machine-generated ones—especially in full documents—highlighting the importance of discourse coherence. Most existing methods rely on full document-level parallel data, which is often unavailable in real-world scenarios. To address this gap, we introduce DocRepair: a monolingual, document-level context-aware translation method that requires no parallel data. It operates in two stages: first, a sentence-level translation is generated using a standard MT system; then, DocRepair uses contextual information to correct inconsistencies, producing more coherent and consistent outputs.
>
> DocRepair is trained on monolingual documents by creating pseudo-inconsistent sequences through round-trip translation—translating Russian to English with beam search (beam size 4), then back-translating with temperature 0.5, and randomly selecting one of 20 sampled outputs per sentence. To improve robustness, 10% of input tokens are replaced with random ones during training. The model uses Adam optimizer with β₁=0.9, β₂=0.98, ε=10⁻⁹, and a learning rate schedule based on 16,000 warmup steps and a scale of 4. It outperforms baseline and CADec by 0.7 BLEU on 4-sentence fragments, with a 0.5 BLEU advantage over its sentence-level repair version, showing that most gains come from resolving extra-sentential dependencies.
>
> On discourse phenomena, DocRepair achieves strong improvements in deixis, lexical cohesion, and ellipsis (infl.), with a 22.5-point gain over CADec in lexical cohesion. However, VP ellipsis scores drop by nearly 5 percentage points—likely because round-trip translations rarely produce VP ellipsis in English, as Russian lacks this structure. The model often fails to infer main verbs when translating auxiliary verbs like “did,” leading to missing ellipsis in training data. Human evaluations on 700 test examples show that in 52% of cases, annotators rated both translations as equal quality. In 73% of cases where a preference was given, the DocRepair translation was chosen, indicating strong human preference for context-aware corrections.
>
> Performance degrades less with distance between sentences requiring consistency compared to CADec, suggesting better contextual propagation. Training data size matters: even with 5 million fragments, DocRepair achieves performance close to that of models trained on 30 million. Deixis is less sensitive to data size than lexical cohesion or ellipsis. A model trained on one-way translations (direct source-side translations) outperforms the round-trip version by 6% on VP ellipsis, showing that real, non-synthetic translations improve performance. Filtering monolingual data to match parallel data quality (e.g., large time overlap) harms performance, suggesting that strict filtering distorts the natural inconsistency distribution.
>
> Training dynamics show the model initially copies baseline translations (high BLEU with baseline), then gradually improves BLEU with the reference translation while reducing baseline BLEU. Despite convergence, the final model still retains baseline translations in over 80% of cases—only changing more than half the sentences in a group in 14% of fragments. Consistency scores improve steadily during training, reflecting the model’s gradual learning of discourse patterns. DocRepair achieves context-aware translation using only monolingual data, with clear limitations in capturing certain discourse phenomena like VP ellipsis. While current work uses 4-sentence fragments, future work will explore longer contexts. DocRepair can be viewed as an automatic post-editing system that fixes systematic errors in sentence-level translations, operating at the document level to address context-agnostic inconsistencies. Unlike prior work, it does not require parallel data and is decoupled from the first-pass MT system, improving portability and applicability.

</details>

<details><summary>1,024 tokens · JSON · 930 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies via round-trip translations. First pass generates sentence-level translations; second pass uses context representations to produce contextualized outputs. Trained on pseudo-groups from round-trip translations (Russian→English→Russian) with beam search (beam=4) and temperature=0.5, sampling 20 options per sentence and randomly selecting one. 10% token replacement during training. At test time, corrects context-agnostic translations of adjacent sentences.",
  "comparison": "Outperforms baseline MT and two-pass CADec on BLEU (+0.7) and discourse phenomena. Sentence-level repair version gains +0.5 BLEU. Stronger than CADec on deixis, lexical cohesion, and ellipsis (infl.), with 22.5 pp improvement on lexical cohesion. VP ellipsis shows drop of ~5 pp vs CADec; remains hardest to capture with monolingual data.",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018 (English-Russian). Baseline MT trained on 6m sentence pairs with ≥0.9 time overlap. Training uses round-trip translations with 10% token replacement. One-way translations (parallel data) improve VP ellipsis performance by 6% compared to round-trip.",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, ellipsis affecting NP inflection",
    "human evaluation"
  ],
  "future_work": "Extend context length beyond 4 sentences to improve discourse coherence",
  "human_evaluation": "700 test examples; translations presented in random order; annotators pick better translation or mark equal quality. 52% marked equal quality; DocRepair marked better in 73% of cases where preference was given.",
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong BLEU and discourse improvements over baseline and CADec",
    "VP ellipsis remains hardest to capture with monolingual data",
    "Model benefits from non-synthetic English data via one-way translations"
  ],
  "learning_dynamics": "Model initially copies baseline translations (high baseline BLEU), then gradually improves reference BLEU while reducing baseline BLEU. Converged model has 82.5 BLEU with baseline. Over 20% of test groups have no changes; 40% modify only one sentence; changes in >50% of sentences in only 14% of cases. Consistency scores improve steadily during training.",
  "learning_pattern": "Model converges slowly for most discourse phenomena; deixis improves rapidly early in training; others require many steps to reach final quality",
  "model_setup": "Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner dim. Batch size ~15k source tokens. Adam optimizer: β₁=0.9, β₂=0.98, ε=1e-9. Learning rate scaled with warmup_steps=16000 and scale=4. Final model averaged from 5 latest checkpoints.",
  "phenomena": {
    "deixis": "tests T-V distinction; context-dependent; improves quickly with training; model achieves final quality early",
    "ellipsis_infl": "noun inflection depends on elided verb; requires context; improves with monolingual data",
    "lexical_cohesion": "consistent entity naming across sentences; largest gain (22.5 pp) over CADec",
    "vp_ellipsis": "omission of verb phrases; no VP ellipsis in Russian; model lacks exposure during training; hardest to capture with monolingual data"
  },
  "related_work": {
    "automatic_post_editing": "DocRepair functions as a monolingual post-editing system; uses synthetic data from round-trip translation; differs by operating on sentence groups to fix context-agnostic errors; benefits from sentence-level MT to generate consistency errors",
    "document_level_nmt": "Two-pass document-level models use parallel data and context-aware second-pass models; DocRepair is decoupled from first-pass MT, improving portability; shows monolingual data suffices for consistency improvement"
  },
  "training_variations": {
    "data_amount": "5m fragments achieve performance comparable to 30m; deixis less sensitive to data size",
    "filtering": "parallel data filtered by time overlap leads to worse performance than monolingual data; suggests filtering harms data distribution",
    "one_way_vs_round_trip": "one-way translations (parallel data) improve VP ellipsis by 6% vs round-trip; model benefits from real English data"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 759 stored · 1 attempt(s) · accepted</summary>

> Machine translation has advanced toward human parity, yet human raters consistently prefer human-like translations, especially in full documents. This underscores the need for context-aware systems that preserve discourse coherence. Most existing methods rely on scarce parallel document-level data, which is often unavailable in real-world settings. To address this, we introduce DocRepair—a monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies without requiring parallel data. It works by detecting and fixing mismatches using pseudo-inconsistencies generated through round-trip translations: each sentence is translated from source to target and back, creating artificial errors the model learns to resolve. The model is trained on monolingual document-level data and can be applied to any black-box translation system, making it portable and practical.
>
> DocRepair is trained on 6 million sentence pairs from OpenSubtitles2018 with high temporal overlap, using 30 million groups of four consecutive sentences. It employs a Transformer architecture with 6 layers, 8 attention heads, 512-dimensional embeddings, and 2048-dimensional feed-forward layers. Training uses a batch size of ~15,000 source tokens, with early stopping based on BLEU convergence and consistency scores. Final results are averaged from the last five checkpoints. The model uses Adam optimizer with β₁=0.9, β₂=0.98, ε=10⁻⁹, and a learning rate that warms up over 16,000 steps with a scale of 4. To improve robustness, each token is replaced with a random one with 10% probability during training.
>
> Evaluation shows strong gains across BLEU, discourse phenomena, and human judgment. DocRepair outperforms baselines and CADec by 0.7 BLEU, and its sentence-level version by 0.5 BLEU. Improvements are most notable in lexical cohesion, where it gains 22.5 points over CADec, and in deixis, where performance improves rapidly during training. However, VP ellipsis suffers a 5-point drop, as the model lacks exposure to such syntactic patterns in round-trip translations—especially when translating auxiliary verbs like “did” without the main verb. This highlights a limitation of monolingual training in capturing complex syntactic structures.
>
> Human evaluations on 700 test cases show that in 52% of cases, annotators rated the translations as equal quality. In 73% of cases where a preference was given, the DocRepair translation was selected as better, indicating a strong preference for context-aware outputs. Performance degrades less with sentence distance compared to CADec, showing better handling of long-range dependencies. Training on smaller datasets (e.g., 5 million fragments) still yields strong results, with deixis being more robust to data size than lexical cohesion or ellipsis. A model trained on one-way translations—using direct source-side translations—performs slightly better, especially on VP ellipsis, gaining 6% accuracy, suggesting that real-world, non-synthetic data helps expose the model to actual inconsistencies.
>
> The model initially copies baseline translations, achieving high BLEU scores, then gradually improves BLEU while reducing baseline alignment. Despite convergence, over 20% of test cases show no changes, and only 14% involve modifications to more than half the sentences, reflecting its conservative nature and preference for stability. Consistency scores improve steadily, confirming its growing ability to resolve contextual mismatches. DocRepair represents the first context-aware translation approach using only monolingual data, offering a practical, portable solution for improving translation quality without access to parallel corpora. Future work will explore longer contextual spans to capture more complex discourse patterns.

</details>

<details><summary>2,048 tokens · JSON · 772 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "approach": "DocRepair: context-aware monolingual document-level MT model that performs automatic post-editing on sentence-level translations; first pass uses baseline MT, second pass refines with context; decoupled from main MT system, improves portability",
  "comparison_baseline": "baseline MT (6m pairs, 0.9 time overlap); two-pass CADec model",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; trained on 6m sentence pairs with ≥0.9 time overlap; monolingual-only; synthetic data via round-trip translation (Russian→English→Russian) and one-way translations (parallel + monolingual)",
  "evaluation": [
    "BLEU score",
    "contrastive evaluation of four discourse phenomena: deixis, lexical cohesion, VP ellipsis, NP inflection ellipsis",
    "human evaluation"
  ],
  "future_work": "extend context length beyond 4 sentences",
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong BLEU gains and improvements in discourse phenomena and human evaluation",
    "VP ellipsis is hardest to capture; model underperforms vs. CADec due to lack of VP ellipsis in Russian source",
    "Model benefits from non-synthetic English data via one-way translations",
    "Achieves fast convergence on deixis; requires many steps for other phenomena"
  ],
  "model_setup": "Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner FF dim; batch size ~15k source tokens; beam search (beam=4); early stopping via BLEU and consistency; final model averaged from 5 latest checkpoints",
  "notes": "VP ellipsis absent in Russian; translation of auxiliary 'did' forces model to guess main verb; round-trip training lacks VP ellipsis examples; one-way translations improve VP ellipsis accuracy by 6%; model converges quickly on deixis but slowly on other phenomena",
  "phenomena": {
    "deixis": "context-dependent T-V distinction; achieved fast convergence; improved by DocRepair",
    "lexical_cohesion": "consistent entity naming; largest gain over CADec (22.5 pp)",
    "np_inflection_ellipsis": "context-dependent noun phrase inflection; improved",
    "vp_ellipsis": "omission of verb phrases; hardest to capture; performance drops 5 pp vs. CADec; due to lack of VP ellipsis in source; round-trip translations rarely generate it; one-way translations improve accuracy by 6%"
  },
  "results": {
    "bleu": "outperforms baseline and CADec by 0.7 BLEU; sentence-level repair version gains 0.5 BLEU",
    "consistency": "strong gains on deixis and lexical cohesion; VP ellipsis drops 5 pp vs. CADec; performance degrades less than CADec with increasing sentence distance",
    "human_eval": "52% rated as equal quality; 73% of preference cases favored DocRepair"
  },
  "training_details": {
    "convergence": "fast convergence on deixis; slow convergence on lexical cohesion, NP inflection, VP ellipsis",
    "data_filtering": "parallel data requires high time overlap; filtering reduces data quality; monolingual-only data performs better than filtered parallel data",
    "learning_dynamics": "initially copies baseline translations (high baseline BLEU); gradually improves reference BLEU; final baseline BLEU = 82.5; >20% of test groups have no changes; ~40% modify only one sentence; only 14% change >half sentences",
    "one_way": "uses parallel (1.5m) + monolingual (1m) data; translations sampled from source side; improves VP ellipsis by 6%",
    "round_trip": "Russian→English→Russian; 20 sampled translations per sentence; one randomly selected; 10% token replacement during training"
  }
}
~~~~

</details>
