# Stock evaluation · QASPER paper 2002.04181

[All stock questions](../README.md) · [Exact case data](aabe69dda92df0.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/aabe69dda92df0.md) · [Original model calls](../raw/block-04.zip)

Stock Qwen3-4B-Instruct-2507 read 2,112 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-4f1d5a7b6c42269c845959f8a8d7ef95cb7e0c122c9a721c"></a>

### Which toolkits do they use?

Question ID `4f1d5a7b6c42269c845959f8a8d7ef95cb7e0c122c9a721c`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- BIBREF17, BIBREF18, TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, Stanford NLP NER BIBREF21
- BIBREF23, BIBREF17, BIBREF18, BIBREF19, BIBREF24, BIBREF25, BIBREF26

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | NLTK, Stanford CoreNLP, TwitterNLP, SentiStrength, TensiStrength, CogComp-NLP, Stanford NLP NER, spaCy. | 50.00 |
| Recent text | NLTK, Stanford CoreNLP, TwitterNLP, SentiStrength, TensiStrength, CogComp-NLP, Stanford NLP NER, spaCy. | 50.00 |
| Bullet notebook | Rosette, Google Cloud, TensiStrength, TwitterNLP, Stanford NER, CogComp-NLP, spaCy. | 45.45 |
| JSON notebook | NLTK, Stanford CoreNLP, TwitterNLP, CogComp-NLP, Rosette, Google Cloud, TensiStrength. | 36.36 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> Among commercial NLP toolkits (e.g., BIBREF14, BIBREF15, BIBREF16), we selected BIBREF17 and BIBREF18 for our experiments, which, to the best of our knowledge, are the only publicly accessible commercial APIs for the task of entity-level sentiment analysis that is agnostic to the text domain. We also report results of TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, and Stanford NLP NER BIBREF21.

**Annotation 2** · text

> We conducted two sets of experiments. In the first set, we used BIBREF23, BIBREF17, and BIBREF18, for entity-level sentiment analysis; in the second set, BIBREF17, BIBREF19, BIBREF24, BIBREF25, and BIBREF26, BIBREF18 for named-entity recognition.


</details>

<a name="q-188fe9331293312465b4564e11ab36dfbcb37191e62a969c"></a>

### Is datasets for sentiment analysis balanced?

Question ID `188fe9331293312465b4564e11ab36dfbcb37191e62a969c`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- No

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | No | 100.00 |
| Recent text | No | 100.00 |
| Bullet notebook | unanswerable | 0.00 |
| JSON notebook | unanswerable | 0.00 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> In the sentiment analysis experiments, we found that a tweet may contain multiple sentiments. The groundtruth labels contain 210 positive sentiments, 521 neutral sentiments, and 305 negative sentiments to the candidates. We measured the CCR, across all tweets, to be 31.7% for Rosette Text Analytics, 43.2% for Google Cloud, 44.2% for TensiStrength, and 74.7% for the crowdworkers. This means the difference between the performance of the tools and the crowdworkers is significant – more than 30 percent points.


</details>

## Full article

