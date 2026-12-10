# Stock evaluation · QASPER paper 1809.01202

[All stock questions](../README.md) · [Exact case data](b069eabfd46d9f.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/b069eabfd46d9f.md) · [Original model calls](../raw/block-06.zip)

Stock Qwen3-4B-Instruct-2507 read 5,176 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-b80ef6cf65d0728f2a3a6c812d50121f97dc555c71d8871d"></a>

### What types of social media did they consider?

Question ID `b80ef6cf65d0728f2a3a6c812d50121f97dc555c71d8871d`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Facebook status update messages
- Facebook status update messages

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Facebook status updates. | 57.14 |
| Recent text | unanswerable | 0.00 |
| Bullet notebook | Facebook status updates | 57.14 |
| JSON notebook | Facebook status updates | 57.14 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> We created our own causal explanation dataset by collecting 3,268 random Facebook status update messages. Three well-trained annotators manually labeled whether or not each message contains the causal explanation and obtained 1,598 causality messages with substantial agreement ( $\kappa =0.61$ ). We used the majority vote for our gold standard. Then, on each causality message, annotators identified which text spans are causal explanations.

**Annotation 2** · text

> We created our own causal explanation dataset by collecting 3,268 random Facebook status update messages. Three well-trained annotators manually labeled whether or not each message contains the causal explanation and obtained 1,598 causality messages with substantial agreement ( $\kappa =0.61$ ). We used the majority vote for our gold standard. Then, on each causality message, annotators identified which text spans are causal explanations.


</details>

## Full article

