# QASPER paper 1706.06894

Public block 1 · 2 source chunks · [Exact data and annotations](4c1aa4b582fbaa.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/4c1aa4b582fbaa.md)

## Questions

<a name="q-9694f6b846301d401e87c4d0456a400913361db16c05503c"></a>

### Which sports clubs are the targets?

Question ID `9694f6b846301d401e87c4d0456a400913361db16c05503c`

<details><summary>References and reader answers</summary>

**Accepted references**

- Galatasaray, Fenerbahçe
- Galatasaray , Fenerbahçe

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | Galatasaray and Fenerbahçe | 80.00 |
| 512 original reader, JSON | Galatasaray and Fenerbahçe | 80.00 |
| 1,024 original reader, paragraphs | Galatasaray and Fenerbahçe | 80.00 |
| 1,024 original reader, JSON | Galatasaray, Fenerbahçe | 100.00 |
| 2,048 original reader, paragraphs | Galatasaray and Fenerbahçe | 80.00 |
| 2,048 original reader, JSON | Galatasaray and Fenerbahçe | 80.00 |
| 1,024 selected reader, paragraphs | Galatasaray and Fenerbahçe | 80.00 |
| 1,024 selected reader, JSON | Galatasaray, Fenerbahçe | 100.00 |
| Full paper, 1024 reader | Galatasaray and Fenerbahçe | 80.00 |
| Full paper, 1024 selected reader | Galatasaray and Fenerbahçe | 80.00 |
| Full paper, 2048 reader | Galatasaray and Fenerbahçe | 80.00 |
| Full paper, 512 reader | Galatasaray and Fenerbahçe | 80.00 |
| Full paper, stock reader | Galatasaray and Fenerbahçe. | 80.00 |
| stock recent text | Galatasaray and Fenerbahçe. | 80.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Galatasaray and Fenerbahçe. | 80.00 |
| stock json | Galatasaray and Fenerbahçe. | 80.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.

**Annotation 2** · text

> We have decided to consider tweets about popular sports clubs as our domain for stance detection. Considerable amounts of tweets are being published for sports-related events at every instant. Hence we have determined our targets as Galatasaray (namely Target-1) and Fenerbahçe (namely, Target-2) which are two of the most popular football clubs in Turkey. As is the case for the sentiment analysis tools, the outputs of the stance detection systems on a stream of tweets about these clubs can facilitate the use of the opinions of the football followers by these clubs.

</details>

## Notebook history

### Update 1 of 2

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 403 stored · 1 attempt(s) · accepted</summary>

> Stance detection classifies a text’s position on a target—such as an event, entity, or person—into Favor, Against, or Neither. It is a subtask of sentiment analysis, both applied mainly to social media content like tweets. While sentiment analysis assesses overall sentiment as positive, negative, or neutral, stance detection evaluates the author’s position toward a specific target. Stance detection systems support social media analysis, information retrieval, and opinion mining.
>
> Early approaches use sentiment and argumentative features, with automatic lexicons improving performance over baseline models. Dialogue structure and sequence models like HMMs outperform non-sequence models such as Naive Bayes in online debates. Topic-independent features—like denial, hedges, and punctuation—help detect disagreement. In student essays, linguistically motivated features with SVM or multivalued Naive Bayes outperform baselines. Wikipedia has been used to infer stances on controversial topics.
>
> Recent work includes bidirectional encoding for unseen targets, achieving state-of-the-art results on SemEval 2016 Twitter Stance Detection. SCIFNET detects stance communities from document collections. A Turkish tweet dataset with stance annotations for Galatasaray and Fenerbahçe is introduced—this is the first publicly available stance-annotated dataset for Turkish tweets, and the first in sports-related content. The dataset includes 700 tweets: 175 Favor and 175 Against for each club. It is balanced and publicly accessible via a CSV file.
>
> Baseline SVM classifiers using unigrams (with stopword filtering) were trained on this data. The models use Weka’s SMO algorithm with a linear kernel. Results show high precision, recall, and F-measure, especially for Favor, likely due to common positive expressions in Turkish sports tweets. Performance is better for Favor than Against, contrasting with some baseline systems where Against outperforms Favor. This dataset and baseline results provide a foundation for future Turkish stance detection research.

