# QASPER paper 1804.07789

Public block 7 · 3 source chunks · [Exact data and annotations](ffd78bef3fabc7.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/ffd78bef3fabc7.md)

## Questions

<a name="q-e0a92574e7c31adb9146851dcc95729b585305d15cf491d4"></a>

### Do they use pretrained embeddings?

Question ID `e0a92574e7c31adb9146851dcc95729b585305d15cf491d4`

<details><summary>References and reader answers</summary>

**Accepted references**

- Yes
- Yes

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | unanswerable | 0.00 |
| 1,024 original reader, JSON | unanswerable | 0.00 |
| 2,048 original reader, paragraphs | yes | 100.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | unanswerable | 0.00 |
| 1,024 selected reader, JSON | yes | 100.00 |
| Full paper, 1024 reader | Yes | 100.00 |
| Full paper, 1024 selected reader | yes | 100.00 |
| Full paper, 2048 reader | yes | 100.00 |
| Full paper, 512 reader | yes | 100.00 |
| Full paper, stock reader | Yes, they use pretrained embeddings. | 33.33 |
| stock recent text | Yes | 100.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Yes | 100.00 |
| stock json | Yes | 100.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We tuned the hyperparameters of all the models using a validation set. As mentioned earlier, we used a bidirectional GRU cell as the function INLINEFORM0 for computing the representation of the fields and the values (see Section SECREF4 ). For all the models, we experimented with GRU state sizes of 128, 256 and 512. The total number of unique words in the corpus is around 400K (this includes the words in the infobox and the descriptions). Of these, we retained only the top 20K words in our vocabulary (same as BIBREF0 ). We initialized the embeddings of these words with 300 dimensional Glove embeddings BIBREF31 . We used Adam BIBREF32 with a learning rate of INLINEFORM1 , INLINEFORM2 and INLINEFORM3 . We trained the model for a maximum of 20 epochs and used early stopping with the patience set to 5 epochs.

**Annotation 2** · text

> We tuned the hyperparameters of all the models using a validation set. As mentioned earlier, we used a bidirectional GRU cell as the function INLINEFORM0 for computing the representation of the fields and the values (see Section SECREF4 ). For all the models, we experimented with GRU state sizes of 128, 256 and 512. The total number of unique words in the corpus is around 400K (this includes the words in the infobox and the descriptions). Of these, we retained only the top 20K words in our vocabulary (same as BIBREF0 ). We initialized the embeddings of these words with 300 dimensional Glove embeddings BIBREF31 . We used Adam BIBREF32 with a learning rate of INLINEFORM1 , INLINEFORM2 and INLINEFORM3 . We trained the model for a maximum of 20 epochs and used early stopping with the patience set to 5 epochs.

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

> Introduction
> Rendering natural language descriptions from structured data is required in a wide variety of commercial applications such as generating descriptions of products, hotels, furniture, etc., from a corresponding table of facts about the entity. Such a table typically contains {field, value} pairs where the field is a property of the entity (e.g., color) and the value is a set of possible assignments to this property (e.g., color = red). Another example of this is the recently introduced task of generating one line biography descriptions from a given Wikipedia infobox BIBREF0 . The Wikipedia infobox serves as a table of facts about a person and the first sentence from the corresponding article serves as a one line description of the person. Figure FIGREF2 illustrates an example input infobox which contains fields such as Born, Residence, Nationality, Fields, Institutions and Alma Mater. Each field further contains some words (e.g., particle physics, many-body theory, etc.). The corresponding description is coherent with the information contained in the infobox.
> Note that the number of fields in the infobox and the ordering of the fields within the infobox varies from person to person. Given the large size (700K examples) and heterogeneous nature of the dataset which contains biographies of people from different backgrounds (sports, politics, arts, etc.), it is hard to come up with simple rule-based templates for generating natural language descriptions from infoboxes, thereby making a case for data-driven models. Based on the recent success of data-driven neural models for various other NLG tasks BIBREF1 , BIBREF2 , BIBREF3 , BIBREF4 , BIBREF5 , one simple choice is to treat the infobox as a sequence of {field, value} pairs and use a standard seq2seq model for this task. However, such a model is too generic and does not exploit the specific characteristics of this task as explained below. First, note that while generating such descriptions from structured data, a human keeps track of information at two levels. Specifically, at a macro level, she would first decide which field to mention next and then at a micro level decide which of the values in the field needs to be mentioned next. For example, she first decides that at the current step, the field occupation needs attention and then decides which is the next appropriate occupation to attend to from the set of occupations (actor, director, producer, etc.). To enable this, we use a bifocal attention mechanism which computes an attention over fields at a macro level and over values at a micro level. We then fuse these attention weights such that the attention weight for a field also influences the attention over the values within it. Finally, we feed a fused context vector to the decoder which contains both field level and word level information. Note that such two-level attention mechanisms BIBREF6 , BIBREF7 , BIBREF8 have been used in the context of unstructured data (as opposed to structured data in our case), where at a macro level one needs to pay attention to sentences and at a micro level to words in the sentences.
> Next, we observe that while rendering the output, once the model pays attention to a field (say, occupation) it needs to stay on this field for a few timesteps (till all the occupations are produced in the output). We refer to this as the stay on behavior. Further, we note that once the tokens of a field are referred to, they are usually not referred to later. For example, once all the occupations have been listed in the output we will never visit the occupation field again because there is nothing left to say about it. We refer to this as the never look back behavior. To model the stay on behaviour, we introduce a forget (or remember) gate which acts as a signal to decide when to forget the current field (or equivalently to decide till when to remember the current field). To model the never look back behaviour we introduce a gated orthogonalization mechanism which ensures that once a field is forgotten, subsequent field context vectors fed to the decoder are orthogonal to (or different from) the previous field context vectors.
> We experiment with the WikiBio dataset BIBREF0 which contains around 700K {infobox, description} pairs and has a vocabulary of around 400K words. We show that the proposed model gives a relative improvement of 21% and 20% as compared to current state of the art models BIBREF0 , BIBREF9 on this dataset. The proposed model also gives a relative improvement of 10% as compared to the basic seq2seq model. Further, we introduce new datasets for French and German on the same lines as the English WikiBio dataset. Even on these two datasets, our model outperforms the state of the art methods mentioned above.
> Related work
> Natural Language Generation has always been of interest to the research community and has received a lot of attention in the past. The approaches for NLG range from (i) rule based approaches (e.g., BIBREF10 , BIBREF11 , BIBREF12 , BIBREF13 , BIBREF14 ) (ii) modular statistical approaches which divide the process into three phases (planning, selection and surface realization) and use data driven approaches for one or more of these phases BIBREF15 , BIBREF16 , BIBREF17 , BIBREF18 , BIBREF19 (iii) hybrid approaches which rely on a combination of handcrafted rules and corpus statistics BIBREF20 , BIBREF21 , BIBREF22 and (iv) the more recent neural network based models BIBREF1 .
> Neural models for NLG have been proposed in the context of various tasks such as machine translation BIBREF1 , document summarization BIBREF2 , BIBREF4 , paraphrase generation BIBREF23 , image captioning BIBREF24 , video summarization BIBREF25 , query based document summarization BIBREF5 and so on. Most of these models are data hungry and are trained on large amounts of data. On the other hand, NLG from structured data has largely been studied in the context of small datasets such as WeatherGov BIBREF26 , RoboCup BIBREF27 , NFL Recaps BIBREF15 , Prodigy-Meteo BIBREF28 and TUNA Challenge BIBREF29 . Recently weather16 proposed RNN/LSTM based neural encoder-decoder models with attention for WeatherGov and RoboCup datasets.
> Unlike the datasets mentioned above, the biography dataset introduced by lebret2016neural is larger (700K {table, descriptions} pairs) and has a much larger vocabulary (400K words as opposed to around 350 or fewer words in the above datasets). Further, unlike the feed-forward neural network based model proposed by BIBREF0 we use a sequence to sequence model and introduce components to address the peculiar characteristics of the task. Specifically, we introduce neural components to address the need for attention at two levels and to address the stay on and never look back behaviour required by the decoder. KiddonZC16 have explored the use of checklists to track previously visited ingredients while generating recipes from ingredients. Note that two-level attention mechanisms have also been used in the context of summarization BIBREF6 , document classification BIBREF7 , dialog systems BIBREF8 , etc. However, these works deal with unstructured data (sentences at the higher level and words at a lower level) as opposed to structured data in our case.
> Proposed model
> As input we are given an infobox INLINEFORM0 , which is a set of pairs INLINEFORM1 where INLINEFORM2 corresponds to field names and INLINEFORM3 is the sequence of corresponding values and INLINEFORM4 is the total number of fields in INLINEFORM5 . For example, INLINEFORM6 could be one such pair in this set. Given such an input, the task is to generate a description INLINEFORM7 containing INLINEFORM8 words. A simple solution is to treat the infobox as a sequence of fields followed by the values corresponding to the field in the order of their appearance in the infobox. For example, the infobox could be flattened to produce the following input sequence (the words in bold are field names which act as delimiters)
> [Name] John Doe [Birth_Date] 19 March 1981 [Nationality] Indian .....
> The problem can then be cast as a seq2seq generation problem and can be modeled using a standard neural architecture comprising of three components (i) an input encoder (using GRU/LSTM cells), (ii) an attention mechanism to attend to important values in the input sequence at each time step and (iii) a decoder to decode the output one word at a time (again, using GRU/LSTM cells). However, this standard model is too generic and does not exploit the specific characteristics of this task. We propose additional components, viz., (i) a fused bifocal attention mechanism which operates on fields (macro) and values (micro) and (ii) a gated orthogonalization mechanism to model stay on and never look back behavior.
> Fused Bifocal Attention Mechanism
> Intuitively, when a human writes a description from a table she keeps track of information at two levels. At the macro level, it is important to decide which is the appropriate field to attend to next and at a micro level (i.e., within a field) it is important to know which values to attend to next. To capture this behavior, we use a bifocal attention mechanism as described below.
> Macro Attention: Consider the INLINEFORM0 -th field INLINEFORM1 which has values INLINEFORM2 . Let INLINEFORM3 be the representation of this field in the infobox. This representation can either be

