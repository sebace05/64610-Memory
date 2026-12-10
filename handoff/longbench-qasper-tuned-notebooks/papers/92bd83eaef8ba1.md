# QASPER paper 1911.06118

Public block 3 · 2 source chunks · [Exact data and annotations](92bd83eaef8ba1.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/92bd83eaef8ba1.md)

## Questions

<a name="q-5f00d4f6e62f4b99484eb78491f803f8143cc1b13ad33816"></a>

### How does this approach compare to other WSD approaches employing word embeddings?

Question ID `5f00d4f6e62f4b99484eb78491f803f8143cc1b13ad33816`

<details><summary>References and reader answers</summary>

**Accepted references**

- GM$\_$KL achieves better correlation than existing approaches for various metrics on SCWS dataset.

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 0.00 |
| 512 original reader, JSON | unanswerable | 0.00 |
| 1,024 original reader, paragraphs | GM_KL outperformed w2g and w2gm across all metrics | 19.05 |
| 1,024 original reader, JSON | GM_KL outperforms w2g and w2gm on SCWS, word similarity, and entailment tasks | 24.00 |
| 2,048 original reader, paragraphs | GM_KL outperforms w2g and w2gm in Spearman correlation across multiple metrics, including MaxCos, AvgCos, KL_approx, and KL_comp. | 20.00 |
| 2,048 original reader, JSON | Better Spearman correlation than w2g/w2gm on most datasets | 38.10 |
| 1,024 selected reader, paragraphs | GM_KL outperformed w2g and w2gm across all metrics | 19.05 |
| 1,024 selected reader, JSON | GM_KL outperforms w2g and w2gm on SCWS, word similarity, and entailment tasks | 24.00 |
| Full paper, 1024 reader | unanswerable | 0.00 |
| Full paper, 1024 selected reader | better | 14.29 |
| Full paper, 2048 reader | unanswerable | 0.00 |
| Full paper, 512 reader | unanswerable | 0.00 |
| Full paper, stock reader | The proposed approach outperforms other WSD approaches employing word embeddings on benchmark word similarity and entailment datasets. | 13.79 |
| stock recent text | GM$\_$KL outperforms w2g and w2gm on word similarity and entailment datasets. | 16.67 |
| stock no context | unanswerable | 0.00 |
| stock bullet notebook | GM_KL outperforms w2g and w2gm on both word similarity and entailment tasks. | 16.00 |
| stock json | Outperforms w2g and w2gm on polysemy and entailment. | 9.52 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · text

> Table TABREF17 compares the performance of the approaches on the SCWS dataset. It is evident from Table TABREF17 that GM$\_$KL achieves better correlation than existing approaches for various metrics on SCWS dataset.

</details>

## Notebook history

### Update 1 of 2

<details><summary>Source passage 1</summary>

