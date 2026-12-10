# QASPER paper 1809.00530

Public block 6 · 4 source chunks · [Exact data and annotations](1a1ac0aba08ac8.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/1a1ac0aba08ac8.md)

## Questions

<a name="q-c92d96ed55bc5dcd92f963d3c5d26e52661b74e71090f24a"></a>

### What are the source and target domains?

Question ID `c92d96ed55bc5dcd92f963d3c5d26e52661b74e71090f24a`

<details><summary>References and reader answers</summary>

**Accepted references**

- Book, electronics, beauty, music, IMDB, Yelp, cell phone, baby, DVDs, kitchen
- we use set 1 of the source domain as the only source with sentiment label information during training, and we evaluate the trained model on set 1 of the target domain, Book (BK), Electronics (E), Beauty (BT), and Music (M)

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | Book, DVDs, Electronics, and Kitchen | 50.00 |
| 1,024 original reader, JSON | Book, DVD, Electronics, Kitchen | 40.00 |
| 2,048 original reader, paragraphs | Book, DVDs, Electronics, and Kitchen | 50.00 |
| 2,048 original reader, JSON | Book, DVDs, Electronics, Kitchen | 53.33 |
| 1,024 selected reader, paragraphs | Book, DVDs, Electronics, and Kitchen | 50.00 |
| 1,024 selected reader, JSON | Book, DVD, Electronics, Kitchen | 40.00 |
| Full paper, 1024 reader | unanswerable | 0.00 |
| Full paper, 1024 selected reader | Book, Electronics, Beauty, and Music | 50.00 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | unanswerable | 0.00 |
| Full paper, stock reader | The source and target domains are not explicitly defined in the article. | 13.04 |
| stock recent text | Source and target domains are not explicitly specified in the article. | 13.04 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | Source and target domains are not specified in the article. | 13.33 |
| stock json | Source domains: Book, DVDs, Electronics, Kitchen; Target domain: Not specified. | 38.10 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · cites_float

Figure or table citation

> Table 1: Summary of datasets.

> Most previous works BIBREF0 , BIBREF1 , BIBREF6 , BIBREF7 , BIBREF29 carried out experiments on the Amazon benchmark released by Blitzer et al. ( BIBREF0 ). The dataset contains 4 different domains: Book (B), DVDs (D), Electronics (E), and Kitchen (K). Following their experimental settings, we consider the binary classification task to predict whether a review is positive or negative on the target domain. Each domain consists of 1000 positive and 1000 negative reviews respectively. We also allow 4000 unlabeled reviews to be used for both the source and the target domains, of which the positive and negative reviews are balanced as well, following the settings in previous works. We construct 12 cross-domain sentiment classification tasks and split the labeled data in each domain into a training set of 1600 reviews and a test set of 400 reviews. The classifier is trained on the training set of the source domain and is evaluated on the test set of the target domain. The comparison results are shown in Table TABREF37 .

**Annotation 2** · text

> Small-scale datasets: Our new dataset was derived from the large-scale Amazon datasets released by McAuley et al. ( BIBREF24 ). It contains four domains: Book (BK), Electronics (E), Beauty (BT), and Music (M). Each domain contains two datasets. Set 1 contains 6000 instances with exactly balanced class labels, and set 2 contains 6000 instances that are randomly sampled from the large dataset, preserving the original label distribution, which we believe better reflects the label distribution in real life. The examples in these two sets do not overlap. Detailed statistics of the generated datasets are given in Table TABREF9 .

> In all our experiments on the small-scale datasets, we use set 1 of the source domain as the only source with sentiment label information during training, and we evaluate the trained model on set 1 of the target domain. Since we cannot control the label distribution of unlabeled data during training, we consider two different settings:

</details>

## Notebook history

### Update 1 of 4

<details><summary>Source passage 1</summary>

> Introduction
> In practice, it is often difficult and costly to annotate sufficient training data for diverse application domains on-the-fly. We may have sufficient labeled data in an existing domain (called the source domain), but very few or no labeled data in a new domain (called the target domain). This issue has motivated research on cross-domain sentiment classification, where knowledge in the source domain is transferred to the target domain in order to alleviate the required labeling effort.
> One key challenge of domain adaptation is that data in the source and target domains are drawn from different distributions. Thus, adaptation performance will decline with an increase in distribution difference. Specifically, in sentiment analysis, reviews of different products have different vocabulary. For instance, restaurants reviews would contain opinion words such as “tender”, “tasty”, or “undercooked” and movie reviews would contain “thrilling”, “horrific”, or “hilarious”. The intersection between these two sets of opinion words could be small which makes domain adaptation difficult.
> Several techniques have been proposed for addressing the problem of domain shifting. The aim is to bridge the source and target domains by learning domain-invariant feature representations so that a classifier trained on a source domain can be adapted to another target domain. In cross-domain sentiment classification, many works BIBREF0 , BIBREF1 , BIBREF2 , BIBREF3 , BIBREF4 utilize a key intuition that domain-specific features could be aligned with the help of domain-invariant features (pivot features). For instance, “hilarious” and “tasty” could be aligned as both of them are relevant to “good”.
> Despite their promising results, these works share two major limitations. First, they highly depend on the heuristic selection of pivot features, which may be sensitive to different applications. Thus the learned new representations may not effectively reduce the domain difference. Furthermore, these works only utilize the unlabeled target data for representation learning while the sentiment classifier was solely trained on the source domain. There have not been many studies on exploiting unlabeled target data for refining the classifier, even though it may contain beneficial information. How to effectively leverage unlabeled target data still remains an important challenge for domain adaptation.
> In this work, we argue that the information from unlabeled target data is beneficial for domain adaptation and we propose a novel Domain Adaptive Semi-supervised learning framework (DAS) to better exploit it. Our main intuition is to treat the problem as a semi-supervised learning task by considering target instances as unlabeled data, assuming the domain distance can be effectively reduced through domain-invariant representation learning. Specifically, the proposed approach jointly performs feature adaptation and semi-supervised learning in a multi-task learning setting. For feature adaptation, it explicitly minimizes the distance between the encoded representations of the two domains. On this basis, two semi-supervised regularizations – entropy minimization and self-ensemble bootstrapping – are jointly employed to exploit unlabeled target data for classifier refinement.
> We evaluate our method rigorously under multiple experimental settings by taking label distribution and corpus size into consideration. The results show that our model is able to obtain significant improvements over strong baselines. We also demonstrate through a series of analysis that the proposed method benefits greatly from incorporating unlabeled target data via semi-supervised learning, which is consistent with our motivation. Our datasets and source code can be obtained from https://github.com/ruidan/DAS.
> Related Work
> Domain Adaptation: The majority of feature adaptation methods for sentiment analysis rely on a key intuition that even though certain opinion words are completely distinct for each domain, they can be aligned if they have high correlation with some domain-invariant opinion words (pivot words) such as “excellent” or “terrible”. Blitzer et al. ( BIBREF0 ) proposed a method based on structural correspondence learning (SCL), which uses pivot feature prediction to induce a projected feature space that works well for both the source and the target domains. The pivot words are selected in a way to cover common domain-invariant opinion words. Subsequent research aims to better align the domain-specific words BIBREF1 , BIBREF5 , BIBREF3 such that the domain discrepancy could be reduced. More recently, Yu and Jiang ( BIBREF4 ) borrow the idea of pivot feature prediction from SCL and extend it to a neural network-based solution with auxiliary tasks. In their experiment, substantial improvement over SCL has been observed due to the use of real-valued word embeddings. Unsupervised representation learning with deep neural networks (DNN) such as denoising autoencoders has also been explored for feature adaptation BIBREF6 , BIBREF7 , BIBREF8 . It has been shown that DNNs could learn transferable representations that disentangle the underlying factors of variation behind data samples.
> Although the aforementioned methods aim to reduce the domain discrepancy, they do not explicitly minimize the distance between distributions, and some of them highly rely on the selection of pivot features. In our method, we formally construct an objective for this purpose. Similar ideas have been explored in many computer vision problems, where the representations of the underlying domains are encouraged to be similar through explicit objectives BIBREF9 , BIBREF10 , BIBREF11 , BIBREF12 , BIBREF13 such as maximum mean discrepancy (MMD) BIBREF14 . In NLP tasks, Li et al. ( BIBREF15 ) and Chen et al. ( BIBREF16 ) both proposed using adversarial training framework for reducing domain difference. In their model, a sub-network is added as a domain discriminator while deep features are learned to confuse the discriminator. The feature adaptation component in our model shares similar intuition with MMD and adversary training. We will show a detailed comparison with them in our experiments.
> Semi-supervised Learning: We attempt to treat domain adaptation as a semi-supervised learning task by considering the target instances as unlabeled data. Some efforts have been initiated on transfer learning from unlabeled data BIBREF17 , BIBREF18 , BIBREF19 . In our model, we reduce the domain discrepancy by feature adaptation, and thereafter adopt semi-supervised learning techniques to learn from unlabeled data. Primarily motivated by BIBREF20 and BIBREF21 , we employed entropy minimization and self-ensemble bootstrapping as regularizations to incorporate unlabeled data. Our experimental results show that both methods are effective when jointly trained with the feature adaptation objective, which confirms to our motivation.
> Notations and Model Overview
> We conduct most of our experiments under an unsupervised domain adaptation setting, where we have no labeled data from the target domain. Consider two sets INLINEFORM0 and INLINEFORM1 . INLINEFORM2 is from the source domain with INLINEFORM3 labeled examples, where INLINEFORM4 is a one-hot vector representation of sentiment label and INLINEFORM5 denotes the number of classes. INLINEFORM6 is from the target domain with INLINEFORM7 unlabeled examples. INLINEFORM8 denotes the total number of training documents including both labeled and unlabeled. We aim to learn a sentiment classifier from INLINEFORM13 and INLINEFORM14 such that the classifier would work well on the target domain. We also present some results under a setting where we assume that a small number of labeled target examples are available (see Figure FIGREF27 ).
> For the proposed model, we denote INLINEFORM0 parameterized by INLINEFORM1 as a neural-based feature encoder that maps documents from both domains to a shared feature space, and INLINEFORM2 parameterized by INLINEFORM3 as a fully connected layer with softmax activation serving as the sentiment classifier. We aim to learn feature representations that are domain-invariant and at the same time discriminative on both domains, thus we simultaneously consider three factors in our objective: (1) minimize the classification error on the labeled source examples; (2) minimize the domain discrepancy; and (3) leverage unlabeled data via semi-supervised learning.
> Suppose we already have the encoded features of documents INLINEFORM0 (see Section SECREF10 ), the objective function for purpose (1) is thus the cross entropy loss on the labeled source examples DISPLAYFORM0
> where INLINEFORM0 denotes the predicted label distribution. In the following subsections, we will explain how to perform feature adaptation and domain adaptive semi-supervised learning in details for purpose (2) and (3) respectively.
> Feature Adaptation
> Unlike prior works BIBREF0 , BIBREF4 , our method does not attempt to align domain-specific words through pivot words. In our preliminary experiments, we found that word embeddings pre-trained on a large corpus are able to adequately capture this information. As we will later show in our experiments, even without adaptation, a naive neural network classifier with pre-trained word embeddings can already achieve reasonably good results.
> We attempt to explicitly minimize the distance between the source and target feature representations ( INLINEFORM0 and INLINEFORM1 ). A few methods from literature can be applied such as Maximum Mean Discrepancy (MMD) BIBREF14 or adversary training BIBREF15 , BIBREF16 . The main idea of MMD is to estimate the distance between two distributions as the distance between sample means of the projected embeddings in Hilbert space. MMD is implicitly computed through a characteristic kernel, which is used to ensure that the sample mean is injective, leading to the MMD being zero if and only if the distributions are identical. In our implementation, we skip the mapping procedure induced by a characteristic kernel for simplifying the computation and learning. We simply estimate the distribution distance as the distance between the sample means in the current embedding space. Although this approximation cannot preserve all statistical features of the underlying distributions, we find it performs comparably to MMD on our problem. The following equations formally describe the feature adaptation loss INLINEFORM2 : DISPLAYFORM0
> INLINEFORM0 normalization is applied on the mean representations INLINEFORM1 and INLINEFORM2 , rescaling the vectors such that all entries sum to 1. We