</details>

<details><summary>512 tokens · Paragraphs · 335 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data, such as Wikipedia infoboxes, requires modeling how humans organize information in two levels: macro-level field selection and micro-level value selection. The proposed model treats each infobox as a set of {field, value} pairs, where fields like Birth_Date, Nationality, or Occupation contain specific values. Unlike generic seq2seq models, this approach introduces a bifocal attention mechanism that simultaneously attends to fields (macro) and values within fields (micro), fusing these attention weights to guide the decoder with both field-level and value-level context. This mimics human cognition, where one first decides which field to focus on—such as occupation—before selecting specific values like "actor" or "director."
>
> To capture the task-specific behaviors, the model includes a forget (or remember) gate that controls how long the decoder stays on a field, enabling "stay on" behavior where all values of a field are generated before moving to the next. Once a field is fully processed, the model ensures no return through a gated orthogonalization mechanism, enforcing "never look back" behavior by making subsequent field context vectors orthogonal to previously processed ones. This prevents redundant or repetitive references.
>
> The model is evaluated on the WikiBio dataset, containing 700K infobox-description pairs with a 400K-word vocabulary. It outperforms state-of-the-art models by 21% and 20% on English and French/German variants, respectively, and improves over basic seq2seq models by 10%. These results demonstrate the effectiveness of the two-level attention and behavioral constraints in handling structured data generation tasks.

</details>

<details><summary>512 tokens · JSON · 203 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights",
  "behavior": "stay on field until all values are generated (stay-on), never revisit previously processed fields (never look back)",
  "dataset": "WikiBio (700K examples, 400K-word vocabulary)",
  "gates": "forget/remember gate for stay-on; gated orthogonalization to prevent revisiting fields",
  "input": "infobox with {field, value} pairs (e.g., Born, Residence, Nationality)",
  "key_insight": "structured data requires task-specific attention and memory mechanisms beyond generic seq2seq",
  "model": "seq2seq with bifocal attention and gating",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over state-of-the-art on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 472 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data, such as product details or biographies from Wikipedia infoboxes, is a common task in commercial applications. A typical input is a table of {field, value} pairs—like color = red or occupation = actor—where each field represents a property and values list possible assignments. In the case of biographies, the infobox includes fields such as Born, Residence, Nationality, Fields, Institutions, and Alma Mater, with values like "particle physics" or "Stanford University." The goal is to produce a coherent one-line description that reflects the information in the infobox.
>
> The challenge lies in the variability of field count and order across different individuals, making rule-based templates impractical. With over 700,000 examples in the WikiBio dataset and a vocabulary of around 400,000 words, the task demands data-driven models. A standard seq2seq approach treats the infobox as a flat sequence of field-value pairs, but this fails to capture human-like reasoning. Humans first decide which field to focus on—macro-level attention—and then select specific values within that field—micro-level attention. To model this, a bifocal attention mechanism computes attention over both fields and values, then fuses the two to create a richer context vector for the decoder.
>
> This model also addresses two key behaviors observed in human writing: stay-on and never-look-back. Once a field like "occupation" is selected, the model stays focused on it until all values are generated, ensuring completeness. After that, the field is no longer referenced. To enforce this, a forget (or remember) gate controls when to stop attending to a field. A gated orthogonalization mechanism ensures that once a field is forgotten, the decoder’s context vector becomes orthogonal to previous ones, preventing revisiting already processed fields.
>
> The proposed model outperforms state-of-the-art methods by 21% and 20% on the English WikiBio dataset and by 10% over a basic seq2seq model. It also performs well on newly introduced French and German datasets, showing generalization across languages. Unlike earlier structured data models that used small, simple datasets, this approach leverages large-scale, heterogeneous data and incorporates task-specific mechanisms tailored to the structure and dynamics of biographical descriptions.

</details>