> Introduction
> Language modelling in its inception had one-hot vector encoding of words. However, it captures only alphabetic ordering but not the word semantic similarity. Vector space models helps to learn word representations in a lower dimensional space and also captures semantic similarity. Learning word embedding aids in natural language processing tasks such as question answering and reasoning BIBREF0, stance detection BIBREF1, claim verification BIBREF2.
> Recent models BIBREF3, BIBREF4 work on the basis that words with similar context share semantic similarity. BIBREF4 proposes a neural probabilistic model which models the target word probability conditioned on the previous words using a recurrent neural network. Word2Vec models BIBREF3 such as continuous bag-of-words (CBOW) predict the target word given the context, and skip-gram model works in reverse of predicting the context given the target word. While, GloVe embeddings were based on a Global matrix factorization on local contexts BIBREF5. However, the aforementioned models do not handle words with multiple meanings (polysemies).
> BIBREF6 proposes a neural network approach considering both local and global contexts in learning word embeddings (point estimates). Their multiple prototype model handles polysemous words by providing apriori heuristics about word senses in the dataset. BIBREF7 proposes an alternative to handle polysemous words by a modified skip-gram model and EM algorithm. BIBREF8 presents a non-parametric based alternative to handle polysemies. However, these approaches fail to consider entailment relations among the words. BIBREF9 learn a Gaussian distribution per word using the expected likelihood kernel. However, for polysemous words, this may lead to word distributions with larger variances as it may have to cover various senses.
> BIBREF10 proposes multimodal word distribution approach. It captures polysemy. However, the energy based objective function fails to consider asymmetry and hence entailment. Textual entailment recognition is necessary to capture lexical inference relations such as causality (for example, mosquito $\rightarrow $ malaria), hypernymy (for example, dog $\models $ animal) etc.
> In this paper, we propose to obtain multi-sense word embedding distributions by using a variant of max margin objective based on the asymmetric KL divergence energy function to capture textual entailment. Multi-sense distributions are advantageous in capturing polysemous nature of words and in reducing the uncertainty per word by distributing it across senses. However, computing KL divergence between mixtures of Gaussians is intractable, and we use a KL divergence approximation based on stricter upper and lower bounds. While capturing textual entailment (asymmetry), we have also not compromised on capturing symmetrical similarity between words (for example, funny and hilarious) which will be elucidated in Section $3.1$. We also show the effectiveness of the proposed approach on the benchmark word similarity and entailment datasets in the experimental section.
> Methodology ::: Word Representation
> Probabilistic representation of words helps one model uncertainty in word representation, and polysemy. Given a corpus $V$, containing a list of words each represented as $w$, the probability density for a word $w$ can be represented as a mixture of Gaussians with $C$ components BIBREF10.
> Here, $p_{w,j}$ represents the probability of word $w$ belonging to the component $j$, $\operatorname{\mathbf {\mu }}_{w,j}$ represents $D$ dimensional word representation corresponding to the $j^{th}$ component sense of the word $w$, and $\Sigma _{w,j}$ represents the uncertainty in representation for word $w$ belonging to component $j$.
> Objective function
> The model parameters (means, covariances and mixture weights) $\theta $ can be learnt using a variant of max-margin objective BIBREF11.
> Here $E_\theta (\cdot , \cdot )$ represents an energy function which assigns a score to the pair of words, $w$ is a particular word under consideration, $c$ its positive context (same context), and $c^{\prime }$ the negative context. The objective aims to push the margin of the difference between the energy function of a word $w$ to its positive context $c$ higher than its negative context $c$ by a threshold of $m$. Thus, word pairs in the same context gets a higher energy than the word pairs in the dissimilar context. BIBREF10 consider the energy function to be an expected likelihood kernel which is defined as follows.
> This is similar to the cosine similarity metric over vectors and the energy between two words is maximum when they have similar distributions. But, the expected likelihood kernel is a symmetric metric which will not be suitable for capturing ordering among words and hence entailment.
> Objective function ::: Proposed Energy function
> As each word is represented by a mixture of Gaussian distributions, KL divergence is a better choice of energy function to capture distance between distributions. Since, KL divergence is minimum when the distributions are similar and maximum when they are dissimilar, energy function is taken as exponentiated negative KL divergence.
> However, computing KL divergence between Gaussian mixtures is intractable and obtaining exact KL value is not possible. One way of approximating the KL is by Monte-Carlo approximation but it requires large number of samples to get a good approximation and is computationally expensive on high dimensional embedding space.
> Alternatively, BIBREF12 presents a KL approximation between Gaussian mixtures where they obtain an upper bound through product of Gaussian approximation method and a lower bound through variational approximation method. In BIBREF13, the authors combine the lower and upper bounds from approximation methods of BIBREF12 to provide a stricter bound on KL between Gaussian mixtures. Lets consider Gaussian mixtures for the words $w$ and $v$ as follows.
> The approximate KL divergence between the Gaussian mixture representations over the words $w$ and $v$ is shown in equation DISPLAY_FORM8. More details on approximation is included in the Supplementary Material.
> where $EL_{ik}(w,w) = \int f_{w,i} (\operatorname{\mathbf {x}}) f_{w,k} (\operatorname{\mathbf {x}}) d\operatorname{\mathbf {x}}$ and $EL_{ij}(w,v) = \int f_{w,i} (\operatorname{\mathbf {x}}) f_{v,k} (\operatorname{\mathbf {x}}) d\operatorname{\mathbf {x}}$. Note that the expected likelihood kernel appears component wise inside the approximate KL divergence derivation.
> One advantage of using KL as energy function is that it enables to capture asymmetry in entailment datasets. For eg., let us consider the words 'chair' with two senses as 'bench' and 'sling', and 'wood' with two senses as 'trees' and 'furniture'. The word chair ($w$) is entailed within wood ($v$), i.e. chair $\models $ wood. Now, minimizing the KL divergence necessitates maximizing $\log {\sum _j p_{v,j} \exp ({-KL(f_{w,i} (\operatorname{\mathbf {x}})||f_{v,j}(\operatorname{\mathbf {x}}))})}$ which in turn minimizes $KL(f_{w,i}(\operatorname{\mathbf {x}})||f_{v,j}(\operatorname{\mathbf {x}}))$. This will result in the support of the $i^{th}$ component of $w$ to be within the $j^{th}$ component of $v$, and holds for all component pairs leading to the entailment of $w$ within $v$. Consequently, we can see that bench $\models $ trees, bench $\models $ furniture, sling $\models $ trees, and sling $\models $ furniture. Thus, it introduces lexical relationship between the senses of child word and that of the parent word. Minimizing the KL also necessitates maximizing $\log {\sum _j {p_{v,j}} EL_{ij}(w,v)}$ term for all component pairs among $w$ and $v$. This is similar to maximizing expected likelihood kernel, which brings the means of $f_{w,i}(\operatorname{\mathbf {x}})$ and $f_{v,j}(\operatorname{\mathbf {x}})$ closer (weighted by their co-variances) as discussed in BIBREF10. Hence, the proposed approach captures the best of both worlds, thereby catering to both word similarity and entailment.
> We also note that minimizing the KL divergence necessitates minimizing $\log {\sum _k p_{w,k} \exp ({-KL(f_{w,i}||f_{w,k})})}$ which in turn maximizes $KL(f_{w,i}||f_{w,k})$. This prevents the different mixture components of a word converging to single Gaussian and encourages capturing different possible senses of the word. The same is also achieved by minimizing $\sum _k {p_{w,k}} EL_{ik}(w,w)$ term and act as a regularization term which promotes diversity in learning senses of a word.
> Experimentation and Results
> We train our proposed model GM$\_$KL (Gaussian Mixture using KL Divergence) on the Text8 dataset BIBREF14 which is a pre-processed data of $17M$ words from wikipedia. Of which, 71290 unique and frequent words are chosen using the subsampling trick in BIBREF15. We compare GM$\_$KL with the previous approaches w2g BIBREF9 ( single Gaussian model) and w2gm BIBREF10 (mixture of Gaussian model with expected likelihood kernel). For all the models used for experimentation, the embedding size ($D$) was set to 50, number of mixtures to 2, context window length to 10, batch size to

