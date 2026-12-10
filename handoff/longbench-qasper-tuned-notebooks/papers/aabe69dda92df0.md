# QASPER paper 2002.04181

Public block 4 · 2 source chunks · [Exact data and annotations](aabe69dda92df0.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/aabe69dda92df0.md)

## Questions

<a name="q-4f1d5a7b6c42269c845959f8a8d7ef95cb7e0c122c9a721c"></a>

### Which toolkits do they use?

Question ID `4f1d5a7b6c42269c845959f8a8d7ef95cb7e0c122c9a721c`

<details><summary>References and reader answers</summary>

**Accepted references**

- BIBREF17, BIBREF18, TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, Stanford NLP NER BIBREF21
- BIBREF23, BIBREF17, BIBREF18, BIBREF19, BIBREF24, BIBREF25, BIBREF26

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | Google Cloud, TensiStrength, and Rosette Text Analytics | 10.00 |
| 512 original reader, JSON | TensiStrength, Google Cloud, Rosette, TwitterNLP, Stanford NLP, CogComp-NLP | 47.62 |
| 1,024 original reader, paragraphs | Google Cloud, Rosette Text Analytics, TensiStrength, spaCy, TwitterNLP, CogComp-NLP | 27.27 |
| 1,024 original reader, JSON | Stanford NER tool | 25.00 |
| 2,048 original reader, paragraphs | Google Cloud, Rosette Text Analytics, TensiStrength, spaCy, Stanford NLP, CogComp-NLP, and TwitterNLP | 40.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | Google Cloud, Rosette Text Analytics, TensiStrength, spaCy, TwitterNLP, CogComp-NLP | 27.27 |
| 1,024 selected reader, JSON | Stanford NER tool | 25.00 |
| Full paper, 1024 reader | Rosette Text Analytics, Google Cloud, TensiStrength, TwitterNLP, CogComp-NLP, Stanford NLP NER, spaCy | 48.00 |
| Full paper, 1024 selected reader | Rosette Text Analytics, Google Cloud, TensiStrength, TwitterNLP, CogComp-NLP, Stanford NLP NER, spaCy | 48.00 |
| Full paper, 2048 reader | Rosette Text Analytics, Google Cloud, TensiStrength, TwitterNLP, CogComp-NLP, Stanford NLP, spaCy | 41.67 |
| Full paper, 512 reader | Rosette Text Analytics, Google Cloud, TensiStrength, TwitterNLP, CogComp-NLP, Stanford NLP, spaCy | 41.67 |
| Full paper, stock reader | NLTK, Stanford CoreNLP, TwitterNLP, SentiStrength, TensiStrength, CogComp-NLP, Stanford NLP NER, spaCy. | 50.00 |
| stock recent text | NLTK, Stanford CoreNLP, TwitterNLP, SentiStrength, TensiStrength, CogComp-NLP, Stanford NLP NER, spaCy. | 50.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Rosette, Google Cloud, TensiStrength, TwitterNLP, Stanford NER, CogComp-NLP, spaCy. | 45.45 |
| stock json | NLTK, Stanford CoreNLP, TwitterNLP, CogComp-NLP, Rosette, Google Cloud, TensiStrength. | 36.36 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> Among commercial NLP toolkits (e.g., BIBREF14, BIBREF15, BIBREF16), we selected BIBREF17 and BIBREF18 for our experiments, which, to the best of our knowledge, are the only publicly accessible commercial APIs for the task of entity-level sentiment analysis that is agnostic to the text domain. We also report results of TensiStrength BIBREF13, TwitterNLP BIBREF6, BIBREF19, CogComp-NLP BIBREF20, and Stanford NLP NER BIBREF21.

**Annotation 2** · text

> We conducted two sets of experiments. In the first set, we used BIBREF23, BIBREF17, and BIBREF18, for entity-level sentiment analysis; in the second set, BIBREF17, BIBREF19, BIBREF24, BIBREF25, and BIBREF26, BIBREF18 for named-entity recognition.

</details>

<a name="q-188fe9331293312465b4564e11ab36dfbcb37191e62a969c"></a>

### Is datasets for sentiment analysis balanced?