</details>

<details><summary>512 tokens · JSON · 271 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "data_set": "700 Turkish tweets, 175 Favor and 175 Against per target; publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
  "features_used": [
    "unigrams",
    "bigrams",
    "hashtags"
  ],
  "future_work": "Explore finer-grained classes, expand dataset, investigate topic-independent features like hedges, denial, punctuation.",
  "key_targets": [
    "Galatasaray",
    "Fenerbahçe"
  ],
  "limitations": "No 'Neither' class; limited dataset size; annotations focus on club-level stances, not individual players or management.",
  "models": "SVM with linear kernel (Weka, SMO algorithm); baseline for Turkish tweet stance detection.",
  "novelty": "First publicly available stance-annotated Turkish tweet dataset; first sports-related stance dataset in Turkish; first Turkish stance detection study.",
  "performance": "Higher precision and F-measure for Favor class; better for Target-1; 10-fold cross-validation results provided.",
  "preprocessing": "Stopword removal using extended Turkish stopword list.",
  "related_to": "Sentiment analysis, but focuses on stance toward specific entities or events rather than general sentiment.",
  "stance_detection": "Classification of text sentiment toward a target (Favor, Against, Neither) in NLP, often on social media like tweets."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 633 stored · 1 attempt(s) · accepted</summary>

> Stance detection identifies whether a text supports, opposes, or is neutral toward a specific target—such as a person, event, or organization—using classification outputs of Favor, Against, or Neither. It is a subtask of sentiment analysis, both focusing on social media content like tweets, though sentiment assesses overall positivity or negativity (Positive, Negative, Neutral), while stance evaluates position on a specific topic. Stance detection systems support social media analysis, information retrieval, and opinion mining, especially in online debates and public discourse.
>
> Early approaches combine sentiment and argumentative features with lexicons to improve performance over baseline models. Research shows dialogue structure and sequence models like Hidden Markov Models (HMMs) outperform non-sequence models such as Naive Bayes (NB) in detecting stances in online debates. Topic-independent features—such as agreement, denial, hedges, punctuation, and polarity—have also proven useful in identifying disagreements. In student essays, linguistically motivated features with multivalued NB and SVM models outperform baselines. Wikipedia has been used to infer stances on controversial topics through controversy extraction.
>
> Recent advances include bidirectional encoding for unseen targets, achieving state-of-the-art results on the SemEval 2016 Twitter Stance Detection corpus. SCIFNET introduces a stance-community detection method by building networks of users sharing similar stances on targets. A crowdsourced tweet dataset with stance and sentiment annotations for six topics enables analysis of stance-sentiment relationships. SemEval 2016 provided evaluation results for 19 systems across two subtasks, highlighting performance differences with and without training data.
>
> This study presents the first publicly available stance-annotated dataset for Turkish tweets, focusing on two popular Turkish football clubs: Galatasaray (Target-1) and Fenerbahçe (Target-2). The dataset includes 700 tweets—175 Favor and 175 Against for each target—filtered from a larger corpus of Turkish tweets collected between August 18 and September 6, 2015. The annotations are publicly available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv. The dataset is balanced and significant as it fills a gap in Turkish NLP resources, especially for sports-related content, which is rare in existing stance datasets.
>
> The study evaluates SVM classifiers using unigram, bigram, and hashtag features. Preprocessing removes Turkish stopwords from the dataset using a slightly extended version of a standard Turkish stopword list. Classifiers are trained using Weka’s SMO algorithm with a linear kernel. Results show strong performance, particularly for Target-1, with higher precision and F-measure for the Favor class. This may stem from common positive expressions in Turkish sports discourse. Notably, unlike some baseline systems in SemEval 2016, which show better performance for the Against class, this study finds Favor performs better, possibly due to linguistic patterns in positive sentiment expression. The dataset and baseline results provide a foundation for future Turkish stance detection research.

</details>