</details>

<details><summary>512 tokens · Paragraphs · 429 stored · 1 attempt(s) · accepted</summary>

> Word embeddings evolved from one-hot vectors to capture semantic similarity through vector space models. Early methods like Word2Vec (CBOW and skip-gram) and GloVe used context-based learning but struggled with polysemous words—words with multiple meanings. Models like BIBREF6 and BIBREF7 introduced heuristics or modified skip-gram with EM to handle senses, while BIBREF8 used non-parametric methods. However, these failed to model entailment relations such as hypernymy (e.g., dog → animal) or causality (e.g., mosquito → malaria).
>
> To address polysemy and entailment, this paper proposes a Gaussian Mixture (GM) model using a max-margin objective with an asymmetric KL divergence energy function. Each word is represented as a mixture of Gaussians, where each component captures a distinct sense. The model learns mixture weights, means, and covariances to represent uncertainty and semantic diversity. Unlike symmetric expected likelihood kernels, KL divergence captures asymmetry in entailment—e.g., "chair" is entailed by "wood" because its senses (bench, sling) align with wood’s senses (trees, furniture).
>
> KL divergence between Gaussian mixtures is intractable, so the paper uses a tighter approximation combining upper and lower bounds from existing methods. This approximation enables efficient computation while preserving the ability to model both entailment and similarity. The energy function ensures that word senses align with their contexts, promoting lexical relationships. It also prevents mixture components from collapsing into a single Gaussian, preserving polysemy.
>
> Experiments on Text8 (17M words, 71,290 unique words) show that GM_KL outperforms w2g (single Gaussian) and w2gm (mixture with expected likelihood). With 50-dimensional embeddings, a 2-component mixture, and a 10-word context window, the model captures both word similarity and entailment effectively. The approach balances symmetry in similarity (e.g., funny and hilarious) with asymmetry in entailment, offering a robust solution for polysemous word representation.

</details>

<details><summary>512 tokens · JSON · 431 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": [
    "Captures polysemy via multi-sense distributions",
    "Reduces uncertainty per word",
    "Models entailment (asymmetry) and similarity (symmetry)",
    "Promotes diverse word senses through regularization"
  ],
  "approximation": "KL divergence between Gaussian mixtures is intractable; uses Monte-Carlo or bounds; proposed method uses tighter bounds for efficiency and accuracy.",
  "comparison": "GM_KL outperforms w2g (single Gaussian) and w2gm (expected likelihood kernel) in handling polysemy and entailment.",
  "energy_function": "Exponentiated negative KL divergence between word mixtures; approximated via tighter upper and lower bounds from BIBREF12 and BIBREF13.",
  "entailment_capturing": "Asymmetric KL enables entailment (e.g., bench ⊂ trees, sling ⊂ furniture) by aligning component supports across senses.",
  "models": [
    "Word2Vec (CBOW, skip-gram)",
    "GloVe (global matrix factorization)",
    "BIBREF6: multi-prototype with heuristics",
    "BIBREF7: modified skip-gram + EM",
    "BIBREF8: non-parametric for polysemy",
    "BIBREF9: Gaussian per word with high variance for polysemous words",
    "BIBREF10: multimodal with expected likelihood kernel (symmetric, misses entailment)"
  ],
  "objective": "Maximize margin between positive context (same context) and negative context (dissimilar) using a variant of max-margin objective.",
  "proposed_method": "Uses asymmetric KL divergence energy function between Gaussian mixtures to capture entailment (e.g., chair → wood) and preserve symmetry (e.g., funny ↔ hilarious).",
  "regularization": "Encourages diverse senses per word by maximizing KL within same word's components and minimizing expected likelihood kernel self-term.",
  "training": "Trained on Text8 (17M words, 71k frequent words) with D=50, 2 mixtures, context window=10, batch size=not specified.",
  "word_embeddings": "Learn word representations using mixture of Gaussians to capture polysemy and semantic uncertainty."
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 515 stored · 1 attempt(s) · accepted</summary>

