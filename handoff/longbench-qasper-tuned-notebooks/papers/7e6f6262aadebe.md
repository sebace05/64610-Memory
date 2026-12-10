# QASPER paper 1810.12091

Public block 2 · 4 source chunks · [Exact data and annotations](7e6f6262aadebe.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/7e6f6262aadebe.md)

## Questions

<a name="q-a80067307d72e349f14a1f6765d914acf0b43764afe77ab7"></a>

### what are the existing approaches?

Question ID `a80067307d72e349f14a1f6765d914acf0b43764afe77ab7`

<details><summary>References and reader answers</summary>

**Accepted references**

- BOW-Tags, BOW-KL(Tags), BOW-All, GloVe

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | PPMI-weighted co-occurrence patterns | 0.00 |
| 512 original reader, JSON | GloVe | 40.00 |
| 1,024 original reader, paragraphs | bag-of-words (BoW) models | 0.00 |
| 1,024 original reader, JSON | spatial ordering, hotspots, or POI co-occurrence | 0.00 |
| 2,048 original reader, paragraphs | BOW-Tags, GloVe, and BOW-All | 75.00 |
| 2,048 original reader, JSON | unanswerable | 0.00 |
| 1,024 selected reader, paragraphs | bag-of-words (BoW) models | 0.00 |
| 1,024 selected reader, JSON | prior methods using spatial ordering, hotspots, or POI co-occurrence | 0.00 |
| Full paper, 1024 reader | bag-of-words representations | 0.00 |
| Full paper, 1024 selected reader | bag-of-words representations | 0.00 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | GloVe | 40.00 |
| Full paper, stock reader | Existing approaches include bag-of-words representations, vector space embeddings (e.g., GloVe adapted for locations), and integration of structured environmental data to model geographic locations. | 7.41 |
| stock recent text | BOW-Tags, BOW-KL(Tags), BOW-All, GloVe, and EGEL variants. | 72.73 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | BOW-Tags, BOW-KL(Tags), BOW-All, GloVe, EGEL-Tags, EGEL-Tags+NS, EGEL-KL(Tags+NS), EGEL-All | 66.67 |
| stock json | Existing approaches include bag-of-words (BOW), GloVe, CBOW, Skip-gram, and CrossMap, primarily used for POI detection or land use, with few combining structured data and tag embeddings for location representation. | 6.06 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> We will refer to our model as EGEL (Embedding GEographic Locations), and will consider the following variants. EGEL-Tags only uses the information from the Flickr tags (i.e. component INLINEFORM0 ), without using any negative examples and without feature selection. EGEL-Tags+NS is similar to EGEL-Tags but with the addition of negative examples. EGEL-KL(Tags+NS) additionally considers term selection. EGEL-All is our full method, i.e. it additionally uses the structured information. We also consider the following baselines. BOW-Tags represents locations using a bag-of-words representation, using the same tag weighting as the embedding model. BOW-KL(Tags) uses the same representation but after term selection, using the same KL-based method as the embedding model. BOW-All combines the bag-of-words representation with the structured information, encoded as proposed in BIBREF7 . GloVe uses the objective from the original GloVe model for learning location vectors, i.e. this variant differs from EGEL-Tags in that instead of INLINEFORM1 we use the number of co-occurrences of tag INLINEFORM2 near location INLINEFORM3 , measured as INLINEFORM4 .

</details>

<a name="q-3f3d64d45cd4761fa7a9da94fbc4c41b27f3a7b856117638"></a>

### what dataset is used in this paper?

Question ID `3f3d64d45cd4761fa7a9da94fbc4c41b27f3a7b856117638`

<details><summary>References and reader answers</summary>

**Accepted references**