</details>

<details><summary>512 tokens · Paragraphs · 394 stored · 1 attempt(s) · accepted</summary>

> Cross-domain sentiment classification addresses the challenge of transferring knowledge from a labeled source domain to a labeled-free target domain, where data distributions differ significantly due to domain-specific vocabulary. For example, restaurant reviews use words like “tender” or “undercooked,” while movie reviews feature “thrilling” or “hilarious,” with limited overlap that complicates alignment. Existing methods rely on pivot features—domain-invariant words like “excellent” or “terrible”—to align domain-specific terms, but such selections are heuristic and application-dependent, often leading to suboptimal performance. These approaches typically train classifiers only on source data, ignoring the potential of unlabeled target data for improving model generalization.
>
> To overcome these limitations, we propose Domain Adaptive Semi-supervised learning (DAS), a framework that treats domain adaptation as a semi-supervised task. DAS jointly performs feature adaptation and classifier refinement using both labeled source data and unlabeled target data. It minimizes the distance between source and target feature distributions through a simplified version of Maximum Mean Discrepancy, estimating distribution divergence via sample mean distances in the embedding space. This approach avoids complex kernel mappings while maintaining effectiveness. Beyond feature alignment, DAS incorporates two semi-supervised regularizations: entropy minimization and self-ensemble bootstrapping, which leverage unlabeled target data to refine the sentiment classifier by encouraging consistent predictions.
>
> The model uses a neural encoder to map documents into a shared feature space and a classifier to assign sentiment labels. The overall objective balances three components: classification accuracy on source data, domain discrepancy reduction, and semi-supervised learning from unlabeled target instances. Experimental results show significant improvements over baseline methods, especially when unlabeled target data is effectively utilized. Analysis confirms that incorporating unlabeled data enhances domain adaptation performance, validating the core motivation. The method is evaluated across varying label distributions and corpus sizes, demonstrating robustness. Code and datasets are available at https://github.com/ruidan/DAS.

</details>

<details><summary>512 tokens · JSON · 294 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Unlabeled target data significantly improves performance, confirming the benefit of semi-supervised learning in domain adaptation.",
  "core_intuition": "Treat domain adaptation as a semi-supervised task by leveraging unlabeled target data to reduce domain gap through domain-invariant representations.",
  "evaluation": "Validated across multiple settings with varying label distributions and corpus sizes; outperforms strong baselines.",
  "feature_adaptation": "Minimizes distance between source and target feature distributions using a simplified version of MMD (sample mean distance in embedding space), without explicit kernel mapping.",
  "key_issue": "Domain-specific features differ significantly, and pivot feature alignment is heuristic, sensitive to applications, and often ineffective.",
  "limitations_of_prior_work": "Reliance on manually selected pivot features; underutilization of unlabeled target data for classifier refinement.",
  "problem": "Cross-domain sentiment classification faces challenges due to distribution shifts between source and target domains, where data have different vocabularies (e.g., restaurant vs. movie reviews) and limited labeled target data.",
  "proposed_solution": "Domain Adaptive Semi-supervised (DAS) framework that jointly performs feature adaptation and semi-supervised learning via multi-task learning.",
  "resources": "Datasets and code available at https://github.com/ruidan/DAS",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize classification error on labeled source data",
    "minimize domain discrepancy",
    "leverage unlabeled target data for classifier refinement"
  ]
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 503 stored · 1 attempt(s) · accepted</summary>

> Cross-domain sentiment classification addresses the challenge of transferring knowledge from a source domain with labeled data to a target domain with scarce or no labels. A major obstacle is the distribution shift between domains—reviews for restaurants and movies use distinct vocabulary, such as “tender” or “hilarious,” with limited overlap. This makes alignment difficult, especially when relying on heuristic pivot features like “excellent” or “terrible,” which may not generalize well across applications. Existing methods often depend on manually selected pivot words to align domain-specific terms, leading to suboptimal performance and sensitivity to domain differences.
>
> To overcome these limitations, recent work has focused on learning domain-invariant feature representations. Techniques like structural correspondence learning (SCL) and neural network-based pivot prediction aim to align domain-specific words through shared pivot features. Deep neural networks, including denoising autoencoders, have also been used to learn transferable representations that disentangle underlying data variations. However, most of these approaches only use labeled source data to train classifiers and ignore the potential of unlabeled target data. This limits their ability to reduce domain discrepancy and adapt effectively.
>
> We propose a novel Domain Adaptive Semi-supervised (DAS) framework that treats domain adaptation as a semi-supervised learning task. The method jointly performs feature adaptation and classifier refinement using both labeled source data and unlabeled target data. It explicitly minimizes the distance between source and target feature distributions by estimating the difference in sample means in the embedding space—a simplified version of Maximum Mean Discrepancy (MMD). This approach avoids reliance on pivot features and leverages pre-trained word embeddings, which already capture domain-agnostic semantic information.
>
> To exploit unlabeled target data, DAS incorporates two semi-supervised regularizations: entropy minimization and self-ensemble bootstrapping. These techniques encourage the model to produce confident and consistent predictions on unlabeled instances, improving classifier generalization. The model is trained in a multi-task setting that simultaneously minimizes classification error on source data, reduces domain discrepancy, and refines the classifier using unlabeled target examples.
>
> Extensive experiments show that DAS outperforms strong baselines across various settings, including different label distributions and corpus sizes. Analysis confirms that incorporating unlabeled target data significantly improves adaptation performance. The method is evaluated on real-world datasets and is available at https://github.com/ruidan/DAS. By jointly optimizing feature alignment and semi-supervised learning, DAS provides a more robust and effective solution for cross-domain sentiment classification.

</details>

<details><summary>1,024 tokens · JSON · 305 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Results confirm that unlabeled target data significantly improves adaptation performance when used in semi-supervised learning.",
  "core_intuition": "Treat domain adaptation as a semi-supervised task by leveraging unlabeled target data to refine the classifier through domain-invariant feature learning.",
  "dataset_and_code": "Available at https://github.com/ruidan/DAS",
  "evaluation": "Validated across multiple settings with varying label distributions and corpus sizes; outperforms strong baselines.",
  "feature_adaptation": "Minimizes distance between source and target feature representations using a simplified version of MMD (distance between sample means in embedding space), without explicit kernel mapping.",
  "key_issue": "Domain-specific features differ significantly, and pivot word alignment methods are heuristic, sensitive to applications, and often ineffective.",
  "limitations_of_prior_work": [
    "Heavy reliance on heuristic pivot feature selection",
    "Only use unlabeled target data for representation learning, not for classifier refinement"
  ],
  "problem": "Cross-domain sentiment classification faces challenges due to distribution shifts between source and target domains, where data have different vocabularies (e.g., restaurant vs. movie reviews) and limited labeled target data.",
  "proposed_solution": "Domain Adaptive Semi-supervised learning (DAS) framework that jointly performs feature adaptation and semi-supervised learning via multi-task learning.",
  "semi_supervised_techniques": [
    "Entropy minimization",
    "Self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "Minimize classification error on labeled source data",
    "Minimize domain discrepancy via feature adaptation",
    "Refine classifier using unlabeled target data via semi-supervised regularizations"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 446 stored · 1 attempt(s) · accepted</summary>

> Cross-domain sentiment classification addresses the challenge of transferring knowledge from a labeled source domain—like restaurant reviews—to a target domain with scarce or no labeled data, such as movie reviews. The core issue is that data from different domains follow distinct distributions due to unique vocabulary; for example, “tender” or “undercooked” appear in restaurant reviews, while “thrilling” or “hilarious” dominate movie reviews. These domain-specific terms often have little overlap, making direct transfer difficult. To bridge this gap, prior methods rely on pivot features—domain-invariant words like “excellent” or “terrible”—to align opinion expressions across domains. Techniques such as structural correspondence learning (SCL) and neural pivot prediction use these pivot words to create shared feature spaces. However, such methods depend heavily on heuristic pivot selection, which can vary by application and may not effectively reduce domain differences.
>
> A key limitation of existing approaches is that they only train the sentiment classifier on source data, ignoring the potential value of unlabeled target data. While unlabeled examples could contain useful signals about domain patterns, they are underutilized. This work proposes Domain Adaptive Semi-supervised learning (DAS), a framework that treats domain adaptation as a semi-supervised task. DAS jointly performs feature adaptation and classifier refinement using both labeled source data and unlabeled target data. It minimizes the distance between source and target feature distributions through a simplified version of Maximum Mean Discrepancy (MMD), estimating domain difference via sample mean alignment in the embedding space. This approach avoids complex kernel mappings while maintaining strong performance.
>
> To leverage unlabeled data, DAS incorporates two semi-supervised regularizations: entropy minimization and self-ensemble bootstrapping. Entropy reduction encourages confident predictions, while self-ensemble improves stability by combining multiple model predictions. These techniques are trained alongside feature adaptation, enabling the model to refine its classifier using target data. Experimental results show significant improvements over baseline methods across various label distributions and corpus sizes. The gains confirm that unlabeled target data are valuable for reducing domain discrepancy. The method is evaluated on multiple settings, including scenarios with limited labeled target data, and is available at https://github.com/ruidan/DAS.

</details>

<details><summary>2,048 tokens · JSON · 292 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Results confirm that unlabeled target data significantly improves adaptation performance through semi-supervised learning.",
  "core_intuition": "Treat domain adaptation as a semi-supervised task by leveraging unlabeled target data to refine the sentiment classifier.",
  "dataset_and_code": "Available at https://github.com/ruidan/DAS",
  "evaluation": "Validated across multiple settings with varying label distributions and corpus sizes; outperforms strong baselines.",
  "feature_adaptation": "Minimizes distance between source and target feature representations using a simplified version of MMD (distance between sample means in embedding space), without explicit kernel mapping.",
  "key_issue": "Domain-specific features differ significantly, and pivot feature alignment is heuristic, sensitive to applications, and often ineffective.",
  "limitations_of_prior_work": "Existing methods rely heavily on manually selected pivot features and only use unlabeled target data for representation learning, not for refining the classifier.",
  "problem": "Cross-domain sentiment classification faces challenges due to distribution shifts between source and target domains, where data have different vocabularies (e.g., restaurant vs. movie reviews) and limited labeled target data.",
  "proposed_solution": "Domain Adaptive Semi-supervised learning (DAS) framework that jointly performs feature adaptation and semi-supervised learning via multi-task learning.",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize classification error on labeled source data",
    "minimize domain discrepancy",
    "leverage unlabeled target data for classifier refinement"
  ]
}
~~~~

</details>

### Update 2 of 4

<details><summary>Source passage 2</summary>

