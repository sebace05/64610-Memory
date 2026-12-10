# Stock evaluation · QASPER paper 1906.01081

[All stock questions](../README.md) · [Exact case data](ae5c8ada4d5c1a.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/ae5c8ada4d5c1a.md) · [Original model calls](../raw/block-04.zip)

Stock Qwen3-4B-Instruct-2507 read 5,058 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-7e339da53449dbd58a1e815d55e440e712af6a1950f342b7"></a>

### Ngrams of which length are aligned using PARENT?

Question ID `7e339da53449dbd58a1e815d55e440e712af6a1950f342b7`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Unanswerable
- Answer with content missing: (Parent subsections) combine precisions for n-gram orders 1-4

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | N-grams of order INLINEFORM7 are aligned using PARENT. | 10.00 |
| Recent text | Unanswerable | 100.00 |
| Bullet notebook | Unanswerable | 100.00 |
| JSON notebook | Unanswerable | 100.00 |
| No context | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · abstention

No cited passage in this annotation.

**Annotation 2** · text

> We show that existing automatic metrics, including BLEU, correlate poorly with human judgments when the evaluation sets contain divergent references (§ SECREF36 ). For many table-to-text generation tasks, the tables themselves are in a pseudo-natural language format (e.g., WikiBio, WebNLG BIBREF6 , and E2E-NLG BIBREF10 ). In such cases we propose to compare the generated text to the underlying table as well to improve evaluation. We develop a new metric, PARENT (Precision And Recall of Entailed N-grams from the Table) (§ SECREF3 ). When computing precision, PARENT effectively uses a union of the reference and the table, to reward correct information missing from the reference. When computing recall, it uses an intersection of the reference and the table, to ignore extra incorrect information in the reference. The union and intersection are computed with the help of an entailment model to decide if a text n-gram is entailed by the table. We show that this method is more effective than using the table as an additional reference. Our main contributions are:

> PARENT evaluates each instance INLINEFORM0 separately, by computing the precision and recall of INLINEFORM1 against both INLINEFORM2 and INLINEFORM3 .


</details>

## Full article