-  the same datasets as BIBREF7
- same datasets as BIBREF7

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | Flickr tags and GPS data | 0.00 |
| 512 original reader, JSON | Flickr | 0.00 |
| 1,024 original reader, paragraphs | Flickr | 0.00 |
| 1,024 original reader, JSON | Flickr | 0.00 |
| 2,048 original reader, paragraphs | Flickr tags and GPS coordinates | 0.00 |
| 2,048 original reader, JSON | Flickr tags and structured data (numerical and categorical) | 0.00 |
| 1,024 selected reader, paragraphs | Flickr | 0.00 |
| 1,024 selected reader, JSON | Flickr | 0.00 |
| Full paper, 1024 reader | Flickr | 0.00 |
| Full paper, 1024 selected reader | Flickr | 0.00 |
| Full paper, 2048 reader | Flickr | 0.00 |
| Full paper, 512 reader | Flickr | 0.00 |
| Full paper, stock reader | Flickr tags, structured environmental datasets (e.g., climate features, land cover, soil types), and scientific datasets such as Natura 2000, ScenicOrNot, and CORINE. | 15.38 |
| stock recent text | Flickr tags, Natura 2000, SoilGrids, CORINE land cover, ScenicOrNot, and climate data. | 0.00 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Unanswerable | 0.00 |
| stock json | Unanswerable | 0.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> There is a wide variety of structured data that can be used to describe locations. In this work, we have restricted ourselves to the same datasets as BIBREF7 . These include nine (real-valued) numerical features, which are latitude, longitude, elevation, population, and five climate related features (avg. temperature, avg. precipitation, avg. solar radiation, avg. wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.

**Annotation 2** · text

> Predicting the distribution of 100 species across Europe, using the European network of nature protected sites Natura 2000 dataset as ground truth. For each of these species, a binary classification problem is considered. The set of locations INLINEFORM0 is defined as the 26,425 distinct sites occurring in the dataset.

> There is a wide variety of structured data that can be used to describe locations. In this work, we have restricted ourselves to the same datasets as BIBREF7 . These include nine (real-valued) numerical features, which are latitude, longitude, elevation, population, and five climate related features (avg. temperature, avg. precipitation, avg. solar radiation, avg. wind speed, and avg. water vapor pressure). In addition, 180 categorical features were used, which are CORINE land cover classes at level 1 (5 classes), level 2 (15 classes) and level 3 (44 classes) and 116 soil types (SoilGrids). Note that each location should belong to exactly 4 categories: one CORINE class at each of the three levels and a soil type.

> Predicting people's subjective opinions of landscape beauty in Britain, using the crowdsourced dataset from the ScenicOrNot website as ground truth. The set INLINEFORM0 is chosen as the set of locations of 191 605 rated locations from the ScenicOrNot dataset for which at least one georeferenced Flickr photo exists within a 1 km radius.

</details>

## Notebook history

### Update 1 of 4

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 364 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS data provide rich environmental insights, especially for modeling urban and natural landscapes. While tags are often used manually by ecologists, automated methods—like vector space embeddings—offer a more powerful way to extract ecological patterns. Unlike traditional bag-of-words models, vector space embeddings represent locations as low-dimensional vectors, capturing nuanced relationships between tags and geographic contexts. These embeddings are inspired by GloVe, a word embedding model that learns word representations from co-occurrence patterns, but here, location vectors are derived from the tags associated with photos taken near each point. The representation of a location is shaped by the tags in its vicinity, with spatial smoothing applied to account for sparse tag data—ensuring that a tag’s influence is not limited to a single location but extends to nearby areas via pointwise mutual information.
>
> To improve accuracy, the model filters out photography-related tags that do not reflect environmental conditions. Term selection is critical, as irrelevant tags can distort the learned representations. Even with these refinements, tag-based embeddings sometimes underperform compared to bag-of-words models. However, when combined with structured environmental data—such as temperature or land cover types—the vector space embeddings significantly outperform alternatives. This integration is achieved through linear mappings that link location vectors to numerical features and constraints that ensure locations with the same land cover type are represented by similar vectors, mimicking semantic similarity in knowledge graphs.
>
> The approach enables a more natural fusion of textual and structured data, allowing predictions of environmental phenomena with greater fidelity. Early work on geographic embeddings used census data or PCA, while others applied word embeddings to POIs without leveraging textual descriptions. This paper advances the field by using Flickr tags to learn location embeddings that are both context-aware and compatible with scientific datasets, offering a scalable and interpretable method for environmental modeling.

</details>

<details><summary>512 tokens · JSON · 257 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "comparison": "GloVe model fails out-of-the-box; modifications required for effective location embedding.",
  "key_approach": "Adapt GloVe to learn location vectors from tags, where location vectors are shaped by nearby tags via spatially smoothed pointwise mutual information.",
  "main_hypothesis": "Vector space embeddings better integrate textual Flickr tags with structured environmental data than bag-of-words models.",
  "motivation": "Embeddings allow natural integration of numerical and categorical environmental data, unlike bag-of-words.",
  "performance": "Flickr tag embeddings alone sometimes underperform bag-of-words, but outperform them when combined with structured data.",
  "related_work": "Prior studies use Flickr for POI detection, urban modeling, or manual ecological analysis; few automate tag use for environmental prediction.",
  "spatial_smoothing": "Tag importance at a location includes nearby locations to handle sparse tag data.",
  "structured_data_integration": "Numerical features (e.g., temperature) mapped via linear functions; categorical features (e.g., land cover) enforce similar vectors for same categories.",
  "term_selection": "Critical to filter out photography-related tags that do not reflect environmental characteristics.",
  "use_case": "Modeling geographic locations using Flickr tags and environmental datasets.",
  "value_proposition": "Embeddings enable richer, more interpretable, and data-integrated models for environmental characterization."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 458 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates together provide a rich source of environmental data, especially for modeling urban and natural landscapes. Users often attach descriptive tags to photos, which capture contextual information about where images were taken. These tags, when combined with precise geographic locations, offer a unique way to infer environmental conditions, such as land cover, temperature, or vegetation patterns. While prior research has used Flickr for identifying points of interest or itineraries, its role in characterizing natural environments remains underexplored.
>
> Ecologists have traditionally relied on manual image analysis, with limited use of automated tag processing. One exception is a study using bag-of-words models derived from Flickr tags to predict environmental phenomena, showing promising results. However, this approach treats tags as simple counts, ignoring semantic relationships and contextual nuances. The authors propose a more advanced method using vector space embeddings—low-dimensional numerical representations—to better capture the meaning and structure of geographic locations from tags.
>
> Inspired by the GloVe word embedding model, the proposed method learns location vectors based on the tags associated with photos near each point. Instead of counting tag frequencies, the model uses spatially smoothed pointwise mutual information, which accounts for tag occurrences not just at a location but also in nearby areas. This smoothing helps overcome the issue of sparse tag data at individual locations. Additionally, term selection is critical—tags related to photography or equipment are filtered out to avoid distorting the ecological signal.
>
> The model integrates structured environmental data, such as average temperature or land cover types, by associating each feature with a linear mapping that predicts its value from a location vector. This approach leverages the idea that key environmental properties can be represented as directions in vector space. For categorical data, such as land cover, the model ensures that locations with the same category are represented by similar vectors, mimicking how semantic types are modeled in knowledge graphs.
>
> Despite improvements, raw tag-based embeddings sometimes underperform compared to traditional bag-of-words models. However, when combined with structured data, vector space embeddings significantly outperform them. The key advantage lies not in abstracting tag usage, but in enabling seamless integration of numerical and categorical environmental features—something bag-of-words models struggle to achieve. This makes vector space embeddings particularly valuable for building comprehensive, predictive models of natural environments.

</details>

<details><summary>1,024 tokens · JSON · 1 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 457 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates together provide a rich source of environmental data, especially for modeling urban and natural landscapes. While existing research has used Flickr to identify points-of-interest and itineraries, its potential for characterizing natural environments remains underexplored. Tags often describe locations where photos were taken, offering ecological insights that can complement traditional environmental datasets. However, most ecological studies rely on manual image evaluation rather than automated analysis of tags, limiting scalability and efficiency.
>
> This paper proposes using vector space embeddings—low-dimensional vector representations—to model geographic locations from Flickr tags, offering a more effective way to integrate textual and structured environmental data. Inspired by the GloVe word embedding model, the approach learns location vectors based on the tags associated with photos near each point. Unlike traditional bag-of-words methods, vector embeddings allow for natural integration of numerical features (like temperature) and categorical data (like land cover types). Numerical features are modeled via linear mappings from location vectors, while categorical data enforces similarity among locations sharing the same category—mirroring how semantic types are handled in knowledge graph embeddings.
>
> A key innovation is spatial smoothing: tag importance for a location is not based solely on local tag counts but also on nearby locations, using a spatially smoothed version of pointwise mutual information. This addresses the issue of sparse tag data at individual locations. Term selection is also critical—many Flickr tags relate to photography terms, which are filtered out to avoid distorting location representations. Despite these improvements, tag-based embeddings alone sometimes underperform bag-of-words models. However, when combined with structured environmental data, vector embeddings significantly outperform traditional methods, especially in predicting environmental phenomena.
>
> The model builds on GloVe’s framework but adapts it to geographic contexts, where location vectors are derived from tag co-occurrence patterns. Unlike prior work that uses location to learn word embeddings, this approach uses tags to learn location representations. Early methods like those using PCA or autoencoders on census data have shown promise in predicting attributes such as crime. Other studies have applied word embeddings to POIs, treating user visit sequences as word sequences, but these often ignore actual textual content. This paper advances the field by showing that vector embeddings, when properly adapted, offer a more flexible and integrative framework for environmental modeling.

</details>

<details><summary>2,048 tokens · JSON · 1 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{}
~~~~

</details>

### Update 2 of 4

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 360 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS data offer deep environmental insights, especially for modeling urban and natural landscapes. Unlike traditional bag-of-words models, vector space embeddings represent locations as low-dimensional vectors, capturing nuanced relationships between tags and geographic context. Inspired by GloVe, these embeddings derive location vectors from co-occurrence patterns of tags near each point, using spatial weighting via Gaussian kernels and Positive Pointwise Mutual Information (PPMI) to account for proximity and association strength. Tags are weighted not just by frequency but by relevance to a location, with spatial smoothing ensuring influence extends beyond immediate neighbors.
>
> To improve accuracy, a term selection method based on Kullback-Leibler divergence is applied, focusing on tags most relevant to specific environmental properties—such as land cover—while filtering out irrelevant or user-specific tags. This selective tagging reduces noise and enhances predictive power. The embedding model learns location vectors by treating tags as context words, similar to GloVe, but with a key difference: it uses PPMI scores instead of raw co-occurrence counts, enabling the inclusion of negative examples to refine representations. This approach allows for better modeling of sparse tag data and improves semantic coherence.
>
> Structured environmental data—such as elevation, population, and climate variables—is integrated through linear mappings that align location vectors with numerical features. Constraints ensure locations with the same land cover type are represented by similar vectors, mimicking semantic similarity in knowledge graphs. This fusion of textual and structured data enables more accurate predictions of environmental phenomena. Unlike prior methods that rely on simple concatenation or POI-based spatial ordering, our model uses Flickr tags as a contextual foundation, with geographic hierarchy and pairwise preferences considered only in broader context. The result is a scalable, interpretable, and context-aware representation of locations that outperforms standalone approaches.

</details>

<details><summary>512 tokens · JSON · 302 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "comparison": "GloVe fails out-of-the-box; modified for location embedding using tag-context pairs and negative examples.",
  "key_approach": "Adapt GloVe to learn location vectors from Flickr tags via spatially smoothed PPMI, with tag relevance weighted by Gaussian kernel and distance.",
  "main_hypothesis": "Textual and structured environmental data integrate more effectively in vector embeddings than in bag-of-words concatenation.",
  "motivation": "Embeddings enable richer integration of textual tags and structured features (e.g., climate, land cover) than simple feature stacking.",
  "performance": "Flickr tags match scientific data in predictive value; combined embeddings outperform either alone; tag-based embeddings improve when filtered and spatially weighted.",
  "related_work": "Prior work uses Flickr for POI ranking, land use prediction, or activity modeling; few focus on embedding tags for location representation.",
  "spatial_smoothing": "Tag relevance includes nearby locations via Gaussian kernel and PPMI to handle sparse data.",
  "structured_data_integration": "Numerical features (e.g., elevation, temperature) mapped via linear functions; categorical features (e.g., land cover) enforce proximity in embedding space.",
  "term_selection": "KL divergence-based filtering selects tags most relevant to target properties (e.g., land cover), reducing noise from photography-specific tags.",
  "use_case": "Modeling geographic locations using Flickr tags and environmental datasets.",
  "value_proposition": "Embeddings enable interpretable, data-integrated, and scalable models for environmental characterization; outperform concatenation by capturing semantic and spatial relationships."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 553 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates offer a powerful, real-world source of environmental data, especially for modeling urban and natural landscapes. Tags provide rich contextual descriptions of locations—such as land cover, landmarks, or place names—while GPS data offers precise geographic placement. When combined, they enable the inference of environmental conditions like temperature, vegetation, and land use. While prior work has used Flickr for identifying points of interest or travel itineraries, its potential for characterizing natural environments remains underexplored.
>
> Ecologists traditionally rely on manual image analysis, with limited use of automated tag processing. Some studies have used bag-of-words models to predict climate, land cover, or species occurrence, but these treat tags as simple frequency counts, ignoring semantic meaning and context. A more advanced approach uses vector space embeddings—low-dimensional representations—to capture the meaning and structure of locations from tags. Inspired by GloVe, this method learns location vectors based on spatially smoothed pointwise mutual information (PPMI), which accounts for tag occurrences not just at a location but also in nearby areas. This smoothing addresses sparse tag data at individual points. Tags related to photography or equipment are filtered out to preserve ecological signal.
>
> Our work builds on this foundation by integrating Flickr tags with structured environmental data—such as elevation, population, and climate metrics—to create a more comprehensive location representation. Unlike prior methods that simply concatenate tag and scientific features, we use a learned embedding model that combines three components: (1) tag-based location vectors derived from spatially weighted PPMI, (2) numerical features like elevation or temperature, and (3) categorical constraints ensuring locations with the same land cover type are close in vector space. This allows for seamless integration of textual and numerical data, enabling more accurate predictions than simple concatenation.
>
> We use a modified GloVe framework where tags act as context words for locations, and the model learns location vectors through a weighted objective that includes both positive and negative tag pairs. Negative examples—pairs where a tag does not appear near a location—are incorporated to improve model robustness. To focus on ecologically relevant tags, we apply a Kullback-Leibler divergence-based selection method that prioritizes tags strongly associated with specific land cover types. This filtering reduces noise from user-specific or equipment-related tags.
>
> The model leverages geographic context by weighting tag relevance using a Gaussian kernel and PPMI, with spatial proximity and co-occurrence both influencing tag importance. It also incorporates structured data through linear mappings that predict environmental features from location vectors. This approach outperforms traditional bag-of-words models, especially when combined with scientific datasets. Our method enables richer, more predictive representations of natural environments by treating tags not as raw counts, but as meaningful, context-aware signals.

</details>

<details><summary>1,024 tokens · JSON · 367 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "geographic_context": "Models consider spatial proximity (e.g., distances between POIs) to create hierarchical preference rankings or zone-based embeddings.",
  "key_difference": "Focuses on representing locations from text descriptions (Flickr tags) and structured data, unlike prior methods that use spatial ordering, hotspot embeddings, or POI type co-occurrence.",
  "location_embedding": "Adapts GloVe model: tags act as context words, location vectors are learned via objective function including positive and negative tag pairs; negative examples improve representation.",
  "model_components": {
    "category_constraint": "Ensures locations of the same category are close in embedding space",
    "numerical_component": "Incorporates structured environmental features (e.g., climate, elevation)",
    "tag_component": "Encodes location via Flickr tags using weighted bag-of-words and tag selection"
  },
  "performance_note": "Flickr tags have predictive value comparable to scientific datasets; combining both improves results over either alone, but simple concatenation is suboptimal.",
  "poi_embedding_methods": [
    "CBOW with traffic-based zones to generate zone vectors for land use prediction",
    "CrossMap with spatio-temporal hotspots using spatial/temporal neighborhood averaging and graph-based embeddings for activity prediction",
    "Skip-gram for POI types based on nearby POI type co-occurrence"
  ],
  "structured_data": "Nine numerical features: latitude, longitude, elevation, population, and five climate-related variables.",
  "tag_selection": "Applies KL divergence to select tags most relevant to target properties (e.g., land cover), using Bayesian smoothing for sparse tag counts.",
  "tag_weighting": "Uses Gaussian kernel for spatial proximity and PPMI for tag-location association; weights tag occurrences by distance and relevance."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 544 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates offer a powerful, scalable source of environmental data, especially for modeling urban and natural landscapes. While prior work has used Flickr to identify points-of-interest and itineraries, its potential to characterize ecological environments remains underexplored. Tags describe locations where photos were taken, providing rich, real-world insights into land cover, scenery, and human perception—complementing traditional scientific datasets. However, most ecological studies rely on manual evaluation, limiting scalability. This paper advances the field by proposing a vector space embedding model that learns geographic location representations directly from Flickr tags, integrating them with structured environmental data for more accurate and efficient environmental modeling.
>
> Inspired by GloVe, the model learns location vectors from tag co-occurrence patterns, treating tags as context words and locations as target words. Unlike traditional bag-of-words methods, vector embeddings naturally integrate numerical features (e.g., elevation, temperature) and categorical data (e.g., land cover types). Numerical features are modeled via linear mappings from location vectors, while categorical data enforces proximity among locations sharing the same category—mirroring how semantic types are handled in knowledge graphs. A key innovation is spatial smoothing: tag relevance is computed using a Gaussian kernel weighted by spatial proximity and Positive Pointwise Mutual Information (PPMI), which accounts for both local frequency and global tag popularity. This addresses sparse tag data at individual locations and improves robustness.
>
> To reduce noise, a tag selection method based on Kullback-Leibler divergence is applied, focusing on tags most relevant to specific environmental properties like land cover. This filters out photography-related tags that do not reflect actual environmental characteristics. The model combines three components: tag-based embeddings, numerical feature vectors, and categorical constraints enforcing category proximity. This integration outperforms simple concatenation of tag and structured data, as demonstrated in prior work where combining both sources yields better predictions than either alone. In particular, the tag-based embedding captures nuanced environmental descriptions, while structured data provides reliable quantitative context.
>
> Compared to prior methods—such as CBOW with spatially ordered POIs, CrossMap’s spatio-temporal hotspot embeddings, or Skip-gram for POI types—this work uniquely focuses on representing locations from textual descriptions (Flickr tags) combined with scientific data. Unlike those methods that rely on user behavior or temporal patterns, our approach uses geotagged tags to build location-aware embeddings directly from environmental descriptions. The model is trained on 70 million georeferenced Flickr photos from Europe, with features including climate, elevation, population, and land cover. Results show that the embedding model, when combined with structured data, significantly improves predictions of environmental phenomena such as land use and species occurrence.

</details>

<details><summary>2,048 tokens · JSON · 364 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "geographic_context": "Models consider spatial proximity (e.g., distances between POIs) to create hierarchical preference rankings or zone-based embeddings.",
  "key_difference": "Unlike prior work focusing on POI ordering or activity prediction, this work embeds locations using Flickr tags and scientific data, with optimized fusion rather than simple concatenation.",
  "location_embedding": "Adapts GloVe model: tags act as context words, location vectors are learned via objective function including positive and negative tag-location pairs; only tags appearing near a location are used to reduce computational load.",
  "model_components": {
    "category_constraint": "Ensures locations of the same category are close in embedding space",
    "numerical_component": "Incorporates structured environmental features (e.g., climate, elevation)",
    "tag_component": "Encodes location via Flickr tags weighted by spatial proximity and association"
  },
  "poi_embedding_methods": [
    "CBOW with traffic-based zones to generate zone vectors for land use prediction",
    "CrossMap with spatio-temporal hotspots using spatial/temporal neighborhood averaging and graph-based embeddings for activity prediction",
    "Skip-gram for POI types based on nearby POI type co-occurrence"
  ],
  "structured_data": "Nine numerical features: latitude, longitude, elevation, population, and five climate-related variables; used alongside Flickr tags to represent locations.",
  "tag_selection": "Applies KL divergence to select tags most relevant to target properties (e.g., land cover), using Bayesian smoothing for sparse tag counts and maximum likelihood for location probabilities.",
  "tag_weighting": "Uses Gaussian kernel for spatial proximity and PPMI for tag-location association; counts tag occurrences within a radius, weighted by distance, and adjusts for tag popularity and location frequency."
}
~~~~