Question ID `188fe9331293312465b4564e11ab36dfbcb37191e62a969c`

<details><summary>References and reader answers</summary>

**Accepted references**

- No

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | unanswerable | 0.00 |
| 1,024 original reader, JSON | unanswerable | 0.00 |
| 2,048 original reader, paragraphs | unanswerable | 0.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | no | 100.00 |
| 1,024 selected reader, JSON | unanswerable | 0.00 |
| Full paper, 1024 reader | unanswerable | 0.00 |
| Full paper, 1024 selected reader | no | 100.00 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | unanswerable | 0.00 |
| Full paper, stock reader | No | 100.00 |
| stock recent text | No | 100.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | unanswerable | 0.00 |
| stock json | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> In the sentiment analysis experiments, we found that a tweet may contain multiple sentiments. The groundtruth labels contain 210 positive sentiments, 521 neutral sentiments, and 305 negative sentiments to the candidates. We measured the CCR, across all tweets, to be 31.7% for Rosette Text Analytics, 43.2% for Google Cloud, 44.2% for TensiStrength, and 74.7% for the crowdworkers. This means the difference between the performance of the tools and the crowdworkers is significant – more than 30 percent points.

</details>

## Notebook history

### Update 1 of 2

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 426 stored · 1 attempt(s) · accepted</summary>

> Political tweet sentiment analysis remains challenging for existing NLP tools. A study of 1,000 tweets from the 2016 U.S. presidential primary candidates—Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz—reveals that automated systems significantly underperform compared to human annotators. The dataset includes groundtruth labels from both political communication experts and U.S.-based crowdworkers, with sentiment rated as positive, negative, or neutral. Crowdworkers achieved a 31.7% correct classification rate (CCR) for sentiment analysis, while automated tools ranged from 31.7% to 74.7%, with Google Cloud and TensiStrength performing best at 44.2% and 43.2% respectively. Rosette Text Analytics scored only 31.7%, correctly identifying just 38.1% of negative sentiments and 40.9% of positive ones. Google Cloud misclassified nearly all positive and negative sentiments, identifying only 3% of positive and 19% of negative sentiments. TensiStrength, a rule-based tool, correctly identified 87.2% of neutral sentiments but only 10.5% of positive and 8.1% of negative ones. Crowdworkers outperformed all tools, correctly identifying 85% of positive and 92% of negative sentiments. Entity-level sentiment analysis is particularly difficult, with performance dropping sharply for tweets about Trump and Sanders. Named entity recognition (NER) showed more consistent results, with automated systems achieving CCRs from 77.2% to 96.7%, though spaCy struggled with Trump at 72.7% compared to over 91% for other candidates. The tools were not trained on political tweets, except TwitterNLP, which was not actively developed at the time. The study concludes that current NLP systems lack the accuracy needed for reliable political sentiment analysis and recommends training a new machine learning model using crowdworker-labeled data, with a focus on balanced class representation and deep neural networks.

</details>

<details><summary>512 tokens · JSON · 254 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "conclusion": "human-labeled data superior; future work: train deep learning models on balanced crowdworker data",
  "dataset": "1,000 tweets on 2016 U.S. presidential candidates",
  "groundtruth": "labeled by experts and crowdworkers; 3 sentiment classes",
  "key_findings": "tools fail to match human accuracy; Trump tweets hardest to analyze",
  "performance": {
    "NER": "avg CCR 77.2%–96.7%; spaCy: 72.7% for Trump",
    "sentiment": "avg CCR 31.7% (tools) vs. 92% (crowdworkers); Google Cloud: 88% neutral, 3% positive, 19% negative; TensiStrength: 87.2% neutral, 10.5% positive, 8.1% negative; Rosette: 22.7% neutral, 38.1% negative, 40.9% positive"
  },
  "task_difficulty": "sentiment analysis harder than entity recognition",
  "tools": [
    "TensiStrength",
    "Google Cloud",
    "Rosette",
    "TwitterNLP",
    "Stanford NLP",
    "CogComp-NLP"
  ],
  "topic": "NLP for political tweet analysis"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 599 stored · 1 attempt(s) · accepted</summary>