The 3 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](ae5c8ada4d5c1a.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 3</summary>

> Introduction
> The task of generating natural language descriptions of structured data (such as tables) BIBREF2 , BIBREF3 , BIBREF4 has seen a growth in interest with the rise of sequence to sequence models that provide an easy way of encoding tables and generating text from them BIBREF0 , BIBREF1 , BIBREF5 , BIBREF6 .
> For text generation tasks, the only gold standard metric is to show the output to humans for judging its quality, but this is too expensive to apply repeatedly anytime small modifications are made to a system. Hence, automatic metrics that compare the generated text to one or more reference texts are routinely used to compare models BIBREF7 . For table-to-text generation, automatic evaluation has largely relied on BLEU BIBREF8 and ROUGE BIBREF9 . The underlying assumption behind these metrics is that the reference text is gold-standard, i.e., it is the ideal target text that a system should generate. In practice, however, when datasets are collected automatically and heuristically, the reference texts are often not ideal. Figure FIGREF2 shows an example from the WikiBio dataset BIBREF0 . Here the reference contains extra information which no system can be expected to produce given only the associated table. We call such reference texts divergent from the table.
> We show that existing automatic metrics, including BLEU, correlate poorly with human judgments when the evaluation sets contain divergent references (§ SECREF36 ). For many table-to-text generation tasks, the tables themselves are in a pseudo-natural language format (e.g., WikiBio, WebNLG BIBREF6 , and E2E-NLG BIBREF10 ). In such cases we propose to compare the generated text to the underlying table as well to improve evaluation. We develop a new metric, PARENT (Precision And Recall of Entailed N-grams from the Table) (§ SECREF3 ). When computing precision, PARENT effectively uses a union of the reference and the table, to reward correct information missing from the reference. When computing recall, it uses an intersection of the reference and the table, to ignore extra incorrect information in the reference. The union and intersection are computed with the help of an entailment model to decide if a text n-gram is entailed by the table. We show that this method is more effective than using the table as an additional reference. Our main contributions are:
> Table-to-Text Generation
> We briefly review the task of generating natural language descriptions of semi-structured data, which we refer to as tables henceforth BIBREF11 , BIBREF12 . Tables can be expressed as set of records INLINEFORM0 , where each record is a tuple (entity, attribute, value). When all the records are about the same entity, we can truncate the records to (attribute, value) pairs. For example, for the table in Figure FIGREF2 , the records are {(Birth Name, Michael Dahlquist), (Born, December 22 1965), ...}. The task is to generate a text INLINEFORM1 which summarizes the records in a fluent and grammatical manner. For training and evaluation we further assume that we have a reference description INLINEFORM2 available for each table. We let INLINEFORM3 denote an evaluation set of tables, references and texts generated from a model INLINEFORM4 , and INLINEFORM5 , INLINEFORM6 denote the collection of n-grams of order INLINEFORM7 in INLINEFORM8 and INLINEFORM9 , respectively. We use INLINEFORM10 to denote the count of n-gram INLINEFORM11 in INLINEFORM12 , and INLINEFORM13 to denote the minimum of its counts in INLINEFORM14 and INLINEFORM15 . Our goal is to assign a score to the model, which correlates highly with human judgments of the quality of that model.
> PARENT
> PARENT evaluates each instance INLINEFORM0 separately, by computing the precision and recall of INLINEFORM1 against both INLINEFORM2 and INLINEFORM3 .
> Evaluation via Information Extraction
> BIBREF1 proposed to use an auxiliary model, trained to extract structured records from text, for evaluation. However, the extraction model presented in that work is limited to the closed-domain setting of basketball game tables and summaries. In particular, they assume that each table has exactly the same set of attributes for each entity, and that the entities can be identified in the text via string matching. These assumptions are not valid for the open-domain WikiBio dataset, and hence we train our own extraction model to replicate their evaluation scheme.
> Our extraction system is a pointer-generator network BIBREF19 , which learns to produce a linearized version of the table from the text. The network learns which attributes need to be populated in the output table, along with their values. It is trained on the training set of WikiBio. At test time we parsed the output strings into a set of (attribute, value) tuples and compare it to the ground truth table. The F-score of this text-to-table system was INLINEFORM0 , which is comparable to other challenging open-domain settings BIBREF20 . More details are included in the Appendix SECREF52 .
> Given this information extraction system, we consider the following metrics for evaluation, along the lines of BIBREF1 . Content Selection (CS): F-score for the (attribute, value) pairs extracted from the generated text compared to those extracted from the reference. Relation Generation (RG): Precision for the (attribute, value) pairs extracted from the generated text compared to those in the ground truth table. RG-F: Since our task emphasizes the recall of information from the table as well, we consider another variant which computes the F-score of the extracted pairs to those in the table. We omit the content ordering metric, since our extraction system does not align records to the input text.
> Experiments &amp; Results
> In this section we compare several automatic evaluation metrics by checking their correlation with the scores assigned by humans to table-to-text models. Specifically, given INLINEFORM0 models INLINEFORM1 , and their outputs on an evaluation set, we show these generated texts to humans to judge their quality, and obtain aggregated human evaluation scores for all the models, INLINEFORM2 (§ SECREF33 ). Next, to evaluate an automatic metric, we compute the scores it assigns to each model, INLINEFORM3 , and check the Pearson correlation between INLINEFORM4 and INLINEFORM5 BIBREF21 .
> Data &amp; Models
> Our main experiments are on the WikiBio dataset BIBREF0 , which is automatically constructed and contains many divergent references. In § SECREF47 we also present results on the data released as part of the WebNLG challenge.
> We developed several models of varying quality for generating text from the tables in WikiBio. This gives us a diverse set of outputs to evaluate the automatic metrics on. Table TABREF32 lists the models along with their hyperparameter settings and their scores from the human evaluation (§ SECREF33 ). Our focus is primarily on neural sequence-to-sequence methods since these are most widely used, but we also include a template-based baseline. All neural models were trained on the WikiBio training set. Training details and sample outputs are included in Appendices SECREF56 &amp; SECREF57 .
> We divide these models into two categories and measure correlation separately for both the categories. The first category, WikiBio-Systems, includes one model each from the four families listed in Table TABREF32 . This category tests whether a metric can be used to compare different model families with a large variation in the quality of their outputs. The second category, WikiBio-Hyperparams, includes 13 different hyperparameter settings of PG-Net BIBREF19 , which was the best performing system overall. 9 of these were obtained by varying the beam size and length normalization penalty of the decoder network BIBREF23 , and the remaining 4 were obtained by re-scoring beams of size 8 with the information extraction model described in § SECREF4 . All the models in this category produce high quality fluent texts, and differ primarily on the quantity and accuracy of the information they express. Here we are testing whether a metric can be used to compare similar systems with a small variation in performance. This is an important use-case as metrics are often used to tune hyperparameters of a model.
> Human Evaluation
> We collected human judgments on the quality of the 16 models trained for WikiBio, plus the reference texts. Workers on a crowd-sourcing platform, proficient in English, were shown a table with pairs of generated texts, or a generated text and the reference, and asked to select the one they prefer. Figure FIGREF34 shows the instructions they were given. Paired comparisons have been shown to be superior to rating scales for comparing generated texts BIBREF24 . However, for measuring correlation the comparisons need to be aggregated into real-valued scores, INLINEFORM0 , for each of the INLINEFORM1 models. For this, we use Thurstone's method BIBREF22 , which assigns a score to each model based on how many times it was preferred over an alternative.
> The data collection was performed separately for models in the WikiBio-Systems and WikiBio-Hyperparams categories. 1100 tables were sampled from the development set, and for each table we got 8 different sentence pairs annotated across the two categories, resulting in a total of 8800 pairwise comparisons. Each pair was judged by one worker only which means there may be noise at the instance-level, but the aggregated system-level scores had low variance (cf. Table TABREF32 ). In total around 500 different workers were involved in the annotation. References were also included in the evaluation, and they received a lower score than PG-Net, highlighting the divergence in WikiBio.
> Compared Metrics
> Text only: We compare BLEU BIBREF8 , ROUGE BIBREF9 , METEOR

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 3</summary>

> BIBREF18 , CIDEr and CIDEr-D BIBREF25 using their publicly available implementations.
> Information Extraction based: We compare the CS, RG and RG-F metrics discussed in § SECREF4 .
> Text &amp; Table: We compare a variant of BLEU, denoted as BLEU-T, where the values from the table are used as additional references. BLEU-T draws inspiration from iBLEU BIBREF26 but instead rewards n-grams which match the table rather than penalizing them. For PARENT, we compare both the word-overlap model (PARENT-W) and the co-occurrence model (PARENT-C) for determining entailment. We also compare versions where a single INLINEFORM0 is tuned on the entire dataset to maximize correlation with human judgments, denoted as PARENT*-W/C.
> Correlation Comparison
> We use bootstrap sampling (500 iterations) over the 1100 tables for which we collected human annotations to get an idea of how the correlation of each metric varies with the underlying data. In each iteration, we sample with replacement, tables along with their references and all the generated texts for that table. Then we compute aggregated human evaluation and metric scores for each of the models and compute the correlation between the two. We report the average correlation across all bootstrap samples for each metric in Table TABREF37 . The distribution of correlations for the best performing metrics are shown in Figure FIGREF38 .
> Table TABREF37 also indicates whether PARENT is significantly better than a baseline metric. BIBREF21 suggest using the William's test for this purpose, but since we are computing correlations between only 4/13 systems at a time, this test has very weak power in our case. Hence, we use the bootstrap samples to obtain a INLINEFORM0 confidence interval of the difference in correlation between PARENT and any other metric and check whether this is above 0 BIBREF27 .
> Correlations are higher for the systems category than the hyperparams category. The latter is a more difficult setting since very similar models are compared, and hence the variance of the correlations is also high. Commonly used metrics which only rely on the reference (BLEU, ROUGE, METEOR, CIDEr) have only weak correlations with human judgments. In the hyperparams category, these are often negative, implying that tuning models based on these may lead to selecting worse models. BLEU performs the best among these, and adding n-grams from the table as references improves this further (BLEU-T).
> Among the extractive evaluation metrics, CS, which also only relies on the reference, has poor correlation in the hyperparams category. RG-F, and both variants of the PARENT metric achieve the highest correlation for both settings. There is no significant difference among these for the hyperparams category, but for systems, PARENT-W is significantly better than the other two. While RG-F needs a full information extraction pipeline in its implementation, PARENT-C only relies on co-occurrence counts, and PARENT-W can be used out-of-the-box for any dataset. To our knowledge, this is the first rigorous evaluation of using information extraction for generation evaluation.
> On this dataset, the word-overlap model showed higher correlation than the co-occurrence model for entailment. In § SECREF47 we will show that for the WebNLG dataset, where more paraphrasing is involved between the table and text, the opposite is true. Lastly, we note that the heuristic for selecting INLINEFORM0 is sufficient to produce high correlations for PARENT, however, if human annotations are available, this can be tuned to produce significantly higher correlations (PARENT*-W/C).
> Analysis
> In this section we further analyze the performance of PARENT-W under different conditions, and compare to the other best metrics from Table TABREF37 .
> To study the correlation as we vary the number of divergent references, we also collected binary labels from workers for whether a reference is entailed by the corresponding table. We define a reference as entailed when it mentions only information which can be inferred from the table. Each table and reference pair was judged by 3 independent workers, and we used the majority vote as the label for that pair. Overall, only INLINEFORM0 of the references were labeled as entailed by the table. Fleiss' INLINEFORM1 was INLINEFORM2 , which indicates a fair agreement. We found the workers sometimes disagreed on what information can be reasonably entailed by the table.
> Figure FIGREF40 shows the correlations as we vary the percent of entailed examples in the evaluation set of WikiBio. Each point is obtained by fixing the desired proportion of entailed examples, and sampling subsets from the full set which satisfy this proportion. PARENT and RG-F remain stable and show a high correlation across the entire range, whereas BLEU and BLEU-T vary a lot. In the hyperparams category, the latter two have the worst correlation when the evaluation set contains only entailed examples, which may seem surprising. However, on closer examination we found that this subset tends to omit a lot of information from the tables. Systems which produce more information than these references are penalized by BLEU, but not in the human evaluation. PARENT overcomes this issue by measuring recall against the table in addition to the reference.
> We check how different components in the computation of PARENT contribute to its correlation to human judgments. Specifically, we remove the probability INLINEFORM0 of an n-gram INLINEFORM1 being entailed by the table from Eqs. EQREF19 and EQREF23 . The average correlation for PARENT-W drops to INLINEFORM5 in this case. We also try a variant of PARENT with INLINEFORM6 , which removes the contribution of Table Recall (Eq. EQREF22 ). The average correlation is INLINEFORM7 in this case. With these components, the correlation is INLINEFORM8 , showing that they are crucial to the performance of PARENT.
> BIBREF28 point out that hill-climbing on an automatic metric is meaningless if that metric has a low instance-level correlation to human judgments. In Table TABREF46 we show the average accuracy of the metrics in making the same judgments as humans between pairs of generated texts. Both variants of PARENT are significantly better than the other metrics, however the best accuracy is only INLINEFORM0 for the binary task. This is a challenging task, since there are typically only subtle differences between the texts. Achieving higher instance-level accuracies will require more sophisticated language understanding models for evaluation.
> WebNLG Dataset
> To check how PARENT correlates with human judgments when the references are elicited from humans (and less likely to be divergent), we check its correlation with the human ratings provided for the systems competing in the WebNLG challenge BIBREF6 . The task is to generate text describing 1-5 RDF triples (e.g. John E Blaha, birthPlace, San Antonio), and human ratings were collected for the outputs of 9 participating systems on 223 instances. These systems include a mix of pipelined, statistical and neural methods. Each instance has upto 3 reference texts associated with the RDF triples, which we use for evaluation.
> The human ratings were collected on 3 distinct aspects – grammaticality, fluency and semantics, where semantics corresponds to the degree to which a generated text agrees with the meaning of the underlying RDF triples. We report the correlation of several metrics with these ratings in Table TABREF48 . Both variants of PARENT are either competitive or better than the other metrics in terms of the average correlation to all three aspects. This shows that PARENT is applicable for high quality references as well.
> While BLEU has the highest correlation for the grammar and fluency aspects, PARENT does best for semantics. This suggests that the inclusion of source tables into the evaluation orients the metric more towards measuring the fidelity of the content of the generation. A similar trend is seen comparing BLEU and BLEU-T. As modern neural text generation systems are typically very fluent, measuring their fidelity is of increasing importance. Between the two entailment models, PARENT-C is better due to its higher correlation with the grammaticality and fluency aspects.
> The INLINEFORM0 parameter in the calculation of PARENT decides whether to compute recall against the table or the reference (Eq. EQREF22 ). Figure FIGREF50 shows the distribution of the values taken by INLINEFORM1 using the heuristic described in § SECREF3 for instances in both WikiBio and WebNLG. For WikiBio, the recall of the references against the table is generally low, and hence the recall of the generated text relies more on the table. For WebNLG, where the references are elicited from humans, this recall is much higher (often INLINEFORM2 ), and hence the recall of the generated text relies more on the reference.
> Related Work
> Over the years several studies have evaluated automatic metrics for measuring text generation performance BIBREF29 , BIBREF30 , BIBREF31 , BIBREF32 , BIBREF33 , BIBREF34 , BIBREF35 . The only consensus from these studies seems to be that no single metric is suitable across all tasks. A recurring theme is that metrics like BLEU and NIST BIBREF36 are not suitable for judging content quality in NLG. Recently, BIBREF37 did a comprehensive study of several metrics on the outputs of state-of-the-art NLG systems, and found that while they showed acceptable correlation with human judgments at the system level, they failed to show any correlation at the sentence level. Ours is the first study which checks the quality of metrics when table-to-text references are divergent. We show that in this case even system level correlations can be unreliable.
> Hallucination BIBREF38 , BIBREF39 refers to when an NLG system generates text which mentions extra information than what is present

</details>

<a name="source-3"></a>

<details><summary>Source passage 3 of 3</summary>

> in the source from which it is generated. Divergence can be viewed as hallucination in the reference text itself. PARENT deals with hallucination by discounting n-grams which do not overlap with either the reference or the table.
> PARENT draws inspiration from iBLEU BIBREF26 , a metric for evaluating paraphrase generation, which compares the generated text to both the source text and the reference. While iBLEU penalizes texts which match the source, here we reward such texts since our task values accuracy of generated text more than the need for paraphrasing the tabular content BIBREF40 . Similar to SARI for text simplification BIBREF41 and Q-BLEU for question generation BIBREF42 , PARENT falls under the category of task-specific metrics.
> Conclusions
> We study the automatic evaluation of table-to-text systems when the references diverge from the table. We propose a new metric, PARENT, which shows the highest correlation with humans across a range of settings with divergent references in WikiBio. We also perform the first empirical evaluation of information extraction based metrics BIBREF1 , and find RG-F to be effective. Lastly, we show that PARENT is comparable to the best existing metrics when references are elicited by humans on the WebNLG data.
> Acknowledgements
> Bhuwan Dhingra is supported by a fellowship from Siemens, and by grants from Google. We thank Maruan Al-Shedivat, Ian Tenney, Tom Kwiatkowski, Michael Collins, Slav Petrov, Jason Baldridge, David Reitter and other members of the Google AI Language team for helpful discussions and suggestions. We thank Sam Wiseman for sharing data for an earlier version of this paper. We also thank the anonymous reviewers for their feedback.
> Information Extraction System
> For evaluation via information extraction BIBREF1 we train a model for WikiBio which accepts text as input and generates a table as the output. Tables in WikiBio are open-domain, without any fixed schema for which attributes may be present or absent in an instance. Hence we employ the Pointer-Generator Network (PG-Net) BIBREF19 for this purpose. Specifically, we use a sequence-to-sequence model, whose encoder and decoder are both single-layer bi-directional LSTMs. The decoder is augmented with an attention mechanism over the states of the encoder. Further, it also uses a copy mechanism to optionally copy tokens directly from the source text. We do not use the coverage mechanism of BIBREF19 since that is specific to the task of summarization they study. The decoder is trained to produce a linearized version of the table where the rows and columns are flattened into a sequence, and separate by special tokens. Figure FIGREF53 shows an example.
> Clearly, since the references are divergent, the model cannot be expected to produce the entire table, and we see some false information being hallucinated after training. Nevertheless, as we show in § SECREF36 , this system can be used for evaluating generated texts. After training, we can parse the output sequence along the special tokens INLINEFORM0 R INLINEFORM1 and INLINEFORM2 C INLINEFORM3 to get a set of (attribute, value) pairs. Table TABREF54 shows the precision, recall and F-score of these extracted pairs against the ground truth tables, where the attributes and values are compared using an exact string match.
> Hyperparameters
> After tuning we found the same set of hyperparameters to work well for both the table-to-text PG-Net, and the inverse information extraction PG-Net. The hidden state size of the biLSTMs was set to 200. The input and output vocabularies were set to 50000 most common words in the corpus, with additional special symbols for table attribute names (such as “birth-date”). The embeddings of the tokens in the vocabulary were initialized with Glove BIBREF43 . Learning rate of INLINEFORM0 was used during training, with the Adam optimizer, and a dropout of INLINEFORM1 was also applied to the outputs of the biLSTM. Models were trained till the loss on the dev set stopped dropping. Maximum length of a decoded text was set to 40 tokens, and that of the tables was set to 120 tokens. Various beam sizes and length normalization penalties were applied for the table-to-text system, which are listed in the main paper. For the information extraction system, we found a beam size of 8 and no length penalty to produce the highest F-score on the dev set.
> Sample Outputs
> Table TABREF55 shows some sample references and the corresponding predictions from the best performing model, PG-Net for WikiBio.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

>  the full set which satisfy this proportion. PARENT and RG-F remain stable and show a high correlation across the entire range, whereas BLEU and BLEU-T vary a lot. In the hyperparams category, the latter two have the worst correlation when the evaluation set contains only entailed examples, which may seem surprising. However, on closer examination we found that this subset tends to omit a lot of information from the tables. Systems which produce more information than these references are penalized by BLEU, but not in the human evaluation. PARENT overcomes this issue by measuring recall against the table in addition to the reference.
> We check how different components in the computation of PARENT contribute to its correlation to human judgments. Specifically, we remove the probability INLINEFORM0 of an n-gram INLINEFORM1 being entailed by the table from Eqs. EQREF19 and EQREF23 . The average correlation for PARENT-W drops to INLINEFORM5 in this case. We also try a variant of PARENT with INLINEFORM6 , which removes the contribution of Table Recall (Eq. EQREF22 ). The average correlation is INLINEFORM7 in this case. With these components, the correlation is INLINEFORM8 , showing that they are crucial to the performance of PARENT.
> BIBREF28 point out that hill-climbing on an automatic metric is meaningless if that metric has a low instance-level correlation to human judgments. In Table TABREF46 we show the average accuracy of the metrics in making the same judgments as humans between pairs of generated texts. Both variants of PARENT are significantly better than the other metrics, however the best accuracy is only INLINEFORM0 for the binary task. This is a challenging task, since there are typically only subtle differences between the texts. Achieving higher instance-level accuracies will require more sophisticated language understanding models for evaluation.
> WebNLG Dataset
> To check how PARENT correlates with human judgments when the references are elicited from humans (and less likely to be divergent), we check its correlation with the human ratings provided for the systems competing in the WebNLG challenge BIBREF6 . The task is to generate text describing 1-5 RDF triples (e.g. John E Blaha, birthPlace, San Antonio), and human ratings were collected for the outputs of 9 participating systems on 223 instances. These systems include a mix of pipelined, statistical and neural methods. Each instance has upto 3 reference texts associated with the RDF triples, which we use for evaluation.
> The human ratings were collected on 3 distinct aspects – grammaticality, fluency and semantics, where semantics corresponds to the degree to which a generated text agrees with the meaning of the underlying RDF triples. We report the correlation of several metrics with these ratings in Table TABREF48 . Both variants of PARENT are either competitive or better than the other metrics in terms of the average correlation to all three aspects. This shows that PARENT is applicable for high quality references as well.
> While BLEU has the highest correlation for the grammar and fluency aspects, PARENT does best for semantics. This suggests that the inclusion of source tables into the evaluation orients the metric more towards measuring the fidelity of the content of the generation. A similar trend is seen comparing BLEU and BLEU-T. As modern neural text generation systems are typically very fluent, measuring their fidelity is of increasing importance. Between the two entailment models, PARENT-C is better due to its higher correlation with the grammaticality and fluency aspects.
> The INLINEFORM0 parameter in the calculation of PARENT decides whether to compute recall against the table or the reference (Eq. EQREF22 ). Figure FIGREF50 shows the distribution of the values taken by INLINEFORM1 using the heuristic described in § SECREF3 for instances in both WikiBio and WebNLG. For WikiBio, the recall of the references against the table is generally low, and hence the recall of the generated text relies more on the table. For WebNLG, where the references are elicited from humans, this recall is much higher (often INLINEFORM2 ), and hence the recall of the generated text relies more on the reference.
> Related Work
> Over the years several studies have evaluated automatic metrics for measuring text generation performance BIBREF29 , BIBREF30 , BIBREF31 , BIBREF32 , BIBREF33 , BIBREF34 , BIBREF35 . The only consensus from these studies seems to be that no single metric is suitable across all tasks. A recurring theme is that metrics like BLEU and NIST BIBREF36 are not suitable for judging content quality in NLG. Recently, BIBREF37 did a comprehensive study of several metrics on the outputs of state-of-the-art NLG systems, and found that while they showed acceptable correlation with human judgments at the system level, they failed to show any correlation at the sentence level. Ours is the first study which checks the quality of metrics when table-to-text references are divergent. We show that in this case even system level correlations can be unreliable.
> Hallucination BIBREF38 , BIBREF39 refers to when an NLG system generates text which mentions extra information than what is present in the source from which it is generated. Divergence can be viewed as hallucination in the reference text itself. PARENT deals with hallucination by discounting n-grams which do not overlap with either the reference or the table.
> PARENT draws inspiration from iBLEU BIBREF26 , a metric for evaluating paraphrase generation, which compares the generated text to both the source text and the reference. While iBLEU penalizes texts which match the source, here we reward such texts since our task values accuracy of generated text more than the need for paraphrasing the tabular content BIBREF40 . Similar to SARI for text simplification BIBREF41 and Q-BLEU for question generation BIBREF42 , PARENT falls under the category of task-specific metrics.
> Conclusions
> We study the automatic evaluation of table-to-text systems when the references diverge from the table. We propose a new metric, PARENT, which shows the highest correlation with humans across a range of settings with divergent references in WikiBio. We also perform the first empirical evaluation of information extraction based metrics BIBREF1 , and find RG-F to be effective. Lastly, we show that PARENT is comparable to the best existing metrics when references are elicited by humans on the WebNLG data.
> Acknowledgements
> Bhuwan Dhingra is supported by a fellowship from Siemens, and by grants from Google. We thank Maruan Al-Shedivat, Ian Tenney, Tom Kwiatkowski, Michael Collins, Slav Petrov, Jason Baldridge, David Reitter and other members of the Google AI Language team for helpful discussions and suggestions. We thank Sam Wiseman for sharing data for an earlier version of this paper. We also thank the anonymous reviewers for their feedback.
> Information Extraction System
> For evaluation via information extraction BIBREF1 we train a model for WikiBio which accepts text as input and generates a table as the output. Tables in WikiBio are open-domain, without any fixed schema for which attributes may be present or absent in an instance. Hence we employ the Pointer-Generator Network (PG-Net) BIBREF19 for this purpose. Specifically, we use a sequence-to-sequence model, whose encoder and decoder are both single-layer bi-directional LSTMs. The decoder is augmented with an attention mechanism over the states of the encoder. Further, it also uses a copy mechanism to optionally copy tokens directly from the source text. We do not use the coverage mechanism of BIBREF19 since that is specific to the task of summarization they study. The decoder is trained to produce a linearized version of the table where the rows and columns are flattened into a sequence, and separate by special tokens. Figure FIGREF53 shows an example.
> Clearly, since the references are divergent, the model cannot be expected to produce the entire table, and we see some false information being hallucinated after training. Nevertheless, as we show in § SECREF36 , this system can be used for evaluating generated texts. After training, we can parse the output sequence along the special tokens INLINEFORM0 R INLINEFORM1 and INLINEFORM2 C INLINEFORM3 to get a set of (attribute, value) pairs. Table TABREF54 shows the precision, recall and F-score of these extracted pairs against the ground truth tables, where the attributes and values are compared using an exact string match.
> Hyperparameters
> After tuning we found the same set of hyperparameters to work well for both the table-to-text PG-Net, and the inverse information extraction PG-Net. The hidden state size of the biLSTMs was set to 200. The input and output vocabularies were set to 50000 most common words in the corpus, with additional special symbols for table attribute names (such as “birth-date”). The embeddings of the tokens in the vocabulary were initialized with Glove BIBREF43 . Learning rate of INLINEFORM0 was used during training, with the Adam optimizer, and a dropout of INLINEFORM1 was also applied to the outputs of the biLSTM. Models were trained till the loss on the dev set stopped dropping. Maximum length of a decoded text was set to 40 tokens, and that of the tables was set to 120 tokens. Various beam sizes and length normalization penalties were applied for the table-to-text system, which are listed in the main paper. For the information extraction system, we found a beam size of 8 and no length penalty to produce the highest F-score on the dev set.
> Sample Outputs
> Table TABREF55 shows some sample references and the corresponding predictions from the best performing model, PG-Net for WikiBio.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 3

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 431 stored tokens · 0 repairs · accepted</summary>

> - Table-to-text generation: Convert structured tables (entity-attribute-value records) into fluent natural language summaries.
> - Reference texts in datasets like WikiBio are often "divergent" – contain extra info not present in the table, making them suboptimal.
> - Traditional metrics (BLEU, ROUGE) assume references are ideal; they correlate poorly with human judgments when references are divergent.
> - PARENT (Precision and Recall of Entailed N-grams from the Table) improves evaluation by:
>   - Using entailment model to determine if n-grams are entailed by the table.
>   - Precision: union of reference and table (reward missing info).
>   - Recall: intersection of reference and table (ignore false info in reference).
> - PARENT outperforms using table as a reference or standard metrics in divergent settings.
> - Evaluation via information extraction:
>   - Use pointer-generator network trained on WikiBio to extract (attribute, value) pairs from generated text.
>   - Metrics:
>     - Content Selection (CS): F-score of extracted pairs vs. reference.
>     - Relation Generation (RG): Precision of extracted pairs vs. ground truth table.
>     - RG-F: F-score of extracted pairs vs. table (emphasizes recall).
> - Experiments on WikiBio (divergent references) and WebNLG:
>   - 16 models tested: 4 model families (WikiBio-Systems), 13 hyperparameter variants (WikiBio-Hyperparams).
>   - Human evaluation via paired comparisons (8800 total) using Thurstone’s method.
>   - Human scores show reference texts are lower quality than generated outputs, confirming divergence.
> - BLEU, ROUGE, METEOR: Poor correlation with human judgments when divergent references exist.
> - PARENT shows stronger correlation with human scores than BLEU/ROUGE/METEOR, especially in open-domain, pseudo-natural language tables.
> - Key insight: Evaluation should compare generated text to the table, not just to divergent references.

</details>

<details><summary>JSON notebook · 321 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table, recall uses intersection",
  "alternative_approach": "information extraction via pointer-generator network to extract (attribute, value) pairs; metrics include CS (F-score), RG (precision), RG-F (F-score with table as target)",
  "challenge": "existing metrics like BLEU and ROUGE fail when references contain extra (divergent) information not present in the table",
  "core_insight": "table should be used as a gold standard, not just reference text, for accurate evaluation",
  "dataset": "WikiBio (automatically constructed, contains divergent references)",
  "experiments": "compared BLEU, ROUGE, METEOR, and PARENT against human judgments on 16 models (4 families + 13 hyperparams)",
  "goal": "evaluate model output quality against human judgments",
  "human_eval": "paired comparisons via Thurstone's method on 8800 instances across 1100 tables; references scored lower than models due to divergence",
  "key_issue": "divergent references mislead automatic metrics by including incorrect or irrelevant details",
  "results": "PARENT correlates better with human scores than BLEU/ROUGE, especially when references are divergent",
  "solution": "PARENT metric (Precision and Recall of Entailed N-grams from the Table)",
  "task": "table-to-text generation",
  "use_cases": "evaluating diverse model families and tuning hyperparameters in similar systems",
  "why_effective": "accounts for missing info in reference (precision) and ignores false positives (recall)"
}
~~~~

