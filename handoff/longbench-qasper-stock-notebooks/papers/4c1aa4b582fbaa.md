# Stock evaluation · QASPER paper 1706.06894

[All stock questions](../README.md) · [Exact case data](4c1aa4b582fbaa.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/4c1aa4b582fbaa.md) · [Original model calls](../raw/block-01.zip)

Stock Qwen3-4B-Instruct-2507 read 2,798 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-9694f6b846301d401e87c4d0456a400913361db16c05503c"></a>

### Which sports clubs are the targets?

Question ID `9694f6b846301d401e87c4d0456a400913361db16c05503c`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Galatasaray, Fenerbahçe
- Galatasaray , Fenerbahçe

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Galatasaray and Fenerbahçe. | 80.00 |
| Recent text | Galatasaray and Fenerbahçe. | 80.00 |
| Bullet notebook | Galatasaray and Fenerbahçe. | 80.00 |
| JSON notebook | Galatasaray and Fenerbahçe. | 80.00 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.

**Annotation 2** · text

> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.


</details>

## Full article

The 2 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](4c1aa4b582fbaa.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 2</summary>

> Introduction
> Stance detection (also called stance identification or stance classification) is one of the considerably recent research topics in natural language processing (NLP). It is usually defined as a classification problem where for a text and target pair, the stance of the author of the text for that target is expected as a classification output from the set: {Favor, Against, Neither} BIBREF0 .
> Stance detection is usually considered as a subtask of sentiment analysis (opinion mining) BIBREF1 topic in NLP. Both are mostly performed on social media texts, particularly on tweets, hence both are important components of social media analysis. Nevertheless, in sentiment analysis, the sentiment of the author of a piece of text usually as Positive, Negative, and Neutral is explored while in stance detection, the stance of the author of the text for a particular target (an entity, event, etc.) either explicitly or implicitly referred to in the text is considered. Like sentiment analysis, stance detection systems can be valuable components of information retrieval and other text analysis systems BIBREF0 .
> Previous work on stance detection include BIBREF2 where a stance classifier based on sentiment and arguing features is proposed in addition to an arguing lexicon automatically compiled. The ultimate approach performs better than distribution-based and uni-gram-based baseline systems BIBREF2 . In BIBREF3 , the authors show that the use of dialogue structure improves stance detection in on-line debates. In BIBREF4 , Hasan and Ng carry out stance detection experiments using different machine learning algorithms, training data sets, features, and inter-post constraints in on-line debates, and draw insightful conclusions based on these experiments. For instance, they find that sequence models like HMMs perform better at stance detection when compared with non-sequence models like Naive Bayes (NB) BIBREF4 . In another related study BIBREF5 , the authors conclude that topic-independent features can be exploited for disagreement detection in on-line dialogues. The employed features include agreement, cue words, denial, hedges, duration, polarity, and punctuation BIBREF5 . Stance detection on a corpus of student essays is considered in BIBREF6 . After using linguistically-motivated feature sets together with multivalued NB and SVM as the learning models, the authors conclude that they outperform two baseline approaches BIBREF6 . In BIBREF7 , the author claims that Wikipedia can be used to determine stances about controversial topics based on their previous work regarding controversy extraction on the Web.
> Among more recent related work, in BIBREF8 stance detection for unseen targets is studied and bidirectional conditional encoding is employed. The authors state that their approach achieves state-of-the art performance rates BIBREF8 on SemEval 2016 Twitter Stance Detection corpus BIBREF0 . In BIBREF9 , a stance-community detection approach called SCIFNET is proposed. SCIFNET creates networks of people who are stance targets, automatically from the related document collections BIBREF9 using stance expansion and refinement techniques to arrive at stance-coherent networks. A tweet data set annotated with stance information regarding six predefined targets is proposed in BIBREF10 where this data set is annotated through crowdsourcing. The authors indicate that the data set is also annotated with sentiment information in addition to stance, so it can help reveal associations between stance and sentiment BIBREF10 . Lastly, in BIBREF0 , SemEval 2016's aforementioned shared task on Twitter Stance Detection is described. Also provided are the results of the evaluations of 19 systems participating in two subtasks (one with training data set provided and the other without an annotated data set) of the shared task BIBREF0 .
> In this paper, we present a tweet data set in Turkish annotated with stance information, where the corresponding annotations are made publicly available. The domain of the tweets comprises two popular football clubs which constitute the targets of the tweets included. We also provide the evaluation results of SVM classifiers (for each target) on this data set using unigram, bigram, and hashtag features.
> To the best of our knowledge, the current study is the first one to target at stance detection in Turkish tweets. Together with the provided annotated data set and the corresponding evaluations with the aforementioned SVM classifiers which can be used as baseline systems, our study will hopefully help increase social media analysis studies on Turkish content.
> The rest of the paper is organized as follows: In Section SECREF2 , we describe our tweet data set annotated with the target and stance information. Section SECREF3 includes the details of our SVM-based stance classifiers and their evaluation results with discussions. Section SECREF4 includes future research topics based on the current study, and finally Section SECREF5 concludes the paper with a summary.
> A Stance Detection Data Set
> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.
> In a previous study on the identification of public health-related tweets, two tweet data sets in Turkish (each set containing 1 million random tweets) have been compiled where these sets belong to two different periods of 20 consecutive days BIBREF11 . We have decided to use one of these sets (corresponding to the period between August 18 and September 6, 2015) and firstly filtered the tweets using the possible names used to refer to the target clubs. Then, we have annotated the stance information in the tweets for these targets as Favor or Against. Within the course of this study, we have not considered those tweets in which the target is not explicitly mentioned, as our initial filtering process reveals.
> For the purposes of the current study, we have not annotated any tweets with the Neither class. This stance class and even finer-grained classes can be considered in further annotation studies. We should also note that in a few tweets, the target of the stance was the management of the club while in some others a particular footballer of the club is praised or criticised. Still, we have considered the club as the target of the stance in all of the cases and carried out our annotations accordingly.
> At the end of the annotation process, we have annotated 700 tweets, where 175 tweets are in favor of and 175 tweets are against Target-1, and similarly 175 tweets are in favor of and 175 are against Target-2. Hence, our data set is a balanced one although it is currently limited in size. The corresponding stance annotations are made publicly available at http://ceng.metu.edu.tr/ INLINEFORM0 e120329/ Turkish_Stance_Detection_Tweet_Dataset.csv in Comma Separated Values (CSV) format. The file contains three columns with the corresponding headers. The first column is the tweet id of the corresponding tweet, the second column contains the name of the stance target, and the last column includes the stance of the tweet for the target as Favor or Against.
> To the best of our knowledge, this is the first publicly-available stance-annotated data set for Turkish. Hence, it is a significant resource as there is a scarcity of annotated data sets, linguistic resources, and NLP tools available for Turkish. Additionally, to the best of our knowledge, it is also significant for being the first stance-annotated data set including sports-related tweets, as previous stance detection data sets mostly include on-line texts on political/ethical issues.
> Stance Detection Experiments Using SVM Classifiers
> It is emphasized in the related literature that unigram-based methods are reliable for the stance detection task BIBREF2 and similarly unigram-based models have been used as baseline models in studies such as BIBREF0 . In order to be used as a baseline and reference system for further studies on stance detection in Turkish tweets, we have trained two SVM classifiers (one for each target) using unigrams as features. Before the extraction of unigrams, we have employed automated preprocessing to filter out the stopwords in our annotated data set of 700 tweets. The stopword list used is the list presented in BIBREF12 which, in turn, is the slightly extended version of the stopword list provided in BIBREF13 .
> We have used the SVM implementation available in the Weka data mining application BIBREF14 where this particular implementation employs the SMO algorithm BIBREF15 to train a classifier with a linear kernel. The 10-fold cross-validation results of the two classifiers are provided in Table TABREF1 using the metrics of precision, recall, and F-Measure.
> The evaluation results are quite favorable for both targets and particularly higher for Target-1, considering the fact that they are the initial experiments on the data set. The performance of the classifiers is better for the Favor class for both targets when compared with the performance results for the Against class. This outcome may be due to the common use of some terms when expressing positive stance towards sports clubs in Turkish tweets. The same percentage of common terms may not have been observed in tweets during the expression of negative stances towards the targets. Yet, completely the opposite pattern is observed in stance detection results of baseline systems given in BIBREF0 , i.e., better F-Measure rates have been obtained for the Against class when compared with the Favor class BIBREF0 . Some of the baseline systems reported in BIBREF0 are SVM-based systems using unigrams and ngrams as features similar to our study, but their data sets include all three stance classes of Favor, Against,

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 2</summary>

> and Neither, while our data set comprises only tweets classified as belonging to Favor or Against classes. Another difference is that the data sets in BIBREF0 have been divided into training and test sets, while in our study we provide 10-fold cross-validation results on the whole data set. On the other hand, we should also note that SVM-based sentiment analysis systems (such as those given in BIBREF16 ) have been reported to achieve better F-Measure rates for the Positive sentiment class when compared with the results obtained for the Negative class. Therefore, our evaluation results for each stance class seem to be in line with such sentiment analysis systems. Yet, further experiments on the extended versions of our data set should be conducted and the results should again be compared with the stance detection results given in the literature.
> We have also evaluated SVM classifiers which use only bigrams as features, as ngram-based classifiers have been reported to perform better for the stance detection problem BIBREF0 . However, we have observed that using bigrams as the sole features of the SVM classifiers leads to quite poor results. This observation may be due to the relatively limited size of the tweet data set employed. Still, we can conclude that unigram-based features lead to superior results compared to the results obtained using bigrams as features, based on our experiments on our data set. Yet, ngram-based features may be employed on the extended versions of the data set to verify this conclusion within the course of future work.
> With an intention to exploit the contribution of hashtag use to stance detection, we have also used the existence of hashtags in tweets as an additional feature to unigrams. The corresponding evaluation results of the SVM classifiers using unigrams together the existence of hashtags as features are provided in Table TABREF2 .
> When the results given in Table TABREF2 are compared with the results in Table TABREF1 , a slight decrease in F-Measure (0.5%) for Target-1 is observed, while the overall F-Measure value for Target-2 has increased by 1.8%. Although we could not derive sound conclusions mainly due to the relatively small size of our data set, the increase in the performance of the SVM classifier Target-2 is an encouraging evidence for the exploitation of hashtags in a stance detection system. We leave other ways of exploiting hashtags for stance detection as a future work.
> To sum up, our evaluation results are significant as reference results to be used for comparison purposes and provides evidence for the utility of unigram-based and hashtag-related features in SVM classifiers for the stance detection problem in Turkish tweets.
> Future Prospects
> Future work based on the current study includes the following:
> Conclusion
> Stance detection is a considerably new research area in natural language processing and is considered within the scope of the well-studied topic of sentiment analysis. It is the detection of stance within text towards a target which may be explicitly specified in the text or not. In this study, we present a stance-annotated tweet data set in Turkish where the targets of the annotated stances are two popular sports clubs in Turkey. The corresponding annotations are made publicly-available for research purposes. To the best of our knowledge, this is the first stance detection data set for the Turkish language and also the first sports-related stance-annotated data set. Also presented in this study are SVM classifiers (one for each target) utilizing unigram and bigram features in addition to using the existence of hashtags as another feature. 10-fold cross validation results of these classifiers are presented which can be used as reference results by prospective systems. Both the annotated data set and the classifiers with evaluations are significant since they are the initial contributions to stance detection problem in Turkish tweets.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

>  data set) of the shared task BIBREF0 .
> In this paper, we present a tweet data set in Turkish annotated with stance information, where the corresponding annotations are made publicly available. The domain of the tweets comprises two popular football clubs which constitute the targets of the tweets included. We also provide the evaluation results of SVM classifiers (for each target) on this data set using unigram, bigram, and hashtag features.
> To the best of our knowledge, the current study is the first one to target at stance detection in Turkish tweets. Together with the provided annotated data set and the corresponding evaluations with the aforementioned SVM classifiers which can be used as baseline systems, our study will hopefully help increase social media analysis studies on Turkish content.
> The rest of the paper is organized as follows: In Section SECREF2 , we describe our tweet data set annotated with the target and stance information. Section SECREF3 includes the details of our SVM-based stance classifiers and their evaluation results with discussions. Section SECREF4 includes future research topics based on the current study, and finally Section SECREF5 concludes the paper with a summary.
> A Stance Detection Data Set
> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.
> In a previous study on the identification of public health-related tweets, two tweet data sets in Turkish (each set containing 1 million random tweets) have been compiled where these sets belong to two different periods of 20 consecutive days BIBREF11 . We have decided to use one of these sets (corresponding to the period between August 18 and September 6, 2015) and firstly filtered the tweets using the possible names used to refer to the target clubs. Then, we have annotated the stance information in the tweets for these targets as Favor or Against. Within the course of this study, we have not considered those tweets in which the target is not explicitly mentioned, as our initial filtering process reveals.
> For the purposes of the current study, we have not annotated any tweets with the Neither class. This stance class and even finer-grained classes can be considered in further annotation studies. We should also note that in a few tweets, the target of the stance was the management of the club while in some others a particular footballer of the club is praised or criticised. Still, we have considered the club as the target of the stance in all of the cases and carried out our annotations accordingly.
> At the end of the annotation process, we have annotated 700 tweets, where 175 tweets are in favor of and 175 tweets are against Target-1, and similarly 175 tweets are in favor of and 175 are against Target-2. Hence, our data set is a balanced one although it is currently limited in size. The corresponding stance annotations are made publicly available at http://ceng.metu.edu.tr/ INLINEFORM0 e120329/ Turkish_Stance_Detection_Tweet_Dataset.csv in Comma Separated Values (CSV) format. The file contains three columns with the corresponding headers. The first column is the tweet id of the corresponding tweet, the second column contains the name of the stance target, and the last column includes the stance of the tweet for the target as Favor or Against.
> To the best of our knowledge, this is the first publicly-available stance-annotated data set for Turkish. Hence, it is a significant resource as there is a scarcity of annotated data sets, linguistic resources, and NLP tools available for Turkish. Additionally, to the best of our knowledge, it is also significant for being the first stance-annotated data set including sports-related tweets, as previous stance detection data sets mostly include on-line texts on political/ethical issues.
> Stance Detection Experiments Using SVM Classifiers
> It is emphasized in the related literature that unigram-based methods are reliable for the stance detection task BIBREF2 and similarly unigram-based models have been used as baseline models in studies such as BIBREF0 . In order to be used as a baseline and reference system for further studies on stance detection in Turkish tweets, we have trained two SVM classifiers (one for each target) using unigrams as features. Before the extraction of unigrams, we have employed automated preprocessing to filter out the stopwords in our annotated data set of 700 tweets. The stopword list used is the list presented in BIBREF12 which, in turn, is the slightly extended version of the stopword list provided in BIBREF13 .
> We have used the SVM implementation available in the Weka data mining application BIBREF14 where this particular implementation employs the SMO algorithm BIBREF15 to train a classifier with a linear kernel. The 10-fold cross-validation results of the two classifiers are provided in Table TABREF1 using the metrics of precision, recall, and F-Measure.
> The evaluation results are quite favorable for both targets and particularly higher for Target-1, considering the fact that they are the initial experiments on the data set. The performance of the classifiers is better for the Favor class for both targets when compared with the performance results for the Against class. This outcome may be due to the common use of some terms when expressing positive stance towards sports clubs in Turkish tweets. The same percentage of common terms may not have been observed in tweets during the expression of negative stances towards the targets. Yet, completely the opposite pattern is observed in stance detection results of baseline systems given in BIBREF0 , i.e., better F-Measure rates have been obtained for the Against class when compared with the Favor class BIBREF0 . Some of the baseline systems reported in BIBREF0 are SVM-based systems using unigrams and ngrams as features similar to our study, but their data sets include all three stance classes of Favor, Against, and Neither, while our data set comprises only tweets classified as belonging to Favor or Against classes. Another difference is that the data sets in BIBREF0 have been divided into training and test sets, while in our study we provide 10-fold cross-validation results on the whole data set. On the other hand, we should also note that SVM-based sentiment analysis systems (such as those given in BIBREF16 ) have been reported to achieve better F-Measure rates for the Positive sentiment class when compared with the results obtained for the Negative class. Therefore, our evaluation results for each stance class seem to be in line with such sentiment analysis systems. Yet, further experiments on the extended versions of our data set should be conducted and the results should again be compared with the stance detection results given in the literature.
> We have also evaluated SVM classifiers which use only bigrams as features, as ngram-based classifiers have been reported to perform better for the stance detection problem BIBREF0 . However, we have observed that using bigrams as the sole features of the SVM classifiers leads to quite poor results. This observation may be due to the relatively limited size of the tweet data set employed. Still, we can conclude that unigram-based features lead to superior results compared to the results obtained using bigrams as features, based on our experiments on our data set. Yet, ngram-based features may be employed on the extended versions of the data set to verify this conclusion within the course of future work.
> With an intention to exploit the contribution of hashtag use to stance detection, we have also used the existence of hashtags in tweets as an additional feature to unigrams. The corresponding evaluation results of the SVM classifiers using unigrams together the existence of hashtags as features are provided in Table TABREF2 .
> When the results given in Table TABREF2 are compared with the results in Table TABREF1 , a slight decrease in F-Measure (0.5%) for Target-1 is observed, while the overall F-Measure value for Target-2 has increased by 1.8%. Although we could not derive sound conclusions mainly due to the relatively small size of our data set, the increase in the performance of the SVM classifier Target-2 is an encouraging evidence for the exploitation of hashtags in a stance detection system. We leave other ways of exploiting hashtags for stance detection as a future work.
> To sum up, our evaluation results are significant as reference results to be used for comparison purposes and provides evidence for the utility of unigram-based and hashtag-related features in SVM classifiers for the stance detection problem in Turkish tweets.
> Future Prospects
> Future work based on the current study includes the following:
> Conclusion
> Stance detection is a considerably new research area in natural language processing and is considered within the scope of the well-studied topic of sentiment analysis. It is the detection of stance within text towards a target which may be explicitly specified in the text or not. In this study, we present a stance-annotated tweet data set in Turkish where the targets of the annotated stances are two popular sports clubs in Turkey. The corresponding annotations are made publicly-available for research purposes. To the best of our knowledge, this is the first stance detection data set for the Turkish language and also the first sports-related stance-annotated data set. Also presented in this study are SVM classifiers (one for each target) utilizing unigram and bigram features in addition to using the existence of hashtags as another feature. 10-fold cross validation results of these classifiers are presented which can be used as reference results by prospective systems. Both the annotated data set and the classifiers with evaluations are significant since they are the initial contributions to stance detection problem in Turkish tweets.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 2

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 568 stored tokens · 0 repairs · accepted</summary>

