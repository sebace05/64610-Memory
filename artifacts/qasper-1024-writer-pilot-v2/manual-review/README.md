# Review the 1,024-token writer examples

This packet contains all **200 matched training updates** from 50 papers and all **24 matched validation updates** from six papers. Each paper page shows the full source chunks, both complete targets, and the facts added and removed at each step. The previous notebook is linked to its exact target from the prior step.

**Review status.** These are the local extractive candidates. Teacher generation and whole-target review are pending. The automated checks cover source offsets, shared fact sets, chain continuity, and the token limit. Review the meaning of each claim and whether its context survives the update.

## Start with these examples

| Example | What to check |
| --- | --- |
| [Sarcasm corpus, chunk 2](papers/1709.05404.md#chunk-2) | See the budget force a choice. Both formats retain the same new filtering statistic and remove the same 16 prior facts. Check whether those were the right facts to drop. |
| [Information extraction, chunk 2](papers/1703.03097.md#chunk-2) | Find the flagged “City, Name, Age)” fragment. It demonstrates why a literal source match still needs a whole-target review. |
| [Visual question answering, chunk 1](papers/1703.09684.md#chunk-1) | Inspect an initial notebook from an empty state and check that the new facts carry enough context to stand alone. |

## What to verify

- For each added fact, open its source location and check its subject, number, unit, comparison, and qualifiers.
- Follow the previous notebook link to check which old facts were kept and whether any of the removed facts should have been preserved.
- Compare the two final targets for equivalent facts. JSON is indented here for readability. Its recorded token counts use the compact JSON stored by the writer.
- Record feedback with the paper ID, chunk number, and phrase. The source locations count characters from zero within each chunk, with an exclusive end.

## Coverage

| Training check | Prose | JSON |
| --- | ---: | ---: |
| Rows with a previous notebook | 150 | 150 |
| Targets at or above 922 tokens | 174 | 171 |
| Median target tokens | 1018 | 993 |
| Maximum target tokens | 1,024 | 1,024 |

## Training papers

| Paper | Updates | Paper ID |
| --- | ---: | --- |
| [A Tensorized Transformer for Language Modeling](papers/1906.09777.md) | 4 | `1906.09777` |
| [An Analysis of Visual Question Answering Algorithms](papers/1703.09684.md) | 5 | `1703.09684` |
| [Analysing Coreference in Transformer Outputs](papers/1911.01188.md) | 4 | `1911.01188` |
| [Applications of Online Deep Learning for Crisis Response Using Social Media Information](papers/1610.01030.md) | 3 | `1610.01030` |
| [Ask to Learn: A Study on Curiosity-driven Question Generation](papers/1911.03350.md) | 4 | `1911.03350` |
| [Automatic Differentiation in ROOT](papers/2004.04435.md) | 3 | `2004.04435` |
| [Benchmarking Zero-shot Text Classification: Datasets, Evaluation and Entailment Approach](papers/1909.00161.md) | 4 | `1909.00161` |
| [BERT Can See Out of the Box: On the Cross-modal Transferability of Text Representations](papers/2002.10832.md) | 4 | `2002.10832` |
| [BLEURT: Learning Robust Metrics for Text Generation](papers/2004.04696.md) | 5 | `2004.04696` |
| [Creating and Characterizing a Diverse Corpus of Sarcasm in Dialogue](papers/1709.05404.md) | 4 | `1709.05404` |
| [Cross-Lingual Machine Reading Comprehension](papers/1909.00361.md) | 4 | `1909.00361` |
| [Depressed individuals express more distorted thinking on social media](papers/2002.02800.md) | 4 | `2002.02800` |
| [Detecting Fake News with Capsule Neural Networks](papers/2002.01030.md) | 3 | `2002.01030` |
| [Effective Use of Transformer Networks for Entity Tracking](papers/1909.02635.md) | 4 | `1909.02635` |
| [Emotion helps Sentiment: A Multi-task Model for Sentiment and Emotion Analysis](papers/1911.12569.md) | 4 | `1911.12569` |
| [Entity-Consistent End-to-end Task-Oriented Dialogue System with KB Retriever](papers/1909.06762.md) | 4 | `1909.06762` |
| [From 'F' to 'A' on the N.Y. Regents Science Exams: An Overview of the Aristo Project](papers/1909.01958.md) | 5 | `1909.01958` |
| [Harnessing the richness of the linguistic signal in predicting pragmatic inferences](papers/1910.14254.md) | 4 | `1910.14254` |
| [How to Do Simultaneous Translation Better with Consecutive Neural Machine Translation?](papers/1911.03154.md) | 4 | `1911.03154` |
| [Hybrid Tiled Convolutional Neural Networks for Text Sentiment Classification](papers/2001.11857.md) | 3 | `2001.11857` |
| [Impact of Sentiment Detection to Recognize Toxic and Subversive Online Comments](papers/1812.01704.md) | 4 | `1812.01704` |
| [Improved Semantic-Aware Network Embedding with Fine-Grained Word Alignment](papers/1808.09633.md) | 4 | `1808.09633` |
| [Improved Word Sense Disambiguation Using Pre-Trained Contextualized Word Representations](papers/1910.00194.md) | 4 | `1910.00194` |
| [Improving Cross-Lingual Word Embeddings by Meeting in the Middle](papers/1808.08780.md) | 4 | `1808.08780` |
| [Incorporating Sememes into Chinese Definition Modeling](papers/1905.06512.md) | 5 | `1905.06512` |
| [Indiscapes: Instance Segmentation Networks for Layout Parsing of Historical Indic Manuscripts](papers/1912.07025.md) | 4 | `1912.07025` |
| [Information Extraction in Illicit Domains](papers/1703.03097.md) | 5 | `1703.03097` |
| [Language Independent Sequence Labelling for Opinion Target Extraction](papers/1901.09755.md) | 5 | `1901.09755` |
| [Learning General Purpose Distributed Sentence Representations via Large Scale Multi-task Learning](papers/1804.00079.md) | 4 | `1804.00079` |
| [Learning to Create Sentence Semantic Relation Graphs for Multi-Document Summarization](papers/1909.12231.md) | 4 | `1909.12231` |
| [Modeling Coherence for Neural Machine Translation with Dynamic and Topic Caches](papers/1711.11221.md) | 4 | `1711.11221` |
| [Modeling Event Background for If-Then Commonsense Reasoning Using Context-aware Variational Autoencoder](papers/1909.08824.md) | 4 | `1909.08824` |
| [Multi-Perspective Fusion Network for Commonsense Reading Comprehension](papers/1901.02257.md) | 4 | `1901.02257` |
| [Multi-turn Inference Matching Network for Natural Language Inference](papers/1901.02222.md) | 3 | `1901.02222` |
| [Multimodal Word Distributions](papers/1704.08424.md) | 5 | `1704.08424` |
| [Named Entity Recognition on Twitter for Turkish using Semi-supervised Learning with Word Embeddings](papers/1810.08732.md) | 3 | `1810.08732` |
| [Natural Language Interactions in Autonomous Vehicles: Intent Detection and Slot Filling from Passenger Utterances](papers/1904.10500.md) | 4 | `1904.10500` |
| [Neural Cross-Lingual Relation Extraction Based on Bilingual Word Embedding Mapping](papers/1911.00069.md) | 5 | `1911.00069` |
| [Phase transitions in a decentralized graph-based approach to human language](papers/2003.02639.md) | 3 | `2003.02639` |
| [Sampling strategies in Siamese Networks for unsupervised speech representation learning](papers/1804.11297.md) | 3 | `1804.11297` |
| [Select and Attend: Towards Controllable Content Selection in Text Generation](papers/1909.04453.md) | 4 | `1909.04453` |
| [Stochastic Answer Networks for Machine Reading Comprehension](papers/1712.03556.md) | 4 | `1712.03556` |
| [StructSum: Incorporating Latent and Explicit Sentence Dependencies for Single Document Summarization](papers/2003.00576.md) | 4 | `2003.00576` |
| [Task-driven Visual Saliency and Attention-based Visual Question Answering](papers/1702.06700.md) | 4 | `1702.06700` |
| [Text-based inference of moral sentiment change](papers/2001.07209.md) | 3 | `2001.07209` |
| [The SIGMORPHON 2019 Shared Task: Morphological Analysis in Context and Cross-Lingual Transfer for Inflection](papers/1910.11493.md) | 3 | `1910.11493` |
| [Think Globally, Embed Locally --- Locally Linear Meta-embedding of Words](papers/1709.06671.md) | 5 | `1709.06671` |
| [Towards Scalable Multi-domain Conversational Agents: The Schema-Guided Dialogue Dataset](papers/1909.05855.md) | 4 | `1909.05855` |
| [Using word embeddings to improve the discriminability of co-occurrence text networks](papers/2003.06279.md) | 4 | `2003.06279` |
| [Weighed Domain-Invariant Representation Learning for Cross-domain Sentiment Analysis](papers/1909.08167.md) | 5 | `1909.08167` |

## Validation papers

| Paper | Updates | Paper ID |
| --- | ---: | --- |
| [A framework for streamlined statistical prediction using topic models](papers/1904.06941.md) | 5 | `1904.06941` |
| [CN-CELEB: a challenging Chinese speaker recognition dataset](papers/1911.01799.md) | 3 | `1911.01799` |
| [GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception](papers/1912.03184.md) | 4 | `1912.03184` |
| [Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN](papers/1910.06748.md) | 4 | `1910.06748` |
| [Question Answering and Question Generation as Dual Tasks](papers/1706.02027.md) | 5 | `1706.02027` |
| [Unsung Challenges of Building and Deploying Language Technologies for Low Resource Language Communities](papers/1912.03457.md) | 3 | `1912.03457` |

[Frozen source roster](../cohort.json) · [Candidate manifest](../candidates/manifest.json) · [Verification results](../verification.json)