> adopt a symmetric version of KL divergence BIBREF12 as the distance function. Given two distribution vectors INLINEFORM3 , INLINEFORM4 .
> Domain Adaptive Semi-supervised Learning (DAS)
> We attempt to exploit the information in target data through semi-supervised learning objectives, which are jointly trained with INLINEFORM0 and INLINEFORM1 . Normally, to incorporate target data, we can minimize the cross entropy loss between the true label distributions INLINEFORM2 and the predicted label distributions INLINEFORM3 over target samples. The challenge here is that INLINEFORM4 is unknown, and thus we attempt to estimate it via semi-supervised learning. We use entropy minimization and bootstrapping for this purpose. We will later show in our experiments that both methods are effective, and jointly employing them overall yields the best results.
> Entropy Minimization: In this method, INLINEFORM0 is estimated as the predicted label distribution INLINEFORM1 , which is a function of INLINEFORM2 and INLINEFORM3 . The loss can thus be written as DISPLAYFORM0
> Assume the domain discrepancy can be effectively reduced through feature adaptation, by minimizing the entropy penalty, training of the classifier is influenced by the unlabeled target data and will generally maximize the margins between the target examples and the decision boundaries, increasing the prediction confidence on the target domain.
> Self-ensemble Bootstrapping: Another way to estimate INLINEFORM0 corresponds to bootstrapping. The idea is to estimate the unknown labels as the predictions of the model learned from the previous round of training. Bootstrapping has been explored for domain adaptation in previous works BIBREF18 , BIBREF19 . However, in their methods, domain discrepancy was not explicitly minimized via feature adaptation. Applying bootstrapping or other semi-supervised learning techniques in this case may worsen the results as the classifier can perform quite bad on the target data.
> [t] Pseudocode for training DAS INLINEFORM0 , INLINEFORM1 , INLINEFORM2 , INLINEFORM3 INLINEFORM4 = ensembling momentum, INLINEFORM5 INLINEFORM6 = weight ramp-up function INLINEFORM7 INLINEFORM8 INLINEFORM9 each minibatch INLINEFORM10 , INLINEFORM11 , INLINEFORM12 in
> INLINEFORM0 , INLINEFORM1 , INLINEFORM2 compute loss INLINEFORM3 on INLINEFORM4 compute loss INLINEFORM5 on INLINEFORM6 compute loss INLINEFORM7 on INLINEFORM8 compute loss INLINEFORM9 on INLINEFORM10 INLINEFORM11
> update network parameters INLINEFORM0 , for INLINEFORM1 INLINEFORM2 INLINEFORM3
> Inspired by the ensembling method proposed in BIBREF21 , we estimate INLINEFORM0 by forming ensemble predictions of labels during training, using the outputs on different training epochs. The loss is formulated as follows: DISPLAYFORM0
> where INLINEFORM0 denotes the estimated labels computed on the ensemble predictions from different epochs. The loss is applied on all documents. It serves for bootstrapping on the unlabeled target data, and it also serves as a regularization that encourages the network predictions to be consistent in different training epochs. INLINEFORM1 is jointly trained with INLINEFORM2 , INLINEFORM3 , and INLINEFORM4 . Algorithm SECREF6 illustrates the overall training process of the proposed domain adaptive semi-supervised learning (DAS) framework.
> In Algorithm SECREF6 , INLINEFORM0 , INLINEFORM1 , and INLINEFORM2 are weights to balance the effects of INLINEFORM3 , INLINEFORM4 , and INLINEFORM5 respectively. INLINEFORM6 and INLINEFORM7 are constant hyper-parameters. We set INLINEFORM8 as a Gaussian curve to ramp up the weight from 0 to INLINEFORM9 . This is to ensure the ramp-up of the bootstrapping loss component is slow enough in the beginning of the training. After each training epoch, we compute INLINEFORM10 which denotes the predictions made by the network in current epoch, and then the ensemble prediction INLINEFORM11 is updated as a weighted average of the outputs from previous epochs and the current epoch, with recent epochs having larger weight. For generating estimated labels INLINEFORM12 , INLINEFORM13 is converted to a one-hot vector where the entry with the maximum value is set to one and other entries are set to zeros. The self-ensemble bootstrapping is a generalized version of bootstrappings that only use the outputs from the previous round of training BIBREF18 , BIBREF19 . The ensemble prediction is likely to be closer to the correct, unknown labels of the target data.
> CNN Encoder Implementation
> We have left the feature encoder INLINEFORM0 unspecified, for which, a few options can be considered. In our implementation, we adopt a one-layer CNN structure from previous works BIBREF22 , BIBREF4 , as it has been demonstrated to work well for sentiment classification tasks. Given a review document INLINEFORM1 consisting of INLINEFORM2 words, we begin by associating each word with a continuous word embedding BIBREF23 INLINEFORM3 from an embedding matrix INLINEFORM4 , where INLINEFORM5 is the vocabulary size and INLINEFORM6 is the embedding dimension. INLINEFORM7 is jointly updated with other network parameters during training. Given a window of dense word embeddings INLINEFORM8 , the convolution layer first concatenates these vectors to form a vector INLINEFORM9 of length INLINEFORM10 and then the output vector is computed by Equation ( EQREF11 ): DISPLAYFORM0
> INLINEFORM0 , INLINEFORM1 is the parameter set of the encoder INLINEFORM2 and is shared across all windows of the sequence. INLINEFORM3 is an element-wise non-linear activation function. The convolution operation can capture local contextual dependencies of the input sequence and the extracted feature vectors are similar to INLINEFORM4 -grams. After the convolution operation is applied to the whole sequence, we obtain a list of hidden vectors INLINEFORM5 . A max-over-time pooling layer is applied to obtain the final vector representation INLINEFORM6 of the input document.
> Datasets and Experimental Settings
> Existing benchmark datasets such as the Amazon benchmark BIBREF0 typically remove reviews with neutral labels in both domains. This is problematic as the label information of the target domain is not accessible in an unsupervised domain adaptation setting. Furthermore, removing neutral instances may bias the dataset favorably for max-margin-based algorithms like ours, since the resulting dataset has all uncertain labels removed, leaving only high confidence examples. Therefore, we construct new datasets by ourselves. The results on the original Amazon benchmark is qualitatively similar, and we present them in Appendix SECREF6 for completeness since most of previous works reported results on it.
> Small-scale datasets: Our new dataset was derived from the large-scale Amazon datasets released by McAuley et al. ( BIBREF24 ). It contains four domains: Book (BK), Electronics (E), Beauty (BT), and Music (M). Each domain contains two datasets. Set 1 contains 6000 instances with exactly balanced class labels, and set 2 contains 6000 instances that are randomly sampled from the large dataset, preserving the original label distribution, which we believe better reflects the label distribution in real life. The examples in these two sets do not overlap. Detailed statistics of the generated datasets are given in Table TABREF9 .
> In all our experiments on the small-scale datasets, we use set 1 of the source domain as the only source with sentiment label information during training, and we evaluate the trained model on set 1 of the target domain. Since we cannot control the label distribution of unlabeled data during training, we consider two different settings:
> Setting (1): Only set 1 of the target domain is used as the unlabeled set. This tells us how the method performs in a condition when the target domain has a close-to-balanced label distribution. As we also evaluate on set 1 of the target domain, this is also considered as a transductive setting.
> Setting (2): Set 2 from both the source and target domains are used as unlabeled sets. Since set 2 is directly sampled from millions of reviews, it better reflects real-life sentiment distribution.
> Large-scale datasets: We further conduct experiments on four much larger datasets: IMDB (I), Yelp2014 (Y), Cell Phone (C), and Baby (B). IMDB and Yelp2014 were previously used in BIBREF25 , BIBREF26 . Cell phone and Baby are from the large-scale Amazon dataset BIBREF24 , BIBREF27 . Detailed statistics are summarized in Table TABREF9 . We keep all reviews in the original datasets and consider a transductive setting where all target examples are used for both training (without label information) and evaluation. We perform sampling to balance the classes of labeled source data in each minibatch INLINEFORM3 during training.
> Selection of Development Set
> Ideally, the development set should be drawn from the same distribution as the test set. However, under the unsupervised domain adaptation setting, we do not have any labeled target data at training phase which could be used as development set. In all of our experiments, for each pair of domains, we instead sample 1000 examples from the training set of the source domain as development set. We train the network for a fixed number of epochs, and the model with the minimum classification error on this development set is saved for evaluation. This approach works well on most of the problems since the target domain is supposed to behave like the source domain if the domain difference is effectively reduced.
> Another problem is how to select the values for hyper-parameters. If we tune INLINEFORM0 and INLINEFORM1 directly on the development set from the source domain, most likely both of them will be set to 0, as unlabeled target data is not helpful for improving in-domain accuracy of the source domain. Other neural network models also have the same problem for hyper-parameter tuning. Therefore, our strategy is to use the development set from the target domain to optimize INLINEFORM2 and INLINEFORM3 for one problem (e.g., we

</details>

<details><summary>512 tokens · Paragraphs · 374 stored · 1 attempt(s) · accepted</summary>

> Domain Adaptive Semi-supervised Learning (DAS) addresses cross-domain sentiment classification by jointly leveraging labeled source data and unlabeled target data to improve generalization across domains with divergent vocabularies. Instead of relying on heuristic pivot words, DAS uses a symmetric KL divergence to measure domain discrepancy between source and target feature distributions, estimating divergence via sample mean distances in embedding space without complex kernel mappings. The framework trains a CNN encoder to map text into a shared feature space, capturing local contextual patterns through convolutional operations and max-over-time pooling, with a one-layer structure proven effective for sentiment tasks.
>
> DAS incorporates two semi-supervised objectives: entropy minimization and self-ensemble bootstrapping. Entropy minimization estimates the true label distribution of the target domain by minimizing cross-entropy between predicted and true distributions, encouraging consistent predictions and maximizing margins on target data. Self-ensemble bootstrapping improves label estimation by forming ensemble predictions across training epochs, with recent epochs weighted more heavily, leading to more reliable estimates of unknown labels. These methods are jointly optimized with a balanced loss function, where weights are ramped up gradually to avoid early overfitting.
>
> Experiments use newly constructed datasets derived from Amazon reviews, preserving real-world label distributions, including balanced and randomly sampled sets. Small-scale tests compare performance under two settings: one with balanced target labels (transductive) and another with realistic, unbalanced distributions. Large-scale experiments include IMDB, Yelp, Cell Phone, and Baby datasets, using all target data for training and evaluation. Hyperparameters are tuned using a target-domain development set, avoiding bias from source-only data. Results show DAS outperforms baselines, especially when unlabeled target data is effectively utilized, validating its robustness and effectiveness in real-world domain adaptation scenarios. Code and datasets are available at https://github.com/ruidan/DAS.

</details>

<details><summary>512 tokens · JSON · 479 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Unlabeled target data enhances performance by enabling semi-supervised learning, reducing domain gap through domain-invariant features and improving classifier confidence.",
  "core_intuition": "Domain adaptation is treated as a semi-supervised task using unlabeled target data; feature alignment and classifier refinement are jointly optimized via multi-task learning.",
  "dataset_details": "New datasets derived from Amazon reviews with balanced and realistic label distributions; large-scale datasets include IMDB, Yelp2014, Cell Phone, Baby; all target data used in training and evaluation in transductive setting.",
  "evaluation": "Validated on small-scale (6k instances, balanced/realistic label distributions) and large-scale (IMDB, Yelp, Cell Phone, Baby) datasets; outperforms baselines in both transductive and real-world label distribution settings.",
  "feature_adaptation": "Uses symmetric KL divergence between source and target feature distributions as distance metric; feature encoder is a one-layer CNN capturing local contextual patterns via convolution and max-over-time pooling.",
  "hyperparameter_tuning": "Tuned on target domain development set (1000 sampled source examples) to avoid overfitting to source domain performance.",
  "key_issue": "Domain-specific features differ; pivot alignment remains heuristic and application-dependent.",
  "label_estimation": "Bootstrapping estimates target labels via ensemble predictions across training epochs; uses weighted average of past and current predictions to improve stability and accuracy.",
  "limitations_of_prior_work": "Relies on manually selected pivot features; underutilizes unlabeled target data for label estimation.",
  "problem": "Cross-domain sentiment classification suffers from distribution shifts (e.g., restaurant vs. movie reviews) and limited labeled target data.",
  "proposed_solution": "Domain Adaptive Semi-supervised (DAS) framework jointly adapts features and refines classifier using unlabeled target data via entropy minimization and self-ensemble bootstrapping.",
  "resources": "Datasets and code available at https://github.com/ruidan/DAS",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize classification error on labeled source data",
    "minimize domain discrepancy",
    "estimate target label distribution via unlabeled data"
  ],
  "training_pseudocode": "Iterate over epochs: compute loss on labeled source, target cross-entropy, and bootstrapped label estimation; update parameters with ramp-up weight for bootstrapping loss; ensemble predictions improve label estimation and model consistency."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 642 stored · 1 attempt(s) · accepted</summary>