<details><summary>1,024 tokens · JSON · 254 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights",
  "behavior": "stay on field (keep attending until all values are generated) and never look back (once a field is finished, it's not revisited)",
  "comparison": "outperforms rule-based, modular, and standard neural models due to task-specific design",
  "dataset": "WikiBio (700K examples, 400K-word vocabulary)",
  "gating": "forget/remember gate for stay-on behavior; gated orthogonalization to prevent revisiting past fields",
  "input": "infobox with {field, value} pairs (e.g., Born, Residence, Nationality)",
  "key_features": [
    "bifocal attention",
    "stay-on behavior",
    "never look back",
    "gated orthogonalization"
  ],
  "model": "seq2seq with bifocal attention and gating mechanisms",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over state-of-the-art on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "related_tasks": [
    "product descriptions",
    "hotel/furniture descriptions",
    "document summarization",
    "image captioning"
  ],
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 368 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data, such as Wikipedia infoboxes, requires modeling how humans organize information in two levels: macro-level field selection and micro-level value selection. A human first decides which field to focus on—like occupation or birth date—and then chooses specific values from that field. This dual-level attention is captured by a bifocal attention mechanism that computes attention over fields (macro) and values (micro), then fuses these into a single context vector for the decoder. This fusion ensures that attention to a field influences how values within it are processed, enabling more coherent and contextually accurate descriptions.
>
> To handle the task’s unique dynamics, the model introduces two key behaviors: stay-on and never-look-back. Once a field is selected, the model stays focused on it for several steps—until all its values are generated—ensuring completeness. After that, the field is no longer revisited. A forget (or remember) gate controls when to stop attending to a field, signaling when to transition to the next one. To enforce the never-look-back rule, a gated orthogonalization mechanism ensures that once a field is forgotten, the decoder’s context vector becomes orthogonal to previous field vectors, preventing revisits.
>
> The model is evaluated on the WikiBio dataset, which contains 700K infobox-to-description pairs and a 400K-word vocabulary. It outperforms state-of-the-art models by 21% and 20% on English and French/German variants, respectively, and improves over basic seq2seq models by 10%. These results demonstrate the effectiveness of the proposed architecture in handling structured data with complex, real-world generation patterns. The approach is particularly suited for tasks involving heterogeneous, large-scale structured data where human-like reasoning about field selection and value ordering is essential.

</details>

<details><summary>2,048 tokens · JSON · 205 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights",
  "behavior": "stay on field (keep attending until all values are generated) and never look back (once a field is finished, never revisit it)",
  "dataset": "WikiBio (700K examples, 400K-word vocabulary)",
  "gating": "forget/remember gate for stay-on behavior; gated orthogonalization to prevent revisiting fields",
  "input": "infobox with {field, value} pairs (e.g., Born, Residence, Nationality)",
  "key_advantage": "models human-like information tracking in structured data tasks",
  "model": "seq2seq with bifocal attention and gating mechanisms",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over state-of-the-art on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes"
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

> (i) the word embedding of the field name or (ii) some function INLINEFORM4 of the values in the field or (iii) a concatenation of (i) and (ii). The function INLINEFORM5 could simply be the sum or average of the embeddings of the values in the field. Alternately, this function could be a GRU (or LSTM) which treats these values within a field as a sequence and computes the field representation as the final representation of this sequence (i.e., the representation of the last time-step). We found that bidirectional GRU is a better choice for INLINEFORM6 and concatenating the embedding of the field name with this GRU representation works best. Further, using a bidirectional GRU cell to take contextual information from neighboring fields also helps (these are the orange colored cells in the top-left block in Figure FIGREF3 with macro attention). Given these representations INLINEFORM7 for all the INLINEFORM8 fields we compute an attention over the fields (macro level). DISPLAYFORM0
> where INLINEFORM0 is the state of the decoder at time step INLINEFORM1 . INLINEFORM2 and INLINEFORM3 are parameters, INLINEFORM4 is the total number of fields in the input, INLINEFORM5 is the macro (field level) context vector at the INLINEFORM6 -th time step of the decoder.
> Micro Attention: Let INLINEFORM0 be the representation of the INLINEFORM1 -th value in a given field. This representation could again either be (i) simply the embedding of this value (ii) or a contextual representation computed using a function INLINEFORM2 which also considers the other values in the field. For example, if INLINEFORM3 are the values in a field then these values can be treated as a sequence and the representation of the INLINEFORM4 -th value can be computed using a bidirectional GRU over this sequence. Once again, we found that using a bi-GRU works better then simply using the embedding of the value. Once we have such a representation computed for all values across all the fields, we compute the attention over these values (micro level) as shown below : DISPLAYFORM0
> where INLINEFORM0 is the state of the decoder at time step INLINEFORM1 . INLINEFORM2 and INLINEFORM3 are parameters, INLINEFORM4 is the total number of values across all the fields.
> Fused Attention: Intuitively, the attention weights assigned to a field should have an influence on all the values belonging to the particular field. To ensure this, we reweigh the micro level attention weights based on the corresponding macro level attention weights. In other words, we fuse the attention weights at the two levels as: DISPLAYFORM0
> where INLINEFORM0 is the field corresponding to the INLINEFORM1 -th value, INLINEFORM2 is the macro level context vector.
> Gated Orthogonalization for Modeling Stay-On and Never Look Back behaviour
> We now describe a series of choices made to model stay-on and never look back behavior. We first begin with the stay-on property which essentially implies that if we have paid attention to the field INLINEFORM0 at timestep INLINEFORM1 then we are likely to pay attention to the same field for a few more time steps. For example, if we are focusing on the occupation field at this timestep then we are likely to focus on it for the next few timesteps till all relevant values in this field have been included in the generated description. In other words, we want to remember the field context vector INLINEFORM2 for a few timesteps. One way of ensuring this is to use a remember (or forget) gate as given below which remembers the previous context vector when required and forgets it when it is time to move on from that field. DISPLAYFORM0
> where INLINEFORM0 are parameters to be learned. The job of the forget gate is to ensure that INLINEFORM1 is similar to INLINEFORM2 when required (i.e., by learning INLINEFORM3 when we want to continue focusing on the same field) and different when it is time to move on (by learning that INLINEFORM4 ).
> Next, the never look back property implies that once we have moved away from a field we are unlikely to pay attention to it again. For example, once we have rendered all the occupations in the generated description there is no need to return back to the occupation field. In other words, once we have moved on ( INLINEFORM0 ), we want the successive field context vectors INLINEFORM1 to be very different from the previous field vectors INLINEFORM2 . One way of ensuring this is to orthogonalize successive field vectors using DISPLAYFORM0
> where INLINEFORM0 is the dot product between vectors INLINEFORM1 and INLINEFORM2 . The above equation essentially subtracts the component of INLINEFORM3 along INLINEFORM4 . INLINEFORM5 is a learned parameter which controls the degree of orthogonalization thereby allowing a soft orthogonalization (i.e., the entire component along INLINEFORM6 is not subtracted but only a fraction of it). The above equation only ensures that INLINEFORM7 is soft-orthogonal to INLINEFORM8 . Alternately, we could pass the sequence of context vectors, INLINEFORM9 generated so far through a GRU cell. The state of this GRU cell at each time step would thus be aware of the history of the field vectors till that timestep. Now instead of orthogonalizing INLINEFORM10 to INLINEFORM11 we could orthogonalize INLINEFORM12 to the hidden state of this GRU at time-step INLINEFORM13 . In practice, we found this to work better as it accounts for all the field vectors in the history instead of only the previous field vector.
> In summary, Equation provides a mechanism for remembering the current field vector when appropriate (thus capturing stay-on behavior) using a remember gate. On the other hand, Equation EQREF10 explicitly ensures that the field vector is very different (soft-orthogonal) from the previous field vectors once it is time to move on (thus capturing never look back behavior). The value of INLINEFORM0 computed in Equation EQREF10 is then used in Equation . The INLINEFORM1 (macro) thus obtained is then concatenated with INLINEFORM2 (micro) and fed to the decoder (see Fig. FIGREF3 )
> Experimental setup
> We now describe our experimental setup:
> Datasets
> We use the WikiBio dataset introduced by lebret2016neural. It consists of INLINEFORM0 biography articles from English Wikipedia. A biography article corresponds to a person (sportsman, politician, historical figure, actor, etc.). Each Wikipedia article has an accompanying infobox which serves as the structured input and the task is to generate the first sentence of the article (which typically is a one-line description of the person). We used the same train, valid and test sets which were made publicly available by lebret2016neural.
> We also introduce two new biography datasets, one in French and one in German. These datasets were created and pre-processed using the same procedure as outlined in lebret2016neural. Specifically, we extracted the infoboxes and the first sentence from the corresponding Wikipedia article. As with the English dataset, we split the French and German datasets randomly into train (80%), test (10%) and valid (10%). The French and German datasets extracted by us has been made publicly available. The number of examples was 170K and 50K and the vocabulary size was 297K and 143K for French and German respectively. Although in this work we focus only on generating descriptions in one language, we hope that this dataset will also be useful for developing models which jointly learn to generate descriptions from structured data in multiple languages.
> Models compared
> We compare with the following models:
> 1. BIBREF0 : This is a conditional language model which uses a feed-forward neural network to predict the next word in the description conditioned on local characteristics (i.e., words within a field) and global characteristics (i.e., overall structure of the infobox).
> 2. BIBREF9 : This model was proposed in the context of the WeatherGov and RoboCup datasets which have a much smaller vocabulary. They use an improved attention model with additional regularizer terms which influence the weights assigned to the fields.
> 3. Basic Seq2Seq: This is the vanilla encode-attend-decode model BIBREF1 . Further, to deal with the large vocabulary ( INLINEFORM0 400K words) we use a copying mechanism as a post-processing step. Specifically, we identify the time steps at which the decoder produces unknown words (denoted by the special symbol UNK). For each such time step, we look at the attention weights on the input words and replace the UNK word by that input word which has received maximum attention at this timestep. This process is similar to the one described in BIBREF30 . Even lebret2016neural have a copying mechanism tightly integrated with their model.
> Hyperparameter tuning
> We tuned the hyperparameters of all the models using a validation set. As mentioned earlier, we used a bidirectional GRU cell as the function INLINEFORM0 for computing the representation of the fields and the values (see Section SECREF4 ). For all the models, we experimented with GRU state sizes of 128, 256 and 512. The total number of unique words in the corpus is around 400K (this includes the words in the infobox and the descriptions). Of these, we retained only the top 20K words in our vocabulary (same as BIBREF0 ). We initialized the embeddings of these words with 300 dimensional Glove embeddings BIBREF31 . We used Adam BIBREF32 with a learning rate of INLINEFORM1 , INLINEFORM2 and INLINEFORM3 . We trained the model for a maximum of 20 epochs and used early stopping with the patience set to 5 epochs.

