# QASPER paper 2002.01984

Public block 6 · 5 source chunks · [Exact data and annotations](c87fcae9f22ef7.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/c87fcae9f22ef7.md)

## Questions

<a name="q-6ceab4edd1d0e37d217958e7e962697124ccb6a4f449f4af"></a>

### What was their highest recall score?

Question ID `6ceab4edd1d0e37d217958e7e962697124ccb6a4f449f4af`

<details><summary>References and reader answers</summary>

**Accepted references**

- 0.7033
- 0.7033

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | 0.7033 | 100.00 |
| 1,024 original reader, JSON | 0.7033 | 100.00 |
| 2,048 original reader, paragraphs | 0.7033 | 100.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | 0.7033 | 100.00 |
| 1,024 selected reader, JSON | 0.7033 | 100.00 |
| Full paper, 1024 reader | 0.7033 | 100.00 |
| Full paper, 1024 selected reader | 0.7033 | 100.00 |
| Full paper, 2048 reader | 0.7033 | 100.00 |
| Full paper, 512 reader | 0.7033 | 100.00 |
| Full paper, stock reader | Their highest recall score was 0.7033. | 28.57 |
| stock recent text | unanswerable | 0.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Highest recall score was 0.7033. | 33.33 |
| stock json | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> Overall, we followed the similar strategy that's been followed for Factoid Question Answering task. We started our experiment with batch 2, where we submitted 20 best answers (with context from snippets). Starting with batch 3, we performed post processing: once models generate answer predictions (n-best predictions), we do post-processing on the predicted answers. In test batch 4, our system (called FACTOIDS) achieved highest recall score of ‘0.7033’ but low precision of 0.1119, leaving open the question of how could we have better balanced the two measures.

**Annotation 2** · text

> Overall, we followed the similar strategy that's been followed for Factoid Question Answering task. We started our experiment with batch 2, where we submitted 20 best answers (with context from snippets). Starting with batch 3, we performed post processing: once models generate answer predictions (n-best predictions), we do post-processing on the predicted answers. In test batch 4, our system (called FACTOIDS) achieved highest recall score of ‘0.7033’ but low precision of 0.1119, leaving open the question of how could we have better balanced the two measures.

</details>

<a name="q-160075b535e7b0c17c873ce4ffc5bfc9735ba43fcff32757"></a>

### What was their highest MRR score?

Question ID `160075b535e7b0c17c873ce4ffc5bfc9735ba43fcff32757`

<details><summary>References and reader answers</summary>

**Accepted references**

- 0.5115
- 0.6103

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | 0.6103 | 100.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | unanswerable | 0.00 |
| 1,024 original reader, JSON | unanswerable | 0.00 |
| 2,048 original reader, paragraphs | 0.6103 | 100.00 |
| 2,048 original reader, JSON | 0.6103 | 100.00 |
| 1,024 selected reader, paragraphs | unanswerable | 0.00 |
| 1,024 selected reader, JSON | 0.6103 | 100.00 |
| Full paper, 1024 reader | 0.6103 | 100.00 |
| Full paper, 1024 selected reader | 0.6103 | 100.00 |
| Full paper, 2048 reader | 0.6103 | 100.00 |
| Full paper, 512 reader | 0.6103 | 100.00 |
| Full paper, stock reader | Their highest MRR score was 0.6103. | 28.57 |
| stock recent text | unanswerable | 0.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Highest MRR score was 40% in Batch 2. | 0.00 |
| stock json | Unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · cites_float

Figure or table citation

> Table 1: Factoid Questions. In Batch 3 we obtained the highest score. Also the relative distance between our best system and the top performing system shrunk between Batch 4 and 5.

**Annotation 2** · text

> Sharma et al. BIBREF3 describe a system with two stage process for factoid and list type question answering. Their system extracts relevant entities and then runs supervised classifier to rank the entities. Wiese et al. BIBREF4 propose neural network based model for Factoid and List-type question answering task. The model is based on Fast QA and predicts the answer span in the passage for a given question. The model is trained on SQuAD data set and fine tuned on the BioASQ data. Dimitriadis et al. BIBREF5 proposed two stage process for Factoid question answering task. Their system uses general purpose tools such as Metamap, BeCas to identify candidate sentences. These candidate sentences are represented in the form of features, and are then ranked by the binary classifier. Classifier is trained on candidate sentences extracted from relevant questions, snippets and correct answers from BioASQ challenge. For factoid question answering task highest ‘MRR’ achieved in the 6th edition of BioASQ competition is ‘0.4325’. Our system is a neural network model based on contextual word embeddings BIBREF1 and achieved a ‘MRR’ score ‘0.6103’ in one of the test batches for Factoid Question Answering task.

</details>

## Notebook history

### Update 1 of 5

<details><summary>Source passage 1</summary>

> Introduction
> BioASQ is a biomedical document classification, document retrieval, and question answering competition, currently in its seventh year. We provide an overview of our submissions to semantic question answering task (7b, Phase B) of BioASQ 7 (except for 'ideal answer' test, in which we did not participate this year). In this task systems are provided with biomedical questions and are required to submit ideal and exact answers to those questions. We have used BioBERT BIBREF0 based system , see also Bidirectional Encoder Representations from Transformers(BERT) BIBREF1, and we fine tuned it for the biomedical question answering task. Our system scored near the top for factoid questions for all the batches of the challenge. More specifially, in the third test batch set, our system achieved highest ‘MRR’ score for Factoid Question Answering task. Also, for List-type question answering task our system achieved highest recall score in the fourth test batch set. Along with our detailed approach, we present the results for our submissions and also highlight identified downsides for our current approach and ways to improve them in our future experiments. In last test batch results we placed 4th for List-type questions and 3rd for Factoid-type questions.)
> The QA task is organized in two phases. Phase A deals with retrieval of the relevant document, snippets, concepts, and RDF triples, and phase B deals with exact and ideal answer generations (which is a paragraph size summary of snippets). Exact answer generation is required for factoid, list, and yes/no type question.
> BioASQ organizers provide the training and testing data. The training data consists of questions, gold standard documents, snippets, concepts, and ideal answers (which we did not use in this paper, but we used last year BIBREF2). The test data is split between phases A and B. The Phase A dataset consists of the questions, unique ids, question types. The Phase B dataset consists of the questions, golden standard documents, snippets, unique ids and question types. Exact answers for factoid type questions are evaluated using strict accuracy (the top answer), lenient accuracy (the top 5 answers), and MRR (Mean Reciprocal Rank) which takes into account the ranks of returned answers. Answers for the list type question are evaluated using precision, recall, and F-measure.
> Related Work ::: BioAsq
> Sharma et al. BIBREF3 describe a system with two stage process for factoid and list type question answering. Their system extracts relevant entities and then runs supervised classifier to rank the entities. Wiese et al. BIBREF4 propose neural network based model for Factoid and List-type question answering task. The model is based on Fast QA and predicts the answer span in the passage for a given question. The model is trained on SQuAD data set and fine tuned on the BioASQ data. Dimitriadis et al. BIBREF5 proposed two stage process for Factoid question answering task. Their system uses general purpose tools such as Metamap, BeCas to identify candidate sentences. These candidate sentences are represented in the form of features, and are then ranked by the binary classifier. Classifier is trained on candidate sentences extracted from relevant questions, snippets and correct answers from BioASQ challenge. For factoid question answering task highest ‘MRR’ achieved in the 6th edition of BioASQ competition is ‘0.4325’. Our system is a neural network model based on contextual word embeddings BIBREF1 and achieved a ‘MRR’ score ‘0.6103’ in one of the test batches for Factoid Question Answering task.
> Related Work ::: A minimum background on BERT
> BERT stands for "Bidirectional Encoder Representations from Transformers" BIBREF1 is a contextual word embedding model. Given a sentence as an input, contextual embedding for the words are returned. The BERT model was designed so it can be fine tuned for 11 different tasks BIBREF1, including question answering tasks. For a question answering task, question and paragraph (context) are given as an input. A BERT standard is that question text and paragraph text are separated by a separator [Sep]. BERT question-answering fine tuning involves adding softmax layer. Softmax layer takes contextual word embeddings from BERT as input and learns to identity answer span present in the paragraph (context). This process is represented in Figure FIGREF4.
> BERT was originally trained to perform tasks such as language model creation using masked words and next-sentence-prediction. In other words BERT weights are learned such that context is used in building the representation of the word, not just as a loss function to help learn a context-independent representation. For detailed understanding of BERT Architecture, please refer to the original BERT paper BIBREF1.
> Related Work ::: A minimum background on BERT ::: Comparison of Word Embeddings and Contextual Word Embeddings
> A ‘word embedding’ is a learned representation. It is represented in the form of vector where words that have the same meaning have a similar vector representation. Consider a word embedding model 'word2vec' BIBREF6 trained on a corpus. Word embeddings generated from the model are context independent that is, word embeddings are returned regardless of where the words appear in a sentence and regardless of e.g. the sentiment of the sentence. However, contextual word embedding models like BERT also takes context of the word into consideration.
> Related Work ::: Comparison of BERT and Bio-BERT
> ‘BERT’ and BioBERT are very similar in terms of architecture. Difference is that ‘BERT’ is pretrained on Wikipedia articles, whereas BioBERT version used in our experiments is pretrained on Wikipedia, PMC and PubMed articles. Therefore BioBERT model is expected to perform well with biomedical text, in terms of generating contextual word embeddings.
> BioBERT model used in our experiments is based on BERT-Base Architecture; BERT-Base has 12 transformer Layers where as BERT-Large has 24 transformer layers. Moreover contextual word embedding vector size is 768 for BERT-Base and more for BERT-large. According to BIBREF1 Bert-Large, fine-tuned on SQuAD 1.1 question answering data BIBREF7 can achieve F1 Score of 90.9 for Question Answering task where as BERT-Base Fine-tuned on the same SQuAD question answering BIBREF7 data could achieve F1 score of 88.5. One downside of the current version BioBERT is that word-piece vocabulary is the same as that of original BERT Model, as a result word-piece vocabulary does not include biomedical jargon. Lee et al. BIBREF0 created BioBERT, using the same pre-trained BERT released by Google, and hence in the word-piece vocabulary (vocab.txt), as a result biomedical jargon is not included in word-piece vocabulary. Modifying word-piece vocabulary (vocab.txt) at this stage would loose original compatibility with ‘BERT’, hence it is left unmodified.
> In our future work we would like to build pre-trained ‘BERT’ model from scratch. We would pretrain the model with biomedical corpus (PubMed, ‘PMC’) and Wikipedia. Doing so would give us scope to create word piece vocabulary to include biomedical jargon and there are chances of model performing better with biomedical jargon being included in the word piece vocabulary. We will consider this scenario in the future, or wait for the next version of BioBERT.
> Experiments: Factoid Question Answering Task
> For Factoid Question Answering task, we fine tuned BioBERT BIBREF0 with question answering data and added new features. Fig. FIGREF4 shows the architecture of BioBERT fine tuned for question answering tasks: Input to BioBERT is word tokenized embeddings for question and the paragraph (Context). As per the ‘BERT’ BIBREF1 standards, tokens ‘[CLS]’ and ‘[SEP]’ are appended to the tokenized input as illustrated in the figure. The resulting model has a softmax layer formed for predicting answer span indices in the given paragraph (Context). On test data, the fine tuned model generates $n$-best predictions for each question. For a question, $n$-best corresponds that $n$ answers are returned as possible answers in the decreasing order of confidence. Variable $n$ is configurable. In our paper, any further mentions of ‘answer returned by the model’ correspond to the top answer returned by the model.
> Experiments: Factoid Question Answering Task ::: Setup
> BioASQ provides the training data. This data is based on previous BioASQ competitions. Train data we have considered is aggregate of all train data sets till the 5th version of BioASQ competition. We cleaned the data, that is, question-answering data without answers are removed and left with a total count of ‘530’ question answers. The data is split into train and test data in the ratio of 94 to 6; that is, count of '495' for training and '35' for testing.
> The original data format is converted to the BERT/BioBERT format, where BioBERT expects ‘start_index’ of the actual answer. The ‘start_index corresponds to the index of the answer text present in the paragraph/ Context. For finding ‘start_index’ we used built-in python function find(). The function returns the lowest index of the actual answer present in the context(paragraph). If the answer is not found ‘-1’ is returned as the index. The efficient way of finding start_index is, if the paragraph (Context) has multiple instances of answer text, then ‘start_index’ of the answer should be that instance of answer text whose context actually matches with what’s been asked in the question.
> Example (Question, Answer and Paragraph from BIBREF8):
> Question: Which drug should be used as an antidote in benzodiazepine

</details>

<details><summary>512 tokens · Paragraphs · 383 stored · 1 attempt(s) · accepted</summary>

> BioASQ is a seven-year biomedical question answering competition featuring document classification, retrieval, and answer generation. In Phase B, systems receive questions and must generate exact and ideal answers. Our submission used a fine-tuned BioBERT model, pretrained on Wikipedia, PMC, and PubMed, offering better biomedical text understanding than standard BERT. The model leverages contextual embeddings, where word representations depend on surrounding context, unlike static word embeddings like word2vec. BioBERT’s architecture mirrors BERT-Base with 12 layers and 768-dimensional embeddings, though BERT-Large achieves higher performance with more layers and dimensions. Despite this, BioBERT’s word-piece vocabulary remains unchanged from original BERT, missing key biomedical jargon, limiting its effectiveness for medical language. We fine-tuned the model on aggregated training data from BioASQ versions 1 to 5, cleaning it to retain only 530 valid question-answer pairs, split 94:6 into training and test sets. For factoid questions, the model outputs n-best answers ranked by confidence, with the top answer used as the final prediction. In the third test batch, our system achieved the highest MRR (Mean Reciprocal Rank) for factoid questions, outperforming prior results. In the fourth batch, it achieved the highest recall for list-type questions. In the final test batch, we placed 4th in list-type and 3rd in factoid-type question answering. Our approach outperformed prior methods, including those using Metamap and supervised classifiers, achieving an MRR of 0.6103 in one batch—significantly higher than the best prior MRR of 0.4325 in BioASQ 6. Future work includes building a custom pre-trained BERT model from scratch using biomedical corpora to include domain-specific jargon and improve performance.

</details>

<details><summary>512 tokens · JSON · 273 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert": "Bidirectional Encoder Representations from Transformers; learns context-aware word embeddings; fine-tuned for QA with softmax layer to predict answer spans.",
  "bio_bert": "Similar to BERT but trained on biomedical corpora; BERT-Base (12 layers, 768-dim) used; word-piece vocab same as BERT, lacks biomedical jargon.",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "evaluation": "Factoid: strict/lenient accuracy, MRR; List: precision, recall, F-measure.",
  "future_work": "Build custom BERT from scratch using PubMed, PMC, and Wikipedia to include biomedical jargon and improve performance.",
  "limitation": "Missing biomedical jargon in vocab; no ideal answer submission this year.",
  "performance": "Top MRR in 3rd test batch (Factoid); highest recall in 4th batch (List-type); 4th place (List), 3rd place (Factoid) in final batch.",
  "system": "BioBERT-BERT-based model fine-tuned for biomedical QA; uses contextual embeddings from BioBERT pre-trained on PubMed, PMC, and Wikipedia.",
  "task": "Factoid and list-type questions; exact answers required for factoid, list, and yes/no."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 488 stored · 1 attempt(s) · accepted</summary>

