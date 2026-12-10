# QASPER paper 1906.01081

Public block 4 · 3 source chunks · [Exact data and annotations](ae5c8ada4d5c1a.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/ae5c8ada4d5c1a.md)

## Questions

<a name="q-7e339da53449dbd58a1e815d55e440e712af6a1950f342b7"></a>

### Ngrams of which length are aligned using PARENT?

Question ID `7e339da53449dbd58a1e815d55e440e712af6a1950f342b7`

<details><summary>References and reader answers</summary>

**Accepted references**

- Unanswerable
- Answer with content missing: (Parent subsections) combine precisions for n-gram orders 1-4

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
| Full paper, stock reader | N-grams of order INLINEFORM7 are aligned using PARENT. | 10.00 |
| stock recent text | Unanswerable | 100.00 |
| stock no context | unanswerable | 100.00 |
| stock bullet notebook | Unanswerable | 100.00 |
| stock json | Unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · abstention

This annotation has no cited passages.

**Annotation 2** · text

> We show that existing automatic metrics, including BLEU, correlate poorly with human judgments when the evaluation sets contain divergent references (§ SECREF36 ). For many table-to-text generation tasks, the tables themselves are in a pseudo-natural language format (e.g., WikiBio, WebNLG BIBREF6 , and E2E-NLG BIBREF10 ). In such cases we propose to compare the generated text to the underlying table as well to improve evaluation. We develop a new metric, PARENT (Precision And Recall of Entailed N-grams from the Table) (§ SECREF3 ). When computing precision, PARENT effectively uses a union of the reference and the table, to reward correct information missing from the reference. When computing recall, it uses an intersection of the reference and the table, to ignore extra incorrect information in the reference. The union and intersection are computed with the help of an entailment model to decide if a text n-gram is entailed by the table. We show that this method is more effective than using the table as an additional reference. Our main contributions are:

> PARENT evaluates each instance INLINEFORM0 separately, by computing the precision and recall of INLINEFORM1 against both INLINEFORM2 and INLINEFORM3 .

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 382 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from tables—known as table-to-text generation—has gained traction with the rise of sequence-to-sequence models. While human judgments remain the gold standard for evaluating generated text, they are costly and impractical for frequent updates. As a result, automatic metrics like BLEU and ROUGE are widely used, assuming reference texts are ideal. However, in datasets like WikiBio, references often contain extraneous information not present in the table, making them divergent and misleading. This divergence leads to poor correlation between automatic metrics and human judgments.
>
> To address this, we propose PARENT (Precision And Recall of Entailed N-grams from the Table), a new evaluation metric that compares generated text to both the reference and the underlying table. PARENT uses an entailment model to determine if n-grams are entailed by the table, computing precision via a union of reference and table, and recall via their intersection. This approach rewards correct information missing from references and ignores false additions. Unlike using the table as a reference, PARENT better aligns with human evaluations.
>
> We also evaluate content selection and relation generation metrics using an information extraction system based on a pointer-generator network trained on WikiBio. This system extracts (attribute, value) pairs from generated text and compares them to ground truth tables. Metrics include F-score for content selection, precision for relation generation, and an F-score variant emphasizing table recall.
>
> Experiments on WikiBio and WebNLG show that BLEU and ROUGE correlate poorly with human judgments when divergent references are present. In contrast, PARENT and the information extraction-based metrics show stronger alignment. Human evaluations, collected via paired comparisons using Thurstone’s method, reveal that reference texts often contain irrelevant details, scoring lower than high-quality models like PG-Net. The results highlight the need for evaluation methods that account for table structure and avoid reliance on flawed references.

</details>

<details><summary>512 tokens · JSON · 318 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "challenge": "reference texts in datasets are often divergent (contain extra info not in tables)",
  "dataset": "WikiBio (automatically constructed, divergent references); also tested on WebNLG",
  "evaluation_method": "compare generated text to table via information extraction using pointer-generator network trained on WikiBio",
  "goal": "evaluate model output quality against human judgments",
  "human_evaluation": "paired comparisons via crowd-sourcing (8800 comparisons, 500 workers), aggregated using Thurstone's method",
  "key_findings": "PARENT outperforms BLEU/ROUGE in correlation with human judgments; divergent references reduce automatic metric reliability; table-based evaluation improves accuracy",
  "metrics": {
    "BLEU": "correlates poorly with human judgments when references are divergent",
    "METEOR": "not detailed",
    "PARENT": "new metric using entailment model to compute precision and recall of n-grams; uses union (for precision) and intersection (for recall) of reference and table; better than using table as additional reference",
    "ROUGE": "correlates poorly with human judgments when references are divergent"
  },
  "metrics_defined": {
    "CS": "F-score of extracted (attribute, value) pairs from generated text vs reference",
    "RG": "precision of extracted pairs from generated text vs ground truth table",
    "RG-F": "F-score of extracted pairs vs ground truth table (emphasizes table recall)"
  },
  "models": {
    "WikiBio-Hyperparams": "13 hyperparameter variants of PG-Net, similar quality, small performance differences",
    "WikiBio-Systems": "one model per family, diverse output quality"
  },
  "task": "table-to-text generation"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 495 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured tables has become a key task in natural language processing, especially with the rise of sequence-to-sequence models. These models encode table data—represented as sets of records (entity, attribute, value) or (attribute, value) pairs—and generate fluent, grammatical text summaries. However, traditional evaluation methods rely heavily on reference texts, which are often not ideal due to automatic, heuristic data collection. In datasets like WikiBio, references may include extraneous information not present in the table, making them divergent from the actual data. This divergence undermines the reliability of standard metrics like BLEU and ROUGE, which assume references are gold-standard and perfectly aligned with the table.