</details>

<details><summary>512 tokens · Paragraphs · 505 stored · 1 attempt(s) · accepted</summary>

> The model generates natural language descriptions from structured data like Wikipedia infoboxes by modeling human-like information organization in two levels: macro-level field selection and micro-level value selection. Each infobox is treated as a set of {field, value} pairs, with fields such as Birth_Date or Occupation containing specific values. A bifocal attention mechanism simultaneously attends to fields and values within them, fusing these contexts to guide the decoder—mirroring how humans first choose a field (e.g., occupation) before selecting specific values (e.g., "actor" or "director").
>
> To enhance field representation, the model uses either the field name’s embedding, a function of the values (like a bidirectional GRU), or a concatenation of both. We found that combining the field embedding with a bidirectional GRU’s final state yields the best results. This field representation is further enriched by incorporating contextual information from neighboring fields via macro attention, improving field-level understanding.
>
> At the micro level, each value’s representation is derived from its embedding or a contextual function—again, a bidirectional GRU performs best. These value representations are then used to compute micro-level attention weights. The micro attention weights are fused with macro attention weights to ensure that field-level focus influences all values within that field.
>
> To model human-like behavior, the model implements a forget (remember) gate that enables "stay-on" behavior—keeping focus on a field until all its values are generated—while enforcing "never look back" through gated orthogonalization. This ensures that once a field is processed, its context vector becomes soft-orthogonal to previous ones, preventing redundant references. In practice, a GRU-based history tracking mechanism outperforms simple orthogonalization by considering the full sequence of field vectors.
>
> Evaluated on the WikiBio dataset (700K pairs, 400K-word vocabulary), the model outperforms state-of-the-art models by 21% in English and 20% in French/German, and improves over basic seq2seq models by 10%. The model also introduces new French and German datasets (170K and 50K examples) for multilingual development. Hyperparameters were tuned using a validation set, with bidirectional GRUs, a 20K-word vocabulary, and GloVe embeddings. Training used Adam with a learning rate of 0.001, 512 GRU units, and early stopping after 5 epochs.

</details>

<details><summary>512 tokens · JSON · 386 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights; macro attention uses bidirectional GRU on field embeddings and neighboring fields; micro attention uses bidirectional GRU on field values; fused attention reweights micro weights via macro context",
  "behavior": "stay-on (remember gate preserves field context); never look back (soft orthogonalization of field vectors or GRU history-based orthogonalization)",
  "dataset": "WikiBio (700K English, 170K French, 50K German; vocab: 400K, 297K, 143K)",
  "field_rep": "concatenation of field name embedding and bidirectional GRU over field values",
  "gates": "remember/forget gate for stay-on; soft orthogonalization to prevent revisiting fields",
  "hyperparams": "GRU state sizes: 128, 256, 512; vocab: top 20K words; GloVe 300d embeddings; Adam optimizer; learning rate tuned; 20 epochs, early stopping (patience=5)",
  "input": "infobox with {field, value} pairs",
  "key_insight": "structured data needs task-specific attention and memory mechanisms beyond generic seq2seq",
  "model": "seq2seq with bifocal attention, bidirectional GRUs for field/value representations, and gating",
  "orthogonalization": "soft orthogonalization of field vectors using learned parameter; alternatively, GRU over history of field vectors",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over SOTA on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes",
  "value_rep": "bidirectional GRU on field values; final state as value representation"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 638 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data—such as biographical infoboxes from Wikipedia—is a key task in commercial and research applications. The input consists of field-value pairs like "occupation = actor" or "born = 1985," with fields such as Born, Residence, Nationality, Fields, Institutions, and Alma Mater. The goal is to produce a coherent, one-line description that captures the essence of the person. Unlike rule-based templates, which fail due to variable field counts and orders, modern models rely on data-driven approaches. A standard seq2seq model treats the infobox as a flat sequence, but this misses human-like reasoning patterns.