> - Stance detection classifies text sentiment toward a target as Favor, Against, or Neither.
> - Subtask of sentiment analysis; differs by focusing on stance toward specific entities/events rather than general sentiment.
> - Commonly applied to social media texts, especially tweets.
> - Early work: sentiment + arguing features (BIBREF2), dialogue structure improves detection (BIBREF3), sequence models (e.g., HMMs) outperform Naive Bayes (BIBREF4).
> - Topic-independent features (agreement, denial, hedges, punctuation) help detect disagreement (BIBREF5).
> - Student essays show improved stance detection with linguistic features and SVM/multivalued NB (BIBREF6).
> - Wikipedia used to infer stances on controversial topics (BIBREF7).
> - Recent advances: bidirectional encoding achieves state-of-the-art on SemEval 2016 Twitter Stance Detection (BIBREF8).
> - SCIFNET detects stance communities from document collections (BIBREF9).
> - Crowdsourced Turkish tweet dataset with stance and sentiment annotations for 6 targets (BIBREF10).
> - SemEval 2016 shared task evaluated 19 systems on two subtasks (with/without training data) (BIBREF0).
>
> - New Turkish tweet dataset: focuses on Galatasaray (Target-1) and Fenerbahçe (Target-2).
> - 700 tweets annotated: 175 Favor, 175 Against per target. Balanced, but small size.
> - Publicly available at: http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv
> - First publicly available stance-annotated Turkish dataset.
> - First sports-related stance dataset; previous datasets focused on political/ethical topics.
> - No "Neither" class; future work may include finer-grained or neutral classifications.
> - Target includes club management or players; all annotated as club-level stance.
>
> - SVM classifiers trained for each target using unigrams (baseline).
> - Preprocessing: stopwords removed using extended Turkish stopword list (BIBREF12, BIBREF13).
> - Weka with SMO algorithm, linear kernel.
> - 10-fold cross-validation results: high precision, recall, F-measure.
> - Better performance for Favor class (common positive terms in Turkish sports tweets).
> - Contrasts with SemEval 2016 baseline systems, where Against outperformed Favor.
> - Results suggest linguistic patterns in Turkish sports discourse favor positive expression.
> - Dataset and baseline SVM results serve as foundational resource for future Turkish stance detection research.