> Political tweet analysis using existing NLP tools is significantly less accurate than human performance, especially for sentiment detection. A study of 1,000 tweets from the 2016 U.S. presidential primary candidates—Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz—reveals that automated systems struggle with entity-level sentiment analysis, while named entity recognition (NER) performs better. The dataset includes groundtruth labels from both expert political communicators and crowdworkers, with the latter showing high accuracy: 62% for neutral, 85% for positive, and 92% for negative sentiments. In contrast, automated tools fall far short. Google Cloud correctly identified only 3% of positive and 19% of negative sentiments, while Rosette Text Analytics achieved just 22.7% for neutral and 38.1% for negative. TensiStrength improved slightly, with 87.2% accuracy on neutral sentiments, but still only 10.5% on positive and 8.1% on negative. Overall, the average correct classification rate (CCR) for sentiment analysis across tools was just 31.7%, compared to 74.7% for crowdworkers—over 30 percentage points lower.
>
> For named entity recognition, automated systems achieved a range of 77.2% to 96.7% CCR, with crowdworkers reaching 98.6%. However, detection of Trump-related mentions was consistently harder, with spaCy scoring only 72.7% versus over 91% for other candidates. This difficulty likely stems from the fact that most tools were not trained on political or short-form social media text, with TwitterNLP being an exception—though it was not actively developed when the data was collected. The tools tested include rule-based systems like TensiStrength and SentiStrength, as well as commercial APIs such as Google Cloud and Rosette Text Analytics, and open-source toolkits like NLTK, Stanford CoreNLP, and spaCy. Among these, only TwitterNLP and CogComp-NLP were specifically designed for social media, but even they underperform.
>
> The dataset is heavily skewed, with more than twice as many tweets about Trump as about other candidates, which may bias results. Sentiment in political tweets is often complex and multi-layered, with a single tweet containing multiple sentiments. Groundtruth labels show 210 positive, 521 neutral, and 305 negative sentiments, indicating that neutrality is common. Despite this, automated tools fail to capture nuanced sentiment, especially toward Trump and Sanders. The performance gap suggests that current NLP systems lack the contextual understanding needed for political discourse. Future work will focus on training a new machine learning model using crowdworker-labeled data, with a balanced dataset and state-of-the-art deep neural networks to improve accuracy in both entity detection and sentiment analysis.

</details>

<details><summary>1,024 tokens · JSON · 1 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 560 stored · 1 attempt(s) · accepted</summary>

> Political tweet analysis using existing NLP tools is significantly less accurate than human performance, especially for sentiment detection. A study of 1,000 tweets from the 2016 U.S. presidential primary candidates—Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz—reveals that automated systems struggle with entity-level sentiment analysis, while named entity recognition (NER) performs better. The dataset includes groundtruth labels from both expert political communicators and crowdworkers, with the latter showing high accuracy: 62% for neutral, 85% for positive, and 92% for negative sentiments. In contrast, automated tools fall far short. Google Cloud correctly identified only 3% of positive and 19% of negative sentiments, while Rosette Text Analytics achieved just 22.7% for neutral and 38.1% for negative. TensiStrength improved slightly, with 87.2% accuracy on neutral sentiments, but still only 10.5% on positive and 8.1% on negative. Overall, the average correct classification rate (CCR) for sentiment analysis across tools was just 31.7%, compared to 74.7% for crowdworkers—over 30 percentage points lower.
>
> For named entity recognition, automated systems achieved a range of 77.2% to 96.7% CCR, with crowdworkers reaching 98.6%. However, performance varied significantly by candidate, with tools like spaCy scoring only 72.7% for Trump, compared to over 91% for other candidates. This suggests that political discourse, particularly around Trump, introduces unique challenges such as sarcasm, ambiguity, and stylistic variation that current tools are not equipped to handle. The difficulty is further amplified by the fact that most tools were not trained on political or short-form social media content—only TwitterNLP was designed for tweets, though it was not actively developed when the dataset was created. Tools like Stanford NLP and CogComp-NLP used standard NER models, which lack domain-specific tuning for political language.
>
> The study highlights a critical gap: existing NLP systems cannot reliably determine sentiment toward specific candidates in political tweets. While they can identify who is mentioned, they fail to capture nuanced emotional tones. This undermines their utility for journalists, political scientists, and campaign strategists who rely on accurate sentiment analysis. The authors conclude that future work should focus on training machine learning models using crowdworker-labeled data, with a balanced distribution of sentiment classes and candidate mentions. By leveraging state-of-the-art deep neural networks, such a system could achieve performance closer to human accuracy, especially in handling sarcasm, irony, and context-dependent sentiment.