> BioASQ is a biomedical question answering competition now in its seventh year, featuring tasks in document classification, retrieval, and semantic question answering. In Phase B, systems are given biomedical questions and must generate both exact and ideal answers. Our submission used a fine-tuned BioBERT-based model, leveraging contextual word embeddings to improve performance on biomedical text. BioBERT, derived from BERT, is pretrained on Wikipedia, PubMed, and PMC, making it better suited for biomedical domains than standard BERT, which uses general web text. While both models share the same architecture, BioBERT’s domain-specific pretraining enhances its ability to understand medical terminology and context.
>
> Our system achieved top-tier results in factoid question answering, particularly in the third test batch, where it secured the highest Mean Reciprocal Rank (MRR) score. In the final test batch, it placed third among all submissions for factoid questions and fourth for list-type questions. For list-type questions, our model achieved the highest recall in the fourth test batch. Evaluation metrics vary by question type: factoid answers are scored using strict accuracy, lenient accuracy (top 5), and MRR, while list answers are assessed via precision, recall, and F-measure.
>
> The system’s architecture follows BERT’s standard format, with question and context separated by [SEP], and [CLS] added at the start. A softmax layer predicts the start index of the answer span within the context. We fine-tuned BioBERT on aggregated training data from BioASQ versions 1 to 5, cleaning it to retain only question-answer pairs with valid answers—resulting in 530 samples split 94:6 into training (495) and testing (35) sets. To extract the start index of the answer, we used Python’s `find()` function, selecting the instance where the answer text matches the question context most precisely.
>
> A key limitation of current BioBERT is its shared word-piece vocabulary with standard BERT, which lacks biomedical jargon. This restricts its ability to understand domain-specific terms. Future work will involve building a custom pre-trained BERT model from scratch, using PubMed, PMC, and Wikipedia data, to include biomedical terminology in the vocabulary. This could improve performance by enabling better contextual understanding of medical language. Our current model performs well, but further enhancements through domain-specific pretraining are expected to yield even stronger results.

</details>

<details><summary>1,024 tokens · JSON · 409 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "answer_generation": "Model returns n-best predictions; top answer is used for evaluation; start_index found via python find() function; if answer not found, returns -1",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": "Build custom BERT from scratch using PubMed, PMC, Wikipedia; include biomedical jargon in vocab; improve performance via domain-specific pretraining",
  "model_details": {
    "bert_architecture": "BERT-Base (12 layers, 768-dim vectors); BERT-Large has 24 layers and larger vectors; BERT-Base fine-tuned on SQuAD achieves 88.5 F1, BERT-Large achieves 90.9 F1",
    "bert_vs_bio_bert": "BioBERT pretrained on Wikipedia, PMC, PubMed; includes biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
    "vocabulary_limitation": "BioBERT's word-piece vocab lacks biomedical jargon; modifying it would break compatibility with original BERT"
  },
  "performance": "Top MRR in factoid QA (0.6103 in one test batch); highest recall in list-type QA in 4th batch; outperformed in MRR vs prior best (0.4325 by Dimitriadis et al.)",
  "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
  "task_types": {
    "factoid": "evaluated via strict/lenient accuracy and MRR; top MRR score achieved in 3rd test batch",
    "list_type": "evaluated via precision, recall, F-measure; placed 4th in last batch, 3rd in factoid"
  },
  "training_setup": "Aggregated training data from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 546 stored · 1 attempt(s) · accepted</summary>

> BioASQ is a biomedical question answering competition now in its seventh year, featuring tasks in document classification, retrieval, and semantic question answering. In Phase B, systems are given biomedical questions and must generate both exact and ideal answers. Our submission used a fine-tuned BioBERT model, a variant of BERT pretrained on biomedical corpora including PubMed, PMC, and Wikipedia. This model leverages contextual word embeddings, allowing it to better understand biomedical language compared to standard BERT. The system achieved top-tier performance in factoid question answering, particularly in the third test batch, where it secured the highest MRR (Mean Reciprocal Rank) score. In the fourth batch, it also achieved the highest recall for list-type questions. In the final test batch, it placed 4th in list-type and 3rd in factoid-type question answering.
>
> The task is split into two phases: Phase A retrieves relevant documents, snippets, and concepts, while Phase B generates exact and ideal answers. For factoid questions, exact answers are evaluated using strict accuracy (top answer), lenient accuracy (top five), and MRR. List-type answers are assessed via precision, recall, and F-measure. Our system fine-tuned BioBERT on aggregated training data from BioASQ versions 1 to 5, resulting in 530 cleaned question-answer pairs. The dataset was split 94:6 into training (495) and testing (35) sets. To prepare inputs for BioBERT, we converted the data into a format where the model predicts the start index of the answer within the context paragraph. We used Python’s `find()` function to locate the first occurrence of the answer text, returning -1 if not found. When multiple instances exist, the correct instance is selected based on contextual match with the question.
>
> Compared to standard BERT, BioBERT is better suited for biomedical text due to its pretraining on domain-specific sources. However, its word-piece vocabulary remains identical to original BERT, lacking biomedical jargon. This limits its ability to handle specialized terminology. Future work includes building a custom pre-trained BERT model from scratch using PubMed, PMC, and Wikipedia, enabling a tailored vocabulary that includes biomedical terms. This could improve performance by better capturing domain-specific language. Current results show strong performance in factoid and list-type tasks, with MRR reaching 0.6103 in one test batch—outperforming prior state-of-the-art systems like Dimitriadis et al.’s, which achieved 0.4325 in the 6th edition. Our approach combines neural modeling with contextual understanding, offering a robust foundation for future biomedical QA systems.

</details>

<details><summary>2,048 tokens · JSON · 340 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert_vs_bio_bert": "BioBERT pretrained on PubMed, PMC, Wikipedia; better for biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": "Build custom BERT from scratch using PubMed, PMC, Wikipedia; modify vocab to include biomedical jargon; improve performance with domain-specific language support",
  "model_architecture": "Input: question and context with [CLS] and [SEP]; output: softmax layer predicts answer span indices; generates n-best answers (top answer = highest confidence)",
  "performance": "Top MRR in factoid QA (batch 3); highest recall in list-type QA (batch 4); placed 3rd in factoid, 4th in list-type in final batch",
  "start_index": "Found via Python's find() function; returns lowest index of answer in context; -1 if not found; prioritizes context matching with question",
  "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
  "task_types": {
    "factoid": "evaluated by strict/lenient accuracy and MRR; top MRR score 0.6103 in test batch 3",
    "list_type": "evaluated by precision, recall, F-measure; 4th place in last batch, 3rd in factoid"
  },
  "training_data": "Aggregated from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)"
}
~~~~

</details>

### Update 2 of 5

<details><summary>Source passage 2</summary>

> overdose?
> Answer: 'Flumazenil'
> Paragraph(context):
> "Flumazenil use in benzodiazepine overdose in the UK: a retrospective survey of NPIS data. OBJECTIVE: Benzodiazepine (BZD) overdose (OD) continues to cause significant morbidity and mortality in the UK. Flumazenil is an effective antidote but there is a risk of seizures, particularly in those who have co-ingested tricyclic antidepressants. A study was undertaken to examine the frequency of use, safety and efficacy of flumazenil in the management of BZD OD in the UK. METHODS: A 2-year retrospective cohort study was performed of all enquiries to the UK National Poisons Information Service involving BZD OD. RESULTS: Flumazenil was administered to 80 patients in 4504 BZD-related enquiries, 68 of whom did not have ventilatory failure or had recognised contraindications to flumazenil. Factors associated with flumazenil use were increased age, severe poisoning and ventilatory failure. Co-ingestion of tricyclic antidepressants and chronic obstructive pulmonary disease did not influence flumazenil administration. Seizure frequency in patients not treated with flumazenil was 0.3%".
> Actual answer is 'Flumazenil', but there are multiple instances of word 'Flu-mazenil'. Efficient way to identify the start-index for 'Flumazenil'(answer) is to find that particular instance of the word 'Flumazenil' which matches the context for the question. In the above example 'Flumazenil' highlighted in bold is the actual instance that matches question's context. Unfortunately, we could not identify readily available tools that can achieve this goal. In our future work, we look forward to handling these scenarios effectively.
> Note: The creators of 'SQuAD' BIBREF7 have handled the task of identifying answer's start_index effectively. But 'SQuAD' data set is much more general and does not include biomedical question answering data.
> Experiments: Factoid Question Answering Task ::: Training and error analysis
> During our training with the BioASQ data, learning rate is set to 3e-5, as mentioned in the BioBERT paper BIBREF0. We started training the model with 495 available train data and 35 test data by setting number of epochs to 50. After training with these hyper-parameters training accuracy(exact match) was 99.3%(overfitting) and testing accuracy is only 4%. In the next iteration we reduced the number of epochs to 25 then training accuracy is reduced to 98.5% and test accuracy moved to 5%. We further reduced number of epochs to 15, and the resulting training accuracy was 70% and test accuracy 15%. In the next iteration set number of epochs to 12 and achieved train accuracy of 57.7% and test accuracy 23.3%. Repeated the experiment with 11 epochs and found training accuracy to be 57.7% and test accuracy to be same 22%. In the next iteration we set number of epochs to '9' and found training accuracy of 48% and test accuracy of 15%. Hence optimum number of epochs is taken as 12 epochs.
> During our error analysis we found that on test data, model tends to return text in the beginning of the context(paragraph) as the answer. On analysing train data, we found that there are '120'(out of '495') question answering data instances having start_index:0, meaning 120( 25%) question answering data has first word(s) in the context(paragraph) as the answer. We removed 70% of those instances in order to make train data more balanced. In the new train data set we are left with '411' question answering data instances. This time we got the highest test accuracy of 26% at 11 epochs. We have submitted our results for BioASQ test batch-2, got strict accuracy of 32% and our system stood in 2nd place. Initially, hyper-parameter- 'batch size' is set to ‘400’. Later it is tuned to '32'. Although accuracy(exact answer match) remained at 26%, model generated concise and better answers at batch size ‘32’, that is wrong answers are close to the expected answer in good number of cases.
> Example.(from BIBREF8)
> Question: Which mutated gene causes Chediak Higashi Syndrome?
> Exact Answer: ‘lysosomal trafficking regulator gene’.
> The answer returned by a model trained at ‘400’ batch size is ‘Autosomal-recessive complicated spastic paraplegia with a novel lysosomal trafficking regulator’, and from the one trained at ‘32’ batch size is ‘lysosomal trafficking regulator’.
> In further experiments, we have fine tuned the BioBERT model with both ‘SQuAD’ dataset (version 2.0) and BioAsq train data. For training on ‘SQuAD’, hyper parameters- Learning rate and number of epochs are set to ‘3e-3’ and ‘3’ respectively as mentioned in the paper BIBREF1. Test accuracy of the model boosted to 44%. In one more experiment we trained model only on ‘SQuAD’ dataset, this time test accuracy of the model moved to 47%. The reason model did not perform up to the mark when trained with ‘SQuAD’ alongside BioASQ data could be that in formatted BioASQ data, start_index for the answer is not accurate, and affected the overall accuracy.
> Our Systems and Their Performance on Factoid Questions
> We have experimented with several systems and their variations, e.g. created by training with specific additional features (see next subsection). Here is their list and short descriptions. Unfortunately we did not pay attention to naming, and the systems evolved between test batches, so the overall picture can only be understood by looking at the details.
> When we started the experiments our objective was to see whether BioBERT and entailment-based techniques can provide value for in the context of biomedical question answering. The answer to both questions was a yes, qualified by many examples clearly showing the limitations of both methods. Therefore we tried to address some of these limitations using feature engineering with mixed results: some clear errors got corrected and new errors got introduced, without overall improvement but convincing us that in future experiments it might be worth trying feature engineering again especially if more training data were available.
> Overall we experimented with several approaches with the following aspects of the systems changing between batches, that is being absent or present:
> training on BioAsq data vs. training on SQuAD
> using the BioAsq snippets for context vs. using the documents from the provided URLs for context
> adding or not the LAT, i.e. lexical answer type, feature (see BIBREF9, BIBREF10 and an explanation in the subsection just below).
> For Yes/No questions (only) we experimented with the entailment methods.
> We will discuss the performance of these models below and in Section 6. But before we do that, let us discuss a feature engineering experiment which eventually produced mixed results, but where we feel it is potentially useful in future experiments.
> Our Systems and Their Performance on Factoid Questions ::: LAT Feature considered and its impact (slightly negative)
> During error analysis we found that for some cases, answer being returned by the model is far away from what it is being asked in the Question.
> Example: (from BIBREF8)
> Question: Hy's law measures failure of which organ?
> Actual Answer: ‘Liver’.
> The answer returned by one of our models was ‘alanine aminotransferase’, which is an enzyme. The model returns an enzyme, when the question asked for the organ name. To address this type of errors, we decided to try the concepts of ‘Lexical Answer Type’ (LAT) and Focus Word, which was used in IBM Watson, see BIBREF11 for overview; BIBREF10 for technical details, and BIBREF9 for details on question analysis. In an example given in the last source we read:
> POETS &amp; POETRY: He was a bank clerk in the Yukon before he published "Songs of a Sourdough" in 1907.
> The focus is the part of the question that is a reference to the answer. In the example above, the focus is "he".
> LATs are terms in the question that indicate what type of entity is being asked for.
> The headword of the focus is generally a LAT, but questions often contain additional LATs, and in the Jeopardy! domain, categories are an additional source of LATs.
> (...) In the example, LATs are "he", "clerk", and "poet".
> For example in the question "Which plant does oleuropein originate from?" (BIBREF8). The LAT here is ‘plant’. For the BioAsq task we did not need to explicitly distinguish between the focus and the LAT concepts. In this example, the expectation is that answer returned by the model is a plant. Thus it is conceivable that the cosine distance between contextual embedding of word 'plant' in the question and contextual embedding for the answer present in the paragraph(context) is comparatively low. As a result model learns to adjust its weights during training phase and returns answers with low cosine distance with the LAT.
> We used Stanford CoreNLP BIBREF12 library to write rules for extracting lexical answer type present in the question, both 'parts of speech'(POS) and dependency parsing functionality was used. We incorporated the Lexical Answer Type into one of our systems,

</details>

<details><summary>512 tokens · Paragraphs · 466 stored · 2 attempt(s) · accepted</summary>

> BioASQ is a seven-year biomedical QA competition with phases for classification, retrieval, and answer generation. Our system uses a fine-tuned BioBERT model pretrained on Wikipedia, PMC, and PubMed, leveraging contextual embeddings for better biomedical understanding. The model has 12 layers and 768-dim embeddings; BERT-Large performs better but is not used. BioBERT’s vocabulary lacks key medical jargon, limiting effectiveness. We trained on 530 cleaned QA pairs from BioASQ 1–5, split 94:6. For factoid questions, the model returns ranked n-best answers, selecting the top one. In test batch 3, it achieved highest MRR; in batch 4, highest recall for list-type questions. Final batch: 4th in list-type, 3rd in factoid. MRR reached 0.6103—higher than prior best of 0.4325.
>
> Training showed overfitting: 50 epochs gave 99.3% train, 4% test accuracy. Reducing epochs to 12 improved test accuracy to 23.3%. At 11 epochs, test accuracy reached 22%. We removed 70% of training cases where answer start index was 0 (25% of data), leaving 411 instances. Test accuracy rose to 26% at 11 epochs. Batch size was reduced from 400 to 32, improving answer conciseness and reducing wrong answers. SQuAD training boosted test accuracy to 44% and 47% when trained alone. Combining SQuAD and BioASQ degraded performance due to inaccurate start indices.
>
> We tested Lexical Answer Type (LAT) to guide answers. In one case, model returned "alanine aminotransferase" instead of "liver". Using Stanford CoreNLP, we extracted LATs via POS and dependency parsing. The feature reduced some errors but had mixed results. Future work includes building a custom pre-trained BERT model with biomedical jargon and tools to identify correct answer start indices, such as distinguishing "Flumazenil" from "Flu-mazenil" in clinical texts.