> Cross-domain sentiment classification transfers knowledge from labeled source domains to target domains with limited or no labels, but faces challenges due to distribution shifts—such as distinct vocabulary in restaurant and movie reviews. Traditional methods rely on heuristic pivot words like “excellent” or “terrible,” which often fail to generalize across domains. To address this, recent approaches use domain-invariant feature learning, such as structural correspondence or neural pivot prediction, but most only leverage labeled source data, ignoring the potential of unlabeled target data to reduce domain discrepancy.
>
> We propose Domain Adaptive Semi-supervised (DAS), a framework that treats domain adaptation as a semi-supervised task, jointly optimizing feature alignment and classifier refinement using both labeled source and unlabeled target data. Instead of relying on pivot features, DAS uses pre-trained word embeddings to capture domain-agnostic semantics. It minimizes the distance between source and target feature distributions via a symmetric KL divergence, estimating the difference in sample means in embedding space—a simplified version of Maximum Mean Discrepancy (MMD). This enables effective domain alignment without domain-specific heuristics.
>
> To exploit unlabeled target data, DAS employs two semi-supervised regularizations: entropy minimization and self-ensemble bootstrapping. Entropy minimization estimates the true label distribution by minimizing prediction uncertainty, encouraging the model to produce confident, consistent outputs. This leads to larger margins between target examples and decision boundaries, improving generalization. Self-ensemble bootstrapping improves label estimation by forming ensemble predictions across training epochs, with recent epochs given higher weight. This generalized version of bootstrapping yields more accurate estimates than single-round predictions and avoids performance degradation due to poor target-domain classifier accuracy.
>
> The model uses a one-layer CNN encoder to extract local contextual features from text. Each word is mapped to a continuous embedding, and convolutional layers capture n-gram-like patterns through sliding windows. A max-over-time pooling layer then produces a fixed-length document representation. The framework is trained in a multi-task setting that simultaneously minimizes source classification error, reduces domain discrepancy, and refines the classifier using unlabeled target data.
>
> We construct new datasets from the Amazon benchmark to avoid bias from removing neutral labels, which is critical in unsupervised settings. Our small-scale datasets include Book, Electronics, Beauty, and Music, with two versions per domain: one with balanced labels and one preserving real-world label distributions. Experiments show that using unlabeled target data—especially from the real-life distribution (set 2)—significantly improves performance. For large-scale datasets like IMDB, Yelp2014, Cell Phone, and Baby, all target reviews are used for training and evaluation in a transductive setting, with class balancing applied during minibatch training.
>
> For hyper-parameter tuning, we use a target-domain development set sampled from the training data to optimize weights. This avoids overfitting to source-domain performance and ensures better adaptation. The final model is selected based on minimal classification error on this development set. Results show DAS consistently outperforms baselines across diverse settings, demonstrating robustness and effectiveness in real-world cross-domain sentiment classification. The framework is available at https://github.com/ruidan/DAS.

</details>

<details><summary>1,024 tokens · JSON · 523 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "DAS framework improves cross-domain sentiment classification by leveraging unlabeled target data through semi-supervised learning, validated on both small and large-scale datasets.",
  "cnn_encoder": "One-layer CNN with word embeddings; captures local context via convolution on word windows, outputs max-pooled document representation resembling n-grams",
  "core_intuition": "Use symmetric KL divergence as domain discrepancy metric and jointly train feature adaptation and classifier refinement via entropy minimization and self-ensemble bootstrapping.",
  "dataset_and_code": "Available at https://github.com/ruidan/DAS; new datasets built from Amazon reviews with balanced and realistic label distributions; original Amazon benchmark results in Appendix.",
  "evaluation": "Outperforms baselines across diverse settings; effective in both transductive and real-life label distribution scenarios; development set sampled from source domain to avoid label bias.",
  "feature_adaptation": "Minimizes domain discrepancy using symmetric KL divergence between source and target feature distributions, with CNN encoder capturing local contextual patterns via convolution and max-over-time pooling.",
  "hyperparameter_tuning": "Optimized using target domain development set to avoid overfitting to source domain performance; weight ramp-up function gradually increases bootstrapping loss to ensure stable training",
  "key_issue": "Target domain label distribution is unknown and inaccessible; prior methods fail to properly incorporate unlabeled data due to poor classifier initialization or lack of domain alignment.",
  "limitations_of_prior_work": [
    "No explicit domain discrepancy minimization in bootstrapping methods",
    "Over-reliance on heuristic pivot features",
    "Bias from removing neutral labels in benchmark datasets"
  ],
  "problem": "Distribution shifts between domains (e.g., restaurant vs. movie reviews) and limited labeled target data hinder accurate sentiment classification.",
  "proposed_solution": "Domain Adaptive Semi-supervised Learning (DAS) framework that jointly optimizes feature adaptation and classifier refinement using entropy minimization and self-ensemble bootstrapping.",
  "realistic_label_distribution": "Set 2 (randomly sampled) used in experiments to reflect real-world label imbalance; set 1 used for balanced evaluation",
  "selection_of_development_set": "1000 source domain samples used as development set due to lack of labeled target data; model with lowest error on development set is selected for evaluation",
  "semi_supervised_techniques": [
    "Entropy minimization: estimates target label distribution via predicted outputs, reduces entropy to increase prediction confidence",
    "Self-ensemble bootstrapping: uses ensemble predictions across training epochs to estimate labels, improves consistency and accuracy"
  ],
  "training_objectives": [
    "Minimize classification error on labeled source data",
    "Minimize domain discrepancy via symmetric KL divergence",
    "Refine classifier using unlabeled target data via entropy and ensemble-based semi-supervised losses"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 614 stored · 1 attempt(s) · accepted</summary>

> Cross-domain sentiment classification transfers knowledge from labeled source domains—like restaurant reviews—to target domains with scarce labels, such as movie reviews. Domain-specific terms like “tender” or “undercooked” in restaurant reviews contrast with “thrilling” or “hilarious” in movie reviews, creating distinct linguistic distributions that hinder direct transfer. To align these domains, prior methods use pivot features—domain-invariant words like “excellent” or “terrible”—to build shared feature spaces. However, such approaches rely on heuristic pivot selection, which varies by domain and may not fully reduce domain gaps.
>
> This work introduces Domain Adaptive Semi-supervised Learning (DAS), a framework that jointly trains a sentiment classifier on labeled source data and unlabeled target data. DAS minimizes domain discrepancy using a simplified version of Maximum Mean Discrepancy (MMD), estimating feature distribution differences via sample mean alignment in embedding space without complex kernel mappings. The method leverages two semi-supervised regularizations: entropy minimization and self-ensemble bootstrapping. Entropy minimization reduces prediction uncertainty by encouraging confident outputs, while self-ensemble bootstrapping improves stability by combining predictions across training epochs. These objectives are trained alongside feature adaptation, allowing the model to refine its classifier using unlabeled target data.
>
> DAS uses a symmetric KL divergence as its distance metric between distribution vectors, enabling effective domain alignment. The classifier is trained to minimize cross-entropy loss between true and predicted label distributions over target samples, with the true label distribution estimated via semi-supervised techniques. Entropy minimization estimates the true distribution as the predicted one, promoting higher confidence and larger margins between target examples and decision boundaries. Self-ensemble bootstrapping estimates labels from ensemble predictions across epochs, with recent epochs weighted more heavily. This approach yields more reliable label estimates than single-round predictions and improves consistency across training phases.
>
> The model employs a one-layer CNN encoder to extract local contextual features. Each word is mapped to a continuous embedding, and convolutional layers capture n-gram-like patterns through sliding windows. A max-over-time pooling layer then produces a final document-level representation. The encoder is shared across all input sequences and jointly updated with the classifier.
>
> Experiments are conducted on custom-built datasets derived from Amazon reviews, including Book, Electronics, Beauty, and Music domains. Two settings are tested: one with balanced target labels (set 1), and another with real-world label distributions (set 2). Larger-scale datasets—IMDB, Yelp2014, Cell Phone, and Baby—are also evaluated in a transductive setting where all target data are used for training and evaluation. Hyperparameters are tuned using a target-domain development set, avoiding overfitting to source-domain performance. The development set is sampled from the source domain to simulate target distribution, and the model with lowest error on this set is selected for evaluation. Results show consistent gains over baselines, confirming the value of unlabeled target data in reducing domain discrepancy. The framework is available at https://github.com/ruidan/DAS.

</details>

<details><summary>2,048 tokens · JSON · 487 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "DAS improves cross-domain sentiment classification by leveraging unlabeled target data through semi-supervised learning, validated across diverse settings and outperforming baselines.",
  "core_intuition": "Treat domain adaptation as a semi-supervised task using unlabeled target data to refine both feature representations and classifier decisions.",
  "dataset_and_code": "New datasets built from Amazon reviews (Book, Electronics, Beauty, Music, IMDB, Yelp2014, Cell Phone, Baby); small-scale with balanced and realistic label distributions; large-scale with full data retention; code at https://github.com/ruidan/DAS",
  "evaluation": "Validated on small-scale and large-scale datasets with realistic label distributions; performs well in transductive settings; development set sampled from source domain due to lack of labeled target data.",
  "feature_adaptation": "Uses symmetric KL divergence between source and target feature distributions as distance metric; feature encoder is a one-layer CNN capturing local word contexts via convolution and max-over-time pooling.",
  "hyperparameter_tuning": "Optimized using target domain development set to avoid overfitting to source domain performance; weight ramp-up function gradually increases bootstrapping loss to ensure stable training.",
  "key_issue": "Domain-specific features differ significantly; pivot feature alignment remains heuristic and application-dependent.",
  "limitations_of_prior_work": "Relies on manually selected pivot features; uses unlabeled data only for representation learning, not classifier refinement.",
  "note_on_neutral_labels": "Original Amazon datasets remove neutral labels, which biases results toward high-confidence examples; new datasets preserve neutral labels to reflect real-world sentiment distribution.",
  "problem": "Distribution shifts between domains (e.g., restaurant vs. movie reviews) and limited labeled target data hinder performance.",
  "proposed_solution": "Domain Adaptive Semi-supervised Learning (DAS) framework jointly adapts features and refines classifier via multi-task learning with entropy minimization and self-ensemble bootstrapping.",
  "pseudocode": "Train DAS with ensemble predictions from multiple epochs; compute losses on labeled source, unlabeled target, and bootstrapped labels; update parameters; ensemble prediction is a weighted average of past and current epoch outputs with recent epochs having higher weight; estimated labels derived from argmax of ensemble outputs.",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize classification error on labeled source data",
    "minimize domain discrepancy via feature adaptation",
    "estimate target label distribution using unlabeled data for classifier refinement"
  ]
}
~~~~

</details>

### Update 3 of 4

<details><summary>Source passage 3</summary>

