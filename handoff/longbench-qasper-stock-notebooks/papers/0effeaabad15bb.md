# Stock evaluation · QASPER paper 1909.01383

[All stock questions](../README.md) · [Exact case data](0effeaabad15bb.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/0effeaabad15bb.md) · [Original model calls](../raw/block-06.zip)

Stock Qwen3-4B-Instruct-2507 read 5,104 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-04af9dc96013a1bc7faecbc589f7ea5c207e92c7d9a3495e"></a>

### what was the baseline?

Question ID `04af9dc96013a1bc7faecbc589f7ea5c207e92c7d9a3495e`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

-  MT system on the data released by BIBREF11
- Transformer base, two-pass CADec model

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | The baseline was a context-agnostic sentence-level machine translation model trained on 6 million sentence pairs with high time overlap. | 9.09 |
| Recent text | The baseline was the context-agnostic sentence-level translation used as input for the DocRepair model. | 12.50 |
| Bullet notebook | The baseline was the standard machine translation system used for comparison, specifically the initial MT system before applying DocRepair. | 17.39 |
| JSON notebook | The baseline was the initial sentence-level translations produced by the monolingual translation system before context-aware correction. | 20.00 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> We use the publicly available OpenSubtitles2018 corpus BIBREF12 for English and Russian. For a fair comparison with previous work, we train the baseline MT system on the data released by BIBREF11. Namely, our MT system is trained on 6m instances. These are sentence pairs with a relative time overlap of subtitle frames between source and target language subtitles of at least $0.9$.

**Annotation 2** · text

> The baseline model, the model used for back-translation, and the DocRepair model are all Transformer base models BIBREF15. More precisely, the number of layers is $N=6$ with $h = 8$ parallel attention layers, or heads. The dimensionality of input and output is $d_{model} = 512$, and the inner-layer of a feed-forward networks has dimensionality $d_{ff}=2048$. We use regularization as described in BIBREF15.

> As a second baseline, we use the two-pass CADec model BIBREF11. The first pass produces sentence-level translations. The second pass takes both the first-pass translation and representations of the context sentences as input and returns contextualized translations. CADec requires document-level parallel training data, while DocRepair only needs monolingual training data.


</details>

<a name="q-ea58638e132307bb3f2c24abeb0e2d07eaf162e3e1d12b57"></a>

### how many humans evaluated the results?

Question ID `ea58638e132307bb3f2c24abeb0e2d07eaf162e3e1d12b57`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Unanswerable
- Unanswerable

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | 700 humans evaluated the results. | 0.00 |
| Recent text | unanswerable | 100.00 |
| Bullet notebook | Unanswerable | 100.00 |
| JSON notebook | 700 humans evaluated the results. | 0.00 |
| No context | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · abstention

No cited passage in this annotation.

**Annotation 2** · abstention

No cited passage in this annotation.


</details>

## Full article