</details>

<details><summary>512 tokens · JSON · 371 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "bert": "Bidirectional Encoder Representations from Transformers; learns context-aware word embeddings; fine-tuned for QA with softmax layer to predict answer spans.",
  "bio_bert": "BERT trained on biomedical texts; uses PubMed, PMC, Wikipedia; word-piece vocab lacks biomedical jargon.",
  "bioasq": "Biomedical QA competition with retrieval and answer generation phases.",
  "error_analysis": "25% of training data has start_index:0; removed 70% to balance data; model often returns first words of context; LAT feature failed to consistently improve answers; returned 'alanine aminotransferase' for 'Liver' question; 'Flumazenil' identified via context match, no automated tool available.",
  "evaluation": "Factoid: strict/lenient accuracy, MRR; List: precision, recall, F-measure.",
  "experiments": "Optimal epochs: 12; batch size reduced from 400 to 32; training on SQuAD improves accuracy; combined training failed due to inaccurate start_index.",
  "future_work": "Build custom BERT with biomedical jargon; improve start_index detection in context; explore LAT and feature engineering with more data.",
  "limitation": "Vocab lacks biomedical jargon; inaccurate start_index in BioASQ data; model returns early context answers; LAT feature had mixed results.",
  "performance": "2nd place in BioASQ test batch-2 (strict accuracy 32%); test accuracy 26% at 12 epochs; batch size 32 improves answer quality; SQuAD training boosts accuracy to 44% or 47%.",
  "system": "BioBERT-based model fine-tuned for biomedical QA; uses contextual embeddings; trained on BioASQ and SQuAD; incorporates LAT feature.",
  "task": "Factoid and list-type questions; exact answers required."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 887 stored · 1 attempt(s) · accepted</summary>

> BioASQ is a biomedical question answering competition in its seventh year, featuring tasks in document classification, retrieval, and semantic question answering. In Phase B, systems receive biomedical questions and must generate both exact and ideal answers. Our submission used a fine-tuned BioBERT-based model, leveraging contextual word embeddings to improve performance on biomedical text. BioBERT, derived from BERT, is pretrained on Wikipedia, PubMed, and PMC, making it more effective for medical domains than standard BERT, which uses general web text. While both models share the same architecture, BioBERT’s domain-specific pretraining enhances understanding of medical terminology and context.
>
> Our system achieved top-tier results in factoid question answering, particularly in the third test batch with the highest Mean Reciprocal Rank (MRR). In the final test batch, it placed third in factoid questions and fourth in list-type questions, achieving the highest recall in list-type questions during the fourth test batch. Evaluation metrics vary: factoid answers are scored using strict accuracy, lenient accuracy (top 5), and MRR; list answers are assessed via precision, recall, and F-measure.
>
> The model architecture follows BERT’s standard format, with question and context separated by [SEP] and [CLS] added at the start. A softmax layer predicts the start index of the answer span within the context. We fine-tuned BioBERT on aggregated training data from BioASQ versions 1 to 5, cleaning it to retain only valid question-answer pairs—resulting in 530 samples split 94:6 into training (495) and testing (35) sets. To extract the start index, we used Python’s `find()` function, selecting the instance where the answer text matches the context most precisely. However, in cases like "Flumazenil," where variants such as "Flu-mazenil" appear, the correct instance must be identified manually. No readily available tools exist for this, and future work will focus on improving such detection.
>
> Training experiments revealed overfitting at high epochs: with 50 epochs, training accuracy reached 99.3% but test accuracy dropped to 4%. Reducing epochs to 25 improved test accuracy to 5%, and further reductions to 15, 12, and 11 epochs yielded test accuracies of 15%, 23.3%, and 22%, respectively. The optimal number of epochs was set to 12. Error analysis showed that 25% of training data (120 instances) had start_index 0, meaning the model often returned answers from the beginning of the context. After removing 70% of these cases, the training set was reduced to 411 instances, resulting in a test accuracy of 26% at 11 epochs. Batch size was initially set to 400, then tuned to 32, where accuracy remained stable but answers became more concise and closer to expected responses.
>
> An example illustrates this: for the question "Which mutated gene causes Chediak Higashi Syndrome?", the model trained at batch size 400 returned a long, incorrect phrase, while at batch size 32 it correctly returned "lysosomal trafficking regulator gene." Training on SQuAD (version 2.0) boosted test accuracy to 44%, and training solely on SQuAD achieved 47%. However, combining SQuAD with BioASQ led to lower performance due to inaccurate start_index annotations in BioASQ data.
>
> We experimented with multiple system variations: training on BioASQ vs. SQuAD, using snippets vs. full documents, and adding the Lexical Answer Type (LAT) feature. LAT helps identify the type of entity being asked—for example, "liver" for an organ or "plant" for a species. We used Stanford CoreNLP to extract LATs via POS and dependency parsing. In one case, a model incorrectly returned "alanine aminotransferase" instead of "liver," highlighting the need for such features. While LAT integration showed mixed results, it demonstrated potential for future improvements, especially with more training data. Future work includes building a custom pre-trained BERT model using PubMed, PMC, and Wikipedia to include biomedical jargon and improve contextual understanding.

</details>

<details><summary>1,024 tokens · JSON · 820 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "answer_generation": "Model returns n-best predictions; top answer selected; start_index found via context matching (e.g., identifying correct instance of 'Flumazenil'); no ready tools for such cases; SQuAD handles start_index effectively but lacks biomedical focus",
  "bioasq": "7th-year biomedical QA competition with Phase A (retrieval) and Phase B (exact answer generation); system achieved 2nd place in test batch-2 with 32% strict accuracy",
  "fine_tuning": "trained on SQuAD v2.0 (learning rate: 3e-3, epochs: 3) → 44% test accuracy; trained only on SQuAD → 47% accuracy; performance dropped when combining SQuAD and BioASQ due to inaccurate start_index in BioASQ data",
  "future_work": "Improve start_index detection for biomedical terms; explore feature engineering (e.g., LAT, focus word) with more data; build custom BERT from scratch using PubMed, PMC, Wikipedia with biomedical jargon; enhance domain-specific pretraining",
  "lat_feature": "used Stanford CoreNLP to extract lexical answer type (LAT) from questions; LAT helps model align answer type (e.g., organ vs. enzyme); example: question 'Hy's law measures failure of which organ?' → answer 'Liver'; model returned 'alanine aminotransferase' without LAT; LAT improved alignment; impact: slightly negative due to introduced errors",
  "model_details": {
    "bert_architecture": "BERT-Base (12 layers, 768-dim); BERT-Large (24 layers, larger vectors); BERT-Base fine-tuned on SQuAD: 88.5 F1; BERT-Large: 90.9 F1",
    "bert_vs_bio_bert": "BioBERT pretrained on Wikipedia, PMC, PubMed; shares BERT word-piece vocab; lacks biomedical jargon; modifying vocab breaks compatibility",
    "vocabulary_limitation": "BioBERT's vocab lacks biomedical jargon; incompatible with original BERT if modified"
  },
  "performance": {
    "factoid": "top MRR: 0.6103 (test batch); outperformed prior best (0.4325); strict accuracy: 32% in test batch-2; test accuracy: 26% at 11 epochs; batch size 32 improves answer quality; overfitting initially (99.3% train, 4% test); optimal epochs: 12; error analysis shows 25% of train data has start_index:0; removed 70% of such cases to improve balance",
    "list_type": "placed 4th in last batch, 3rd in factoid; evaluated via precision, recall, F-measure"
  },
  "system": "BioBERT-based model fine-tuned for biomedical QA; uses contextual embeddings; experimented with LAT feature (lexical answer type) to improve answer relevance; added focus word and POS rules via Stanford CoreNLP",
  "task_types": {
    "factoid": "evaluated via strict/lenient accuracy, MRR; top MRR in 3rd batch; 2nd place in test batch-2",
    "list_type": "evaluated via precision, recall, F-measure; 4th in last batch"
  },
  "training_setup": {
    "data": "aggregated from BioASQ v1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)",
    "error_analysis": "25% of train data has start_index:0; removed 70% to balance; improved test accuracy to 26% at 11 epochs; model returns early context text often; LAT feature introduced to guide answer type; mixed results; improved answer relevance in some cases but introduced new errors",
    "hyperparameters": {
      "batch_size": [
        400,
        32
      ],
      "epochs": [
        50,
        25,
        15,
        12,
        11,
        9
      ],
      "learning_rate": 3e-05
    }
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 704 stored · 1 attempt(s) · accepted</summary>

> BioASQ is a biomedical question answering competition in its seventh year, featuring tasks in document classification, retrieval, and semantic question answering. In Phase A, systems retrieve relevant documents, snippets, and concepts; in Phase B, they generate exact and ideal answers. Our system uses a fine-tuned BioBERT model, pretrained on biomedical corpora including PubMed, PMC, and Wikipedia, which provides better contextual understanding of biomedical language than standard BERT. Despite sharing the same word-piece vocabulary, BioBERT’s domain-specific pretraining improves performance in biomedical contexts. However, its lack of specialized terminology limits handling of niche biomedical jargon. Future work includes building a custom pre-trained BERT model with a tailored vocabulary to better capture domain-specific language.
>
> The system achieved top-tier performance in factoid question answering, particularly in the third test batch with the highest MRR (0.6103), outperforming prior state-of-the-art systems like Dimitriadis et al. (0.4325). In the fourth batch, it achieved the highest recall for list-type questions. In the final batch, it placed 4th in list-type and 3rd in factoid-type tasks. Training used 530 cleaned question-answer pairs from BioASQ versions 1–5, split 94:6 into training (495) and testing (35) sets. Inputs were formatted to predict the start index of the answer within the context paragraph. The `find()` function was used to locate the first occurrence of the answer text, with -1 returned if not found. When multiple instances exist, the correct one is selected based on contextual match with the question.
>
> Error analysis revealed that the model often returned answers from the beginning of the context, with 25% of training data (120 instances) having start_index:0. To improve balance, 70% of these were removed, leaving 411 instances. After retraining, test accuracy reached 26% at 11 epochs, with 12 epochs yielding 23.3% test accuracy. Optimal performance was achieved at 12 epochs. Batch size was initially set to 400, then tuned to 32, where accuracy remained stable but answers became more concise and closer to expected responses. For example, a model trained at batch size 32 correctly returned “lysosomal trafficking regulator” for a Chediak-Higashi Syndrome question, while the batch size 400 version returned a longer, incorrect phrase.
>
> We experimented with training on both BioASQ and SQuAD datasets. Training only on SQuAD achieved 47% test accuracy, while training on both led to lower performance due to inaccurate start_index annotations in BioASQ data. A feature engineering approach using Lexical Answer Type (LAT) was tested to improve answer relevance. LATs identify the type of entity being asked—such as “organ” or “gene”—and help guide the model to return answers matching the expected type. For example, in the question “Hy’s law measures failure of which organ?”, the model without LAT returned “alanine aminotransferase” (an enzyme), while LAT-based systems were designed to prioritize organ-level answers. Using Stanford CoreNLP, we extracted LATs via POS and dependency parsing. While the LAT feature showed mixed results, it demonstrated potential for future improvements with more data and refined rules.

</details>

<details><summary>2,048 tokens · JSON · 847 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "bert_vs_bio_bert": "BioBERT pretrained on PubMed, PMC, Wikipedia; better for biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": [
    "Build custom BERT from scratch using PubMed, PMC, Wikipedia; modify vocab to include biomedical jargon; improve performance with domain-specific language support",
    "Handle cases where answer appears as 'Flu-mazenil' or similar variants; identify correct instance matching context",
    "Explore feature engineering with LAT (Lexical Answer Type) and focus words; improve answer relevance",
    "Tune hyperparameters for better generalization and answer quality"
  ],
  "model_architecture": "Input: question and context with [CLS] and [SEP]; output: softmax layer predicts answer span indices; generates n-best answers (top answer = highest confidence)",
  "performance": {
    "error_analysis": "Model tends to return answers from start of context; 25% of train data has start_index:0; removed 70% to balance data; improved test accuracy to 26%",
    "example_answers": {
      "autonomous_recessive_complicated_spastic_paraplegia": "Autosomal-recessive complicated spastic paraplegia with a novel lysosomal trafficking regulator",
      "flumazenil": "Flumazenil",
      "liver": "liver",
      "lysosomal_trafficking_regulator": "lysosomal trafficking regulator"
    },
    "factoid": {
      "batch_3": "0.6103",
      "batch_4": "4th",
      "final_batch": "3rd",
      "mrr": "0.6103 (batch 3)",
      "strict_accuracy": "32% (batch 2)",
      "test_accuracy": "26% (11 epochs)",
      "top_place": "2nd (batch 2)"
    },
    "lat_feature": "Introduced to improve answer relevance; extracts lexical answer type (LAT) using Stanford CoreNLP; e.g., in 'Hy's law measures failure of which organ?' LAT is 'organ'; model learns to return answers with low cosine distance to LAT; slightly negative impact in some cases; e.g., returned 'alanine aminotransferase' instead of 'liver'",
    "list_type": "4th place in final batch, 3rd in factoid",
    "start_index": "Found via Python's find() function; returns lowest index of answer in context; -1 if not found; prioritizes context matching with question; requires identifying correct instance (e.g., 'Flumazenil' vs 'Flu-mazenil')",
    "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
    "task_types": {
      "factoid": {
        "evaluation": "strict/lenient accuracy and MRR",
        "final_place": "3rd",
        "top_mrr": "0.6103 (batch 3)"
      },
      "list_type": {
        "evaluation": "precision, recall, F-measure",
        "final_place": "4th"
      }
    },
    "training_data": {
      "batch_size_tuning": "initially 400, tuned to 32; improved answer conciseness and relevance",
      "epochs": "optimal at 12; accuracy: 57.7% train, 23.3% test; 11 epochs: 57.7% train, 22% test; 9 epochs: 48% train, 15% test",
      "final_train_size": "411 (after removing 70% of start_index:0 cases)",
      "learning_rate": "3e-5 (BioBERT baseline), 3e-3 (SQuAD)",
      "source": "Aggregated from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)",
      "squad_training": "trained on SQuAD v2.0 with 3e-3 LR and 3 epochs; test accuracy 44%; trained only on SQuAD: 47% accuracy; performance drop when combined with BioASQ due to inaccurate start_index in BioASQ data"
    }
  }
}
~~~~

</details>

### Update 3 of 5

<details><summary>Source passage 3</summary>