> only do this on E INLINEFORM4 BK), and fix their values on the other problems. This setting assumes that we have at least two labeled domains such that we can optimize the hyper-parameters, and then we fix them for other new unlabeled domains to transfer to.
> Training Details and Hyper-parameters
> We initialize word embeddings using the 300-dimension GloVe vectors supplied by Pennington et al., ( BIBREF28 ), which were trained on 840 billion tokens from the Common Crawl. For each pair of domains, the vocabulary consists of the top 10000 most frequent words. For words in the vocabulary but not present in the pre-trained embeddings, we randomly initialize them.
> We set hyper-parameters of the CNN encoder following previous works BIBREF22 , BIBREF4 without specific tuning on our datasets. The window size is set to 3 and the size of the hidden layer is set to 300. The nonlinear activation function is Relu. For regularization, we also follow their settings and employ dropout with probability set to 0.5 on INLINEFORM0 before feeding it to the output layer INLINEFORM1 , and constrain the INLINEFORM2 -norm of the weight vector INLINEFORM3 , setting its max norm to 3.
> On the small-scale datasets and the Aamzon benchmark, INLINEFORM0 and INLINEFORM1 are set to 200 and 1, respectively, tuned on the development set of task E INLINEFORM2 BK under setting 1. On the large-scale datasets, INLINEFORM3 and INLINEFORM4 are set to 500 and 0.2, respectively, tuned on I INLINEFORM5 Y. We use a Gaussian curve INLINEFORM6 to ramp up the weight of the bootstrapping loss INLINEFORM7 from 0 to INLINEFORM8 , where INLINEFORM9 denotes the maximum number of training epochs. We train 30 epochs for all experiments. We set INLINEFORM10 to 3 and INLINEFORM11 to 0.5 for all experiments.
> The batch size is set to 50 on the small-scale datasets and the Amazon benchmark. We increase the batch size to 250 on the large-scale datasets to reduce the number of iterations. RMSProp optimizer with learning rate set to 0.0005 is used for all experiments.
> Models for Comparison
> We compare with the following baselines:
> (1) Naive: A non-domain-adaptive baseline with bag-of-words representations and SVM classifier trained on the source domain.
> (2) mSDA BIBREF7 : This is the state-of-the-art method based on discrete input features. Top 1000 bag-of-words features are kept as pivot features. We set the number of stacked layers to 3 and the corruption probability to 0.5.
> (3) NaiveNN: This is a non-domain-adaptive CNN trained on source domain, which is a variant of our model by setting INLINEFORM0 , INLINEFORM1 , and INLINEFORM2 to zeros.
> (4) AuxNN BIBREF4 : This is a neural model that exploits auxiliary tasks, which has achieved state-of-the-art results on cross-domain sentiment classification. The sentence encoder used in this model is the same as ours.
> (5) ADAN BIBREF16 : This method exploits adversarial training to reduce representation difference between domains. The original paper uses a simple feedforward network as encoder. For fair comparison, we replace it with our CNN-based encoder. We train 5 iterations on the discriminator per iteration on the encoder and sentiment classifier as suggested in their paper.
> (6) MMD: MMD has been widely used for minimizing domain discrepancy on images. In those works BIBREF9 , BIBREF13 , variants of deep CNNs are used for encoding images and the MMDs of multiple layers are jointly minimized. In NLP, adding more layers of CNNs may not be very helpful and thus those models from image-related tasks can not be directly applied to our problem. To compare with MMD-based method, we train a model that jointly minimize the classification loss INLINEFORM0 on the source domain and MMD between INLINEFORM1 and INLINEFORM2 . For computing MMD, we use a Gaussian RBF which is a common choice for characteristic kernel.
> In addition to the above baselines, we also show results of different variants of our model. DAS as shown in Algorithm SECREF6 denotes our full model. DAS-EM denotes the model with only entropy minimization for semi-supervised learning (set INLINEFORM0 ). DAS-SE denotes the model with only self-ensemble bootstrapping for semi-supervised learning (set INLINEFORM1 ). FANN (feature-adaptation neural network) denotes the model without semi-supervised learning performed (set both INLINEFORM2 and INLINEFORM3 to zeros).
> Main Results
> Figure FIGREF17 shows the comparison of adaptation results (see Appendix SECREF7 for the exact numerical numbers). We report classification accuracy on the small-scale dataset. For the large-scale dataset, macro-F1 is instead used since the label distribution in the test set is extremely unbalanced. Key observations are summarized as follows. (1) Both DAS-EM and DAS-SE perform better in most cases compared with ADAN, MDD, and FANN, in which only feature adaptation is performed. This demonstrates the effectiveness of the proposed domain adaptive semi-supervised learning framework. DAS-EM is more effective than DAS-SE in most cases, and the full model DAS with both techniques jointly employed overall has the best performance. (2) When comparing the two settings on the small-scale dataset, all domain-adaptive methods generally perform better under setting 1. In setting 1, the target examples are balanced in classes, which can provide more diverse opinion-related features. However, when considering unsupervised domain adaptation, we should not presume the label distribution of the unlabeled data. Thus, it is necessary to conduct experiments using datasets that reflect real-life sentiment distribution as what we did on setting2 and the large-scale dataset. Unfortunately, this is ignored by most of previous works. (3) Word-embeddings are very helpful, as we can see even NaiveNN can substantially outperform mSDA on most tasks.
> To see the effect of semi-supervised learning alone, we also conduct experiments by setting INLINEFORM0 to eliminate the effect of feature adaptation. Both entropy minimization and bootstrapping perform very badly in this setting. Entropy minimization gives almost random predictions with accuracy below 0.4, and the results of bootstrapping are also much lower compared to NaiveNN. This suggests that the feature adaptation component is essential. Without it, the learned target representations are less meaningful and discriminative. Applying semi-supervised learning in this case is likely to worsen the results.
> Further Analysis
> In Figure FIGREF23 , we show the change of accuracy with respect to the percentage of unlabeled data used for training on three particular problems under setting 1. The value at INLINEFORM0 denotes the accuracies of NaiveNN which does not utilize any target data. For DAS, we observe a nonlinear increasing trend where the accuracy quickly improves at the beginning, and then gradually stabilizes. For other methods, this trend is less obvious, and adding more unlabeled data sometimes even worsen the results. This finding again suggests that the proposed approach can better exploit the information from unlabeled data.
> We also conduct experiments under a setting with a small number of labeled target examples available. Figure FIGREF27 shows the change of accuracy with respect to the number of labeled target examples added for training. We can observe that DAS is still more effective under this setting, while the performance differences to other methods gradually decrease with the increasing number of labeled target examples.
> CNN Filter Analysis
> In this subsection, we aim to better understand DAS by analyzing sentiment-related CNN filters. To do that, 1) we first select a list of the most related CNN filters for predicting each sentiment label (positive, negative neutral). Those filters can be identified according to the learned weights INLINEFORM0 of the output layer INLINEFORM1 . Higher weight indicates stronger relatedness. 2) Recall that in our implementation, each CNN filter has a window size of 3 with Relu activation. We can thus represent each selected filter as a ranked list of trigrams with highest activation values.
> We analyze the CNN filters learned by NaiveNN, FANN and DAS respectively on task E INLINEFORM0 BT under setting 1. We focus on E INLINEFORM1 BT for study because electronics and beauty are very different domains and each of them has a diverse set of domain-specific sentiment expressions. For each method, we identify the top 10 most related filters for each sentiment label, and extract the top trigrams of each selected filter on both source and target domains. Since labeled source examples are used for training, we find the filters learned by the three methods capture similar expressions on the source domain, containing both domain-invariant and domain-specific trigrams. On the target domain, DAS captures more target-specific expressions compared to the other two methods. Due to space limitation, we only present a small subset of positive-sentiment-related filters in Table TABREF34 . The complete results are provided in Appendix SECREF8 . From Table TABREF34 , we can observe that the filters learned by NaiveNN are almost unable to capture target-specific sentiment expressions, while FANN is able to capture limited target-specific words such as “clean” and “scent”. The filters learned by DAS are more domain-adaptive, capturing diverse sentiment expressions in the target domain.
> Conclusion
> In this work, we propose DAS, a novel framework that jointly performs feature adaptation and semi-supervised learning. We have demonstrated through multiple experiments that DAS can better leverage unlabeled data, and achieve substantial improvements over baseline

</details>

<details><summary>512 tokens · Paragraphs · 341 stored · 2 attempt(s) · accepted</summary>

> Domain Adaptive Semi-supervised Learning (DAS) improves cross-domain sentiment classification using labeled source and unlabeled target data. It measures domain discrepancy via symmetric KL divergence in embedding space, avoiding complex kernel mappings. A CNN encoder with window size 3, hidden layer size 300, and ReLU activation maps text to shared features. Dropout (0.5) and weight max-norm 3 are applied for regularization. Word embeddings use 300-dim GloVe (840B tokens), top 10,000 words retained; missing words initialized randomly. Hyperparameters tuned on development sets: small-scale uses batch size 50, large-scale uses 250. Learning rate 0.0005 with RMSProp. Bootstrapping loss ramps from 0 to max over 30 epochs via Gaussian curve.
>
> Baselines: Naive (bag-of-words + SVM), mSDA (pivot features), NaiveNN (no adaptation), AuxNN (auxiliary tasks), ADAN (adversarial), MMD (domain discrepancy via RBF). DAS outperforms all, especially DAS-EM and DAS-SE. Full DAS achieves best performance. Entropy minimization and bootstrapping both improve results, but feature adaptation is essential—without it, accuracy drops below 0.4. DAS shows strong gains with unlabeled data, accuracy rises nonlinearly and stabilizes. Performance remains strong even with few labeled target examples. CNN filters reveal DAS captures more target-specific sentiment trigrams than NaiveNN or FANN, especially in domain-divergent tasks like electronics and beauty.

</details>

<details><summary>512 tokens · JSON · 498 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Unlabeled target data boosts performance via semi-supervised learning and feature adaptation.",
  "core_intuition": "DAS jointly adapts features and refines classifier using unlabeled data through entropy minimization and bootstrapping.",
  "dataset_details": "Small-scale (6k, balanced) and large-scale (IMDB, Yelp, Cell Phone, Baby) datasets; macro-F1 used for unbalanced test sets.",
  "evaluation": "Outperforms Naive, mSDA, ADAN, MMD, FANN; DAS with both techniques achieves best results; bootstrapping and entropy improve accuracy; semi-supervised learning alone fails without feature adaptation.",
  "feature_adaptation": "CNN with 300-dim GloVe, top-10k vocab; window 3, hidden 300, ReLU; dropout 0.5, weight max-norm 3; symmetric KL divergence for domain alignment.",
  "filter_analysis": "DAS captures more target-specific trigrams (e.g., 'clean', 'scent') than NaiveNN or FANN; learns domain-invariant and domain-specific patterns; outperforms others in target domain expression.",
  "hyperparameter_tuning": "Tuned on paired domains; small-scale: 200-1; large-scale: 500-0.2; bootstrapping ramped via Gaussian over 30 epochs; batch size 50 or 250; RMSProp lr=0.0005.",
  "key_issue": "Prior work uses manual pivot features; DAS improves by leveraging unlabeled data.",
  "label_estimation": "Bootstrapped via ensemble predictions; weighted average improves stability.",
  "limitations_of_prior_work": "Fixed pivot features, ignore real-world label imbalance.",
  "problem": "Domain shifts (e.g., electronics vs. beauty) and scarce labeled target data.",
  "proposed_solution": "DAS jointly adapts features and refines classifier using unlabeled data via entropy and bootstrapping.",
  "resources": "Code and datasets at https://github.com/ruidan/DAS",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize source error",
    "minimize domain gap",
    "estimate target labels via bootstrapping"
  ],
  "training_pseudocode": "30 epochs: compute source loss, target cross-entropy, bootstrapped label loss; ramp up bootstrapping weight with Gaussian curve; update parameters with combined gradients; ensemble improves consistency."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 740 stored · 1 attempt(s) · accepted</summary>