>
> To address this, researchers propose PARENT (Precision And Recall of Entailed N-grams from the Table), a new evaluation metric that compares generated text to both the reference and the underlying table. PARENT uses an entailment model to determine if a text n-gram is logically supported by the table. For precision, it considers the union of reference and table n-grams to reward missing information; for recall, it uses the intersection to ignore false or extraneous content in the reference. This approach better aligns with human judgments, especially when references are flawed.
>
> An auxiliary information extraction system, based on a pointer-generator network, is trained to convert generated text into structured (attribute, value) pairs. This system evaluates models using three metrics: Content Selection (F-score of extracted pairs vs. reference), Relation Generation (precision of extracted pairs vs. table), and RG-F (F-score of extracted pairs vs. table). These metrics help assess both content accuracy and information recall, with RG-F emphasizing the importance of capturing table content.
>
> Experiments on the WikiBio dataset—known for divergent references—show that BLEU and ROUGE correlate poorly with human judgments. In contrast, PARENT and the information extraction-based metrics show stronger alignment. The study evaluates 16 models across two categories: diverse model families (WikiBio-Systems) and hyperparameter variations (WikiBio-Hyperparams). Human evaluations, collected via paired comparisons using Thurstone’s method, assign real-valued scores to each model, with 8,800 comparisons across 1,100 tables involving around 500 workers. The results confirm that metrics relying solely on references fail to capture true quality, while those incorporating table content provide more accurate, human-aligned assessments.

</details>

<details><summary>1,024 tokens · JSON · 391 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table to reward missing info; recall uses intersection to ignore incorrect extra info",
  "alternative_metrics": [
    "Content Selection (CS): F-score of extracted (attribute, value) pairs from generated text vs reference",
    "Relation Generation (RG): precision of extracted pairs vs ground truth table",
    "RG-F: F-score of extracted pairs vs table (emphasizes table recall)"
  ],
  "datasets": [
    "WikiBio (main dataset, contains divergent references)",
    "WebNLG (additional results)"
  ],
  "evaluation_setup": "human judgments via paired comparisons on 8800 sentence pairs across 16 models (1100 tables, 500 workers)",
  "goal": "evaluate model output quality using metrics that correlate with human judgments",
  "human_method": "Thurstone's method to aggregate pairwise preferences into real-valued scores",
  "key_contribution": "PARENT is more effective than using the table as an additional reference because it accounts for both missing and incorrect information in references",
  "key_insight": "reference texts in automatically collected datasets often include irrelevant or extra information, making them suboptimal for evaluation",
  "model_categories": {
    "WikiBio-Hyperparams": "same model with small hyperparameter changes, tests fine-tuning capability",
    "WikiBio-Systems": "different model families with large output quality variation"
  },
  "models": [
    "neural sequence-to-sequence models",
    "template-based baseline",
    "PG-Net (best-performing system, hyperparameter variants tested)"
  ],
  "problem": "existing automatic metrics like BLEU and ROUGE perform poorly when reference texts are divergent (contain extra information not in the table)",
  "results": "PARENT outperforms BLEU, ROUGE, and METEOR in correlation with human judgments, especially when references are divergent",
  "solution": "introduce PARENT (Precision And Recall of Entailed N-grams from the Table)",
  "task": "table-to-text generation"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 473 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from tables—known as table-to-text generation—has gained traction with the rise of sequence-to-sequence models. These models encode structured data into text, but evaluating their outputs remains challenging. The only gold-standard method is human judgment, which is costly and impractical for frequent updates. As a result, automatic metrics like BLEU and ROUGE are commonly used, assuming reference texts are ideal. However, in datasets like WikiBio, references often contain extraneous information not present in the table—what we call divergent references. Such references mislead automatic metrics, leading to poor alignment with human judgments.
>
> To address this, we introduce PARENT (Precision And Recall of Entailed N-grams from the Table), a new evaluation metric that compares generated text to both the reference and the underlying table. PARENT uses an entailment model to determine if a text n-gram is supported by the table. For precision, it considers the union of reference and table n-grams to reward missing correct information. For recall, it uses the intersection to ignore false or irrelevant content in the reference. This approach outperforms using the table as a standalone reference and better aligns with human evaluations.
>
> We also evaluate content via information extraction using a pointer-generator network trained on WikiBio. This system extracts (attribute, value) pairs from generated text and compares them to ground truth. Metrics include Content Selection (F-score of extracted pairs vs. reference), Relation Generation (precision vs. table), and RG-F (F-score vs. table). These help assess both accuracy and completeness of information.
>
> Experiments on WikiBio show that BLEU and ROUGE correlate poorly with human judgments when divergent references are present. In contrast, PARENT and the information extraction metrics show stronger alignment. We tested models across two categories: WikiBio-Systems (diverse model families) and WikiBio-Hyperparams (fine-tuned versions of a strong model). Human evaluations, collected via paired comparisons using Thurstone’s method, revealed that references often score lower than generated texts due to their divergence. With 8,800 pairwise judgments from over 500 workers, the aggregated scores show low variance and high reliability. PARENT consistently outperforms traditional metrics in capturing human preferences, especially in open-domain settings where table content is inherently pseudo-natural.

</details>

<details><summary>2,048 tokens · JSON · 373 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "alternative_metrics": [
    "Content Selection (CS): F-score of extracted (attribute, value) pairs from generated text vs reference",
    "Relation Generation (RG): precision of extracted pairs vs ground truth table",
    "RG-F: F-score of extracted pairs vs table (emphasizes table recall)"
  ],
  "conclusion": "PARENT is more effective than traditional metrics because it aligns with the table as the true source of information, accounting for divergent references",
  "data": "WikiBio dataset (automatically constructed, contains divergent references); also tested on WebNLG challenge data",
  "goal": "evaluate model output quality using metrics that correlate with human judgments",
  "how_parent_works": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table to reward missing info; recall uses intersection to ignore extra incorrect info",
  "human_evaluation": "paired comparisons via crowd-sourcing; Thurstone's method aggregates preferences into real-valued scores; 8800 comparisons across 1100 tables, 500+ workers",
  "key_insight": "reference texts in automatically collected datasets often include irrelevant or incorrect information, making traditional metrics unreliable",
  "model_categories": {
    "WikiBio-Hyperparams": "13 hyperparameter settings of PG-Net, similar quality, differ in info quantity/accuracy",
    "WikiBio-Systems": "one model per family, varying in output quality"
  },
  "models": [
    "neural sequence-to-sequence models",
    "template-based baseline"
  ],
  "problem": "existing metrics like BLEU and ROUGE fail when reference texts are divergent (contain extra info not in the table)",
  "results": "PARENT outperforms BLEU, ROUGE, METEOR in correlation with human judgments, especially when references are divergent",
  "solution": "PARENT metric (Precision and Recall of Entailed N-grams from the Table)",
  "task": "table-to-text generation"
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 485 stored · 1 attempt(s) · accepted</summary>