</details>

### Update 3 of 4

<details><summary>Source passage 3</summary>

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

<details><summary>512 tokens · Paragraphs · 350 stored · 2 attempt(s) · accepted</summary>

> Flickr tags and GPS data enable geographic embeddings using PPMI-weighted co-occurrence patterns, with spatial smoothing and Gaussian kernels to capture proximity and relevance. Tags are filtered via Kullback-Leibler divergence to retain only those relevant to land cover and environmental features, reducing noise. Negative examples are added at 10× positive counts (capped at 1,000 per region) to improve sparse data modeling.
>
> Numerical features—temperature, precipitation, wind speed, solar radiation, water vapor pressure—are predicted via linear mappings from location vectors after z-score normalization. Categorical features include CORINE land cover (levels 1–3) and 116 soil types; each location belongs to exactly one class at each level and one soil type. Locations with the same category are constrained to be close in embedding space.
>
> Evaluation uses SVMs for classification and SVR for regression. Tasks include predicting 100 species, soil type, land cover, and scenicness (from ScenicOrNot). Locations are split 2:1:1 for training, testing, and tuning. Hyperparameters are tuned for F1 (classification) or Spearman correlation (regression). For regression, climate features are discretized using thresholds (e.g., 5/15 for temperature).
>
> EGEL-All, combining tags and structured data, outperforms all baselines. PPMI and term selection significantly improve accuracy, especially in regression. BOW-Tags sometimes outperforms embeddings, suggesting rare, user-specific tags carry predictive value. Negative examples and term selection enhance performance, particularly in low-tag-occurrence areas. The model effectively integrates textual and structured data for accurate environmental predictions.