The 2 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](aabe69dda92df0.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 2</summary>

> Introduction
> As social media, specially Twitter, takes on an influential role in presidential elections in the U.S., natural language processing of political tweets BIBREF0 has the potential to help with nowcasting and forecasting of election results as well as identifying the main issues with a candidate – tasks of much interest to journalists, political scientists, and campaign organizers BIBREF1. As a methodology to obtain training data for a machine learning system that analyzes political tweets, BIBREF2 devised a crowdsourcing scheme with variable crowdworker numbers based on the difficulty of the annotation task. They provided a dataset of tweets where the sentiments towards political candidates were labeled both by experts in political communication and by crowdworkers who were likely not domain experts. BIBREF2 revealed that crowdworkers can match expert performance relatively accurately and in a budget-efficient manner. Given this result, the authors envisioned future work in which groundtruth labels would be crowdsourced for a large number of tweets and then used to design an automated NLP tool for political tweet analysis.
> The question we address here is: How accurate are existing NLP tools for political tweet analysis? These tools would provide a baseline performance that any new machine learning system for political tweet analysis would compete against. We here explore whether existing NLP systems can answer the questions "What sentiment?" and "Towards whom?" accurately for the dataset of political tweets provided by BIBREF2. In our analysis, we include NLP tools with publicly-available APIs, even if the tools were not specifically designed for short texts like tweets, and, in particular, political tweets.
> Our experiments reveal that the task of entity-level sentiment analysis is difficult for existing tools to answer accurately while the recognition of the entity, here, which politician, was easier.
> NLP Toolkits
> NLP toolkits typically have the following capabilities: tokenization, part-of-speech (PoS) tagging, chunking, named entity recognition and sentiment analysis. In a study by BIBREF3, it is shown that the well-known NLP toolkits NLTK BIBREF4, Stanford CoreNLP BIBREF5, and TwitterNLP BIBREF6 have tokenization, PoS tagging and NER modules in their pipelines. There are two main approaches for NER: (1) rule-based and (2) statistical or machine learning based. The most ubiquitous algorithms for sequence tagging use Hidden Markov Models BIBREF7, Maximum Entropy Markov Models BIBREF7, BIBREF8, or Conditional Random Fields BIBREF9. Recent works BIBREF10, BIBREF11 have used recurrent neural networks with attention modules for NER.
> Sentiment detection tools like SentiStrength BIBREF12 and TensiStrength BIBREF13 are rule-based tools, relying on various dictionaries of emoticons, slangs, idioms, and ironic phrases, and set of rules that can detect the sentiment of a sentence overall or a targeted sentiment. Given a list of keywords, TensiStrength (similar to SentiStrength) reports the sentiment towards selected entities in a sentence, based on five levels of relaxation and five levels of stress.
> Among commercial NLP toolkits (e.g., BIBREF14, BIBREF15, BIBREF16), we selected BIBREF17 and BIBREF18 for our experiments, which, to the best of our knowledge, are the only publicly accessible commercial APIs for the task of entity-level sentiment analysis that is agnostic to the text domain. We also report results of TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, and Stanford NLP NER BIBREF21.
> Dataset and Analysis Methodology
> We used the 1,000-tweet dataset by BIBREF2 that contains the named-entities labels and entity-level sentiments for each of the four 2016 presidential primary candidates Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz, provided by crowdworkers, and by experts in political communication, whose labels are considered groundtruth. The crowdworkers were located in the US and hired on the BIBREF22 platform. For the task of entity-level sentiment analysis, a 3-scale rating of "negative," "neutral," and "positive" was used by the annotators.
> BIBREF2 proposed a decision tree approach for computing the number of crowdworkers who should analyze a tweet based on the difficulty of the task. Tweets are labeled by 2, 3, 5, or 7 workers based on the difficulty of the task and the level of disagreement between the crowdworkers. The model computes the number of workers based on how long a tweet is, the presence of a link in a tweet, and the number of present sarcasm signals. Sarcasm is often used in political tweets and causes disagreement between the crowdworkers. The tweets that are deemed to be sarcastic by the decision tree model, are expected to be more difficult to annotate, and hence are allocated more crowdworkers to work on.
> We conducted two sets of experiments. In the first set, we used BIBREF23, BIBREF17, and BIBREF18, for entity-level sentiment analysis; in the second set, BIBREF17, BIBREF19, BIBREF24, BIBREF25, and BIBREF26, BIBREF18 for named-entity recognition.
> In the experiments that we conducted with TwitterNLP for named-entity recognition, we worked with the default values of the model. Furthermore, we selected the 3-class Stanford NER model, which uses the classes “person,” “organization,” and “location” because it resulted in higher accuracy compared to the 7-class model. For CogComp-NLP NER we used Ontonotes 5.0 NER model BIBREF27. For spaCy NER we used the `en_core_web_lg' model.
> We report the experimental results for our two tasks in terms of the correct classification rate (CCR). For sentiment analysis, we have a three-class problem (positive, negative, and neutral), where the classes are mutually exclusive. The CCR, averaged for a set of tweets, is defined to be the number of correctly-predicted sentiments over the number of groundtruth sentiments in these tweets. For NER, we consider that each tweet may reference up to four candidates, i.e., targeted entities. The CCR, averaged for a set of tweets, is the number of correctly predicted entities (candidates) over the number of groundtruth entities (candidates) in this set.
> Results and Discussion
> The dataset of 1,000 randomly selected tweets contains more than twice as many tweets about Trump than about the other candidates. In the named-entity recognition experiment, the average CCR of crowdworkers was 98.6%, while the CCR of the automated systems ranged from 77.2% to 96.7%. For four of the automated systems, detecting the entity Trump was more difficult than the other entities (e.g., spaCy 72.7% for the entity Trump vs. above 91% for the other entities). An example of incorrect NER is shown in Figure FIGREF1 top. The difficulties the automated tools had in NER may be explained by the fact that the tools were not trained on tweets, except for TwitterNLP, which was not in active development when the data was created BIBREF1.
> In the sentiment analysis experiments, we found that a tweet may contain multiple sentiments. The groundtruth labels contain 210 positive sentiments, 521 neutral sentiments, and 305 negative sentiments to the candidates. We measured the CCR, across all tweets, to be 31.7% for Rosette Text Analytics, 43.2% for Google Cloud, 44.2% for TensiStrength, and 74.7% for the crowdworkers. This means the difference between the performance of the tools and the crowdworkers is significant – more than 30 percent points.
> Crowdworkers correctly identified 62% of the neutral, 85% of the positive, and 92% of the negative sentiments. Google Cloud correctly identified 88% of the neutral sentiments, but only 3% of the positive, and 19% of the negative sentiments. TensiStrength correctly identified 87.2% of the neutral sentiments, but 10.5% of the positive, and 8.1% of the negative sentiments. Rosette Text Analytics correctly identified 22.7% of neutral sentiments, 38.1% of negative sentiments and 40.9% of positive sentiments. The lowest and highest CCR pertains to tweets about Trump and Sanders for both Google Cloud and TensiStrength, Trump and Clinton for Rosette Text Analytics, and Clinton and Cruz for crowdworkers. An example of incorrect ELS analysis is shown in Figure FIGREF1 bottom.
> Conclusions and Future Work
> Our results show that existing NLP systems cannot accurately perform sentiment analysis of political tweets in the dataset we experimented with. Labeling by humans, even non-expert crowdworkers, yields accuracy results that are well above the results of existing automated NLP systems. In future work we will therefore use a crowdworker-labeled dataset to train a new machine-learning based NLP system for tweet analysis. We will ensure that the training data is balanced among classes. Our plan is to use state-of-the-art deep neural networks and compare their performance for entity-level sentiment analysis of political tweets.
> Acknowledgments
> Partial support of this work by the Hariri Institute for Computing and Computational Science &amp; Engineering at Boston University (to L.G.) and a Google Faculty Research Award (to M.B. and L.G.) is gratefully acknowledged.

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 2</summary>

> Additionally, we would like to thank Daniel Khashabi for his help in running the CogComp-NLP Python API and Mike Thelwal for his help with TensiStrength. We are also grateful to the Stanford NLP group for clarifying some of the questions we had with regards to the Stanford NER tool.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

> ists, and campaign organizers BIBREF1. As a methodology to obtain training data for a machine learning system that analyzes political tweets, BIBREF2 devised a crowdsourcing scheme with variable crowdworker numbers based on the difficulty of the annotation task. They provided a dataset of tweets where the sentiments towards political candidates were labeled both by experts in political communication and by crowdworkers who were likely not domain experts. BIBREF2 revealed that crowdworkers can match expert performance relatively accurately and in a budget-efficient manner. Given this result, the authors envisioned future work in which groundtruth labels would be crowdsourced for a large number of tweets and then used to design an automated NLP tool for political tweet analysis.
> The question we address here is: How accurate are existing NLP tools for political tweet analysis? These tools would provide a baseline performance that any new machine learning system for political tweet analysis would compete against. We here explore whether existing NLP systems can answer the questions "What sentiment?" and "Towards whom?" accurately for the dataset of political tweets provided by BIBREF2. In our analysis, we include NLP tools with publicly-available APIs, even if the tools were not specifically designed for short texts like tweets, and, in particular, political tweets.
> Our experiments reveal that the task of entity-level sentiment analysis is difficult for existing tools to answer accurately while the recognition of the entity, here, which politician, was easier.
> NLP Toolkits
> NLP toolkits typically have the following capabilities: tokenization, part-of-speech (PoS) tagging, chunking, named entity recognition and sentiment analysis. In a study by BIBREF3, it is shown that the well-known NLP toolkits NLTK BIBREF4, Stanford CoreNLP BIBREF5, and TwitterNLP BIBREF6 have tokenization, PoS tagging and NER modules in their pipelines. There are two main approaches for NER: (1) rule-based and (2) statistical or machine learning based. The most ubiquitous algorithms for sequence tagging use Hidden Markov Models BIBREF7, Maximum Entropy Markov Models BIBREF7, BIBREF8, or Conditional Random Fields BIBREF9. Recent works BIBREF10, BIBREF11 have used recurrent neural networks with attention modules for NER.
> Sentiment detection tools like SentiStrength BIBREF12 and TensiStrength BIBREF13 are rule-based tools, relying on various dictionaries of emoticons, slangs, idioms, and ironic phrases, and set of rules that can detect the sentiment of a sentence overall or a targeted sentiment. Given a list of keywords, TensiStrength (similar to SentiStrength) reports the sentiment towards selected entities in a sentence, based on five levels of relaxation and five levels of stress.
> Among commercial NLP toolkits (e.g., BIBREF14, BIBREF15, BIBREF16), we selected BIBREF17 and BIBREF18 for our experiments, which, to the best of our knowledge, are the only publicly accessible commercial APIs for the task of entity-level sentiment analysis that is agnostic to the text domain. We also report results of TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, and Stanford NLP NER BIBREF21.
> Dataset and Analysis Methodology
> We used the 1,000-tweet dataset by BIBREF2 that contains the named-entities labels and entity-level sentiments for each of the four 2016 presidential primary candidates Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz, provided by crowdworkers, and by experts in political communication, whose labels are considered groundtruth. The crowdworkers were located in the US and hired on the BIBREF22 platform. For the task of entity-level sentiment analysis, a 3-scale rating of "negative," "neutral," and "positive" was used by the annotators.
> BIBREF2 proposed a decision tree approach for computing the number of crowdworkers who should analyze a tweet based on the difficulty of the task. Tweets are labeled by 2, 3, 5, or 7 workers based on the difficulty of the task and the level of disagreement between the crowdworkers. The model computes the number of workers based on how long a tweet is, the presence of a link in a tweet, and the number of present sarcasm signals. Sarcasm is often used in political tweets and causes disagreement between the crowdworkers. The tweets that are deemed to be sarcastic by the decision tree model, are expected to be more difficult to annotate, and hence are allocated more crowdworkers to work on.
> We conducted two sets of experiments. In the first set, we used BIBREF23, BIBREF17, and BIBREF18, for entity-level sentiment analysis; in the second set, BIBREF17, BIBREF19, BIBREF24, BIBREF25, and BIBREF26, BIBREF18 for named-entity recognition.
> In the experiments that we conducted with TwitterNLP for named-entity recognition, we worked with the default values of the model. Furthermore, we selected the 3-class Stanford NER model, which uses the classes “person,” “organization,” and “location” because it resulted in higher accuracy compared to the 7-class model. For CogComp-NLP NER we used Ontonotes 5.0 NER model BIBREF27. For spaCy NER we used the `en_core_web_lg' model.
> We report the experimental results for our two tasks in terms of the correct classification rate (CCR). For sentiment analysis, we have a three-class problem (positive, negative, and neutral), where the classes are mutually exclusive. The CCR, averaged for a set of tweets, is defined to be the number of correctly-predicted sentiments over the number of groundtruth sentiments in these tweets. For NER, we consider that each tweet may reference up to four candidates, i.e., targeted entities. The CCR, averaged for a set of tweets, is the number of correctly predicted entities (candidates) over the number of groundtruth entities (candidates) in this set.
> Results and Discussion
> The dataset of 1,000 randomly selected tweets contains more than twice as many tweets about Trump than about the other candidates. In the named-entity recognition experiment, the average CCR of crowdworkers was 98.6%, while the CCR of the automated systems ranged from 77.2% to 96.7%. For four of the automated systems, detecting the entity Trump was more difficult than the other entities (e.g., spaCy 72.7% for the entity Trump vs. above 91% for the other entities). An example of incorrect NER is shown in Figure FIGREF1 top. The difficulties the automated tools had in NER may be explained by the fact that the tools were not trained on tweets, except for TwitterNLP, which was not in active development when the data was created BIBREF1.
> In the sentiment analysis experiments, we found that a tweet may contain multiple sentiments. The groundtruth labels contain 210 positive sentiments, 521 neutral sentiments, and 305 negative sentiments to the candidates. We measured the CCR, across all tweets, to be 31.7% for Rosette Text Analytics, 43.2% for Google Cloud, 44.2% for TensiStrength, and 74.7% for the crowdworkers. This means the difference between the performance of the tools and the crowdworkers is significant – more than 30 percent points.
> Crowdworkers correctly identified 62% of the neutral, 85% of the positive, and 92% of the negative sentiments. Google Cloud correctly identified 88% of the neutral sentiments, but only 3% of the positive, and 19% of the negative sentiments. TensiStrength correctly identified 87.2% of the neutral sentiments, but 10.5% of the positive, and 8.1% of the negative sentiments. Rosette Text Analytics correctly identified 22.7% of neutral sentiments, 38.1% of negative sentiments and 40.9% of positive sentiments. The lowest and highest CCR pertains to tweets about Trump and Sanders for both Google Cloud and TensiStrength, Trump and Clinton for Rosette Text Analytics, and Clinton and Cruz for crowdworkers. An example of incorrect ELS analysis is shown in Figure FIGREF1 bottom.
> Conclusions and Future Work
> Our results show that existing NLP systems cannot accurately perform sentiment analysis of political tweets in the dataset we experimented with. Labeling by humans, even non-expert crowdworkers, yields accuracy results that are well above the results of existing automated NLP systems. In future work we will therefore use a crowdworker-labeled dataset to train a new machine-learning based NLP system for tweet analysis. We will ensure that the training data is balanced among classes. Our plan is to use state-of-the-art deep neural networks and compare their performance for entity-level sentiment analysis of political tweets.
> Acknowledgments
> Partial support of this work by the Hariri Institute for Computing and Computational Science &amp; Engineering at Boston University (to L.G.) and a Google Faculty Research Award (to M.B. and L.G.) is gratefully acknowledged. Additionally, we would like to thank Daniel Khashabi for his help in running the CogComp-NLP Python API and Mike Thelwal for his help with TensiStrength. We are also grateful to the Stanford NLP group for clarifying some of the questions we had with regards to the Stanford NER tool.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 2

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 603 stored tokens · 0 repairs · accepted</summary>

> - Social media (e.g., Twitter) plays a key role in U.S. presidential elections; NLP of political tweets can aid nowcasting, forecasting, and issue identification.
> - Crowdsourced annotation (e.g., BIBREF2) shows crowdworkers match expert performance in sentiment labeling, enabling scalable groundtruth data collection.
> - Existing NLP tools struggle with entity-level sentiment analysis ("What sentiment? toward whom?") in political tweets, despite being used for general text.
> - Entity recognition (NER) is easier than sentiment analysis; tools like TwitterNLP, Stanford CoreNLP, NLTK, spaCy, and CogComp-NLP support NER with rule-based or ML methods.
> - NER tools use HMMs, MaxEnt, CRFs, or RNNs with attention; commercial tools (BIBREF17, BIBREF18) are rare and domain-agnostic.
> - Dataset: 1,000 tweets from 2016 primary candidates (Sanders, Trump, Clinton, Cruz); groundtruth from experts and crowdworkers (3-class sentiment: neg/neutral/pos).
> - Annotation difficulty depends on tweet length, links, and sarcasm; sarcastic tweets get more workers.
> - Experiments: two sets—sentiment analysis (tools: Rosette, Google Cloud, TensiStrength, TwitterNLP) and NER (tools: TwitterNLP, Stanford NER, CogComp-NLP, spaCy).
> - NER CCR: 77.2%–96.7%; crowdworkers average 98.6%; Trump detection hardest (e.g., spaCy: 72.7% vs. &gt;91% for others).
> - Sentiment CCR: 31.7% (Rosette), 43.2% (Google Cloud), 44.2% (TensiStrength), 74.7% (crowdworkers); human accuracy exceeds tools by &gt;30 pp.
> - Google Cloud: 88% neutral, 3% positive, 19% negative; TensiStrength: 87.2% neutral, 10.5% positive, 8.1% negative; Rosette: 22.7% neutral, 38.1% negative, 40.9% positive.
> - Performance varies by candidate: Trump and Sanders (Google/TensiStrength), Trump and Clinton (Rosette), Clinton and Cruz (crowdworkers).
> - Tools fail to capture nuanced sentiment; tweets often contain multiple sentiments.
> - Conclusion: current NLP tools are inaccurate for political tweet sentiment analysis; human labeling (even non-experts) outperforms automated systems.
> - Future work: train ML-based NLP system using crowdworker-labeled data, with balanced classes and state-of-the-art deep neural networks.

</details>

<details><summary>JSON notebook · 361 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "key_facts": {
    "conclusion": "Existing NLP tools underperform compared to crowdworkers; human labeling is significantly more accurate; future work will train ML models on crowdworker-labeled data with balanced classes using deep neural networks.",
    "dataset": "1,000-tweet dataset from BIBREF2 includes expert and crowdworker labels for sentiment and named entities toward Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz.",
    "methodology": "Experiments use correct classification rate (CCR); sentiment analysis has 3 classes; NER targets up to 4 candidates; tools tested include NLTK, Stanford CoreNLP, TwitterNLP, CogComp-NLP, Rosette, Google Cloud, TensiStrength.",
    "named_entity_recognition": "Automated NER accuracy ranges 77.2%–96.7%; Trump is hardest to detect (e.g., spaCy: 72.7% vs. >91% for others); crowdworkers achieve 98.6% accuracy.",
    "sentiment_analysis": "Entity-level sentiment analysis is difficult; crowdworkers achieve 85% positive, 92% negative, 62% neutral accuracy; automated tools: Google Cloud (43.2%), TensiStrength (44.2%), Rosette (31.7%), with Trump and Sanders tweets showing worst performance.",
    "social_media_role": "Twitter plays a key role in U.S. presidential elections, enabling NLP to nowcast and forecast results and identify candidate issues.",
    "tool_performance": "TwitterNLP and Stanford NLP have NER; TensiStrength and Google Cloud have limited sentiment accuracy; commercial tools (BIBREF17, BIBREF18) are the only publicly available entity-level sentiment APIs agnostic to domain."
  }
}
~~~~

