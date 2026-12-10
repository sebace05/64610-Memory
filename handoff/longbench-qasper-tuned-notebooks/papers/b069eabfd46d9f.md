# QASPER paper 1809.01202

Public block 6 · 3 source chunks · [Exact data and annotations](b069eabfd46d9f.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/b069eabfd46d9f.md)

## Questions

<a name="q-b80ef6cf65d0728f2a3a6c812d50121f97dc555c71d8871d"></a>

### What types of social media did they consider?

Question ID `b80ef6cf65d0728f2a3a6c812d50121f97dc555c71d8871d`

<details><summary>References and reader answers</summary>

**Accepted references**

- Facebook status update messages
- Facebook status update messages

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | Facebook status updates | 57.14 |
| 512 original reader, JSON | Facebook | 40.00 |
| 1,024 original reader, paragraphs | Facebook status updates | 57.14 |
| 1,024 original reader, JSON | Facebook | 40.00 |
| 2,048 original reader, paragraphs | unanswerable | 0.00 |
| 2,048 original reader, JSON | Facebook | 40.00 |
| 1,024 selected reader, paragraphs | Facebook status updates | 57.14 |
| 1,024 selected reader, JSON | Facebook | 40.00 |
| Full paper, 1024 reader | Facebook | 40.00 |
| Full paper, 1024 selected reader | Facebook | 40.00 |
| Full paper, 2048 reader | Facebook | 40.00 |
| Full paper, 512 reader | Facebook | 40.00 |
| Full paper, stock reader | Facebook status updates. | 57.14 |
| stock recent text | unanswerable | 0.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Facebook status updates | 57.14 |
| stock json | Facebook status updates | 57.14 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We created our own causal explanation dataset by collecting 3,268 random Facebook status update messages. Three well-trained annotators manually labeled whether or not each message contains the causal explanation and obtained 1,598 causality messages with substantial agreement ( $\kappa =0.61$ ). We used the majority vote for our gold standard. Then, on each causality message, annotators identified which text spans are causal explanations.

**Annotation 2** · text

> We created our own causal explanation dataset by collecting 3,268 random Facebook status update messages. Three well-trained annotators manually labeled whether or not each message contains the causal explanation and obtained 1,598 causality messages with substantial agreement ( $\kappa =0.61$ ). We used the majority vote for our gold standard. Then, on each causality message, annotators identified which text spans are causal explanations.

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 444 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute causes to events—are central to understanding personality and behavior. Psychologists link pessimistic explanatory styles, like blaming persistent flaws, to depression and hostility, while optimistic styles, such as attributing failure to temporary causes, correlate with better life satisfaction and longer lifespan. In social media, such explanations appear in everyday language, like “My parser failed because I always have bugs” (pessimistic) versus “My parser failed because I barely worked on the code” (optimistic). These patterns reveal underlying beliefs about control and responsibility.
>
> Detecting such explanations in unstructured social media text is challenging due to informal language, abbreviations, and missing discourse markers like “because.” Traditional models such as SVMs or bag-of-words fail to segment text into meaningful discourse units or capture implicit causal links. Even end-to-end discourse parsers trained on formal newswire texts struggle with social media’s ungrammatical and varied expressions.
>
> To address these issues, this work introduces two tasks: causality prediction (detecting if a causal link exists) and causal explanation identification (pinpointing the specific phrases that explain it). A novel, anonymized Facebook dataset of 3,268 status updates was created, with 1,598 labeled for causality (κ = 0.61) and detailed annotations of causal spans. The dataset was split into 80% training, 10% tuning, and 10% evaluation.
>
> The study evaluates multiple models: feature-based approaches (SVM, random forest) and RNN-based models. Results show SVM and random forest outperform LSTM for causality prediction, likely due to their simplicity and effectiveness with social media features. However, LSTM excels at identifying specific causal explanation phrases, capturing nuanced, latent relationships between distant discourse elements. This makes RNNs particularly effective for pinpointing explanatory text.
>
> The work also explores downstream applications: tracking public beliefs on issues like climate change, extracting scientific processes from non-fiction, and detecting blame or praise in reviews. A key contribution is the release of a social media-specific dataset and models that enable scalable, automated analysis of causal reasoning in real-world text.

</details>

<details><summary>512 tokens · JSON · 391 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Used for detecting optimism/pessimism, tracking societal beliefs (e.g., climate change), extracting scientific knowledge (e.g., gravity causes motion), and identifying blame/praise in reviews.",
  "causal_explanations": "Explanations of events in life, such as 'my parser failed because I always have bugs', reflect pessimistic beliefs (pervasive causes), while 'because I barely worked on the code' signals optimism (short-lived causes).",
  "challenges": "Social media texts are ungrammatical, lack discourse markers (e.g., 'because'), use abbreviations (e.g., 'cuz'), and have implicit causality, making parsing difficult.",
  "contributions": [
    "Proposed models for causality prediction and causal explanation identification",
    "Evaluated diverse models showing feature-based models best for causality, RNNs for explanation identification",
    "Analyzed pipeline and classifier architecture differences",
    "Explored downstream applications",
    "Released anonymized Facebook causality dataset"
  ],
  "dataset": "Anonymized Facebook dataset of 3,268 status updates; 1,598 labeled for causality (κ=0.61), with majority vote as gold standard; 80% training, 10% tuning, 10% evaluation.",
  "evaluation": "SVM and random forest perform best for causality detection; LSTM superior for causal explanation identification.",
  "model_approach": "Feature-based models (SVM, random forest) outperform RNNs in causality prediction; LSTM-based RNNs excel at identifying causal explanation spans.",
  "psychological_impact": "Causal explanatory style is negatively linked to depression, passivity, and hostility, and positively linked to life satisfaction, quality of life, and longevity.",
  "related_work": "PDTB and RST treebanks focus on newswire; prior social media work uses pretrained models or hand-crafted rules, limiting coverage; this work uses social-media-specific features and avoids manual rules."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 555 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute reasons to events—are central to understanding personality and behavior in social, psychological, and behavioral sciences. Psychologists have found that pessimistic explanatory styles, such as blaming persistent flaws ("My parser failed because I always have bugs"), are linked to depression, passivity, and hostility, while optimistic styles—like attributing failure to temporary causes ("My parser failed because I barely worked on the code")—are tied to higher life satisfaction, quality of life, and longevity. These patterns reveal how people interpret events, shaping their emotional and behavioral outcomes.