The 3 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](b069eabfd46d9f.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 3</summary>

> Introduction
> Explanations of happenings in one's life, causal explanations, are an important topic of study in social, psychological, economic, and behavioral sciences. For example, psychologists have analyzed people's causal explanatory style BIBREF0 and found strong negative relationships with depression, passivity, and hostility, as well as positive relationships with life satisfaction, quality of life, and length of life BIBREF1 , BIBREF2 , BIBREF0 .
> To help understand the significance of causal explanations, consider how they are applied to measuring optimism (and its converse, pessimism) BIBREF0 . For example, in “My parser failed because I always have bugs.”, the emphasized text span is considered a causal explanation which indicates pessimistic personality – a negative event where the author believes the cause is pervasive. However, in “My parser failed because I barely worked on the code.”, the explanation would be considered a signal of optimistic personality – a negative event for which the cause is believed to be short-lived.
> Language-based models which can detect causal explanations from everyday social media language can be used for more than automating optimism detection. Language-based assessments would enable other large-scale downstream tasks: tracking prevailing causal beliefs (e.g., about climate change or autism), better extracting process knowledge from non-fiction (e.g., gravity causes objects to move toward one another), or detecting attribution of blame or praise in product or service reviews (“I loved this restaurant because the fish was cooked to perfection”).
> In this paper, we introduce causal explanation analysis and its subtasks of detecting the presence of causality (causality prediction) and identifying explanatory phrases (causal explanation identification). There are many challenges to achieving these task. First, the ungrammatical texts in social media incur poor syntactic parsing results which drastically affect the performance of discourse relation parsing pipelines . Many causal relations are implicit and do not contain any discourse markers (e.g., `because'). Further, Explicit causal relations are also more difficult in social media due to the abundance of abbreviations and variations of discourse connectives (e.g., `cuz' and `bcuz').
> Prevailing approaches for social media analyses, utilizing traditional linear models or bag of words models (e.g., SVM trained with n-gram, part-of-speech (POS) tags, or lexicon-based features) alone do not seem appropriate for this task since they simply cannot segment the text into meaningful discourse units or discourse arguments such as clauses or sentences rather than random consecutive token sequences or specific word tokens. Even when the discourse units are clear, parsers may still fail to accurately identify discourse relations since the content of social media is quite different than that of newswire which is typically used for discourse parsing.
> In order to overcome these difficulties of discourse relation parsing in social media, we simplify and minimize the use of syntactic parsing results and capture relations between discourse arguments, and investigate the use of a recursive neural network model (RNN). Recent work has shown that RNNs are effective for utilizing discourse structures for their downstream tasks BIBREF3 , BIBREF4 , BIBREF5 , BIBREF6 , but they have yet to be directly used for discourse relation prediction in social media. We evaluated our model by comparing it to off-the-shelf end-to-end discourse relation parsers and traditional models. We found that the SVM and random forest classifiers work better than the LSTM classifier for the causality detection, while the LSTM classifier outperforms other models for identifying causal explanation.
> The contributions of this work include: (1) the proposal of models for both (a) causality prediction and (b) causal explanation identification, (2) the extensive evaluation of a variety of models from social media classification models and discourse relation parsers to RNN-based application models, demonstrating that feature-based models work best for causality prediction while RNNs are superior for the more difficult task of causal explanation identification, (3) performance analysis on architectural differences of the pipeline and the classifier structures, (4) exploration of the applications of causal explanation to downstream tasks, and (5) release of a novel, anonymized causality Facebook dataset along with our causality prediction and causal explanation identification models.
> Related Work
> Identifying causal explanations in documents can be viewed as discourse relation parsing. The Penn Discourse Treebank (PDTB) BIBREF7 has a `Cause' and `Pragmatic Cause' discourse type under a general `Contingency' class and Rhetorical Structure Theory (RST) BIBREF8 has a `Relations of Cause'. In most cases, the development of discourse parsers has taken place in-domain, where researchers have used the existing annotations of discourse arguments in newswire text (e.g. Wall Street Journal) from the discourse treebank and focused on exploring different features and optimizing various types of models for predicting relations BIBREF9 , BIBREF10 , BIBREF11 . In order to further develop automated systems, researchers have proposed end-to-end discourse relation parsers, building models which are trained and evaluated on the annotated PDTB and RST Discourse Treebank (RST DT). These corpora consist of documents from Wall Street Journal (WSJ) which are much more well-organized and grammatical than social media texts BIBREF12 , BIBREF13 , BIBREF14 , BIBREF15 .
> Only a few works have attempted to parse discourse relations for out-of-domain problems such as text categorizations on social media texts; Ji and Bhatia used models which are pretrained with RST DT for building discourse structures from movie reviews, and Son adapted the PDTB discourse relation parsing approach for capturing counterfactual conditionals from tweets BIBREF4 , BIBREF3 , BIBREF16 . These works had substantial differences to what propose in this paper. First, Ji and Bhatia used a pretrained model (not fully optimal for some parts of the given task) in their pipeline; Ji's model performed worse than the baseline on the categorization of legislative bills, which is thought to be due to legislative discourse structures differing from those of the training set (WSJ corpus). Bhatia also used a pretrained model finding that utilizing discourse relation features did not boost accuracy BIBREF4 , BIBREF3 . Both Bhatia and Son used manual schemes which may limit the coverage of certain types of positive samples– Bhatia used a hand-crafted schema for weighting discourse structures for the neural network model and Son manually developed seven surface forms of counterfactual thinking for the rule-based system BIBREF4 , BIBREF16 . We use social-media-specific features from pretrained models which are directly trained on tweets and we avoid any hand-crafted rules except for those included in the existing discourse argument extraction techniques.
> The automated systems for discourse relation parsing involve multiple subtasks from segmenting the whole text into discourse arguments to classifying discourse relations between the arguments. Past research has found that different types of models and features yield varying performance for each subtask. Some have optimized models for discourse relation classification (i.e. given a document indicating if the relation existing) without discourse argument parsing using models such as Naive-Bayes or SVMs, achieve relatively stronger accuracies but a simpler task than that associated with discourse arguments BIBREF10 , BIBREF11 , BIBREF9 . Researchers who, instead, tried to build the end-to-end parsing pipelines considered a wider range of approaches including sequence models and RNNs BIBREF12 , BIBREF15 , BIBREF14 , BIBREF17 . Particularly, when they tried to utilize the discourse structures for out-domain applications, they used RNN-based models and found that those models are advantageous for their downstream tasks BIBREF4 , BIBREF3 .
> In our case, for identifying causal explanations from social media using discourse structure, we build an RNN-based model for its structural effectiveness in this task (see details in section UID13 ). However, we also note that simpler models such as SVMs and logistic regression obtained the state-of-the-art performances for text categorization tasks in social media BIBREF18 , BIBREF19 , so we build relatively simple models with different properties for each stage of the full pipeline of our parser.
> Methods
> We build our model based on PDTB-style discourse relation parsing since PDTB has a relatively simpler text segmentation method; for explicit discourse relations, it finds the presence of discourse connectives within a document and extracts discourse arguments which parametrize the connective while for implicit relations, it considers all adjacent sentences as candidate discourse arguments.
> Dataset
> We created our own causal explanation dataset by collecting 3,268 random Facebook status update messages. Three well-trained annotators manually labeled whether or not each message contains the causal explanation and obtained 1,598 causality messages with substantial agreement ( $\kappa =0.61$ ). We used the majority vote for our gold standard. Then, on each causality message, annotators identified which text spans are causal explanations.
> For each task, we used 80% of the dataset for training our model and 10% for tuning the hyperparameters of our models. Finally, we evaluated all of our models on the remaining 10% (Table 1 and Table 2 ). For causal explanation detection task, we extracted discourse arguments using our parser and selected discourse arguments which most cover the annotated causal explanation text span as our gold standard.
> Model
> We build two types of models. First, we develop feature-based models which utilize features of the successful models in social media analysis and causal relation discourse parsing. Then, we build a recursive neural network model which uses distributed representation of discourse arguments as this approach can even capture latent properties of causal relations which may exist between distant discourse arguments. We specifically selected bidirectional LSTM since the model with the discourse distributional structure built in this form outperformed the traditional models in similar NLP downstream tasks BIBREF3 .
> As the first step of

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 3</summary>

> our pipeline, we use Tweebo parser BIBREF20 to extract syntactic features from messages. Then, we demarcate sentences using punctuation (`,') tag and periods. Among those sentences, we find discourse connectives defined in PDTB annotation along with a Tweet POS tag for conjunction words which can also be a discourse marker. In order to decide whether these connectives are really discourse connectives (e.g., I went home, but he stayed) as opposed to simple connections of two words (I like apple and banana) we see if verb phrases exist before and after the connective by using dependency parsing results. Although discourse connective disambiguation is a complicated task which can be much improved by syntactic features BIBREF21 , we try to minimize effects of syntactic parsing and simplify it since it is highly error-prone in social media. Finally, according to visual inspection, emojis (`E' tag) are crucial for discourse relation in social media so we take them as separate discourse arguments (e.g.,in “My test result... :(” the sad feeling is caused by the test result, but it cannot be captured by plain word tokens).
> We trained a linear SVM, an rbf SVM, and a random forest with N-gram, charater N-gram, and tweet POS tags, sentiment tags, average word lengths and word counts from each message as they have a pivotal role in the models for many NLP downstream tasks in social media BIBREF19 , BIBREF18 . In addition to these features, we also extracted First-Last, First3 features and Word Pairs from every adjacent pair of discourse arguments since these features were most helpful for causal relation prediction BIBREF9 . First-Last, First3 features are first and last word and first three words of two discourse arguments of the relation, and Word Pairs are the cross product of words of those discourse arguments. These two features enable our model to capture interaction between two discourse arguments. BIBREF9 reported that these two features along with verbs, modality, context, and polarity (which can be captured by N-grams, sentiment tags and POS tags in our previous features) obtained the best performance for predicting Contingency class to which causality belongs.
> We load the GLOVE word embedding BIBREF22 trained in Twitter for each token of extracted discourse arguments from messages. For the distributional representation of discourse arguments, we run a Word-level LSTM on the words' embeddings within each discourse argument and concatenate last hidden state vectors of forward LSTM ( $\overrightarrow{h}$ ) and backward LSTM ( $\overleftarrow{h}$ ) which is suggested by BIBREF3 ( $DA = [\overrightarrow{h};\overleftarrow{h}]$ ). Then, we feed the sequence of the vector representation of discourse arguments to the Discourse-argument-level LSTM (DA-level LSTM) to make a final prediction with log softmax function. With this structure, the model can learn the representation of interaction of tokens inside each discourse argument, then capture discourse relations across all of the discourse arguments in each message (Figure 2 ). In order to prevent the overfitting, we added a dropout layer between the Word-level LSTM and the DA-level LSTM layer.
> We also explore subsets of the full RNN architecture, specifically with one of the two LSTM layers removed. In the first model variant, we directly input all word embeddings of a whole message to a BiLSTM layer and make prediction (Word LSTM) without the help of the distributional vector representations of discourse arguments. In the second model variant, we take the average of all word embeddings of each discourse argument ( $DA_k=\frac{1}{N_k} \sum _{i=1}^{N_k}W_{i}$ ), and use them as inputs to a BiLSTM layer (DA AVG LSTM) as the average vector of embeddings were quite effective for representing the whole sequence BIBREF3 , BIBREF5 . As with the full architectures, for CP both of these variants ends with a many-to-one classification per message, while the CEI model ends with a sequence of classifications.
> Experiment
> We explored three types of models (RBF SVM, Linear SVM, and Random Forest Classifier) which have previously been shown empirically useful for the language analysis in social media. We filtered out low frequency Word Pairs features as they tend to be noisy and sparse BIBREF9 . Then, we conducted univariate feature selection to restrict all remaining features to those showing at least a small relationship with the outcome. Specifically, we keep all features passing a family-wise error rate of $\alpha = 60$ with the given outcome. After comparing the performance of the optimized version of each model, we also conducted a feature ablation test on the best model in order to see how much each feature contributes to the causality prediction.
> We used bidirectional LSTMs for causality classification and causal explanation identification since the discourse arguments for causal explanation can show up either before and after the effected events or results and we want our model to be optimized for both cases. However, there is a risk of overfitting due to the dataset which is relatively small for the high complexity of the model, so we added a dropout layer (p=0.3) between the Word-level LSTM and the DA-level LSTM.
> For tuning our model, we explore the dimensionality of word vector and LSTM hidden state vectors of discourse arguments of 25, 50, 100, and 200 as pretrained GLOVE vectors were trained in this setting. For optimization, we used Stochastic Gradient Descent (SGD) and Adam BIBREF23 with learning rates 0.01 and 0.001.
> We ignore missing word embeddings because our dataset is quite small for retraining new word embeddings. However, if embeddings are extracted as separate discourse arguments, we used the average of all vectors of all discourse arguments in that message. Average embeddings have performed well for representing text sequences in other tasks BIBREF5 .
> We first use state-of-the-art PDTB taggers for our baseline BIBREF13 , BIBREF12 for the evaluation of the causality prediction of our models ( BIBREF12 requires sentences extracted from the text as its input, so we used our parser to extract sentences from the message). Then, we compare how models work for each task and disassembled them to inspect how each part of the models can affect their final prediction performances. We conducted McNemar's test to determine whether the performance differences are statistically significant at $p &lt; .05$ .
> Results
> We investigated various models for both causality detection and explanation identification. Based on their performances on the task, we analyzed the relationships between the types of models and the tasks, and scrutinized further for the best performing models. For performance analysis, we reported weighted F1 of classes.
> Causality Prediction
> In order to classify whether a message contains causal relation, we compared off-the-shelf PDTB parsers, linear SVM, RBF SVM, Random forest and LSTM classifiers. The off-the-shelf parsers achieved the lowest accuracies ( BIBREF12 and BIBREF13 in Table 3 ). This result can be expected since 1) these models were trained with news articles and 2) they are trained for all possible discourse relations in addition to causal relations (e.g., contrast, condition, etc). Among our suggested models, SVM and random forest classifier performed better than LSTM and, in the general trend, the more complex the models were, the worse they performed. This suggests that the models with more direct and simpler learning methods with features might classify the causality messages better than the ones more optimized for capturing distributional information or non-linear relationships of features.
> Table 4 shows the results of a feature ablation test to see how each feature contributes to causality classification performance of the linear SVM classifier. POS tags caused the largest drop in F1. We suspect POS tags played a unique role because discourse connectives can have various surface forms (e.g., because, cuz, bcuz, etc) but still the same POS tag `P'. Also POS tags can capture the occurrences of modal verbs, a feature previously found to be very useful for detecting similar discourse relations BIBREF9 . N-gram features caused 0.022 F1 drop while sentiment tags did not affect the model when removed. Unlike the previous work where First-Last, First3 and Word pairs tended to gain a large F1 increase for multiclass discourse relation prediction, in our case, they did not affect the prediction performance compared to other feature types such as POS tags or N-grams.
> Causal Explanation Identification
> In this task, the model identifies causal explanations given the discourse arguments of the causality message. We explored over the same models as those we used for causality (sans the output layer), and found the almost opposite trend of performances (see Table 5 ). The Linear SVM obtained lowest F1 while the LSTM model made the best identification performance. As opposed to the simple binary classification of the causality messages, in order to detect causal explanation, it is more beneficial to consider the relation across discourse arguments of the whole message and implicit distributional representation due to the implicit causal relations between two distant arguments.
> Architectural Variants
> For causality prediction, we experimented with only word tokens in the whole message without help of Word-level LSTM layer (Word LSTM), and F1 dropped by 0.064 (CP in Table 6 ). Also, when we used the average of the sequence of word embeddings of each discourse argument as an input to the DA-level LSTM and it caused F1 drop of 0.073. This suggests that the information gained from both the interaction of words in and in between discourse arguments help when the model utilizes the distributional representation of the texts.
> For causal explanation identification, in order to test how the LSTM classifier

</details>

<a name="source-3"></a>

<details><summary>Source passage 3 of 3</summary>

> works without its capability of capturing the relations between discourse arguments, we removed DA-level LSTM layer and ran the LSTM directly on the word embedding sequence for each discourse argument for classifying whether the argument is causal explanation, and the model had 0.061 F1 drop (Word LSTM in CEI in Table 6 ). Also, when we ran DA-level LSTM on the average vectors of the word sequences of each discourse argument of messages, F1 decreased to 0.818. This follows the similar pattern observed from other types of models performances (i.e., SVMs and Random Forest classifiers) that the models with higher complexity for capturing the interaction of discourse arguments tend to identify causal explanation with the higher accuracies.
> For CEI task, we found that when the model ran on the sequence representation of discourse argument (DA AVG LSTM), its performance was higher than the plain sequence of word embeddings (Word LSTM). Finally, in both subtasks, when the models ran on both Word-level and DA-Level (Full LSTM), they obtained the highest performance.
> Complete Pipeline
> Evaluations thus far zeroed-in on each subtask of causal explanation analysis (i.e. CEI only focused on data already identified to contain causal explanations). Here, we seek to evaluate the complete pipeline of CP and CEI, starting from all of test data (those or without causality) and evaluating the final accuracy of CEI predictions. This is intended to evaluate CEI performance under an applied setting where one does not already know whether a document has a causal explanation.
> There are several approaches we could take to perform CEI starting from unannotated data. We could simply run CEI prediction by itself (CEI Only) or the pipeline of CP first and then only run CEI on documents predicted as causal (CP + CEI). Further, the CEI model could be trained only on those documents annotated causal (as was done in the previous experiments) or on all training documents including many that are not causal.
> Table 7 show results varying the pipeline and how CEI was trained. Though all setups performed decent ( $F1 &gt; 0.81$ ) we see that the pipelined approach, first predicting causality (with the linear SVM) and then predicting causal explanations only for those with marked causal (CP + CEI $_{causal}$ ) yielded the strongest results. This also utilized the CEI model only trained on those annotated causal. Besides performance, an added benefit from this two step approach is that the CP step is less computational intensive of the CEI step and approximately 2/3 of documents will never need the CEI step applied.
> We had an inevitable limitation on the size of our dataset, since there is no other causality dataset over social media and the annotation required an intensive iterative process. This might have limited performances of more complex models, but considering the processing time and the computation load, the combination of the linear model and the RNN-based model of our pipeline obtained both the high performance and efficiency for the practical applications to downstream tasks. In other words, it's possible the linear model will not perform as well if the training size is increased substantially. However, a linear model could still be used to do a first-pass, computationally efficient labeling, in order to shortlist social media posts for further labeling from an LSTM or more complex model.
> Exploration
> Here, we explore the use of causal explanation analysis for downstream tasks. First we look at the relationship between use of causal explanation and one's demographics: age and gender. Then, we consider their use in sentiment analysis for extracting the causes of polarity ratings. Research involving human subjects was approved by the University of Pennsylvania Institutional Review Board.
> Conclusion
> We developed a pipeline for causal explanation analysis over social media text, including both causality prediction and causal explanation identification. We examined a variety of model types and RNN architectures for each part of the pipeline, finding an SVM best for causality prediction and a hierarchy of BiLSTMs for causal explanation identification, suggesting the later task relies more heavily on sequential information. In fact, we found replacing either layer of the hierarchical LSTM architecture (the word-level or the DA-level) with a an equivalent “bag of features” approach resulted in reduced accuracy. Results of our whole pipeline of causal explanation analysis were found quite strong, achieving an $F1=0.868$ at identifying discourse arguments that are causal explanations.
> Finally, we demonstrated use of our models in applications, finding associations between demographics and rate of mentioning causal explanations, as well as showing differences in the top words predictive of negative ratings in Yelp reviews. Utilization of discourse structure in social media analysis has been a largely untapped area of exploration, perhaps due to its perceived difficulty. We hope the strong results of causal explanation identification here leads to the integration of more syntax and deeper semantics into social media analyses and ultimately enables new applications beyond the current state of the art.
> Acknowledgments
> This work was supported, in part, by a grant from the Templeton Religion Trust (ID #TRT0048). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript. We also thank Laura Smith, Yiyi Chen, Greta Jawel and Vanessa Hernandez for their work in identifying causal explanations.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

> .3) between the Word-level LSTM and the DA-level LSTM.
> For tuning our model, we explore the dimensionality of word vector and LSTM hidden state vectors of discourse arguments of 25, 50, 100, and 200 as pretrained GLOVE vectors were trained in this setting. For optimization, we used Stochastic Gradient Descent (SGD) and Adam BIBREF23 with learning rates 0.01 and 0.001.
> We ignore missing word embeddings because our dataset is quite small for retraining new word embeddings. However, if embeddings are extracted as separate discourse arguments, we used the average of all vectors of all discourse arguments in that message. Average embeddings have performed well for representing text sequences in other tasks BIBREF5 .
> We first use state-of-the-art PDTB taggers for our baseline BIBREF13 , BIBREF12 for the evaluation of the causality prediction of our models ( BIBREF12 requires sentences extracted from the text as its input, so we used our parser to extract sentences from the message). Then, we compare how models work for each task and disassembled them to inspect how each part of the models can affect their final prediction performances. We conducted McNemar's test to determine whether the performance differences are statistically significant at $p &lt; .05$ .
> Results
> We investigated various models for both causality detection and explanation identification. Based on their performances on the task, we analyzed the relationships between the types of models and the tasks, and scrutinized further for the best performing models. For performance analysis, we reported weighted F1 of classes.
> Causality Prediction
> In order to classify whether a message contains causal relation, we compared off-the-shelf PDTB parsers, linear SVM, RBF SVM, Random forest and LSTM classifiers. The off-the-shelf parsers achieved the lowest accuracies ( BIBREF12 and BIBREF13 in Table 3 ). This result can be expected since 1) these models were trained with news articles and 2) they are trained for all possible discourse relations in addition to causal relations (e.g., contrast, condition, etc). Among our suggested models, SVM and random forest classifier performed better than LSTM and, in the general trend, the more complex the models were, the worse they performed. This suggests that the models with more direct and simpler learning methods with features might classify the causality messages better than the ones more optimized for capturing distributional information or non-linear relationships of features.
> Table 4 shows the results of a feature ablation test to see how each feature contributes to causality classification performance of the linear SVM classifier. POS tags caused the largest drop in F1. We suspect POS tags played a unique role because discourse connectives can have various surface forms (e.g., because, cuz, bcuz, etc) but still the same POS tag `P'. Also POS tags can capture the occurrences of modal verbs, a feature previously found to be very useful for detecting similar discourse relations BIBREF9 . N-gram features caused 0.022 F1 drop while sentiment tags did not affect the model when removed. Unlike the previous work where First-Last, First3 and Word pairs tended to gain a large F1 increase for multiclass discourse relation prediction, in our case, they did not affect the prediction performance compared to other feature types such as POS tags or N-grams.
> Causal Explanation Identification
> In this task, the model identifies causal explanations given the discourse arguments of the causality message. We explored over the same models as those we used for causality (sans the output layer), and found the almost opposite trend of performances (see Table 5 ). The Linear SVM obtained lowest F1 while the LSTM model made the best identification performance. As opposed to the simple binary classification of the causality messages, in order to detect causal explanation, it is more beneficial to consider the relation across discourse arguments of the whole message and implicit distributional representation due to the implicit causal relations between two distant arguments.
> Architectural Variants
> For causality prediction, we experimented with only word tokens in the whole message without help of Word-level LSTM layer (Word LSTM), and F1 dropped by 0.064 (CP in Table 6 ). Also, when we used the average of the sequence of word embeddings of each discourse argument as an input to the DA-level LSTM and it caused F1 drop of 0.073. This suggests that the information gained from both the interaction of words in and in between discourse arguments help when the model utilizes the distributional representation of the texts.
> For causal explanation identification, in order to test how the LSTM classifier works without its capability of capturing the relations between discourse arguments, we removed DA-level LSTM layer and ran the LSTM directly on the word embedding sequence for each discourse argument for classifying whether the argument is causal explanation, and the model had 0.061 F1 drop (Word LSTM in CEI in Table 6 ). Also, when we ran DA-level LSTM on the average vectors of the word sequences of each discourse argument of messages, F1 decreased to 0.818. This follows the similar pattern observed from other types of models performances (i.e., SVMs and Random Forest classifiers) that the models with higher complexity for capturing the interaction of discourse arguments tend to identify causal explanation with the higher accuracies.
> For CEI task, we found that when the model ran on the sequence representation of discourse argument (DA AVG LSTM), its performance was higher than the plain sequence of word embeddings (Word LSTM). Finally, in both subtasks, when the models ran on both Word-level and DA-Level (Full LSTM), they obtained the highest performance.
> Complete Pipeline
> Evaluations thus far zeroed-in on each subtask of causal explanation analysis (i.e. CEI only focused on data already identified to contain causal explanations). Here, we seek to evaluate the complete pipeline of CP and CEI, starting from all of test data (those or without causality) and evaluating the final accuracy of CEI predictions. This is intended to evaluate CEI performance under an applied setting where one does not already know whether a document has a causal explanation.
> There are several approaches we could take to perform CEI starting from unannotated data. We could simply run CEI prediction by itself (CEI Only) or the pipeline of CP first and then only run CEI on documents predicted as causal (CP + CEI). Further, the CEI model could be trained only on those documents annotated causal (as was done in the previous experiments) or on all training documents including many that are not causal.
> Table 7 show results varying the pipeline and how CEI was trained. Though all setups performed decent ( $F1 &gt; 0.81$ ) we see that the pipelined approach, first predicting causality (with the linear SVM) and then predicting causal explanations only for those with marked causal (CP + CEI $_{causal}$ ) yielded the strongest results. This also utilized the CEI model only trained on those annotated causal. Besides performance, an added benefit from this two step approach is that the CP step is less computational intensive of the CEI step and approximately 2/3 of documents will never need the CEI step applied.
> We had an inevitable limitation on the size of our dataset, since there is no other causality dataset over social media and the annotation required an intensive iterative process. This might have limited performances of more complex models, but considering the processing time and the computation load, the combination of the linear model and the RNN-based model of our pipeline obtained both the high performance and efficiency for the practical applications to downstream tasks. In other words, it's possible the linear model will not perform as well if the training size is increased substantially. However, a linear model could still be used to do a first-pass, computationally efficient labeling, in order to shortlist social media posts for further labeling from an LSTM or more complex model.
> Exploration
> Here, we explore the use of causal explanation analysis for downstream tasks. First we look at the relationship between use of causal explanation and one's demographics: age and gender. Then, we consider their use in sentiment analysis for extracting the causes of polarity ratings. Research involving human subjects was approved by the University of Pennsylvania Institutional Review Board.
> Conclusion
> We developed a pipeline for causal explanation analysis over social media text, including both causality prediction and causal explanation identification. We examined a variety of model types and RNN architectures for each part of the pipeline, finding an SVM best for causality prediction and a hierarchy of BiLSTMs for causal explanation identification, suggesting the later task relies more heavily on sequential information. In fact, we found replacing either layer of the hierarchical LSTM architecture (the word-level or the DA-level) with a an equivalent “bag of features” approach resulted in reduced accuracy. Results of our whole pipeline of causal explanation analysis were found quite strong, achieving an $F1=0.868$ at identifying discourse arguments that are causal explanations.
> Finally, we demonstrated use of our models in applications, finding associations between demographics and rate of mentioning causal explanations, as well as showing differences in the top words predictive of negative ratings in Yelp reviews. Utilization of discourse structure in social media analysis has been a largely untapped area of exploration, perhaps due to its perceived difficulty. We hope the strong results of causal explanation identification here leads to the integration of more syntax and deeper semantics into social media analyses and ultimately enables new applications beyond the current state of the art.
> Acknowledgments
> This work was supported, in part, by a grant from the Templeton Religion Trust (ID #TRT0048). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript. We also thank Laura Smith, Yiyi Chen, Greta Jawel and Vanessa Hernandez for their work in identifying causal explanations.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 3

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 559 stored tokens · 0 repairs · accepted</summary>

> - Causal explanations in social media reflect personality traits: pessimistic (e.g., "failed because I always have bugs") vs. optimistic (e.g., "failed because I barely worked on code").
> - Strong negative correlation with depression, passivity, hostility; positive with life satisfaction, quality of life, and longevity.
> - Causal explanations enable downstream applications: tracking beliefs (climate, autism), extracting scientific knowledge (e.g., gravity causes motion), detecting blame/praise in reviews.
> - Key challenges in social media: ungrammatical text, implicit causality (no "because"), abbreviations (e.g., "cuz", "bcuz"), lack of discourse markers.
> - Traditional models (SVM, bag-of-words, POS, n-grams) fail to segment text into meaningful discourse units or capture relational structure.
> - End-to-end discourse parsers trained on newswire (e.g., WSJ) perform poorly on social media due to structural and linguistic differences.
> - Proposed tasks: (1) causality prediction (presence of causal link), (2) causal explanation identification (specific phrases indicating cause).
> - Models evaluated: SVM, random forest, LSTM. SVM and random forest outperform LSTM for causality prediction; LSTM superior for causal explanation identification.
> - RNNs (especially bidirectional LSTM) capture latent discourse relations between distant arguments, effective for complex causal structures.
> - Methodology: based on PDTB-style parsing—explicit relations use connectives; implicit relations use adjacent sentences as candidates.
> - Dataset: 3,268 Facebook status updates; 1,598 labeled for causality (κ = 0.61, majority vote gold standard).
> - Annotation: for each causality message, identify text spans that constitute causal explanations.
> - Split: 80% training, 10% hyperparameter tuning, 10% evaluation.
> - Gold standard for causal explanation: discourse arguments covering annotated spans.
> - Contributions: (1) models for causality prediction and explanation identification, (2) model comparison showing feature-based models best for causality, RNNs for explanation, (3) performance analysis of architecture/classifier, (4) downstream applications, (5) release of anonymized Facebook causality dataset.
> - Related work: PDTB and RST DT used in newswire parsing; limited success in social media due to domain mismatch and hand-crafted rules.
> - Avoided hand-crafted rules; used social-media-pretrained features directly trained on tweets.
> - RNNs show advantage in downstream tasks when discourse structure is leveraged, but simpler models (SVM, logistic regression) perform best in social media categorization.

</details>

<details><summary>JSON notebook · 400 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "applications": "Used for detecting optimism/pessimism, tracking societal beliefs (e.g., climate change), extracting scientific processes (e.g., gravity causes motion), and identifying blame/praise in reviews.",
  "causal_explanations": "Explanations of events in life, such as 'my parser failed because I always have bugs', reflect pessimistic beliefs (pervasive causes), while 'because I barely worked on the code' signals optimism (short-lived causes).",
  "challenges_in_social_media": "Ungrammatical text, implicit causality without markers like 'because', abbreviations (e.g., 'cuz'), and lack of clear discourse units hinder traditional parsing.",
  "contributions": [
    "Proposed models for causality prediction and causal explanation identification",
    "Evaluated diverse models showing feature-based models best for causality prediction, RNNs superior for explanation identification",
    "Performance analysis of pipeline and classifier structures",
    "Exploration of downstream applications",
    "Released anonymized Facebook dataset with models"
  ],
  "dataset": "Anonymized Facebook dataset of 3,268 status updates; 1,598 labeled for causality (κ=0.61), with majority vote as gold standard; 80% training, 10% tuning, 10% evaluation.",
  "methodology": "PDTB-style parsing: explicit relations use connectives; implicit relations use adjacent sentences as discourse arguments. RNN-based model (bidirectional LSTM) captures latent causal structures.",
  "model_approaches": "Traditional models (SVM, random forest) outperform LSTM for causality prediction; LSTM excels at identifying causal explanation spans.",
  "psychological_impact": "Causal explanatory style is negatively linked to depression, passivity, and hostility, and positively linked to life satisfaction, quality of life, and longevity.",
  "related_work": "Existing discourse parsers (PDTB, RST) use newswire data; few apply to social media. Prior work used pretrained models or hand-crafted rules, which limited performance or coverage."
}
~~~~