</details>

<details><summary>2,048 tokens · JSON · 415 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "key_facts": {
    "accuracy_comparison": "Automated tools average 31.7% CCR in sentiment analysis vs. 74.7% for crowdworkers; gap exceeds 30 percentage points.",
    "dataset": "1,000-tweet dataset from BIBREF2 includes expert and crowdworker labels for sentiment and named entities toward Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz.",
    "future_work": "Train a new ML-based NLP system using crowdworker-labeled data, with balanced classes and state-of-the-art deep neural networks.",
    "named_entity_recognition_task": "Recognizing which politician is mentioned is easier than sentiment analysis.",
    "sentiment_analysis_task": "Entity-level sentiment analysis (positive, negative, neutral) is difficult for existing NLP tools.",
    "social_media_role": "Twitter plays a key role in U.S. presidential elections, enabling NLP to nowcast and forecast results and identify candidate issues.",
    "tool_limitations": "Most tools not trained on political tweets; TwitterNLP not actively developed when data was created; rule-based tools like TensiStrength rely on dictionaries and rules.",
    "tool_performance": {
      "crowdworkers": "92% accuracy on negative, 85% on positive, 62% on neutral sentiments",
      "google_cloud": "88% neutral, 3% positive, 19% negative",
      "rosette_text_analytics": "22.7% neutral, 38.1% negative, 40.9% positive",
      "spacy": "used en_core_web_lg model for NER",
      "stanford_nlp": "used for NER, 3-class model (person, org, location)",
      "tensistrength": "87.2% neutral, 10.5% positive, 8.1% negative",
      "twitternlp": "not specified in results"
    },
    "trump_difficulty": "Trump-related tweets are harder to analyze for both NER and sentiment; e.g., spaCy NER at 72.7% for Trump vs. >91% for others."
  }
}
~~~~

</details>

### Update 2 of 2

<details><summary>Source passage 2</summary>

> Additionally, we would like to thank Daniel Khashabi for his help in running the CogComp-NLP Python API and Mike Thelwal for his help with TensiStrength. We are also grateful to the Stanford NLP group for clarifying some of the questions we had with regards to the Stanford NER tool.

</details>

<details><summary>512 tokens · Paragraphs · 444 stored · 1 attempt(s) · accepted</summary>

> Political tweet sentiment analysis remains difficult for current NLP tools, as shown by a study of 1,000 tweets from 2016 U.S. presidential candidates—Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz. Groundtruth labels were provided by political communication experts and U.S. crowdworkers, with sentiment classified as positive, negative, or neutral. Crowdworkers achieved a 31.7% correct classification rate (CCR), outperforming all automated tools, which ranged from 31.7% to 74.7%. Google Cloud and TensiStrength scored 44.2% and 43.2% respectively, while Rosette Text Analytics only reached 31.7%, correctly identifying 38.1% of negative and 40.9% of positive sentiments. Google Cloud misclassified nearly all positive and negative tweets, identifying only 3% of positive and 19% of negative ones. TensiStrength, a rule-based system, correctly identified 87.2% of neutral sentiments but only 10.5% of positive and 8.1% of negative ones. Crowdworkers correctly identified 85% of positive and 92% of negative sentiments, demonstrating superior accuracy. Entity-level sentiment analysis is especially challenging, particularly for tweets about Trump and Sanders. Named entity recognition (NER) performed better, with automated systems achieving CCRs from 77.2% to 96.7%, though spaCy struggled with Trump at 72.7% compared to over 91% for others. No tools were trained specifically on political tweets, except TwitterNLP, which was not actively developed at the time. The study concludes that current NLP systems lack the necessary accuracy for reliable political sentiment analysis and recommends training a new machine learning model using crowdworker-labeled data, emphasizing balanced class representation and deep neural networks. Technical support for the study included assistance from Daniel Khashabi with the CogComp-NLP Python API, Mike Thelwal with TensiStrength, and the Stanford NLP group for clarifying questions about the Stanford NER tool.