<details><summary>1,024 tokens · JSON · 427 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "datasets": [
    {
      "method": "bidirectional conditional encoding",
      "name": "SemEval 2016 Twitter Stance Detection",
      "result": "state-of-the-art performance",
      "target": "unseen targets"
    },
    {
      "annotation": "publicly available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
      "name": "Turkish Stance Detection Tweet Dataset",
      "notes": "first publicly available stance-annotated dataset for Turkish; first sports-related stance dataset; excludes 'Neither' class",
      "size": 700,
      "split": "175 Favor, 175 Against per target",
      "targets": [
        "Galatasaray",
        "Fenerbahçe"
      ]
    }
  ],
  "future_work": [
    "include 'Neither' class",
    "expand to other domains",
    "investigate finer-grained stance classes",
    "develop topic-independent features for disagreement detection"
  ],
  "key_features": [
    "sentiment",
    "arguing features",
    "dialogue structure",
    "topic-independent features (agreement, cue words, denial, hedges, duration, polarity, punctuation)",
    "linguistically-motivated features"
  ],
  "key_findings": "SVM with unigrams performs well on Turkish tweets; Favor class shows higher performance than Against due to common positive expressions; results differ from baseline studies, suggesting language-specific patterns in sports discourse",
  "limitations": [
    "small dataset size",
    "excludes 'Neither' class",
    "annotations limited to explicit mentions of clubs"
  ],
  "models": [
    "Naive Bayes (NB)",
    "Hidden Markov Models (HMMs)",
    "Support Vector Machines (SVM)",
    "Bidirectional Conditional Encoding"
  ],
  "performance": "HMMs outperform NB in stance detection; SVM with unigrams achieves strong baseline performance; F-Measure higher for Favor than Against in Turkish tweets.",
  "stance_detection": "Classification of text sentiment toward a target (e.g., entity, event) into Favor, Against, or Neither. A subtask of sentiment analysis, focused on opinions about specific topics in social media texts like tweets.",
  "study_contributions": [
    "first stance detection study in Turkish tweets",
    "first publicly available stance-annotated Turkish dataset with sports targets",
    "baseline SVM evaluation using unigrams, bigrams, hashtags"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 581 stored · 1 attempt(s) · accepted</summary>

> Stance detection classifies a text’s position on a target—such as a person, event, or entity—into one of three categories: Favor, Against, or Neither. It is a subtask of sentiment analysis, both focusing on social media content like tweets, though sentiment assesses overall tone (positive, negative, neutral), while stance evaluates opinion toward a specific target. Stance detection systems support social media analysis, information retrieval, and opinion mining. Early approaches use sentiment and argumentative features, with some leveraging dialogue structure or linguistic cues like denial, hedges, and polarity. Research shows sequence models like HMMs outperform non-sequence models such as Naive Bayes in online debates. Topic-independent features have also been effective in detecting disagreement. In student essays, linguistically motivated features with SVM or multivalued Naive Bayes improve performance over baselines. Wikipedia has been used to infer stances on controversial topics. Recent advances include bidirectional encoding for unseen targets, achieving state-of-the-art results on the SemEval 2016 Twitter Stance Detection corpus. SCIFNET proposes stance-community detection by building networks from stance-coherent documents. A crowdsourced tweet dataset with stance and sentiment annotations for six targets has been proposed. SemEval 2016 provided a shared task with evaluation results for 19 systems across two subtasks.
>
> This paper introduces the first publicly available stance-annotated dataset for Turkish tweets, focusing on two popular Turkish football clubs: Galatasaray (Target-1) and Fenerbahçe (Target-2). The dataset consists of 700 tweets—175 favorable and 175 against each target—filtered from a larger corpus of Turkish tweets collected between August 18 and September 6, 2015. Only tweets explicitly mentioning the clubs were included, and no "Neither" annotations were made. The dataset is balanced and available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv. It is significant as the first Turkish stance dataset and the first sports-related one, addressing a scarcity of annotated data and linguistic tools for Turkish. The study also evaluates SVM classifiers using unigram, bigram, and hashtag features. Preprocessing removes Turkish stopwords from the dataset using a slightly extended version of a standard stopword list. The SVM models, trained with Weka’s SMO algorithm and linear kernel, achieve strong performance via 10-fold cross-validation. Results show higher precision and F-measure for the Favor class, likely due to common positive expressions in Turkish sports discourse. This pattern contrasts with earlier baseline systems, which reported better performance for the Against class. The findings provide a baseline for future Turkish stance detection research and highlight the potential of sports-related content in social media analysis.

</details>

<details><summary>2,048 tokens · JSON · 608 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "common_domains": [
    "social media texts",
    "tweets",
    "online debates",
    "student essays"
  ],
  "future_directions": [
    "explore Neither class",
    "fine-grained stance classification",
    "expand to other domains",
    "develop multilingual stance models",
    "integrate sentiment and stance analysis"
  ],
  "key_features": [
    "sentiment",
    "arguing features",
    "dialogue structure",
    "topic-independent features (agreement, cue words, denial, hedges, duration, polarity, punctuation)"
  ],
  "notable_studies": [
    "BIBREF2: sentiment+arguing features improve over baseline systems",
    "BIBREF3: dialogue structure improves stance detection",
    "BIBREF4: HMMs outperform Naive Bayes in online debates",
    "BIBREF5: topic-independent features useful for disagreement detection",
    "BIBREF6: linguistically-motivated features + SVM/Naive Bayes outperform baselines in student essays",
    "BIBREF7: Wikipedia used to infer stances on controversial topics",
    "BIBREF8: bidirectional encoding achieves SOTA on SemEval 2016",
    "BIBREF9: SCIFNET detects stance communities from document collections",
    "BIBREF10: crowdsourced Turkish tweet dataset with stance and sentiment annotations"
  ],
  "performance_improvements": [
    "sequence models (e.g., HMMs) outperform non-sequence models (e.g., Naive Bayes)",
    "bidirectional conditional encoding achieves state-of-the-art on SemEval 2016 Twitter Stance Detection"
  ],
  "related_to": "sentiment analysis but focuses on stance toward specific targets rather than general sentiment",
  "stance_detection": "classification of author's position on a target (e.g., entity, event) into Favor, Against, or Neither",
  "svm_baseline_results": {
    "evaluation": "10-fold cross-validation",
    "method": "SVM with unigrams",
    "metrics": {
      "f_measure": "favor > against",
      "precision": "favor > against",
      "recall": "favor > against",
      "target1": "higher performance than target2",
      "target2": "slightly lower performance"
    },
    "observation": "positive stances use common terms more frequently than negative ones; opposite to baseline systems in BIBREF0 where Against outperformed Favor",
    "preprocessing": "stopword removal using extended list from BIBREF12/BIBREF13",
    "tool": "Weka with SMO algorithm and linear kernel"
  },
  "turkish_tweet_dataset": {
    "annotation": "publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
    "balance": "balanced",
    "columns": [
      "tweet_id",
      "target_name",
      "stance (Favor/Against)"
    ],
    "exclusions": "no Neither class; tweets with club management or players as targets are annotated under club as target",
    "format": "CSV",
    "significance": "first publicly available stance-annotated Turkish dataset; first sports-related stance dataset in Turkish",
    "size": 700,
    "split": {
      "against": 175,
      "favor": 175
    },
    "target_clubs": [
      "Galatasaray (Target-1)",
      "Fenerbahçe (Target-2)"
    ]
  }
}
~~~~