> Table-to-text generation faces challenges when evaluation relies on divergent references that include extraneous information not present in the source table. Traditional metrics like BLEU, ROUGE, and CIDEr show weak or even negative correlation with human judgments, especially when references contain irrelevant details. These metrics fail to capture content fidelity and often penalize models that include accurate but unmentioned information. To address this, we introduce PARENT, a metric that evaluates generated text against both the reference and the underlying table using entailment models. PARENT computes precision over the union of reference and table, and recall via their intersection, rewarding correct information missing from references and ignoring false additions. Two variants exist: PARENT-W (word-overlap) and PARENT-C (co-occurrence), with PARENT-W showing higher correlation on WikiBio and PARENT-C outperforming others in fluency and grammaticality on WebNLG. A tuned version, PARENT*-W/C, using a single model trained to maximize human correlation, achieves even stronger alignment.
>
> We also evaluate content selection (CS), relation generation (RG), and RG-F metrics via an information extraction system based on a pointer-generator network. Among these, RG-F and both PARENT variants achieve the highest correlation with human judgments. CS, which depends only on references, performs poorly, especially in hyperparameter comparisons where model variants are very similar. PARENT’s performance is stable across varying proportions of entailed references—those that only mention table-inferred facts—while BLEU and BLEU-T fluctuate significantly. Removing either entailment probability or table recall from PARENT’s computation reduces its correlation, proving these components are essential.
>
> On the WebNLG dataset, where references are human-elicited and less divergent, PARENT correlates best with human ratings in semantics, outperforming BLEU in measuring factual fidelity. BLEU excels in grammar and fluency, but PARENT better reflects content accuracy. The choice of recall target—table or reference—depends on the dataset: in WikiBio, table recall dominates due to low reference entailment; in WebNLG, reference recall is high. This shows PARENT adapts to reference quality. Our work is the first rigorous evaluation of information extraction for generation assessment and highlights that no single metric suits all tasks. PARENT offers a more reliable, human-aligned alternative when table structure and content fidelity matter.

</details>

<details><summary>512 tokens · JSON · 403 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "challenge": "divergent references (extra info) common; hallucination = generated info not in source",
  "dataset": "WikiBio (divergent); WebNLG (human-elicited, less divergent)",
  "evaluation_method": "information extraction; bootstrap sampling (500 iter) over 1100 tables; compare metric correlation to human judgments",
  "goal": "evaluate model output quality against human judgments",
  "human_evaluation": "8800 paired comparisons (500 workers), Thurstone aggregation; WebNLG: 3 aspects (grammar, fluency, semantics)",
  "key_findings": "PARENT outperforms BLEU/ROUGE; divergent references reduce metric reliability; BLEU/ROUGE show weak/negative correlation in hyperparams; BLEU-T improves with table references; PARENT-W best in systems; PARENT-C efficient (co-occurrence); PARENT*-W/C tuned for high correlation; PARENT stable across entailed reference proportions; PARENT better for semantics; PARENT-C better for grammar/fluency; recall against table is critical; metric components (entailment, table recall) essential",
  "metrics": {
    "BLEU": "weak/negative correlation in hyperparams; BLEU-T improves with table values",
    "CIDEr": "weak correlation",
    "CIDEr-D": "not detailed",
    "CS": "poor in hyperparams",
    "PARENT": "uses entailment; precision = union, recall = intersection; PARENT-W best in systems; PARENT-C efficient; PARENT*-W/C tuned for high correlation",
    "RG": "precision vs ground truth",
    "RG-F": "F-score with table recall; requires full IE pipeline",
    "ROUGE": "poor correlation with human judgments"
  },
  "models": {
    "WebNLG": "9 systems; human ratings on grammar, fluency, semantics",
    "WikiBio-Hyperparams": "13 variants; small differences; weak/negative metric correlation",
    "WikiBio-Systems": "diverse output; PARENT-W best"
  },
  "task": "table-to-text generation"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 823 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured tables is a critical task in natural language processing, especially with the rise of sequence-to-sequence models. Traditional evaluation methods rely on reference texts, which are often flawed—containing extraneous or divergent information not present in the source table. This flaw undermines standard metrics like BLEU and ROUGE, which assume references are perfect and aligned with the data. In datasets such as WikiBio, references frequently include irrelevant details, leading to poor alignment with human judgments.