</details>

<details><summary>512 tokens · JSON · 297 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "acknowledgments": "Daniel Khashabi assisted with CogComp-NLP API; Mike Thelwal with TensiStrength; Stanford NLP group clarified NER tool questions",
  "conclusion": "human-labeled data superior; future work: train deep learning models on balanced crowdworker data",
  "dataset": "1,000 tweets on 2016 U.S. presidential candidates",
  "groundtruth": "labeled by experts and crowdworkers; 3 sentiment classes",
  "key_findings": "tools fail to match human accuracy; Trump tweets hardest to analyze; sentiment analysis harder than entity recognition",
  "performance": {
    "NER": "avg CCR 77.2%–96.7%; spaCy: 72.7% for Trump",
    "sentiment": "avg CCR 31.7% (tools) vs. 92% (crowdworkers); Google Cloud: 88% neutral, 3% positive, 19% negative; TensiStrength: 87.2% neutral, 10.5% positive, 8.1% negative; Rosette: 22.7% neutral, 38.1% negative, 40.9% positive"
  },
  "task_difficulty": "sentiment analysis harder than entity recognition",
  "tools": [
    "TensiStrength",
    "Google Cloud",
    "Rosette",
    "TwitterNLP",
    "Stanford NLP",
    "CogComp-NLP"
  ],
  "topic": "NLP for political tweet analysis"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 514 stored · 1 attempt(s) · accepted</summary>

> Political tweet analysis reveals a significant gap between human and automated performance, particularly in sentiment detection. A study of 1,000 tweets from 2016 U.S. presidential candidates—Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz—shows that while human crowdworkers achieve 74.7% average accuracy in sentiment classification (62% neutral, 85% positive, 92% negative), automated tools fall far short. Google Cloud correctly identifies only 3% of positive and 19% of negative sentiments, Rosette Text Analytics scores 22.7% for neutral and 38.1% for negative, and TensiStrength reaches 87.2% on neutral but only 10.5% on positive and 8.1% on negative. The overall average correct classification rate for automated tools is just 31.7%, more than 30 percentage points below human performance.
>
> Named entity recognition performs better, with automated systems achieving 77.2% to 96.7% accuracy, compared to 98.6% for crowdworkers. However, detection of Trump-related mentions remains challenging—spaCy scores only 72.7% versus over 91% for other candidates. This difficulty likely stems from the lack of training on political or short-form social media content, despite the existence of tools like TwitterNLP and CogComp-NLP, which were designed for such contexts. Still, even these specialized tools underperform in real-world political discourse.
>
> The dataset is skewed, with more than twice as many tweets about Trump as about other candidates, potentially biasing results. Sentiment in political tweets is often layered and complex, with a single tweet containing multiple emotional tones. Groundtruth data shows 210 positive, 521 neutral, and 305 negative sentiments, highlighting the prevalence of neutrality. Automated systems fail to capture this nuance, especially in sentiment toward Trump and Sanders, indicating a lack of contextual understanding in current NLP models.
>
> Future work will involve training a new machine learning model using crowdworker-labeled data, with a balanced dataset and state-of-the-art deep neural networks to improve both entity detection and sentiment analysis. Technical support for the study included assistance from Daniel Khashabi in running the CogComp-NLP Python API, Mike Thelwal with TensiStrength, and the Stanford NLP group, which helped clarify questions about the Stanford CoreNLP NER tool.

</details>