> UNCC_QA1 in Batch 4. This system underperformed our system FACTOIDS by about 3% in the MRR measure, but corrected errors such as in the example above.
> Our Systems and Their Performance on Factoid Questions ::: LAT Feature considered and its impact (slightly negative) ::: Assumptions and rules for deriving lexical answer type.
> There are different question types: ‘Which’, ‘What’, ‘When’, ‘How’ etc. Each type of question is being handled differently and there are commonalities among the rules written for different question types. Question words are identified through parts of speech tags: 'WDT', 'WRB' ,'WP'. We assumed that LAT is a ‘Noun’ and follows the question word. Often it was also a subject (nsubj). This process is illustrated in Fig.FIGREF15.
> LAT computation was governed by a few simple rules, e.g. when a question has multiple words that are 'Subjects’ (and ‘Noun’), a word that is in proximity to the question word is considered as ‘LAT’. These rules are different for each "Wh" word.
> Namely, when the word immediately following the question word is a Noun, window size is set to ‘3’. The window size ‘3’ means we iterate through the next ‘3’ words to check if any of the word is both Noun and Subject, If so, such word is considered the ‘LAT’; else the word that is present very next to the question word is considered as the ‘LAT’.
> For questions with words ‘Which’ , ‘What’, ‘When’; a Noun immediately following the question word is very often the LAT, e.g. 'enzyme' in Which enzyme is targeted by Evolocumab?. When the word immediately following the question word is not a Noun, e.g. in What is the function of the protein Magt1? the window size is set to ‘5’, and we iterate through the next ‘5’ words (if present) and search for the word that is both Noun and Subject. If present, the word is considered as the ‘LAT’; else, the Noun in close proximity to the question word and following it is returned as the ‘LAT’.
> For questions with question words: ‘When’, ‘Who’, ‘Why’, the ’LAT’ is a question word itself. For the word ‘How', e.g. in How many selenoproteins are encoded in the human genome?, we look at the adjective and if we find one, we take it to be the LAT, otherwise the word 'How' is considered as the ‘LAT’.
> Perhaps because of using only very simple rules, the accuracy for ‘LAT’ derivation is 75%; that is, in the remaining 25% of the cases the LAT word is identified incorrectly. Worth noting is that the overall performance the system that used LATs was slightly inferior to the system without LATs, but the types of errors changed. The training used BioBERT with the LAT feature as part of the input string. The errors it introduces usually involve finding the wrong element of the correct type e.g. wrong enzyme when two similar enzymes are described in the text, or 'neuron' when asked about a type of cell with a certain function, when the answer calls for a different cell category, adipocytes, and both are mentioned in the text. We feel with more data and additional tuning or perhaps using an ensemble model, we might be able to keep the correct answers, and improve the results on the confusing examples like the one mentioned above. Therefore if we improve our ‘LAT’ derivation logic, or have larger datasets, then perhaps the neural network techniques they will yield better results.
> Our Systems and Their Performance on Factoid Questions ::: Impact of Training using BioAsq data (slightly negative)
> Training on BioAsq data in our entry in Batch 1 and Batch 2 under the name QA1 showed it might lead to overfitting. This happened both with (Batch 2) and without (Batch 1) hyperparameters tuning: abysmal 18% MRR in Batch 1, and slighly better one, 40% in Batch 2 (although in Batch 2 it was overall the second best result in MRR but 16% lower than the highest score).
> In Batch 3 (only), our UNCC_QA3 system was fine tuned on BioAsq and SQuAD 2.0 BIBREF7, and for data preprocessing Context paragraph is generated from relevant snippets provided in the test data. This system underperformed, by about 2% in MRR, our other entry UNCC_QA1, which was also an overall category winner for this batch. The latter was also trained on SQuAD, but not on BioAsq. We suspect that the reason could be the simplistic nature of the find() function described in Section 3.1. So, this could be an area where a better algorithm for finding the best occurrence of an entity could improve performance.
> Our Systems and Their Performance on Factoid Questions ::: Impact of Using Context from URLs (negative)
> In some experiments, for context in testing, we used documents for which URL pointers are provided in BioAsq. However, our system UNCC_QA3 underperformed our other system tested only on the provided snippets.
> In Batch 5 the underperformance was about 6% of MRR, compared to our best system UNCC_QA1, and by 9% to the top performer.
> Performance on Yes/No and List questions
> Our work focused on Factoid questions. But we also have done experiments on List-type and Yes/No questions.
> Performance on Yes/No and List questions ::: Entailment improves Yes/No accuracy
> We started by answering always YES (in batch 2 and 3) to get the baseline performance. For batch 4 we used entailment. Our algorithm was very simple: Given a question we iterate through the candidate sentences and try to find any candidate sentence is contradicting the question (with confidence over 50%), if so 'No' is returned as answer, else 'Yes' is returned. In batch 4 this strategy produced better than the BioAsq baseline performance, and compared to our other systems, the use of entailment increased the performance by about 13% (macro F1 score). We used 'AllenNlp' BIBREF13 entailment library to find entailment of the candidate sentences with question.
> Performance on Yes/No and List questions ::: For List-type the URLs have negative impact
> Overall, we followed the similar strategy that's been followed for Factoid Question Answering task. We started our experiment with batch 2, where we submitted 20 best answers (with context from snippets). Starting with batch 3, we performed post processing: once models generate answer predictions (n-best predictions), we do post-processing on the predicted answers. In test batch 4, our system (called FACTOIDS) achieved highest recall score of ‘0.7033’ but low precision of 0.1119, leaving open the question of how could we have better balanced the two measures.
> In the post-processing phase, we take the top ‘20’ (batch 3) and top 5 (batch 4 and 5), predicted answers, tokenize them using common separators: 'comma' , 'and', 'also', 'as well as'. Tokens with characters count more than ‘100’ are eliminated and rest of the tokens are added to the list of possible answers. BioASQ evaluation mechanism does not consider snippets with more than ‘100’ characters as a valid answer. Considering lengthy snippets in to the list of answers would reduce the mean precision score. As a final step, duplicate snippets in the answer pool are removed. For example, consider these top 3 answers predicted by the system (before post-processing):
> {
> "text": "dendritic cells",
> "probability": 0.7554540733426441,
> "start_logit": 8.466046333312988,
> "end_logit": 9.536355018615723
> },
> {
> "text": "neutrophils, macrophages and
> distinct subtypes of dendritic cells",
> "probability": 0.13806867348304214,
> "start_logit": 6.766478538513184,
> "end_logit": 9.536355018615723
> },
> {
> "text": "macrophages and distinct subtypes of dendritic",
> "probability": 0.013973475271178242,
> "start_logit": 6.766478538513184,
> "end_logit": 7.24576473236084
> },
> After execution of post-processing heuristics, the list of answers returned is as follows:
> ["dendritic cells"],
> ["neutrophils"],
> ["macrophages"],
> ["distinct subtypes of dendritic cells"]
> Summary of our results
> The tables below summarize all our results. They show that the performance of our systems was mixed. The simple architectures and algorithm we used worked very well only in Batch 3. However, we feel we can built a better system based on this experience. In particular we observed both the value of contextual embeddings and of feature engineering (LAT), however we failed to combine them properly.
> Summary of our results ::: Factoid questions ::: Systems

</details>

<details><summary>512 tokens · Paragraphs · 453 stored · 2 attempt(s) · accepted</summary>

> Our system uses fine-tuned BioBERT (12 layers, 768-dim) pretrained on Wikipedia, PMC, PubMed. Achieved MRR of 0.6103—best prior was 0.4325. Final batch: 3rd in factoid, 4th in list-type. Overfitting at 50 epochs (99.3% train, 4% test); reduced to 12 epochs, test accuracy 23.3%. Removed 70% of cases with zero answer start index (originally 25%), accuracy rose to 26%. Batch size reduced from 400 to 32, improved conciseness. SQuAD training boosted accuracy to 44–47%. Combining SQuAD and BioASQ degraded performance due to inaccurate start indices.
>
> LAT feature used via POS and dependency parsing. For ‘Which’, ‘What’, ‘When’, LAT is a noun after question word; if not, scan next 3–5 words for noun+subject. For ‘How’, use adjective if present; else use ‘How’. For ‘Who’, ‘Why’, LAT is the question word. LAT accuracy: 75%. Errors include wrong enzymes or misidentifying cell types (e.g., neuron vs. adipocyte). Simple rules limit robustness.
>
> Training on BioASQ caused overfitting: Batch 1 MRR 18%, Batch 2 40% (still below best). Batch 3 system (BioASQ + SQuAD) underperformed by ~2% vs. UNCC_QA1 (trained only on SQuAD). Using URLs for context reduced performance by 6% (Batch 5), 9% vs. top performer.
>
> Yes/No: entailment strategy (check for contradictions) improved macro F1 by ~13% in Batch 4. List-type: post-processing removed long tokens (&gt;100 chars) and duplicates. Recall 0.7033, precision 0.1119.
>
> Future work: build custom biomedical BERT with jargon and better start index detection.

</details>

<details><summary>512 tokens · JSON · 371 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "bert": "Bidirectional Encoder Representations from Transformers; learns context-aware word embeddings; fine-tuned for QA with softmax layer to predict answer spans.",
  "bio_bert": "BERT trained on biomedical texts; uses PubMed, PMC, Wikipedia; word-piece vocab lacks biomedical jargon.",
  "bioasq": "Biomedical QA competition with retrieval and answer generation phases.",
  "error_analysis": "25% of training data has start_index:0; removed 70% to balance data; model often returns first words of context; LAT feature failed to consistently improve answers; returned 'alanine aminotransferase' for 'Liver' question; 'Flumazenil' identified via context match, no automated tool available.",
  "evaluation": "Factoid: strict/lenient accuracy, MRR; List: precision, recall, F-measure.",
  "experiments": "Optimal epochs: 12; batch size reduced from 400 to 32; training on SQuAD improves accuracy; combined training failed due to inaccurate start_index.",
  "future_work": "Build custom BERT with biomedical jargon; improve start_index detection in context; explore LAT and feature engineering with more data.",
  "limitation": "Vocab lacks biomedical jargon; inaccurate start_index in BioASQ data; model returns early context answers; LAT feature had mixed results.",
  "performance": "2nd place in BioASQ test batch-2 (strict accuracy 32%); test accuracy 26% at 12 epochs; batch size 32 improves answer quality; SQuAD training boosts accuracy to 44% or 47%.",
  "system": "BioBERT-based model fine-tuned for biomedical QA; uses contextual embeddings; trained on BioASQ and SQuAD; incorporates LAT feature.",
  "task": "Factoid and list-type questions; exact answers required."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 949 stored · 1 attempt(s) · accepted</summary>

> Our system competed in the seventh year of BioASQ, focusing on factoid and list-type question answering. We used a fine-tuned BioBERT model, pretrained on Wikipedia, PubMed, and PMC, which outperformed standard BERT due to its domain-specific medical knowledge. In Phase B, systems generate both exact and ideal answers, with our model achieving top-tier results in factoid tasks, especially in the third test batch with the highest Mean Reciprocal Rank (MRR). In the final batch, it placed third in factoid questions and fourth in list-type questions, achieving the highest recall in list-type questions during the fourth batch.
>
> Evaluation metrics differ: factoid answers are scored by strict accuracy, lenient accuracy (top 5), and MRR; list answers are assessed via precision, recall, and F-measure. The model architecture follows BERT’s format, with [SEP] and [CLS] tokens separating question and context. A softmax layer predicts the start index of the answer span. We fine-tuned on aggregated data from BioASQ versions 1–5, cleaning to retain only valid question-answer pairs—resulting in 530 samples split 94:6 into training (495) and testing (35). The start index was extracted using Python’s `find()` function, but manual correction was needed for cases like "Flumazenil" where variants exist. No automated tools exist for such cases, and future work will improve detection.
>
> Training revealed overfitting: at 50 epochs, training accuracy reached 99.3% but test accuracy dropped to 4%. Reducing epochs to 12 improved test accuracy to 22%, with 11 epochs yielding 26% accuracy after removing 70% of cases where start_index was 0. Batch size was reduced from 400 to 32, improving answer conciseness and alignment with expected responses. Training on SQuAD alone boosted test accuracy to 47%, while combining SQuAD and BioASQ reduced performance due to inaccurate start_index annotations in BioASQ data.
>
> We experimented with the Lexical Answer Type (LAT) feature, derived using POS and dependency parsing. For "Which," "What," "When" questions, LAT is typically a noun immediately following the question word. If not, a window of 3–5 words is scanned for a noun and subject. For "How," the LAT is an adjective or the word "How" itself. For "Who" and "Why," the LAT is the question word. These rules are simple and yield 75% accuracy, but 25% of cases are misclassified. Errors include selecting wrong enzymes or cells (e.g., "neuron" instead of "adipocytes"). Despite slightly negative performance, LAT improved error types and showed potential with better data or tuning.
>
> Training on BioASQ alone led to overfitting: Batch 1 achieved only 18% MRR, Batch 2 improved to 40% but still 16% below the top score. In Batch 3, a system using both BioASQ and SQuAD underperformed by 2% in MRR compared to UNCC_QA1, which trained only on SQuAD. We suspect this stems from the simplistic `find()` function, which fails to identify the best answer occurrence. Using full document contexts from URLs instead of snippets also hurt performance—by 6% in Batch 4 and 9% in Batch 5 compared to our best system.
>
> For Yes/No questions, we initially returned "YES" as a baseline. In Batch 4, using entailment—where candidate sentences are checked for contradiction—improved performance by 13% in macro F1. We used AllenNLP to detect entailment. For list-type questions, post-processing was applied: top predictions were tokenized using separators like "and," "also," and "as well as," with tokens over 100 characters removed. Duplicates were eliminated. This improved recall to 0.7033 in Batch 4 but left precision low at 0.1119. The use of long snippets reduced precision, as BioASQ disallows answers over 100 characters.
>
> Overall, our results were mixed. Simple architectures worked well only in Batch 3. While contextual embeddings and feature engineering (like LAT) showed value, they were not effectively combined. Future work will focus on improving start_index detection, refining LAT rules, and using larger, cleaner datasets or ensemble models to handle ambiguous cases.

</details>

<details><summary>1,024 tokens · JSON · 743 stored · 3 attempt(s) · accepted</summary>