> DAS (Domain Adaptive Semi-supervised) is a framework for cross-domain sentiment classification that jointly optimizes feature alignment and classifier refinement using both labeled source and unlabeled target data. Unlike traditional methods relying on heuristic pivot words like “excellent” or “terrible,” DAS uses pre-trained 300-dimensional GloVe embeddings—trained on 840 billion tokens from Common Crawl—to capture domain-agnostic semantics. The model’s vocabulary is limited to the top 10,000 most frequent words, with out-of-vocabulary words randomly initialized. A one-layer CNN encoder extracts local contextual features via sliding windows of size 3, followed by max-over-time pooling to generate fixed-length document representations.
>
> DAS minimizes domain discrepancy using symmetric KL divergence to estimate the difference in sample means in embedding space, a simplified version of Maximum Mean Discrepancy (MMD). This enables effective alignment without domain-specific heuristics. To leverage unlabeled target data, DAS employs two semi-supervised regularizations: entropy minimization, which reduces prediction uncertainty and encourages confident outputs, and self-ensemble bootstrapping, where ensemble predictions across training epochs are weighted by their recency. The bootstrapping loss is ramped up using a Gaussian curve over training epochs, with a maximum of 30 epochs used in all experiments.
>
> The model is trained in a multi-task setting that simultaneously minimizes source classification error, reduces domain discrepancy, and refines the classifier using unlabeled data. Hyperparameters are set based on prior works: window size is 3, hidden layer size is 300, activation is ReLU, dropout is 0.5, and weight max-norm is 3. On small-scale datasets (Book, Electronics, Beauty, Music), the CNN dimensions are set to 200 and 1, tuned on a development set from task E BK under balanced setting. On large-scale datasets (IMDB, Yelp2014, Cell Phone, Baby), dimensions are 500 and 0.2, tuned on I Y. Batch size is 50 for small-scale and 250 for large-scale. RMSProp with learning rate 0.0005 is used across all experiments.
>
> We compare DAS with baselines including Naive (bag-of-words + SVM), mSDA (pivot-based), NaiveNN (non-domain-adaptive CNN), AuxNN (auxiliary tasks), ADAN (adversarial training), and MMD (domain discrepancy via Gaussian RBF kernel). DAS consistently outperforms all baselines, especially in real-world label distributions. DAS-EM (entropy only) and DAS-SE (bootstrapping only) improve over ADAN and MMD, with DAS (full model) achieving the best performance. Entropy minimization is more effective than bootstrapping, and both are essential—removing either leads to poor performance, with entropy minimization dropping below 0.4 accuracy.
>
> Experiments show that DAS better exploits unlabeled data, with accuracy rising nonlinearly and stabilizing, unlike other methods where adding more unlabeled data sometimes degrades performance. Even with few labeled target examples, DAS remains effective. CNN filter analysis reveals that DAS captures more target-specific sentiment trigrams (e.g., “clean,” “scent”) than NaiveNN or FANN, which fail to generalize to target domains. DAS learns both domain-invariant and domain-specific patterns, especially in diverse domains like electronics and beauty. The framework is available at https://github.com/ruidan/DAS.

</details>

<details><summary>1,024 tokens · JSON · 918 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "DAS framework improves cross-domain sentiment classification by jointly optimizing feature adaptation and semi-supervised learning using unlabeled target data, validated on small and large-scale datasets with realistic label distributions.",
  "baseline_comparison": [
    "Naive: BoW + SVM, poor performance",
    "mSDA: discrete features, top 1000 pivot features, 3 layers, 0.5 corruption",
    "NaiveNN: CNN without adaptation, baseline for feature-only model",
    "AuxNN: auxiliary tasks, same encoder as DAS",
    "ADAN: adversarial training with CNN encoder, 5 discriminator updates",
    "MMD: minimizes MMD between domains using Gaussian RBF kernel"
  ],
  "cnn_encoder": "One-layer CNN with 300-dim GloVe embeddings; window size 3, hidden layer size 300, ReLU activation; dropout (0.5) and weight max-norm (3) for regularization",
  "cnn_filter_analysis": "Top 10 filters per sentiment label identified via output layer weights; filters represent trigrams with highest activation; DAS learns more target-specific expressions than NaiveNN or FANN; source domain filters capture both invariant and specific trigrams; target domain expressions are more diverse in DAS",
  "core_intuition": "Use symmetric KL divergence for domain alignment and self-ensemble bootstrapping with entropy minimization to refine classifier via unlabeled data; feature adaptation is essential for meaningful target representations",
  "dataset_and_code": "Datasets from Amazon reviews with balanced (Set 1) and realistic (Set 2) label distributions; trained on top 10,000 frequent words; pre-trained embeddings from Common Crawl (840B tokens); code at https://github.com/ruidan/DAS",
  "evaluation": "Outperforms baselines in both small and large-scale settings; DAS with both entropy and bootstrapping achieves best performance; DAS-EM and DAS-SE outperform ADAN, MMD, and FANN; full DAS model superior to variants; accuracy improves nonlinearly with unlabeled data; robust under limited labeled target examples",
  "feature_adaptation": "Minimizes symmetric KL divergence between source and target feature distributions using CNN encoder with local context capture via convolution and max-over-time pooling",
  "hyperparameter_tuning": "Window size 3, hidden layer 300; batch size 50 (small-scale), 250 (large-scale); learning rate 0.0005, RMSProp optimizer; bootstrapping loss ramped via Gaussian curve from 0 to 1 over 30 epochs; hyper-parameters tuned on development set of task E BK under setting 1 (small-scale), I Y (large-scale)",
  "key_findings": [
    "DAS-EM and DAS-SE outperform ADAN, MMD, FANN; DAS with both techniques performs best",
    "Feature adaptation is essential: without it, entropy and bootstrapping fail; accuracy drops below 0.4",
    "DAS shows nonlinear accuracy gain with unlabeled data; other methods show flat or worsening trends",
    "DAS captures more target-specific sentiment trigrams (e.g., 'clean', 'scent') than NaiveNN or FANN",
    "Performance gap narrows with more labeled target examples but DAS remains superior"
  ],
  "key_issue": "Target label distribution is unknown and inaccessible; prior methods fail due to poor initialization or lack of domain alignment",
  "limitations_of_prior_work": [
    "No explicit domain discrepancy minimization in bootstrapping",
    "Over-reliance on heuristic pivot features",
    "Bias from removing neutral labels in benchmarks"
  ],
  "problem": "Distribution shifts between domains (e.g., restaurant vs. movie) and limited labeled target data hinder accurate classification",
  "proposed_solution": "Domain Adaptive Semi-supervised Learning (DAS) framework that jointly optimizes feature adaptation and classifier refinement via entropy minimization and self-ensemble bootstrapping",
  "realistic_label_distribution": "Set 2 (randomly sampled) used to reflect real-world imbalance; Set 1 for balanced evaluation",
  "selection_of_development_set": "1000 source samples used due to lack of labeled target data; model with lowest error selected for evaluation",
  "semi_supervised_techniques": [
    "Entropy minimization: estimates target labels via predicted outputs, reduces entropy to boost confidence",
    "Self-ensemble bootstrapping: uses ensemble predictions across epochs to improve label consistency"
  ],
  "training_objectives": [
    "Minimize source classification error",
    "Minimize domain discrepancy via symmetric KL divergence",
    "Refine classifier using unlabeled target data via entropy and ensemble-based losses"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 521 stored · 1 attempt(s) · accepted</summary>

> DAS is a domain adaptive semi-supervised learning framework that jointly trains a sentiment classifier on labeled source and unlabeled target data to reduce domain discrepancy. It uses a one-layer CNN encoder to extract local contextual features via sliding windows of size 3, with max-over-time pooling to generate document-level representations. Word embeddings are initialized from 300-dimensional GloVe vectors trained on 840 billion tokens, with rare words randomly initialized. The model employs dropout (0.5) and weight clipping (max norm 3) for regularization, and uses RMSProp with a learning rate of 0.0005. Batch sizes are 50 for small-scale datasets and 250 for large-scale ones, with training conducted over 30 epochs.
>
> The framework minimizes domain discrepancy using symmetric KL divergence between feature distributions and incorporates two semi-supervised regularizations: entropy minimization, which encourages confident predictions by aligning predicted and true label distributions, and self-ensemble bootstrapping, which combines predictions across epochs with recent epochs weighted more heavily. These are trained alongside feature adaptation, with the full DAS model outperforming variants that use only entropy minimization (DAS-EM) or only bootstrapping (DAS-SE). Experiments show that both DAS-EM and DAS-SE outperform baselines like ADAN, MMD, and FANN, with DAS achieving the best results. The feature adaptation component is essential—without it, semi-supervised techniques yield poor performance, with entropy minimization dropping below 40% accuracy.
>
> DAS performs better than baselines on both balanced and real-world label distributions, especially in setting 2 where label imbalance reflects real-world data. On small-scale datasets, DAS shows a nonlinear improvement with increasing unlabeled data, quickly gaining accuracy before stabilizing, while other methods show less consistent gains. Even with few labeled target examples, DAS maintains superior performance. CNN filter analysis reveals that DAS captures more target-specific sentiment expressions—such as “clean” or “scent” in electronics—compared to NaiveNN or FANN, which fail to generalize to domain-specific language. The model’s ability to adapt to target domain nuances makes it particularly effective in cross-domain sentiment classification. Results are reported on Amazon Book, Electronics, Beauty, and Music, as well as large-scale datasets like IMDB and Yelp2014, with hyperparameters tuned on a development set derived from the source domain. The framework is available at https://github.com/ruidan/DAS.

</details>

<details><summary>2,048 tokens · JSON · 848 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "DAS improves cross-domain sentiment classification by jointly adapting features and refining classifiers using unlabeled target data, outperforming baselines across small- and large-scale datasets.",
  "baselines": [
    "Naive (BoW + SVM)",
    "mSDA (top 1000 features, 3 layers, 0.5 corruption)",
    "NaiveNN (CNN, no adaptation)",
    "AuxNN (same encoder as DAS)",
    "ADAN (adversarial, CNN encoder)",
    "MMD (MMD between domains, Gaussian RBF)"
  ],
  "conclusion": "DAS effectively leverages unlabeled data through joint feature adaptation and semi-supervised learning, achieving superior performance over baselines in real-world sentiment classification.",
  "core_intuition": "Leverage unlabeled target data through semi-supervised learning with feature adaptation and entropy minimization to enhance both representation and classification.",
  "dataset_and_code": "Datasets from Amazon (Book, Electronics, Beauty, Music, IMDB, Yelp2014, Cell Phone, Baby) with balanced and realistic label distributions; small-scale with balanced labels, large-scale with unbalanced distributions; code at https://github.com/ruidan/DAS",
  "evaluation": "Validated on small-scale and large-scale datasets; uses macro-F1 for large-scale due to unbalanced labels; performs best in transductive settings with real-world label distributions.",
  "feature_adaptation": "Uses symmetric KL divergence; CNN encoder with 3-window size, 300-hidden layer, ReLU activation; word embeddings from 300-dim GloVe (840B tokens); top 10k vocabulary; missing words randomly initialized; dropout (0.5) and weight max-norm (3) for regularization.",
  "filter_analysis": "DAS learns more domain-adaptive filters; captures diverse target-specific trigrams (e.g., 'clean', 'scent'); NaiveNN misses target-specific expressions; FANN captures limited ones; source domain filters are similar across methods.",
  "hyperparameter_tuning": "Hyperparameters tuned on development set of task E BK under setting 1 (small-scale): INLINEFORM0=200, INLINEFORM1=1; large-scale: INLINEFORM3=500, INLINEFORM4=0.2; bootstrapping loss ramped via Gaussian curve from 0 to INLINEFORM8 over INLINEFORM9 epochs (30 total); batch size 50 (small-scale), 250 (large-scale); RMSProp with lr=0.0005; INLINEFORM10=3, INLINEFORM11=0.5 for all experiments.",
  "key_issue": "Domain-specific features differ; pivot features remain heuristic; unlabeled data used only for representation, not classifier refinement.",
  "limitations_of_prior_work": "Relies on manually selected pivot features; ignores real-world label distribution; fails to exploit unlabeled data effectively.",
  "main_results": "DAS-EM and DAS-SE outperform ADAN, MMD, FANN; DAS (full model) has best performance; DAS-EM > DAS-SE in most cases; feature adaptation is essential—without it, entropy and bootstrapping fail; accuracy improves nonlinearly with unlabeled data; DAS remains effective even with few labeled target examples; DAS captures more target-specific sentiment trigrams than NaiveNN or FANN.",
  "note_on_neutral_labels": "Original Amazon datasets remove neutral labels; new datasets preserve them to reflect real sentiment distribution.",
  "problem": "Distribution shifts between domains and limited labeled target data hinder performance.",
  "proposed_solution": "DAS framework jointly adapts features and refines classifier via entropy minimization and self-ensemble bootstrapping; feature adaptation is essential for meaningful target representations.",
  "pseudocode": "Train with ensemble predictions; compute losses on labeled source, unlabeled target, and bootstrapped labels; update parameters; ensemble is weighted average of past and current outputs (recent epochs weighted higher); estimated labels from argmax of ensemble.",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize source classification error",
    "minimize domain discrepancy via feature adaptation",
    "estimate target label distribution for classifier refinement"
  ]
}
~~~~