</details>

<details><summary>512 tokens · JSON · 399 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "comparison": "EGEL-All outperforms all baselines; GloVe fails without modification; tag-based embeddings with spatial weighting and negative examples improve predictive accuracy.",
  "key_approach": "Adapt GloVe to learn location vectors using Flickr tags with PPMI, Gaussian kernel smoothing, negative examples, and KL divergence filtering; integrate numerical (climate, wind, vapor) and categorical (CORINE land cover, soil types) features via linear mappings and proximity constraints.",
  "main_hypothesis": "Semantic and spatial relationships in textual and structured environmental data enhance embedding quality over simple concatenation.",
  "motivation": "Embeddings capture complex, multi-source relationships (tags, climate, land cover, soil) better than bag-of-words, enabling richer environmental modeling.",
  "performance": "EGEL-All dominates in classification (species, soil, land cover) and regression (climate, scenicness); term selection and negative examples boost regression performance; BOW-Tags occasionally outperforms embeddings, especially with rare, user-specific tags.",
  "related_work": "Prior work uses Flickr for POI ranking or land use; few integrate structured data into embeddings; BIBREF7 provides baseline methodology.",
  "spatial_smoothing": "Gaussian kernel weights tag relevance by distance; PPMI handles sparse tag data; negative examples improve robustness.",
  "structured_data_integration": "Numerical features (temp, precipitation, etc.) mapped via linear functions after z-score normalization; categorical features (CORINE, soil) enforce category proximity in embedding space.",
  "term_selection": "KL divergence selects top 100,000 tags relevant to target features; reduces noise from photography-specific tags; improves regression performance.",
  "use_case": "Predict species distribution, soil type, land cover, climate, and scenicness using Flickr tags and environmental datasets.",
  "value_proposition": "Embeddings enable interpretable, scalable, and data-integrated models that outperform bag-of-words by capturing semantic, spatial, and categorical relationships; term selection and negative examples are critical for accuracy."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 710 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates provide a rich, real-world source of environmental data, enabling detailed modeling of urban and natural landscapes. Tags offer contextual descriptions—such as land cover, landmarks, or place names—while GPS data provides precise geographic placement. When combined, they allow inference of environmental conditions like temperature, vegetation, and land use. Unlike traditional manual image analysis, our approach uses automated tag processing with semantic understanding, moving beyond simple frequency counts to capture meaning through vector space embeddings.