</details>

### Update 2 of 2

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 622 stored tokens · 0 repairs · accepted</summary>

> - Social media (e.g., Twitter) is critical in U.S. presidential elections; NLP of political tweets supports nowcasting, forecasting, and issue identification.
> - Crowdsourced annotation (e.g., BIBREF2) matches expert performance in sentiment labeling, enabling scalable groundtruth collection.
> - Existing NLP tools struggle with entity-level sentiment ("What sentiment? toward whom?") in political tweets, despite general text use.
> - Entity recognition (NER) is more reliable than sentiment analysis; tools like TwitterNLP, Stanford CoreNLP, NLTK, spaCy, and CogComp-NLP support NER via HMMs, MaxEnt, CRFs, or RNNs with attention.
> - Commercial NER tools (BIBREF17, BIBREF18) are rare and domain-agnostic.
> - Dataset: 1,000 tweets from 2016 primary candidates (Sanders, Trump, Clinton, Cruz); groundtruth from experts and crowdworkers (3-class sentiment: neg/neutral/pos).
> - Annotation difficulty increases with tweet length, links, and sarcasm; sarcastic tweets require more workers.
> - Experiments: sentiment analysis (tools: Rosette, Google Cloud, TensiStrength, TwitterNLP) and NER (tools: TwitterNLP, Stanford NER, CogComp-NLP, spaCy).
> - NER CCR: 77.2%–96.7%; crowdworkers average 98.6%; Trump detection is hardest (e.g., spaCy: 72.7% vs. &gt;91% for others).
> - Sentiment CCR: 31.7% (Rosette), 43.2% (Google Cloud), 44.2% (TensiStrength), 74.7% (crowdworkers); human accuracy exceeds tools by &gt;30 pp.
> - Google Cloud: 88% neutral, 3% positive, 19% negative; TensiStrength: 87.2% neutral, 10.5% positive, 8.1% negative; Rosette: 22.7% neutral, 38.1% negative, 40.9% positive.
> - Performance varies by candidate: Trump/Sanders (Google/TensiStrength), Trump/Clinton (Rosette), Clinton/Cruz (crowdworkers).
> - Tools fail to capture nuanced or mixed sentiments; tweets often contain multiple sentiment dimensions.
> - Conclusion: current NLP tools are inaccurate for political sentiment; human labeling (even non-experts) outperforms automated systems.
> - Future work: train ML-based NLP system using crowdworker-labeled data with balanced classes and state-of-the-art deep neural networks.
> - Technical support: Daniel Khashabi assisted with CogComp-NLP Python API; Mike Thelwal helped with TensiStrength; Stanford NLP group clarified Stanford NER usage.