</details>

<details><summary>JSON notebook · 327 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "annotation_notes": "only Favor/Against; Neither not included; club as target even when management or players are mentioned.",
  "baseline_method": "SVM classifiers with unigram features using Weka (SMO algorithm, linear kernel).",
  "dataset": "700 Turkish tweets, 175 Favor, 175 Against per target; balanced, publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
  "evaluation": "10-fold cross-validation; higher precision/recall/F1 for Favor class; better F1 for Favor than Against in this study (opposite of SemEval 2016 baseline results).",
  "feature_extraction": "preprocessed with stopword removal (extended Turkish stopword list).",
  "first_of_its_kind": "first publicly available stance-annotated Turkish dataset; first sports-related stance dataset in Turkish.",
  "future_potential": "can support social media analysis of Turkish content; basis for further studies on finer-grained stances or other domains.",
  "key_difference": "sentiment analyzes positivity/negativity; stance analyzes opinion on a specific entity or event.",
  "performance": "favorable results; initial experiments; suggests common positive expressions in Turkish sports tweets.",
  "research_focus": "recent work on stance detection in Turkish tweets using sports clubs as targets.",
  "stance_detection": "classification of text stance (Favor, Against, Neither) for a target in NLP, often on social media texts like tweets.",
  "subtask_of": "sentiment analysis",
  "targets": [
    "Galatasaray (Target-1)",
    "Fenerbahçe (Target-2)"
  ]
}
~~~~