>
> To address this, researchers introduce PARENT (Precision And Recall of Entailed N-grams from the Table), a metric that evaluates generated text by checking whether its n-grams are logically supported by the table using entailment models. PARENT improves upon reference-only metrics by combining both reference and table content: precision uses the union of reference and table n-grams to reward missing information, while recall uses their intersection to avoid false or extraneous content. This approach better reflects human evaluation, especially when references are unreliable.
>
> An auxiliary information extraction system, based on a pointer-generator network, extracts (attribute, value) pairs from generated text and evaluates models using three metrics: Content Selection (F-score vs. reference), Relation Generation (precision vs. table), and RG-F (F-score vs. table). These assess both content accuracy and information recall, with RG-F emphasizing table content fidelity. Experiments on WikiBio show that BLEU and ROUGE correlate poorly with human judgments, while PARENT and extractive metrics align much better.
>
> A variant of BLEU, BLEU-T, uses table values as additional references, improving performance over standard BLEU. For PARENT, two entailment models are compared: word-overlap (PARENT-W) and co-occurrence (PARENT-C). A tuned version, PARENT*-W/C, uses a single model trained to maximize correlation with human judgments, achieving higher performance. Bootstrap sampling across 1,100 tables shows that PARENT and RG-F achieve the highest correlations with human evaluations, especially in the systems category. In the hyperparams category, where models are very similar, correlations are more variable, and reference-only metrics often show negative or weak correlations, indicating that tuning on them may select worse models.
>
> PARENT-W outperforms PARENT-C and RG-F in the systems category, though all three perform similarly in hyperparams. RG-F requires a full information extraction pipeline, while PARENT-C relies only on co-occurrence counts and PARENT-W works out-of-the-box. This is the first rigorous study to evaluate information extraction for generation evaluation. Analysis shows that PARENT’s performance depends on two key components: the probability of n-gram entailment and table recall. Removing either drops correlation significantly, proving their importance.
>
> When evaluating the proportion of entailed references—those that only mention table-supported facts—PARENT and RG-F maintain stable, high correlations across all levels, while BLEU and BLEU-T fluctuate, especially when only entailed examples are present. In such cases, BLEU penalizes models that generate more information than references, even when human judgments favor richer outputs. PARENT avoids this by measuring recall against the table.
>
> On the WebNLG dataset, where references are human-elicited and less divergent, PARENT correlates strongly with human ratings across grammaticality, fluency, and semantics. While BLEU excels in grammar and fluency, PARENT performs best in semantics, showing its strength in measuring content fidelity. PARENT-C outperforms PARENT-W in fluency and grammar due to better alignment with human references. The choice of recall target—table or reference—depends on the dataset: in WikiBio, table recall dominates; in WebNLG, reference recall is higher.
>
> This work demonstrates that metrics relying solely on references fail when those references are flawed. PARENT, by integrating table content, provides a more reliable, human-aligned evaluation. It is especially effective in detecting hallucinations—when models generate information not present in the source data—and ensures that evaluation focuses on factual accuracy.

</details>

<details><summary>1,024 tokens · JSON · 798 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table to reward missing info; recall uses intersection to ignore incorrect extra info",
  "additional_metrics": [
    "CIDEr, CIDEr-D (publicly available implementations)",
    "BLEU-T (variant using table values as references)",
    "PARENT-W (word-overlap entailment model)",
    "PARENT-C (co-occurrence entailment model)",
    "PARENT*-W/C (tuned versions maximizing correlation with human judgments)"
  ],
  "alternative_metrics": [
    "Content Selection (CS): F-score of extracted (attribute, value) pairs from generated text vs reference",
    "Relation Generation (RG): precision of extracted pairs vs ground truth table",
    "RG-F: F-score of extracted pairs vs table (emphasizes table recall)"
  ],
  "correlation_analysis": "bootstrapped over 1100 tables (500 iterations) to assess stability; PARENT and RG-F show highest and stable correlation across settings; BLEU and BLEU-T vary significantly, especially when only entailed references are present",
  "datasets": [
    "WikiBio (main dataset, contains divergent references)",
    "WebNLG (additional results)"
  ],
  "evaluation_setup": "human judgments via paired comparisons on 8800 sentence pairs across 16 models (1100 tables, 500 workers)",
  "goal": "evaluate model output quality using metrics that correlate with human judgments",
  "hallucination_note": "hallucination refers to generating text with extra information not present in the source table",
  "human_method": "Thurstone's method to aggregate pairwise preferences into real-valued scores",
  "key_contribution": "PARENT is more effective than using the table as an additional reference because it accounts for both missing and incorrect information in references",
  "key_findings": [
    "PARENT outperforms BLEU, ROUGE, METEOR, CIDEr in correlation with human judgments",
    "RG-F and PARENT variants achieve highest correlation; no significant difference in hyperparams category, PARENT-W significantly better in systems category",
    "PARENT-C better for fluency and grammar; PARENT-W better for semantics",
    "PARENT's recall against table mitigates penalty for missing info",
    "PARENT's components (entailment probability, table recall) are crucial to performance",
    "PARENT performs well even with human-elicited references in WebNLG",
    "BLEU and BLEU-T degrade when only entailed references are present due to over-penalizing information not in references"
  ],
  "key_insight": "reference texts in automatically collected datasets often include irrelevant or extra information, making them suboptimal for evaluation",
  "model_categories": {
    "WikiBio-Hyperparams": "same model with small hyperparameter changes, tests fine-tuning capability",
    "WikiBio-Systems": "different model families with large output quality variation"
  },
  "models": [
    "neural sequence-to-sequence models",
    "template-based baseline",
    "PG-Net (best-performing system, hyperparameter variants tested)"
  ],
  "performance_comparison": "PARENT-W outperforms PARENT-C in WikiBio; PARENT-C better for fluency/grammar in WebNLG; PARENT-C has higher correlation with semantics; PARENT-W is more robust to divergent references",
  "problem": "existing automatic metrics like BLEU and ROUGE perform poorly when reference texts are divergent (contain extra information not in the table)",
  "results": "PARENT outperforms BLEU, ROUGE, and METEOR in correlation with human judgments, especially when references are divergent",
  "solution": "introduce PARENT (Precision And Recall of Entailed N-grams from the Table)",
  "task": "table-to-text generation",
  "tuning_note": "heuristic for selecting PARENT's parameter is sufficient; human-tuned versions (PARENT*-W/C) achieve significantly higher correlation",
  "webnlg_results": "PARENT correlates better than other metrics with human ratings on grammar, fluency, and semantics; best for semantics; PARENT-C better for fluency and grammar"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 680 stored · 1 attempt(s) · accepted</summary>