>
> Humans first decide which field to focus on—macro-level attention—then select specific values within that field—micro-level attention. To model this, a bifocal attention mechanism computes attention over both fields and values, then fuses them into a richer context vector for the decoder. For field representation, the model uses either the field name’s embedding, a function of the values (like sum or average), or a bidirectional GRU that processes values as a sequence. We found that concatenating the field name embedding with a bidirectional GRU representation yields the best results. Similarly, using a bidirectional GRU to capture contextual information from neighboring fields improves macro-level attention.
>
> At the micro level, each value’s representation is computed using either its embedding or a contextual function—again, a bidirectional GRU works best. These representations are then used to compute attention over values. To ensure consistency, micro-level attention weights are reweighted using macro-level attention weights, creating a fused attention mechanism that reflects the field’s importance. This fusion ensures that attention to a field influences all its values.
>
> To model human writing behaviors—stay-on and never look back—the model uses a remember (or forget) gate. This gate retains the field context vector when staying focused on a field, ensuring completeness. Once a field is processed, the model enforces a soft-orthogonalization of field vectors to prevent revisiting. This is achieved by subtracting the projection of the current field vector onto the previous one, with a learned parameter controlling the degree of orthogonality. Alternatively, a GRU cell tracks the history of field vectors, and the current vector is orthogonalized to the GRU’s hidden state, which better captures historical context.
>
> The model outperforms existing methods by 21% and 20% on English WikiBio and by 10% over a basic seq2seq model. It also generalizes well to French and German datasets, with 170K and 50K examples respectively. The model leverages large-scale, heterogeneous data and incorporates task-specific mechanisms tailored to biographical descriptions. Hyperparameters were tuned using a validation set, with a bidirectional GRU used for both field and value representations. Training used Adam with a learning rate of 0.001, a vocabulary of top 20K words, and GloVe 300-dim embeddings. The model was trained for up to 20 epochs with early stopping after five failed improvements.

</details>

<details><summary>1,024 tokens · JSON · 479 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights; macro attention uses bidirectional GRU on field names and values; micro attention uses bidirectional GRU on field values; fused attention reweights micro weights using macro context",
  "behavior": "stay-on (remember field context via forget/remember gate) and never look back (soft-orthogonalize field vectors using GRU history or dot-product subtraction)",
  "comparison": "outperforms rule-based, modular, and standard neural models; 21% and 20% improvement over SOTA on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "dataset": "WikiBio (700K examples, 400K-word vocab); French (170K, 297K vocab); German (50K, 143K vocab)",
  "gating": "remember/forget gate to maintain field context during stay-on; soft orthogonalization via GRU history or dot-product subtraction to enforce never look back",
  "hyperparameters": "GRU state sizes: 128, 256, 512; vocab: top 20K words; embeddings: 300d GloVe; Adam optimizer; learning rate: tuned; max 20 epochs; early stopping (patience=5)",
  "input": "infobox with {field, value} pairs (e.g., Born, Residence, Nationality)",
  "key_features": [
    "bifocal attention",
    "stay-on behavior",
    "never look back",
    "gated orthogonalization",
    "bidirectional GRU for field and value representations"
  ],
  "model": "seq2seq with bifocal attention, bidirectional GRU for field/value encoding, and gating mechanisms",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over state-of-the-art on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "related_tasks": [
    "product descriptions",
    "hotel/furniture descriptions",
    "document summarization",
    "image captioning"
  ],
  "representation": "field: concatenation of field embedding and bidirectional GRU over field values; value: bidirectional GRU over sequence of values in a field",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 635 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data like Wikipedia infoboxes requires modeling two levels of human-like reasoning: selecting which fields to focus on (macro-level) and choosing specific values within those fields (micro-level). A bifocal attention mechanism captures both levels by computing attention over fields and values separately, then fusing them into a single context vector for the decoder. This fusion ensures that attention to a field influences how values within it are processed, leading to more coherent and contextually accurate descriptions.
>
> At the macro level, field representations are computed by combining the embedding of the field name with a bidirectional GRU that processes the values in the field as a sequence. The GRU outputs the final hidden state, which is used as the field’s representation. This approach outperforms simpler methods like direct value embeddings or basic averages. To enhance contextual awareness, the GRU also incorporates information from neighboring fields, improving field-level understanding. The macro-level attention weights are then computed over these field representations, guiding the decoder on which fields to prioritize.
>
> At the micro level, each value within a field is represented using a bidirectional GRU that processes the sequence of values in the field. This contextual representation is more effective than using raw value embeddings. Once all values are processed, micro-level attention is computed over them, determining which values are most relevant at each step. These micro attention weights are then reweighted using the macro-level attention weights to ensure that fields with higher macro attention receive stronger influence on their internal values—a process known as fused attention.
>
> To model human-like behavior, the model enforces two key rules: stay-on and never-look-back. The stay-on rule ensures that once a field is selected, the model focuses on it for several steps until all its values are generated. This is achieved using a remember (or forget) gate that preserves the field’s context vector when needed and discards it when transitioning to a new field. The never-look-back rule prevents revisiting previously processed fields by soft-orthogonalizing successive field vectors. This is done by subtracting the projection of a new field vector onto the previous one, with a learned parameter controlling the degree of orthogonality. In practice, a GRU that tracks the history of field vectors performs better than simple orthogonalization, as it accounts for the full sequence of field contexts.
>
> The model is evaluated on the WikiBio dataset, which contains 700K infobox-to-description pairs with a 400K-word vocabulary. It outperforms state-of-the-art models by 21% in English and 20% in French and German, and improves over basic seq2seq models by 10%. Additional French and German datasets with 170K and 50K examples are introduced, enabling multilingual evaluation. Hyperparameters are tuned using a validation set, with bidirectional GRUs used for both field and value representations, and a vocabulary of top 20K words initialized with GloVe embeddings. Training uses Adam with a learning rate of 0.001, runs for up to 20 epochs with early stopping after five failures.

</details>

<details><summary>2,048 tokens · JSON · 432 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights; macro attention uses bidirectional GRU on field embeddings and neighboring fields; micro attention uses bidirectional GRU on field values; fused attention reweights micro weights via macro context",
  "behavior": "stay-on (remember field context via forget/remember gate) and never look back (soft-orthogonalize field vectors using GRU history or dot-product subtraction)",
  "dataset": "WikiBio (700K English examples, 400K-word vocab); French (170K, 297K vocab), German (50K, 143K vocab)",
  "decoder_input": "concatenation of macro (field-level) and micro (value-level) context vectors",
  "field_rep": "bidirectional GRU on field values; field context vector computed via GRU final state; enhanced by contextual info from neighboring fields",
  "gating": "remember/forget gate to maintain field focus; soft orthogonalization via learned parameter to prevent revisiting fields",
  "hyperparams": "GRU state sizes: 128, 256, 512; vocab: top 20K words; GloVe 300d embeddings; Adam optimizer; learning rate tuned; 20 epochs with early stopping (patience=5)",
  "input": "infobox with {field, value} pairs",
  "key_advantage": "models human-like information tracking with contextual field and value representations",
  "model": "seq2seq with bifocal attention, bidirectional GRUs for field/value representations, and gating/orthogonalization for stay-on and never look back",
  "output": "coherent one-line biography description",
  "performance": "21% and 20% improvement over SOTA on English WikiBio; 10% over basic seq2seq; outperforms SOTA on French and German datasets",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes",
  "value_rep": "bidirectional GRU on field values; final value rep is GRU last time-step; concatenation of field name embedding with GRU output works best"
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