</details>

### Update 4 of 4

<details><summary>Source passage 4</summary>

> methods. We have also shown that feature adaptation is an essential component, without which, semi-supervised learning is not able to function properly. The proposed framework could be potentially adapted to other domain adaptation tasks, which is the focus of our future studies.
> Results on Amazon Benchmark
> Most previous works BIBREF0 , BIBREF1 , BIBREF6 , BIBREF7 , BIBREF29 carried out experiments on the Amazon benchmark released by Blitzer et al. ( BIBREF0 ). The dataset contains 4 different domains: Book (B), DVDs (D), Electronics (E), and Kitchen (K). Following their experimental settings, we consider the binary classification task to predict whether a review is positive or negative on the target domain. Each domain consists of 1000 positive and 1000 negative reviews respectively. We also allow 4000 unlabeled reviews to be used for both the source and the target domains, of which the positive and negative reviews are balanced as well, following the settings in previous works. We construct 12 cross-domain sentiment classification tasks and split the labeled data in each domain into a training set of 1600 reviews and a test set of 400 reviews. The classifier is trained on the training set of the source domain and is evaluated on the test set of the target domain. The comparison results are shown in Table TABREF37 .
> Numerical Results of Figure
> Due to space limitation, we only show results in figures in the paper. All numerical numbers used for plotting Figure FIGREF17 are presented in Table TABREF38 . We can observe that DAS-EM, DAS-SE, and DAS all achieve substantial improvements over baseline methods under different settings.
> CNN Filter Analysis Full Results
> As mentioned in Section SECREF36 , we conduct CNN filter analysis on NaiveNN, FANN, and DAS. For each method, we identify the top 10 most related filters for positive, negative, neutral sentiment labels respectively, and then represent each selected filter as a ranked list of trigrams with the highest activation values on it. Table TABREF39 , TABREF40 , TABREF41 in the following pages illustrate the trigrams from the target domain (beauty) captured by the selected filters learned on E INLINEFORM0 BT for each method.
> We can observe that compared to NaiveNN and FANN, DAS is able to capture a more diverse set of relevant sentiment expressions on the target domain for each sentiment label. This observation is consistent with our motivation. Since NaiveNN, FANN and other baseline methods solely train the sentiment classifier on the source domain, the learned encoder is not able to produce discriminative features on the target domain. DAS addresses this problem by refining the classifier on the target domain with semi-supervised learning, and the overall objective forces the encoder to learn feature representations that are not only domain-invariant but also discriminative on both domains.

</details>

<details><summary>512 tokens · Paragraphs · 495 stored · 1 attempt(s) · accepted</summary>

> Domain Adaptive Semi-supervised Learning (DAS) enhances cross-domain sentiment classification by leveraging labeled source and unlabeled target data. It minimizes domain discrepancy using symmetric KL divergence in embedding space, avoiding complex kernel mappings. A CNN encoder with window size 3, 300-dimensional hidden layers, and ReLU activation maps text to shared features, with dropout (0.5) and weight max-norm 3 applied for regularization. Word embeddings use 300-dim GloVe (840B tokens), top 10,000 words retained; missing words initialized randomly. Hyperparameters are tuned on development sets: batch size 50 for small-scale, 250 for large-scale; learning rate 0.0005 with RMSProp. Bootstrapping loss ramps from 0 to maximum over 30 epochs via a Gaussian curve.
>
> DAS outperforms baselines including Naive (bag-of-words + SVM), mSDA, NaiveNN, AuxNN, ADAN, and MMD. DAS-EM and DAS-SE show strong gains, with full DAS achieving the best performance. Feature adaptation is essential—without it, accuracy drops below 0.4. Performance improves nonlinearly with unlabeled data and remains robust even with few labeled target examples.
>
> Experiments on the Amazon benchmark—comprising Book, DVDs, Electronics, and Kitchen domains—use 1000 positive and negative reviews per domain, with 4000 balanced unlabeled reviews. Twelve cross-domain tasks are defined, splitting labeled data into 1600 training and 400 test reviews per domain. The classifier is trained on source domain training data and evaluated on target domain test data. DAS-EM, DAS-SE, and DAS all significantly outperform baselines across settings.
>
> CNN filter analysis reveals that DAS captures a more diverse set of sentiment trigrams in the target domain (e.g., beauty) compared to NaiveNN or FANN. While baselines train only on source data and fail to generate discriminative features on the target, DAS refines the encoder through semi-supervised learning, enabling domain-invariant and discriminative feature representations. This makes DAS particularly effective in domain-divergent tasks like electronics and beauty. The framework is adaptable to other domain adaptation tasks, with future work focusing on broader applications.

</details>

<details><summary>512 tokens · JSON · 508 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "Unlabeled data boosts performance via semi-supervised feature adaptation and label estimation.",
  "core_intuition": "DAS jointly adapts features and refines classifier using unlabeled data via entropy and bootstrapping.",
  "dataset_details": "Amazon benchmark: 4 domains (Book, DVDs, Electronics, Kitchen); 1k labeled, 4k balanced unlabeled per domain; 12 cross-domain tasks; 1600 train, 400 test per domain; macro-F1 for unbalanced sets.",
  "evaluation": "DAS-EM, DAS-SE, DAS outperform baselines (NaiveNN, FANN, mSDA, ADAN, MMD) on Amazon; best results across settings; substantial improvements.",
  "feature_adaptation": "CNN with 300-dim GloVe, top-10k vocab; window 3, hidden 300, ReLU; dropout 0.5, weight max-norm 3; symmetric KL divergence; essential for semi-supervised learning.",
  "filter_analysis": "DAS captures more diverse, target-specific trigrams (e.g., 'clean', 'scent') than NaiveNN or FANN; learns domain-invariant and discriminative features.",
  "generalization": "Framework extendable to other domain adaptation tasks.",
  "hyperparameter_tuning": "Small-scale: 200-1; large-scale: 500-0.2; bootstrapping ramped via Gaussian over 30 epochs; batch size 50/250; RMSProp lr=0.0005.",
  "key_issue": "Prior work uses fixed pivot features; DAS improves by leveraging unlabeled data.",
  "label_estimation": "Bootstrapped via ensemble; weighted average improves stability.",
  "limitations_of_prior_work": "Fixed pivot features, ignore label imbalance.",
  "problem": "Domain shifts and scarce labeled target data.",
  "proposed_solution": "DAS jointly adapts features and refines classifier using unlabeled data via entropy and bootstrapping.",
  "resources": "Code and datasets at https://github.com/ruidan/DAS",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize source error",
    "minimize domain gap",
    "estimate target labels via bootstrapping"
  ],
  "training_pseudocode": "30 epochs: compute source loss, target cross-entropy, bootstrapped label loss; ramp up bootstrapping weight with Gaussian; update with combined gradients; ensemble improves consistency."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 836 stored · 1 attempt(s) · accepted</summary>

> DAS (Domain Adaptive Semi-supervised) is a framework for cross-domain sentiment classification that jointly optimizes feature alignment and classifier refinement using both labeled source and unlabeled target data. Unlike traditional methods relying on heuristic pivot words like “excellent” or “terrible,” DAS uses pre-trained 300-dimensional GloVe embeddings—trained on 840 billion tokens from Common Crawl—to capture domain-agnostic semantics. The model’s vocabulary is limited to the top 10,000 most frequent words, with out-of-vocabulary words randomly initialized. A one-layer CNN encoder extracts local contextual features via sliding windows of size 3, followed by max-over-time pooling to generate fixed-length document representations.
>
> DAS minimizes domain discrepancy using symmetric KL divergence, a simplified version of Maximum Mean Discrepancy (MMD), to estimate differences in sample means in embedding space. This enables effective alignment without domain-specific heuristics. To leverage unlabeled target data, DAS employs two semi-supervised regularizations: entropy minimization, which reduces prediction uncertainty and encourages confident outputs, and self-ensemble bootstrapping, where ensemble predictions across training epochs are weighted by recency. The bootstrapping loss is ramped up using a Gaussian curve over training epochs, with a maximum of 30 epochs used in all experiments.
>
> The model is trained in a multi-task setting that simultaneously minimizes source classification error, reduces domain discrepancy, and refines the classifier using unlabeled data. Hyperparameters are set based on prior works: window size is 3, hidden layer size is 300, activation is ReLU, dropout is 0.5, and weight max-norm is 3. On small-scale datasets (Book, Electronics, Beauty, Music), CNN dimensions are 200 and 1, tuned on a development set from task E BK under balanced setting. On large-scale datasets (IMDB, Yelp2014, Cell Phone, Baby), dimensions are 500 and 0.2, tuned on I Y. Batch size is 50 for small-scale and 250 for large-scale. RMSProp with learning rate 0.0005 is used across all experiments.
>
> Experiments on the Amazon benchmark—comprising Book, DVDs, Electronics, and Kitchen domains—show DAS consistently outperforms baselines including Naive (bag-of-words + SVM), mSDA (pivot-based), NaiveNN (non-domain-adaptive CNN), AuxNN (auxiliary tasks), ADAN (adversarial training), and MMD (domain discrepancy via Gaussian RBF kernel). Each domain has 1000 positive and 1000 negative reviews, with 4000 balanced unlabeled reviews used for both source and target. The framework constructs 12 cross-domain tasks, splitting labeled data into 1600 training and 400 test reviews per domain. DAS-EM, DAS-SE, and DAS all achieve substantial improvements over baselines under various settings.
>
> CNN filter analysis reveals that DAS captures a more diverse set of relevant sentiment trigrams—such as “clean” and “scent”—in the target domain (e.g., beauty) compared to NaiveNN or FANN. These methods, trained only on source data, fail to produce discriminative features on target domains. DAS overcomes this by refining the classifier on target data through semi-supervised learning, forcing the encoder to learn both domain-invariant and domain-specific patterns. This dual capability enables better generalization across diverse domains like electronics and beauty.
>
> Feature adaptation is essential for DAS to function effectively; without it, semi-supervised learning fails. The framework demonstrates strong performance even with few labeled target examples and shows nonlinear, stable accuracy gains as unlabeled data increases. DAS is more effective than other methods in exploiting unlabeled data, with performance stabilizing rather than degrading. The model is available at https://github.com/ruidan/DAS and could be extended to other domain adaptation tasks in future work.