>
> We develop EGEL (Embedding Geographic Locations), a model that learns location vectors using Flickr tags, numerical environmental features, and categorical land cover and soil data. Tags are processed via spatially smoothed pointwise mutual information (PPMI), which accounts for co-occurrence in nearby areas, addressing sparse tag data. Negative examples—tag pairs where a tag does not appear near a location—are included to improve robustness. A Kullback-Leibler divergence-based filter selects only ecologically relevant tags, removing noise from user-specific or equipment-related content. The model integrates three components: tag-based vectors, numerical features (like temperature, precipitation, wind speed, solar radiation, and water vapor pressure), and categorical constraints ensuring locations with the same land cover or soil type are close in vector space.
>
> The dataset includes 180 categorical features: five CORINE land cover classes at levels 1, 2, and 3, and 116 soil types from SoilGrids. Each location belongs to exactly four categories—one CORINE class at each level and one soil type. Numerical features are modeled via linear mappings from location vectors, with values normalized using z-scores. For categorical features, we enforce proximity constraints so that locations sharing a category are close in embedding space. These constraints are formalized through objective functions that optimize both classification and regression performance.
>
> We evaluate on three binary classification tasks: species distribution (using Natura 2000 sites), soil type, and CORINE land cover at all levels. We also assess five regression tasks: climate features and scenicness from the ScenicOrNot dataset. All experiments use SVMs for classification and SVR for regression, with data split into two-thirds training, one-sixth testing, and one-sixth tuning. Parameters are tuned using F1 score for classification and Spearman correlation for regression. Negative examples are set at 10 times positive examples (capped at 1000 per region), and tag selection is limited to the top 100,000 tags.
>
> Results show EGEL-All, the full model combining tags and structured data, consistently outperforms baselines. EGEL-Tags with negative examples and term selection improves performance, especially in regression tasks. Notably, term selection leads to significant gains in predicting climate and scenicness. While embeddings generally outperform bag-of-words (BoW) models, BoW-Tags sometimes achieves better results, suggesting that rare, user-specific tags may carry valuable predictive signals. This highlights a trade-off: embeddings lose some specificity but gain generalization. GloVe performs better on large tag corpora but worse on sparse ones, a gap our method closes with negative sampling.
>
> Our work demonstrates that Flickr tags, when processed with semantic and spatial awareness, can be effectively integrated with structured environmental data to create powerful, predictive representations of natural environments. The model enables accurate predictions of species, soil, land cover, and climate, showing that user-generated content can serve as a meaningful signal in ecological modeling.

</details>

<details><summary>1,024 tokens · JSON · 793 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "conclusion": "EGEL integrates Flickr tags and structured data (numerical and categorical) effectively; outperforms baselines in all prediction tasks; term selection and negatives key for regression; rare tags may be more informative than general ones",
  "evaluation_tasks": [
    {
      "corine_land_cover": "Predicts CORINE classes (levels 1–3); binary classification; no CORINE features used",
      "soil_type": "Predicts soil type; binary classification; no soil features used",
      "species_distribution": "Predicts 100 species using Natura 2000 sites (26,425 locations); binary classification"
    },
    {
      "climate_regression": "Predicts 5 climate features; no climate features used in embedding",
      "scenicness_regression": "Predicts scenicness from ScenicOrNot (191,605 locations); scores discretized at 3/7; climate values discretized (e.g., temp: 5/15)"
    }
  ],
  "experimental_setup": "SVMs for classification, SVR for regression; 2/3 training, 1/6 test, 1/6 tuning; Adagrad, 30 iterations; dimensions tuned; learning rate in {0.1,0.01,0.001,0.0001}; scale in {1,10,100,1000,10000,100000}; top 100,000 tags; 1km radius; 10x negatives (capped at 1000); tuned for F1 or Spearman",
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "geographic_context": "Models use spatial proximity to create hierarchical rankings or zone-based embeddings.",
  "key_difference": "Focuses on text (Flickr tags) and structured data, unlike prior methods using spatial ordering, hotspots, or POI co-occurrence.",
  "location_embedding": "Adapts GloVe: tags as context words; learns location vectors via positive/negative tag pairs; negative examples improve representation.",
  "model_components": {
    "category_constraint": "Same-category locations are close in embedding space",
    "numerical_component": "Includes climate, elevation, population, avg. temp, precip, solar rad, wind speed, water vapor pressure",
    "tag_component": "Uses weighted bag-of-words and tag selection"
  },
  "performance_note": "Flickr tags match scientific data in predictive value; combining both improves results, but simple concatenation is suboptimal.",
  "results_summary": "EGEL-All outperforms all baselines; PPMI > GloVe; negative examples and selection improve performance; selection boosts regression; BOW-Tags sometimes better, especially with rare user-specific tags; GloVe worse on small corpora; negative examples help small corpora; rare tags critical for some tasks",
  "structured_data": "180 features: 5+15+44 CORINE land cover classes (level 1–3), 116 soil types; each location has one class at each level and one soil type.",
  "tag_selection": "KL divergence selects relevant tags; Bayesian smoothing for sparse counts.",
  "tag_weighting": "Gaussian kernel for spatial proximity; PPMI for tag-location relevance; weights by distance and relevance.",
  "variants": {
    "BOW_All": "Bag-of-words + structured data",
    "BOW_KL_Tags": "Bag-of-words with selection",
    "BOW_Tags": "Bag-of-words with same weighting",
    "EGEL_All": "Full model with tags and structured data",
    "EGEL_KL_Tags_NS": "Tags + negatives + selection",
    "EGEL_Tags": "Only tags, no negatives, no selection",
    "EGEL_Tags_NS": "Tags + negatives",
    "GloVe": "Uses tag co-occurrence counts instead of embedding"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 643 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates provide a rich, scalable source of environmental data, enabling the modeling of urban and natural landscapes through real-world human-perceived scenery. This work advances environmental modeling by introducing EGEL (Embedding GEographic Locations), a vector space model that learns geographic location representations directly from Flickr tags, integrating them with structured environmental data such as climate, elevation, and land cover. Unlike traditional bag-of-words approaches, EGEL uses tag co-occurrence patterns inspired by GloVe, treating tags as context and locations as target words, while incorporating numerical and categorical features through linear mappings and proximity constraints.
>
> The model includes 180 categorical features: five CORINE land cover classes at levels 1, 2, and 3, and 116 soil types from SoilGrids. Each location belongs to exactly four categories—one CORINE class at each level and one soil type—ensuring structured consistency. Numerical features such as average temperature, precipitation, solar radiation, wind speed, and water vapor pressure are modeled via linear mappings from location vectors, with values normalized using z-scores. Categorical features enforce proximity in embedding space, ensuring locations with the same land cover or soil type are close, mimicking semantic relationships in knowledge graphs.
>
> The model is evaluated across three binary classification tasks: species distribution (using Natura 2000 sites), soil type, and CORINE land cover at all levels, and five regression tasks: climate features and scenicness from the ScenicOrNot dataset. All experiments use SVMs for classification and SVR for regression, with data split into two-thirds training, one-sixth testing, and one-sixth tuning. Parameters are tuned using F1 score for classification and Spearman correlation for regression. For regression, numerical features are discretized into bins (e.g., temperature at 5°C and 15°C), and scenicness is split into three classes (below 3, 3–7, above 7).
>
> EGEL-All, which combines tags and structured data, consistently outperforms baselines including BOW-Tags, GloVe, and BOW-All. The PPMI-based smoothing with spatial proximity improves robustness over sparse tag data, while negative examples and term selection—based on Kullback-Leibler divergence—further enhance performance, especially in regression tasks. Notably, term selection removes photography-specific tags, focusing on those relevant to environmental properties. Despite EGEL’s strength, BOW-Tags sometimes outperforms EGEL-KL(Tags+NS), suggesting that rare, user-specific tags may carry unique predictive value lost in embeddings. This highlights a trade-off between generalization and specificity in tag-based modeling.
>
> Results show that embeddings outperform bag-of-words when both tag and structured data are used, though GloVe performs poorly on small tag corpora. The addition of negative examples in EGEL-Tags+NS and EGEL-KL(Tags+NS) significantly improves performance, addressing the limitations of standard co-occurrence models. Overall, EGEL demonstrates that integrating textual descriptions from Flickr with scientific data enables more accurate, scalable, and nuanced environmental predictions.

</details>

<details><summary>2,048 tokens · JSON · 1047 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "additional_structured_data": "180 categorical features: 5 CORINE land cover classes (levels 1–3), 116 soil types (SoilGrids); each location belongs to exactly one class at each level and one soil type.",
  "conclusion": "Proposed EGEL model effectively integrates Flickr tags and structured data (numerical and categorical) for geographic embeddings, achieving superior performance in predicting environmental features and scenicness.",
  "evaluation_tasks": [
    {
      "corine_land_cover": "Predicts CORINE classes (levels 1–3) using same locations; binary classification; no CORINE features used in embedding",
      "soil_type": "Predicts soil type using same locations; binary classification; no soil features used in embedding",
      "species_distribution": "Predicts 100 species across Europe using Natura 2000 sites (26,425 locations); binary classification"
    },
    {
      "climate_regression": "Predicts 5 climate features (temp, precip, solar rad, wind speed, water vapor); same locations; no climate features used in embedding",
      "scenicness": "Predicts scenicness from ScenicOrNot (191,605 locations) with georeferenced Flickr photos within 1 km; regression with scores discretized at 3/7 and 3/5/7"
    }
  ],
  "experimental_setup": {
    "data_split": "2/3 training, 1/6 testing, 1/6 tuning",
    "discretization": "Climate features discretized at thresholds (e.g., temp: 5/15; precip: 50/100; wind: 3/5)",
    "evaluation_metrics": "F1 score for classification, Spearman correlation for regression",
    "model": "SVMs for classification, SVR for regression",
    "optimization": "Adagrad, 30 iterations; dimensions tuned via validation; parameters for numerical/categorical components tuned from predefined sets",
    "smoothing_parameter": "Selected via tuning data",
    "tag_selection": "Top 100,000 tags selected; radius set to 1 km; negative examples: 10× positive, capped at 1000 per region"
  },
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "geographic_context": "Models consider spatial proximity (e.g., distances between POIs) to create hierarchical preference rankings or zone-based embeddings.",
  "key_difference": "Unlike prior work focusing on POI ordering or activity prediction, this work embeds locations using Flickr tags and scientific data, with optimized fusion rather than simple concatenation.",
  "location_embedding": "Adapts GloVe model: tags act as context words, location vectors are learned via objective function including positive and negative tag-location pairs; only tags appearing near a location are used to reduce computational load.",
  "model_components": {
    "category_constraint": "Ensures locations of the same category are close in embedding space",
    "numerical_component": "Incorporates structured environmental features (e.g., climate, elevation)",
    "tag_component": "Encodes location via Flickr tags weighted by spatial proximity and association"
  },
  "numerical_features": "Five climate features: avg. temperature, precipitation, solar radiation, wind speed, water vapor pressure; modeled via linear mapping from location vectors with z-score normalization.",
  "poi_embedding_methods": [
    "CBOW with traffic-based zones to generate zone vectors for land use prediction",
    "CrossMap with spatio-temporal hotspots using spatial/temporal neighborhood averaging and graph-based embeddings for activity prediction",
    "Skip-gram for POI types based on nearby POI type co-occurrence"
  ],
  "results_summary": "EGEL-All outperforms all baselines across all tasks. PPMI weighting in EGEL-Tags improves over GloVe. Negative examples and term selection boost performance, especially in regression. BOW-Tags sometimes outperforms EGEL variants, suggesting rare, user-specific tags are valuable. GloVe performs better on large tag corpora, worse on small ones; negative examples in EGEL mitigate this.",
  "structured_data": "Nine numerical features: latitude, longitude, elevation, population, and five climate-related variables; used alongside Flickr tags to represent locations.",
  "tag_selection": "Applies KL divergence to select tags most relevant to target properties (e.g., land cover), using Bayesian smoothing for sparse tag counts and maximum likelihood for location probabilities.",
  "tag_weighting": "Uses Gaussian kernel for spatial proximity and PPMI for tag-location association; counts tag occurrences within a radius, weighted by distance, and adjusts for tag popularity and location frequency.",
  "variants": {
    "BOW_All": "BOW with structured data",
    "BOW_KL_Tags": "BOW with term selection",
    "BOW_Tags": "Bag-of-words with tag weighting",
    "EGEL": "Full method using tags, structured data, negative examples, and term selection",
    "EGEL_All": "Full method with all components",
    "EGEL_KL_Tags_NS": "Tags with negative examples and term selection",
    "EGEL_Tags": "Only Flickr tags, no negative examples, no feature selection",
    "EGEL_Tags_NS": "Tags with negative examples",
    "GloVe": "Uses tag co-occurrence counts near locations, no negative examples"
  }
}
~~~~