> Table-to-text generation evaluates how well structured data is converted into natural language, but traditional metrics like BLEU and ROUGE fail when references contain extraneous information not in the source table—what we call divergent references. These references mislead automatic evaluations, causing poor alignment with human judgments. To address this, we introduce PARENT (Precision And Recall of Entailed N-grams from the Table), a metric that assesses generated text against both the reference and the underlying table using entailment models. PARENT improves upon baseline metrics by rewarding missing correct information (precision via union of reference and table n-grams) and ignoring irrelevant content (recall via intersection with the table). This approach better reflects human preferences, especially in open-domain settings where table content is inherently pseudo-natural.
>
> We compare PARENT to other metrics including BLEU-T, which uses table values as additional references, and extractive metrics like Content Selection (CS), Relation Generation (RG), and RG-F. Among these, PARENT and RG-F achieve the highest correlation with human judgments across both systems and hyperparams categories. In hyperparams, where models are very similar, traditional metrics often show negative or weak correlations, suggesting tuning based on them may select worse models. PARENT-W outperforms PARENT-C and RG-F in systems, while both PARENT variants remain robust in hyperparams. PARENT-C relies only on co-occurrence counts and is easier to apply than full information extraction pipelines.
>
> Through bootstrap sampling over 1100 tables, we analyze how metric correlations vary with data. PARENT consistently shows stronger alignment with human evaluations than BLEU, ROUGE, METEOR, or CIDEr, especially when divergent references are present. In the hyperparams category, BLEU and BLEU-T perform poorly when only entailed references are used, as they penalize models that include more information than references, even when human judgments favor such outputs. PARENT avoids this by measuring recall against the table, ensuring content completeness is rewarded.
>
> We also analyze how the number of entailed references affects performance. As the proportion of entailed references increases, PARENT and RG-F maintain high and stable correlations, while BLEU and BLEU-T fluctuate significantly. This confirms that PARENT is more resilient to reference divergence. Removing key components—such as entailment probability or table recall—dramatically reduces PARENT’s correlation, proving these elements are essential for accurate evaluation.
>
> On the WebNLG dataset, where references are human-elicited and less divergent, PARENT still outperforms other metrics in semantic accuracy, showing it works well even with high-quality references. While BLEU excels in grammar and fluency, PARENT best captures semantic fidelity—highlighting its strength in measuring content truthfulness. PARENT-C performs better in fluency and grammar due to its sensitivity to co-occurrence patterns. The choice of whether to compute recall against the reference or table depends on the data: in WikiBio, table recall dominates; in WebNLG, reference recall is higher.
>
> Finally, we find that a simple heuristic for tuning PARENT’s parameters yields strong performance, though human-annotated tuning can further improve it. This study is the first to rigorously evaluate metrics under divergent reference conditions and demonstrates that PARENT provides a more reliable, content-aware alternative to traditional metrics.

</details>

<details><summary>2,048 tokens · JSON · 764 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "additional_metrics": [
    "BLEU-T: variant of BLEU using table values as references",
    "CIDEr, CIDEr-D: image captioning metrics adapted for text",
    "CS, RG, RG-F: extractive metrics based on information extraction"
  ],
  "alternative_metrics": [
    "Content Selection (CS): F-score of extracted (attribute, value) pairs from generated text vs reference",
    "Relation Generation (RG): precision of extracted pairs vs ground truth table",
    "RG-F: F-score of extracted pairs vs table (emphasizes table recall)"
  ],
  "conclusion": "PARENT is more effective than traditional metrics because it aligns with the table as the true source of information, accounting for divergent references",
  "correlation_analysis": "bootstrap sampling (500 iterations) over 1100 tables shows PARENT has higher and more stable correlation than BLEU, ROUGE, METEOR, CIDEr; correlations are stronger in systems category than hyperparams due to higher variance in hyperparams",
  "data": "WikiBio dataset (automatically constructed, contains divergent references); also tested on WebNLG challenge data",
  "divergent_references": "only a fraction of references are entailed by the table; workers label entailed references with majority vote; Fleiss' Kappa = 0.35 (fair agreement)",
  "entailment_models": {
    "PARENT*-W/C": "tuned versions using heuristic or human annotations for optimal correlation",
    "PARENT-C": "co-occurrence model for entailment",
    "PARENT-W": "word-overlap model for entailment"
  },
  "goal": "evaluate model output quality using metrics that correlate with human judgments",
  "hallucination": "generation of information not present in source (e.g., table or RDF triples) is a key issue; PARENT better detects such errors by relying on table as ground truth",
  "how_parent_works": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table to reward missing info; recall uses intersection to ignore extra incorrect info",
  "human_evaluation": "paired comparisons via crowd-sourcing; Thurstone's method aggregates preferences into real-valued scores; 8800 comparisons across 1100 tables, 500+ workers",
  "instance_level_accuracy": "PARENT variants achieve higher accuracy in matching human judgments between text pairs; best accuracy is 68% for binary task",
  "key_insight": "reference texts in automatically collected datasets often include irrelevant or incorrect information, making traditional metrics unreliable",
  "model_categories": {
    "WikiBio-Hyperparams": "13 hyperparameter settings of PG-Net, similar quality, differ in info quantity/accuracy",
    "WikiBio-Systems": "one model per family, varying in output quality"
  },
  "models": [
    "neural sequence-to-sequence models",
    "template-based baseline"
  ],
  "performance_stability": "PARENT and RG-F maintain high correlation across varying proportions of entailed references; BLEU and BLEU-T degrade when only entailed references are present",
  "problem": "existing metrics like BLEU and ROUGE fail when reference texts are divergent (contain extra info not in the table)",
  "results": "PARENT outperforms BLEU, ROUGE, METEOR in correlation with human judgments, especially when references are divergent",
  "significant_improvement": "PARENT-W significantly outperforms RG-F and other metrics in systems category; PARENT-C performs better in fluency and grammar; PARENT-W/C with tuned INLINEFORM0 achieves higher correlation",
  "solution": "PARENT metric (Precision and Recall of Entailed N-grams from the Table)",
  "task": "table-to-text generation",
  "webnlg_results": "PARENT correlates better than BLEU on semantics (content fidelity); PARENT-C better for fluency and grammar; references in WebNLG are less divergent, so recall relies more on reference"
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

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