> Word embeddings evolved from one-hot vectors to capture semantic similarity through vector space models. Early methods like Word2Vec—using CBOW and skip-gram—learned word representations from context, while GloVe relied on global matrix factorization. These models, however, struggled with polysemous words, which have multiple meanings. To address this, approaches such as BIBREF6 and BIBREF7 introduced heuristics or modified skip-gram models with EM algorithms, while BIBREF8 proposed non-parametric methods. Still, these failed to model entailment relations like hypernymy (e.g., dog → animal) or causality (e.g., mosquito → malaria).
>
> To capture both polysemy and entailment, a new model uses mixture of Gaussians to represent each word, with each component capturing a distinct sense. The probability density of a word is modeled as a blend of Gaussian distributions, each with a mean vector and covariance matrix. This allows uncertainty and multiple meanings to be explicitly represented. Instead of symmetric similarity measures like cosine or expected likelihood kernels, the model uses an asymmetric energy function based on exponentiated negative KL divergence. This enables the model to capture directional relationships, such as entailment, where one word’s sense is logically implied by another.
>
> KL divergence between Gaussian mixtures is intractable, so the model uses a tighter approximation derived from upper and lower bounds—first via product of Gaussian approximations and then via variational bounds. This approximation balances computational feasibility with accuracy. The energy function includes component-wise expected likelihood terms, preserving symmetric similarity between words like "funny" and "hilarious." Crucially, minimizing KL divergence ensures that senses of a word (e.g., "chair" as "bench" or "sling") are aligned with corresponding senses in related words (e.g., "wood" as "trees" or "furniture"), enforcing entailment.
>
> The model also prevents over-convergence of mixture components by maximizing KL divergence within a word’s own components, promoting diversity in sense representation. It was trained on the Text8 dataset—17 million words from Wikipedia—using 71,290 frequent words via subsampling. Embedding size was set to 50, with a 2-component mixture and 10-word context window. Results show that GM_KL outperforms w2g (single Gaussian) and w2gm (mixture with expected likelihood) on both word similarity and entailment tasks, effectively capturing both semantic similarity and lexical entailment.

</details>

<details><summary>1,024 tokens · JSON · 465 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": "Captures both word similarity (symmetric) and entailment (asymmetric). Reduces uncertainty per word by distributing it across senses. Better handles polysemous words than prior models.",
  "asymmetry_and_entailment": "KL divergence enables asymmetric entailment: e.g., 'chair' entails 'wood' via sense alignment (bench → trees/furniture, sling → trees/furniture). Minimizing KL forces support of one sense to lie within another, capturing lexical entailment.",
  "diversity_regularization": "Minimizing KL within a word's own components (KL(f_w,i||f_w,k)) prevents convergence to a single Gaussian, promoting diverse senses and maintaining polysemy.",
  "energy_function": "Uses exponentiated negative KL divergence as energy function to capture asymmetry in entailment. KL divergence between mixtures is approximated using tighter upper and lower bounds from BIBREF12 and BIBREF13, avoiding intractability.",
  "handling_polysemy": "Models like BIBREF6, BIBREF7, BIBREF8, and BIBREF10 address polysemy using heuristics, modified skip-gram, EM, or mixture of Gaussians. However, they lack entailment relations (e.g., 'mosquito → malaria', 'dog ⊑ animal').",
  "key_datasets": [
    "Text8",
    "word similarity",
    "textual entailment"
  ],
  "model_comparison": "Trained on Text8 (17M words, 71k frequent words) with D=50, 2 mixtures, window=10, batch size=1000. Compared to w2g (single Gaussian) and w2gm (mixture with expected likelihood kernel).",
  "proposed_approach": "Proposes multi-sense word embeddings using Gaussian mixture distributions with a max-margin objective based on asymmetric KL divergence. Each word is modeled as a mixture of Gaussians with component-specific means, covariances, and weights.",
  "word_embeddings": "Vector space models capture semantic similarity via word embeddings. Early models like one-hot vectors only encode alphabetic order. Word2Vec (CBOW, skip-gram) and GloVe use context to predict words or contexts, but fail with polysemous words. Polysemy arises when words have multiple meanings."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 474 stored · 1 attempt(s) · accepted</summary>

> Word embeddings evolved from one-hot vectors to capture semantic similarity through vector space models. Early methods like Word2Vec—using CBOW and skip-gram—learned word representations from context, while GloVe relied on global matrix factorization. These models, however, struggled with polysemous words, which have multiple meanings. To address this, approaches such as multiple prototype models and modified skip-gram with EM algorithms introduced sense-specific representations. Still, they often failed to model entailment relations like hypernymy (e.g., dog → animal) or causality (e.g., mosquito → malaria).
>
> To capture both polysemy and entailment, a new method uses mixture of Gaussian distributions to represent each word, where each component corresponds to a distinct sense. This probabilistic model allows uncertainty and sense diversity, with each word’s representation defined by mixture weights, means, and covariances. The proposed energy function replaces symmetric expected likelihood with asymmetric KL divergence, enabling modeling of directional relationships. KL divergence between Gaussian mixtures is intractable, so a tighter approximation is used—combining upper and lower bounds from variational and product approximations. This approximation is computationally efficient and preserves the asymmetry needed for entailment.
>
> For example, if "chair" is entailed by "wood," the model ensures that each sense of "chair" (e.g., bench, sling) aligns with relevant senses of "wood" (e.g., trees, furniture). This creates lexical entailment across senses. Simultaneously, the model prevents all senses of a word from collapsing into one by maximizing KL divergence within the same word, promoting diversity. The energy function thus balances both similarity and entailment, capturing both symmetric cases (e.g., funny and hilarious) and asymmetric ones.
>
> The model, named GM_KL, was trained on the Text8 dataset—17 million words from Wikipedia—using 71,290 frequent words via subsampling. Embedding size was set to 50, with a context window of 10 and two mixture components. It was compared against w2g (single Gaussian) and w2gm (mixture with expected likelihood). Results show GM_KL outperforms prior methods in both word similarity and entailment tasks, effectively modeling polysemy and capturing nuanced lexical relationships.

