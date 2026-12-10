# Stock evaluation · QASPER paper 1810.12091

[All stock questions](../README.md) · [Exact case data](7e6f6262aadebe.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/7e6f6262aadebe.md) · [Original model calls](../raw/block-02.zip)

Stock Qwen3-4B-Instruct-2507 read 6,159 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-a80067307d72e349f14a1f6765d914acf0b43764afe77ab7"></a>

### what are the existing approaches?

Question ID `a80067307d72e349f14a1f6765d914acf0b43764afe77ab7`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- BOW-Tags, BOW-KL(Tags), BOW-All, GloVe

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Existing approaches include bag-of-words representations, vector space embeddings (e.g., GloVe adapted for locations), and integration of structured environmental data to model geographic locations. | 7.41 |
| Recent text | BOW-Tags, BOW-KL(Tags), BOW-All, GloVe, and EGEL variants. | 72.73 |
| Bullet notebook | BOW-Tags, BOW-KL(Tags), BOW-All, GloVe, EGEL-Tags, EGEL-Tags+NS, EGEL-KL(Tags+NS), EGEL-All | 66.67 |
| JSON notebook | Existing approaches include bag-of-words (BOW), GloVe, CBOW, Skip-gram, and CrossMap, primarily used for POI detection or land use, with few combining structured data and tag embeddings for location representation. | 6.06 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> We will refer to our model as EGEL (Embedding GEographic Locations), and will consider the following variants. EGEL-Tags only uses the information from the Flickr tags (i.e. component INLINEFORM0 ), without using any negative examples and without feature selection. EGEL-Tags+NS is similar to EGEL-Tags but with the addition of negative examples. EGEL-KL(Tags+NS) additionally considers term selection. EGEL-All is our full method, i.e. it additionally uses the structured information. We also consider the following baselines. BOW-Tags represents locations using a bag-of-words representation, using the same tag weighting as the embedding model. BOW-KL(Tags) uses the same representation but after term selection, using the same KL-based method as the embedding model. BOW-All combines the bag-of-words representation with the structured information, encoded as proposed in BIBREF7 . GloVe uses the objective from the original GloVe model for learning location vectors, i.e. this variant differs from EGEL-Tags in that instead of INLINEFORM1 we use the number of co-occurrences of tag INLINEFORM2 near location INLINEFORM3 , measured as INLINEFORM4 .


</details>

<a name="q-3f3d64d45cd4761fa7a9da94fbc4c41b27f3a7b856117638"></a>

### what dataset is used in this paper?

Question ID `3f3d64d45cd4761fa7a9da94fbc4c41b27f3a7b856117638`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

-  the same datasets as BIBREF7
- same datasets as BIBREF7

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Flickr tags, structured environmental datasets (e.g., climate features, land cover, soil types), and scientific datasets such as Natura 2000, ScenicOrNot, and CORINE. | 15.38 |
| Recent text | Flickr tags, Natura 2000, SoilGrids, CORINE land cover, ScenicOrNot, and climate data. | 0.00 |
| Bullet notebook | Unanswerable | 0.00 |
| JSON notebook | Unanswerable | 0.00 |
| No context | unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · text