<details><summary>512 tokens · Paragraphs · 508 stored · 1 attempt(s) · accepted</summary>

> Table-to-text evaluation is challenged by divergent references that include extraneous, hallucinated details not present in the source table. Such divergence can be seen as hallucination in the reference itself, which PARENT directly addresses by discounting n-grams that don’t overlap with either the reference or the table. Unlike traditional metrics like BLEU and ROUGE, which show weak or negative correlation with human judgments, PARENT evaluates generated text against both the reference and the underlying table using entailment models. It computes precision over the union of reference and table, and recall via their intersection, rewarding accurate information missing from references and penalizing false additions. PARENT-W (word-overlap) and PARENT-C (co-occurrence) are two variants; PARENT-W performs best on WikiBio, while PARENT-C excels in fluency and grammaticality on WebNLG. A tuned version, PARENT*-W/C, trained to maximize human correlation, achieves stronger alignment.
>
> PARENT draws inspiration from iBLEU BIBREF26, which compares generated text to both source and reference, but unlike iBLEU that penalizes source matches, PARENT rewards them because accuracy—not paraphrasing—is the primary goal. It belongs to the class of task-specific metrics, similar to SARI for text simplification and Q-BLEU for question generation. An information extraction system based on a pointer-generator network (PG-Net) is used to evaluate content selection, relation generation, and RG-F. Among these, RG-F and both PARENT variants show the highest correlation with human judgments. CS, which relies solely on references, performs poorly, especially in hyperparameter comparisons where model variants are nearly identical.
>
> On WebNLG, where references are human-elicited and less divergent, PARENT matches the best existing metrics in human-aligned performance. It remains stable across varying proportions of entailed references, unlike BLEU and BLEU-T, which fluctuate significantly. Removing either entailment probability or table recall from PARENT reduces its human correlation, proving both components are essential. The choice of recall target—table or reference—depends on dataset: table recall dominates in WikiBio due to low reference entailment, while reference recall is high in WebNLG. This shows PARENT adapts to reference quality. Our work is the first empirical evaluation of information extraction-based metrics, demonstrating that no single metric fits all tasks. PARENT offers a more reliable, human-aligned alternative when content fidelity and table structure are critical.

</details>

<details><summary>512 tokens · JSON · 484 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "challenge": "divergent references = hallucination in references; PARENT discounts n-grams not overlapping with reference or table",
  "dataset": "WikiBio (divergent); WebNLG (human-elicited)",
  "evaluation_method": "information extraction (PG-Net) with IE pipeline; bootstrap sampling; compare metric correlation to human judgments",
  "goal": "evaluate model output quality against human judgments",
  "human_evaluation": "8800 paired comparisons; WebNLG: 3 aspects (grammar, fluency, semantics)",
  "key_findings": "PARENT best correlation with humans in divergent WikiBio; PARENT handles hallucination via overlap filtering; iBLEU-inspired (compares gen text to source & reference); similar to SARI/Q-BLEU (task-specific); RG-F effective via IE pipeline; PARENT comparable to best metrics on human-elicited WebNLG; IE system uses PG-Net with attention and copy mechanism; false hallucinations common in divergent refs; IE system extracts (attribute, value) pairs via special tokens; precision/recall/F-score via exact string match; hyperparameters consistent across table-to-text and IE systems; hidden size 200; vocab 50k; GloVe embeddings; Adam optimizer; dropout 0.3; beam size 8 (IE), no length penalty; max gen length 40, table length 120",
  "metrics": {
    "BLEU": "weak/negative correlation in hyperparams; BLEU-T improves with table values",
    "CIDEr": "weak correlation",
    "CIDEr-D": "not detailed",
    "CS": "poor in hyperparams",
    "PARENT": "uses entailment; precision = union, recall = intersection; discounts non-overlapping n-grams; best correlation with humans; tuned for high correlation",
    "RG": "precision vs ground truth",
    "RG-F": "F-score with table recall; requires full IE pipeline",
    "ROUGE": "poor correlation with human judgments"
  },
  "models": {
    "IE-System": "PG-Net with attention, copy mechanism; extracts (attr, val) pairs; exact string match; beam size 8, no length penalty",
    "WebNLG": "9 systems; human ratings on grammar, fluency, semantics",
    "WikiBio-Hyperparams": "13 variants; small differences; weak/negative metric correlation",
    "WikiBio-Systems": "diverse output; PARENT-W best"
  },
  "task": "table-to-text generation"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 637 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from tables is a key challenge in natural language processing, especially when references diverge from the source data. Traditional metrics like BLEU and ROUGE fail in such cases because they rely on references that often contain hallucinated or irrelevant content. This flaw leads to poor alignment with human judgments, as these metrics penalize models for generating information not present in the reference, even when it is supported by the table. To address this, PARENT (Precision And Recall of Entailed N-grams from the Table) was introduced as a more reliable evaluation metric. It assesses generated text by checking whether its n-grams are logically supported by the table using entailment models, rewarding only facts that are both present in the table and aligned with the reference.