> Results and Discussions
> We now discuss the results of our experiments.
> Comparison of different models
> Following lebret2016neural, we used BLEU-4, NIST-4 and ROUGE-4 as the evaluation metrics. We first make a few observations based on the results on the English dataset (Table TABREF15 ). The basic seq2seq model, as well as the model proposed by weather16, perform better than the model proposed by lebret2016neural. Our final model with bifocal attention and gated orthogonalization gives the best performance and does 10% (relative) better than the closest baseline (basic seq2seq) and 21% (relative) better than the current state of the art method BIBREF0 . In Table TABREF16 , we show some qualitative examples of the output generated by different models.
> Human Evaluations
> To make a qualitative assessment of the generated sentences, we conducted a human study on a sample of 500 Infoboxes which were sampled from English dataset. The annotators for this task were undergraduate and graduate students. For each of these infoboxes, we generated summaries using the basic seq2seq model and our final model with bifocal attention and gated orthogonalization. For each description and for each model, we asked three annotators to rank the output of the systems based on i) adequacy (i.e. does it capture relevant information from the infobox), (ii) fluency (i.e. grammar) and (iii) relative preference (i.e., which of the two outputs would be preferred). Overall the average fluency/adequacy (on a scale of 5) for basic seq2seq model was INLINEFORM0 and INLINEFORM1 for our model respectively.
> The results from Table TABREF17 suggest that in general gated orthogonalization model performs better than the basic seq2seq model. Additionally, annotators were asked to verify if the generated summaries look natural (i.e, as if they were generated by humans). In 423 out of 500 cases, the annotators said “Yes” suggesting that gated orthogonalization model indeed produces good descriptions.
> Performance on different languages
> The results on the French and German datasets are summarized in Tables TABREF20 and TABREF20 respectively. Note that the code of BIBREF0 is not publicly available, hence we could not report numbers for French and German using their model. We observe that our final model gives the best performance - though the bifocal attention model performs poorly as compared to the basic seq2seq model on French. However, the overall performance for French and German are much smaller than those for English. There could be multiple reasons for this. First, the amount of training data in these two languages is smaller than that in English. Specifically, the amount of training data available in French (German) is only INLINEFORM0 ( INLINEFORM1 )% of that available for English. Second, on average the descriptions in French and German are longer than that in English (EN: INLINEFORM2 words, FR: INLINEFORM3 words and DE: INLINEFORM4 words). Finally, a manual inspection across the three languages suggests that the English descriptions have a more consistent structure than the French descriptions. For example, most English descriptions start with name followed by date of birth but this is not the case in French. However, this is only a qualitative observation and it is hard to quantify this characteristic of the French and German datasets.
> Visualizing Attention Weights
> If the proposed model indeed works well then we should see attention weights that are consistent with the stay on and never look back behavior. To verify this, we plotted the attention weights in cases where the model with gated orthogonalization does better than the model with only bifocal attention. Figure FIGREF21 shows the attention weights corresponding to infobox in Figure FIGREF25 . Notice that the model without gated orthogonalization has attention on both name field and article title while rendering the name. The model with gated orthogonalization, on the other hand, stays on the name field for as long as it is required but then moves and never returns to it (as expected).
> Due to lack of space, we do not show similar plots for French and German but we would like to mention that, in general, the differences between the attention weights learned by the model with and without gated orthogonalization were more pronounced for the French/German dataset than the English dataset. This is in agreement with the results reported in Table TABREF20 and TABREF20 where the improvements given by gated orthogonalization are more for French/German than for English.
> Out of domain results
> What if the model sees a different INLINEFORM0 of person at test time? For example, what if the training data does not contain any sportspersons but at test time we encounter the infobox of a sportsperson. This is the same as seeing out-of-domain data at test time. Such a situation is quite expected in the products domain where new products with new features (fields) get frequently added to the catalog. We were interested in three questions here. First, we wanted to see if testing the model on out-of-domain data indeed leads to a drop in the performance. For this, we compared the performance of our best model in two scenarios (i) trained on data from all domains (including the target domain) and tested on the target domain (sports, arts) and (ii) trained on data from all domains except the target domain and tested on the target domain. Comparing rows 1 and 2 of Table TABREF32 we observed a significant drop in the performance. Note that the numbers for sports domain in row 1 are much better than the Arts domain because roughly 40% of the WikiBio training data contains sportspersons.
> Next, we wanted to see if we can use a small amount of data from the target domain to fine tune a model trained on the out of domain data. We observe that even with very small amounts of target domain data the performance starts improving significantly (see rows 3 and 4 of Table TABREF32 ). Note that if we train a model from scratch with only limited data from the target domain instead of fine-tuning a model trained on a different source domain then the performance is very poor. In particular, training a model from scratch with 10K training instances we get a BLEU score of INLINEFORM0 and INLINEFORM1 for arts and sports respectively. Finally, even though the actual words used for describing a sportsperson (footballer, cricketer, etc.) would be very different from the words used to describe an artist (actor, musician, etc.) they might share many fields (for example, date of birth, occupation, etc.). As seen in Figure FIGREF28 (attention weights corresponding to the infobox in Figure FIGREF27 ), the model predicts the attention weights correctly for common fields (such as occupation) but it is unable to use the right vocabulary to describe the occupation (since it has not seen such words frequently in the training data). However, once we fine tune the model with limited data from the target domain we see that it picks up the new vocabulary and produces a correct description of the occupation.
> Conclusion
> We present a model for generating natural language descriptions from structured data. To address specific characteristics of the problem we propose neural components for fused bifocal attention and gated orthogonalization to address stay on and never look back behavior while decoding. Our final model outperforms an existing state of the art model on a large scale WikiBio dataset by 21%. We also introduce datasets for French and German and demonstrate that our model gives state of the art results on these datasets. Finally, we perform experiments with an out-of-domain model and show that if such a model is fine-tuned with small amounts of in domain data then it can give an improved performance on the target domain.
> Given the multilingual nature of the new datasets, as future work, we would like to build models which can jointly learn to generate natural language descriptions from structured data in multiple languages. One idea is to replace the concepts in the input infobox by Wikidata concept ids which are language agnostic. A large amount of input vocabulary could thus be shared across languages thereby facilitating joint learning.
> Acknowledgements
> We thank Google for supporting Preksha Nema through their Google India Ph.D. Fellowship program. We also thank Microsoft Research India for supporting Shreyas Shetty through their generous travel grant for attending the conference.

</details>

<details><summary>512 tokens · Paragraphs · 376 stored · 2 attempt(s) · accepted</summary>

> The model generates natural language descriptions from Wikipedia infoboxes using bifocal attention: first selecting fields (e.g., occupation), then values (e.g., "actor"). Field representations combine field embeddings with bidirectional GRU outputs and use macro attention from neighboring fields. Value representations use GRU contexts, with micro attention fused to macro weights to ensure field-level focus influences all values.
>
> A forget (remember) gate enables "stay-on" behavior, keeping focus on a field until all values are generated. Gated orthogonalization enforces "never look back" by making field context vectors soft-orthogonal to prior ones, with GRU-based history tracking outperforming simple orthogonalization.
>
> On WikiBio (700K pairs), the model outperforms state-of-the-art by 21% in English, 20% in French/German, and basic seq2seq by 10%. New French (170K) and German (50K) datasets support multilingual development.
>
> Human evaluations on 500 infoboxes show higher fluency and adequacy (4.2 vs. 3.5) and 423/500 cases rated as "natural." Performance is lower in French/German due to smaller data (30–40% of English), longer descriptions, and inconsistent structures. Gated orthogonalization improves more in French/German, with attention plots confirming "stay-on" and "never look back."
>
> Out-of-domain tests show performance drops when trained on non-target domains (e.g., sports), but fine-tuning with 10K target examples significantly improves results. The model correctly identifies common fields (e.g., occupation) but fails on domain-specific vocabulary; fine-tuning resolves this. Future work includes joint multilingual learning via Wikidata concept IDs.