</details>

### Update 2 of 2

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 420 stored · 1 attempt(s) · accepted</summary>

> Stance detection identifies a text’s position—Favor, Against, or Neither—toward a specific target, such as a person, event, or entity. It is a subtask of sentiment analysis, applied especially to social media content like tweets. While sentiment analysis assesses overall emotion, stance detection focuses on the author’s explicit or implicit position. This task supports opinion mining, information retrieval, and social media analysis.
>
> A new Turkish stance detection dataset is introduced, the first of its kind in Turkish and the first sports-related stance-annotated dataset. It includes 700 tweets: 175 Favor and 175 Against for two popular Turkish sports clubs, Galatasaray and Fenerbahçe. The data is balanced and publicly available in CSV format. Unlike prior datasets that split data into training and test sets, this study uses 10-fold cross-validation on the full dataset, providing robust evaluation.
>
> SVM classifiers with unigram features (using Weka’s SMO algorithm and linear kernel) achieve high precision, recall, and F-measure, especially for Favor, due to common positive expressions in Turkish sports tweets. Performance is better for Favor than Against, consistent with broader sentiment analysis findings where positive sentiment often outperforms negative. Bigram features, though theoretically beneficial, yield poor results, likely due to the dataset’s small size. Unigram features thus outperform bigrams in this context.
>
> Adding hashtag presence as a feature slightly reduces F-measure for Target-1 (by 0.5%) but improves it for Target-2 by 1.8%, suggesting hashtags may help detect stance in certain contexts. While the small dataset limits definitive conclusions, the improvement for Target-2 is encouraging and supports future exploration of hashtag use.
>
> This work provides foundational reference results for Turkish stance detection, including baseline SVM models and cross-validation performance. The dataset and results serve as a starting point for future research, with potential for expansion to larger datasets and more complex features. Future work includes testing n-gram models and other hashtag-based features on extended data.