</details>

### Update 4 of 4

<details><summary>Source passage 4</summary>

> Schockaert has been supported by ERC Starting Grant 637277.

</details>

<details><summary>512 tokens · Paragraphs · 370 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS data enable geographic embeddings using PPMI-weighted co-occurrence patterns, with spatial smoothing and Gaussian kernels to capture proximity and relevance. Tags are filtered via Kullback-Leibler divergence to retain only those relevant to land cover and environmental features, reducing noise. Negative examples are added at 10× positive counts (capped at 1,000 per region) to improve sparse data modeling. Numerical features—temperature, precipitation, wind speed, solar radiation, water vapor pressure—are predicted via linear mappings from location vectors after z-score normalization. Categorical features include CORINE land cover (levels 1–3) and 116 soil types; each location belongs to exactly one class at each level and one soil type. Locations with the same category are constrained to be close in embedding space. Evaluation uses SVMs for classification and SVR for regression. Tasks include predicting 100 species, soil type, land cover, and scenicness (from ScenicOrNot). Locations are split 2:1:1 for training, testing, and tuning. Hyperparameters are tuned for F1 (classification) or Spearman correlation (regression). For regression, climate features are discretized using thresholds (e.g., 5/15 for temperature). EGEL-All, combining tags and structured data, outperforms all baselines. PPMI and term selection significantly improve accuracy, especially in regression. BOW-Tags sometimes outperforms embeddings, suggesting rare, user-specific tags carry predictive value. Negative examples and term selection enhance performance, particularly in low-tag-occurrence areas. The model effectively integrates textual and structured data for accurate environmental predictions. This work was supported by an ERC Starting Grant (637277) awarded to Schockaert.

</details>