</details>

### Update 2 of 2

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 643 stored tokens · 0 repairs · accepted</summary>

> - Stance detection classifies text sentiment toward a target as Favor, Against, or Neither.
> - Subtask of sentiment analysis; focuses on stance toward specific entities/events, not general sentiment.
> - Commonly applied to social media, especially tweets.
> - Early work: sentiment + arguing features (BIBREF2), dialogue structure improves detection (BIBREF3), sequence models (e.g., HMMs) outperform Naive Bayes (BIBREF4).
> - Topic-independent features (agreement, denial, hedges, punctuation) help detect disagreement (BIBREF5).
> - Student essays show improved stance detection with linguistic features and SVM/multivalued NB (BIBREF6).
> - Wikipedia used to infer stances on controversial topics (BIBREF7).
> - Recent advances: bidirectional encoding achieves state-of-the-art on SemEval 2016 Twitter Stance Detection (BIBREF8).
> - SCIFNET detects stance communities from document collections (BIBREF9).
> - Crowdsourced Turkish tweet dataset with stance and sentiment annotations for 6 targets (BIBREF10).
> - SemEval 2016 shared task evaluated 19 systems on two subtasks (with/without training data) (BIBREF0).
>
> - New Turkish tweet dataset: focuses on Galatasaray (Target-1) and Fenerbahçe (Target-2).
> - 700 tweets annotated: 175 Favor, 175 Against per target. Balanced, small size.
> - Publicly available at: http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv
> - First publicly available stance-annotated Turkish dataset.
> - First sports-related stance dataset; prior datasets focused on political/ethical topics.
> - No "Neither" class; future work may include neutral or finer-grained classifications.
> - Target includes club management or players; all annotated at club level.
>
> - SVM classifiers trained per target using unigrams (baseline).
> - Preprocessing: stopwords removed using extended Turkish stopword list (BIBREF12, BIBREF13).
> - Weka with SMO algorithm, linear kernel.
> - 10-fold cross-validation on full dataset; no train/test split.
> - Favor class performs better than Against, consistent with sentiment analysis trends (BIBREF16).
> - Unigram features outperform bigrams; limited data size likely causes poor bigram performance.
> - Adding hashtag presence as feature: slight F-measure drop for Target-1 (0.5%), increase for Target-2 (+1.8%).
> - Target-2 improvement suggests hashtags may help stance detection; further validation needed.
>
> - Results serve as baseline reference for Turkish stance detection.
> - Supports utility of unigram features and hashtag inclusion.
> - Future work: extend dataset size, test bigrams, explore hashtag usage, add Neither class, compare with literature.
> - First Turkish sports-related stance dataset; foundational for future research.