>
> In social media, detecting such causal explanations is challenging due to ungrammatical text, implicit relationships, and informal language. Unlike traditional newswire texts used in discourse parsing, social media lacks clear discourse markers like "because" and is filled with abbreviations such as "cuz" or "bcuz." Standard models like SVMs or bag-of-words approaches fail to segment text into meaningful discourse units or capture nuanced relationships. Even when discourse units are identifiable, parsing accuracy drops due to the informal and fragmented nature of social media content.
>
> To address these issues, researchers propose using recursive neural networks (RNNs), particularly bidirectional LSTMs, which can model complex, latent relationships between discourse arguments. While RNNs show promise in capturing structural patterns, this study finds that simpler models like SVMs and random forests outperform LSTMs in detecting the presence of causality. However, RNNs excel at identifying specific causal explanation phrases—such as pinpointing which text spans explain a negative event—making them superior for this more complex subtask.
>
> The work introduces two key contributions: first, models for both causality prediction and causal explanation identification; second, a novel, anonymized dataset of 1,598 Facebook status updates, manually labeled by three annotators with high agreement (κ = 0.61), used to train and evaluate models. The dataset was split into 80% for training, 10% for hyperparameter tuning, and 10% for final evaluation. For the explanation identification task, discourse arguments were extracted and the most relevant ones were selected as the gold standard.
>
> This research also explores broader applications: tracking public beliefs on issues like climate change or autism, extracting scientific processes from non-fiction, and detecting blame or praise in reviews. Unlike prior work that relied on hand-crafted rules or pretrained models from newswire data, this study uses social-media-specific features and avoids manual rule design, improving coverage and applicability. Results show that feature-based models are best for causality detection, while RNNs are more effective for identifying specific causal phrases. The models are released open-source, enabling further research in automated causal reasoning.

</details>

<details><summary>1,024 tokens · JSON · 463 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Causal explanation detection enables tracking of public beliefs (e.g., climate change), extracting scientific knowledge (e.g., gravity causes motion), and detecting blame/praise in reviews.",
  "causal_explanations": "Explanations of events in life, such as why a parser failed, are studied in psychology, economics, and behavioral sciences. Psychologists link pessimistic explanatory styles to depression, passivity, and hostility, and to better life satisfaction and longevity.",
  "challenges": "Social media texts are ungrammatical, lack explicit markers like 'because', use abbreviations (e.g., 'cuz'), and have implicit causality. Traditional models (SVM, bag-of-words) fail to segment text into meaningful discourse units.",
  "contributions": [
    "Proposed models for causality prediction and causal explanation identification",
    "Evaluated diverse models showing feature-based models best for causality prediction and RNNs for explanation identification",
    "Performance analysis of pipeline and classifier structures",
    "Exploration of downstream applications",
    "Released a novel, anonymized Facebook causality dataset with models"
  ],
  "dataset": "A novel, anonymized Facebook dataset of 3,268 status updates; 1,598 contain causal explanations (κ = 0.61). Majority vote used as gold standard. 80% for training, 10% for tuning, 10% for evaluation.",
  "gold_standard": "For causal explanation identification, discourse arguments that best cover the annotated causal span are selected as the gold standard.",
  "model_approach": "The paper proposes two models: (1) feature-based models (SVM, random forest) for causality prediction; (2) RNN-based models (bidirectional LSTM) for causal explanation identification.",
  "optimism_pessimism": "In 'My parser failed because I always have bugs', the cause is seen as pervasive, indicating pessimism. In 'My parser failed because I barely worked on the code', the cause is seen as temporary, indicating optimism.",
  "performance": "SVM and random forest outperform LSTM in causality detection; LSTM outperforms others in identifying causal explanations.",
  "related_work": "PDTB and RST treebanks use newswire data with clear grammar. Prior work on social media used pretrained models or hand-crafted rules, which limited coverage or performance."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 513 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute reasons to events—are central to understanding personality and behavior in social, psychological, and behavioral sciences. Psychologists have found that pessimistic explanatory styles, such as blaming persistent flaws, correlate with depression, passivity, and hostility, while optimistic styles, like attributing failures to temporary causes, link to higher life satisfaction, quality of life, and longevity. These patterns are detectable in everyday language, such as “My parser failed because I always have bugs” (pessimistic) versus “My parser failed because I barely worked on the code” (optimistic).
>
> This paper introduces causal explanation analysis, focusing on two subtasks: detecting the presence of causality and identifying specific explanatory phrases. Challenges include ungrammatical social media text, implicit causal links without markers like “because,” and variations in discourse connectives such as “cuz” or “bcuz.” Traditional models like SVMs or bag-of-words approaches fail to segment text into meaningful discourse units or capture nuanced relationships. Even when discourse is clear, parsing performance drops due to social media’s informal and fragmented nature.
>
> To address these issues, the authors propose a pipeline using recursive neural networks, particularly bidirectional LSTMs, which capture structural and latent relationships between discourse arguments. While RNNs outperform traditional models in identifying causal explanations, simpler models like SVMs and random forests achieve better results in detecting causality. This suggests that feature-based models are more effective for presence detection, while RNNs excel at identifying specific causal phrases.
>
> The study evaluates multiple models, including end-to-end parsers and traditional classifiers, and finds that feature-based models perform best for causality prediction, while RNNs are superior for identifying explanatory text spans. The authors also explore broader applications, such as tracking public beliefs on climate change or autism, extracting scientific knowledge from non-fiction, and detecting blame or praise in reviews.
>
> A novel, anonymized dataset of 3,268 Facebook status updates was created, with 1,598 labeled for causality (κ = 0.61 agreement). Each message was annotated for the presence of causal explanations and the specific text spans involved. The dataset was split into 80% training, 10% hyperparameter tuning, and 10% evaluation. For evaluation, discourse arguments were extracted and aligned with annotated spans to form a gold standard. The work contributes a new dataset, model comparisons, performance analysis, and insights into the practical use of causal explanations in downstream tasks.