<details><summary>512 tokens · JSON · 421 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "comparison": "EGEL-All outperforms all baselines; GloVe fails without modification; tag-based embeddings with spatial weighting and negative examples improve predictive accuracy.",
  "funding": "Schockaert's work supported by ERC Starting Grant 637277",
  "key_approach": "Adapt GloVe to learn location vectors using Flickr tags with PPMI, Gaussian kernel smoothing, negative examples, and KL divergence filtering; integrate numerical (climate, wind, vapor) and categorical (CORINE land cover, soil types) features via linear mappings and proximity constraints.",
  "main_hypothesis": "Semantic and spatial relationships in textual and structured environmental data enhance embedding quality over simple concatenation.",
  "motivation": "Embeddings capture complex, multi-source relationships (tags, climate, land cover, soil) better than bag-of-words, enabling richer environmental modeling.",
  "performance": "EGEL-All dominates in classification (species, soil, land cover) and regression (climate, scenicness); term selection and negative examples boost regression performance; BOW-Tags occasionally outperforms embeddings, especially with rare, user-specific tags.",
  "related_work": "Prior work uses Flickr for POI ranking or land use; few integrate structured data into embeddings; BIBREF7 provides baseline methodology.",
  "spatial_smoothing": "Gaussian kernel weights tag relevance by distance; PPMI handles sparse tag data; negative examples improve robustness.",
  "structured_data_integration": "Numerical features (temp, precipitation, etc.) mapped via linear functions after z-score normalization; categorical features (CORINE, soil) enforce category proximity in embedding space.",
  "term_selection": "KL divergence selects top 100,000 tags relevant to target features; reduces noise from photography-specific tags; improves regression performance.",
  "use_case": "Predict species distribution, soil type, land cover, climate, and scenicness using Flickr tags and environmental datasets.",
  "value_proposition": "Embeddings enable interpretable, scalable, and data-integrated models that outperform bag-of-words by capturing semantic, spatial, and categorical relationships; term selection and negative examples are critical for accuracy."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 729 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates offer a rich, real-world source of environmental data, enabling detailed modeling of urban and natural landscapes. Tags provide contextual descriptions—such as land cover, landmarks, or place names—while GPS data delivers precise geographic placement. Combined, they allow inference of environmental conditions like temperature, vegetation, and land use. Unlike traditional manual analysis, our approach uses automated tag processing with semantic understanding, moving beyond simple frequency counts to capture meaning through vector space embeddings.
>
> We develop EGEL (Embedding Geographic Locations), a model that learns location vectors using Flickr tags, numerical environmental features, and categorical land cover and soil data. Tags are processed via spatially smoothed pointwise mutual information (PPMI), which accounts for co-occurrence in nearby areas, addressing sparse tag data. Negative examples—tag pairs where a tag does not appear near a location—are included to improve robustness. A Kullback-Leibler divergence-based filter selects only ecologically relevant tags, removing noise from user-specific or equipment-related content. The model integrates three components: tag-based vectors, numerical features (like temperature, precipitation, wind speed, solar radiation, and water vapor pressure), and categorical constraints ensuring locations with the same land cover or soil type are close in vector space.
>
> The dataset includes 180 categorical features: five CORINE land cover classes at levels 1, 2, and 3, and 116 soil types from SoilGrids. Each location belongs to exactly four categories—one CORINE class at each level and one soil type. Numerical features are modeled via linear mappings from location vectors, with values normalized using z-scores. For categorical features, proximity constraints ensure that locations sharing a category are close in embedding space. These constraints are formalized through objective functions that optimize both classification and regression performance.
>
> We evaluate on three binary classification tasks: species distribution (using Natura 2000 sites), soil type, and CORINE land cover at all levels. We also assess five regression tasks: climate features and scenicness from the ScenicOrNot dataset. All experiments use SVMs for classification and SVR for regression, with data split into two-thirds training, one-sixth testing, and one-sixth tuning. Parameters are tuned using F1 score for classification and Spearman correlation for regression. Negative examples are set at 10 times positive examples (capped at 1000 per region), and tag selection is limited to the top 100,000 tags.
>
> Results show EGEL-All, the full model combining tags and structured data, consistently outperforms baselines. EGEL-Tags with negative examples and term selection improves performance, especially in regression tasks. Notably, term selection leads to significant gains in predicting climate and scenicness. While embeddings generally outperform bag-of-words (BoW) models, BoW-Tags sometimes achieves better results, suggesting that rare, user-specific tags may carry valuable predictive signals. This highlights a trade-off: embeddings lose some specificity but gain generalization. GloVe performs better on large tag corpora but worse on sparse ones, a gap our method closes with negative sampling.
>
> Our work demonstrates that Flickr tags, when processed with semantic and spatial awareness, can be effectively integrated with structured environmental data to create powerful, predictive representations of natural environments. The model enables accurate predictions of species, soil, land cover, and climate, showing that user-generated content can serve as a meaningful signal in ecological modeling. This research was supported by an ERC Starting Grant (637277) awarded to Schockaert.

</details>

<details><summary>1,024 tokens · JSON · 809 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "conclusion": "EGEL integrates Flickr tags and structured data effectively; outperforms baselines in all prediction tasks; term selection and negatives key for regression; rare tags may be more informative than general ones",
  "evaluation_tasks": [
    {
      "corine_land_cover": "Predicts CORINE classes (levels 1–3); binary classification; no CORINE features used",
      "soil_type": "Predicts soil type; binary classification; no soil features used",
      "species_distribution": "Predicts 100 species using Natura 2000 sites (26,425 locations); binary classification"
    },
    {
      "climate_regression": "Predicts 5 climate features; no climate features used in embedding",
      "scenicness_regression": "Predicts scenicness from ScenicOrNot (191,605 locations); scores discretized at 3/7; climate values discretized (e.g., temp: 5/15)"
    }
  ],
  "experimental_setup": "SVMs for classification, SVR for regression; 2/3 training, 1/6 test, 1/6 tuning; Adagrad, 30 iterations; dimensions tuned; learning rate in {0.1,0.01,0.001,0.0001}; scale in {1,10,100,1000,10000,100000}; top 100,000 tags; 1km radius; 10x negatives (capped at 1000); tuned for F1 or Spearman",
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "funding": "Schockaert has been supported by ERC Starting Grant 637277",
  "geographic_context": "Models use spatial proximity to create hierarchical rankings or zone-based embeddings.",
  "key_difference": "Focuses on text (Flickr tags) and structured data, unlike prior methods using spatial ordering, hotspots, or POI co-occurrence.",
  "location_embedding": "Adapts GloVe: tags as context words; learns location vectors via positive/negative tag pairs; negative examples improve representation.",
  "model_components": {
    "category_constraint": "Same-category locations are close in embedding space",
    "numerical_component": "Includes climate, elevation, population, avg. temp, precip, solar rad, wind speed, water vapor pressure",
    "tag_component": "Uses weighted bag-of-words and tag selection"
  },
  "performance_note": "Flickr tags match scientific data in predictive value; combining both improves results, but simple concatenation is suboptimal.",
  "results_summary": "EGEL-All outperforms all baselines; PPMI > GloVe; negative examples and selection improve performance; selection boosts regression; BOW-Tags sometimes better, especially with rare user-specific tags; GloVe worse on small corpora; negative examples help small corpora; rare tags critical for some tasks",
  "structured_data": "180 features: 5+15+44 CORINE land cover classes (level 1–3), 116 soil types; each location has one class at each level and one soil type.",
  "tag_selection": "KL divergence selects relevant tags; Bayesian smoothing for sparse counts.",
  "tag_weighting": "Gaussian kernel for spatial proximity; PPMI for tag-location relevance; weights by distance and relevance.",
  "variants": {
    "BOW_All": "Bag-of-words + structured data",
    "BOW_KL_Tags": "Bag-of-words with selection",
    "BOW_Tags": "Bag-of-words with same weighting",
    "EGEL_All": "Full model with tags and structured data",
    "EGEL_KL_Tags_NS": "Tags + negatives + selection",
    "EGEL_Tags": "Only tags, no negatives, no selection",
    "EGEL_Tags_NS": "Tags + negatives",
    "GloVe": "Uses tag co-occurrence counts instead of embedding"
  }
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 522 stored · 1 attempt(s) · accepted</summary>