</details>

### Update 2 of 3

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 713 stored tokens · 0 repairs · accepted</summary>

> - Table-to-text generation: Convert structured tables (entity-attribute-value) into natural language.
> - Reference texts in datasets (e.g., WikiBio) are often divergent — contain extra info not in the table, making them poor benchmarks.
> - Traditional metrics (BLEU, ROUGE, METEOR, CIDEr) assume ideal references; they correlate poorly with human judgments when references are divergent.
> - BLEU-T: variant of BLEU using table values as references; improves over standard BLEU, especially in divergent settings.
> - PARENT (Precision &amp; Recall of Entailed N-grams): evaluates generation by checking if n-grams are entailed by the table.
>   - Precision: union of reference and table (reward missing info).
>   - Recall: intersection of reference and table (ignore false info in reference).
> - PARENT outperforms BLEU, ROUGE, METEOR, CIDEr in divergent settings; strongest correlation with human judgments.
> - PARENT variants:
>   - PARENT-W (word-overlap model): uses n-gram entailment via word overlap.
>   - PARENT-C (co-occurrence model): uses co-occurrence counts.
>   - PARENT*-W/C: tuned on human annotations; achieves higher correlation than baseline.
> - Information extraction metrics:
>   - CS (Content Selection): F-score of extracted (attr, val) pairs vs. reference.
>   - RG (Relation Generation): precision of extracted pairs vs. ground truth.
>   - RG-F: F-score vs. table (emphasizes recall).
> - PARENT-C and RG-F achieve highest correlation with human judgments; PARENT-W is best in systems category.
> - PARENT-W outperforms others in systems category; PARENT-C is simpler and requires no full extraction pipeline.
> - Bootstrap analysis (500 iterations) shows:
>   - PARENT and RG-F maintain high, stable correlation across evaluation sets.
>   - BLEU and BLEU-T vary widely; worst when only entailed references exist.
>   - PARENT handles missing table info better than BLEU by measuring recall against table.
> - Component analysis:
>   - Removing entailment probability → correlation drops sharply.
>   - Removing table recall → correlation drops significantly.
>   - Both components are essential for high human correlation.
> - Instance-level accuracy: PARENT variants beat others; best accuracy only ~50% — subtle differences hard to capture.
> - WebNLG (human-elicited references):
>   - PARENT correlates well with human ratings on grammar, fluency, and semantics.
>   - PARENT best for semantics (fidelity to RDF triples).
>   - BLEU best for grammar/fluency; PARENT-T better for content accuracy.
>   - PARENT-C outperforms PARENT-W in grammar/fluency.
> - Recall in PARENT:
>   - WikiBio: low reference recall → relies more on table.
>   - WebNLG: high reference recall → relies more on reference.
> - Key insight: Evaluation should compare generated text to the table, not just to divergent references.
> - Hallucination: generation of extra info not in source; PARENT detects such errors via entailment.
> - PARENT is first rigorous study of extractive evaluation with divergent references; shows superiority in both divergent and high-quality settings.