</details>

<details><summary>512 tokens · JSON · 385 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "data_set": "700 Turkish tweets, 175 Favor and 175 Against per target; publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
  "features_used": [
    "unigrams",
    "bigrams",
    "hashtags"
  ],
  "future_work": "Expand dataset, test ngram-based features (especially bigrams) on extended data, explore hashtag usage beyond existence, compare results with existing stance detection literature, investigate topic-independent features like hedges and denial.",
  "key_targets": [
    "Galatasaray",
    "Fenerbahçe"
  ],
  "limitations": "No 'Neither' class; limited dataset size; annotations focus on club-level stances, not individual players or management; small data size limits robust conclusions on hashtag impact.",
  "models": "SVM with linear kernel (Weka, SMO algorithm); unigram and bigram features; unigrams + hashtags as combined feature set; 10-fold cross-validation on full dataset.",
  "novelty": "First publicly available stance-annotated Turkish tweet dataset; first sports-related stance dataset in Turkish; first Turkish stance detection study; provides reference F-measure results for comparison.",
  "performance": "Higher precision and F-measure for Favor class; better for Target-1; F-measure for Target-2 improved by 1.8% with hashtags; slight 0.5% drop in F-measure for Target-1 with hashtags; unigram features outperform bigrams; small dataset limits generalization.",
  "preprocessing": "Stopword removal using extended Turkish stopword list.",
  "related_to": "Sentiment analysis, but focuses on stance toward specific entities or events rather than general sentiment.",
  "stance_detection": "Classification of text sentiment toward a target (Favor, Against, Neither) in NLP, often on social media like tweets; stance detection is a new area in NLP, closely related to sentiment analysis."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 549 stored · 1 attempt(s) · accepted</summary>

> Stance detection determines whether a text supports, opposes, or is neutral toward a specific target—such as a person, event, or organization—using classifications of Favor, Against, or Neither. It is a subtask of sentiment analysis, though while sentiment evaluates overall positivity or negativity, stance focuses on a specific position in discourse. This study presents the first publicly available stance-annotated dataset for Turkish tweets, centered on two popular Turkish football clubs: Galatasaray and Fenerbahçe. The dataset includes 700 tweets—175 Favor and 175 Against for each club—collected between August 18 and September 6, 2015, and is balanced to ensure fair evaluation. Annotations are available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv, filling a critical gap in Turkish NLP resources, especially for sports-related content.
>
> The dataset excludes neutral tweets, focusing only on Favor or Against classifications. Unlike some prior datasets that split data into training and test sets, this study uses 10-fold cross-validation across the entire dataset, providing robust and generalizable evaluation results. SVM classifiers were evaluated using unigram, bigram, and hashtag features. Preprocessing removes Turkish stopwords using an extended stopword list. Results show strong performance, particularly for Galatasaray (Target-1), with higher precision and F-measure in the Favor class—likely due to common positive expressions in Turkish sports discourse. This aligns with findings in sentiment analysis, where positive sentiment often outperforms negative in SVM systems.
>
> Bigram features alone yield poor performance, possibly due to the small dataset size. Unigram features consistently outperform bigrams, suggesting they are more effective for Turkish stance detection in this context. Adding hashtag presence as a feature slightly reduces F-measure for Target-1 by 0.5% but improves it by 1.8% for Target-2, offering encouraging evidence that hashtags can enhance stance detection, especially for oppositional sentiment. While these results are preliminary due to data size, they support the potential of hashtag features in future models. The study’s SVM results serve as a benchmark for future Turkish stance detection systems, highlighting the utility of unigram features and hashtag inclusion.
>
> This work marks the first Turkish stance dataset and the first sports-related one in the language. It provides both a valuable annotated corpus and baseline performance metrics for SVM classifiers. Future research should expand the dataset, test n-gram models on larger scales, and explore deeper integration of hashtags and discourse patterns. These efforts will strengthen the foundation for Turkish stance detection in social media and public discourse.