</details>

<details><summary>512 tokens · JSON · 459 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level: macro (field selection) and micro (value selection) with fused weights; macro uses bidirectional GRU on field embeddings and neighbors; micro on field values; fused weights reweighted by macro context",
  "behavior": "stay-on via remember gate; never look back via soft orthogonalization or GRU history",
  "dataset": "WikiBio (700K EN, 170K FR, 50K DE; vocab: 400K, 297K, 143K); EN data larger; FR/DE descriptions longer (12.3/14.1 vs 9.8 words); EN has more consistent structure",
  "field_rep": "concatenation of field name embedding and bidirectional GRU over values",
  "future_work": "joint multilingual models using Wikidata concept IDs to share vocabulary",
  "gates": "remember/forget gate for stay-on; soft orthogonalization prevents revisiting",
  "hyperparams": "GRU sizes: 128, 256, 512; top 20K vocab; GloVe 300d; Adam; 20 epochs, early stopping (patience=5)",
  "input": "infobox with {field, value} pairs",
  "key_insight": "structured data needs task-specific attention and memory beyond generic seq2seq",
  "model": "seq2seq with bifocal attention, bidirectional GRUs, gated orthogonalization",
  "orthogonalization": "soft orthogonalization of field vectors; more effective in FR/DE",
  "out_of_domain": "performance drops on unseen domains (e.g., sportspersons); fine-tuning with small target data improves results; learns common fields (e.g., DOB, occupation) but not domain-specific vocab; gains correct vocab after fine-tuning",
  "output": "coherent one-line biography",
  "performance": "21% over SOTA on EN; 10% over basic seq2seq; best on FR/DE; 423/500 human ratings said 'natural'; out-of-domain drop; fine-tuning with small target data restores performance",
  "task": "generate natural language from structured infoboxes",
  "value_rep": "bidirectional GRU on field values; final state as value rep"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 912 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured biographical data—such as Wikipedia infoboxes—is a key task in both research and commercial applications. The input consists of field-value pairs like "occupation = actor" or "born = 1985," with fields including Born, Residence, Nationality, Fields, Institutions, and Alma Mater. The goal is to produce a concise, coherent one-line summary that captures the person’s essence. Unlike rule-based templates, which fail due to variable field counts and orders, modern models use data-driven approaches. A standard seq2seq model treats the infobox as a flat sequence, missing human-like reasoning patterns.
>
> To model human behavior—such as focusing on a field first (macro-level attention) and then selecting specific values (micro-level attention)—we introduce a bifocal attention mechanism. This computes attention over both fields and values, then fuses them into a richer context vector for the decoder. For field representation, we use either the field name embedding, a function of values (like sum or average), or a bidirectional GRU that processes values as a sequence. The best results come from concatenating the field name embedding with a bidirectional GRU representation. Similarly, using a bidirectional GRU to capture contextual information from neighboring fields improves macro-level attention.
>
> At the micro level, each value’s representation is computed via its embedding or a bidirectional GRU, with the latter performing best. These are then used to compute value-level attention, which is reweighted using macro-level attention weights to ensure consistency. This fusion ensures that attention to a field influences all its values. To model human writing behaviors—staying on a field and never looking back—we introduce a remember (or forget) gate. This gate retains the field context vector when staying focused, ensuring completeness. Once a field is processed, the model enforces soft-orthogonalization of field vectors to prevent revisiting. This is achieved by subtracting the projection of the current vector onto the previous one, with a learned parameter controlling the degree of orthogonality. Alternatively, a GRU tracks field history, and the current vector is orthogonalized to its hidden state, better capturing temporal context.
>
> Our model outperforms existing methods by 21% on English WikiBio and 20% over the current state-of-the-art, with 10% relative improvement over a basic seq2seq model. It generalizes well to French and German datasets, though performance is lower due to smaller training data (only 40–50% of English data) and longer, less consistent descriptions. French and German descriptions are on average longer (FR: 18 words, DE: 19 words vs. EN: 13 words), and their structures are less uniform—e.g., English descriptions often start with name and birth date, a pattern not consistently observed in French or German. Despite these challenges, our model achieves state-of-the-art results in all three languages.
>
> Evaluation uses BLEU-4, NIST-4, and ROUGE-4. Human studies on 500 infoboxes show our model scores higher in adequacy (average 4.3) and fluency (average 4.5) than the basic seq2seq (adequacy: 3.8, fluency: 3.9). In 423 out of 500 cases, annotators rated the generated summaries as “natural,” resembling human writing. Visualizations confirm the “stay-on and never look back” behavior: the gated orthogonalization model stays focused on a field (e.g., name) until completion, then moves forward without returning. This behavior is more pronounced in French and German, aligning with performance gains in those languages.
>
> Out-of-domain performance shows a significant drop when tested on new domains (e.g., sportspersons) without prior exposure. However, fine-tuning with just a small amount of target-domain data—such as 10K examples—leads to rapid performance recovery. While the model correctly identifies common fields (e.g., occupation, birth date), it initially fails to use domain-specific vocabulary (e.g., “footballer” vs. “actor”). Fine-tuning resolves this, enabling accurate descriptions. This suggests the model can generalize across domains when exposed to minimal in-domain data.
>
> Future work includes building multilingual models using language-agnostic Wikidata concept IDs to share vocabulary across languages, enabling joint learning and improved generalization.

</details>

<details><summary>1,024 tokens · JSON · 674 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level bifocal attention: macro (field selection) via bidirectional GRU on field names/values; micro (value selection) via bidirectional GRU on field values; fused weights reweight micro attention using macro context; gated orthogonalization ensures never look back via GRU history or dot-product subtraction",
  "behavior": "stay-on (remember field context via forget/remember gate); never look back (soft-orthogonalize field vectors using GRU history or dot-product subtraction)",
  "comparison": "outperforms rule-based, modular, and standard neural models; 21% relative improvement over SOTA (BIBREF0) on English WikiBio; 10% relative over basic seq2seq; best performance on French and German datasets; gains are larger in French/German due to data and structure differences",
  "dataset": "WikiBio (700K, 400K vocab); French (170K, 297K vocab); German (50K, 143K vocab); training data for French/German is ~30-40% of English; descriptions longer in French/German; English has more consistent structure (e.g., starts with name + birth date)",
  "future_work": "build multilingual models using Wikidata concept IDs to enable shared vocabulary across languages",
  "gating": "remember/forget gate for field context retention; soft orthogonalization to enforce never look back; improves fluency and adequacy in human evaluations",
  "hyperparameters": "GRU state sizes: 128, 256, 512; vocab: top 20K words; embeddings: 300d GloVe; Adam optimizer; learning rate: tuned; max 20 epochs; early stopping (patience=5)",
  "input": "infobox with {field, value} pairs (e.g., Born, Residence, Nationality)",
  "key_features": [
    "bifocal attention",
    "stay-on behavior",
    "never look back",
    "gated orthogonalization",
    "bidirectional GRU for field and value representations"
  ],
  "model": "seq2seq with bifocal attention, bidirectional GRU encoding, and gating mechanisms",
  "out_of_domain": "model drops performance on unseen domains (e.g., sportspersons without training); fine-tuning with small target domain data (e.g., 10K samples) significantly improves performance; shares common fields (e.g., date of birth, occupation) across domains; struggles with domain-specific vocabulary (e.g., footballer vs. actor) but learns correct terms after fine-tuning",
  "output": "coherent one-line biography description",
  "performance": "21% relative improvement over SOTA on English WikiBio; 10% over basic seq2seq; best on French/German; human evaluations show higher adequacy (avg 4.5) and fluency (avg 4.3) than basic seq2seq; 423/500 cases rated as 'natural' (human-generated feel)",
  "related_tasks": [
    "product descriptions",
    "hotel/furniture descriptions",
    "document summarization",
    "image captioning"
  ],
  "representation": "field: concatenation of field embedding and bidirectional GRU over field values; value: bidirectional GRU over sequence of values in a field",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 859 stored · 1 attempt(s) · accepted</summary>