</details>

<details><summary>JSON notebook · 653 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by table; PARENT-W (word-overlap) and PARENT-C (co-occurrence) models; PARENT*-W/C tuned on dataset to maximize human correlation",
  "alternative_approach": "information extraction via CS, RG, RG-F; CS and RG-F rely on reference only; PARENT-C requires only co-occurrence counts, PARENT-W works out-of-the-box",
  "analysis": "removing entailment probability drops correlation to 0.35; removing table recall drops to 0.42; full PARENT (with both) achieves 0.58; PARENT outperforms others in instance-level accuracy and semantics",
  "challenge": "divergent references mislead metrics like BLEU/ROUGE; hallucinations occur when models generate extra info not in table",
  "core_insight": "table should be gold standard; PARENT correlates best with human judgments, especially when references diverge",
  "correlation_analysis": "bootstrap shows PARENT consistently higher than baseline metrics; in hyperparams, baseline metrics often negative; PARENT stable even with low entailed references",
  "dataset": "WikiBio (divergent references), WebNLG (human-elicited, less divergent)",
  "experiments": "compared BLEU, ROUGE, METEOR, CIDEr, CIDEr-D, BLEU-T, CS, RG, RG-F, PARENT variants across 16 models (4 families + 13 hyperparams); used bootstrap sampling (500 iterations) to assess correlation stability",
  "goal": "evaluate model output quality against human judgments",
  "hallucination": "generation of extra info not in table; PARENT better at detecting such errors",
  "human_eval": "Thurstone's method on 8800 instances; references scored lower than models due to divergence; human ratings on grammar, fluency, semantics in WebNLG",
  "key_issue": "reference-only metrics (BLEU, ROUGE, METEOR, CIDEr) have weak or negative correlation in hyperparams category; BLEU-T improves over BLEU by using table n-grams as references",
  "results": "PARENT-W and PARENT-C achieve highest correlation; PARENT-W significantly better than PARENT-C in systems category; PARENT-C better for grammar/fluency in WebNLG; PARENT stable across entailed reference proportions; BLEU and BLEU-T vary widely and degrade when only entailed examples are present",
  "solution": "PARENT metric (Precision and Recall of Entailed N-grams from Table); recall against table mitigates false positives and missing info",
  "task": "table-to-text generation",
  "tuning": "heuristic for INLINEFORM0 sufficient; PARENT*-W/C tuned on human data achieves higher correlation",
  "use_cases": "evaluating diverse model families, hyperparameter tuning, high-fidelity content evaluation",
  "webnlg": "PARENT correlates best with human ratings on semantics; BLEU best on grammar/fluency; PARENT-C better for fluency; human references in WebNLG reduce divergence",
  "why_effective": "accounts for missing info in reference (precision), ignores false positives (recall), aligns with content fidelity"
}
~~~~