</details>

<details><summary>JSON notebook · 410 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "annotation_notes": "only Favor/Against; Neither excluded; club as target even when management or players are mentioned",
  "baseline_method": "SVM classifiers with unigram features (Weka SMO, linear kernel); also tested bigrams and hashtag presence as additional features",
  "conclusion": "first Turkish sports stance dataset; initial SVM results with unigrams and hashtags; reference for future stance detection in Turkish",
  "dataset": "700 Turkish tweets, 175 Favor, 175 Against per target (Galatasaray, Fenerbahçe); balanced; publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
  "evaluation": "10-fold cross-validation on full dataset; F1 higher for Favor than Against; slight F1 drop (0.5%) for Target-1 with hashtags; 1.8% F1 increase for Target-2 with hashtags; unigram features outperform bigrams; results align with sentiment analysis trends (positive > negative)",
  "feature_extraction": "unigram base; stopword removal (extended Turkish list); hashtag presence as binary feature; bigrams tested but underperformed",
  "first_of_its_kind": "first publicly available stance-annotated Turkish dataset; first sports-related stance dataset in Turkish",
  "future_potential": "basis for finer-grained stances or other domains; hashtag exploitation and ngram features to be tested on extended datasets",
  "key_difference": "stance detects opinion on a specific entity/event; sentiment detects positivity/negativity",
  "performance": "unigram-based SVMs perform best; hashtag addition improves Target-2 F1 by 1.8%; small dataset limits strong conclusions",
  "research_focus": "stance detection in Turkish tweets targeting sports clubs",
  "stance_detection": "classification of text stance (Favor, Against) toward a target in NLP, often on social media texts",
  "subtask_of": "sentiment analysis",
  "targets": [
    "Galatasaray (Target-1)",
    "Fenerbahçe (Target-2)"
  ]
}
~~~~

</details>