~~~~json
{
  "answer_generation": "n-best predictions; top answer selected; start_index via context matching; early context often returned; entailment improved Yes/No accuracy by ~13% (macro F1); post-processed list answers (remove >100 chars, duplicates)",
  "bioasq": "7th-year competition; Phase A/B; 2nd in test batch-2 (32% strict accuracy); training on BioASQ caused overfitting (MRR: 18% Batch 1, 40% Batch 2); Batch 3 underperformed by ~2% MRR vs UNCC_QA1; Batch 5: ~6% MRR drop vs best, ~9% vs top",
  "fine_tuning": "SQuAD only: 47% accuracy; SQuAD + BioASQ: inaccurate start_index; Batch 3 (SQuAD+BioASQ): ~2% MRR lower than UNCC_QA1; hyperparams: batch_size [400,32], epochs [50,25,15,12,11,9], LR 3e-05",
  "future_work": "improve start_index detection; refine LAT rules; use ensemble models for ambiguous cases; better entity matching; build domain-specific BERT with PubMed, PMC, Wikipedia",
  "lat_feature": "POS-based (WDT, WRB, WP); LAT = noun after question word; window size 3 (if next word noun), 5 (else); 'When', 'Who', 'Why' → question word; 'How' → adjective or 'How'; 75% accuracy; errors: wrong enzyme or cell type (e.g., neuron vs adipocytes); better rules/data could fix",
  "model_details": {
    "bert_architecture": "BERT-Base (12L, 768D); BERT-Large (24L, larger vectors); SQuAD: 88.5/90.9 F1",
    "bert_vs_bio_bert": "shares vocab; lacks biomedical jargon; vocab changes break compatibility",
    "vocabulary_limitation": "lacks biomedical jargon; incompatible if modified"
  },
  "performance": {
    "factoid": "MRR: 0.6103; underperformed UNCC_QA1 by ~3% in Batch 4; strict accuracy: 32%; overfitting initially; optimal epochs: 12; 25% train data has start_index:0; removed 70% to balance",
    "list_type": "recall 0.7033 (Batch 4), precision 0.1119; post-processed to remove long tokens and duplicates",
    "yes_no": "baseline: always YES; entailment improved F1 by ~13% in Batch 4"
  },
  "system": "BioBERT-based; contextual embeddings; LAT feature with POS rules; post-processing for list answers; entailment for Yes/No",
  "task_types": {
    "factoid": "MRR top in 3rd batch; 2nd in test batch-2",
    "list_type": "recall 0.7033; low precision; post-processing improved balance",
    "yes_no": "F1 improved by ~13% with entailment"
  },
  "training_setup": {
    "data": "530 QA pairs; 94:6 split; cleaned BioASQ v1–5",
    "error_analysis": "25% train data has start_index:0; removed 70% to balance; overfitting in BioASQ training; context from URLs reduced performance (Batch 5: ~6% MRR drop vs best)"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 843 stored · 1 attempt(s) · accepted</summary>

> Our system, built on a fine-tuned BioBERT model pretrained on PubMed, PMC, and Wikipedia, achieved top-tier performance in factoid question answering, particularly in Batch 3 with an MRR of 0.6103—outperforming prior state-of-the-art systems like Dimitriadis et al. (0.4325). In Batch 4, it achieved the highest recall for list-type questions, and in the final batch, placed 4th in list-type and 3rd in factoid-type tasks. Training used 530 cleaned question-answer pairs from BioASQ versions 1–5, split 94:6 into training and testing sets. The model predicts the start index of the answer within the context paragraph using a `find()` function, returning -1 if not found. When multiple instances exist, the correct one is selected based on contextual match with the question. A key issue was 25% of training data having start_index:0, which was mitigated by removing 70% of these instances, leaving 411. Retraining at 12 epochs achieved optimal test accuracy of 23.3%, with batch size tuned from 400 to 32, improving answer conciseness and alignment with expected responses—e.g., correctly returning “lysosomal trafficking regulator” for a Chediak-Higashi Syndrome query.
>
> We experimented with training on both BioASQ and SQuAD, but found that BioASQ’s inaccurate start_index annotations degraded performance. Training only on SQuAD yielded 47% test accuracy, while combining datasets led to lower results. To improve answer relevance, we introduced a Lexical Answer Type (LAT) feature derived via POS and dependency parsing using Stanford CoreNLP. LAT identifies the type of entity—such as “organ” or “gene”—to guide the model. For example, in “Hy’s law measures failure of which organ?”, LAT-based systems prioritize organ-level answers over enzymes like “alanine aminotransferase.” Rules for LAT derivation vary by question type: for “which,” “what,” and “when,” a noun immediately following the question word is typically the LAT; if not, a window of 3–5 words is scanned for a noun and subject. For “how,” the LAT is often an adjective; for “who” or “why,” the LAT is the question word itself. Despite a 75% accuracy rate in LAT identification, 25% of cases were misclassified, leading to errors such as selecting “neuron” instead of “adipocytes” when the latter was the correct answer. These errors suggest that while LAT improves answer type alignment, it introduces type-specific misclassifications.
>
> Training on BioASQ data showed signs of overfitting: Batch 1 achieved only 18% MRR, Batch 2 slightly better at 40%, and Batch 3 saw a 2% drop in MRR compared to UNCC_QA1, which was trained only on SQuAD. We suspect this stems from the simplistic `find()` function, which fails to identify the best contextual match. Using full document URLs in testing also underperformed—by 6% in Batch 5 and 9% compared to the top performer—indicating that context from snippets is more effective. For Yes/No questions, we improved accuracy by using entailment: if any candidate sentence contradicts the question with confidence &gt;50%, the answer is “No”; otherwise, “Yes.” This boosted macro F1 by ~13% in Batch 4. For list-type questions, post-processing reduced long, overlong snippets (over 100 characters) and removed duplicates, improving recall to 0.7033 in Batch 4 but leaving precision low at 0.1119. Despite mixed results, we observed that contextual embeddings and feature engineering like LAT offer value, though their integration remains suboptimal. Future work includes refining LAT rules, using larger datasets, and developing better entity matching algorithms.

</details>

<details><summary>2,048 tokens · JSON · 847 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "bert_vs_bio_bert": "BioBERT pretrained on PubMed, PMC, Wikipedia; better for biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": [
    "Build custom BERT from scratch using PubMed, PMC, Wikipedia; modify vocab to include biomedical jargon; improve performance with domain-specific language support",
    "Handle cases where answer appears as 'Flu-mazenil' or similar variants; identify correct instance matching context",
    "Explore feature engineering with LAT (Lexical Answer Type) and focus words; improve answer relevance",
    "Tune hyperparameters for better generalization and answer quality"
  ],
  "model_architecture": "Input: question and context with [CLS] and [SEP]; output: softmax layer predicts answer span indices; generates n-best answers (top answer = highest confidence)",
  "performance": {
    "error_analysis": "Model tends to return answers from start of context; 25% of train data has start_index:0; removed 70% to balance data; improved test accuracy to 26%",
    "example_answers": {
      "autonomous_recessive_complicated_spastic_paraplegia": "Autosomal-recessive complicated spastic paraplegia with a novel lysosomal trafficking regulator",
      "flumazenil": "Flumazenil",
      "liver": "liver",
      "lysosomal_trafficking_regulator": "lysosomal trafficking regulator"
    },
    "factoid": {
      "batch_3": "0.6103",
      "batch_4": "4th",
      "final_batch": "3rd",
      "mrr": "0.6103 (batch 3)",
      "strict_accuracy": "32% (batch 2)",
      "test_accuracy": "26% (11 epochs)",
      "top_place": "2nd (batch 2)"
    },
    "lat_feature": "Introduced to improve answer relevance; extracts lexical answer type (LAT) using Stanford CoreNLP; e.g., in 'Hy's law measures failure of which organ?' LAT is 'organ'; model learns to return answers with low cosine distance to LAT; slightly negative impact in some cases; e.g., returned 'alanine aminotransferase' instead of 'liver'",
    "list_type": "4th place in final batch, 3rd in factoid",
    "start_index": "Found via Python's find() function; returns lowest index of answer in context; -1 if not found; prioritizes context matching with question; requires identifying correct instance (e.g., 'Flumazenil' vs 'Flu-mazenil')",
    "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
    "task_types": {
      "factoid": {
        "evaluation": "strict/lenient accuracy and MRR",
        "final_place": "3rd",
        "top_mrr": "0.6103 (batch 3)"
      },
      "list_type": {
        "evaluation": "precision, recall, F-measure",
        "final_place": "4th"
      }
    },
    "training_data": {
      "batch_size_tuning": "initially 400, tuned to 32; improved answer conciseness and relevance",
      "epochs": "optimal at 12; accuracy: 57.7% train, 23.3% test; 11 epochs: 57.7% train, 22% test; 9 epochs: 48% train, 15% test",
      "final_train_size": "411 (after removing 70% of start_index:0 cases)",
      "learning_rate": "3e-5 (BioBERT baseline), 3e-3 (SQuAD)",
      "source": "Aggregated from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)",
      "squad_training": "trained on SQuAD v2.0 with 3e-3 LR and 3 epochs; test accuracy 44%; trained only on SQuAD: 47% accuracy; performance drop when combined with BioASQ due to inaccurate start_index in BioASQ data"
    }
  }
}
~~~~

</details>

### Update 4 of 5

<details><summary>Source passage 4</summary>

> used in Batch 5 experiments
> System description for ‘UNCC_QA1’: The system was finetuned on the SQuAD 2.0. For data preprocessing Context / paragraph was generated from relevant snippets provided in the test data.
> System description for ‘QA1’ : ‘LAT’ feature was added and finetuned with SQuAD 2.0. For data preprocessing Context / paragraph was generated from relevant snippets provided in the test data.
> System description for ‘UNCC_QA3’ : Fine tuning process is same as it is done for the system ‘UNCC_QA1’ in test batch-5. Difference is during data preprocessing, Context/paragraph is generated from the relevant documents for which URLS are included in the test data.
> Summary of our results ::: List Questions
> For List-type questions, although post processing helped in the later batches, we never managed to obtain competitive precision, although our recall was good.
> Summary of our results ::: Yes/No questions
> The only thing worth remembering from our performance is that using entailment can have a measurable impact (at least with respect to a weak baseline). The results (weak) are in Table 3.
> Discussion, Future Experiments, and Conclusions ::: Summary:
> In contrast to 2018, when we submitted BIBREF2 to BioASQ a system based on extractive summarization (and scored very high in the ideal answer category), this year we mainly targeted factoid question answering task and focused on experimenting with BioBERT. After these experiments we see the promise of BioBERT in QA tasks, but we also see its limitations. The latter we tried to address with mixed results using feature engineering. Overall these experiments allowed us to secure a best and a second best score in different test batches. Along with Factoid-type question, we also tried ‘Yes/No’ and ‘List’-type questions, and did reasonably well with our very simple approach.
> For Yes/No the moral worth remembering is that reasoning has a potential to influence results, as evidenced by our adding the AllenNLP entailment BIBREF13 system increased its performance.
> All our data and software is available at Github, in the previously referenced URL (end of Section 2).
> Discussion, Future Experiments, and Conclusions ::: Future experiments
> In the current model, we have a shallow neural network with a softmax layer for predicting answer span. Shallow networks however are not good at generalizations. In our future experiments we would like to create dense question answering neural network with a softmax layer for predicting answer span. The main idea is to get contextual word embedding for the words present in the question and paragraph (Context) and feed the contextual word embeddings retrieved from the last layer of BioBERT to the dense question answering network. The mentioned dense layered question answering neural network need to be tuned for finding right hyper parameters. An example of such architecture is shown in Fig.FIGREF30.
> In one more experiment, we would like to add a better version of ‘LAT’ contextual word embedding as a feature, along with the actual contextual word embeddings for question text, and Context and feed them as input to the dense question answering neural network. By this experiment, we would like to find if ‘LAT’ feature is improving overall answer prediction accuracy. Adding ‘LAT’ feature this way instead of feeding this word piece embedding directly to the BioBERT (as we did in our above experiments) would not downgrade the quality of contextual word embeddings generated form ‘BioBERT'. Quality contextual word embeddings would lead to efficient transfer learning and chances are that it would improve the model's answer prediction accuracy.
> We also see potential for incorporating domain specific inference into the task e.g. using the MedNLI dataset BIBREF14. For all types of experiments it might be worth exploring clinical BERT embeddings BIBREF15, explicitly incorporating domain knowledge (e.g. BIBREF16) and possibly deeper discourse representations (e.g. BIBREF17).
> APPENDIX
> In this appendix we provide additional details about the implementations.
> APPENDIX ::: Systems and their descriptions:
> We used several variants of our systems when experimenting with the BioASQ problems. In retrospect, it would be much easier to understand the changes if we adopted some mnemonic conventions in naming the systems. So, we apologize for the names that do not reflect the modifications, and necessitate this list.
> APPENDIX ::: Systems and their descriptions: ::: Factoid Type Question Answering:
> We preprocessed the test data to convert test data to BioBERT format, We generated Context/paragraph by either aggregating relevant snippets provided or by aggregating documents for which URLS are provided in the BioASQ test data.
> APPENDIX ::: Systems and their descriptions: ::: System description for QA1:
> We generated Context/paragraph by aggregating relevant snippets available in the test data and mapped it against the question text and question id. We ignored the content present in the documents (document URLS were provided in the original test data). The model is finetuned with BioASQ data.
> data preprocessing is done in the same way as it is done for test batch-1. Model fine tuned on BioASQ data.
> ‘LAT’/ Focus word feature added and fine tuned with SQuAD 2.0 [reference]. For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> APPENDIX ::: Systems and their descriptions: ::: System description for UNCC_QA_1:
> System is finetuned on the SQuAD 2.0 [reference]. For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> ‘LAT’/ Focus word feature added and fine tuned with SQuAD 2.0 [reference]. For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> The System is finetuned on the SQuAD 2.0. For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> APPENDIX ::: Systems and their descriptions: ::: System description for UNCC_QA3:
> System is finetuned on the SQuAD 2.0 [reference] and BioASQ dataset[].For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> Fine tuning process is same as it is done for the system ‘UNCC_QA_1’ in test batch-5. Difference is during data preprocessing, Context/paragraph is generated form from the relevant documents for which URLS are included in the test data.
> APPENDIX ::: Systems and their descriptions: ::: System description for UNCC_QA2:
> Fine tuning process is same as for ‘UNCC_QA_1 ’. Difference is Context/paragraph is generated form from the relevant documents for which URLS are included in the test data. System ‘UNCC_QA_1’ got the highest ‘MRR’ score in the 3rd test batch set.
> APPENDIX ::: Systems and their descriptions: ::: System description for FACTOIDS:
> The System is finetuned on the SQuAD 2.0. For data preprocessing Context / paragraph is generated from relevant snippets provided in the test data.
> APPENDIX ::: Systems and their descriptions: ::: List Type Questions:
> We attempted List type questions starting from test batch ‘2’. Used similar approach that's been followed for Factoid Question answering task. For all the test batch sets, in the data pre processing phase Context/ paragraph is generated either by aggregating relevant snippets or by aggregating documents(URLS) provided in the BioASQ test data.
> For test batch-2, model (System: QA1) is finetuned on BioASQ data and submitted top ‘20’ answers predicted by the model as the list of answers. system ‘QA1’ achieved low F-Measure score:‘0.0786’ in the second test batch. In the further test batches for List type questions, we finetuned the model on Squad data set [reference], implemented post processing techniques (refer section 5.2) and achieved a better F-measure score: ‘0.2862’ in the final test batch set.
> In test batch-3 (Systems : ‘QA1’/’’UNCC_QA_1’/’UNCC_QA3’/’UNCC_QA2’) top 20 answers returned by the model is sent for post processing and in test batch 4 and 5 only top 5 answers are sent for post processing. System UNCC_QA2(in batch 3) for List type question answering, Context is generated from documents for which URLS are provided in the BioASQ test data. for the rest of the systems (in test batch-3) for List Type question answering task snippets present in the BioaSQ test data are used to generate context.
> In test batch-4 (System : ‘FACTOIDS’/’UNCC_QA_1’/’UNCC_QA3’’) top 5 answers returned by the model is sent for post processing. In case of system ‘FACTOIDS’ snippets in the test data were used to generate context. for systems ’UNCC_QA_1’ and ’UNCC_QA3’ context is generated from the documents for which URLS are provided in the BioASQ test data.
> In test batch-5 ( Systems: ‘QA1’/’UNCC_QA_1’/’UNCC_QA3’/’UNCC_QA2’ ) our approach is the same as that of test batch-4 where top 5 answers returned by the model is sent for post processing. for all the systems (in test batch-5) context is generated from the snippets provided in the BioASQ test data.
> APPENDIX ::: Systems and their descriptions: ::: Yes/No Type Questions:
> For the first 3 test batches, We have submitted answer ‘Yes’ to all

</details>

<details><summary>512 tokens · Paragraphs · 456 stored · 2 attempt(s) · accepted</summary>

> Our system uses fine-tuned BioBERT (12 layers, 768-dim) pretrained on Wikipedia, PMC, PubMed, achieving MRR of 0.6103—best prior was 0.4325. Ranked 3rd in factoid, 4th in list-type. Overfitting at 50 epochs (99.3% train, 4% test); reduced to 12 epochs, test accuracy 23.3%. Removed 70% of zero-start cases (originally 25%), accuracy rose to 26%. Batch size reduced from 400 to 32, improved conciseness. SQuAD training boosted accuracy to 44–47%. Combining SQuAD and BioASQ degraded performance due to inaccurate start indices.
>
> LAT feature uses POS and dependency parsing: for ‘Which’, ‘What’, ‘When’, LAT is a noun after question word; else scans next 3–5 words for noun+subject. For ‘How’, uses adjective if present; else uses ‘How’. For ‘Who’, ‘Why’, LAT is the question word. Accuracy: 75%. Errors include wrong enzymes or misidentifying cell types (e.g., neuron vs. adipocyte). Simple rules limit robustness.
>
> Training on BioASQ caused overfitting: Batch 1 MRR 18%, Batch 2 40%. Batch 3 (BioASQ + SQuAD) underperformed by ~2% vs. UNCC_QA1. Using URLs for context reduced performance by 6% (Batch 5), 9% vs. top performer.
>
> Yes/No: entailment strategy improved macro F1 by ~13%. List-type: post-processing removed long tokens (&gt;100 chars) and duplicates; recall 0.7033, precision low.
>
> Future work: build dense neural network with contextual embeddings from BioBERT’s final layer, feed to softmax span predictor. Add refined LAT feature as input, preserving BioBERT quality. Explore MedNLI, clinical BERT, domain knowledge, and discourse representations. All data and code available on GitHub.

</details>

<details><summary>512 tokens · JSON · 412 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert": "Bidirectional Encoder Representations from Transformers; learns context-aware word embeddings; fine-tuned with softmax layer for answer span prediction.",
  "bio_bert": "BERT trained on biomedical texts (PubMed, PMC, Wikipedia); word-piece vocab lacks biomedical jargon.",
  "bioasq": "Biomedical QA competition with retrieval and answer generation phases.",
  "evaluation": "Factoid: strict/lenient accuracy, MRR; List: precision, recall, F-measure; Yes/No: accuracy via entailment.",
  "experiments": "Optimal epochs: 12; batch size reduced to 32; SQuAD training improves accuracy; combined training failed due to inaccurate start_index; LAT feature added in QA1 and UNCC_QA1 systems; fine-tuned on SQuAD 2.0; context generated from test snippets or documents (with URLs); post-processing used for list questions in later batches.",
  "future_work": "Build dense neural network with softmax layer using contextual embeddings from BioBERT and question/paragraph; add improved LAT feature as input; explore domain-specific inference (e.g., MedNLI, clinical BERT); incorporate domain knowledge and deeper discourse representations; improve start_index detection and context generation.",
  "limitation": "Vocab lacks biomedical jargon; inaccurate start_index; model returns early context answers; LAT feature had mixed results; list-type questions never achieved competitive precision despite good recall.",
  "performance": "2nd place in BioASQ test batch-2 (strict accuracy 32%); test accuracy 26% at 12 epochs; SQuAD training boosts accuracy to 44–47%; list F-measure improved from 0.0786 to 0.2862 with post-processing; yes/no questions show improvement with entailment (weak baseline).",
  "system": "BioBERT-based model fine-tuned for biomedical QA; uses contextual embeddings; trained on BioASQ and SQuAD; incorporates LAT feature.",
  "task": "Factoid, list, and yes/no questions; exact answers required."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 972 stored · 1 attempt(s) · accepted</summary>

> Our system competed in the seventh year of BioASQ, focusing on factoid and list-type question answering. We used a fine-tuned BioBERT model, pretrained on Wikipedia, PubMed, and PMC, which outperformed standard BERT due to its domain-specific medical knowledge. In Phase B, systems generate both exact and ideal answers, with our model achieving top-tier results in factoid tasks, especially in the third test batch with the highest Mean Reciprocal Rank (MRR). In the final batch, it placed third in factoid questions and fourth in list-type questions, achieving the highest recall in list-type questions during the fourth batch.
>
> Evaluation metrics differ: factoid answers are scored by strict accuracy, lenient accuracy (top 5), and MRR; list answers are assessed via precision, recall, and F-measure. The model architecture follows BERT’s format, with [SEP] and [CLS] tokens separating question and context. A softmax layer predicts the start index of the answer span. We fine-tuned on aggregated data from BioASQ versions 1–5, cleaning to retain only valid question-answer pairs—resulting in 530 samples split 94:6 into training (495) and testing (35). The start index was extracted using Python’s `find()` function, but manual correction was needed for cases like "Flumazenil" where variants exist. No automated tools exist for such cases, and future work will improve detection.
>
> Training revealed overfitting: at 50 epochs, training accuracy reached 99.3% but test accuracy dropped to 4%. Reducing epochs to 12 improved test accuracy to 22%, with 11 epochs yielding 26% accuracy after removing 70% of cases where start_index was 0. Batch size was reduced from 400 to 32, improving answer conciseness and alignment with expected responses. Training on SQuAD alone boosted test accuracy to 47%, while combining SQuAD and BioASQ reduced performance due to inaccurate start_index annotations in BioASQ data.
>
> We experimented with the Lexical Answer Type (LAT) feature, derived using POS and dependency parsing. For "Which," "What," "When" questions, LAT is typically a noun immediately following the question word. If not, a window of 3–5 words is scanned for a noun and subject. For "How," the LAT is an adjective or the word "How" itself. For "Who" and "Why," the LAT is the question word. These rules are simple and yield 75% accuracy, but 25% of cases are misclassified. Errors include selecting wrong enzymes or cells (e.g., "neuron" instead of "adipocytes"). Despite slightly negative performance, LAT improved error types and showed potential with better data or tuning.
>
> For Yes/No questions, we initially returned "YES" as a baseline. In Batch 4, using entailment—where candidate sentences are checked for contradiction—improved performance by 13% in macro F1. We used AllenNLP to detect entailment. For list-type questions, post-processing was applied: top predictions were tokenized using separators like "and," "also," and "as well as," with tokens over 100 characters removed. Duplicates were eliminated. This improved recall to 0.7033 in Batch 4 but left precision low at 0.1119. The use of long snippets reduced precision, as BioASQ disallows answers over 100 characters.
>
> In Batch 5, we tested multiple system variants. UNCC_QA1 and QA1 used SQuAD 2.0 for fine-tuning, with context generated from test snippets. UNCC_QA3 and UNCC_QA2 used SQuAD 2.0 and BioASQ data, with context derived from full documents when URLs were available. For list-type questions, post-processing improved recall but never achieved competitive precision. In Batch 2, QA1 achieved only 0.0786 F-measure; by Batch 5, with post-processing and SQuAD training, F-measure rose to 0.2862.
>
> We observed that reasoning—such as entailment—can significantly improve performance, even with weak baselines. Our results show BioBERT’s promise in factoid QA, though limitations remain in list and yes/no tasks. Future work will focus on deeper architectures with dense neural networks using contextual embeddings from BioBERT, incorporating LAT features as contextual inputs, and exploring domain-specific inference via MedNLI or clinical BERT embeddings. All data and code are available on GitHub.

</details>

<details><summary>1,024 tokens · JSON · 946 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "answer_generation": "n-best predictions; top answer selected; start_index via context matching; entailment improved Yes/No F1 by ~13%; post-processed list answers (remove >100 chars, duplicates)",
  "bioasq": "7th-year competition; 2nd in test batch-2 (32% strict accuracy); overfitting in BioASQ training (MRR: 18% Batch 1, 40% Batch 2); Batch 3: ~2% MRR lower than UNCC_QA1; Batch 5: ~6% MRR drop vs best, ~9% vs top",
  "data_preprocessing": "context from snippets or documents (with URLs); used in all batches; List: top 20 early, top 5 later; Factoid: snippets or documents with URLs; Yes/No: always 'Yes' baseline",
  "fine_tuning": "SQuAD only: 47% accuracy; SQuAD + BioASQ: inaccurate start_index; Batch 3: ~2% MRR lower than UNCC_QA1; hyperparams: batch_size [400,32], epochs [50,25,15,12,11,9], LR 3e-05",
  "future_work": "improve start_index; refine LAT rules; use ensemble models; better entity matching; build domain-specific BERT with PubMed, PMC, Wikipedia; dense neural network with softmax; add improved LAT as feature; explore MedNLI and clinical BERT; deeper discourse representations",
  "key_findings": "Yes/No: entailment improves F1 significantly; List: recall good but precision poor; Factoid: MRR competitive; overfitting in BioASQ training; context from URLs hurts performance",
  "lat_feature": "POS-based (WDT, WRB, WP); LAT = noun after question word; window size 3 (if next word noun), 5 (else); 'When', 'Who', 'Why' → question word; 'How' → adjective or 'How'; 75% accuracy; errors: wrong enzyme or cell type; better rules/data could fix",
  "model_details": {
    "bert_architecture": "BERT-Base (12L, 768D); BERT-Large (24L, larger vectors); SQuAD: 88.5/90.9 F1",
    "bert_vs_bio_bert": "shares vocab; lacks biomedical jargon; vocab changes break compatibility",
    "vocabulary_limitation": "lacks biomedical jargon; incompatible if modified"
  },
  "performance": {
    "factoid": "MRR: 0.6103; underperformed UNCC_QA1 by ~3% in Batch 4; strict accuracy: 32%; overfitting initially; optimal epochs: 12; 25% train data has start_index:0; removed 70% to balance",
    "list_type": "recall 0.7033 (Batch 4); precision low; F-measure: 0.0786 (Batch 2), 0.2862 (final batch); top 20 early, top 5 later; post-processing improved balance",
    "yes_no": "baseline: always YES; entailment improved F1 by ~13% in Batch 4; weak baseline performance; results in Table 3"
  },
  "post_processing": "applied to list answers (top 5 in Batch 4–5); removes long tokens (>100 chars) and duplicates; improved list precision and balance",
  "system": "BioBERT-based; contextual embeddings; LAT feature with POS rules; post-processing for list answers; entailment for Yes/No; context from snippets or documents (URLs included)",
  "task_types": {
    "factoid": "MRR top in 3rd batch; 2nd in test batch-2",
    "list_type": "recall good, precision low; F-measure improved from 0.0786 to 0.2862",
    "yes_no": "F1 improved by ~13% with entailment"
  },
  "training_setup": {
    "data": "530 QA pairs; 94:6 split; cleaned BioASQ v1–5; SQuAD 2.0 used for fine-tuning; preprocessing: context from snippets or documents (URLs provided)",
    "error_analysis": "25% train data has start_index:0; removed 70% to balance; overfitting in BioASQ training; context from URLs reduced performance (Batch 5: ~6% MRR drop vs best)"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 1010 stored · 1 attempt(s) · accepted</summary>

> Our system, built on a fine-tuned BioBERT model pretrained on PubMed, PMC, and Wikipedia, achieved strong performance in factoid question answering, particularly in Batch 3 with an MRR of 0.6103—outperforming prior state-of-the-art systems like Dimitriadis et al. (0.4325). In Batch 4, it achieved the highest recall for list-type questions, and in the final batch, placed 4th in list-type and 3rd in factoid-type tasks. Training used 530 cleaned question-answer pairs from BioASQ versions 1–5, split 94:6 into training and testing sets. The model predicts the start index of the answer using a `find()` function, returning -1 if not found; when multiple instances exist, the correct one is selected based on contextual match with the question. A key issue was 25% of training data having start_index:0, which was mitigated by removing 70% of these instances, leaving 411. Retraining at 12 epochs achieved optimal test accuracy of 23.3%, with batch size tuned from 400 to 32, improving answer conciseness and alignment with expected responses—e.g., correctly returning “lysosomal trafficking regulator” for a Chediak-Higashi Syndrome query.
>
> We experimented with training on both BioASQ and SQuAD, but found that BioASQ’s inaccurate start_index annotations degraded performance. Training only on SQuAD yielded 47% test accuracy, while combining datasets led to lower results. To improve answer relevance, we introduced a Lexical Answer Type (LAT) feature derived via POS and dependency parsing using Stanford CoreNLP. LAT identifies the type of entity—such as “organ” or “gene”—to guide the model. For example, in “Hy’s law measures failure of which organ?”, LAT-based systems prioritize organ-level answers over enzymes like “alanine aminotransferase.” Rules vary by question type: for “which,” “what,” and “when,” a noun immediately following the question word is typically the LAT; if not, a window of 3–5 words is scanned for a noun and subject. For “how,” the LAT is often an adjective; for “who” or “why,” the LAT is the question word itself. Despite a 75% accuracy rate in LAT identification, 25% of cases were misclassified, leading to errors such as selecting “neuron” instead of “adipocytes.” These errors suggest that while LAT improves answer type alignment, it introduces type-specific misclassifications.
>
> Training on BioASQ data showed signs of overfitting: Batch 1 achieved only 18% MRR, Batch 2 slightly better at 40%, and Batch 3 saw a 2% drop in MRR compared to UNCC_QA1, which was trained only on SQuAD. This stems from the simplistic `find()` function, which fails to identify the best contextual match. Using full document URLs in testing underperformed—by 6% in Batch 5 and 9% compared to the top performer—indicating that context from snippets is more effective. For Yes/No questions, we improved accuracy by using entailment: if any candidate sentence contradicts the question with confidence &gt;50%, the answer is “No”; otherwise, “Yes.” This boosted macro F1 by ~13% in Batch 4. For list-type questions, post-processing reduced long, overlong snippets (over 100 characters) and removed duplicates, improving recall to 0.7033 in Batch 4 but leaving precision low at 0.1119. Despite mixed results, we observed that contextual embeddings and feature engineering like LAT offer value, though their integration remains suboptimal.
>
> In Batch 5, we tested variants including UNCC_QA1 (fine-tuned on SQuAD 2.0 with snippets), QA1 (with LAT feature and snippets), and UNCC_QA3 (with snippets or full documents based on URLs). For list-type questions, post-processing improved recall but precision remained poor across all batches. For Yes/No questions, entailment showed measurable gains, even with a weak baseline. We concluded that reasoning—such as entailment—can significantly influence performance. Future work includes replacing the shallow neural network with a dense question-answering architecture that uses contextual word embeddings from BioBERT, feeding them into a dense layer for better generalization. We also plan to integrate a refined LAT feature as a contextual embedding input, preserving BioBERT’s quality while enhancing answer prediction. Additionally, we explore incorporating domain-specific knowledge via MedNLI, clinical BERT embeddings, and deeper discourse representations to improve performance in medical QA. All data and code are available on GitHub.

</details>

<details><summary>2,048 tokens · JSON · 1236 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "bert_vs_bio_bert": "BioBERT pretrained on PubMed, PMC, Wikipedia; better for biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": [
    "Build custom BERT from scratch using PubMed, PMC, Wikipedia; modify vocab to include biomedical jargon; improve performance with domain-specific language support",
    "Handle cases where answer appears as 'Flu-mazenil' or similar variants; identify correct instance matching context",
    "Explore feature engineering with LAT (Lexical Answer Type) and focus words; improve answer relevance",
    "Tune hyperparameters for better generalization and answer quality"
  ],
  "model_architecture": "Input: question and context with [CLS] and [SEP]; output: softmax layer predicts answer span indices; generates n-best answers (top answer = highest confidence)",
  "performance": {
    "data_preprocessing": "Context/paragraph generated from relevant test snippets or documents (with URLs); varies by system and batch; used in all systems for factoid, list, and yes/no questions",
    "error_analysis": "Model tends to return answers from start of context; 25% of train data has start_index:0; removed 70% to balance data; improved test accuracy to 26%",
    "example_answers": {
      "autonomous_recessive_complicated_spastic_paraplegia": "Autosomal-recessive complicated spastic paraplegia with a novel lysosomal trafficking regulator",
      "flumazenil": "Flumazenil",
      "liver": "liver",
      "lysosomal_trafficking_regulator": "lysosomal trafficking regulator"
    },
    "factoid": {
      "batch_3": "0.6103",
      "batch_4": "4th",
      "final_batch": "3rd",
      "mrr": "0.6103 (batch 3)",
      "strict_accuracy": "32% (batch 2)",
      "test_accuracy": "26% (11 epochs)",
      "top_place": "2nd (batch 2)"
    },
    "future_experiments": [
      "Develop dense neural network with softmax layer for answer span prediction; use contextual embeddings from BioBERT for question and context; tune hyperparameters for better generalization",
      "Add improved LAT contextual embeddings as feature input to dense network; test if LAT improves accuracy without degrading BioBERT embeddings",
      "Explore domain-specific inference using MedNLI dataset; incorporate clinical BERT embeddings; add domain knowledge and deeper discourse representations"
    ],
    "lat_feature": "Introduced to improve answer relevance; extracts lexical answer type (LAT) using Stanford CoreNLP; e.g., in 'Hy's law measures failure of which organ?' LAT is 'organ'; model learns to return answers with low cosine distance to LAT; slightly negative impact in some cases; e.g., returned 'alanine aminotransferase' instead of 'liver'",
    "list_type": "4th place in final batch, 3rd in factoid; F-measure improved from 0.0786 (batch 2) to 0.2862 (final batch); post-processing used in batches 3–5; context from snippets or documents with URLs",
    "post_processing": "Applied in list-type questions from batch 3 onward; used to improve F-measure; top 20 answers in batch 2, top 5 in batches 4–5",
    "start_index": "Found via Python's find() function; returns lowest index of answer in context; -1 if not found; prioritizes context matching with question; requires identifying correct instance (e.g., 'Flu-mazenil' vs 'Flu-mazenil')",
    "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
    "systems": {
      "factoids": "Fine-tuned on SQuAD 2.0; context from test snippets",
      "qa1": "Fine-tuned on SQuAD 2.0; LAT feature added; context from test snippets; batch 2: F-measure 0.0786",
      "uncc_qa1": "Fine-tuned on SQuAD 2.0; context from test snippets",
      "uncc_qa2": "Fine-tuned on SQuAD 2.0; context from documents with URLs; achieved top MRR in batch 3",
      "uncc_qa3": "Fine-tuned on SQuAD 2.0 and BioASQ; context from documents with URLs"
    },
    "task_types": {
      "factoid": {
        "evaluation": "strict/lenient accuracy and MRR",
        "final_place": "3rd",
        "top_mrr": "0.6103 (batch 3)"
      },
      "list_type": {
        "evaluation": "precision, recall, F-measure",
        "final_place": "4th"
      }
    },
    "training_data": {
      "batch_size_tuning": "initially 400, tuned to 32; improved answer conciseness and relevance",
      "epochs": "optimal at 12; accuracy: 57.7% train, 23.3% test; 11 epochs: 57.7% train, 22% test; 9 epochs: 48% train, 15% test",
      "final_train_size": "411 (after removing 70% of start_index:0 cases)",
      "learning_rate": "3e-5 (BioBERT baseline), 3e-3 (SQuAD)",
      "source": "Aggregated from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)",
      "squad_training": "trained on SQuAD v2.0 with 3e-3 LR and 3 epochs; test accuracy 44%; trained only on SQuAD: 47% accuracy; performance drop when combined with BioASQ due to inaccurate start_index in BioASQ data"
    },
    "yes_no": "Used entailment (AllenNLP BIBREF13) to improve performance; weak baseline results shown in Table 3; reasoning has measurable impact"
  }
}
~~~~

</details>

### Update 5 of 5

<details><summary>Source passage 5</summary>

> the questions. Later, we employed ‘Sentence Entailment’ techniques(refer section 6.0) for the fourth and fifth test batch sets. Our Systems with ‘Sentence Entailment’ approach (for ‘Yes’/ ‘No’ question answering): ‘UNCC_QA_1’(test batch-4), UNCC_QA3(test batch-5).
> APPENDIX ::: Additional details for Yes/No Type Questions
> We used Textual Entailment in Batch 4 and 5 for ‘Yes’/‘No’ question type. The algorithm was very simple: Given a question we iterate through the candidate sentences, and look for any candidate sentences contradicting the question. If we find one 'No' is returned as answer, else 'Yes' is returned. (The confidence for contradiction was set at 50%) We used AllenNLP BIBREF13 entailment library to find entailment of the candidate sentences with question.
> Flow Chart for Yes/No Question answer processing is shown in Fig.FIGREF51
> APPENDIX ::: Assumptions, rules and logic flow for deriving Lexical Answer Types from questions
> There are different question types, and we distinguished them based on the question words: ‘Which’, ‘What’, ‘When’, ‘How’ etc. Each type of question is being handled differently and there are commonalities among the rules written for different question types. How are question words identified? question words have parts of speech(POS): 'WDT', 'WRB', 'WP'.
> Assumptions:
> 1) Lexical answer type (‘LAT’) or focus word is of type Noun and follows the question word.
> 2) The LAT word is a Subject. (This clearly not always true, but we used a very simple method). Note: ‘StanfordNLP’ dependency parsing tag for identifying subject is 'nsubj' or 'nsubjpass'.
> 3) When a question has multiple words that are of type Subject (and Noun), a word that is in proximity to the question word is considered as ‘LAT’.
> 4) For questions with question words: ‘When’, ‘Who’, ‘Why’, the ’LAT’ is a question word itself that is, ‘When’, ‘Who’, ‘Why’ respectively.
> Rules and logic flow to traverse a question: The three cases below describe the logic flow of finding LATs. The figures show the grammatical structures used for this purpose.
> APPENDIX ::: Assumptions, rules and logic flow for deriving Lexical Answer Types from questions ::: Case-1:
> Question with question word ‘How’.
> For questions with question word 'How', the adjective that follows the question word is considered as ‘LAT’ (need not follow immediately). If an adjective is absent, word 'How' is considered as ‘LAT’. When there are multiple words that are adjectives, a word in close proximity to the question word and follows it is returned as ‘LAT’. Note: The part of speech tag to identify adjectives is 'JJ'. For Other possible question words like ‘whose’. ‘LAT’/Focus word is question words itself.
> Example Question: How many selenoproteins are encoded in the human genome?
> APPENDIX ::: Assumptions, rules and logic flow for deriving Lexical Answer Types from questions ::: Case-2:
> Questions with question words ‘Which’ , ‘What’ and all other possible question words; a 'Noun' immediately following the question word.
> Example Question: Which enzyme is targeted by Evolocumab?
> Here, Focus word/LAT is ‘enzyme’ which is both Noun and Subject and immediately follows the question word.
> When the word immediately following the question word is a noun, the window size is set to ‘3’. This size ‘3’ means that we iterate through the next ‘3’ words (if present) to check if any of the word is both 'Noun' and 'Subject', If so, the word is considered as ‘LAT’/Focus Word. Else the word that is present very next to the question word is considered as ‘LAT’.
> APPENDIX ::: Assumptions, rules and logic flow for deriving Lexical Answer Types from questions ::: Case-3:
> Questions with question words ‘Which’ , ‘What’ and all other possible question words; word immediately following the question word is not a 'Noun'.
> Example Question: What is the function of the protein Magt1?
> Here, Focus word/LAT is ‘function ’ which is both Noun and Subject and does not immediately follow the question word.
> When the very next word following the question word is not a Noun, window size is set to ‘5’. Window size ‘5’ corresponds that we iterate through the next ‘5’ words (if present) and search for the word that is both Noun and Subject. If present, the word is considered as ‘LAT’. Else, the 'Noun' close proximity to the question word and follows it is returned as ‘LAT’.
> Ad we mentioned earlier, the accuracy for ‘LAT’ derivation is 75 percent. But clearly the simple logic described above can be improved, as shown in BIBREF9, BIBREF10. Whether this in turn produces improvements in this particular task is an open question.
> APPENDIX ::: Proposing Future Experiments
> In the current model, we have a shallow neural network with a softmax layer for predicting answer span. Shallow networks however are not good at generalizations. In our future experiments we would like to create dense question answering neural network with a softmax layer for predicting answer span. The main idea is to get contextual word embedding for the words present in the question and paragraph (Context) and feed the contextual word embeddings retrieved from the last layer of BioBERT to the dense question answering network. The mentioned dense layered question answering Neural network need to be tuned for finding right hyper parameters. An example of such architecture is shown in Fig.FIGREF30.
> In another experiment we would like to only feed contextual word embeddings for Focus word/ ‘LAT’, paragraph/ Context as input to the question answering neural network. In this experiment we would neglect all embeddings for the question text except that of Focus word/ ‘LAT’. Our assumption and idea for considering focus word and neglecting remaining words in the question is that during training phase it would make more precise for the model to identify the focus of the question and map answers against the question’s focus. To validate our assumption, we would like to take sample question answering data and find the cosine distance between contextual embedding of Focus word and that of the actual answer and verify if the cosine distance is comparatively low in most of the cases.
> In one more experiment, we would like to add a better version of ‘LAT’ contextual word embedding as a feature, along with the actual contextual word embeddings for question text, and Context and feed them as input to the dense question answering neural network. By this experiment, we would like to find if ‘LAT’ feature is improving overall answer prediction accuracy. Adding ‘LAT’ feature this way instead of feeding Focus word’s word piece embedding directly (as we did in our above experiments) to the BioBERT would not downgrade the quality of contextual word embeddings generated form ‘BioBERT'. Quality contextual word embeddings would lead to efficient transfer learning and chances are that it would improve the model's answer prediction accuracy.