> There is a wide variety of structured data that can be used to describe locations. In this work, we have restricted ourselves to the same datasets as BIBREF7 . These include nine (real-valued) numerical features, which are latitude, longitude, elevation, population, and five climate related features (avg. temperature, avg. precipitation, avg. solar radiation, avg. wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.

**Annotation 2** · text

> Predicting the distribution of 100 species across Europe, using the European network of nature protected sites Natura 2000 dataset as ground truth. For each of these species, a binary classification problem is considered. The set of locations INLINEFORM0 is defined as the 26,425 distinct sites occurring in the dataset.

> There is a wide variety of structured data that can be used to describe locations. In this work, we have restricted ourselves to the same datasets as BIBREF7 . These include nine (real-valued) numerical features, which are latitude, longitude, elevation, population, and five climate related features (avg. temperature, avg. precipitation, avg. solar radiation, avg. wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.

> Predicting people's subjective opinions of landscape beauty in Britain, using the crowdsourced dataset from the ScenicOrNot website as ground truth. The set INLINEFORM0 is chosen as the set of locations of 191 605 rated locations from the ScenicOrNot dataset for which at least one georeferenced Flickr photo exists within a 1 km radius.


</details>

## Full article

The 4 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](7e6f6262aadebe.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 4</summary>

> Introduction
> Users of photo-sharing websites such as Flickr often provide short textual descriptions in the form of tags to help others find the images. With the availability of GPS systems in current electronic devices such as smartphones, latitude and longitude coordinates are nowadays commonly made available as well. The tags associated with such georeferenced photos often describe the location where these photos were taken, and Flickr can thus be regarded as a source of environmental information. The use of Flickr for modelling urban environments has already received considerable attention. For instance, various approaches have been proposed for modelling urban regions BIBREF0 , and for identifying points-of-interest BIBREF1 and itineraries BIBREF2 , BIBREF3 . However, the usefulness of Flickr for characterizing the natural environment, which is the focus of this paper, is less well-understood.
> Many recent studies have highlighted that Flickr tags capture valuable ecological information, which can be used as a complementary source to more traditional sources. To date, however, ecologists have mostly used social media to conduct manual evaluations of image content with little automated exploitation of the associated tags BIBREF4 , BIBREF5 , BIBREF6 . One recent exception is BIBREF7 , where bag-of-words representations derived from Flickr tags were found to give promising result for predicting a range of different environemental phenomena.
> Our main hypothesis in this paper is that by using vector space embeddings instead of bag-of-words representations, the ecological information which is implicitly captured by Flickr tags can be utilized in a more effective way. Vector space embeddings are representations in which the objects from a given domain are encoded using relatively low-dimensional vectors. They have proven useful in natural language processing, especially for encoding word meaning BIBREF8 , BIBREF9 , and in machine learning more generally. In this paper, we are interested in the use of such representations for modelling geographic locations. Our main motivation for using vector space embeddings is that they allow us to integrate the textual information we get from Flickr with available structured information in a very natural way. To this end, we rely on an adaptation of the GloVe word embedding model BIBREF9 , but rather than learning word vectors, we learn vectors representing locations. Similar to how the representation of a word in GloVe is determined by the context words surrounding it, the representation of a location in our model is determined by the tags of the photos that have been taken near that location. To incorporate numerical features from structured environmental datasets (e.g. average temperature), we associate with each such feature a linear mapping that can be used to predict that feature from a given location vector. This is inspired by the fact that salient properties of a given domain can often be modelled as directions in vector space embeddings BIBREF10 , BIBREF11 , BIBREF12 . Finally, evidence from categorical datasets (e.g. land cover types) is taken into account by requiring that locations belonging to the same category are represented using similar vectors, similar to how semantic types are sometimes modelled in the context of knowledge graph embedding BIBREF13 .
> While our point-of-departure is a standard word embedding model, we found that the off-the-shelf GloVe model performed surprisingly poorly, meaning that a number of modifications are needed to achieve good results. Our main findings are as follows. First, given that the number of tags associated with a given location can be quite small, it is important to apply some kind of spatial smoothing, i.e. the importance of a given tag for a given location should not only depend on the occurrences of the tag at that location, but also on its occurrences at nearby locations. To this end, we use a formulation which is based on spatially smoothed version of pointwise mutual information. Second, given the wide diversity in the kind of information that is covered by Flickr tags, we find that term selection is in some cases critical to obtain vector spaces that capture the relevant aspects of geographic locations. For instance, many tags on Flickr refer to photography related terms, which we would normally not want to affect the vector representation of a given location. Finally, even with these modifications, vector space embeddings learned from Flickr tags alone are sometimes outperformed by bag-of-words representations. However, our vector space embeddings lead to substantially better predictions in cases where structured (scientific) information is also taken into account. In this sense, the main value of using vector space embeddings in this context is not so much about abstracting away from specific tag usages, but rather about the fact that such representations allow us to integrate numerical and categorical features in a much more natural way than is possible with bag-of-words representations.
> The remainder of this paper is organized as follows. In the next section, we provide a discussion of existing work. Section SECREF3 then presents our model for embedding geographic locations from Flickr tags and structured data. Next, in Section SECREF4 we provide a detailed discussion about the experimental results. Finally, Section SECREF5 summarizes our conclusions.
> Vector space embeddings
> The use of low-dimensional vector space embeddings for representing objects has already proven effective in a large number of applications, including natural language processing (NLP), image processing, and pattern recognition. In the context of NLP, the most prominent example is that of word embeddings, which represent word meaning using vectors of typically around 300 dimensions. A large number of different methods for learning such word embeddings have already been proposed, including Skip-gram and the Continuous Bag-of-Words (CBOW) model BIBREF8 , GloVe BIBREF9 , and fastText BIBREF14 . They have been applied effectively in many downstream NLP tasks such as sentiment analysis BIBREF15 , part of speech tagging BIBREF16 , BIBREF17 , and text classification BIBREF18 , BIBREF19 . The model we consider in this paper builds on GloVe, which was designed to capture linear regularities of word-word co-occurrence. In GloVe, there are two word vectors INLINEFORM0 and INLINEFORM1 for each word in the vocabulary, which are learned by minimizing the following objective: DISPLAYFORM0
> where INLINEFORM0 is the number of times that word INLINEFORM1 appears in the context of word INLINEFORM2 , INLINEFORM3 is the vocabulary size, INLINEFORM4 is the target word bias, INLINEFORM5 is the context word bias. The weighting function INLINEFORM6 is used to limit the impact of rare terms. It is defined as 1 if INLINEFORM7 and as INLINEFORM8 otherwise, where INLINEFORM9 is usually fixed to 100 and INLINEFORM10 to 0.75. Intuitively, the target word vectors INLINEFORM11 correspond to the actual word representations which we would like to find, while the context word vectors INLINEFORM12 model how occurrences of INLINEFORM13 in the context of a given word INLINEFORM14 affect the representation of this latter word. In this paper we will use a similar model, which will however be aimed at learning location vectors instead of the target word vectors.
> Beyond word embeddings, various methods have been proposed for learning vector space representations from structured data such as knowledge graphs BIBREF20 , BIBREF21 , BIBREF22 , social networks BIBREF23 , BIBREF24 and taxonomies BIBREF25 , BIBREF26 . The idea of combining a word embedding model with structured information has also been explored by several authors, for example to improve the word embeddings based on information coming from knowledge graphs BIBREF27 , BIBREF28 . Along similar lines, various lexicons have been used to obtain word embeddings that are better suited at modelling sentiment BIBREF15 and antonymy BIBREF29 , among others. The method proposed by BIBREF30 imposes the condition that words that belong to the same semantic category are closer together than words from different categories, which is somewhat similar in spirit to how we will model categorical datasets in our model.
> Embeddings for geographic information
> The problem of representing geographic locations using embeddings has also attracted some attention. An early example is BIBREF31 , which used principal component analysis and stacked autoencoders to learn low-dimensional vector representations of city neighbourhoods based on census data. They use these representations to predict attributes such as crime, which is not included in the given census data, and find that in most of the considered evaluation tasks, the low-dimensional vector representations lead to more faithful predictions than the original high-dimensional census data.
> Some existing works combine word embedding models with geographic coordinates. For example, in BIBREF32 an approach is proposed to learn word embeddings based on the assumption that words which tend to be used in the same geographic locations are likely to be similar. Note that their aim is dual to our aim in this paper: while they use geographic location to learn word vectors, we use textual descriptions to learn vectors representing geographic locations.
> Several methods also use word embedding models to learn representations of Points-of-Interest (POIs) that can be used for predicting user visits BIBREF33 , BIBREF34 , BIBREF35 . These works use the machinery of existing word embedding models to learn POI representations, intuitively by letting sequences of POI visits by a user play the role of sequences of words in a sentence. In other words, despite the use of word embedding models, many of these approaches do not actually consider any textual information. For example, in BIBREF34 the Skip-gram model is utilized to create a global pattern of users' POIs. Each location was treated as a word and the other locations visited before or after were treated as context words. They then use a pair-wise ranking loss BIBREF36 which takes into account the user's location visit frequency to personalize the location recommendations. The methods of BIBREF34 were extended in BIBREF35 to use a temporal embedding and to

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 4</summary>

> take more account of geographic context, in particular the distances between preferred and non-preferred neighboring POIs, to create a “geographically hierarchical pairwise preference ranking model”. Similarly, in BIBREF37 the CBOW model was trained with POI data. They ordered POIs spatially within the traffic-based zones of urban areas. The ordering was used to generate characteristic vectors of POI types. Zone vectors represented by averaging the vectors of the POIs contained in them, were then used as features to predict land use types. In the CrossMap method BIBREF38 they learned embeddings for spatio-temporal hotspots obtained from social media data of locations, times and text. In one form of embedding, intended to enable reconstruction of records, neighbourhood relations in space and time were encoded by averaging hotspots in a target location's spatial and temporal neighborhoods. They also proposed a graph-based embedding method with nodes of location, time and text. The concatenation of the location, time and text vectors were then used as features to predict peoples' activities in urban environments. Finally, in BIBREF39 , a method is proposed that uses the Skip-gram model to represent POI types, based on the intuition that the vector representing a given POI type should be predictive of the POI types that found near places of that type.
> Our work is different from these studies, as our focus is on representing locations based on a given text description of that location (in the form of Flickr tags), along with numerical and categorical features from scientific datasets.
> Analyzing Flickr tags
> Many studies have focused on analyzing Flickr tags to extract useful information in domains such as linguistics BIBREF40 , geography BIBREF0 , BIBREF41 , and ecology BIBREF42 , BIBREF7 , BIBREF43 . Most closely related to our work, BIBREF7 found that the tags of georeferenced Flickr photos can effectively supplement traditional scientific environmental data in tasks such as predicting climate features, land cover, species occurrence, and human assessments of scenicness. To encode locations, they simply combine a bag-of-words representation of geographically nearby tags with a feature vector that encodes associated structured scientific data. They found that the predictive value of Flickr tags is roughly on a par with that of the scientific datasets, and that combining both types of information leads to significantly better results than using either of them alone. As we show in this paper, however, their straightforward way of combining both information sources, by concatenating the two types of feature vectors, is far from optimal.
> Despite the proven importance of Flickr tags, the problem of embedding Flickr tags has so far received very limited attention. To the best of our knowledge, BIBREF44 is the only work that generated embeddings for Flickr tags. However, their focus was on learning embeddings that capture word meaning (being evaluated on word similarity tasks), whereas we use such embeddings as part of our method for representing locations.
> Model Description
> In this section, we introduce our embedding model, which combines Flickr tags and structured scientific information to represent a set of locations INLINEFORM0 . The proposed model has the following form: DISPLAYFORM0
> where INLINEFORM0 and INLINEFORM1 are parameters to control the importance of each component in the model. Component INLINEFORM2 will be used to constrain the representation of the locations based on their textual description (i.e. Flickr tags), INLINEFORM3 will be used to constrain the representation of the locations based on their numerical features, and INLINEFORM4 will impose the constraint that locations belonging to the same category should be close together in the space. We will discuss each of these components in more detail in the following sections.
> Tag Based Location Embedding
> Many of the tags associated with Flickr photos describe characteristics of the places where these photos were taken BIBREF45 , BIBREF46 , BIBREF47 . For example, tags may correspond to place names (e.g. Brussels, England, Scandinavia), landmarks (e.g. Eiffel Tower, Empire State Building) or land cover types (e.g. mountain, forest, beach). To allow us to build location models using such tags, we collected the tags and meta-data of 70 million Flickr photos with coordinates in Europe (which is the region our experiments will focus on), all of which were uploaded to Flickr before the end of September 2015. In this section we first explain how tags can be weighted to obtain bag-of-words representations of locations from Flickr. Subsequently we describe a tag selection method, which will allow us to specialize the embedding depending on which aspects of the considered locations are of interest, after which we discuss the actual embedding model.
> Tag weighting. Let INLINEFORM0 be a set of geographic locations, each characterized by latitude and longitude coordinates. To generate a bag-of-words representation of a given location, we have to weight the relevance of each tag to that location. To this end, we have followed the weighting scheme from BIBREF7 , which combines a Gaussian kernel (to model spatial proximity) with Positive Pointwise Mutual Information (PPMI) BIBREF48 , BIBREF49 .
> Let us write INLINEFORM0 for the set of users who have assigned tag INLINEFORM1 to a photo with coordinates near INLINEFORM2 . To assess how relevant INLINEFORM3 is to the location INLINEFORM4 , the number of times INLINEFORM5 occurs in photos near INLINEFORM6 is clearly an important criterion. However, rather than simply counting the number of occurrences within some fixed radius, we use a Gaussian kernel to weight the tag occurrences according to their distance from that location: INLINEFORM7
> where the threshold INLINEFORM0 is assumed to be fixed, INLINEFORM1 is the location of a Flickr photo, INLINEFORM2 is the Haversine distance, and we will assume that the bandwidth parameter INLINEFORM3 is set to INLINEFORM4 . A tag occurrence is counted only once for all photos by the same user at the same location, which is important to reduce the impact of bulk uploading. The value INLINEFORM5 reflects how frequent tag INLINEFORM6 is near location INLINEFORM7 , but it does not yet take into account the total number of tag occurrences near INLINEFORM8 , nor how popular the tag INLINEFORM9 is overall. To measure how strongly tag INLINEFORM10 is associated with location INLINEFORM11 , we use PPMI, which is a commonly used measure of association in natural language processing. However, rather than estimating PPMI scores from term frequencies, we will use the INLINEFORM12 values instead: INLINEFORM13
> where: INLINEFORM0
> with INLINEFORM0 the set of all tags, and INLINEFORM1 the set of locations.
> Tag selection. Inspired by BIBREF50 , we use a term selection method in order to focus on the tags that are most important for the tasks that we want to consider and reduce the impact of tags that might relate only to a given individual or a group of users. In particular, we obtained good results with a method based on Kullback-Leibler (KL) divergence, which is based on BIBREF51 . Let INLINEFORM0 be a set of (mutually exclusive) properties of locations in which we are interested (e.g. land cover categories). For the ease of presentation, we will identify INLINEFORM1 with the set of locations that have the corresponding property. Then, we select tags from INLINEFORM2 that maximize the following score: INLINEFORM3
> where INLINEFORM0 is the probability that a photo with tag INLINEFORM1 has a location near INLINEFORM2 and INLINEFORM3 is the probability that an arbitrary tag occurrence is assigned to a photo near a location in INLINEFORM4 . Since INLINEFORM5 often has to be estimated from a small number of tag occurrences, it is estimated using Bayesian smoothing: INLINEFORM6
> where INLINEFORM0 is a parameter controlling the amount of smoothing, which will be tuned in the experiments. On the other hand, for INLINEFORM1 we can simply use a maximum likelihood estimation: INLINEFORM2
> Location embedding. We now want to find a vector INLINEFORM0 for each location INLINEFORM1 such that similar locations are represented using similar vectors. To achieve this, we use a close variant of the GloVe model, where tag occurrences are treated as context words of geographic locations. In particular, with each location INLINEFORM2 we associate a vector INLINEFORM3 and with each tag INLINEFORM4 we associate a vector INLINEFORM5 and a bias term INLINEFORM6 , and consider the following objective (which in our full model ( EQREF7 ) will be combined with components that are derived from the structured information): INLINEFORM7
> Note how tags play the role of the context words in the GloVe model, while instead of learning target word vectors we now learn location vectors. In contrast to GloVe, our objective does not directly refer to co-occurrence statistics, but instead uses the INLINEFORM0 scores. One important consequence of this is that we can also consider pairs INLINEFORM1 for which INLINEFORM2 does not occur in INLINEFORM3 at all; such pairs are usually called negative examples. While they cannot be used in the standard GloVe model, some authors have already reported that introducing negative examples in variants of GloVe can lead to an improvement BIBREF52 . In practice, evaluating the full objective above would not be computationally feasible, as we may need to consider millions of locations and millions of tags. Therefore, rather than considering all tags in INLINEFORM4 for the inner summation, we only consider those tags that appear at least once near location INLINEFORM5 together with a sample of negative examples.
> Structured Environmental Data
> There is a wide variety of structured data that can be used to describe locations. In this work, we have restricted ourselves to the same datasets as BIBREF7 . These include nine (real-valued) numerical features, which are latitude, longitude, elevation, population, and five climate related

</details>

<a name="source-3"></a>

<details><summary>Source passage 3 of 4</summary>

> features (avg. temperature, avg. precipitation, avg. solar radiation, avg. wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.
> Numerical features. Numerical features can be treated similarly to the tag occurrences, i.e. we will assume that the value of a given numerical feature can be predicted from the location vectors using a linear mapping. In particular, for each numerical feature INLINEFORM0 we consider a vector INLINEFORM1 and a bias term INLINEFORM2 , and the following objective: INLINEFORM3
> where we write INLINEFORM0 for set of all numerical features and INLINEFORM1 is the value of feature INLINEFORM2 for location INLINEFORM3 , after z-score normalization.
> Categorical features. To take into account the categorical features, we impose the constraint that locations belonging to the same category should be close together in the space. To formalize this, we represent each category type INLINEFORM0 as a vector INLINEFORM1 , and consider the following objective: INLINEFORM2
> Evaluation Tasks
> We will use the method from BIBREF7 as our main baseline. This will allow us to directly evaluate the effectiveness of embeddings for the considered problem, since we have used the same structured datasets and same tag weighting scheme. For this reason, we will also follow their evaluation methodology. In particular, we will consider three evaluation tasks:
> Predicting the distribution of 100 species across Europe, using the European network of nature protected sites Natura 2000 dataset as ground truth. For each of these species, a binary classification problem is considered. The set of locations INLINEFORM0 is defined as the 26,425 distinct sites occurring in the dataset.
> Predicting soil type, again each time treating the task as a binary classification problem, using the same set of locations INLINEFORM0 as in the species distribution experiments. For these experiments, none of the soil type features are used for generating the embeddings.
> Predicting CORINE land cover classes at levels 1, 2 and level 3, each time treating the task as a binary classification problem, using the same set of locations INLINEFORM0 as in the species distribution experiments. For these experiments, none of the CORINE features are used for generating the embeddings.
> In addition, we will also consider the following regression tasks:
> Predicting 5 climate related features: the average precipitation, temperature, solar radiation, water vapor pressure, and wind speed. We again use the same set of locations INLINEFORM0 as for species distribution in this experiment. None of the climate features is used for constructing the embeddings for this experiment.
> Predicting people's subjective opinions of landscape beauty in Britain, using the crowdsourced dataset from the ScenicOrNot website as ground truth. The set INLINEFORM0 is chosen as the set of locations of 191 605 rated locations from the ScenicOrNot dataset for which at least one georeferenced Flickr photo exists within a 1 km radius.
> Experimental Setup
> In all experiments, we use Support Vector Machines (SVMs) for classification problems and Support Vector Regression (SVR) for regression problems to make predictions from our representations of geographic locations. In both cases, we used the SVM INLINEFORM0 implementation BIBREF53 . For each experiment, the set of locations INLINEFORM1 was split into two-thirds for training, one-sixth for testing, and one-sixth for tuning the parameters. All embedding models are learned with Adagrad using 30 iterations. The number of dimensions is chosen for each experiment from INLINEFORM2 based on the tuning data. For the parameters of our model in Equation EQREF7 , we considered values of INLINEFORM3 from {0.1, 0.01, 0.001, 0.0001} and values of INLINEFORM4 from {1, 10, 100, 1000, 10 000, 100 000}. To compute KL divergence, we need to determine a set of classes INLINEFORM5 for each experiment. For classification problems, we can simply consider the given categories, but for the regression problems we need to define such classes by discretizing the numerical values. For the scenicness experiments, we considered scores 3 and 7 as cut-off points, leading to three classes (i.e. less than 3, between 3 and 7, and above 7). Similarly, for each climate related features, we consider two cut-off values for discretization: 5 and 15 for average temperature, 50 and 100 for average precipitation, 10 000 and 17 000 for average solar radiation, 0.7 and 1 for average water vapor pressure, and 3 and 5 for wind speed. The smoothing parameter INLINEFORM6 was selected among INLINEFORM7 based on the tuning data. In all experiments where term selection is used, we select the top 100 000 tags. We fixed the radius INLINEFORM8 at 1km when counting the number of tag occurrences. Finally, we set the number of negative examples as 10 times the number of positive examples for each location, but with a cap at 1000 negative examples in each region for computational reasons. We tune all parameters with respect to the F1 score for the classification tasks, and Spearman INLINEFORM9 for the regression tasks.
> Variants and Baseline Methods
> We will refer to our model as EGEL (Embedding GEographic Locations), and will consider the following variants. EGEL-Tags only uses the information from the Flickr tags (i.e. component INLINEFORM0 ), without using any negative examples and without feature selection. EGEL-Tags+NS is similar to EGEL-Tags but with the addition of negative examples. EGEL-KL(Tags+NS) additionally considers term selection. EGEL-All is our full method, i.e. it additionally uses the structured information. We also consider the following baselines. BOW-Tags represents locations using a bag-of-words representation, using the same tag weighting as the embedding model. BOW-KL(Tags) uses the same representation but after term selection, using the same KL-based method as the embedding model. BOW-All combines the bag-of-words representation with the structured information, encoded as proposed in BIBREF7 . GloVe uses the objective from the original GloVe model for learning location vectors, i.e. this variant differs from EGEL-Tags in that instead of INLINEFORM1 we use the number of co-occurrences of tag INLINEFORM2 near location INLINEFORM3 , measured as INLINEFORM4 .
> Results and Discussion
> We present our results for the binary classification tasks in Tables TABREF23 – TABREF24 in terms of average precision, average recall and macro average F1 score. The results of the regression tasks are reported in Tables TABREF25 and TABREF29 in terms of the mean absolute error between the predicted and actual scores, as well as the Spearman INLINEFORM0 correlation between the rankings induced by both sets of scores. It can be clearly seen from the results that our proposed method (EGEL-All) can effectively integrate Flickr tags with the available structured information. It outperforms the baselines for all the considered tasks. Furthermore, note that the PPMI-based weighting in EGEL-Tags consistently outperforms GloVe and that both the addition of negative examples and term selection lead to further improvements. The use of term selection leads to particularly substantial improvements for the regression problems.
> While our experimental results confirm the usefulness of embeddings for predicting environmental features, this is only consistently the case for the variants that use both the tags and the structured datasets. In particular, comparing BOW-Tags with EGEL-Tags, we sometimes see that the former achieves the best results. While this might seem surprising, it is in accordance with the findings in BIBREF54 , BIBREF38 , among others, where it was also found that bag-of-words representations can sometimes lead to surprisingly effective baselines. Interestingly, we note that in all cases where EGEL-KL(Tags+NS) performs worse than BOW-Tags, we also find that BOW-KL(Tags) performs worse than BOW-Tags. This suggests that for these tasks there is a very large variation in the kind of tags that can inform the prediction model, possibly including e.g. user-specific tags. Some of the information captured by such highly specific but rare tags is likely to be lost in the embedding.
> To further analyze the difference in performance between BoW representations and embeddings, Figure TABREF29 compares the performance of the GloVe model with the bag-of-words model for predicting place scenicness, as a function of the number of tag occurrences at the considered locations. What is clearly noticeable in Figure TABREF29 is that GloVe performs better than the bag-of-words model for large corpora and worse for smaller corpora. This issue has been alleviated in our embedding method by the addition of negative examples.
>  Conclusions
> In this paper, we have proposed a model to learn geographic location embeddings using Flickr tags, numerical environmental features, and categorical information. The experimental results show that our model can integrate Flickr tags with structured information in a more effective way than existing methods, leading to substantial improvements over baseline methods on various prediction tasks about the natural environment.
> Acknowledgments
> Shelan Jeawak has been sponsored by HCED Iraq. Steven

</details>

<a name="source-4"></a>

<details><summary>Source passage 4 of 4</summary>

> Schockaert has been supported by ERC Starting Grant 637277.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

>  wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.
> Numerical features. Numerical features can be treated similarly to the tag occurrences, i.e. we will assume that the value of a given numerical feature can be predicted from the location vectors using a linear mapping. In particular, for each numerical feature INLINEFORM0 we consider a vector INLINEFORM1 and a bias term INLINEFORM2 , and the following objective: INLINEFORM3
> where we write INLINEFORM0 for set of all numerical features and INLINEFORM1 is the value of feature INLINEFORM2 for location INLINEFORM3 , after z-score normalization.
> Categorical features. To take into account the categorical features, we impose the constraint that locations belonging to the same category should be close together in the space. To formalize this, we represent each category type INLINEFORM0 as a vector INLINEFORM1 , and consider the following objective: INLINEFORM2
> Evaluation Tasks
> We will use the method from BIBREF7 as our main baseline. This will allow us to directly evaluate the effectiveness of embeddings for the considered problem, since we have used the same structured datasets and same tag weighting scheme. For this reason, we will also follow their evaluation methodology. In particular, we will consider three evaluation tasks:
> Predicting the distribution of 100 species across Europe, using the European network of nature protected sites Natura 2000 dataset as ground truth. For each of these species, a binary classification problem is considered. The set of locations INLINEFORM0 is defined as the 26,425 distinct sites occurring in the dataset.
> Predicting soil type, again each time treating the task as a binary classification problem, using the same set of locations INLINEFORM0 as in the species distribution experiments. For these experiments, none of the soil type features are used for generating the embeddings.
> Predicting CORINE land cover classes at levels 1, 2 and level 3, each time treating the task as a binary classification problem, using the same set of locations INLINEFORM0 as in the species distribution experiments. For these experiments, none of the CORINE features are used for generating the embeddings.
> In addition, we will also consider the following regression tasks:
> Predicting 5 climate related features: the average precipitation, temperature, solar radiation, water vapor pressure, and wind speed. We again use the same set of locations INLINEFORM0 as for species distribution in this experiment. None of the climate features is used for constructing the embeddings for this experiment.
> Predicting people's subjective opinions of landscape beauty in Britain, using the crowdsourced dataset from the ScenicOrNot website as ground truth. The set INLINEFORM0 is chosen as the set of locations of 191 605 rated locations from the ScenicOrNot dataset for which at least one georeferenced Flickr photo exists within a 1 km radius.
> Experimental Setup
> In all experiments, we use Support Vector Machines (SVMs) for classification problems and Support Vector Regression (SVR) for regression problems to make predictions from our representations of geographic locations. In both cases, we used the SVM INLINEFORM0 implementation BIBREF53 . For each experiment, the set of locations INLINEFORM1 was split into two-thirds for training, one-sixth for testing, and one-sixth for tuning the parameters. All embedding models are learned with Adagrad using 30 iterations. The number of dimensions is chosen for each experiment from INLINEFORM2 based on the tuning data. For the parameters of our model in Equation EQREF7 , we considered values of INLINEFORM3 from {0.1, 0.01, 0.001, 0.0001} and values of INLINEFORM4 from {1, 10, 100, 1000, 10 000, 100 000}. To compute KL divergence, we need to determine a set of classes INLINEFORM5 for each experiment. For classification problems, we can simply consider the given categories, but for the regression problems we need to define such classes by discretizing the numerical values. For the scenicness experiments, we considered scores 3 and 7 as cut-off points, leading to three classes (i.e. less than 3, between 3 and 7, and above 7). Similarly, for each climate related features, we consider two cut-off values for discretization: 5 and 15 for average temperature, 50 and 100 for average precipitation, 10 000 and 17 000 for average solar radiation, 0.7 and 1 for average water vapor pressure, and 3 and 5 for wind speed. The smoothing parameter INLINEFORM6 was selected among INLINEFORM7 based on the tuning data. In all experiments where term selection is used, we select the top 100 000 tags. We fixed the radius INLINEFORM8 at 1km when counting the number of tag occurrences. Finally, we set the number of negative examples as 10 times the number of positive examples for each location, but with a cap at 1000 negative examples in each region for computational reasons. We tune all parameters with respect to the F1 score for the classification tasks, and Spearman INLINEFORM9 for the regression tasks.
> Variants and Baseline Methods
> We will refer to our model as EGEL (Embedding GEographic Locations), and will consider the following variants. EGEL-Tags only uses the information from the Flickr tags (i.e. component INLINEFORM0 ), without using any negative examples and without feature selection. EGEL-Tags+NS is similar to EGEL-Tags but with the addition of negative examples. EGEL-KL(Tags+NS) additionally considers term selection. EGEL-All is our full method, i.e. it additionally uses the structured information. We also consider the following baselines. BOW-Tags represents locations using a bag-of-words representation, using the same tag weighting as the embedding model. BOW-KL(Tags) uses the same representation but after term selection, using the same KL-based method as the embedding model. BOW-All combines the bag-of-words representation with the structured information, encoded as proposed in BIBREF7 . GloVe uses the objective from the original GloVe model for learning location vectors, i.e. this variant differs from EGEL-Tags in that instead of INLINEFORM1 we use the number of co-occurrences of tag INLINEFORM2 near location INLINEFORM3 , measured as INLINEFORM4 .
> Results and Discussion
> We present our results for the binary classification tasks in Tables TABREF23 – TABREF24 in terms of average precision, average recall and macro average F1 score. The results of the regression tasks are reported in Tables TABREF25 and TABREF29 in terms of the mean absolute error between the predicted and actual scores, as well as the Spearman INLINEFORM0 correlation between the rankings induced by both sets of scores. It can be clearly seen from the results that our proposed method (EGEL-All) can effectively integrate Flickr tags with the available structured information. It outperforms the baselines for all the considered tasks. Furthermore, note that the PPMI-based weighting in EGEL-Tags consistently outperforms GloVe and that both the addition of negative examples and term selection lead to further improvements. The use of term selection leads to particularly substantial improvements for the regression problems.
> While our experimental results confirm the usefulness of embeddings for predicting environmental features, this is only consistently the case for the variants that use both the tags and the structured datasets. In particular, comparing BOW-Tags with EGEL-Tags, we sometimes see that the former achieves the best results. While this might seem surprising, it is in accordance with the findings in BIBREF54 , BIBREF38 , among others, where it was also found that bag-of-words representations can sometimes lead to surprisingly effective baselines. Interestingly, we note that in all cases where EGEL-KL(Tags+NS) performs worse than BOW-Tags, we also find that BOW-KL(Tags) performs worse than BOW-Tags. This suggests that for these tasks there is a very large variation in the kind of tags that can inform the prediction model, possibly including e.g. user-specific tags. Some of the information captured by such highly specific but rare tags is likely to be lost in the embedding.
> To further analyze the difference in performance between BoW representations and embeddings, Figure TABREF29 compares the performance of the GloVe model with the bag-of-words model for predicting place scenicness, as a function of the number of tag occurrences at the considered locations. What is clearly noticeable in Figure TABREF29 is that GloVe performs better than the bag-of-words model for large corpora and worse for smaller corpora. This issue has been alleviated in our embedding method by the addition of negative examples.
>  Conclusions
> In this paper, we have proposed a model to learn geographic location embeddings using Flickr tags, numerical environmental features, and categorical information. The experimental results show that our model can integrate Flickr tags with structured information in a more effective way than existing methods, leading to substantial improvements over baseline methods on various prediction tasks about the natural environment.
> Acknowledgments
> Shelan Jeawak has been sponsored by HCED Iraq. Steven Schockaert has been supported by ERC Starting Grant 637277.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 4

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 425 stored tokens · 0 repairs · accepted</summary>

> - Flickr tags + GPS data = source of environmental info for urban and natural environments
> - Flickr used for: modeling urban regions, identifying points-of-interest, itineraries
> - Ecological use of Flickr is underexplored; most studies rely on manual image evaluation
> - Recent work (BIBREF7) shows bag-of-words from tags can predict environmental phenomena
> - Main hypothesis: vector space embeddings &gt; bag-of-words for ecological modeling
> - Vector space embeddings: low-dimensional vectors representing geographic locations
> - Inspired by GloVe: location vectors learned from tags in context (like word co-occurrence)
> - Location vector = aggregated from tags near that point; spatial smoothing applied
> - Spatial smoothing: tag importance based on local + nearby tag occurrences (via pointwise mutual info)
> - Term selection critical: photography-related tags (e.g., "lens", "photo") filtered out
> - Structured data integration:
>   - Numerical features (e.g., temperature) → linear mappings from location vectors
>   - Categorical features (e.g., land cover) → location vectors for same category are similar
> - GloVe off-the-shelf model performs poorly on location embeddings → requires modifications
> - Key findings:
>   - Tag scarcity → spatial smoothing essential
>   - Term selection → affects relevance of learned embeddings
>   - Tag-only embeddings sometimes outperformed by bag-of-words
>   - But: when structured data is included, vector embeddings yield better predictions
> - Core value: embeddings enable natural integration of numerical and categorical features
> - Related work:
>   - Word embeddings (GloVe, Skip-gram, CBOW) used in NLP and pattern recognition
>   - Location embeddings via PCA/autoencoders (e.g., BIBREF31) for crime prediction
>   - POI embeddings via Skip-gram (e.g., BIBREF34) using visit sequences, no textual input
> - Model differs: uses tags to learn location vectors, not location to learn word vectors
> - Inspired by knowledge graph embeddings: semantic categories → similar vectors

</details>

<details><summary>JSON notebook · 246 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "application": "Embeddings enable more accurate predictions of environmental phenomena by combining tags with scientific datasets.",
  "comparison_to_glove": "Off-the-shelf GloVe performs poorly; modifications like spatial smoothing and term selection are essential.",
  "key_idea": "Location vectors are learned from Flickr tags via a spatially smoothed pointwise mutual information model, inspired by GloVe but adapted for geographic contexts.",
  "main_hypothesis": "Vector space embeddings improve ecological modeling from Flickr tags by integrating textual and structured environmental data more naturally than bag-of-words.",
  "model_advantage": "While raw tag embeddings sometimes underperform bag-of-words, they outperform in cases with structured data due to better integration of numerical and categorical features.",
  "related_work": "Existing methods use Flickr for POI detection, itineraries, or urban modeling; few focus on natural environments or structured data fusion.",
  "spatial_smoothing": "Tag importance for a location is adjusted using nearby locations' tag occurrences to handle sparse tag data.",
  "structured_data_integration": "Numerical features (e.g., temperature) and categorical features (e.g., land cover) are modeled as linear mappings and semantic constraints, respectively.",
  "term_selection": "Filtering out photography-related tags is critical to avoid irrelevant information in location vectors."
}
~~~~

</details>

### Update 2 of 4

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 418 stored tokens · 0 repairs · accepted</summary>

> - Flickr tags + GPS = source of environmental data for urban and natural environments
> - Tags describe place characteristics: names, landmarks, land cover (e.g., forest, beach)
> - Tag weighting: combines Gaussian kernel (spatial proximity) + PPMI (association strength)
> - Only tags near location are weighted; user bulk uploads filtered (one per user/location)
> - Tag selection via KL divergence: maximizes relevance to target properties (e.g., land cover)
> - Filters out photography-related tags (e.g., "lens", "photo") to improve ecological relevance
> - Tag-based location embedding: modified GloVe model where tags are context, locations are targets
> - Learn location vectors from tag co-occurrence; includes negative examples for better contrast
> - Spatial smoothing essential due to tag scarcity; improves robustness and generalization
> - Structured data integration:
>   - Numerical features (e.g., elevation, temperature) → linearly mapped to location vectors
>   - Categorical features (e.g., land cover) → locations of same type have similar vectors
> - Tag-only embeddings sometimes outperformed by bag-of-words; better with structured data
> - Core advantage: embeddings unify textual (tags) and structured (numerical/categorical) features
> - Unlike prior work:
>   - Not trained on POI sequences or traffic zones
>   - Not focused on word similarity or temporal hotspots
>   - Not based on Skip-gram or CBOW for POI types
>   - Focus: location representation from tags + scientific data
> - Model combines:
>   - Tag-based embedding (location vectors from tag context)
>   - Numerical feature mapping
>   - Category constraint (same land cover → similar vectors)
> - Outperforms simple concatenation of tag bag-of-words and structured data
> - Enables natural integration of textual and scientific data for ecological modeling
> - Key innovation: uses tags to learn location semantics, not location to learn tags
> - Inspired by knowledge graphs: semantic categories → similar vectors in embedding space

</details>

<details><summary>JSON notebook · 368 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "application": "Embeddings improve ecological modeling by fusing Flickr tags with structured environmental data, outperforming simple concatenation.",
  "comparison_to_glove": "GloVe variants are adapted for geographic contexts; spatial smoothing and negative examples enhance tag-to-location mapping.",
  "differentiation": "Our work uniquely combines Flickr tag embeddings with structured environmental data to represent locations, avoiding simplistic concatenation and focusing on semantic and spatial coherence.",
  "geographic_hierarchy": "Unlike prior POI embedding methods (e.g., CBOW, Skip-gram, CrossMap), our model focuses on location representation from text tags, not spatial ordering or activity prediction.",
  "key_idea": "Location vectors are learned from Flickr tags using a spatially smoothed PPMI model, with tag relevance weighted by proximity and association, enabling better integration of textual and environmental features.",
  "main_hypothesis": "Vector space embeddings surpass bag-of-words in ecological modeling by naturally combining textual tags and structured data (e.g., climate, land cover), especially when structured data is present.",
  "model_advantage": "Embeddings outperform raw tag concatenation; they capture semantic and spatial relationships, enabling better representation of locations with numerical and categorical features.",
  "related_work": "Prior work uses Flickr for POI detection, urban modeling, or land use prediction; few integrate structured environmental data or use tag embeddings for location representation.",
  "spatial_smoothing": "Tag relevance is weighted using Gaussian kernels for spatial proximity and PPMI for co-occurrence strength, improving sparse tag handling.",
  "structured_data_integration": "Nine numerical features (e.g., elevation, temperature) and categorical features (e.g., land cover) are modeled via linear mappings and semantic constraints to ensure consistency with real-world patterns.",
  "term_selection": "KL divergence-based filtering selects tags most relevant to target properties (e.g., land cover), reducing noise from user-specific or irrelevant tags."
}
~~~~

</details>

### Update 3 of 4

[Source passage 3](#source-3)

<details><summary>Bullet notebook · 838 stored tokens · 0 repairs · accepted</summary>

> - Flickr tags + GPS = source of environmental data for urban and natural environments
> - Tags describe place characteristics: names, landmarks, land cover (e.g., forest, beach)
> - Tag weighting: Gaussian kernel (spatial proximity) + PPMI (association strength); only tags near location are used
> - Filters out photography-related tags (e.g., "lens", "photo") to improve ecological relevance
> - Tag selection via KL divergence: maximizes relevance to target properties (e.g., land cover)
> - Tag-based location embedding: modified GloVe; tags as context, locations as targets
> - Learn location vectors from tag co-occurrence; includes negative examples for contrast
> - Spatial smoothing essential due to tag scarcity; improves robustness and generalization
> - Structured data integration:
>   - Numerical features (avg. temp, precip, solar rad, wind, water vapor) → linearly mapped to location vectors (z-score normalized)
>   - Categorical features: CORINE land cover (levels 1–3, 5+15+44 classes) + 116 soil types (SoilGrids); each location has exactly 4 categories
> - Constraint: locations with same category have similar vectors in embedding space
> - Model combines: tag embeddings, numerical mapping, categorical constraints
> - Outperforms simple concatenation of tag bag-of-words and structured data
> - Core advantage: unifies textual (tags) and structured (numerical/categorical) features for ecological modeling
> - Key innovation: learns location semantics from tags, not from location to tags
> - Inspired by knowledge graphs: semantic categories → similar vectors in embedding space
> - Evaluation tasks:
>   - Species distribution (100 species, Natura 2000 sites, binary classification)
>   - Soil type prediction (binary classification)
>   - CORINE land cover (levels 1–3, binary classification)
>   - Climate features (regression: temp, precip, solar rad, wind, water vapor)
>   - Landscape beauty (ScenicOrNot, binary via discretized scores: &lt;3, 3–7, &gt;7)
> - Experimental setup:
>   - SVMs for classification, SVR for regression
>   - 2/3 training, 1/6 test, 1/6 tuning
>   - Adagrad, 30 iterations; dimensions tuned via validation
>   - Parameters: learning rate (0.1–0.0001), weight (1–100,000); negative examples = 10× positives (capped at 1000)
>   - Top 100,000 tags; radius = 1 km; KL divergence with category-defined classes
> - Variants:
>   - EGEL-Tags: only tags, no negatives, no term selection
>   - EGEL-Tags+NS: tags + negatives
>   - EGEL-KL(Tags+NS): tags + negatives + term selection
>   - EGEL-All: full model (tags + structured data)
> - Baselines:
>   - BOW-Tags: bag-of-words with same tag weighting
>   - BOW-KL(Tags): BOW + term selection + KL
>   - BOW-All: BOW + structured data (as in BIBREF7)
>   - GloVe: uses tag co-occurrence counts (not PPMI or negatives)
> - Results:
>   - EGEL-All outperforms all baselines across all tasks
>   - PPMI weighting &gt; GloVe in performance
>   - Negative examples and term selection improve results, especially in regression
>   - BOW-Tags sometimes beats EGEL variants, especially when rare, user-specific tags are informative
>   - GloVe performs better on large tag corpora, worse on small ones; embeddings fix this via negatives
> - Conclusion: EGEL effectively integrates Flickr tags and structured environmental data, enabling accurate prediction of ecological and environmental features.

</details>

<details><summary>JSON notebook · 782 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "application": "Embeddings fuse Flickr tags with numerical (climate, soil, land cover) and categorical (CORINE, soil types) environmental data to model locations, outperforming bag-of-words in ecological prediction.",
  "comparison_to_glove": "PPMI-based weighting in EGEL-Tags outperforms GloVe, especially in sparse or small-tag-occurrence settings; negative examples improve tag-to-location mapping.",
  "conclusion": "EGEL effectively integrates Flickr tags and structured environmental data, enabling superior prediction of ecological features through semantic and spatial coherence.",
  "differentiation": "EGEL uniquely integrates Flickr tags, structured numerical features (e.g., temperature, wind speed), and categorical features (e.g., CORINE levels, soil types) via spatially smoothed PPMI and semantic constraints.",
  "evaluation": "Three binary classification tasks: species distribution (Natura 2000), soil type, CORINE land cover (levels 1–3); five regression tasks: climate features, scenicness (ScenicOrNot). All use SVMs/SVR with 2/3 training, 1/6 test, 1/6 tuning.",
  "experimental_setup": "Embeddings trained with Adagrad over 30 iterations; dimensions tuned via validation; smoothing parameter and learning rates (0.1–0.0001, 1–100,000) optimized; negative examples = 10× positives (capped at 1000); KL-based discretization for regression (e.g., temp: 5/15, wind: 3/5).",
  "geographic_hierarchy": "Focuses on semantic and spatial coherence of tags and features, not spatial ordering or activity prediction, unlike CBOW, Skip-gram, or CrossMap.",
  "key_idea": "Location vectors are learned from Flickr tags using spatially smoothed PPMI with Gaussian kernels for proximity and PPMI for co-occurrence, enhanced by negative examples and term selection.",
  "main_hypothesis": "Embeddings surpass bag-of-words by capturing semantic and spatial relationships between tags and structured environmental data, especially when both are present.",
  "model_advantage": "Embeddings outperform raw tag concatenation and BOW; integrate structured data via linear mappings and categorical constraints (e.g., category proximity), enabling better prediction of species, soil, land cover, and scenicness.",
  "related_work": "Prior work uses Flickr for POI detection or land use; few combine structured data with tag embeddings for location representation.",
  "results": "EGEL-All outperforms all baselines across all tasks; PPMI > GloVe; negative examples and term selection improve performance; term selection especially boosts regression; BOW-Tags sometimes outperforms EGEL, suggesting rare, user-specific tags are valuable; GloVe performs better on large tag corpora, worse on small ones.",
  "spatial_smoothing": "Tag relevance weighted by Gaussian kernel (proximity) and PPMI (co-occurrence), improving sparse tag handling and location consistency.",
  "structured_data_integration": "Nine climate features (avg. temp, precip, solar rad, wind, vapor) and 180 categorical features (CORINE levels 1–3, 116 soil types) are modeled via linear mappings and category proximity constraints; each location belongs to exactly 4 categories (one per level, one soil type).",
  "term_selection": "KL divergence selects top 100,000 tags relevant to target features (e.g., land cover), reducing noise from user-specific or irrelevant tags.",
  "variants": "EGEL-Tags (tags only), EGEL-Tags+NS (with negatives), EGEL-KL(Tags+NS) (with term selection), EGEL-All (full model); baselines: BOW-Tags, BOW-KL(Tags), BOW-All, GloVe."
}
~~~~

</details>

### Update 4 of 4

[Source passage 4](#source-4)

<details><summary>Bullet notebook · 856 stored tokens · 0 repairs · accepted</summary>

> - Flickr tags + GPS = source of environmental data for urban and natural environments
> - Tags describe place characteristics: names, landmarks, land cover (e.g., forest, beach)
> - Tag weighting: Gaussian kernel (spatial proximity) + PPMI (association strength); only tags near location are used
> - Filters out photography-related tags (e.g., "lens", "photo") to improve ecological relevance
> - Tag selection via KL divergence: maximizes relevance to target properties (e.g., land cover)
> - Tag-based location embedding: modified GloVe; tags as context, locations as targets
> - Learn location vectors from tag co-occurrence; includes negative examples for contrast
> - Spatial smoothing essential due to tag scarcity; improves robustness and generalization
> - Structured data integration:
>   - Numerical features (avg. temp, precip, solar rad, wind, water vapor) → linearly mapped to location vectors (z-score normalized)
>   - Categorical features: CORINE land cover (levels 1–3, 5+15+44 classes) + 116 soil types (SoilGrids); each location has exactly 4 categories
> - Constraint: locations with same category have similar vectors in embedding space
> - Model combines: tag embeddings, numerical mapping, categorical constraints
> - Outperforms simple concatenation of tag bag-of-words and structured data
> - Core advantage: unifies textual (tags) and structured (numerical/categorical) features for ecological modeling
> - Key innovation: learns location semantics from tags, not from location to tags
> - Inspired by knowledge graphs: semantic categories → similar vectors in embedding space
> - Evaluation tasks:
>   - Species distribution (100 species, Natura 2000 sites, binary classification)
>   - Soil type prediction (binary classification)
>   - CORINE land cover (levels 1–3, binary classification)
>   - Climate features (regression: temp, precip, solar rad, wind, water vapor)
>   - Landscape beauty (ScenicOrNot, binary via discretized scores: &lt;3, 3–7, &gt;7)
> - Experimental setup:
>   - SVMs for classification, SVR for regression
>   - 2/3 training, 1/6 test, 1/6 tuning
>   - Adagrad, 30 iterations; dimensions tuned via validation
>   - Parameters: learning rate (0.1–0.0001), weight (1–100,000); negative examples = 10× positives (capped at 1000)
>   - Top 100,000 tags; radius = 1 km; KL divergence with category-defined classes
> - Variants:
>   - EGEL-Tags: only tags, no negatives, no term selection
>   - EGEL-Tags+NS: tags + negatives
>   - EGEL-KL(Tags+NS): tags + negatives + term selection
>   - EGEL-All: full model (tags + structured data)
> - Baselines:
>   - BOW-Tags: bag-of-words with same tag weighting
>   - BOW-KL(Tags): BOW + term selection + KL
>   - BOW-All: BOW + structured data (as in BIBREF7)
>   - GloVe: uses tag co-occurrence counts (not PPMI or negatives)
> - Results:
>   - EGEL-All outperforms all baselines across all tasks
>   - PPMI weighting &gt; GloVe in performance
>   - Negative examples and term selection improve results, especially in regression
>   - BOW-Tags sometimes beats EGEL variants, especially when rare, user-specific tags are informative
>   - GloVe performs better on large tag corpora, worse on small ones; embeddings fix this via negatives
> - Conclusion: EGEL effectively integrates Flickr tags and structured environmental data, enabling accurate prediction of ecological and environmental features
> - Schockaert has been supported by ERC Starting Grant 637277

</details>

<details><summary>JSON notebook · 805 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "application": "Embeddings fuse Flickr tags with numerical (climate, soil, land cover) and categorical (CORINE, soil types) environmental data to model locations, outperforming bag-of-words in ecological prediction.",
  "comparison_to_glove": "PPMI-based weighting in EGEL-Tags outperforms GloVe, especially in sparse or small-tag-occurrence settings; negative examples improve tag-to-location mapping.",
  "conclusion": "EGEL effectively integrates Flickr tags and structured environmental data, enabling superior prediction of ecological features through semantic and spatial coherence.",
  "differentiation": "EGEL uniquely integrates Flickr tags, structured numerical features (e.g., temperature, wind speed), and categorical features (e.g., CORINE levels, soil types) via spatially smoothed PPMI and semantic constraints.",
  "evaluation": "Three binary classification tasks: species distribution (Natura 2000), soil type, CORINE land cover (levels 1–3); five regression tasks: climate features, scenicness (ScenicOrNot). All use SVMs/SVR with 2/3 training, 1/6 test, 1/6 tuning.",
  "experimental_setup": "Embeddings trained with Adagrad over 30 iterations; dimensions tuned via validation; smoothing parameter and learning rates (0.1–0.0001, 1–100,000) optimized; negative examples = 10× positives (capped at 1000); KL-based discretization for regression (e.g., temp: 5/15, wind: 3/5).",
  "funding": "Schockaert's work is supported by ERC Starting Grant 637277.",
  "geographic_hierarchy": "Focuses on semantic and spatial coherence of tags and features, not spatial ordering or activity prediction, unlike CBOW, Skip-gram, or CrossMap.",
  "key_idea": "Location vectors are learned from Flickr tags using spatially smoothed PPMI with Gaussian kernels for proximity and PPMI for co-occurrence, enhanced by negative examples and term selection.",
  "main_hypothesis": "Embeddings surpass bag-of-words by capturing semantic and spatial relationships between tags and structured environmental data, especially when both are present.",
  "model_advantage": "Embeddings outperform raw tag concatenation and BOW; integrate structured data via linear mappings and categorical constraints (e.g., category proximity), enabling better prediction of species, soil, land cover, and scenicness.",
  "related_work": "Prior work uses Flickr for POI detection or land use; few combine structured data with tag embeddings for location representation.",
  "results": "EGEL-All outperforms all baselines across all tasks; PPMI > GloVe; negative examples and term selection improve performance; term selection especially boosts regression; BOW-Tags sometimes outperforms EGEL, suggesting rare, user-specific tags are valuable; GloVe performs better on large tag corpora, worse on small ones.",
  "spatial_smoothing": "Tag relevance weighted by Gaussian kernel (proximity) and PPMI (co-occurrence), improving sparse tag handling and location consistency.",
  "structured_data_integration": "Nine climate features (avg. temp, precip, solar rad, wind, vapor) and 180 categorical features (CORINE levels 1–3, 116 soil types) are modeled via linear mappings and category proximity constraints; each location belongs to exactly 4 categories (one per level, one soil type).",
  "term_selection": "KL divergence selects top 100,000 tags relevant to target features (e.g., land cover), reducing noise from user-specific or irrelevant tags.",
  "variants": "EGEL-Tags (tags only), EGEL-Tags+NS (with negatives), EGEL-KL(Tags+NS) (with term selection), EGEL-All (full model); baselines: BOW-Tags, BOW-KL(Tags), BOW-All, GloVe."
}
~~~~

</details>