> Flickr tags and GPS coordinates offer a rich, scalable source of environmental data, enabling detailed modeling of urban and natural landscapes through human-perceived scenery. EGEL (Embedding GEographic Locations) advances this by learning geographic representations directly from Flickr tags, combining them with structured environmental data like climate, elevation, and land cover. Unlike traditional bag-of-words methods, EGEL uses tag co-occurrence patterns inspired by GloVe, treating tags as context and locations as target words. It integrates 180 categorical features—five CORINE land cover classes at levels 1, 2, and 3, and 116 soil types from SoilGrids—where each location belongs to exactly four categories, ensuring consistency. Numerical features such as temperature, precipitation, solar radiation, wind speed, and water vapor pressure are modeled via linear mappings, normalized using z-scores. Categorical features enforce proximity in embedding space, ensuring locations with similar land cover or soil types are close, reflecting semantic relationships.
>
> The model is evaluated on three binary classification tasks—species distribution, soil type, and CORINE land cover—and five regression tasks, including climate variables and scenicness from ScenicOrNot. SVMs are used for classification, SVR for regression, with data split into two-thirds training, one-sixth testing, and one-sixth tuning. Parameters are optimized using F1 score for classification and Spearman correlation for regression. For regression, numerical features are discretized into bins (e.g., temperature at 5°C and 15°C), and scenicness is categorized into three levels: below 3, 3–7, and above 7. EGEL-All, which combines Flickr tags and structured data, consistently outperforms baselines such as BOW-Tags, GloVe, and BOW-All. PPMI-based smoothing with spatial proximity improves robustness in sparse tag environments, while negative examples and term selection—based on Kullback-Leibler divergence—enhance performance, especially in regression. Term selection removes photography-specific tags, focusing on those relevant to environmental properties.
>
> Despite its strengths, BOW-Tags sometimes outperforms EGEL-KL(Tags+NS), suggesting rare, user-specific tags may hold unique predictive value lost in embedding models. This reveals a trade-off between generalization and specificity. EGEL demonstrates that merging textual descriptions from Flickr with scientific data enables more accurate, scalable, and nuanced environmental predictions. The work is supported by an ERC Starting Grant (637277) awarded to Schockaert.

</details>

<details><summary>2,048 tokens · JSON · 1069 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "additional_structured_data": "180 categorical features: 5 CORINE land cover classes (levels 1–3), 116 soil types (SoilGrids); each location belongs to exactly one class at each level and one soil type.",
  "conclusion": "Proposed EGEL model effectively integrates Flickr tags and structured data (numerical and categorical) for geographic embeddings, achieving superior performance in predicting environmental features and scenicness.",
  "evaluation_tasks": [
    {
      "corine_land_cover": "Predicts CORINE classes (levels 1–3) using same locations; binary classification; no CORINE features used in embedding",
      "soil_type": "Predicts soil type using same locations; binary classification; no soil features used in embedding",
      "species_distribution": "Predicts 100 species across Europe using Natura 2000 sites (26,425 locations); binary classification"
    },
    {
      "climate_regression": "Predicts 5 climate features (temp, precip, solar rad, wind speed, water vapor); same locations; no climate features used in embedding",
      "scenicness": "Predicts scenicness from ScenicOrNot (191,605 locations) with georeferenced Flickr photos within 1 km; regression with scores discretized at 3/7 and 3/5/7"
    }
  ],
  "experimental_setup": {
    "data_split": "2/3 training, 1/6 testing, 1/6 tuning",
    "discretization": "Climate features discretized at thresholds (e.g., temp: 5/15; precip: 50/100; wind: 3/5)",
    "evaluation_metrics": "F1 score for classification, Spearman correlation for regression",
    "model": "SVMs for classification, SVR for regression",
    "optimization": "Adagrad, 30 iterations; dimensions tuned via validation; parameters for numerical/categorical components tuned from predefined sets",
    "smoothing_parameter": "Selected via tuning data",
    "tag_selection": "Top 100,000 tags selected; radius set to 1 km; negative examples: 10× positive, capped at 1000 per region"
  },
  "flickr_tag_analysis": "Flickr tags describe place characteristics (names, landmarks, land cover) and supplement scientific data in climate, land cover, species occurrence, and scenicness prediction.",
  "funding": "Schockaert has been supported by ERC Starting Grant 637277",
  "geographic_context": "Models consider spatial proximity (e.g., distances between POIs) to create hierarchical preference rankings or zone-based embeddings.",
  "key_difference": "Unlike prior work focusing on POI ordering or activity prediction, this work embeds locations using Flickr tags and scientific data, with optimized fusion rather than simple concatenation.",
  "location_embedding": "Adapts GloVe model: tags act as context words, location vectors are learned via objective function including positive and negative tag-location pairs; only tags appearing near a location are used to reduce computational load.",
  "model_components": {
    "category_constraint": "Ensures locations of the same category are close in embedding space",
    "numerical_component": "Incorporates structured environmental features (e.g., climate, elevation)",
    "tag_component": "Encodes location via Flickr tags weighted by spatial proximity and association"
  },
  "numerical_features": "Five climate features: avg. temperature, precipitation, solar radiation, wind speed, water vapor pressure; modeled via linear mapping from location vectors with z-score normalization.",
  "poi_embedding_methods": [
    "CBOW with traffic-based zones to generate zone vectors for land use prediction",
    "CrossMap with spatio-temporal hotspots using spatial/temporal neighborhood averaging and graph-based embeddings for activity prediction",
    "Skip-gram for POI types based on nearby POI type co-occurrence"
  ],
  "results_summary": "EGEL-All outperforms all baselines across all tasks. PPMI weighting in EGEL-Tags improves over GloVe. Negative examples and term selection boost performance, especially in regression. BOW-Tags sometimes outperforms EGEL variants, suggesting rare, user-specific tags are valuable. GloVe performs better on large tag corpora, worse on small ones; negative examples in EGEL mitigate this.",
  "structured_data": "Nine numerical features: latitude, longitude, elevation, population, and five climate-related variables; used alongside Flickr tags to represent locations.",
  "tag_selection": "Applies KL divergence to select tags most relevant to target properties (e.g., land cover), using Bayesian smoothing for sparse tag counts and maximum likelihood for location probabilities.",
  "tag_weighting": "Uses Gaussian kernel for spatial proximity and PPMI for tag-location association; counts tag occurrences within a radius, weighted by distance, and adjusts for tag popularity and location frequency.",
  "variants": {
    "BOW_All": "BOW with structured data",
    "BOW_KL_Tags": "BOW with term selection",
    "BOW_Tags": "Bag-of-words with tag weighting",
    "EGEL": "Full method using tags, structured data, negative examples, and term selection",
    "EGEL_All": "Full method with all components",
    "EGEL_KL_Tags_NS": "Tags with negative examples and term selection",
    "EGEL_Tags": "Only Flickr tags, no negative examples, no feature selection",
    "EGEL_Tags_NS": "Tags with negative examples",
    "GloVe": "Uses tag co-occurrence counts near locations, no negative examples"
  }
}
~~~~

</details>