</details>

<details><summary>512 tokens · Paragraphs · 408 stored · 2 attempt(s) · accepted</summary>

> Our system uses fine-tuned BioBERT (12 layers, 768-dim) pretrained on Wikipedia, PMC, PubMed, achieving MRR 0.6103—best prior was 0.4325. Ranked 3rd in factoid, 4th in list-type. Overfitting at 50 epochs (99.3% train, 4% test); reduced to 12 epochs, test accuracy 23.3%. Removed 70% of zero-start cases (originally 25%), accuracy rose to 26%. Batch size reduced from 400 to 32, improved conciseness. SQuAD training boosted accuracy to 44–47%. Combining SQuAD and BioASQ degraded performance due to inaccurate start indices.
>
> LAT feature uses POS and dependency parsing: for ‘Which’, ‘What’, ‘When’, ‘Who’, ‘Why’, LAT is the question word; for ‘How’, uses adjective (JJ) if present, else ‘How’. If next word is noun, scan next 3 words; if not, scan next 5 words for noun+subject (nsubj/nsubjpass). Accuracy: 75%. Errors include wrong enzymes or misidentifying cell types (e.g., neuron vs. adipocyte). Simple rules limit robustness.
>
> Yes/No: entailment strategy improves macro F1 by ~13%. Algorithm checks candidate sentences for contradiction; if found, returns "No," else "Yes," with 50% confidence. Applied in test batches 4 and 5 via UNCC_QA1 and UNCC_QA3.
>
> Future work: build dense neural network using BioBERT’s final layer embeddings, fed to softmax span predictor. Test feeding only LAT’s embeddings, excluding other question words. Add refined LAT embeddings as feature to improve accuracy. Validate cosine distance between LAT and answer embeddings. All data and code available on GitHub.