</details>

<details><summary>1,024 tokens · JSON · 524 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "datasets": [
    {
      "method": "bidirectional conditional encoding",
      "name": "SemEval 2016 Twitter Stance Detection",
      "result": "state-of-the-art performance",
      "target": "unseen targets"
    },
    {
      "annotation": "publicly available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
      "name": "Turkish Stance Detection Tweet Dataset",
      "notes": "first publicly available stance-annotated dataset for Turkish; first sports-related stance dataset; excludes 'Neither' class",
      "size": 700,
      "split": "175 Favor, 175 Against per target",
      "targets": [
        "Galatasaray",
        "Fenerbahçe"
      ]
    }
  ],
  "future_work": [
    "include 'Neither' class",
    "expand to other domains",
    "investigate finer-grained stance classes",
    "develop topic-independent features for disagreement detection",
    "explore hashtag usage in stance detection",
    "conduct experiments on extended datasets",
    "compare results with existing literature"
  ],
  "key_features": [
    "sentiment",
    "arguing features",
    "dialogue structure",
    "topic-independent features (agreement, cue words, denial, hedges, duration, polarity, punctuation)",
    "linguistically-motivated features",
    "hashtag presence"
  ],
  "key_findings": "SVM with unigrams performs well on Turkish tweets; Favor class shows higher performance than Against due to common positive expressions; results align with sentiment analysis trends (positive > negative); adding hashtags slightly improves Target-2 F-Measure by 1.8% but reduces Target-1 by 0.5%; unigram features outperform bigrams due to dataset size limitations",
  "limitations": [
    "small dataset size",
    "excludes 'Neither' class",
    "annotations limited to explicit mentions of clubs",
    "limited generalizability due to small scale"
  ],
  "models": [
    "Naive Bayes (NB)",
    "Hidden Markov Models (HMMs)",
    "Support Vector Machines (SVM)",
    "Bidirectional Conditional Encoding"
  ],
  "performance": "HMMs outperform NB; SVM with unigrams achieves strong baseline; F-Measure higher for Favor than Against; unigram-based SVMs outperform bigram-based ones; hashtag addition improves Target-2 performance",
  "stance_detection": "Classification of text sentiment toward a target (e.g., entity, event) into Favor, Against, or Neither. A subtask of sentiment analysis, focused on opinions about specific topics in social media texts like tweets.",
  "study_contributions": [
    "first stance detection study in Turkish tweets",
    "first publicly available stance-annotated Turkish dataset with sports targets",
    "baseline SVM evaluation using unigrams, bigrams, hashtags",
    "10-fold cross-validation results provided as reference for future systems"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 518 stored · 1 attempt(s) · accepted</summary>

> Stance detection identifies a text’s position on a specific target—such as a person, event, or entity—into Favor, Against, or Neither. It is a subtask of sentiment analysis, though while sentiment evaluates overall tone, stance focuses on opinion toward a particular subject. This paper introduces the first publicly available stance-annotated dataset for Turkish tweets, centered on two popular Turkish football clubs: Galatasaray and Fenerbahçe. The dataset includes 700 tweets—175 favorable and 175 against each club—collected between August 18 and September 6, 2015, with only tweets explicitly mentioning the clubs included. No "Neither" annotations were made, making the dataset binary and focused on clear expressions of support or opposition. The data is balanced and available in CSV format at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv, filling a critical gap in Turkish-language and sports-related stance data.
>
> The study evaluates SVM classifiers using unigram, bigram, and hashtag features. Preprocessing removes Turkish stopwords using an extended stopword list. Models are trained with Weka’s SMO algorithm and a linear kernel, evaluated via 10-fold cross-validation on the full dataset, unlike prior datasets that split data into training and test sets. Results show higher precision and F-measure for the Favor class, consistent with common positive expressions in Turkish sports discourse. This mirrors findings in sentiment analysis, where positive sentiment often outperforms negative in F-measure. In contrast, bigram-only features yield poor performance, likely due to the dataset’s small size, suggesting unigram features are more effective in this context. Adding hashtag presence as a feature slightly reduces F-measure for Galatasaray (0.5%) but improves it by 1.8% for Fenerbahçe, offering early evidence of hashtags’ potential in stance detection.
>
> These results serve as a baseline for future Turkish stance detection research and demonstrate the utility of unigram-based and hashtag-related features in SVM models. The findings align with prior sentiment analysis trends, where positive classes often perform better. While the dataset’s limited size restricts definitive conclusions, the observed improvements with hashtags suggest further exploration is warranted. Future work includes expanding the dataset, testing n-gram models on larger corpora, and investigating more sophisticated feature combinations. This study marks a foundational step in Turkish stance detection, providing both a valuable annotated dataset and reference performance metrics for researchers in the field.

</details>

<details><summary>2,048 tokens · JSON · 608 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "common_domains": [
    "social media texts",
    "tweets",
    "online debates",
    "student essays"
  ],
  "future_directions": [
    "explore Neither class",
    "fine-grained stance classification",
    "expand to other domains",
    "develop multilingual stance models",
    "integrate sentiment and stance analysis"
  ],
  "key_features": [
    "sentiment",
    "arguing features",
    "dialogue structure",
    "topic-independent features (agreement, cue words, denial, hedges, duration, polarity, punctuation)"
  ],
  "notable_studies": [
    "BIBREF2: sentiment+arguing features improve over baseline systems",
    "BIBREF3: dialogue structure improves stance detection",
    "BIBREF4: HMMs outperform Naive Bayes in online debates",
    "BIBREF5: topic-independent features useful for disagreement detection",
    "BIBREF6: linguistically-motivated features + SVM/Naive Bayes outperform baselines in student essays",
    "BIBREF7: Wikipedia used to infer stances on controversial topics",
    "BIBREF8: bidirectional encoding achieves SOTA on SemEval 2016",
    "BIBREF9: SCIFNET detects stance communities from document collections",
    "BIBREF10: crowdsourced Turkish tweet dataset with stance and sentiment annotations"
  ],
  "performance_improvements": [
    "sequence models (e.g., HMMs) outperform non-sequence models (e.g., Naive Bayes)",
    "bidirectional conditional encoding achieves state-of-the-art on SemEval 2016 Twitter Stance Detection"
  ],
  "related_to": "sentiment analysis but focuses on stance toward specific targets rather than general sentiment",
  "stance_detection": "classification of author's position on a target (e.g., entity, event) into Favor, Against, or Neither",
  "svm_baseline_results": {
    "evaluation": "10-fold cross-validation",
    "method": "SVM with unigrams",
    "metrics": {
      "f_measure": "favor > against",
      "precision": "favor > against",
      "recall": "favor > against",
      "target1": "higher performance than target2",
      "target2": "slightly lower performance"
    },
    "observation": "positive stances use common terms more frequently than negative ones; opposite to baseline systems in BIBREF0 where Against outperformed Favor",
    "preprocessing": "stopword removal using extended list from BIBREF12/BIBREF13",
    "tool": "Weka with SMO algorithm and linear kernel"
  },
  "turkish_tweet_dataset": {
    "annotation": "publicly available at http://ceng.metu.edu.tr/e120329/Turkish_Stance_Detection_Tweet_Dataset.csv",
    "balance": "balanced",
    "columns": [
      "tweet_id",
      "target_name",
      "stance (Favor/Against)"
    ],
    "exclusions": "no Neither class; tweets with club management or players as targets are annotated under club as target",
    "format": "CSV",
    "significance": "first publicly available stance-annotated Turkish dataset; first sports-related stance dataset in Turkish",
    "size": 700,
    "split": {
      "against": 175,
      "favor": 175
    },
    "target_clubs": [
      "Galatasaray (Target-1)",
      "Fenerbahçe (Target-2)"
    ]
  }
}
~~~~

</details>