The 3 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](0effeaabad15bb.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 3</summary>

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

<a name="source-2"></a>

<details><summary>Source passage 2 of 3</summary>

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

<a name="source-3"></a>

<details><summary>Source passage 3 of 3</summary>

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

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

> rying Training Data ::: The amount of training data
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
> Figure FIGREF42 shows how consistency scores are changing in training. For deixis, the model achieves the final quality quite quickly; for the rest, it needs a large number of training steps to converge.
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

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 3

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 563 stored tokens · 0 repairs · accepted</summary>

> - Machine translation (MT) shows human preference in full-document evaluation, highlighting need for context-aware systems.
> - Most prior context-aware MT relies on full document-level parallel data, which is rare in practice.
> - Proposed approach: uses only monolingual document-level data to build context-aware MT via DocRepair.
> - DocRepair is a monolingual sequence-to-sequence model that corrects inconsistencies in sentence-level translations by mapping inconsistent groups (from round-trip translations) to consistent ones (from original monolingual data).
> - No dependency on the MT model being corrected; works with any black-box system.
> - Training: sample sentence groups from monolingual data; for each sentence, perform back-translation (source → target → source); form inconsistent groups from round-trip outputs; train DocRepair to map inconsistent → consistent.
> - Inference: first generate sentence-level translations with context-agnostic MT; then apply DocRepair to correct inconsistencies.
> - Evaluated on: BLEU, contrastive tests for discourse phenomena, and human evaluation.
> - Strong improvements across all metrics.
> - Four discourse phenomena tested: deixis, lexical cohesion, VP ellipsis, and NP inflection ellipsis.
> - VP ellipsis is hardest to capture using only round-trip translations.
> - Test sets: each contains true examples and contrastive ones differing in one aspect; system scores candidates; accuracy = % of times true translation is preferred.
> - Deixis: tests T-V distinction (e.g., "tu" vs. "vos") in Russian; context-dependent.
> - Ellipsis: two types – (infl.) noun phrase inflection depends on elided verb; (VP) verb phrase omission in English, requires prediction in Russian.
> - Lexical cohesion: tests consistency in named entity translation across sentences.
> - Data: OpenSubtitles2018 (6M sentence pairs for baseline; 30M 4-sentence groups for monolingual training).
> - Preprocessing: lowercase, BPE tokenization (32K vocab), beam search (beam=4), batch size ~15K source tokens.
> - Models: all use Transformer base (6 layers, 8 heads, 512 dim, 2048 FF dim).
> - Baseline: standard MT + two-pass CADec model.
> - Early stopping: BLEU convergence (general dev) + consistency scores (dev sets); no dev set for ellipsis.
> - Final model: average of 5 latest checkpoints.
> - Key contribution: first monolingual context-aware MT method; outperforms baselines in BLEU, discourse phenomena, and human evaluation; identifies VP ellipsis as hardest to capture.

</details>

<details><summary>JSON notebook · 359 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that corrects inconsistencies in sentence-level translations by using round-trip back-translations to create pseudo-inconsistent groups, trained to map them to consistent ones from monolingual data",
  "comparison": "DocRepair outperforms baseline and two-pass CADec on all metrics; round-trip translations show limited success on VP ellipsis",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; baseline MT trained on 6m sentence pairs with ≥0.9 time overlap; monolingual data excludes documents from development/test/contrastive sets",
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
  "model_setup": "all models are Transformer base: 6 layers, 8 heads, 512 dim, 2048 inner FF dim; batch size ~15k tokens; beam search with beam=4; early stopping via BLEU and consistency convergence; final model averaged from 5 latest checkpoints",
  "phenomena": {
    "deixis": "tests T-V distinction (formal/informal 'you') in Russian; context-dependent",
    "lexical_cohesion": "tests consistent naming of entities across sentences",
    "np_ellipsis": "omission affecting noun inflection; context-dependent",
    "vp_ellipsis": "omission of verb phrases; requires prediction in target language; hardest to capture with monolingual data"
  }
}
~~~~

</details>

### Update 2 of 3

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 604 stored tokens · 0 repairs · accepted</summary>

> - Machine translation (MT) shows human preference in full-document evaluation, emphasizing need for context-aware systems.
> - Most context-aware MT relies on rare full-document parallel data; proposed method uses only monolingual document-level data via DocRepair.
> - DocRepair: monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies by mapping inconsistent (round-trip) groups to consistent (original) ones.
> - Works with any black-box MT system; no dependency on the MT model being corrected.
> - Training: sample 4-sentence groups from monolingual data; translate Russian→English (beam=4), then English→Russian (temp=0.5, 20 samples, one randomly selected per batch); replace 10% of tokens with random ones.
> - Inference: first generate sentence-level translations with context-agnostic MT; then apply DocRepair to correct inconsistencies.
> - Evaluated on BLEU, discourse phenomena (deixis, lexical cohesion, VP/inflection ellipsis), and human evaluation.
> - Strong improvements: +0.7 BLEU over baseline, +0.5 BLEU over sentence-level repair version; most gain from fixing extra-sentential dependencies.
> - Deixis: T-V distinction (e.g., "tu" vs. "vos") in Russian; improved significantly.
> - Lexical cohesion: consistency of named entity translation; largest gain (22.5 pp) over CADec.
> - VP ellipsis: hardest to capture; drop of ~5 pp in consistency scores; due to lack of VP ellipsis in Russian and absence in round-trip training data.
> - Round-trip translations rarely contain VP ellipsis because auxiliary "did" is not translated as "do" in Russian.
> - One-way translations (from source side) improve VP ellipsis accuracy by 6 pp vs. round-trip; shows benefit of exposure to real Russian translations.
> - Monolingual data outperforms filtered parallel data in quality; filtering for reliable translations distorts data distribution.
> - Human evaluation: 52% of cases rated as equal quality; DocRepair marked better in 73% of preference cases.
> - Performance degrades less with distance in DocRepair vs. CADec, especially for deixis and lexical cohesion.
> - DocRepair trained on 5M fragments achieves performance comparable to 30M; deixis less sensitive to data size.
> - Training dynamics: model initially copies baseline translations (high baseline BLEU), then gradually improves reference BLEU; final baseline BLEU = 82.5; &gt;20% of test groups have zero changes; only 14% modify &gt;50% of sentences.
> - Key contribution: first monolingual context-aware MT method; outperforms baselines in BLEU, discourse, and human evaluation; identifies VP ellipsis as hardest to capture due to data limitations.