</details>

<details><summary>512 tokens · JSON · 451 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "bert": "Bidirectional Encoder Representations from Transformers; learns context-aware word embeddings; fine-tuned with softmax layer for answer span prediction.",
  "bio_bert": "BERT trained on biomedical texts (PubMed, PMC, Wikipedia); word-piece vocab lacks biomedical jargon.",
  "bioasq": "Biomedical QA competition with retrieval and answer generation phases.",
  "evaluation": "Factoid: strict/lenient accuracy, MRR; List: precision, recall, F-measure; Yes/No: accuracy via entailment.",
  "experiments": "Optimal epochs: 12; batch size 32; SQuAD training boosts accuracy to 44–47%; LAT feature added in QA1 and UNCC_QA1; post-processing for list questions; Sentence Entailment used in batch-4 and 5; contradiction threshold 50%; LAT derivation accuracy 75%; rules based on POS (WDT, WRB, WP); for 'How', adjective (JJ) is LAT if present, else 'How'; for 'Which', 'What', window size 3 or 5; focus word is noun or question word (When/Who/Why); subject identified via nsubj/nsubjpass; closest subject to question word selected.",
  "future_work": "Build dense neural network with contextual embeddings from BioBERT and question/paragraph; improve LAT feature; test focus word-only embeddings; add LAT embeddings as feature; validate via cosine distance between LAT and answer embeddings; explore MedNLI, clinical BERT; improve start_index and context generation.",
  "limitation": "Vocab lacks biomedical jargon; inaccurate start_index; model returns early context answers; LAT feature mixed results; list questions poor precision despite good recall.",
  "performance": "2nd in BioASQ batch-2 (32% strict accuracy); 26% test accuracy at 12 epochs; list F-measure 0.2862 with post-processing; yes/no improved with entailment; LAT accuracy 75%",
  "system": "BioBERT-based model fine-tuned for biomedical QA; uses contextual embeddings; trained on BioASQ and SQuAD; incorporates LAT feature.",
  "task": "Factoid, list, and yes/no questions; exact answers required."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 983 stored · 1 attempt(s) · accepted</summary>