<details><summary>1,024 tokens · JSON · 67 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "contributions": {
    "Daniel Khashabi": "helped run CogComp-NLP Python API",
    "Mike Thelwal": "helped with TensiStrength",
    "Stanford NLP group": "clarified questions about Stanford NER tool"
  },
  "grateful_to": [
    "Daniel Khashabi",
    "Mike Thelwal",
    "Stanford NLP group"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 540 stored · 1 attempt(s) · accepted</summary>

> Political tweet analysis remains significantly less accurate than human performance, especially in detecting sentiment toward specific candidates. A study of 1,000 tweets from the 2016 U.S. presidential primary—featuring Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz—reveals that automated systems struggle with nuanced sentiment, particularly in identifying positive, negative, or neutral tones at the entity level. Crowdworkers achieved high accuracy: 62% for neutral, 85% for positive, and 92% for negative sentiments, while automated tools performed poorly. Google Cloud correctly identified only 3% of positive and 19% of negative sentiments, Rosette Text Analytics reached 22.7% for neutral and 38.1% for negative, and TensiStrength scored 87.2% on neutral but just 10.5% on positive and 8.1% on negative. The average correct classification rate across tools was 31.7%, nearly 30 percentage points below crowdworker performance of 74.7%.
>
> Named entity recognition, while more reliable, still shows variability. Automated tools achieved between 77.2% and 96.7% accuracy, with crowdworkers reaching 98.6%. However, performance dropped sharply for Trump-related content—spaCy scored only 72.7% for Trump tweets, compared to over 91% for other candidates. This suggests that political discourse, especially around Trump, introduces challenges like sarcasm, ambiguity, and stylistic variation that current tools are not designed to handle. Most NLP tools were not trained on political or short-form social media content; only TwitterNLP was specifically developed for tweets, though it was not actively maintained during the study. Tools like Stanford NLP and CogComp-NLP used general-purpose NER models lacking domain-specific adaptation to political language.
>
> The study underscores a critical limitation: existing systems can identify who is mentioned in a tweet but fail to capture emotional context or sentiment toward specific individuals. This undermines their value for journalists, political scientists, and campaign teams who depend on accurate sentiment insights. The authors recommend future work that trains machine learning models on crowdworker-labeled data, ensuring balanced representation across sentiment classes and candidate mentions. By incorporating deep neural networks and addressing domain-specific language patterns—including sarcasm and irony—such systems could approach human-level accuracy in political sentiment analysis. Technical support from Daniel Khashabi, Mike Thelwal, and the Stanford NLP group helped validate the performance of CogComp-NLP and TensiStrength, and clarified key issues with the Stanford NER tool.

</details>

<details><summary>2,048 tokens · JSON · 455 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "key_facts": {
    "accuracy_comparison": "Automated tools average 31.7% CCR in sentiment analysis vs. 74.7% for crowdworkers; gap exceeds 30 percentage points.",
    "acknowledgments": "Daniel Khashabi assisted with CogComp-NLP Python API; Mike Thelwal helped with TensiStrength; Stanford NLP group clarified questions about Stanford NER tool",
    "dataset": "1,000-tweet dataset from BIBREF2 includes expert and crowdworker labels for sentiment and named entities toward Bernie Sanders, Donald Trump, Hillary Clinton, and Ted Cruz.",
    "future_work": "Train a new ML-based NLP system using crowdworker-labeled data, with balanced classes and state-of-the-art deep neural networks.",
    "named_entity_recognition_task": "Recognizing which politician is mentioned is easier than sentiment analysis.",
    "sentiment_analysis_task": "Entity-level sentiment analysis (positive, negative, neutral) is difficult for existing NLP tools.",
    "social_media_role": "Twitter plays a key role in U.S. presidential elections, enabling NLP to nowcast and forecast results and identify candidate issues.",
    "tool_limitations": "Most tools not trained on political tweets; TwitterNLP not actively developed when data was created; rule-based tools like TensiStrength rely on dictionaries and rules.",
    "tool_performance": {
      "crowdworkers": "92% accuracy on negative, 85% on positive, 62% on neutral sentiments",
      "google_cloud": "88% neutral, 3% positive, 19% negative",
      "rosette_text_analytics": "22.7% neutral, 38.1% negative, 40.9% positive",
      "spacy": "used en_core_web_lg model for NER",
      "stanford_nlp": "used for NER, 3-class model (person, org, location)",
      "tensistrength": "87.2% neutral, 10.5% positive, 8.1% negative",
      "twitternlp": "not specified in results"
    },
    "trump_difficulty": "Trump-related tweets are harder to analyze for both NER and sentiment; e.g., spaCy NER at 72.7% for Trump vs. >91% for others."
  }
}
~~~~

</details>