</details>

<details><summary>2,048 tokens · JSON · 456 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": "Captures both word similarity (symmetric) and entailment (asymmetric). Reduces uncertainty by distributing it across word senses. Better handles polysemous words than prior methods.",
  "asymmetry_and_entailment": "KL divergence enables asymmetric entailment: e.g., 'chair → wood' implies 'bench → trees', 'bench → furniture', etc. by aligning component supports across senses.",
  "comparison_models": "Compared with w2g (single Gaussian) and w2gm (mixture with expected likelihood kernel).",
  "diversity_regularization": "Minimizing KL within a word's components prevents convergence to a single Gaussian, promoting diverse senses and reducing uncertainty.",
  "energy_function": "Uses exponentiated negative KL divergence as energy function to capture asymmetry in entailment. KL divergence between mixtures is approximated using tighter upper and lower bounds from BIBREF12 and BIBREF13, avoiding intractability.",
  "experimental_setup": "Trained on Text8 (17M words, 71k frequent words) with embedding size 50, 2 mixtures, context window 10, batch size not specified.",
  "handling_polysemy": "Models like BIBREF6, BIBREF7, BIBREF8, and BIBREF10 address polysemy using heuristics, modified skip-gram, EM, or mixtures of Gaussians. However, they lack entailment relations (e.g., 'mosquito → malaria', 'dog → animal').",
  "key_equation": "Approximate KL divergence between word mixtures uses expected likelihood kernel components (EL_{ik}) in bounds, enabling both similarity and entailment.",
  "proposed_approach": "Proposes multi-sense word embeddings using Gaussian mixture distributions with a max-margin objective based on asymmetric KL divergence. Each word is modeled as a mixture of Gaussians with component-specific means, covariances, and weights.",
  "word_embeddings": "Vector space models capture semantic similarity via word embeddings. Early models like one-hot vectors only encode alphabetic order. Word2Vec (CBOW, skip-gram) and GloVe use context to predict words or contexts, but fail with polysemous words. Polysemy arises when words have multiple meanings."
}
~~~~

</details>

### Update 2 of 2

<details><summary>Source passage 2</summary>