</details>

<details><summary>1,024 tokens · JSON · 945 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "analysis": "DAS framework improves cross-domain sentiment classification by jointly optimizing feature adaptation and semi-supervised learning using unlabeled target data, validated on Amazon benchmark with 4 domains (Book, DVD, Electronics, Kitchen) and realistic label distributions.",
  "baseline_comparison": [
    "Naive: BoW + SVM, poor performance",
    "mSDA: discrete features, top 1000 pivot features, 3 layers, 0.5 corruption",
    "NaiveNN: CNN without adaptation, baseline for feature-only model",
    "AuxNN: auxiliary tasks, same encoder as DAS",
    "ADAN: adversarial training with CNN encoder, 5 discriminator updates",
    "MMD: minimizes MMD between domains using Gaussian RBF kernel"
  ],
  "cnn_encoder": "One-layer CNN with 300-dim GloVe embeddings; window size 3, hidden layer size 300, ReLU activation; dropout (0.5) and weight max-norm (3) for regularization",
  "cnn_filter_analysis": "Top 10 filters per sentiment label identified via output layer weights; DAS captures more diverse and target-specific trigrams (e.g., 'clean', 'scent') than NaiveNN or FANN; source filters capture invariant and specific trigrams; target domain expressions are more diverse in DAS",
  "core_intuition": "Use symmetric KL divergence for domain alignment and self-ensemble bootstrapping with entropy minimization to refine classifier via unlabeled data; feature adaptation is essential for meaningful target representations",
  "dataset_and_code": "Amazon benchmark with 4 domains (B, D, E, K), each with 1000 positive and 1000 negative reviews; 4000 balanced unlabeled reviews per domain; training on 1600 labeled source samples, testing on 400 labeled target samples; trained on top 10,000 frequent words; pre-trained embeddings from Common Crawl (840B tokens); code at https://github.com/ruidan/DAS",
  "evaluation": "DAS-EM, DAS-SE, and full DAS outperform all baselines; significant gains over NaiveNN, FANN, ADAN, MMD; nonlinear accuracy improvement with unlabeled data; robust under limited labeled target examples",
  "feature_adaptation": "Minimizes symmetric KL divergence between source and target feature distributions using CNN encoder with local context capture via convolution and max-over-time pooling",
  "future_work": "Potential adaptation to other domain adaptation tasks",
  "hyperparameter_tuning": "Window size 3, hidden layer 300; batch size 50 (small-scale), 250 (large-scale); learning rate 0.0005, RMSProp optimizer; bootstrapping loss ramped via Gaussian curve from 0 to 1 over 30 epochs; tuned on development set of task E BK under setting 1 (small-scale), I Y (large-scale)",
  "key_findings": [
    "DAS-EM, DAS-SE, and DAS outperform all baselines; DAS with both entropy and bootstrapping performs best",
    "Feature adaptation is essential: without it, semi-supervised learning fails; accuracy drops below 0.4",
    "Nonlinear accuracy gain with unlabeled data; other methods show flat or worsening trends",
    "DAS captures more diverse target-specific sentiment trigrams than NaiveNN or FANN",
    "Performance gap narrows with more labeled target data but DAS remains superior"
  ],
  "key_issue": "Target label distribution is unknown and inaccessible; prior methods fail due to poor initialization or lack of domain alignment",
  "limitations_of_prior_work": [
    "No explicit domain discrepancy minimization in bootstrapping",
    "Over-reliance on heuristic pivot features",
    "Bias from removing neutral labels in benchmarks"
  ],
  "problem": "Distribution shifts between domains (e.g., restaurant vs. movie) and limited labeled target data hinder accurate classification",
  "proposed_solution": "Domain Adaptive Semi-supervised Learning (DAS) framework that jointly optimizes feature adaptation and classifier refinement via entropy minimization and self-ensemble bootstrapping",
  "realistic_label_distribution": "Balanced and randomly sampled label distributions used to reflect real-world imbalance",
  "selection_of_development_set": "1000 source samples used due to lack of labeled target data; model with lowest error selected for evaluation",
  "semi_supervised_techniques": [
    "Entropy minimization: estimates target labels via predicted outputs, reduces entropy to boost confidence",
    "Self-ensemble bootstrapping: uses ensemble predictions across epochs to improve label consistency"
  ],
  "training_objectives": [
    "Minimize source classification error",
    "Minimize domain discrepancy via symmetric KL divergence",
    "Refine classifier using unlabeled target data via entropy and ensemble-based losses"
  ]
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 649 stored · 1 attempt(s) · accepted</summary>

> DAS is a domain adaptive semi-supervised learning framework that jointly trains a sentiment classifier on labeled source and unlabeled target data to reduce domain discrepancy. It uses a one-layer CNN encoder with sliding windows of size 3, applying max-over-time pooling to generate document-level representations. Word embeddings are initialized from 300-dimensional GloVe vectors trained on 840 billion tokens, with rare words randomly initialized. The model applies dropout (0.5) and weight clipping (max norm 3) for regularization, using RMSProp with a learning rate of 0.0005. Batch sizes are 50 for small-scale datasets and 250 for large-scale ones, trained over 30 epochs.
>
> The framework minimizes domain discrepancy via symmetric KL divergence between feature distributions and incorporates two semi-supervised regularizations: entropy minimization, which aligns predicted and true label distributions to encourage confident predictions, and self-ensemble bootstrapping, which combines predictions across epochs with recent epochs weighted more heavily. These are trained alongside feature adaptation, with the full DAS model outperforming variants that use only entropy minimization (DAS-EM) or only bootstrapping (DAS-SE). All variants surpass baselines like ADAN, MMD, and FANN, with DAS achieving the best performance. Feature adaptation is essential—without it, semi-supervised techniques fail, and entropy minimization alone drops below 40% accuracy.
>
> DAS performs robustly across balanced and real-world label distributions, especially in setting 2 that mirrors real-world data imbalance. On small-scale datasets, it shows a nonlinear gain in accuracy with increasing unlabeled data, quickly stabilizing, while other methods show inconsistent improvements. Even with few labeled target examples, DAS maintains superior performance. CNN filter analysis reveals that DAS captures more target-specific sentiment expressions—such as “clean” or “scent” in electronics—compared to NaiveNN or FANN, which fail to generalize to domain-specific language. This ability to adapt to target domain nuances makes DAS particularly effective in cross-domain sentiment classification.
>
> Experiments are conducted on the Amazon Benchmark, which includes four domains: Book, DVDs, Electronics, and Kitchen. Each domain has 1,000 positive and 1,000 negative reviews. A total of 4,000 balanced unlabeled reviews are used for both source and target domains. Twelve cross-domain tasks are defined, with 1,600 reviews used for training and 400 for testing in each domain. DAS-EM, DAS-SE, and DAS all significantly outperform baseline methods across all settings. Full CNN filter analysis on the Beauty domain shows that DAS captures a more diverse set of sentiment-related trigrams compared to NaiveNN and FANN, which fail to learn discriminative features on the target domain. This is because DAS refines the classifier on the target domain through semi-supervised learning, forcing the encoder to learn domain-invariant yet discriminative features. The framework is available at https://github.com/ruidan/DAS and could be extended to other domain adaptation tasks in future work.

</details>

<details><summary>2,048 tokens · JSON · 976 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "amazon_benchmark": "4 domains (Book, DVDs, Electronics, Kitchen); 1000 positive and 1000 negative reviews per domain; 4000 balanced unlabeled reviews; 12 cross-domain tasks; 1600 training, 400 test reviews per domain; binary classification; DAS-EM, DAS-SE, DAS outperform baselines in all settings; numerical results in Table TABREF38; filter analysis shows DAS captures more diverse target-specific trigrams than NaiveNN or FANN",
  "analysis": "DAS improves cross-domain sentiment classification by jointly adapting features and refining classifiers using unlabeled target data, outperforming baselines across small- and large-scale datasets.",
  "baselines": [
    "Naive (BoW + SVM)",
    "mSDA (top 1000 features, 3 layers, 0.5 corruption)",
    "NaiveNN (CNN, no adaptation)",
    "AuxNN (same encoder as DAS)",
    "ADAN (adversarial, CNN encoder)",
    "MMD (MMD between domains, Gaussian RBF)"
  ],
  "conclusion": "DAS effectively leverages unlabeled data through joint feature adaptation and semi-supervised learning, achieving superior performance over baselines in real-world sentiment classification.",
  "core_intuition": "Leverage unlabeled target data through semi-supervised learning with feature adaptation and entropy minimization to enhance both representation and classification.",
  "dataset_and_code": "Datasets from Amazon (Book, Electronics, Beauty, Music, IMDB, Yelp2014, Cell Phone, Baby) with balanced and realistic label distributions; small-scale with balanced labels, large-scale with unbalanced distributions; code at https://github.com/ruidan/DAS",
  "evaluation": "Validated on small-scale and large-scale datasets; uses macro-F1 for large-scale due to unbalanced labels; performs best in transductive settings with real-world label distributions.",
  "feature_adaptation": "Uses symmetric KL divergence; CNN encoder with 3-window size, 300-hidden layer, ReLU activation; word embeddings from 300-dim GloVe (840B tokens); top 10k vocabulary; missing words randomly initialized; dropout (0.5) and weight max-norm (3) for regularization.",
  "filter_analysis": "DAS learns more domain-adaptive filters; captures diverse target-specific trigrams (e.g., 'clean', 'scent'); NaiveNN misses target-specific expressions; FANN captures limited ones; source domain filters are similar across methods.",
  "future_work": "Potential adaptation to other domain adaptation tasks",
  "hyperparameter_tuning": "Hyperparameters tuned on development set of task E BK under setting 1 (small-scale): INLINEFORM0=200, INLINEFORM1=1; large-scale: INLINEFORM3=500, INLINEFORM4=0.2; bootstrapping loss ramped via Gaussian curve from 0 to INLINEFORM8 over INLINEFORM9 epochs (30 total); batch size 50 (small-scale), 250 (large-scale); RMSProp with lr=0.0005; INLINEFORM10=3, INLINEFORM11=0.5 for all experiments.",
  "key_issue": "Domain-specific features differ; pivot features remain heuristic; unlabeled data used only for representation, not classifier refinement.",
  "limitations_of_prior_work": "Relies on manually selected pivot features; ignores real-world label distribution; fails to exploit unlabeled data effectively.",
  "main_results": "DAS-EM and DAS-SE outperform ADAN, MMD, FANN; DAS (full model) has best performance; DAS-EM > DAS-SE in most cases; feature adaptation is essential—without it, entropy and bootstrapping fail; accuracy improves nonlinearly with unlabeled data; DAS remains effective even with few labeled target examples; DAS captures more target-specific sentiment trigrams than NaiveNN or FANN.",
  "note_on_neutral_labels": "Original Amazon datasets remove neutral labels; new datasets preserve them to reflect real sentiment distribution.",
  "problem": "Distribution shifts between domains and limited labeled target data hinder performance.",
  "proposed_solution": "DAS framework jointly adapts features and refines classifier via entropy minimization and self-ensemble bootstrapping; feature adaptation is essential for meaningful target representations.",
  "pseudocode": "Train with ensemble predictions; compute losses on labeled source, unlabeled target, and bootstrapped labels; update parameters; ensemble is weighted average of past and current outputs (recent epochs weighted higher); estimated labels from argmax of ensemble.",
  "semi_supervised_techniques": [
    "entropy minimization",
    "self-ensemble bootstrapping"
  ],
  "training_objectives": [
    "minimize source classification error",
    "minimize domain discrepancy via feature adaptation",
    "estimate target label distribution for classifier refinement"
  ]
}
~~~~

</details>