</details>

<details><summary>JSON notebook · 401 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "key_facts": {
    "conclusion": "Existing NLP tools underperform compared to crowdworkers; human labeling is significantly more accurate; future work will train ML models on crowdworker-labeled data with balanced classes using deep neural networks.",
    "dataset": "1,000-tweet dataset from BIBREF2 includes expert and crowdworker labels for sentiment and named entities toward Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz.",
    "methodology": "Experiments use correct classification rate (CCR); sentiment analysis has 3 classes; NER targets up to 4 candidates; tools tested include NLTK, Stanford CoreNLP, TwitterNLP, CogComp-NLP, Rosette, Google Cloud, TensiStrength.",
    "named_entity_recognition": "Automated NER accuracy ranges 77.2%–96.7%; Trump is hardest to detect (e.g., spaCy: 72.7% vs. >91% for others); crowdworkers achieve 98.6% accuracy.",
    "sentiment_analysis": "Entity-level sentiment analysis is difficult; crowdworkers achieve 85% positive, 92% negative, 62% neutral accuracy; automated tools: Google Cloud (43.2%), TensiStrength (44.2%), Rosette (31.7%), with Trump and Sanders tweets showing worst performance.",
    "social_media_role": "Twitter plays a key role in U.S. presidential elections, enabling NLP to nowcast and forecast results and identify candidate issues.",
    "supporting_notes": "CogComp-NLP and TensiStrength APIs were tested with assistance from Daniel Khashabi and Mike Thelwal; Stanford NLP team provided clarification on NER tool usage.",
    "tool_performance": "TwitterNLP and Stanford NLP have NER; TensiStrength and Google Cloud have limited sentiment accuracy; commercial tools (BIBREF17, BIBREF18) are the only publicly available entity-level sentiment APIs agnostic to domain."
  }
}
~~~~

</details>