</details>

<details><summary>JSON notebook · 671 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that generates contextualized translations via round-trip back-translations; first pass produces sentence-level translations, second pass uses context representations for correction; trained on pseudo-inconsistent groups created by translating monolingual data bidirectionally",
  "comparison": "Outperforms baseline and CADec in BLEU (+0.7), discourse phenomena (except VP ellipsis), and human evaluation; sentence-level repair version gains +0.5 BLEU; one-way translation model gains 6% accuracy on VP ellipsis vs round-trip",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; 6m instances used for round-trip training; monolingual data excludes dev/test/contrastive sets; one-way training uses 1.5m parallel + 1m monolingual instances",
  "evaluation": [
    "BLEU score",
    "deixis, lexical cohesion, NP/VP ellipsis consistency",
    "human evaluation (700 examples, 52% equal quality, 73% prefer DocRepair)"
  ],
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong gains in BLEU, discourse consistency, and human preference",
    "VP ellipsis hardest to capture due to lack of exposure in round-trip training",
    "One-way translations improve VP ellipsis performance by exposing model to real inconsistencies"
  ],
  "learning_dynamics": "Model initially copies baseline translations (high baseline BLEU); gradually improves reference BLEU, drops baseline BLEU; converged model still has 82.5 BLEU vs baseline; >20% of test groups have zero changes; ~40% modify only one sentence; only 14% change >half sentences",
  "model_setup": "Transformer base (6 layers, 8 heads, 512 dim, 2048 FF dim); batch size ~15k tokens; beam search (beam=4); Adam optimizer (β₁=0.9, β₂=0.98, ε=1e-9); warmup_steps=16000, scale=4; early stopping via BLEU and consistency; final model averaged from 5 latest checkpoints",
  "phenomena": {
    "deixis": "T-V distinction in Russian; context-dependent; improves with data size",
    "lexical_cohesion": "consistent entity naming; largest gain over CADec (22.5 pp); less sensitive to data amount",
    "np_ellipsis": "noun inflection omission; context-dependent",
    "vp_ellipsis": "verb phrase omission; hardest to capture; round-trip training lacks exposure; one-way training improves accuracy by 6%"
  },
  "training_notes": {
    "data_filtering": "parallel data requires large time overlap; filtering reduces quality; monolingual data performs better",
    "data_size": "5m data achieves performance near 30m; deixis less sensitive to size than lexical cohesion/ellipsis",
    "one_way": "uses parallel data (1.5m) + monolingual (1m); samples from source side; better for VP ellipsis",
    "round_trip": "translates Russian→English (beam=4), then English→Russian (temp=0.5); 20 samples per sentence, one randomly selected; 10% token replacement in input"
  }
}
~~~~

</details>

### Update 3 of 3