> Our system participated in the seventh year of BioASQ, focusing on factoid and list-type question answering using a fine-tuned BioBERT model pretrained on Wikipedia, PubMed, and PMC. This domain-specific model outperformed standard BERT due to its medical knowledge integration. In Phase B, systems generate both exact and ideal answers, with our model achieving top-tier results in factoid tasks, especially in the third test batch, where it achieved the highest Mean Reciprocal Rank (MRR). In the final batch, it placed third in factoid questions and fourth in list-type questions, securing the highest recall in list-type questions during the fourth batch.
>
> Evaluation metrics vary: factoid answers are scored by strict accuracy, lenient accuracy (top 5), and MRR; list answers are assessed via precision, recall, and F-measure. The model uses BERT’s architecture with [SEP] and [CLS] tokens to separate question and context, and a softmax layer predicts the start index of the answer span. We fine-tuned on aggregated data from BioASQ versions 1–5, cleaning to retain only valid question-answer pairs—resulting in 530 samples split 94:6 into training (495) and testing (35). Start indices were extracted using Python’s `find()` function, with manual correction required for cases like "Flumazenil" where variants exist. No automated tools currently handle such cases, and future work will improve detection.
>
> Training revealed overfitting: at 50 epochs, training accuracy reached 99.3% but test accuracy dropped to 4%. Reducing epochs to 12 improved test accuracy to 22%, and further to 26% at 11 epochs after removing 70% of cases where start_index was 0. Batch size was reduced from 400 to 32, improving answer conciseness and alignment with expected responses. Training on SQuAD alone boosted test accuracy to 47%, while combining SQuAD and BioASQ reduced performance due to inaccurate start_index annotations in BioASQ data.
>
> We implemented Lexical Answer Type (LAT) features derived via POS and dependency parsing. For "Which," "What," "When" questions, LAT is typically a noun immediately following the question word. If not, a window of 3–5 words is scanned for a noun and subject. For "How," the LAT is an adjective or the word "How" itself. For "Who" and "Why," the LAT is the question word. These rules yield 75% accuracy but misclassify 25% of cases—errors include selecting wrong enzymes or cells (e.g., "neuron" instead of "adipocytes"). Despite limited performance gains, LAT improved error types and shows potential with better data or tuning.
>
> For Yes/No questions, we initially returned "YES" as a baseline. In Batch 4 and 5, we applied sentence entailment: candidate sentences are checked for contradiction. If any contradicts the question, "No" is returned; otherwise, "Yes." Confidence for contradiction was set at 50%. We used AllenNLP’s entailment library to detect contradictions. This approach improved macro F1 by 13%. A flowchart (Fig.FIGREF51) illustrates the processing logic.
>
> For list-type questions, post-processing was applied: top predictions were tokenized using "and," "also," "as well as," and tokens over 100 characters were removed. Duplicates were eliminated. This improved recall to 0.7033 in Batch 4 but left precision low at 0.1119. Long snippets reduced precision, as BioASQ disallows answers over 100 characters.
>
> In Batch 5, we tested variants: UNCC_QA1 and QA1 used SQuAD 2.0 with test snippets; UNCC_QA3 and QA2 used SQuAD 2.0 and BioASQ data, with full documents when URLs were available. Post-processing improved recall but never achieved competitive precision. In Batch 2, QA1 achieved only 0.0786 F-measure; by Batch 5, with post-processing and SQuAD training, F-measure rose to 0.2862.
>
> We observed that reasoning—such as entailment—can significantly improve performance, even with weak baselines. BioBERT shows strong promise in factoid QA, though list and yes/no tasks remain challenging. Future work will explore deeper architectures with dense neural networks using contextual embeddings from BioBERT, incorporating LAT features as contextual inputs, and leveraging domain-specific inference via MedNLI or clinical BERT. All data and code are available on GitHub.

</details>

<details><summary>1,024 tokens · JSON · 946 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "answer_generation": "n-best predictions; top answer selected; start_index via context matching; entailment improved Yes/No F1 by ~13%; post-processed list answers (remove >100 chars, duplicates)",
  "bioasq": "7th-year competition; 2nd in test batch-2 (32% strict accuracy); overfitting in BioASQ training (MRR: 18% Batch 1, 40% Batch 2); Batch 3: ~2% MRR lower than UNCC_QA1; Batch 5: ~6% MRR drop vs best, ~9% vs top",
  "data_preprocessing": "context from snippets or documents (with URLs); used in all batches; List: top 20 early, top 5 later; Factoid: snippets or documents with URLs; Yes/No: always 'Yes' baseline",
  "fine_tuning": "SQuAD only: 47% accuracy; SQuAD + BioASQ: inaccurate start_index; Batch 3: ~2% MRR lower than UNCC_QA1; hyperparams: batch_size [400,32], epochs [50,25,15,12,11,9], LR 3e-05",
  "future_work": "improve start_index; refine LAT rules; use ensemble models; better entity matching; build domain-specific BERT with PubMed, PMC, Wikipedia; dense neural network with softmax; add improved LAT as feature; explore MedNLI and clinical BERT; deeper discourse representations",
  "key_findings": "Yes/No: entailment improves F1 significantly; List: recall good but precision poor; Factoid: MRR competitive; overfitting in BioASQ training; context from URLs hurts performance",
  "lat_feature": "POS-based (WDT, WRB, WP); LAT = noun after question word; window size 3 (if next word noun), 5 (else); 'When', 'Who', 'Why' → question word; 'How' → adjective or 'How'; 75% accuracy; errors: wrong enzyme or cell type; better rules/data could fix",
  "model_details": {
    "bert_architecture": "BERT-Base (12L, 768D); BERT-Large (24L, larger vectors); SQuAD: 88.5/90.9 F1",
    "bert_vs_bio_bert": "shares vocab; lacks biomedical jargon; vocab changes break compatibility",
    "vocabulary_limitation": "lacks biomedical jargon; incompatible if modified"
  },
  "performance": {
    "factoid": "MRR: 0.6103; underperformed UNCC_QA1 by ~3% in Batch 4; strict accuracy: 32%; overfitting initially; optimal epochs: 12; 25% train data has start_index:0; removed 70% to balance",
    "list_type": "recall 0.7033 (Batch 4); precision low; F-measure: 0.0786 (Batch 2), 0.2862 (final batch); top 20 early, top 5 later; post-processing improved balance",
    "yes_no": "baseline: always YES; entailment improved F1 by ~13% in Batch 4; weak baseline performance; results in Table 3"
  },
  "post_processing": "applied to list answers (top 5 in Batch 4–5); removes long tokens (>100 chars) and duplicates; improved list precision and balance",
  "system": "BioBERT-based; contextual embeddings; LAT feature with POS rules; post-processing for list answers; entailment for Yes/No; context from snippets or documents (URLs included)",
  "task_types": {
    "factoid": "MRR top in 3rd batch; 2nd in test batch-2",
    "list_type": "recall good, precision low; F-measure improved from 0.0786 to 0.2862",
    "yes_no": "F1 improved by ~13% with entailment"
  },
  "training_setup": {
    "data": "530 QA pairs; 94:6 split; cleaned BioASQ v1–5; SQuAD 2.0 used for fine-tuning; preprocessing: context from snippets or documents (URLs provided)",
    "error_analysis": "25% train data has start_index:0; removed 70% to balance; overfitting in BioASQ training; context from URLs reduced performance (Batch 5: ~6% MRR drop vs best)"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 1108 stored · 1 attempt(s) · accepted</summary>

> Our system, built on a fine-tuned BioBERT model pretrained on PubMed, PMC, and Wikipedia, achieved strong performance in factoid and list-type question answering. In Batch 3, it reached an MRR of 0.6103—outperforming prior state-of-the-art systems like Dimitriadis et al. (0.4325). It achieved the highest recall for list-type questions in Batch 4 and placed 4th in list-type and 3rd in factoid-type tasks in the final batch. Training used 530 cleaned question-answer pairs from BioASQ versions 1–5, split 94:6 into training and testing sets. The model predicts answer start indices using a `find()` function, returning -1 if not found; when multiple instances exist, the correct one is selected based on contextual match with the question. A key issue was 25% of training data having start_index:0, which was mitigated by removing 70% of these instances, leaving 411. Retraining at 12 epochs achieved optimal test accuracy of 23.3%, with batch size tuned from 400 to 32, improving answer conciseness and alignment with expected responses—e.g., correctly returning “lysosomal trafficking regulator” for a Chediak-Higashi Syndrome query.
>
> We experimented with training on both BioASQ and SQuAD, but found that BioASQ’s inaccurate start_index annotations degraded performance. Training only on SQuAD yielded 47% test accuracy, while combining datasets led to lower results. To improve answer relevance, we introduced a Lexical Answer Type (LAT) feature derived via POS and dependency parsing using Stanford CoreNLP. LAT identifies the type of entity—such as “organ” or “gene”—to guide the model. For “which,” “what,” and “when,” a noun immediately following the question word is typically the LAT; if not, a window of 3–5 words is scanned for a noun and subject. For “how,” the LAT is often an adjective; for “who” or “why,” the LAT is the question word itself. Despite a 75% accuracy rate in LAT identification, 25% of cases were misclassified, leading to errors such as selecting “neuron” instead of “adipocytes.” These errors suggest that while LAT improves answer type alignment, it introduces type-specific misclassifications.
>
> Training on BioASQ data showed signs of overfitting: Batch 1 achieved only 18% MRR, Batch 2 slightly better at 40%, and Batch 3 saw a 2% drop in MRR compared to UNCC_QA1, which was trained only on SQuAD. This stems from the simplistic `find()` function, which fails to identify the best contextual match. Using full document URLs in testing underperformed—by 6% in Batch 5 and 9% compared to the top performer—indicating that context from snippets is more effective. For Yes/No questions, we improved accuracy using entailment: if any candidate sentence contradicts the question with confidence &gt;50%, the answer is “No”; otherwise, “Yes.” This boosted macro F1 by ~13% in Batch 4. For list-type questions, post-processing reduced long, overlong snippets (over 100 characters) and removed duplicates, improving recall to 0.7033 in Batch 4 but leaving precision low at 0.1119.
>
> In Batch 5, we tested variants including UNCC_QA1, QA1 (with LAT and snippets), and UNCC_QA3 (with snippets or full documents). For list-type questions, post-processing improved recall but precision remained poor. For Yes/No questions, entailment showed measurable gains, even with a weak baseline. We used a simple entailment algorithm: for each candidate sentence, we checked for contradiction with the question; if any contradiction was found with confidence &gt;50%, the answer was “No,” otherwise “Yes.” This was implemented using the AllenNLP BIBREF13 entailment library. The logic flow for LAT derivation is based on question type: for “how,” the LAT is an adjective following the question word (or “how” itself if no adjective); for “which,” “what,” “when,” if the next word is a noun and subject, it is the LAT; if not, a window of 3 or 5 words is scanned for a noun and subject. For “who” or “why,” the LAT is the question word itself. The rules assume that the LAT is a noun and subject, and when multiple subjects exist, the one closest to the question word is selected. Despite 75% accuracy, misclassifications remain, suggesting room for improvement in parsing logic.
>
> Future work includes replacing the shallow neural network with a dense question-answering architecture that uses contextual word embeddings from BioBERT, feeding them into a dense layer for better generalization. We also plan to integrate a refined LAT feature as a contextual embedding input, preserving BioBERT’s quality while enhancing answer prediction. Additionally, we explore incorporating domain-specific knowledge via MedNLI, clinical BERT embeddings, and deeper discourse representations to improve performance in medical QA. All data and code are available on GitHub.

</details>

<details><summary>2,048 tokens · JSON · 1236 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "bert_vs_bio_bert": "BioBERT pretrained on PubMed, PMC, Wikipedia; better for biomedical text; shares same word-piece vocab as BERT, lacking biomedical jargon",
  "bioasq": "7th-year biomedical QA competition with two phases: Phase A (retrieval) and Phase B (exact/ideal answer generation).",
  "future_work": [
    "Build custom BERT from scratch using PubMed, PMC, Wikipedia; modify vocab to include biomedical jargon; improve performance with domain-specific language support",
    "Handle cases where answer appears as 'Flu-mazenil' or similar variants; identify correct instance matching context",
    "Explore feature engineering with LAT (Lexical Answer Type) and focus words; improve answer relevance",
    "Tune hyperparameters for better generalization and answer quality"
  ],
  "model_architecture": "Input: question and context with [CLS] and [SEP]; output: softmax layer predicts answer span indices; generates n-best answers (top answer = highest confidence)",
  "performance": {
    "data_preprocessing": "Context/paragraph generated from relevant test snippets or documents (with URLs); varies by system and batch; used in all systems for factoid, list, and yes/no questions",
    "error_analysis": "Model tends to return answers from start of context; 25% of train data has start_index:0; removed 70% to balance data; improved test accuracy to 26%",
    "example_answers": {
      "autonomous_recessive_complicated_spastic_paraplegia": "Autosomal-recessive complicated spastic paraplegia with a novel lysosomal trafficking regulator",
      "flumazenil": "Flumazenil",
      "liver": "liver",
      "lysosomal_trafficking_regulator": "lysosomal trafficking regulator"
    },
    "factoid": {
      "batch_3": "0.6103",
      "batch_4": "4th",
      "final_batch": "3rd",
      "mrr": "0.6103 (batch 3)",
      "strict_accuracy": "32% (batch 2)",
      "test_accuracy": "26% (11 epochs)",
      "top_place": "2nd (batch 2)"
    },
    "future_experiments": [
      "Develop dense neural network with softmax layer for answer span prediction; use contextual embeddings from BioBERT for question and context; tune hyperparameters for better generalization",
      "Add improved LAT contextual embeddings as feature input to dense network; test if LAT improves accuracy without degrading BioBERT embeddings",
      "Explore domain-specific inference using MedNLI dataset; incorporate clinical BERT embeddings; add domain knowledge and deeper discourse representations"
    ],
    "lat_feature": "Introduced to improve answer relevance; extracts lexical answer type (LAT) using Stanford CoreNLP; e.g., in 'Hy's law measures failure of which organ?' LAT is 'organ'; model learns to return answers with low cosine distance to LAT; slightly negative impact in some cases; e.g., returned 'alanine aminotransferase' instead of 'liver'",
    "list_type": "4th place in final batch, 3rd in factoid; F-measure improved from 0.0786 (batch 2) to 0.2862 (final batch); post-processing used in batches 3–5; context from snippets or documents with URLs",
    "post_processing": "Applied in list-type questions from batch 3 onward; used to improve F-measure; top 20 answers in batch 2, top 5 in batches 4–5",
    "start_index": "Found via Python's find() function; returns lowest index of answer in context; -1 if not found; prioritizes context matching with question; requires identifying correct instance (e.g., 'Flu-mazenil' vs 'Flu-mazenil')",
    "system": "BioBERT-based neural model fine-tuned for biomedical QA; uses contextual embeddings from BERT architecture",
    "systems": {
      "factoids": "Fine-tuned on SQuAD 2.0; context from test snippets",
      "qa1": "Fine-tuned on SQuAD 2.0; LAT feature added; context from test snippets; batch 2: F-measure 0.0786",
      "uncc_qa1": "Fine-tuned on SQuAD 2.0; context from test snippets",
      "uncc_qa2": "Fine-tuned on SQuAD 2.0; context from documents with URLs; achieved top MRR in batch 3",
      "uncc_qa3": "Fine-tuned on SQuAD 2.0 and BioASQ; context from documents with URLs"
    },
    "task_types": {
      "factoid": {
        "evaluation": "strict/lenient accuracy and MRR",
        "final_place": "3rd",
        "top_mrr": "0.6103 (batch 3)"
      },
      "list_type": {
        "evaluation": "precision, recall, F-measure",
        "final_place": "4th"
      }
    },
    "training_data": {
      "batch_size_tuning": "initially 400, tuned to 32; improved answer conciseness and relevance",
      "epochs": "optimal at 12; accuracy: 57.7% train, 23.3% test; 11 epochs: 57.7% train, 22% test; 9 epochs: 48% train, 15% test",
      "final_train_size": "411 (after removing 70% of start_index:0 cases)",
      "learning_rate": "3e-5 (BioBERT baseline), 3e-3 (SQuAD)",
      "source": "Aggregated from BioASQ versions 1–5; cleaned to 530 QA pairs; split 94:6 (495 train, 35 test)",
      "squad_training": "trained on SQuAD v2.0 with 3e-3 LR and 3 epochs; test accuracy 44%; trained only on SQuAD: 47% accuracy; performance drop when combined with BioASQ due to inaccurate start_index in BioASQ data"
    },
    "yes_no": "Used entailment (AllenNLP BIBREF13) to improve performance; weak baseline results shown in Table 3; reasoning has measurable impact"
  }
}
~~~~

</details>