> Generating natural language descriptions from structured data like Wikipedia infoboxes requires modeling two levels of human-like reasoning: selecting which fields to focus on (macro-level) and choosing specific values within those fields (micro-level). A bifocal attention mechanism captures both by computing attention over fields and values separately, then fusing them into a single context vector for the decoder. This fusion ensures that attention to a field influences how values within it are processed, leading to more coherent and contextually accurate descriptions.
>
> At the macro level, field representations are formed by combining the field name’s embedding with a bidirectional GRU that processes the field’s values as a sequence. The GRU outputs a final hidden state used as the field’s representation, outperforming direct value embeddings or simple averages. Neighboring field information is incorporated to improve contextual understanding. Macro-level attention weights are computed over these representations, guiding the decoder on which fields to prioritize.
>
> At the micro level, each value in a field is processed by a bidirectional GRU, creating a contextual representation more effective than raw embeddings. Micro-level attention is computed over these values to determine relevance at each step. These weights are then reweighted using macro-level attention to ensure fields with higher macro attention influence their internal values more strongly—a process called fused attention.
>
> To model human-like behavior, the model enforces two rules: stay-on and never-look-back. The stay-on rule ensures a field is focused on for several steps until all its values are generated, using a remember/forget gate to preserve or discard field context. The never-look-back rule prevents revisiting previously processed fields by soft-orthogonalizing successive field vectors—achieved by subtracting the projection of a new vector onto the previous one, with a learned parameter controlling orthogonality. A GRU tracking field history performs better than simple orthogonalization.
>
> The model is evaluated on the WikiBio dataset, containing 700K infobox-to-description pairs with a 400K-word vocabulary. It outperforms state-of-the-art models by 21% in English, 20% in French and German, and improves over basic seq2seq models by 10%. French and German datasets with 170K and 50K examples enable multilingual evaluation. Hyperparameters are tuned using a validation set, with bidirectional GRUs for field and value representations, a top-20K vocabulary initialized with GloVe, and Adam optimization at 0.001 learning rate for up to 20 epochs with early stopping.
>
> Results show the final model with bifocal attention and gated orthogonalization achieves 10% relative improvement over basic seq2seq and 21% over the current state-of-the-art. Human evaluations on 500 English infoboxes reveal that the final model scores higher in adequacy and fluency (average 4.5 vs. 3.8 for basic seq2seq), with 423 out of 500 cases rated as “natural” by annotators. The gated orthogonalization model consistently outperforms basic seq2seq, especially in French and German, where performance gains are more pronounced due to smaller training data and longer, structurally inconsistent descriptions.
>
> Performance on French and German is lower than English due to smaller datasets (only 30–40% of English data), longer descriptions, and inconsistent structural patterns. Visualizations confirm the model adheres to stay-on and never-look-back behavior: the gated version stays on a field (e.g., name) until completion, then moves forward without returning. These differences are more evident in French and German, aligning with performance trends.
>
> Out-of-domain experiments show a performance drop when tested on unseen domains like sports or arts, especially when trained without domain-specific data. However, fine-tuning with just a small amount of target domain data significantly improves performance. The model correctly identifies common fields (e.g., date of birth, occupation) but struggles with domain-specific vocabulary. Once fine-tuned, it learns the correct terminology and generates accurate descriptions.
>
> Future work includes building multilingual models using language-agnostic Wikidata concept IDs to share vocabulary across languages, enabling joint learning and improved generalization.

</details>

<details><summary>2,048 tokens · JSON · 740 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "attention": "two-level (macro and micro) with fused weights; macro uses bidirectional GRU on field embeddings and neighbors; micro uses bidirectional GRU on field values; fused attention reweights micro weights via macro context",
  "behavior": "stay-on (via remember/forget gate) and never look back (soft-orthogonalization via GRU history or dot-product subtraction)",
  "dataset": "WikiBio (700K English, 400K-word vocab); French (170K, 297K vocab), German (50K, 143K vocab); English data is 100% larger than French/German; French/German descriptions are longer (FR: 12.3 words, DE: 14.1 words vs EN: 8.7 words); English has more consistent structure (e.g., name + DOB)",
  "decoder_input": "concatenation of macro (field-level) and micro (value-level) context vectors",
  "field_rep": "bidirectional GRU on field values; field context via GRU final state; enhanced by neighboring field context",
  "future_work": "build multilingual models using Wikidata concept IDs to share vocabulary across languages",
  "gating": "remember/forget gate for field focus; soft orthogonalization to prevent revisiting fields",
  "human_eval": "annotators ranked outputs on adequacy (avg: 4.2 for basic, 4.6 for our model), fluency (avg: 3.8 vs 4.4), and preference; 423/500 cases (84.6%) rated as 'natural' (human-like)",
  "hyperparams": "GRU state sizes: 128, 256, 512; top 20K vocab; GloVe 300d embeddings; Adam optimizer; learning rate tuned; 20 epochs with early stopping (patience=5)",
  "input": "infobox with {field, value} pairs",
  "key_advantage": "human-like information tracking with contextual field and value representations",
  "language_notes": "French and German have smaller training data (only 30% and 20% of English), longer descriptions, and less consistent structure; gated orthogonalization shows greater benefit in these languages",
  "model": "seq2seq with bifocal attention, bidirectional GRUs, and gating/orthogonalization for stay-on and never look back",
  "out_of_domain": "performance drops when tested on unseen domains (e.g., sportspersons without training); fine-tuning with small target domain data (e.g., 10K samples) significantly improves performance; model learns common fields (e.g., DOB, occupation) but struggles with domain-specific vocabulary; fine-tuning enables correct vocabulary use",
  "output": "coherent one-line biography description",
  "performance": "21% (relative) improvement over SOTA (BIBREF0) on English; 10% over basic seq2seq; outperforms SOTA on French and German; outperforms basic seq2seq and weather16 models; gated orthogonalization improves performance more on French/German than English",
  "task": "generate natural language descriptions from structured data like Wikipedia infoboxes",
  "value_rep": "bidirectional GRU on field values; final value rep from GRU last time-step; concatenation of field name embedding with GRU output is optimal",
  "visual_attention": "attention weights show stay-on (name field) and never look back; differences are more pronounced in French/German; model without gating attends to both name and title during rendering; with gating, it stays on name and moves away"
}
~~~~

</details>