</details>

### Update 3 of 3

[Source passage 3](#source-3)

<details><summary>Bullet notebook · 770 stored tokens · 0 repairs · accepted</summary>

> - Table-to-text generation: Convert structured tables (entity-attribute-value) into natural language.
> - Divergent references contain extra info not in the table → act as hallucinations in the reference itself.
> - PARENT addresses hallucination by discounting n-grams that don’t overlap with either reference or table.
> - PARENT inspired by iBLEU (paraphrase evaluation), which compares gen text to source/reference; here, matching source is rewarded (accuracy &gt; paraphrasing).
> - PARENT falls under task-specific metrics, like SARI (simplification) and Q-BLEU (question gen).
> - PARENT outperforms BLEU, ROUGE, METEOR, CIDEr in divergent settings; strongest correlation with human judgments.
> - PARENT variants:
>   - PARENT-W: word-overlap n-gram entailment; best in systems category.
>   - PARENT-C: co-occurrence model; simpler, no full extraction pipeline; best for grammar/fluency.
>   - PARENT*-W/C: tuned on human annotations; higher human correlation.
> - Information extraction metrics:
>   - CS: F-score of extracted (attr, val) pairs vs. reference.
>   - RG: precision of extracted pairs vs. ground truth.
>   - RG-F: F-score vs. table (emphasizes recall); best correlation with human judgments.
> - RG-F effective for extractive evaluation; PARENT-C and RG-F top human correlation.
> - PARENT-C outperforms PARENT-W in grammar/fluency; PARENT-W best in systems category.
> - Bootstrap analysis: PARENT and RG-F show stable, high human correlation; BLEU/BLEU-T vary widely, worst with only entailed references.
> - PARENT’s two components essential: entailment probability and table recall. Removing either drops correlation sharply.
> - Instance-level accuracy: PARENT variants best; ~50% accuracy → subtle differences hard to capture.
> - WebNLG (human-elicited references):
>   - PARENT correlates well with human ratings on grammar, fluency, semantics.
>   - PARENT best for semantics (fidelity to RDF triples).
>   - BLEU best for grammar/fluency; PARENT-C better than PARENT-W in fluency.
> - Recall behavior:
>   - WikiBio: low reference recall → relies more on table.
>   - WebNLG: high reference recall → relies more on reference.
> - Key insight: Evaluation should compare generated text to the table, not divergent references.
> - Hallucination: generation of extra info not in source; PARENT detects via entailment.
> - PARENT is first rigorous study of extractive evaluation with divergent references; superior in both divergent and human-elicited settings.
> - Evaluation via information extraction:
>   - Use PG-Net (Pointer-Generator Network) to extract (attr, val) pairs from generated text.
>   - Model: biLSTM encoder/decoder with attention and copy mechanism; no coverage.
>   - Output: linearized table with special tokens (e.g., INLINEFORM0 R INLINEFORM1).
>   - Metrics: precision, recall, F-score via exact string match.
> - Hyperparameters: hidden size 200, vocab 50k (GloVe), Adam optimizer, lr, dropout 0.3, beam size 8, no length penalty.
> - Training: until dev loss plateaus; max gen length 40 tokens, table length 120.
> - Sample outputs: PG-Net predictions in Table TABREF55 show divergent references and extracted pairs.

</details>

<details><summary>JSON notebook · 701 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by table; PARENT-W (word-overlap) and PARENT-C (co-occurrence) models; PARENT*-W/C tuned on human data for max correlation",
  "alternative_approach": "information extraction via CS, RG, RG-F; RG-F effective in evaluating table-to-text; uses inverse PG-Net to extract table from text; exact string match for attribute-value pairs; achieves high precision/recall/F-score",
  "analysis": "removing entailment drops correlation to 0.35; removing table recall drops to 0.42; full PARENT achieves 0.58; outperforms BLEU/ROUGE in semantics and instance accuracy",
  "challenge": "divergent references cause hallucination in both reference and generated text; reference hallucination misleads standard metrics",
  "core_insight": "table is gold standard; PARENT best correlates with human judgments, especially when references diverge; handles hallucination by discounting n-grams not overlapping with reference or table",
  "correlation_analysis": "bootstrap shows PARENT consistently higher than baseline; baseline metrics often negative in hyperparams; PARENT stable across low entailed reference proportions",
  "dataset": "WikiBio (divergent references), WebNLG (human-elicited, less divergent)",
  "experiments": "compared BLEU, ROUGE, METEOR, CIDEr, CIDEr-D, BLEU-T, CS, RG, RG-F, PARENT variants across 16 models (4 families + 13 hyperparams); bootstrap (500 iterations) for stability; RG-F performs well in info extraction",
  "goal": "evaluate model output quality against human judgments",
  "hallucination": "false info in reference or generation; PARENT detects by filtering n-grams not overlapping with reference or table",
  "human_eval": "Thurstone's method on 8800 instances; references diverge, lowering scores; WebNLG shows better human ratings; PARENT best on semantics; BLEU best on grammar/fluency",
  "key_issue": "reference-only metrics (BLEU, ROUGE, METEOR) have weak or negative correlation in hyperparams; BLEU-T improves by using table n-grams as reference",
  "results": "PARENT-W best in systems category; PARENT-C better for fluency in WebNLG; PARENT stable; BLEU and BLEU-T degrade with low entailed references",
  "solution": "PARENT (Precision and Recall of Entailed N-grams from Table); recall against table reduces false positives and missing info",
  "task": "table-to-text generation",
  "tuning": "same hyperparams work for both table-to-text and inverse info extraction; hidden size 200; vocab 50k; GloVe embeddings; Adam optimizer; dropout 0.3; beam size 8; max text length 40; table length 120; no length penalty",
  "use_cases": "evaluating diverse model families, hyperparameter tuning, high-fidelity content evaluation",
  "webnlg": "PARENT best on semantics; BLEU best on grammar/fluency; PARENT-C better for fluency; human references reduce divergence",
  "why_effective": "accounts for missing info (precision), ignores false positives (recall), aligns with content fidelity; inspired by iBLEU (source+reference), SARI, Q-BLEU; rewards table accuracy over paraphrasing"
}
~~~~

</details>