> 128. The word embeddings were initialized using a uniform distribution in the range of $[-\sqrt{\frac{3}{D}}$, $\sqrt{\frac{3}{D}}]$ such that the expectation of variance is 1 and mean 0 BIBREF16. One could also consider initializing the word embeddings using other contextual representations such as BERT BIBREF17 and ELMo BIBREF18 in the proposed approach. In order to purely analyze the performance of $\emph {GM\_KL}$ over the other models, we have chosen initialization using uniform distribution for experiments. For computational benefits, diagonal covariance is used similar to BIBREF10. Each mixture probability is constrained in the range $[0,1]$, summing to 1 by optimizing over unconstrained scores in the range $(-\infty ,\infty )$ and converting scores to probability using softmax function. The mixture scores are initialized to 0 to ensure fairness among all the components. The threshold for negative sampling was set to $10^{-5}$, as recommended in BIBREF3. Mini-batch gradient descent with Adagrad optimizer BIBREF19 was used with initial learning rate set to $0.05$.
> Table TABREF9 shows the qualitative results of GM$\_$KL. Given a query word and component id, the set of nearest neighbours along with their respective component ids are listed. For eg., the word `plane' in its 0th component captures the `geometry' sense and so are its neighbours, and its 1st component captures `vehicle' sense and so are its corresponding neighbours. Other words such as `rock' captures both the `metal' and `music' senses, `star' captures `celebrity' and `astronomical' senses, and `phone' captures `telephony' and `internet' senses.
> We quantitatively compare the performance of the GM$\_$KL, w2g, and w2gm approaches on the SCWS dataset BIBREF6. The dataset consists of 2003 word pairs of polysemous and homonymous words with labels obtained by an average of 10 human scores. The Spearman correlation between the human scores and the model scores are computed. To obtain the model score, the following metrics are used:
> MaxCos: Maximum cosine similarity among all component pairs of words $w$ and $v$:
> AvgCos: Average component-wise cosine similarity between the words $w$ and $v$.
> KL$\_$approx: Formulated as shown in (DISPLAY_FORM8) between the words $w$ and $v$.
> KL$\_$comp: Maximum component-wise negative KL between words $w$ and $v$:
> Table TABREF17 compares the performance of the approaches on the SCWS dataset. It is evident from Table TABREF17 that GM$\_$KL achieves better correlation than existing approaches for various metrics on SCWS dataset.
> Table TABREF18 shows the Spearman correlation values of GM$\_$KL model evaluated on the benchmark word similarity datasets: SL BIBREF20, WS, WS-R, WS-S BIBREF21, MEN BIBREF22, MC BIBREF23, RG BIBREF24, YP BIBREF25, MTurk-287 and MTurk-771 BIBREF26, BIBREF27, and RW BIBREF28. The metric used for comparison is 'AvgCos'. It can be seen that for most of the datasets, GM$\_$KL achieves significantly better correlation score than w2g and w2gm approaches. Other datasets such as MC and RW consist of only a single sense, and hence w2g model performs better and GM$\_$KL achieves next better performance. The YP dataset have multiple senses but does not contain entailed data and hence could not make use of entailment benefits of GM$\_$KL.
> Table TABREF19 shows the evaluation results of GM$\_$KL model on the entailment datasets such as entailment pairs dataset BIBREF29 created from WordNet with both positive and negative labels, a crowdsourced dataset BIBREF30 of 79 semantic relations labelled as entailed or not and annotated distributionally similar nouns dataset BIBREF31. The 'MaxCos' similarity metric is used for evaluation and the best precision and best F1-score is shown, by picking the optimal threshold. Overall, GM$\_$KL performs better than both w2g and w2gm approaches.
> Conclusion
> We proposed a KL divergence based energy function for learning multi-sense word embedding distributions modelled as Gaussian mixtures. Due to the intractability of the Gaussian mixtures for the KL divergence measure, we use an approximate KL divergence function. We also demonstrated that the proposed GM$\_$KL approaches performed better than other approaches on the benchmark word similarity and entailment datasets.
> tocsectionAppendices
> Approximation for KL divergence between mixtures of gaussians
> KL between gaussian mixtures $f_{w}(\operatorname{\mathbf {x}})$ and $f_{v}(\operatorname{\mathbf {x}})$ can be decomposed as:
> BIBREF12 presents KL approximation between gaussian mixtures using
> product of gaussian approximation method where KL is approximated using product of component gaussians and
> variational approximation method where KL is approximated by introducing some variational parameters.
> The product of component gaussian approximation method using Jensen's inequality provides upper bounds as shown in equations DISPLAY_FORM23 and .
> The variational approximation method provides lower bounds as shown in equations DISPLAY_FORM24 and DISPLAY_FORM25.
> where $H$ represents the entropy term and the entropy of $i^{th}$ component of word $w$ with dimension $D$ is given as
> In BIBREF13, the authors combine the lower and upper bounds from approximation methods of BIBREF12 to formulate a stricter bound on KL between gaussian mixtures.
> From equations DISPLAY_FORM23 and DISPLAY_FORM25, a stricter lower bound for KL between gaussian mixtures is obtained as shown in equation DISPLAY_FORM26
> From equations and DISPLAY_FORM24, a stricter upper bound for KL between gaussian mixtures is obtained as shown in equation DISPLAY_FORM27
> Finally, the KL between gaussian mixtures is taken as the mean of KL upper and lower bounds as shown in equation DISPLAY_FORM28.

</details>

<details><summary>512 tokens · Paragraphs · 512 stored · 1 attempt(s) · accepted</summary>

> Word embeddings have evolved from one-hot vectors to sophisticated models capturing semantic similarity and polysemy. Early methods like Word2Vec and GloVe relied on context-based learning but struggled with words having multiple meanings. To address this, models such as BIBREF6 and BIBREF7 introduced heuristics or modified skip-gram with EM, while BIBREF8 used non-parametric approaches—yet none effectively modeled entailment, such as hypernymy or causality. This paper proposes a Gaussian Mixture (GM) model using a max-margin objective and an asymmetric KL divergence energy function. Each word is represented as a mixture of Gaussians, with each component capturing a distinct sense, enabling modeling of both similarity and entailment. Unlike symmetric kernels, KL divergence captures asymmetry—e.g., "chair" is entailed by "wood" because their senses align.
>
> To handle intractable KL divergence between mixtures, the paper uses a tighter approximation combining upper and lower bounds from existing methods. This approximation preserves entailment modeling while enabling efficient computation. The model initializes embeddings uniformly in $[-\sqrt{3/D}, \sqrt{3/D}]$ to ensure zero mean and unit variance, and uses diagonal covariances for computational efficiency. Mixture components are constrained to sum to one via softmax over unconstrained scores initialized to zero. Negative sampling uses a threshold of $10^{-5}$, and training employs mini-batch gradient descent with Adagrad at an initial learning rate of 0.05.
>
> Qualitative results show that "plane" in component 0 captures "geometry" and in component 1 captures "vehicle," while "rock," "star," and "phone" reflect multiple senses. On the SCWS dataset of 2003 polysemous word pairs, GM_KL outperforms w2g and w2gm in Spearman correlation across metrics like MaxCos, AvgCos, KL_approx, and KL_comp. On benchmark datasets (SL, WS, MEN, MC, RW, etc.), GM_KL achieves superior correlation, especially on datasets with multiple senses. On entailment datasets derived from WordNet, crowdsourced labels, and distributionally similar nouns, GM_KL achieves better precision and F1-score than w2g and w2gm. Notably, YP lacks entailed data, so entailment benefits are not fully exploited. The model’s ability to balance symmetry in similarity and asymmetry in entailment makes it robust for polysemous word representation.