</details>

<details><summary>2,048 tokens · JSON · 465 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Causal explanation detection enables downstream tasks like tracking public beliefs (e.g., climate change), extracting scientific knowledge (e.g., gravity causes motion), and detecting blame/praise in reviews.",
  "causal_explanations": "Explanations of events in life, such as why a parser failed, are studied in psychology, economics, and behavioral sciences. A pessimistic explanatory style (e.g., 'My parser failed because I always have bugs') links negative events to pervasive causes, while an optimistic one (e.g., 'My parser failed because I barely worked on the code') attributes failure to short-lived causes.",
  "challenges": "Social media texts are ungrammatical, lack explicit markers (like 'because'), and use abbreviations (e.g., 'cuz'), making causal relation detection difficult. Traditional models (e.g., SVMs with n-grams) fail to segment text into meaningful discourse units.",
  "contributions": [
    "Proposed models for causality prediction and causal explanation identification",
    "Evaluated diverse models showing feature-based models best for causality prediction, RNNs superior for explanation identification",
    "Analyzed pipeline and classifier architecture differences",
    "Explored downstream applications of causal explanations",
    "Released a new Facebook causality dataset with models"
  ],
  "dataset": "A novel, anonymized Facebook dataset of 3,268 status updates was created. 1,598 messages contain causal explanations (κ = 0.61 agreement). 80% for training, 10% for tuning, 10% for evaluation.",
  "gold_standard": "For causality detection, majority vote of annotators is used. For explanation identification, discourse arguments covering the annotated span are selected.",
  "models": "Feature-based models (SVM, random forest) outperform RNNs in causality prediction; bidirectional LSTM excels in identifying causal explanation spans due to its ability to capture latent, long-range relations.",
  "optimism_pessimism": "Causal explanations are used to detect optimism or pessimism in language. Pessimistic explanations involve blaming persistent traits; optimistic ones point to temporary actions.",
  "related_work": "Existing discourse parsers (PDTB, RST) use newswire data. Few studies apply them to social media; prior work used pretrained models or hand-crafted rules, which limited performance or coverage."
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 450 stored · 2 attempt(s) · accepted</summary>