>
> PARENT improves upon reference-only metrics by combining both reference and table content. Precision uses the union of reference and table n-grams to reward missing information, while recall uses their intersection to avoid false or extraneous content. This dual approach better reflects human evaluation, especially when references are flawed. A variant, PARENT-C, uses co-occurrence counts, while PARENT-W relies on word overlap. A tuned version, PARENT*-W/C, is trained to maximize correlation with human judgments and outperforms others in the systems category. Bootstrap sampling across 1,100 tables shows PARENT and RG-F achieve the highest correlations with human evaluations, particularly in systems, though performance varies in hyperparams where models are similar.
>
> PARENT handles hallucination by discounting n-grams that do not overlap with either the reference or the table. This directly addresses the issue of divergent references, treating such content as hallucinated. Inspired by iBLEU, which compares generated text to both source and reference, PARENT rewards table-supported facts rather than enforcing paraphrasing. Like SARI and Q-BLEU, it is a task-specific metric designed for factual accuracy. The information extraction system, based on a pointer-generator network, extracts (attribute, value) pairs from generated text and evaluates models using Content Selection, Relation Generation, and RG-F. RG-F, which measures fidelity to the table, is particularly effective and requires a full extraction pipeline.
>
> On WikiBio, where references are often divergent, PARENT shows the strongest correlation with human judgments. In contrast, BLEU and BLEU-T fluctuate and perform poorly, especially when only entailed examples are present. On WebNLG, where references are human-elicited and more reliable, PARENT remains strong in semantics, while BLEU excels in grammar and fluency. PARENT-C outperforms PARENT-W in fluency due to better alignment with human references. The choice of recall target—table or reference—depends on the dataset: table recall dominates in WikiBio, while reference recall is more relevant in WebNLG. PARENT’s performance hinges on two key components: n-gram entailment probability and table recall. Removing either significantly reduces correlation. This work demonstrates that reference-only metrics fail when references are flawed, and PARENT provides a more accurate, human-aligned evaluation by prioritizing factual fidelity and detecting hallucinations.

</details>

<details><summary>1,024 tokens · JSON · 904 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "PARENT_method": "uses entailment model to determine if n-grams are entailed by the table; precision uses union of reference and table to reward missing info; recall uses intersection to ignore incorrect extra info; discounts n-grams not overlapping with reference or table to handle hallucinated references",
  "additional_metrics": [
    "CIDEr, CIDEr-D",
    "BLEU-T (uses table values as references)",
    "PARENT-W (word-overlap entailment)",
    "PARENT-C (co-occurrence entailment)",
    "PARENT*-W/C (tuned versions with higher human correlation)"
  ],
  "alternative_metrics": [
    "Content Selection (CS): F-score of (attribute, value) pairs from text vs reference",
    "Relation Generation (RG): precision of extracted pairs vs ground truth",
    "RG-F: F-score emphasizing table recall"
  ],
  "correlation_analysis": "bootstrapped over 1100 tables (500 iterations); PARENT and RG-F show highest and stable correlation; BLEU and BLEU-T vary significantly, especially with entailed references",
  "datasets": [
    "WikiBio (main dataset, divergent references)",
    "WebNLG (human-elicited references)"
  ],
  "evaluation_setup": "human judgments via paired comparisons on 8800 sentence pairs across 16 models (1100 tables, 500 workers)",
  "goal": "evaluate table-to-text output quality with metrics aligned to human judgments",
  "hallucination_note": "hallucination includes extra info in references or generated text; PARENT handles it by discounting non-overlapping n-grams",
  "human_method": "Thurstone's method to aggregate pairwise preferences into real-valued scores",
  "hyperparameters": "hidden size 200, vocab 50k, GloVe embeddings, Adam optimizer, dropout 0.3, learning rate 1e-4, max text length 40, table length 120, beam size 8 (for extraction)",
  "information_extraction_system": "uses PG-Net (sequence-to-sequence with biLSTM encoder/decoder, attention, copy mechanism) to extract (attribute, value) pairs from text; trained on WikiBio with exact string match for evaluation; beam size 8, no length penalty; hidden size 200, vocab 50k, GloVe embeddings",
  "inspiration": "PARENT inspired by iBLEU (paraphrase eval), SARI (text simplification), Q-BLEU (question gen); task-specific, rewards accuracy over paraphrasing",
  "key_contribution": "PARENT outperforms table-only references by accounting for missing and incorrect info in references",
  "key_findings": [
    "PARENT outperforms BLEU, ROUGE, METEOR, CIDEr in human correlation",
    "RG-F and PARENT variants achieve highest correlation; no hyperparam difference in hyperparams category, PARENT-W better in systems category",
    "PARENT-C better for fluency/grammar; PARENT-W better for semantics",
    "PARENT's recall against table reduces penalty for missing info",
    "PARENT's components (entailment prob, table recall) are crucial",
    "PARENT works well with human-elicited references in WebNLG",
    "BLEU and BLEU-T degrade with entailed references due to over-penalization"
  ],
  "key_insight": "automatically collected references often contain irrelevant or extra info, making them suboptimal",
  "model_categories": {
    "WikiBio-Hyperparams": "same model, small hyperparam changes",
    "WikiBio-Systems": "different model families, large output variation"
  },
  "models": [
    "neural sequence-to-sequence (e.g., PG-Net)",
    "template-based baseline",
    "PG-Net (best-performing system, hyperparam variants tested)"
  ],
  "performance_comparison": "PARENT-W > PARENT-C in WikiBio; PARENT-C better for fluency/grammar in WebNLG; PARENT-C higher semantic correlation; PARENT-W more robust to divergent references",
  "problem": "BLEU/ROUGE degrade when references contain extra or irrelevant info",
  "results": "PARENT has highest human correlation, especially with divergent references",
  "sample_outputs": "sample references and PG-Net predictions shown in Table TABREF55",
  "solution": "PARENT (Precision and Recall of Entailed N-grams from Table)",
  "task": "table-to-text generation",
  "tuning_note": "heuristic hyperparameter selection sufficient; PARENT*-W/C achieve higher human correlation",
  "webnlg_results": "PARENT best for semantics; RG-F effective; PARENT-C better for fluency and grammar"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 628 stored · 1 attempt(s) · accepted</summary>