</details>

<details><summary>512 tokens · JSON · 313 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": [
    "Captures polysemy",
    "Reduces uncertainty",
    "Models entailment and similarity",
    "Promotes diverse senses"
  ],
  "approximation": "Tighter KL bounds from BIBREF12, BIBREF13 for efficiency and accuracy",
  "comparison": "Outperforms w2g and w2gm on SCWS, benchmark, and entailment datasets",
  "energy_function": "Exponentiated negative KL between Gaussian mixtures, approximated via tighter upper and lower bounds",
  "entailment_capturing": "Asymmetric KL enables entailment (e.g., bench ⊂ trees)",
  "evaluation": "Better Spearman on SCWS and benchmarks; best on multi-sense datasets; weaker on single-sense (MC, RW); YP lacks entailment",
  "initialization": "Uniform init $[-\\sqrt{3/D}, \\sqrt{3/D}]$, diagonal covariance, mixture scores init to 0, softmax normalized",
  "models": [
    "Word2Vec",
    "GloVe",
    "multi-prototype",
    "modified skip-gram + EM",
    "non-parametric",
    "Gaussian per word",
    "multimodal (symmetric)"
  ],
  "objective": "Maximize margin between positive and negative contexts",
  "proposed_method": "Asymmetric KL captures entailment and symmetry (e.g., chair → wood, funny ↔ hilarious)",
  "regularization": "Maximizes intra-word KL, minimizes self-term to encourage diversity",
  "training": "Text8, D=50, 2 mixtures, window=10, Adagrad, lr=0.05, negative sampling=1e-5"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 568 stored · 1 attempt(s) · accepted</summary>

> Word embeddings have evolved from one-hot vectors to sophisticated vector space models that capture semantic similarity. Early methods like Word2Vec and GloVe learned word representations from context or global co-occurrence, but struggled with polysemous words and logical relationships such as entailment. To address these limitations, models introduced mixture of Gaussians, where each word is represented as a blend of Gaussian distributions, each capturing a distinct sense. This allows explicit modeling of multiple meanings and uncertainty. Unlike symmetric similarity measures, the proposed model uses an asymmetric energy function based on exponentiated negative KL divergence, enabling directional relationships like hypernymy (e.g., dog → animal) or causality (e.g., mosquito → malaria).
>
> The KL divergence between Gaussian mixtures is intractable, so the model employs a tighter approximation derived from upper and lower bounds—first via product of Gaussian approximations and then via variational bounds. These bounds are combined to form a tighter, more accurate estimate, with the final KL divergence taken as the average of upper and lower bounds. This approximation balances computational feasibility and modeling accuracy. The model uses diagonal covariance matrices for efficiency, similar to prior work, and initializes mixture components with uniform distribution in the range $[-\sqrt{3/D}, \sqrt{3/D}]$ to ensure zero mean and unit variance. Mixture probabilities are constrained to sum to one via softmax over unconstrained scores, initialized to zero for fairness.
>
> Training was conducted on the Text8 dataset (17 million words from Wikipedia), using 71,290 frequent words via subsampling, with a 50-dimensional embedding and 2-component mixture. The learning rate was set to 0.05, and Adagrad optimizer with mini-batch gradient descent was used. Negative sampling threshold was set to $10^{-5}$. Qualitative results show that words like "plane" split into "geometry" (component 0) and "vehicle" (component 1), while "rock", "star", and "phone" capture multiple senses. The model was evaluated on the SCWS dataset (2003 polysemous/homonymous pairs) using Spearman correlation, where GM_KL outperformed w2g and w2gm across all metrics. On benchmark similarity datasets (SL, WS, MEN, MC, RW, etc.), GM_KL achieved significantly better correlation, especially on datasets with multiple senses. On entailment datasets—including WordNet-derived pairs, crowdsourced semantic relations, and distributionally similar nouns—GM_KL achieved higher precision and F1-score than other models. While w2g performs better on single-sense datasets like MC and RW, GM_KL excels in capturing both semantic similarity and lexical entailment, demonstrating superior performance in modeling real-world word meanings.

</details>