[Source passage 3](#source-3)

<details><summary>Bullet notebook · 663 stored tokens · 0 repairs · accepted</summary>

> - Machine translation (MT) shows human preference in full-document evaluation, highlighting need for context-aware systems.
> - First monolingual context-aware MT method using only document-level monolingual data via DocRepair.
> - DocRepair: monolingual sequence-to-sequence model that corrects sentence-level translation inconsistencies by mapping inconsistent (round-trip) groups to consistent (original) ones.
> - Works with any black-box MT system; no dependency on MT model being modified.
> - Training: sample 4-sentence groups from monolingual data; translate Russian→English (beam=4), then English→Russian (temp=0.5, 20 samples, one per batch); replace 10% of tokens with noise.
> - Inference: generate sentence-level translations with context-agnostic MT; apply DocRepair to fix inconsistencies.
> - Evaluated on BLEU, discourse phenomena (deixis, lexical cohesion, VP/inflection ellipsis), and human evaluation.
> - Strong gains: +0.7 BLEU over baseline, +0.5 BLEU over sentence-level repair; largest gains in lexical cohesion (22.5 pp over CADec) and deixis.
> - Deixis (e.g., "tu" vs. "vos"): improved significantly; model achieves final quality quickly.
> - Lexical cohesion: highest gain; consistency of named entities; outperforms CADec.
> - VP ellipsis: hardest to capture; ~5 pp drop in consistency; due to absence in Russian and round-trip translations (auxiliary "did" not translated as "do").
> - One-way translations (source-side) improve VP ellipsis by 6 pp vs. round-trip; shows benefit of real language exposure.
> - Monolingual data outperforms filtered parallel data; filtering distorts data distribution.
> - Human evaluation: 52% rated equal; DocRepair rated better in 73% of preference cases.
> - Performance degrades less with distance in DocRepair vs. CADec, especially for deixis and lexical cohesion.
> - DocRepair trained on 5M fragments matches 30M performance; deixis less sensitive to data size.
> - Training dynamics: starts by copying baseline (BLEU=82.5), gradually improves reference BLEU; &gt;20% of test groups have zero changes; only 14% modify &gt;50% of sentences.
> - Key novelty: decoupled from first-pass MT; enables portability and works with any baseline system.
> - Related to automatic post-editing (APE): fixes systematic errors via monolingual repair; differs by operating on sentence groups, not individual sentences.
> - Unlike prior APE, uses synthetic round-trip data with sentence-level MT to create target errors.
> - Unlike document-level NMT models, does not require parallel data; decoupled from first-pass MT; more portable.
> - Two-pass document-level NMT models use parallel data and context-aware second pass; our method improves consistency without parallel data.
> - Error analysis identifies VP ellipsis as hardest due to data limitations.
> - Future work: extend to longer contexts (e.g., &gt;4 sentences).

</details>

<details><summary>JSON notebook · 789 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "approach": "DocRepair: monolingual sequence-to-sequence model that generates contextualized translations via round-trip back-translations; first pass produces sentence-level translations, second pass uses context representations for correction; trained on pseudo-inconsistent groups created by translating monolingual data bidirectionally",
  "comparison": "Outperforms baseline and CADec in BLEU (+0.7), discourse phenomena (except VP ellipsis), and human evaluation; sentence-level repair version gains +0.5 BLEU; one-way translation model gains 6% accuracy on VP ellipsis vs round-trip",
  "context_awareness": "Operates on sentence groups to fix context-agnostic baseline errors; decoupled from first-pass MT system; improves consistency in discourse phenomena",
  "data": "30m groups of 4 consecutive sentences from OpenSubtitles2018; 6m instances used for round-trip training; monolingual data excludes dev/test/contrastive sets; one-way training uses 1.5m parallel + 1m monolingual instances",
  "evaluation": [
    "BLEU score",
    "deixis, lexical cohesion, NP/VP ellipsis consistency",
    "human evaluation (700 examples, 52% equal quality, 73% prefer DocRepair)"
  ],
  "future_work": "extend context to longer than 4 sentences",
  "key_contributions": [
    "First context-aware MT using only monolingual document-level data",
    "Strong gains in BLEU, discourse consistency, and human preference",
    "VP ellipsis hardest to capture due to lack of exposure in round-trip training",
    "One-way translations improve VP ellipsis performance by exposing model to real inconsistencies"
  ],
  "learning_dynamics": "Model initially copies baseline translations (high baseline BLEU); gradually improves reference BLEU, drops baseline BLEU; converged model still has 82.5 BLEU vs baseline; >20% of test groups have zero changes; ~40% modify only one sentence; only 14% change >half sentences",
  "model_setup": "Transformer base (6 layers, 8 heads, 512 dim, 2048 FF dim); batch size ~15k tokens; beam search (beam=4); Adam optimizer (β₁=0.9, β₂=0.98, ε=1e-9); warmup_steps=16000, scale=4; early stopping via BLEU and consistency; final model averaged from 5 latest checkpoints",
  "phenomena": {
    "deixis": "T-V distinction in Russian; context-dependent; improves quickly with training; less sensitive to data size",
    "lexical_cohesion": "consistent entity naming; largest gain over CADec (22.5 pp); less sensitive to data amount",
    "np_ellipsis": "noun inflection omission; context-dependent",
    "vp_ellipsis": "verb phrase omission; hardest to capture; round-trip training lacks exposure; one-way training improves accuracy by 6%"
  },
  "related_work": {
    "automatic_post_editing": "uses synthetic data from back-translation; operates at sentence level; monolingual repair systems like ours improve consistency in context",
    "document_level_nmt": "uses parallel document-level data; two-pass models take baseline translation and hidden states; DocRepair avoids this dependency and uses only monolingual data"
  },
  "training_notes": {
    "data_filtering": "parallel data requires large time overlap; filtering reduces quality; monolingual data performs better",
    "data_size": "5m data achieves performance near 30m; deixis less sensitive to size than lexical cohesion/ellipsis",
    "one_way": "uses parallel data (1.5m) + monolingual (1m); samples from source side; better for VP ellipsis",
    "round_trip": "translates Russian→English (beam=4), then English→Russian (temp=0.5); 20 samples per sentence, one randomly selected; 10% token replacement in input"
  }
}
~~~~

</details>