> Table-to-text generation faces a critical challenge when references diverge from the source table—what we call reference hallucination. Traditional metrics like BLEU and ROUGE fail here because they penalize generated text for including information not in the reference, even when that information is accurate and present in the table. To address this, we introduce PARENT (Precision And Recall of Entailed N-grams from the Table), a task-specific metric that evaluates generated text against both the reference and the underlying table using entailment models. PARENT rewards content accuracy by measuring precision through the union of reference and table n-grams and ensures completeness by measuring recall against the table, effectively discounting n-grams that don’t align with either source. This design avoids penalizing truthful content and better aligns with human judgments, especially in open-domain settings where tables contain pseudo-natural, unstructured data.
>
> PARENT draws inspiration from iBLEU, which compares generated text to both source and reference, and from metrics like SARI and Q-BLEU, which are task-specific. Unlike iBLEU, which penalizes source matching, PARENT rewards it because accuracy is more important than paraphrasing. In experiments across WikiBio and WebNLG, PARENT consistently shows the highest correlation with human evaluations, particularly when references diverge. In hyperparams, where models are nearly identical, traditional metrics show weak or negative correlations, while PARENT remains stable and reliable. RG-F also performs well, especially in information extraction tasks, though PARENT outperforms it in systems and maintains robustness across settings.
>
> We evaluate PARENT using a bootstrap sample of 1100 tables and find that as the proportion of entailed references increases, PARENT and RG-F maintain stable, high correlations, while BLEU and BLEU-T fluctuate significantly. This confirms PARENT’s resilience to reference divergence. Removing key components—such as entailment probability or table-based recall—dramatically reduces performance, proving their necessity. On WebNLG, where references are human-elicited and less divergent, PARENT still outperforms other metrics in semantic accuracy, while BLEU excels in fluency. PARENT-C, a simplified version relying on co-occurrence, performs better in fluency due to its sensitivity to pattern matching, though it lacks full content coverage.
>
> We train an inverse information extraction system using a Pointer-Generator Network with bi-directional LSTMs and attention, trained to convert text back into tables. This system reveals hallucinations in references and enables evaluation of generated text by extracting (attribute, value) pairs. The model achieves high precision, recall, and F-score on WikiBio, validating its use in assessing table-to-text outputs. After tuning, the same hyperparameters work well for both forward and inverse systems: hidden size 200, 50k vocabulary, GloVe embeddings, Adam optimizer, dropout 0.3, beam size 8, no length penalty. Maximum text length is 40 tokens, table length 120 tokens. These settings yield strong performance and consistency across tasks.

</details>

<details><summary>2,048 tokens · JSON · 929 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "additional_metrics": "BLEU-T: variant of BLEU using table values as references,CIDEr, CIDEr-D: image captioning metrics adapted for text,CS, RG, RG-F: extractive metrics based on information extraction",
  "alternative_metrics": "Content Selection (CS): F-score of extracted (attribute, value) pairs from generated text vs reference,Relation Generation (RG): precision of extracted pairs vs ground truth table,RG-F: F-score of extracted pairs vs table (emphasizes table recall)",
  "conclusion": "PARENT outperforms traditional metrics in correlation with human judgments, especially when references diverge from the table; it is task-specific and designed for table-to-text generation",
  "correlation_analysis": "bootstrap sampling (500 iterations) over 1100 tables shows PARENT has higher and more stable correlation than BLEU, ROUGE, METEOR, CIDEr; stronger in systems category due to higher variance in hyperparams",
  "data": "WikiBio (divergent references, open-domain tables); WebNLG (less divergent, human-elicited references)",
  "divergent_references": "only a fraction of references are entailed by the table; workers label with majority vote; Fleiss' Kappa = 0.35 (fair agreement); divergence reflects hallucination in reference text",
  "entailment_models": "PARENT*-W/C: tuned versions using heuristic or human annotations for optimal correlation,PARENT-C: co-occurrence model for entailment,PARENT-W: word-overlap model for entailment",
  "goal": "evaluate table-to-text generation quality using metrics aligned with table as ground truth",
  "hallucination": "generation of false information not in source; PARENT detects it by discounting n-grams not overlapping with reference or table",
  "how_parent_works": "uses entailment model to assess n-gram entailment; precision uses union of reference and table; recall uses intersection to ignore false positives; discounts n-grams not overlapping with either source or reference",
  "human_evaluation": "8800 paired comparisons via crowd-sourcing; Thurstone's method; 1100 tables, 500+ workers",
  "hyperparameters": "hidden_size:200,vocab_size:50000,embeddings:GloVe,learning_rate:INLINEFORM0,dropout:INLINEFORM1,beam_size:8,max_text_length:40,max_table_length:120,length_penalty:null,training_stop:loss stops dropping on dev set",
  "information_extraction_system": "uses PG-Net (biLSTM encoder-decoder with attention and copy mechanism) to extract (attribute, value) pairs from text; output parsed via special tokens (INLINEFORM0 R INLINEFORM1, INLINEFORM2 C INLINEFORM3); exact string match for attribute-value comparison",
  "inspiration": "PARENT inspired by iBLEU (paraphrase), SARI (simplification), Q-BLEU (question gen); rewards matching source, unlike iBLEU which penalizes it",
  "instance_level_accuracy": "PARENT variants achieve 68% best accuracy in binary task matching human judgments",
  "key_insight": "automatically collected references often contain irrelevant or incorrect info; traditional metrics fail under divergence",
  "model_categories": "WikiBio-Hyperparams: 13 hyperparameter settings of PG-Net; similar quality, vary in info quantity/accuracy,WikiBio-Systems: one model per family, varying in output quality",
  "models": "neural sequence-to-sequence (PG-Net),template-based baseline, inverse information extraction (PG-Net for evaluation)",
  "performance_stability": "PARENT and RG-F maintain high correlation across varying reference divergence; BLEU and BLEU-T degrade when only entailed references are present",
  "problem": "BLEU, ROUGE, METEOR fail when references contain hallucinated or irrelevant content",
  "results": "PARENT has highest correlation with human judgments in divergent settings; comparable to best metrics in WebNLG with human-elicited references",
  "sample_outputs": "sample references and PG-Net predictions shown in Table TABREF55",
  "significant_improvement": "PARENT-W outperforms RG-F in systems category; PARENT-C better for fluency and grammar; PARENT-W/C with tuned INLINEFORM0 achieves highest correlation",
  "solution": "PARENT metric (Precision and Recall of Entailed N-grams from Table)",
  "task": "table-to-text generation",
  "webnlg_results": "PARENT correlates better than BLEU on semantics; PARENT-C better for fluency; references less divergent, so recall relies more on reference"
}
~~~~

</details>