</details>

### Update 2 of 3

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 1,004 stored tokens · 0 repairs · accepted</summary>

> - Causal explanations in social media reflect personality: pessimistic ("failed because I always have bugs") vs. optimistic ("failed because I barely worked on code").
> - Strong negative correlation with depression, passivity, hostility; positive with life satisfaction, quality of life, longevity.
> - Causal explanations enable applications: belief tracking (climate, autism), scientific knowledge extraction (e.g., gravity causes motion), blame/praise detection.
> - Key challenges: ungrammatical text, implicit causality (no "because"), abbreviations ("cuz", "bcuz"), lack of discourse markers.
> - Traditional models (SVM, bag-of-words, POS, n-grams) fail to segment discourse or capture relational structure.
> - End-to-end parsers (e.g., WSJ newswire) underperform on social media due to domain mismatch.
> - Proposed tasks: (1) causality prediction (presence of causal link), (2) causal explanation identification (specific causal phrases).
> - Models: SVM, random forest, LSTM. SVM and random forest outperform LSTM for causality prediction; LSTM superior for explanation identification.
> - RNNs (bidirectional LSTM) capture latent discourse relations across distant arguments, effective for complex causality.
> - Methodology: PDTB-style parsing—explicit relations via connectives; implicit via adjacent sentences.
> - Dataset: 3,268 Facebook status updates; 1,598 labeled for causality (κ = 0.61, majority vote gold standard).
> - Annotation: identify text spans constituting causal explanations.
> - Split: 80% training, 10% tuning, 10% evaluation.
> - Gold standard: discourse arguments covering annotated spans.
> - Contributions: (1) models for causality prediction and explanation, (2) model comparison (feature-based best for causality, RNNs for explanation), (3) performance analysis, (4) downstream applications, (5) release of anonymized Facebook dataset.
> - Related work: PDTB/RST DT used in newswire; limited success in social media due to domain mismatch and hand-crafted rules.
> - Avoided hand-crafted rules; used social-media-pretrained features (tweets).
> - Simpler models (SVM, logistic regression) outperform RNNs in social media categorization.
>
> Pipeline:
> - Use Tweebo parser to extract syntactic features; demarcate sentences via punctuation and periods.
> - Identify discourse connectives (PDTB-defined) and tweet POS tags; verify via dependency parsing (verb phrases before/after).
> - Treat emojis as separate discourse arguments (e.g., “:(” in “My test result... :(” signals sadness caused by result).
>
> Features:
> - N-gram, character N-gram, tweet POS, sentiment tags, average word length, word count.
> - First-Last, First3 (first/last and first three words of two arguments), Word Pairs (cross-product of words).
> - Filter low-frequency Word Pairs; univariate selection (FWE α = 60).
>
> Embeddings:
> - GLOVE (Twitter-trained) for tokens; Word-level LSTM: concatenate forward ($\overrightarrow{h}$) and backward ($\overleftarrow{h}$) hidden states → $DA = [\overrightarrow{h};\overleftarrow{h}]$.
> - Feed $DA$ sequence to DA-level LSTM for final prediction; add dropout (p=0.3) to prevent overfitting.
>
> Architectural variants:
> - Word LSTM: input all word embeddings to BiLSTM → F1 drops 0.064 (CP).
> - DA AVG LSTM: average embeddings per discourse argument → F1 drops 0.073 (CP).
> - Both variants underperform full model, showing value of intra-argument and inter-argument interactions.
>
> Results:
> - Causality prediction: off-the-shelf PDTB parsers worst (news-trained, multi-relational). SVM and random forest best; LSTM worse.
> - POS tags cause largest F1 drop; N-grams drop 0.022; sentiment tags neutral. First-Last/First3/Word Pairs ineffective.
> - Causal explanation identification: LSTM best; SVM worst. Requires modeling across discourse arguments and implicit relations.
> - McNemar’s test confirms statistical significance (p &lt; 0.05) for performance differences.
> - Optimal features: word-level interactions, discourse structure, embeddings.
> - Dropout and embedding dimension tuning (25, 50, 100, 200) used; SGD/Adam with lr 0.01/0.001.
> - Missing embeddings ignored; average embeddings used for discourse arguments when missing.

</details>

<details><summary>JSON notebook · 380 stored tokens · 2 repairs · accepted</summary>

~~~~json
{
  "applications": "Detect optimism/pessimism, track societal beliefs, extract scientific processes, identify blame/praise",
  "causal_explanations": "Pessimistic: 'failed because I always have bugs'; optimistic: 'because I barely worked on code'",
  "challenges": "Ungrammatical text, implicit causality, abbreviations (e.g., 'cuz'), no clear discourse units",
  "dataset": "3,268 Facebook status updates; 1,598 labeled (κ=0.61); 80% train, 10% tune, 10% eval",
  "methodology": "PDTB-style: connectives for explicit, adjacent sentences for implicit. Sentences split by punctuation. Discourse connectives checked with verb phrases before/after. Emojis treated as separate arguments",
  "model_approaches": "SVM and random forest best for causality; LSTM best for explanation. Features: N-grams, POS, sentiment, word counts, average length. First-Last, First3, Word Pairs capture argument interactions. GLOVE embeddings. Word-level LSTM: DA = [h→; h←]. DA-level LSTM for final prediction. Dropout (p=0.3). Variants: Word LSTM, DA AVG LSTM",
  "performance": "SVM/random forest > LSTM for causality; LSTM > SVM for explanation. POS tags most impactful. First-Last, First3, Word Pairs not significant. LSTMs improve over baselines. Variants reduce F1 by 0.064 and 0.073",
  "psychological_impact": "Causal style linked to lower depression, passivity, hostility; higher life satisfaction, quality of life, longevity",
  "related_work": "PDTB, RST use newswire; few adapted to social media. Prior work used pretrained models or hand-crafted rules"
}
~~~~

</details>

### Update 3 of 3

[Source passage 3](#source-3)

<details><summary>Bullet notebook · 1,057 stored tokens · 0 repairs · accepted</summary>

> - Causal explanations in social media reflect personality: pessimistic ("failed because I always have bugs") vs. optimistic ("failed because I barely worked on code").
> - Strong negative correlation with depression, passivity, hostility; positive with life satisfaction, quality of life, longevity.
> - Causal explanations enable applications: belief tracking (climate, autism), scientific knowledge extraction (e.g., gravity causes motion), blame/praise detection.
> - Key challenges: ungrammatical text, implicit causality (no "because"), abbreviations ("cuz", "bcuz"), lack of discourse markers.
> - Traditional models (SVM, bag-of-words, POS, n-grams) fail to segment discourse or capture relational structure.
> - End-to-end parsers (e.g., WSJ newswire) underperform on social media due to domain mismatch.
> - Proposed tasks: (1) causality prediction (presence of causal link), (2) causal explanation identification (specific causal phrases).
> - Models: SVM, random forest, LSTM. SVM and random forest best for causality prediction; LSTM superior for explanation identification.
> - RNNs (bidirectional LSTM) capture latent discourse relations across distant arguments, effective for complex causality.
> - Methodology: PDTB-style parsing—explicit relations via connectives; implicit via adjacent sentences.
> - Dataset: 3,268 Facebook status updates; 1,598 labeled for causality (κ = 0.61, majority vote gold standard).
> - Annotation: identify text spans constituting causal explanations.
> - Split: 80% training, 10% tuning, 10% evaluation.
> - Gold standard: discourse arguments covering annotated spans.
> - Contributions: (1) models for causality prediction and explanation, (2) model comparison (feature-based best for causality, RNNs for explanation), (3) performance analysis, (4) downstream applications, (5) release of anonymized Facebook dataset.
> - Related work: PDTB/RST DT used in newswire; limited success in social media due to domain mismatch and hand-crafted rules.
> - Avoided hand-crafted rules; used social-media-pretrained features (tweets).
> - Simpler models (SVM, logistic regression) outperform RNNs in social media categorization.
>
> Pipeline:
> - Use Tweebo parser to extract syntactic features; demarcate sentences via punctuation and periods.
> - Identify discourse connectives (PDTB-defined) and tweet POS tags; verify via dependency parsing (verb phrases before/after).
> - Treat emojis as separate discourse arguments (e.g., “:(” in “My test result... :(” signals sadness caused by result).
>
> Features:
> - N-gram, character N-gram, tweet POS, sentiment tags, average word length, word count.
> - First-Last, First3 (first/last and first three words of two arguments), Word Pairs (cross-product of words).
> - Filter low-frequency Word Pairs; univariate selection (FWE α = 60).
>
> Embeddings:
> - GLOVE (Twitter-trained) for tokens; Word-level LSTM: concatenate forward ($\overrightarrow{h}$) and backward ($\overleftarrow{h}$) hidden states → $DA = [\overrightarrow{h};\overleftarrow{h}]$.
> - Feed $DA$ sequence to DA-level LSTM for final prediction; add dropout (p=0.3) to prevent overfitting.
>
> Architectural variants:
> - Word LSTM: input all word embeddings to BiLSTM → F1 drops 0.064 (CP).
> - DA AVG LSTM: average embeddings per discourse argument → F1 drops 0.073 (CP).
> - Both underperform full model; full hierarchical LSTM (Word + DA) achieves highest F1.
>
> Results:
> - Causality prediction: SVM and random forest best; LSTM worse; POS tags cause largest F1 drop.
> - Causal explanation identification: LSTM best; SVM worst; requires modeling across discourse arguments.
> - Full hierarchical LSTM (Word + DA) yields highest F1 (0.868) in complete pipeline.
> - DA-level LSTM outperforms Word LSTM and DA AVG LSTM in CEI.
> - Pipeline performance: CP + CEI (on causal-only documents) achieves best F1 (0.868), with 2/3 of posts skipped.
> - Linear SVM for CP step enables efficient first-pass filtering; reduces computational load.
> - CEI trained only on causal documents performs better than on all data.
> - Demographics: age and gender correlate with causal explanation frequency.
> - Downstream: causal explanations help extract causes of sentiment (e.g., negative ratings in Yelp).
> - RNNs critical for capturing discourse structure; simpler models insufficient for complex relations.
> - Limited dataset size and annotation effort constrain model performance, but pipeline remains efficient and practical.
> - Strong results support integrating syntax and semantics into social media analysis for new applications.

</details>

<details><summary>JSON notebook · 553 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "applications": "Detect optimism/pessimism, track societal beliefs, extract scientific processes, identify blame/praise; apply to downstream tasks like sentiment analysis and demographic studies",
  "causal_explanations": "Pessimistic: 'failed because I always have bugs'; optimistic: 'because I barely worked on code'; identified via discourse argument structure",
  "challenges": "Ungrammatical text, implicit causality, abbreviations (e.g., 'cuz'), no clear discourse units; limited dataset due to annotation intensity",
  "conclusion": "Strong pipeline performance (F1=0.868); hierarchical BiLSTM essential for explanation; discourse structure unlocks new social media analysis applications",
  "dataset": "3,268 Facebook status updates; 1,598 labeled (κ=0.61); 80% train, 10% tune, 10% eval; pipeline tested on full test set including non-causal posts",
  "downstream_applications": "Demographics (age/gender) linked to causal explanation use; differences in top words for negative Yelp reviews; enables deeper sentiment and belief analysis",
  "limitations": "Small dataset due to intensive annotation; complex models may underperform; linear model may not scale with larger data",
  "methodology": "PDTB-style: connectives for explicit, adjacent sentences for implicit; sentences split by punctuation; connectives checked with verb phrases; emojis as separate arguments; full pipeline: first predict causality (linear SVM), then apply CEI only to causal posts",
  "model_approaches": "SVM best for causality prediction; hierarchical BiLSTM for causal explanation; Word-level LSTM (DA = [h→; h←]); DA-level LSTM on average vectors; removing DA-level layer reduces F1 by 0.061; DA AVG LSTM outperforms Word LSTM; full hierarchy (Word + DA) achieves highest F1",
  "performance": "SVM > LSTM for causality; BiLSTM hierarchy best for explanation; F1 = 0.868 for full pipeline; CP + CEI on causal posts yields strongest results (F1 > 0.81); linear SVM first pass reduces computational load by ~2/3",
  "pipeline_findings": "CP + CEI (causal only) outperforms CEI only or CEI on all data; SVM first pass efficient and scalable; reduces need for CEI by ~2/3; linear model effective for initial screening",
  "psychological_impact": "Causal style linked to lower depression, passivity, hostility; higher life satisfaction, quality of life, longevity",
  "related_work": "PDTB, RST use newswire; few adapted to social media; prior work used pretrained models or hand-crafted rules"
}
~~~~

</details>