<details><summary>1,024 tokens · JSON · 548 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "advantages": "Captures both word similarity and entailment; better handles polysemy than prior models.",
  "alternative_initialization": "Could use BERT or ELMo, but uniform initialization used for pure performance analysis.",
  "asymmetry_and_entailment": "KL divergence enables asymmetric entailment (e.g., 'chair' → 'wood') via sense alignment; captures lexical entailment through component-specific sense mapping.",
  "diversity_regularization": "Diagonal covariance and softmax-based mixture scores prevent collapse to single senses; scores initialized to 0 for fairness.",
  "energy_function": "Exponentiated negative KL divergence as energy function; uses tighter upper/lower bounds from BIBREF12 and BIBREF13; mean of bounds for tractability.",
  "handling_polysemy": "Prior models (w2g, w2gm) use heuristics or mixtures but lack entailment; GM_KL models multiple senses (e.g., 'plane' → geometry/vehicle, 'rock' → metal/music).",
  "initialization": "Embeddings initialized with uniform distribution $[-\\sqrt{3/D}, \\sqrt{3/D}]$; diagonal covariance used; mixture scores initialized to 0 and converted via softmax.",
  "key_datasets": [
    "Text8",
    "SCWS",
    "SL",
    "WS",
    "WS-R",
    "WS-S",
    "MEN",
    "MC",
    "RG",
    "YP",
    "MTurk-287",
    "MTurk-771",
    "RW",
    "WordNet entailment",
    "crowdsourced semantic relations",
    "distributionally similar nouns"
  ],
  "limitations": "YP lacks entailment data; MC and RW have single senses, so w2g performs better there.",
  "model_comparison": "Trained on Text8 (17M words, 71k frequent words), D=50, 2 mixtures, window=10, batch size=1000; outperforms w2g and w2gm on SCWS, word similarity, and entailment tasks.",
  "optimization": "Adagrad optimizer, learning rate 0.05, negative sampling threshold $10^{-5}$, mini-batch gradient descent.",
  "performance": "GM_KL achieves higher Spearman correlation than w2g/w2gm on SCWS and most similarity datasets; best precision and F1 on entailment tasks; performs best in multi-sense cases.",
  "proposed_approach": "GM_KL: multi-sense embeddings using Gaussian mixtures with max-margin objective based on asymmetric KL divergence; each word has component-specific means, covariances, and weights.",
  "word_embeddings": "Early models (one-hot) only encode order; Word2Vec and GloVe fail with polysemy; GM_KL resolves polysemy via sense decomposition."
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 571 stored · 1 attempt(s) · accepted</summary>

> Word embeddings have evolved from simple one-hot vectors to sophisticated probabilistic models that capture semantic meaning through vector space representations. Early methods like Word2Vec and GloVe learned word contexts, but struggled with polysemous words—those with multiple meanings—and failed to model directional relationships like entailment (e.g., "mosquito → malaria"). To address these limitations, a new model called GM_KL uses Gaussian mixture distributions to represent each word, where each component corresponds to a distinct sense. This allows the model to capture both sense diversity and uncertainty, with word representations defined by mixture weights, means, and diagonal covariances for computational efficiency.
>
> The model initializes embeddings using a uniform distribution in the range $[-\sqrt{3/D}, \sqrt{3/D}]$ to ensure zero mean and unit variance, while mixture component scores are initialized to zero and transformed into probabilities via softmax. Diagonal covariances are used to reduce complexity, similar to established practices. Negative sampling is set to $10^{-5}$, and training employs mini-batch gradient descent with the Adagrad optimizer and an initial learning rate of 0.05. The energy function uses an asymmetric KL divergence to model entailment, replacing symmetric expected likelihood. Due to the intractability of exact KL between Gaussian mixtures, a tighter approximation is applied—combining upper and lower bounds from variational and product approximations—ensuring both accuracy and computational feasibility.
>
> Qualitative results show that "plane" in its 0th component captures the "geometry" sense, while the 1st component reflects "vehicle" meaning. Similarly, "rock" is associated with both "metal" and "music," "star" with "celebrity" and "astronomical," and "phone" with "telephony" and "internet" senses. On the SCWS dataset—containing 2003 polysemous and homonymous word pairs rated by humans—GM_KL outperforms w2g and w2gm in Spearman correlation across multiple metrics, including MaxCos, AvgCos, KL_approx, and KL_comp. On benchmark similarity datasets like SL, WS, MEN, and RW, GM_KL achieves significantly higher correlation than prior models, though w2g performs better on datasets with single senses (e.g., MC, RW). The YP dataset, lacking entailment data, does not benefit from the model’s directional capabilities.
>
> On entailment datasets derived from WordNet, crowdsourced annotations, and distributionally similar nouns, GM_KL achieves superior precision and F1-score compared to w2g and w2gm. This demonstrates its ability to model both semantic similarity and entailment across word senses. The model’s strength lies in balancing sense diversity and directional relationships, making it effective for capturing nuanced lexical structures.

</details>

<details><summary>2,048 tokens · JSON · 262 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "benchmark": "Better Spearman correlation than w2g/w2gm on most datasets; MC/RW: w2g slightly better; YP: no entailment, no benefit",
  "covariance": "Diagonal covariance for efficiency.",
  "entailment": "Better precision/F1 than w2g/w2gm on WordNet, crowdsourced, and distributionally similar nouns datasets",
  "initialization": "Uniform distribution $[-\\sqrt{3/D}, \\sqrt{3/D}]$ for embeddings; BERT/ELMo considered but not used.",
  "key_improvement": "GM_KL captures entailment and sense-specific similarity via asymmetric KL divergence",
  "kl_approx": "Tighter upper/lower bounds from BIBREF12/BIBREF13; final KL as mean of bounds",
  "mixture_scores": "Probabilities in [0,1], sum to 1 via softmax; initialized to 0.",
  "negative_sampling": "Threshold $10^{-5}$",
  "optimizer": "Adagrad, learning rate 0.05",
  "qualitative": "plane: geometry (0), vehicle (1); rock: metal/music; star: celebrity/astrophysical; phone: telephony/internet",
  "scws": "2003 pairs, human-averaged labels; GM_KL best on all metrics"
}
~~~~

</details>