> Causal explanations shape personality and behavior. Pessimistic styles (blaming flaws) link to depression; optimistic ones (temporary causes) link to better life satisfaction and longer lifespan. These appear in social media: “My parser failed because I always have bugs” vs. “I barely worked on the code.” Detecting them in unstructured text is hard due to informal language, abbreviations, and missing markers like “because.”
>
> A dataset of 3,268 Facebook status updates was created, with 1,598 labeled for causality (κ = 0.61) and detailed causal span annotations. Split 80% training, 10% tuning, 10% evaluation.
>
> Models include SVM, random forest, and RNNs. SVM and random forest outperform LSTM in causality prediction, likely due to simplicity and effectiveness with social media features. LSTM excels at identifying specific causal explanation phrases, capturing nuanced, latent relationships between distant discourse elements.
>
> Pipeline uses Tweebo parser to extract sentences and identify discourse connectives via PDTB tags and POS. Verb phrases before/after connectives validate their role. Emojis are treated as separate discourse arguments (e.g., “:(” in “My test result... :(” signals sadness caused by result).
>
> Features include N-grams, character N-grams, sentiment tags, average word length, word count, First-Last, First3, and Word Pairs. POS tags cause largest drop in SVM performance when removed. First-Last and Word Pairs do not significantly boost F1.
>
> GLOVE embeddings (Twitter-trained) are used. Word-level LSTMs compute bidirectional hidden states (DA = [h→; h←]) per discourse argument. These feed into a DA-level LSTM for final prediction. Dropout (p=0.3) prevents overfitting.
>
> For causality, off-the-shelf PDTB parsers perform poorly due to news-based training and broad discourse coverage. SVM and random forest outperform LSTM. For explanation identification, LSTM achieves best performance, capturing cross-argument relations. Full RNN architecture outperforms variants by modeling both internal word interactions and discourse-level connections.

</details>

<details><summary>512 tokens · JSON · 397 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Detect optimism/pessimism, track societal beliefs, extract scientific knowledge, identify blame/praise",
  "architectures": "Full model: Word-level LSTM + DA-level LSTM; variants: Word LSTM (no discourse features), DA AVG LSTM (average embeddings); full model performs best",
  "causal_explanations": "Pessimistic: pervasive causes (e.g., 'always have bugs'); optimistic: short-lived causes (e.g., 'barely worked')",
  "challenges": "Ungrammatical, lacks discourse markers, uses abbreviations, implicit causality",
  "contributions": [
    "Proposed causality and explanation models",
    "Evaluated feature-based and RNN models",
    "Analyzed pipeline and architecture",
    "Released anonymized Facebook dataset"
  ],
  "dataset": "3,268 Facebook status updates; 1,598 labeled (κ=0.61); 80% train, 10% tune, 10% eval",
  "evaluation": "SVM and random forest best for causality; LSTM best for explanation identification",
  "features": "POS tags most impactful; Word Pairs filtered for noise; N-grams and sentiment less critical",
  "model_approach": "Feature-based models (SVM, RF) outperform RNNs in causality; LSTM excels in explanation; use POS, sentiment, N-grams, First-Last, First3, Word Pairs; Word-level LSTM captures token interactions; DA-level LSTM captures discourse relations; dropout (p=0.3) prevents overfitting",
  "psychological_impact": "Negative link to depression, passivity, hostility; positive link to life satisfaction, quality of life, longevity",
  "related_work": "PDTB/RST for newswire; prior social media work uses pretrained models or hand-crafted rules; this work uses social-media-specific features",
  "results": "SVM/RF best for causality; LSTM best for explanation; POS tags cause largest F1 drop; full LSTM captures cross-argument relations"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 705 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute reasons to events—are central to understanding personality and behavior in psychology and social sciences. Pessimistic explanatory styles, such as blaming persistent flaws, are linked to depression and passivity, while optimistic styles, attributing failure to temporary causes, correlate with higher life satisfaction and longevity. In social media, detecting such explanations is difficult due to informal language, abbreviations, and missing discourse markers like "because." Standard models like SVMs or bag-of-words fail to capture nuanced relationships or segment text into meaningful discourse units.
>
> To address these challenges, researchers use social-media-specific features and avoid hand-crafted rules. A pipeline extracts syntactic features using Tweebo parser, demarcates sentences by punctuation, and identifies discourse connectives from PDTB annotations and Tweet POS tags. To distinguish true discourse connectives from simple word pairs, the method checks for verb phrases before and after the connective using dependency parsing. Emojis are treated as separate discourse arguments, as they often convey emotional context critical to causal interpretation—such as sadness in “My test result... :(,” which signals a negative outcome.
>
> Models are trained on a dataset of 1,598 anonymized Facebook status updates, manually labeled with high inter-annotator agreement (κ = 0.61), split 80–10–10 for training, tuning, and evaluation. Features include N-grams, character N-grams, sentiment tags, average word length, word counts, First-Last, First3, and Word Pairs—last two capturing interactions between discourse arguments. These features, especially Word Pairs, help model the interaction between arguments and improve causal relation prediction.
>
> The model uses GLOVE embeddings trained on Twitter, applying a Word-level LSTM to capture internal structure of each discourse argument by combining forward and backward hidden states (DA = [h→; h←]). These representations are fed into a Discourse-argument-level LSTM for final classification. A dropout layer (p=0.3) prevents overfitting, and model variants remove one LSTM layer: one uses raw word embeddings in a BiLSTM (Word LSTM), the other uses averaged embeddings per argument (DA AVG LSTM). The full architecture outperforms these variants, showing that both intra-argument interactions and inter-argument relations are crucial.
>
> For causality prediction, simpler models—linear SVM, random forest—outperform bidirectional LSTMs, likely because social media text lacks the structure needed for complex distributional modeling. POS tags have the largest negative impact when removed, suggesting they carry unique signal despite surface variability. N-grams have a small negative effect, while sentiment tags are neutral. First-Last and Word Pairs do not significantly boost performance here.
>
> In contrast, for causal explanation identification, the LSTM model performs best, indicating that detecting specific causal phrases requires modeling relationships across distant discourse arguments. This task benefits from implicit, distributed representations and the ability to capture long-range dependencies. The full LSTM architecture, with its layered representation of discourse structure, excels at identifying which text spans explain a negative event.
>
> Experiments show that both task types require different modeling strategies: simpler, feature-based models suit causality detection, while complex, sequence-aware models are better for identifying specific causal explanations. Results are validated with McNemar’s test (p &lt; .05), confirming statistical significance. All models are open-source, enabling further research in automated causal reasoning in social media.

</details>

<details><summary>1,024 tokens · JSON · 930 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Causal explanation detection tracks public beliefs (e.g., climate change), extracts scientific knowledge (e.g., gravity causes motion), and detects blame/praise in reviews.",
  "architectural_variants": "Word LSTM: input all word embeddings to BiLSTM; F1 drops 0.064 in causality prediction; DA AVG LSTM: average embeddings per discourse argument; F1 drops 0.073; both show loss in performance, indicating value of distributional and interaction features.",
  "causal_explanations": "Explanations of events (e.g., parser failure) are studied in psychology, economics, and behavioral sciences; pessimistic styles link to depression and better longevity, while optimistic styles indicate temporary causes.",
  "challenges": "Social media texts are ungrammatical, lack explicit causality markers (e.g., 'because'), use abbreviations (e.g., 'cuz'), and have implicit relationships. Traditional models (SVM, bag-of-words) fail to segment text into meaningful discourse units.",
  "contributions": [
    "Proposed models for causality prediction and causal explanation identification",
    "Evaluated diverse models showing feature-based models best for causality prediction and RNNs for explanation identification",
    "Performance analysis of pipeline and classifier structures",
    "Exploration of downstream applications",
    "Released a novel, anonymized Facebook causality dataset with models"
  ],
  "dataset": "A novel, anonymized Facebook dataset of 3,268 status updates; 1,598 contain causal explanations (κ = 0.61). Majority vote used as gold standard. 80% for training, 10% for tuning, 10% for evaluation.",
  "embedding_and_modeling": "Use GLOVE Twitter embeddings; apply Word-level LSTM to each discourse argument (DA = [forward h; backward h]); feed discourse argument vectors to DA-level LSTM for final prediction; add dropout (p=0.3) to prevent overfitting.",
  "evaluation": "Baseline: state-of-the-art PDTB parsers; compare models via McNemar's test (p < .05); report weighted F1; SVM and random forest outperform LSTM in causality detection; LSTM best for explanation identification; feature ablation shows POS tags most critical; Word Pairs, First-Last, First3 not impactful in causality prediction.",
  "feature_engineering": "Extract syntactic features using Tweebo parser; demarcate sentences by punctuation and periods; identify discourse connectives via PDTB tags and Tweet POS; verify with dependency parsing for verb phrases before/after connectives; treat emojis as separate discourse arguments (e.g., ':(' in 'My test result... :(').",
  "features_used": "N-gram, character N-gram, tweet POS, sentiment tags, average word length, word count, First-Last, First3, Word Pairs; Word Pairs and First-Last/First3 capture interaction between discourse arguments; POS tags most influential in causality prediction; N-grams have minor impact; sentiment tags negligible.",
  "gold_standard": "Discourse arguments that best cover the annotated causal span are selected as gold standard.",
  "model_approach": "Two models proposed: (1) feature-based (SVM, random forest) for causality prediction; (2) RNN-based (bidirectional LSTM) for causal explanation identification.",
  "optimism_pessimism": "Pervasive causes (e.g., 'always have bugs') indicate pessimism; temporary causes (e.g., 'barely worked on code') indicate optimism.",
  "performance": "SVM and random forest outperform LSTM in causality detection; LSTM outperforms others in identifying causal explanations.",
  "related_work": "PDTB and RST use newswire data with clear grammar. Prior social media work used pretrained models or hand-crafted rules, limiting coverage or performance.",
  "results_summary": "SVM and random forest best for causality prediction due to simplicity and feature effectiveness; LSTM best for explanation identification due to ability to model discourse argument interactions and implicit relations; distributional representations and interaction features improve performance; POS tags are most influential; emojis are key discourse markers in social media.",
  "training": "Train linear SVM, RBF SVM, random forest with selected features; filter low-frequency Word Pairs; apply univariate feature selection (α=60) to retain features with significant relationship; use SGD and Adam (lr=0.01, 0.001) for optimization; test embedding dimensions (25, 50, 100, 200); ignore missing embeddings; use average embeddings for discourse arguments when missing."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 667 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute reasons to events—are central to understanding personality and behavior. Pessimistic styles, such as blaming persistent flaws, correlate with depression and passivity, while optimistic styles, like attributing failures to temporary causes, link to higher life satisfaction and longevity. These patterns appear in everyday language, such as “My parser failed because I always have bugs” versus “My parser failed because I barely worked on the code.”
>
> A new pipeline for detecting and identifying causal explanations in social media text uses a multi-stage approach. First, syntactic features are extracted using Tweebo parser, and sentences are demarcated by punctuation and periods. Discourse connectives—like “but” or “because”—are identified using PDTB annotations and Tweet POS tags, with verb phrase presence before and after the connective used to validate their discourse role. Emojis are treated as separate discourse arguments, as they often signal emotional context critical to causal interpretation (e.g., “:(” in “My test result... :(” indicates sadness caused by the result).
>
> Feature engineering includes N-grams, character N-grams, sentiment tags, average word length, and word counts, all known to be effective in social media NLP. Additional features—First-Last, First3, and Word Pairs—capture interactions between adjacent discourse arguments, with Word Pairs being especially useful for detecting causal relationships. These features, combined with verbs, modality, and polarity, were found to yield the best performance in predicting causality classes.
>
> Word-level embeddings from GLOVE (trained on Twitter) are used for each discourse argument. A bidirectional LSTM processes these embeddings to generate a distributional representation (DA = [h→; h←]), capturing internal structure within each argument. This sequence is then fed into a discourse-argument-level LSTM for final classification. A dropout layer (p=0.3) prevents overfitting, especially given the small dataset.
>
> Simplified variants include a Word LSTM (all tokens fed directly to BiLSTM) and a DA AVG LSTM (average embeddings per argument fed to BiLSTM). Both underperform the full model, showing that internal word interactions and discourse-level structure are crucial. For optimization, hidden state and embedding dimensions (25, 50, 100, 200) were tested, with SGD and Adam used at learning rates 0.01 and 0.001.
>
> Performance analysis reveals that SVM and random forest models outperform LSTMs in causality detection, likely due to their simplicity and robustness with feature-based inputs. POS tags, however, have the largest negative impact when removed, suggesting they carry unique signal despite their ambiguity. In contrast, LSTMs excel at causal explanation identification, where capturing relationships across distant discourse arguments is essential.
>
> Ablation tests confirm that First-Last, First3, and Word Pairs do not significantly boost performance in this task. Off-the-shelf PDTB parsers perform poorly, likely due to training on news texts and overfitting to non-causal relations. McNemar’s test confirms statistically significant differences in performance (p &lt; .05). The full LSTM architecture best captures implicit causal links, especially in fragmented, informal social media text.

</details>

<details><summary>2,048 tokens · JSON · 777 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Causal explanations support tracking public beliefs, extracting scientific knowledge, and detecting blame/praise in reviews",
  "architectures": "Full model: GLOVE embeddings → Word-level LSTM (DA = [h→; h←]) → DA-level LSTM → log softmax; variants: Word LSTM (no discourse-level features), DA AVG LSTM (average embeddings per argument); all use dropout (p=0.3)",
  "causal_explanations": "Explanations link events to causes; pessimistic ones blame persistent traits (e.g., 'I always have bugs'), optimistic ones point to temporary actions (e.g., 'I barely worked on the code')",
  "challenges": "Social media texts are ungrammatical, lack explicit causal markers, and use abbreviations (e.g., 'cuz'), making causal detection hard. Traditional models fail to segment discourse properly.",
  "contributions": [
    "Proposed pipeline using Tweebo parser and PDTB connectives for discourse extraction",
    "Evaluated SVM, random forest, and LSTM models; feature-based models best for causality, RNNs superior for explanation identification",
    "Introduced discourse argument features (First-Last, First3, Word Pairs) to capture interaction between arguments",
    "Explored LSTM-based architectures with word and discourse-level representations",
    "Released Facebook causality dataset with 3,268 messages (1,598 with explanations, κ=0.61)",
    "Analyzed feature importance and model performance via ablation and McNemar's tests"
  ],
  "dataset": "Anonymized Facebook dataset of 3,268 status updates; 1,598 contain causal explanations (κ=0.61); 80% training, 10% tuning, 10% evaluation",
  "explanation_results": "LSTM performs best for explanation identification; better captures long-range, implicit relations across discourse arguments; simpler models (SVM) underperform; distributional representations improve performance",
  "features": "N-gram, character N-gram, tweet POS, sentiment tags, average word length, word count, First-Last, First3, Word Pairs; filtered low-frequency Word Pairs; univariate selection (α=60) retained features with significant correlation",
  "gold_standard": "Causality: majority vote of annotators; Explanation: discourse arguments covering annotated span",
  "models": "Feature-based models (SVM, random forest) outperform RNNs in causality prediction; bidirectional LSTM excels in explanation identification; Word-level LSTM captures intra-argument interactions; DA-level LSTM captures inter-argument relations; dropout (p=0.3) prevents overfitting",
  "optimism_pessimism": "Pessimistic explanations blame enduring traits; optimistic ones attribute failure to short-lived actions",
  "performance_metrics": "Reported weighted F1; McNemar's test confirms statistical significance (p<0.05)",
  "pipeline": "Extract syntactic features with Tweebo; demarcate sentences by punctuation; identify discourse connectives (PDTB) and tweet POS tags; verify connectives using dependency parsing; treat emojis as separate discourse arguments",
  "related_work": "Prior work used newswire-based parsers (PDTB, RST); few applied to social media; limited by hand-crafted rules or pretrained models",
  "results": "Causality: SVM and random forest outperform LSTM; POS tags most impactful; N-grams cause small F1 drop; Word Pairs not beneficial; off-the-shelf PDTB parsers perform worst due to news bias and broad relation coverage; feature ablation shows POS tags critical",
  "training": "Used SGD and Adam (lr=0.01, 0.001); tested vector dimensions (25, 50, 100, 200); ignored missing embeddings; used average embeddings for discourse arguments when missing"
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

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

<details><summary>512 tokens · Paragraphs · 510 stored · 2 attempt(s) · accepted</summary>

> Causal explanations shape behavior: pessimistic attributions (blaming flaws) link to depression; optimistic ones (temporary causes) link to better life satisfaction and longer lifespan. These appear in social media, e.g., “My parser failed because I always have bugs” vs. “I barely worked on the code.” Detecting them in unstructured text is hard due to informal language, abbreviations, and missing markers like “because.”
>
> Dataset: 3,268 Facebook status updates, 1,598 labeled for causality (κ = 0.61), with causal span annotations. Split: 80% training, 10% tuning, 10% evaluation.
>
> Models: SVM, random forest, RNNs. SVM and random forest outperform LSTM in causality prediction. LSTM excels at identifying specific causal phrases and capturing latent, cross-argument relationships.
>
> Pipeline: Tweebo extracts sentences; PDTB and POS identify connectives. Verb phrases validate their role. Emojis are treated as discourse arguments (e.g., “:(” signals sadness from result).
>
> Features: N-grams, character N-grams, sentiment tags, average word length, word count, First-Last, First3, Word Pairs. POS tags cause largest SVM performance drop when removed. First-Last and Word Pairs do not significantly boost F1.
>
> Embeddings: GLOVE (Twitter-trained). Word-level LSTMs compute bidirectional states (DA = [h→; h←]) per argument. DA-level LSTM feeds into final prediction. Dropout (p=0.3) prevents overfitting.
>
> Removing DA-level LSTM drops F1 by 0.061. Using average vectors (DA AVG LSTM) drops F1 to 0.818. Full RNN (Word + DA-level LSTM) achieves highest performance.
>
> Complete pipeline evaluated from unannotated data. CEI only, CP + CEI (on causal posts), or training CEI on all/causal documents. CP + CEI on causal posts yields best F1 (0.868), with lower computational load—only ~1/3 of posts require CEI.
>
> Linear SVM used as first-pass filter due to efficiency, reducing need for complex models. Full pipeline achieves F1 = 0.868 in identifying causal explanations. Results show demographic links to causal explanation use and differences in negative sentiment causes. Discourse structure in social media analysis is underexplored but promising.

</details>

<details><summary>512 tokens · JSON · 437 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Detect optimism/pessimism, track beliefs, extract knowledge, identify blame/praise, analyze demographics, support sentiment analysis",
  "architectures": "Full LSTM (word + DA-level) best; DA-level captures discourse; removing it drops F1 by 0.061; DA AVG LSTM > Word LSTM",
  "causal_explanations": "Pessimistic: pervasive causes; optimistic: short-lived causes; full model captures cross-argument relations",
  "challenges": "Ungrammatical, lacks discourse markers, abbreviations, implicit causality; small dataset; annotation intensive",
  "contributions": [
    "Proposed causality and explanation models",
    "Evaluated feature-based and RNN models",
    "Analyzed pipeline and architecture",
    "Released anonymized Facebook dataset"
  ],
  "dataset": "3,268 status updates; 1,598 labeled (κ=0.61); 80% train, 10% tune, 10% eval",
  "downstream": "Causal use linked to age/gender; differences in negative sentiment words in Yelp reviews",
  "evaluation": "SVM best for causality; full LSTM best for explanation; DA-level critical; pipeline with CP+CEI (causal-only) achieves F1=0.868",
  "features": "POS tags most impactful; Word Pairs filtered; N-grams and sentiment less critical",
  "model_approach": "SVM for causality; hierarchical BiLSTM for explanation; full model captures sequential and discourse interactions; bag-of-features underperforms",
  "pipeline": "CP step with SVM first-pass reduces load; ~2/3 of posts skip CEI; CEI trained only on causal data",
  "psychological_impact": "Negative link to depression, passivity, hostility; positive link to life satisfaction, quality of life, longevity",
  "related_work": "PDTB/RST for newswire; prior work uses pretrained models or hand-crafted rules",
  "results": "Full LSTM achieves F1=0.868; CP+CEI on causal-only documents best; removing DA-level drops F1 to 0.818; Word LSTM has 0.061 F1 drop"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 802 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people attribute reasons to events—are central to understanding behavior in psychology and social media. Pessimistic explanatory styles, such as blaming enduring flaws, are linked to depression and passivity, while optimistic attributions of failure to temporary causes correlate with better well-being and longevity. Detecting such explanations in social media is challenging due to informal language, abbreviations, and missing discourse markers like "because." Standard models like SVMs or bag-of-words fail to capture nuanced relationships or segment text into meaningful discourse units.
>
> To address this, a pipeline uses the Tweebo parser for syntactic features, splits text by punctuation, and identifies discourse connectives from PDTB annotations and Tweet POS tags. It distinguishes true connectives by checking verb phrases before and after them using dependency parsing. Emojis are treated as separate discourse arguments, as they often signal emotional context—such as sadness in “My test result... :(,” indicating a negative outcome.
>
> The model is trained on 1,598 anonymized Facebook status updates, manually labeled with high inter-annotator agreement (κ = 0.61), split 80–10–10 for training, tuning, and evaluation. Features include N-grams, character N-grams, sentiment tags, average word length, word counts, First-Last, First3, and Word Pairs—especially the latter capturing interactions between discourse arguments. These features, particularly Word Pairs, improve causal relation prediction by modeling argument interactions.
>
> A GLOVE-trained Word-level LSTM captures internal structure of each discourse argument via forward and backward hidden states (DA = [h→; h←]), which are then fed into a Discourse-argument-level LSTM for classification. A dropout layer (p=0.3) prevents overfitting. Variants include a Word LSTM (raw embeddings in BiLSTM) and a DA AVG LSTM (averaged embeddings per argument). The full LSTM architecture outperforms both, showing that both intra-argument structure and inter-argument relations are essential.
>
> Simpler models like SVMs and random forests outperform bidirectional LSTMs, likely because social media text lacks the structure for complex modeling. POS tags have the largest negative impact when removed, indicating they carry unique signal despite surface variability. N-grams have a small negative effect, sentiment tags are neutral, and First-Last and Word Pairs do not significantly boost performance.
>
> For causal explanation identification, the LSTM model performs best, especially when capturing long-range dependencies across discourse arguments. The full LSTM architecture excels at identifying which text spans explain negative events. In contrast, simpler models work better for detecting general causality.
>
> A complete pipeline was developed that starts from unannotated data, first predicting causality using a linear SVM, then applying CEI only to posts flagged as causal (CP + CEI_causal). This two-step approach achieved the highest F1 (0.868), reduced computational load, and avoids applying CEI to 2/3 of posts. Training CEI only on causal examples further improved performance.
>
> The pipeline outperforms standalone CEI or CEI trained on all data. Despite dataset limitations due to annotation intensity, the combination of a linear model for causality and an RNN-based model for explanation achieves high performance and efficiency. A linear model can serve as a first-pass filter, reducing the need for costly, complex models.
>
> Explorations show demographic links: age and gender correlate with the frequency of causal explanations. Causal explanations also help in sentiment analysis, revealing causes behind polarity ratings in Yelp reviews. The study was approved by the University of Pennsylvania IRB.
>
> The pipeline achieves strong results in both causality prediction and causal explanation identification, with F1 = 0.868 for identifying causal discourse arguments. The findings highlight the value of syntax and discourse structure in social media analysis, suggesting broader integration into downstream applications.

</details>

<details><summary>1,024 tokens · JSON · 804 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Detect public beliefs (e.g., climate change), extract scientific knowledge, detect blame/praise; used in demographic (age, gender) and sentiment analysis (causes of polarity)",
  "architectural_variants": "Word LSTM: F1 drop 0.064; DA AVG LSTM: F1 drop 0.073; Full LSTM (Word + DA level): highest performance; removing DA-level LSTM drops F1 by 0.061; DA-level on average vectors drops F1 to 0.818; hierarchical BiLSTM best for explanation identification",
  "causal_explanations": "Pessimistic causes (e.g., 'always have bugs') linked to depression and longevity; optimistic causes (e.g., 'barely worked on code') indicate temporary issues; emojis (e.g., ':(') treated as separate discourse arguments",
  "challenges": "Ungrammatical, implicit relationships, no explicit causality markers (e.g., 'because'), abbreviations (e.g., 'cuz')",
  "conclusion": "Pipeline achieves F1=0.868; SVM best for causality; hierarchical BiLSTM best for explanation; Full LSTM optimal; pipeline efficient and accurate",
  "contributions": [
    "Proposed complete pipeline (CP + CEI)",
    "Evaluated models and architectures",
    "Demonstrated use in demographics and sentiment analysis",
    "Released anonymized Facebook dataset: 3,268 posts, 1,598 with causal explanations (κ=0.61)"
  ],
  "dataset": "3,268 Facebook status updates; 1,598 contain causal explanations (κ=0.61); 80% training, 10% tuning, 10% evaluation; gold standard: best covering causal span",
  "downstream_applications": "Demographics (age, gender) linked to causal explanation use; Yelp reviews show different top words for negative sentiment",
  "embedding_and_modeling": "GLOVE Twitter embeddings; Word-level LSTM per discourse argument; feed to DA-level LSTM; dropout (p=0.3); Full LSTM achieves best performance",
  "evaluation": "SVM and random forest best for causality; LSTM best for explanation; Full LSTM pipeline achieves F1=0.868; CP + CEI (causal only) yields highest F1 (>0.81)",
  "feature_engineering": "Use Tweebo parser; demarcate sentences; identify connectives via PDTB/Tweet POS; verify with dependency parsing; treat emojis as separate arguments",
  "features_used": "POS tags most influential; N-grams minor; sentiment tags negligible; Word Pairs, First-Last, First3 capture interactions; emojis key markers",
  "gold_standard": "Discourse arguments covering annotated causal span selected",
  "limitations": "Small dataset due to annotation effort; complex models may underperform; linear model may not scale well",
  "model_approach": "SVM for causality prediction; hierarchical BiLSTM for explanation identification; Full LSTM (both levels) performs best",
  "optimism_pessimism": "Pessimistic causes (e.g., 'always have bugs') linked to depression and longevity; optimistic causes (e.g., 'barely worked on code') indicate temporary issues",
  "performance": "SVM best for causality; hierarchical BiLSTM best for explanation; Full LSTM pipeline F1=0.868; CP + CEI (causal only) best overall",
  "pipeline_evaluation": "CP + CEI (causal only) best performance (F1>0.81); CP step reduces computation; ~2/3 of documents skip CEI; linear SVM enables efficient pre-filtering",
  "related_work": "PDTB/RST use newswire; prior social media work used pretrained models or hand-crafted rules",
  "results_summary": "SVM best for causality; hierarchical BiLSTM best for explanation; interaction features and discourse structure critical; Full LSTM achieves strong F1=0.868"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 754 stored · 1 attempt(s) · accepted</summary>

> Causal explanations—how people assign reasons to events—are key to understanding behavior and personality. Pessimistic attributions, like blaming inherent flaws, link to depression and passivity, while optimistic ones, such as viewing failures as temporary, correlate with greater life satisfaction and longevity. These patterns appear in everyday language, such as “My parser failed because I always have bugs” versus “My parser failed because I barely worked on the code.”
>
> A pipeline for detecting causal explanations in social media text uses a multi-stage approach. Sentences are split by punctuation, and discourse connectives like “because” or “but” are identified using PDTB annotations and POS tags. Verb phrases before and after these connectives help validate their causal role. Emojis are treated as separate discourse arguments, signaling emotional context—such as “:(” indicating sadness from a negative outcome.
>
> Feature engineering includes N-grams, sentiment tags, average word length, and word counts. Interactions between adjacent discourse arguments—captured by First-Last, First3, and Word Pairs—are especially useful for detecting causality. Combined with verbs, modality, and polarity, these features yield strong performance. Word-level embeddings from GLOVE (trained on Twitter) are processed by a bidirectional LSTM to generate a sequence-level representation (DA = [h→; h←]), which is then fed into a discourse-argument-level LSTM for final classification. A dropout layer (p=0.3) prevents overfitting, crucial given the small dataset.
>
> Simplified models—such as Word LSTM (direct word embeddings) or DA AVG LSTM (averaged embeddings)—underperform, showing that internal word interactions and discourse structure are essential. Hidden state and embedding dimensions (25, 50, 100, 200) were tested, with SGD and Adam at learning rates 0.01 and 0.001. SVM and random forest models outperform LSTMs on feature-based inputs, but POS tags have the largest negative impact when removed, suggesting they carry unique, though ambiguous, signal. LSTMs, however, excel at identifying causal links across distant discourse elements.
>
> Ablation tests show First-Last, First3, and Word Pairs do not significantly improve performance. Off-the-shelf PDTB parsers perform poorly due to overfitting to news-style texts. The full LSTM architecture best captures implicit causal links in informal, fragmented social media content.
>
> In a complete pipeline, causality prediction (CP) is first applied to all test data using a linear SVM. Only documents flagged as causal proceed to causal explanation identification (CEI). This pipelined approach (CP + CEI_causal) achieves the highest F1 (0.868), outperforming standalone CEI or CEI trained on all data. It is computationally efficient, requiring CEI only for about one-third of posts. The linear model serves as a fast first-pass, enabling targeted human review.
>
> The pipeline performs strongly despite dataset limitations—no large-scale social media causality dataset exists. The combination of a simple linear model and an RNN-based CEI model offers both high performance and practical efficiency. While more complex models may struggle with small data, the current setup enables scalable, real-world deployment.
>
> Explorations show demographic links: age and gender correlate with the frequency of causal explanations. In sentiment analysis, causal explanations help identify the root causes of polarity in reviews, such as negative ratings in Yelp. These findings highlight the value of discourse structure in social media analysis. Despite its complexity, causal explanation analysis remains underexplored. This work demonstrates its feasibility and potential, advocating for deeper integration of syntax and semantics in future social media applications.

</details>

<details><summary>2,048 tokens · JSON · 930 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "applications": "Track public beliefs, extract scientific knowledge, detect blame/praise in reviews; applied to demographics and sentiment analysis",
  "architectures": "Full LSTM: GLOVE → Word-level BiLSTM → DA-level BiLSTM → log softmax; Word LSTM (no DA features); DA AVG LSTM (average embeddings per argument); hierarchical BiLSTM best for explanation identification; removing DA-level layer reduces F1 by 0.061; full hierarchy achieves highest F1",
  "causal_explanations": "Link events to causes; pessimistic: blame enduring traits (e.g., 'I always have bugs'); optimistic: point to temporary actions (e.g., 'I barely worked on the code)",
  "challenges": "Social media texts are ungrammatical, lack explicit causal markers, use abbreviations (e.g., 'cuz'); traditional models fail at discourse segmentation",
  "complete_pipeline": "Evaluated full pipeline (CP + CEI) from unannotated data; CP+CEI_causal (predict causality first, then CEI only on causal) yields best F1 (0.868); 2/3 of documents skip CEI step; linear SVM first-pass efficient for filtering",
  "conclusion": "Pipeline achieves strong F1 (0.868); hierarchical BiLSTM essential for explanation identification; linear model efficient for initial filtering; syntax and discourse structure underutilized in social media analysis",
  "contributions": [
    "Proposed full pipeline for causality prediction (CP) and causal explanation identification (CEI)",
    "Evaluated SVM, random forest, LSTM; SVM best for causality, BiLSTM best for explanation",
    "Introduced discourse features (First-Last, First3, Word Pairs); ablation shows POS tags critical",
    "Used Tweebo and PDTB for discourse parsing; emojis treated as separate arguments",
    "Released Facebook dataset: 3,268 messages, 1,598 with explanations (κ=0.61)",
    "Demonstrated CEI in downstream tasks: demographics, sentiment analysis"
  ],
  "dataset": "Anonymized Facebook dataset: 3,268 status updates; 1,598 with causal explanations (κ=0.61); 80% train, 10% tune, 10% eval",
  "downstream_applications": "Found demographic links (age, gender) to causal explanation use; showed differences in top words for negative sentiment in Yelp reviews",
  "explanation_results": "Full BiLSTM achieves highest F1 (0.868); Word LSTM underperforms; DA AVG LSTM drops to 0.818; hierarchical structure captures inter-argument relations",
  "features": "N-gram, character N-gram, POS, sentiment, avg word length, word count, First-Last, First3, Word Pairs; filtered low-frequency Word Pairs; univariate selection (α=60)",
  "gold_standard": "Causality: majority vote; Explanation: discourse arguments covering annotated span",
  "models": "SVM best for causality prediction; BiLSTM hierarchy best for explanation identification; removing either word or DA layer reduces accuracy; linear SVM + BiLSTM pipeline efficient and effective",
  "optimism_pessimism": "Pessimistic: blame persistent traits; optimistic: attribute failure to short-lived actions",
  "performance_metrics": "Weighted F1; full pipeline F1=0.868; CP+CEI_causal achieves best results (F1>0.81); McNemar's test confirms significance (p<0.05)",
  "pipeline": "Extract syntactic features with Tweebo; demarcate sentences; identify PDTB connectives and POS; verify with dependency parsing; emojis as separate arguments; full pipeline: first predict causality (SVM), then apply CEI only to causal documents",
  "related_work": "Prior work used newswire parsers (PDTB, RST); limited to social media; hand-crafted rules or pretrained models; no pipeline for full CEI",
  "results": "Causality: SVM outperforms LSTM and RF; POS tags most impactful; N-grams cause small F1 drop; Word Pairs not beneficial; off-the-shelf PDTB parsers perform worst; full pipeline F1=0.868; CP+CEI_causal best performance",
  "training": "SGD and Adam (lr=0.01, 0.001); tested vector dims (25, 50, 100, 200); ignored missing embeddings; used average embeddings for DA arguments"
}
~~~~

</details>
