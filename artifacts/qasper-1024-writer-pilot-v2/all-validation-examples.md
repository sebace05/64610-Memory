# All 24 matched validation examples

## 1. Question Answering and Question Generation as Dual Tasks, chunk 1

QASPER paper `1706.02027`

### Source chunk

```text
Title: Question Answering and Question Generation as Dual Tasks

Abstract: We study the problem of joint question answering (QA) and question generation (QG) in this paper. Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other. On one side, the QA model judges whether the generated question of a QG model is relevant to the answer. On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA. In this paper we regard QA and QG as dual tasks. We propose a training framework that trains the models of QA and QG simultaneously, and explicitly leverages their probabilistic correlation to guide the training process of both models. We implement a QG model based on sequence-to-sequence learning, and a QA model based on recurrent neural network. As all the components of the QA and QG models are differentiable, all the parameters involved in these two models could be conventionally learned with back propagation. We conduct experiments on three datasets. Empirical results show that our training framework improves both QA and QG tasks. The improved QA model performs comparably with strong baseline approaches on all three datasets.

[Paragraph 0; Introduction]
Question answering (QA) and question generation (QG) are two fundamental tasks in natural language processing BIBREF0 , BIBREF1 . Both tasks involve reasoning between a question sequence $q$ and an answer sentence $a$ . In this work, we take answer sentence selection BIBREF2 as the QA task, which is a fundamental QA task and is very important for many applications such as search engine and conversational bots. The task of QA takes a question sentence $q$ and a list of candidate answer sentences as the input, and finds the top relevant answer sentence from the candidate list. The task of QG takes a sentence $a$ as input, and generates a question sentence $q$ which could be answered by $a$ .

[Paragraph 1; Introduction]
It is obvious that the input and the output of these two tasks are (almost) reverse, which is referred to as “duality” in this paper. This duality connects QA and QG, and potentially could help these two tasks to improve each other. Intuitively, QA could improve QG through measuring the relevance between the generated question and the answer. This QA-specific signal could enhance the QG model to generate not only literally similar question string, but also the questions that could be answered by the answer. In turn, QG could improve QA by providing additional signal which stands for the probability of generating a question given the answer.

[Paragraph 2; Introduction]
Moreover, QA and QG have probabilistic correlation as both tasks relate to the joint probability between $q$ and $a$ . Given a question-answer pair $\langle q, a \rangle $ , the joint probability $P(q, a)$ can be computed in two equivalent ways. 

[Paragraph 3; Introduction]
$$P(q, a) = P(a) P(q|a) = P(q)P(a|q)$$   (Eq. 1) 

[Paragraph 4; Introduction]
The conditional distribution $P(q|a)$ is exactly the QG model, and the conditional distribution $P(a|q)$ is closely related to the QA model. Existing studies typically learn the QA model and the QG model separately by minimizing their own loss functions, while ignoring the probabilistic correlation between them.

[Paragraph 5; Introduction]
Based on these considerations, we introduce a training framework that exploits the duality of QA and QG to improve both tasks. There might be different ways of exploiting the duality of QA and QG. In this work, we leverage the probabilistic correlation between QA and QG as the regularization term to influence the training process of both tasks. Specifically, the training objective of our framework is to jointly learn the QA model parameterized by $\theta _{qa}$ and the QG model parameterized by $\theta _{qg}$ by minimizing their loss functions subject to the following constraint. 

[Paragraph 6; Introduction]
$$P_a(a) P(q|a;\theta _{qg}) = P_q(q)P(a|q;\theta _{qa})$$   (Eq. 3) 

[Paragraph 7; Introduction]
 $P_a(a)$ and $P_q(q)$ are the language models for answer sentences and question sentences, respectively.

[Paragraph 8; Introduction]
We examine the effectiveness of our training criterion by applying it to strong neural network based QA and QG models. Specifically, we implement a generative QG model based on sequence-sequence learning, which takes an answer sentence as input and generates a question sentence in an end-to-end fashion. We implement a discriminative QA model based on recurrent neural network, where both question and answer are represented as continuous vector in a sequential way. As every component in the entire framework is differentiable, all the parameters could be conventionally trained through back propagation. We conduct experiments on three datasets BIBREF2 , BIBREF3 , BIBREF4 . Empirical results show that our training framework improves both QA and QG tasks. The improved QA model performs comparably with strong baseline approaches on all three datasets.

[Paragraph 9; The Proposed Framework]
In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models. We also describe the connections and differences between this work and existing studies.

[Paragraph 10; Task Definition and Notations]
This work involves two tasks, namely question answering (QA) and question generation (QG). There are different kinds of QA tasks in natural language processing community. In this work, we take answer sentence selection BIBREF2 as the QA task, which takes a question $q$ and a list of candidate answer sentences $A = \lbrace a_1, a_2, ... , a_{|A|}\rbrace $ as input, and outputs one answer sentence $a_i$ from the candidate list which has the largest probability to be the answer. This QA task is typically viewed as a ranking problem. Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.

[Paragraph 11; Task Definition and Notations]
The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ . In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning. Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .

[Paragraph 12; Algorithm Description]
We describe the proposed algorithm in this subsection. Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG. Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.

[Paragraph 13; Algorithm Description]
The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not. Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero. The details about the QA model will be presented in the next section.

[Paragraph 14; Algorithm Description]
For each correct question-answer pair, the QG specific objective is to minimize the following loss function, 

[Paragraph 15; Algorithm Description]
$$l_{qg}(q, a) = -log P_{qg}(q|a;\theta _{qg})$$   (Eq. 6) 

[Paragraph 16; Algorithm Description]
where $a$ is the correct answer of $q$ . The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer. The QG model will be described in the following section.

[Paragraph 17; Algorithm Description]
[tb] Algorithm Description Input: Language models $P_a(a)$ and $P_q(q)$ for answer and question, respectively; hyper parameters $\lambda _q$ and $\lambda _a$ ; optimizer $opt$ Output: QA model $f_{qa}(a,q)$ parameterized by $\theta _{qa}$ ; QG model $P_{qg}(q|a)$ parameterized by $\theta _{qg}$ Randomly initialize $\theta _{qa}$ and $P_q(q)$0 Get a minibatch of positive QA pairs $P_q(q)$1 , where $P_q(q)$2 is the answer of $P_q(q)$3 ; Get a minibatch of negative QA pairs $P_q(q)$4 , where $P_q(q)$5 is not the answer of $P_q(q)$6 ;

[Paragraph 18; Algorithm Description]
Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .


```

### Previous prose notebook

```text

```

### Prose target (1,009 stored tokens)

```text
[Overview]
- We study the problem of joint question answering (QA) and question generation (QG) in this paper.
- Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.
- On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.
- On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.
- In this paper we regard QA and QG as dual tasks.
- We propose a training framework that trains the models of QA and QG simultaneously, and explicitly leverages their probabilistic correlation to guide the training process of both models.
- We implement a QG model based on sequence-to-sequence learning, and a QA model based on recurrent neural network.
- As all the components of the QA and QG models are differentiable, all the parameters involved in these two models could be conventionally learned with back propagation.
- Empirical results show that our training framework improves both QA and QG tasks.
- The improved QA model performs comparably with strong baseline approaches on all three datasets.
- Both tasks involve reasoning between a question sequence $q$ and an answer sentence $a$ .
- The task of QA takes a question sentence $q$ and a list of candidate answer sentences as the input, and finds the top relevant answer sentence from the candidate list.
- The task of QG takes a sentence $a$ as input, and generates a question sentence $q$ which could be answered by $a$ .
- Intuitively, QA could improve QG through measuring the relevance between the generated question and the answer.
- In turn, QG could improve QA by providing additional signal which stands for the probability of generating a question given the answer.
- Given a question-answer pair $\langle q, a \rangle $ , the joint probability $P(q, a)$ can be computed in two equivalent ways.
- The conditional distribution $P(q|a)$ is exactly the QG model, and the conditional distribution $P(a|q)$ is closely related to the QA model.
- Existing studies typically learn the QA model and the QG model separately by minimizing their own loss functions, while ignoring the probabilistic correlation between them.
- Based on these considerations, we introduce a training framework that exploits the duality of QA and QG to improve both tasks.
- There might be different ways of exploiting the duality of QA and QG.
- In this work, we leverage the probabilistic correlation between QA and QG as the regularization term to influence the training process of both tasks.
- We examine the effectiveness of our training criterion by applying it to strong neural network based QA and QG models.
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
```

### Previous JSON notebook

```json
{}
```

### JSON target (986 stored tokens)

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ ."
  ],
  "overview": [
    "We study the problem of joint question answering (QA) and question generation (QG) in this paper.",
    "Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.",
    "On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.",
    "On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.",
    "In this paper we regard QA and QG as dual tasks.",
    "We propose a training framework that trains the models of QA and QG simultaneously, and explicitly leverages their probabilistic correlation to guide the training process of both models.",
    "We implement a QG model based on sequence-to-sequence learning, and a QA model based on recurrent neural network.",
    "As all the components of the QA and QG models are differentiable, all the parameters involved in these two models could be conventionally learned with back propagation.",
    "Empirical results show that our training framework improves both QA and QG tasks.",
    "The improved QA model performs comparably with strong baseline approaches on all three datasets.",
    "Both tasks involve reasoning between a question sequence $q$ and an answer sentence $a$ .",
    "The task of QA takes a question sentence $q$ and a list of candidate answer sentences as the input, and finds the top relevant answer sentence from the candidate list.",
    "The task of QG takes a sentence $a$ as input, and generates a question sentence $q$ which could be answered by $a$ .",
    "Intuitively, QA could improve QG through measuring the relevance between the generated question and the answer.",
    "In turn, QG could improve QA by providing additional signal which stands for the probability of generating a question given the answer.",
    "Given a question-answer pair $\\langle q, a \\rangle $ , the joint probability $P(q, a)$ can be computed in two equivalent ways.",
    "The conditional distribution $P(q|a)$ is exactly the QG model, and the conditional distribution $P(a|q)$ is closely related to the QA model.",
    "Existing studies typically learn the QA model and the QG model separately by minimizing their own loss functions, while ignoring the probabilistic correlation between them.",
    "Based on these considerations, we introduce a training framework that exploits the duality of QA and QG to improve both tasks.",
    "There might be different ways of exploiting the duality of QA and QG.",
    "In this work, we leverage the probabilistic correlation between QA and QG as the regularization term to influence the training process of both tasks.",
    "We examine the effectiveness of our training criterion by applying it to strong neural network based QA and QG models."
  ]
}
```

## 2. Question Answering and Question Generation as Dual Tasks, chunk 2

QASPER paper `1706.02027`

### Source chunk

```text
[Paragraph 19; Algorithm Description]
$$\nonumber G_{qa} = \triangledown _{\theta _{qa}} &\frac{1}{m}\sum _{i = 1}^{m}[l_{qa}(f_{qa}(a^p_i,q^p_i;\theta _{qa}), 1) \\
&\nonumber + l_{qa}(f_{qa}(a^n_i,q^n_i;\theta _{qa}),0) \\
& +\lambda _al_{dual}(a^p_i,q^p_i;\theta _{qa}, \theta _{qg})]$$   (Eq. 7) 

[Paragraph 20; Algorithm Description]
$$\nonumber G_{qg} = \triangledown _{\theta _{qg}} &\frac{1}{m}\sum _{i = 1}^{m}[\ l_{qg}(q^p_i,a^p_i) \\& + \lambda _ql_{dual}(q^p_i,a^p_i;\theta _{qa}, \theta _{qg})]$$   (Eq. 8) 

[Paragraph 21; Algorithm Description]
 Update $\theta _{qa}$ and $\theta _{qg}$ $\theta _{qa} \leftarrow opt(\theta _{qa}, G_{qa})$ , $\theta _{qg} \leftarrow opt(\theta _{qg}, G_{qg})$ models converged

[Paragraph 22; Algorithm Description]
The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 . Specifically, given a correct $\langle q, a \rangle $ pair, we would like to minimize the following loss function, 

[Paragraph 23; Algorithm Description]
$$ \nonumber l_{dual}(a,q;\theta _{qa}, \theta _{qg}) &= [logP_a(a) + log P(q|a;\theta _{qg}) \\
& - logP_q(q) - logP(a|q;\theta _{qa})]^2$$   (Eq. 9) 

[Paragraph 24; Algorithm Description]
 where $P_a(a)$ and $P_q(q)$ are marginal distributions, which could be easily obtained through language model. $P(a|q;\theta _{qg})$ could also be easily calculated with the markov chain rule: $P(q|a;\theta _{qg}) = \prod _{t=1}^{|q|} P(q_t|q_{<t}, a;\theta _{qg})$ , where the function $P(q_t|q_{<t}, a;\theta _{qg})$ is the same with the decoder of the QG model (detailed in the following section).

[Paragraph 25; Algorithm Description]
However, the conditional probability $P(a|q;\theta _{qa})$ is different from the output of the QA model $f_{qa}(a,q;\theta _{qa})$ . To address this, given a question $q$ , we sample a set of answer sentences $A^{\prime }$ , and derive the conditional probability $P(a|q;\theta _{qa})$ based on our QA model with the following equation. 

[Paragraph 26; Algorithm Description]
$$\nonumber &P(a|q;\theta _{qa}) = \\
&\dfrac{exp(f_{qa}(a,q;\theta _{qa}))}{exp(f_{qa}(a,q;\theta _{qa})) + \sum _{a^{\prime } \in A^{\prime }} exp(f_{qa}(a^{\prime },q;\theta _{qa}))}$$   (Eq. 10) 

[Paragraph 27; Algorithm Description]
In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.

[Paragraph 28; Relationships with Existing Studies]
Our work differs from BIBREF5 in that they regard reading comprehension (RC) as the main task, and regard question generation as the auxiliary task to boost the main task RC. In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously. Our approach differs from Generative Domain-Adaptive Nets BIBREF5 in that we do not pretrain the QA model. Our QA and QG models are jointly learned from random initialization. Moreover, our QA task differs from RC in that the answer in our task is a sentence rather than a text span from a sentence.

[Paragraph 29; Relationships with Existing Studies]
Our approach is inspired by dual learning BIBREF6 , BIBREF7 , which leverages the duality between two tasks to improve each other. Different from the dual learning BIBREF6 paradigm, our framework learns both models from scratch and does not need task-specific pretraining. The recently introduced supervised dual learning BIBREF7 has been successfully applied to image recognition, machine translation and sentiment analysis. Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering. Our approach differs from Generative Adversarial Nets (GAN) BIBREF8 in two respects. On one hand, the goal of original GAN is to learn a powerful generator, while the discriminative task is regarded as the auxiliary task. The roles of the two tasks in our framework are the same. On the other hand, the discriminative task of GAN aims to distinguish between the real data and the artificially generated data, while we focus on the real QA task.

[Paragraph 30; The Question Answering Model]
We describe the details of the question answer (QA) model in this section. Overall, a QA model could be formulated as a function $f_{qa}(q, a;\theta _{qa})$ parameterized by $\theta _{qa}$ that maps a question-answer pair to a scalar. In the inference process, given a $q$ and a list of candidate answer sentences, $f_{qa}(q, a;\theta _{qa})$ is used to calculate the relevance between $q$ and every candidate $a$ . The top ranked answer sentence is regarded as the output.

[Paragraph 31; The Question Answering Model]
We develop a neural network based QA model. Specifically, we first represent each word as a low dimensional and real-valued vector, also known as word embedding BIBREF9 , BIBREF10 , BIBREF11 . Afterwards, we use recurrent neural network (RNN) to map a question of variable length to a fixed-length vector. To avoid the problem of gradient vanishing, we use gated recurrent unit (GRU) BIBREF12 as the basic computation unit. The approach recursively calculates the hidden vector $h_{t}$ based on the current word vector $e^q_t$ and the output vector $h_{t-1}$ in the last time step, 

[Paragraph 32; The Question Answering Model]
$$&z_i = \sigma (W_{z}e^q_{i} + U_{z}{h}_{i-1}) \\
&r_i = \sigma (W_{r}e^q_{i} + U_{r}{h}_{i-1}) \\
&\widetilde{h}_i = \tanh (W_{h}e^q_{i} + U_{h}(r_i \odot {h}_{i-1})) \\
&{h}_{i} = z_i \odot \widetilde{h}_i + (1-z_i) \odot {h}_{i-1}$$   (Eq. 12) 

[Paragraph 33; The Question Answering Model]
 where $z_i$ and $r_i$ are update and reset gates of s, $\odot $ stands for element-wise multiplication, $\sigma $ is sigmoid function. We use a bi-directional RNN to get the meaning of a question from both directions, and use the concatenation of two last hidden states as the final question vector $v_q$ . We compute the answer sentence vector $v_a$ in the same way.


```

### Previous prose notebook

```text
[Overview]
- We study the problem of joint question answering (QA) and question generation (QG) in this paper.
- Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.
- On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.
- On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.
- In this paper we regard QA and QG as dual tasks.
- We propose a training framework that trains the models of QA and QG simultaneously, and explicitly leverages their probabilistic correlation to guide the training process of both models.
- We implement a QG model based on sequence-to-sequence learning, and a QA model based on recurrent neural network.
- As all the components of the QA and QG models are differentiable, all the parameters involved in these two models could be conventionally learned with back propagation.
- Empirical results show that our training framework improves both QA and QG tasks.
- The improved QA model performs comparably with strong baseline approaches on all three datasets.
- Both tasks involve reasoning between a question sequence $q$ and an answer sentence $a$ .
- The task of QA takes a question sentence $q$ and a list of candidate answer sentences as the input, and finds the top relevant answer sentence from the candidate list.
- The task of QG takes a sentence $a$ as input, and generates a question sentence $q$ which could be answered by $a$ .
- Intuitively, QA could improve QG through measuring the relevance between the generated question and the answer.
- In turn, QG could improve QA by providing additional signal which stands for the probability of generating a question given the answer.
- Given a question-answer pair $\langle q, a \rangle $ , the joint probability $P(q, a)$ can be computed in two equivalent ways.
- The conditional distribution $P(q|a)$ is exactly the QG model, and the conditional distribution $P(a|q)$ is closely related to the QA model.
- Existing studies typically learn the QA model and the QG model separately by minimizing their own loss functions, while ignoring the probabilistic correlation between them.
- Based on these considerations, we introduce a training framework that exploits the duality of QA and QG to improve both tasks.
- There might be different ways of exploiting the duality of QA and QG.
- In this work, we leverage the probabilistic correlation between QA and QG as the regularization term to influence the training process of both tasks.
- We examine the effectiveness of our training criterion by applying it to strong neural network based QA and QG models.
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
```

### Prose target (1,018 stored tokens)

```text
[Overview]
- We study the problem of joint question answering (QA) and question generation (QG) in this paper.
- Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.
- On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.
- On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.
- In this paper we regard QA and QG as dual tasks.
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
- To address this, given a question $q$ , we sample a set of answer sentences $A^{\prime }$ , and derive the conditional probability $P(a|q;\theta _{qa})$ based on our QA model with the following equation.
- In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.
- In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.
- Our QA and QG models are jointly learned from random initialization.
- Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.
- On one hand, the goal of original GAN is to learn a powerful generator, while the discriminative task is regarded as the auxiliary task.
- The roles of the two tasks in our framework are the same.
- On the other hand, the discriminative task of GAN aims to distinguish between the real data and the artificially generated data, while we focus on the real QA task.
- We describe the details of the question answer (QA) model in this section.
- Overall, a QA model could be formulated as a function $f_{qa}(q, a;\theta _{qa})$ parameterized by $\theta _{qa}$ that maps a question-answer pair to a scalar.
- In the inference process, given a $q$ and a list of candidate answer sentences, $f_{qa}(q, a;\theta _{qa})$ is used to calculate the relevance between $q$ and every candidate $a$ .
- The top ranked answer sentence is regarded as the output.
- Afterwards, we use recurrent neural network (RNN) to map a question of variable length to a fixed-length vector.
- We use a bi-directional RNN to get the meaning of a question from both directions, and use the concatenation of two last hidden states as the final question vector $v_q$ .
- We compute the answer sentence vector $v_a$ in the same way.
```

### Previous JSON notebook

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ ."
  ],
  "overview": [
    "We study the problem of joint question answering (QA) and question generation (QG) in this paper.",
    "Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.",
    "On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.",
    "On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.",
    "In this paper we regard QA and QG as dual tasks.",
    "We propose a training framework that trains the models of QA and QG simultaneously, and explicitly leverages their probabilistic correlation to guide the training process of both models.",
    "We implement a QG model based on sequence-to-sequence learning, and a QA model based on recurrent neural network.",
    "As all the components of the QA and QG models are differentiable, all the parameters involved in these two models could be conventionally learned with back propagation.",
    "Empirical results show that our training framework improves both QA and QG tasks.",
    "The improved QA model performs comparably with strong baseline approaches on all three datasets.",
    "Both tasks involve reasoning between a question sequence $q$ and an answer sentence $a$ .",
    "The task of QA takes a question sentence $q$ and a list of candidate answer sentences as the input, and finds the top relevant answer sentence from the candidate list.",
    "The task of QG takes a sentence $a$ as input, and generates a question sentence $q$ which could be answered by $a$ .",
    "Intuitively, QA could improve QG through measuring the relevance between the generated question and the answer.",
    "In turn, QG could improve QA by providing additional signal which stands for the probability of generating a question given the answer.",
    "Given a question-answer pair $\\langle q, a \\rangle $ , the joint probability $P(q, a)$ can be computed in two equivalent ways.",
    "The conditional distribution $P(q|a)$ is exactly the QG model, and the conditional distribution $P(a|q)$ is closely related to the QA model.",
    "Existing studies typically learn the QA model and the QG model separately by minimizing their own loss functions, while ignoring the probabilistic correlation between them.",
    "Based on these considerations, we introduce a training framework that exploits the duality of QA and QG to improve both tasks.",
    "There might be different ways of exploiting the duality of QA and QG.",
    "In this work, we leverage the probabilistic correlation between QA and QG as the regularization term to influence the training process of both tasks.",
    "We examine the effectiveness of our training criterion by applying it to strong neural network based QA and QG models."
  ]
}
```

### JSON target (1,002 stored tokens)

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ .",
    "To address this, given a question $q$ , we sample a set of answer sentences $A^{\\prime }$ , and derive the conditional probability $P(a|q;\\theta _{qa})$ based on our QA model with the following equation.",
    "In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.",
    "In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.",
    "Our QA and QG models are jointly learned from random initialization.",
    "Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.",
    "On one hand, the goal of original GAN is to learn a powerful generator, while the discriminative task is regarded as the auxiliary task.",
    "The roles of the two tasks in our framework are the same.",
    "On the other hand, the discriminative task of GAN aims to distinguish between the real data and the artificially generated data, while we focus on the real QA task.",
    "We describe the details of the question answer (QA) model in this section.",
    "Overall, a QA model could be formulated as a function $f_{qa}(q, a;\\theta _{qa})$ parameterized by $\\theta _{qa}$ that maps a question-answer pair to a scalar.",
    "In the inference process, given a $q$ and a list of candidate answer sentences, $f_{qa}(q, a;\\theta _{qa})$ is used to calculate the relevance between $q$ and every candidate $a$ .",
    "The top ranked answer sentence is regarded as the output.",
    "Afterwards, we use recurrent neural network (RNN) to map a question of variable length to a fixed-length vector.",
    "We use a bi-directional RNN to get the meaning of a question from both directions, and use the concatenation of two last hidden states as the final question vector $v_q$ .",
    "We compute the answer sentence vector $v_a$ in the same way."
  ],
  "overview": [
    "We study the problem of joint question answering (QA) and question generation (QG) in this paper.",
    "Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.",
    "On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.",
    "On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.",
    "In this paper we regard QA and QG as dual tasks."
  ]
}
```

## 3. Question Answering and Question Generation as Dual Tasks, chunk 3

QASPER paper `1706.02027`

### Source chunk

```text
[Paragraph 34; The Question Answering Model]
After obtaining $v_q$ and $v_a$ , we implement a simple yet effective way to calculate the relevance between question-sentence pair. Specifically, we represent a question-answer pair as the concatenation of four vectors, namely $v(q, a) = [v_q; v_a; v_q \odot v_a ; e_{c(q,a)}]$ , where $\odot $ means element-wise multiplication, $c(q,a)$ is the number of co-occurred words in $q$ and $a$ . We observe that incorporating the embedding of the word co-occurrence $e^c_{c(q,a)}$ could empirically improve the QA performance. We use an additional embedding matrix $L_c \in \mathbb {R}^{d_c \times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size. The values of $v_a$1 are jointly learned during training. The output scalar $v_a$2 is calculated by feeding $v_a$3 to a linear layer followed by $v_a$4 . We feed $v_a$5 to a $v_a$6 layer and use negative log-likelihood as the QA specific loss function. The basic idea of this objective is to classify whether a given question-answer is correct or not. We also implemented a ranking based loss function $v_a$7 , whose basic idea is to assign the correct QA pair a higher score than a randomly select QA pair. However, our empirical results showed that the ranking loss performed worse than the negative log-likelihood loss function. We use log-likelihood as the QA loss function in the experiment.

[Paragraph 35; The Question Generation Model]
We describe the question generation (QG) model in this section. The model is inspired by the recent success of sequence-to-sequence learning in neural machine translation. Specifically, the QG model first calculates the representation of the answer sentence with an encoder, and then takes the answer vector to generate a question in a sequential way with a decoder. We will present the details of the encoder and the decoder, respectively.

[Paragraph 36; The Question Generation Model]
The goal of the encoder is to represent a variable-length answer sentence ${a}$ as a fixed-length continuous vector. The encoder could be implemented with different neural network architectures such as convolutional neural network BIBREF13 , BIBREF14 and recurrent neural network (RNN) BIBREF15 , BIBREF16 . In this work, we use bidirectional RNN based on GRU unit, which is consistent with our QA model as described in Section 3. The concatenation of the last hidden vectors from both directions is used as the output of the encoder, which is also used as the initial hidden state of the decoder.

[Paragraph 37; The Question Generation Model]
The decoder takes the output of the encoder and generates the question sentence. We implement a RNN based decoder, which works in a sequential way and generates one question word at each time step. The decoder generates a word $q_{t}$ at each time step $t$ based on the representation of $a$ and the previously predicted question words $q_{<t}=\lbrace q_1,q_2,...,q_{t-1}\rbrace $ . This process is formulated as follows. 

[Paragraph 38; The Question Generation Model]
$$p(q|a)=\prod ^{|q|}_{t=1}p(q_{t}|q_{<t},a)$$   (Eq. 14) 

[Paragraph 39; The Question Generation Model]
Specifically, we use an attention-based architecture BIBREF17 , which selectively finds relevant information from the answer sentence when generating the question word. Therefore, the conditional probability is calculated as follows. 

[Paragraph 40; The Question Generation Model]
$$p(q_{t}|q_{<t},a)=f_{dec}(q_{t-1},s_{t}, c_t)$$   (Eq. 15) 

[Paragraph 41; The Question Generation Model]
where $s_{t}$ is the hidden state of GRU based RNN at time step $t$ , and $c_t$ is the attention state at time step $t$ . The attention mechanism assigns a probability/weight to each hidden state in the encoder at one time step, and calculates the attention state $c_t$ through weighted averaging the hidden states of the encoder: $c_{t}=\sum ^{|a|}_{i=1}\alpha _{\langle t,i\rangle }h_i$ . When calculating the attention weight of $h_i$ at time step $t$ , we also take into account of the attention distribution in the last time step. Potentially, the model could remember which contexts from answer sentence have been used before, and does not repeatedly use these words to generate the question words. 

[Paragraph 42; The Question Generation Model]
$$\alpha _{\langle t,i\rangle }=\frac{\exp {[z(s_{t},h_i,\sum ^{N}_{j=1}\alpha _{\langle t-1,j\rangle }h_j)]}}{\sum ^{H}_{i^{\prime }=1}\exp {[z(s_{t},h_{i^{\prime }},\sum ^{N}_{j=1}\alpha _{\langle t-1,j\rangle }h_{j})]}}$$   (Eq. 16) 

[Paragraph 43; The Question Generation Model]
Afterwards, we feed the concatenation of $s_t$ and $c_t$ to a linear layer followed by a $softmax$ function. The output dimension of the $softmax$ layer is equal to the number of top frequent question words (e.g. 30K or 50K) in the training data. The output values of the $softmax$ layer form the probability distribution of the question words to be generated. Furthermore, we observe that question sentences typically include informative but low-frequency words such as named entities or numbers. These low-frequency words are closely related to the answer sentence but could not be well covered in the target vocabulary. To address this, we add a simple yet effective post-processing step which replaces each “unknown word” with the most relevant word from the answer sentence. Following BIBREF18 , we use the attention probability as the relevance score of each word from the answer sentence. Copying mechanism BIBREF19 , BIBREF20 is an alternative solution that adaptively determines whether the generated word comes from the target vocabulary or from the answer sentence.

[Paragraph 44; The Question Generation Model]
Since every component of the QG model is differentiable, all the parameters could be learned in an end-to-end way with back propagation. Given a question-answer pair $\langle q,a\rangle $ , where $a$ is the correct answer of the question $q$ , the training objective is to minimize the following negative log-likelihood. 

[Paragraph 45; The Question Generation Model]
$$l_{qg}(q,a)=-\sum ^{|q|}_{t=1}\log [p(y_t|y_{<t},a)]$$   (Eq. 17) 

[Paragraph 46; The Question Generation Model]
In the inference process, we use beam search to get the top- $K$ confident results, where $K$ is the beam size. The inference process stops when the model generates the symbol $\langle eos \rangle $ which stands for the end of sentence.

[Paragraph 47; Experiment]
We describe the experimental setting and report empirical results in this section.

[Paragraph 48; Experimental Setting]
We conduct experiments on three datasets, including MARCO BIBREF4 , SQUAD BIBREF3 , and WikiQA BIBREF2 .

[Paragraph 49; Experimental Setting]
The MARCO and SQUAD datasets are originally developed for the reading comprehension (RC) task, the goal of which is to answer a question with a text span from a document. Despite our QA task (answer sentence selection) is different from RC, we use these two datasets because of two reasons. The first reason is that to our knowledge they are the QA datasets that contains largest manually labeled question-answer pairs. The second reason is that, we could derive two QA datasets for answer sentence selection from the original MARCO and SQUAD datasets, with an assumption that the answer sentences containing the correct answer span are correct, and vice versa. We believe that our training framework could be easily applied to RC task, but we that is out of the focus of this work.

[Paragraph 50; Experimental Setting]
We also conduct experiments on WikiQA BIBREF2 , which is a benchmark dataset for answer sentence selection. Despite its data size is relatively smaller compared with MARCO and SQUAD, we still apply our algorithm on this data and report empirical results to further compare with existing algorithms.

[Paragraph 51; Experimental Setting]
It is worth to note that a common characteristic of MARCO and SQUAD is that the ground truth of the test is invisible to the public. Therefore, we randomly split the original validation set into the dev set and the test set. The statistics of SQUAD and MARCO datasets are given in Table 1 . We use the official split of the WikiQA dataset. We apply exactly the same model to these three datasets.


```

### Previous prose notebook

```text
[Overview]
- We study the problem of joint question answering (QA) and question generation (QG) in this paper.
- Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.
- On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.
- On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.
- In this paper we regard QA and QG as dual tasks.
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
- To address this, given a question $q$ , we sample a set of answer sentences $A^{\prime }$ , and derive the conditional probability $P(a|q;\theta _{qa})$ based on our QA model with the following equation.
- In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.
- In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.
- Our QA and QG models are jointly learned from random initialization.
- Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.
- On one hand, the goal of original GAN is to learn a powerful generator, while the discriminative task is regarded as the auxiliary task.
- The roles of the two tasks in our framework are the same.
- On the other hand, the discriminative task of GAN aims to distinguish between the real data and the artificially generated data, while we focus on the real QA task.
- We describe the details of the question answer (QA) model in this section.
- Overall, a QA model could be formulated as a function $f_{qa}(q, a;\theta _{qa})$ parameterized by $\theta _{qa}$ that maps a question-answer pair to a scalar.
- In the inference process, given a $q$ and a list of candidate answer sentences, $f_{qa}(q, a;\theta _{qa})$ is used to calculate the relevance between $q$ and every candidate $a$ .
- The top ranked answer sentence is regarded as the output.
- Afterwards, we use recurrent neural network (RNN) to map a question of variable length to a fixed-length vector.
- We use a bi-directional RNN to get the meaning of a question from both directions, and use the concatenation of two last hidden states as the final question vector $v_q$ .
- We compute the answer sentence vector $v_a$ in the same way.
```

### Prose target (1,021 stored tokens)

```text
[Data]
- The statistics of SQUAD and MARCO datasets are given in Table 1 .
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- We use an additional embedding matrix $L_c \in \mathbb {R}^{d_c \times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.
- The values of $v_a$1 are jointly learned during training.
- The output scalar $v_a$2 is calculated by feeding $v_a$3 to a linear layer followed by $v_a$4 .
- We feed $v_a$5 to a $v_a$6 layer and use negative log-likelihood as the QA specific loss function.
- We also implemented a ranking based loss function $v_a$7 , whose basic idea is to assign the correct QA pair a higher score than a randomly select QA pair.
- In this work, we use bidirectional RNN based on GRU unit, which is consistent with our QA model as described in Section 3.
- The decoder generates a word $q_{t}$ at each time step $t$ based on the representation of $a$ and the previously predicted question words $q_{<t}=\lbrace q_1,q_2,...,q_{t-1}\rbrace $ .
- The attention mechanism assigns a probability/weight to each hidden state in the encoder at one time step, and calculates the attention state $c_t$ through weighted averaging the hidden states of the encoder: $c_{t}=\sum ^{|a|}_{i=1}\alpha _{\langle t,i\rangle }h_i$ .
- The output dimension of the $softmax$ layer is equal to the number of top frequent question words (e.g. 30K or 50K) in the training data.
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
- To address this, given a question $q$ , we sample a set of answer sentences $A^{\prime }$ , and derive the conditional probability $P(a|q;\theta _{qa})$ based on our QA model with the following equation.
- In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.
- In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.
- Our QA and QG models are jointly learned from random initialization.
- Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.
- The roles of the two tasks in our framework are the same.
- The top ranked answer sentence is regarded as the output.
```

### Previous JSON notebook

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ .",
    "To address this, given a question $q$ , we sample a set of answer sentences $A^{\\prime }$ , and derive the conditional probability $P(a|q;\\theta _{qa})$ based on our QA model with the following equation.",
    "In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.",
    "In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.",
    "Our QA and QG models are jointly learned from random initialization.",
    "Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.",
    "On one hand, the goal of original GAN is to learn a powerful generator, while the discriminative task is regarded as the auxiliary task.",
    "The roles of the two tasks in our framework are the same.",
    "On the other hand, the discriminative task of GAN aims to distinguish between the real data and the artificially generated data, while we focus on the real QA task.",
    "We describe the details of the question answer (QA) model in this section.",
    "Overall, a QA model could be formulated as a function $f_{qa}(q, a;\\theta _{qa})$ parameterized by $\\theta _{qa}$ that maps a question-answer pair to a scalar.",
    "In the inference process, given a $q$ and a list of candidate answer sentences, $f_{qa}(q, a;\\theta _{qa})$ is used to calculate the relevance between $q$ and every candidate $a$ .",
    "The top ranked answer sentence is regarded as the output.",
    "Afterwards, we use recurrent neural network (RNN) to map a question of variable length to a fixed-length vector.",
    "We use a bi-directional RNN to get the meaning of a question from both directions, and use the concatenation of two last hidden states as the final question vector $v_q$ .",
    "We compute the answer sentence vector $v_a$ in the same way."
  ],
  "overview": [
    "We study the problem of joint question answering (QA) and question generation (QG) in this paper.",
    "Our intuition is that QA and QG have intrinsic connections and these two tasks could improve each other.",
    "On one side, the QA model judges whether the generated question of a QG model is relevant to the answer.",
    "On the other side, the QG model provides the probability of generating a question given the answer, which is a useful evidence that in turn facilitates QA.",
    "In this paper we regard QA and QG as dual tasks."
  ]
}
```

### JSON target (1,006 stored tokens)

```json
{
  "data": [
    "The statistics of SQUAD and MARCO datasets are given in Table 1 ."
  ],
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "We use an additional embedding matrix $L_c \\in \\mathbb {R}^{d_c \\times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.",
    "The values of $v_a$1 are jointly learned during training.",
    "The output scalar $v_a$2 is calculated by feeding $v_a$3 to a linear layer followed by $v_a$4 .",
    "We feed $v_a$5 to a $v_a$6 layer and use negative log-likelihood as the QA specific loss function.",
    "We also implemented a ranking based loss function $v_a$7 , whose basic idea is to assign the correct QA pair a higher score than a randomly select QA pair.",
    "In this work, we use bidirectional RNN based on GRU unit, which is consistent with our QA model as described in Section 3.",
    "The decoder generates a word $q_{t}$ at each time step $t$ based on the representation of $a$ and the previously predicted question words $q_{<t}=\\lbrace q_1,q_2,...,q_{t-1}\\rbrace $ .",
    "The attention mechanism assigns a probability/weight to each hidden state in the encoder at one time step, and calculates the attention state $c_t$ through weighted averaging the hidden states of the encoder: $c_{t}=\\sum ^{|a|}_{i=1}\\alpha _{\\langle t,i\\rangle }h_i$ .",
    "The output dimension of the $softmax$ layer is equal to the number of top frequent question words (e.g. 30K or 50K) in the training data.",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ .",
    "To address this, given a question $q$ , we sample a set of answer sentences $A^{\\prime }$ , and derive the conditional probability $P(a|q;\\theta _{qa})$ based on our QA model with the following equation.",
    "In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.",
    "In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.",
    "Our QA and QG models are jointly learned from random initialization.",
    "Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.",
    "The roles of the two tasks in our framework are the same.",
    "The top ranked answer sentence is regarded as the output."
  ]
}
```

## 4. Question Answering and Question Generation as Dual Tasks, chunk 4

QASPER paper `1706.02027`

### Source chunk

```text
[Paragraph 52; Experimental Setting]
We evaluate our QA system with three standard evaluation metrics: Mean Average Precision (MAP), Mean Reciprocal Rank (MRR) and Precision@1 (P@1) BIBREF23 . It is hard to find a perfect way to automatically evaluate the performance of a QG system. In this work, we use BLEU-4 BIBREF24 score as the evaluation metric, which measures the overlap between the generated question and the ground truth.

[Paragraph 53; Implementation Details]
We train the parameters of the QA model and the QG model simultaneously. We randomly initialize the parameters in both models with a combination of the fan-in and fan-out BIBREF25 . The parameters of word embedding matrices are shared in the QA model and the QG model. In order to learn question and answer specific word meanings, we use two different embedding matrices for question words and answer words. The vocabularies are the most frequent 30K words from the questions and answers in the training data. We set the dimension of word embedding as 300, the hidden length of encoder and decoder in the QG model as 512, the hidden length of GRU in the QA model as 100, the dimension of word co-occurrence embedding as 10, the vocabulary size of the word co-occurrence embedding as 10, the hidden length of the attention layer as 30. We initialize the learning rate as 2.0, and use AdaDelta BIBREF26 to adaptively decrease the learning rate. We use mini-batch training, and empirically set the batch size as 64. The sampled answer sentences do not come from the same passage. We get 10 batches (640 instances) and sort them by answer length for accelerating the training process. The negative samples come from these 640 instances, which are from different passages.

[Paragraph 54; Implementation Details]
In this work, we use smoothed bigram language models as $p_a(a)$ and $p_q(q)$ . We also tried trigram language model but did not get improved performance. Alternatively, one could also implement neural language model and jointly learn the parameters in the training process.

[Paragraph 55; Results and Analysis]
We first report results on the MARCO and SQUAD datasets. As the dataset is splitted by ourselves, we do not have previously reported results for comparison. We compare with the following four baseline methods. It has been proven that word co-occurrence is a very simple yet effective feature for this task BIBREF2 , BIBREF22 , so the first two baselines are based on the word co-occurrence between a question sentence and the candidate answer sentence. WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence. The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments. We also compare with CDSSM BIBREF21 , which is a very strong neural network approach to model the semantic relatedness of a sentence pair. We further compare with ABCNN BIBREF22 , which has been proven very powerful in various sentence matching tasks. Basic QA is our QA model which does not use the duality between QA and QG. Our ultimate model is abbreviated as Dual QA.

[Paragraph 56; Results and Analysis]
The QA performance on MARCO and SQUAD datasets are given in Table 2 . We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset. On the SQUAD dataset, Dual QA achieves the best performance among all these methods. On the MARCO dataset, Dual QA performs comparably with ABCNN.

[Paragraph 57; Results and Analysis]
We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm. It is interesting that word co-occurrence based method (WgtWordCnt) is very strong and hard to beat on the MARCO dataset. Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.

[Paragraph 58; Results and Analysis]
Results on the WikiQA dataset is given in Table 3 . On this dataset, previous studies typically report results based on their deep features plus the number of words that occur both in the question and in the answer BIBREF2 , BIBREF22 . We also follow this experimental protocol. We can find that our basic QA model is simple yet effective. The Dual QA model achieves comparably to strong baseline methods.

[Paragraph 59; Results and Analysis]
To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets. The results of our QG model with or without using joint training are given in Table 5 . We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.

[Paragraph 60; Results and Analysis]
We would like to investigate how the joint training process improves the QA and QG models. To this end, we analyze the results of development set on the SQUAD dataset. We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results. Examples are given in Table 4 . From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct. For example, compared with the Basic QG model, the Dual QG model generates more informative words, such as “green” in the first example, “purpose” in the second example, and “how much” in the third example. We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question. It also helps QG because the QA model is trained to give a higher score to the real question-answer pair, so that generating more answer-alike words gives the generated question a higher QA score.

[Paragraph 61; Results and Analysis]
Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions. We find that our QG model not always finds the point of the reference question. This is not surprising because the questions from these two reading comprehension datasets only focus on some spans of a sentence, rather than the entire sentence. Therefore, the source side (answer sentence) carries more information than the target side (question sentence). Moreover, we do not use the answer position information in our QG model. Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions. We are aware of incorporating the position of the answer span could get improved performance BIBREF29 , however, the focus of this work is a sentence level QA task rather than reading comprehension. Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks. Pushing forward this area also requires large scale sentence level QA datasets.

[Paragraph 62; Discussion]
We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.

[Paragraph 63; Discussion]
In this work, “duality” means that the QA task and the QG task are equally important. This characteristic makes our work different from Generative Domain-Adaptive Nets BIBREF5 and Generative Adversarial Nets (GAN) BIBREF8 , both of which have a main task and regard another task as the auxiliary one. There are different ways to leverage the “duality” of QA and QG to improve both tasks. We categorize them into two groups. The first group is about the training process and the second group is about the inference process. From this perspective, dual learning BIBREF6 is a solution that leverages the duality in the training process. In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models. Our work also belongs to the first group. Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch. After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group. The process could be conducted on separately trained models or the models that jointly trained with our approach. This is reasonable because the QA model could directly add one feature to consider $q$ and $q^{\prime }$ , where $q^{\prime }$ is the question generated by the QG model. The first example in Table 4 also motivates this direction. Similarly, the QA model could give each $\langle q^{\prime }, a \rangle $ a score which could be assigned to each generated question $q^{\prime }$ . In this work we do not apply the duality in the inference process. We leave it as a future plan.


```

### Previous prose notebook

```text
[Data]
- The statistics of SQUAD and MARCO datasets are given in Table 1 .
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- We use an additional embedding matrix $L_c \in \mathbb {R}^{d_c \times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.
- The values of $v_a$1 are jointly learned during training.
- The output scalar $v_a$2 is calculated by feeding $v_a$3 to a linear layer followed by $v_a$4 .
- We feed $v_a$5 to a $v_a$6 layer and use negative log-likelihood as the QA specific loss function.
- We also implemented a ranking based loss function $v_a$7 , whose basic idea is to assign the correct QA pair a higher score than a randomly select QA pair.
- In this work, we use bidirectional RNN based on GRU unit, which is consistent with our QA model as described in Section 3.
- The decoder generates a word $q_{t}$ at each time step $t$ based on the representation of $a$ and the previously predicted question words $q_{<t}=\lbrace q_1,q_2,...,q_{t-1}\rbrace $ .
- The attention mechanism assigns a probability/weight to each hidden state in the encoder at one time step, and calculates the attention state $c_t$ through weighted averaging the hidden states of the encoder: $c_{t}=\sum ^{|a|}_{i=1}\alpha _{\langle t,i\rangle }h_i$ .
- The output dimension of the $softmax$ layer is equal to the number of top frequent question words (e.g. 30K or 50K) in the training data.
- In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.
- We also describe the connections and differences between this work and existing studies.
- There are different kinds of QA tasks in natural language processing community.
- Our QA model is abbreviated as $f_{qa}(a,q;\theta _{qa})$ , which is parameterized by $\theta _{qa}$ and the output is a real-valued scalar.
- The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .
- In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.
- Our QG model is abbreviated as $P_{qg}(q|a;\theta _{qg})$ , which is parameterized by $\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .
- Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.
- Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.
- The details about the QA model will be presented in the next section.
- The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.
- The QG model will be described in the following section.
- Calculate the gradients for $\theta _{qa}$ and $\theta _{qg}$ .
- To address this, given a question $q$ , we sample a set of answer sentences $A^{\prime }$ , and derive the conditional probability $P(a|q;\theta _{qa})$ based on our QA model with the following equation.
- In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.
- In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.
- Our QA and QG models are jointly learned from random initialization.
- Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.
- The roles of the two tasks in our framework are the same.
- The top ranked answer sentence is regarded as the output.
```

### Prose target (1,021 stored tokens)

```text
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- We use an additional embedding matrix $L_c \in \mathbb {R}^{d_c \times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.
[Results]
- The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.
- The QA performance on MARCO and SQUAD datasets are given in Table 2 .
- We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.
- We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.
- Results on the WikiQA dataset is given in Table 3 .
- To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.
- The results of our QG model with or without using joint training are given in Table 5 .
- We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.
- We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.
- The first example in Table 4 also motivates this direction.
- We first report results on the MARCO and SQUAD datasets.
- As the dataset is splitted by ourselves, we do not have previously reported results for comparison.
- WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.
- Basic QA is our QA model which does not use the duality between QA and QG.
- On the SQUAD dataset, Dual QA achieves the best performance among all these methods.
- On the MARCO dataset, Dual QA performs comparably with ABCNN.
- Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.
- We can find that our basic QA model is simple yet effective.
- The Dual QA model achieves comparably to strong baseline methods.
- We would like to investigate how the joint training process improves the QA and QG models.
- To this end, we analyze the results of development set on the SQUAD dataset.
- We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.
- From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.
- Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.
- We find that our QG model not always finds the point of the reference question.
- Therefore, the source side (answer sentence) carries more information than the target side (question sentence).
- Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.
- Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.
- Pushing forward this area also requires large scale sentence level QA datasets.
- We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.
- In this work, “duality” means that the QA task and the QG task are equally important.
- There are different ways to leverage the “duality” of QA and QG to improve both tasks.
- The first group is about the training process and the second group is about the inference process.
- In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.
- Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.
- After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.
- The process could be conducted on separately trained models or the models that jointly trained with our approach.
- In this work we do not apply the duality in the inference process.
```

### Previous JSON notebook

```json
{
  "data": [
    "The statistics of SQUAD and MARCO datasets are given in Table 1 ."
  ],
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "We use an additional embedding matrix $L_c \\in \\mathbb {R}^{d_c \\times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.",
    "The values of $v_a$1 are jointly learned during training.",
    "The output scalar $v_a$2 is calculated by feeding $v_a$3 to a linear layer followed by $v_a$4 .",
    "We feed $v_a$5 to a $v_a$6 layer and use negative log-likelihood as the QA specific loss function.",
    "We also implemented a ranking based loss function $v_a$7 , whose basic idea is to assign the correct QA pair a higher score than a randomly select QA pair.",
    "In this work, we use bidirectional RNN based on GRU unit, which is consistent with our QA model as described in Section 3.",
    "The decoder generates a word $q_{t}$ at each time step $t$ based on the representation of $a$ and the previously predicted question words $q_{<t}=\\lbrace q_1,q_2,...,q_{t-1}\\rbrace $ .",
    "The attention mechanism assigns a probability/weight to each hidden state in the encoder at one time step, and calculates the attention state $c_t$ through weighted averaging the hidden states of the encoder: $c_{t}=\\sum ^{|a|}_{i=1}\\alpha _{\\langle t,i\\rangle }h_i$ .",
    "The output dimension of the $softmax$ layer is equal to the number of top frequent question words (e.g. 30K or 50K) in the training data.",
    "In this section, we first formulate the task of QA and QG, and then present the proposed algorithm for jointly training the QA and QG models.",
    "We also describe the connections and differences between this work and existing studies.",
    "There are different kinds of QA tasks in natural language processing community.",
    "Our QA model is abbreviated as $f_{qa}(a,q;\\theta _{qa})$ , which is parameterized by $\\theta _{qa}$ and the output is a real-valued scalar.",
    "The task of QG takes a sentence $a$ as input, and outputs a question $q$ which could be answered by $a$ .",
    "In this work, we regard QG as a generation problem and develop a generative model based on sequence-to-sequence learning.",
    "Our QG model is abbreviated as $P_{qg}(q|a;\\theta _{qg})$ , which is parameterized by $\\theta _{qg}$ and the output is the probability of generating a natural language question $q$ .",
    "Overall, the framework includes three components, namely a QA model, a QG model and a regularization term that reflects the duality of QA and QG.",
    "Since the goal of a QA model is to predict whether a question-answer pair is correct or not, it is necessary to use negative QA pairs whose labels are zero.",
    "The details about the QA model will be presented in the next section.",
    "The negative QA pairs are not necessary because the goal of a QG model is to generate the correct question for an answer.",
    "The QG model will be described in the following section.",
    "Calculate the gradients for $\\theta _{qa}$ and $\\theta _{qg}$ .",
    "To address this, given a question $q$ , we sample a set of answer sentences $A^{\\prime }$ , and derive the conditional probability $P(a|q;\\theta _{qa})$ based on our QA model with the following equation.",
    "In this way, we learn the models of QA and QG by minimizing the weighted combination between the original loss functions and the regularization term.",
    "In our work, the roles of QA and QG are the same, and our algorithm enables QA and QG to improve the performance of each other simultaneously.",
    "Our QA and QG models are jointly learned from random initialization.",
    "Our work could be viewed as the first work that leveraging the idea of supervised dual learning for question answering.",
    "The roles of the two tasks in our framework are the same.",
    "The top ranked answer sentence is regarded as the output."
  ]
}
```

### JSON target (990 stored tokens)

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "We use an additional embedding matrix $L_c \\in \\mathbb {R}^{d_c \\times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size."
  ],
  "results": [
    "The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.",
    "The QA performance on MARCO and SQUAD datasets are given in Table 2 .",
    "We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.",
    "We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.",
    "Results on the WikiQA dataset is given in Table 3 .",
    "To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.",
    "The results of our QG model with or without using joint training are given in Table 5 .",
    "We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.",
    "We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.",
    "The first example in Table 4 also motivates this direction.",
    "We first report results on the MARCO and SQUAD datasets.",
    "As the dataset is splitted by ourselves, we do not have previously reported results for comparison.",
    "WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.",
    "Basic QA is our QA model which does not use the duality between QA and QG.",
    "On the SQUAD dataset, Dual QA achieves the best performance among all these methods.",
    "On the MARCO dataset, Dual QA performs comparably with ABCNN.",
    "Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.",
    "We can find that our basic QA model is simple yet effective.",
    "The Dual QA model achieves comparably to strong baseline methods.",
    "We would like to investigate how the joint training process improves the QA and QG models.",
    "To this end, we analyze the results of development set on the SQUAD dataset.",
    "We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.",
    "From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.",
    "Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.",
    "We find that our QG model not always finds the point of the reference question.",
    "Therefore, the source side (answer sentence) carries more information than the target side (question sentence).",
    "Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.",
    "Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.",
    "Pushing forward this area also requires large scale sentence level QA datasets.",
    "We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.",
    "In this work, “duality” means that the QA task and the QG task are equally important.",
    "There are different ways to leverage the “duality” of QA and QG to improve both tasks.",
    "The first group is about the training process and the second group is about the inference process.",
    "In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.",
    "Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.",
    "After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.",
    "The process could be conducted on separately trained models or the models that jointly trained with our approach.",
    "In this work we do not apply the duality in the inference process."
  ]
}
```

## 5. Question Answering and Question Generation as Dual Tasks, chunk 5

QASPER paper `1706.02027`

### Source chunk

```text
[Paragraph 64; Discussion]
This work could be improved by refining every component involved in our framework. For example, we use a simple yet effective QA model, which could be improved by using more complex neural network architectures BIBREF30 , BIBREF22 or more external resources. We use a smoothed language model for both question and answer sentences, which could be replaced by designed neural language models whose parameters are jointly learned together with the parameters in QA and QG models. The QG model could be improved as well, for example, by developing more complex neural network architectures to take into account of more information about the answer sentence in the generation process.

[Paragraph 65; Discussion]
In addition, it is also very important to investigate an automatic evaluation metric to effectively measure the performance of a QG system. BLEU score only measures the literal similarity between the generated question and the ground truth. However, it does not measure whether the question really looks like a question or not. A desirable evaluation system should also have the ability to judge whether the generated question could be answered by input sentence, even if the generated question use totally different words to express the meaning.

[Paragraph 66; Related Work]
Our work relates to existing studies on question answering (QA) and question generation (QG).

[Paragraph 67; Related Work]
There are different types of QA tasks including text-level QA BIBREF31 , knowledge based QA BIBREF32 , community based QA BIBREF33 and the reading comprehension BIBREF3 , BIBREF4 . Our work belongs to text based QA where the answer is a sentence. In recent years, neural network approaches BIBREF30 , BIBREF31 , BIBREF22 show promising ability in modeling the semantic relation between sentences and achieve strong performances on QA tasks.

[Paragraph 68; Related Work]
Question generation also draws a lot of attentions in recent years. QG is very necessary in real application as it is always time consuming to create large-scale QA datasets. In literature, BIBREF34 use Minimal Recursion Semantics (MRS) to represent the meaning of a sentence, and then realize the MSR structure into a natural language question. BIBREF35 present a overgenerate-and-rank framework consisting of three stages. They first transform a sentence into a simpler declarative statement, and then transform the statement to candidate questions by executing well-defined syntactic transformations. Finally, a ranker is used to select the questions of high-quality. BIBREF36 focus on generating questions from a topic. They first get a list of texts related to the topic, and then generate questions by exploiting the named entity information and the predicate argument structures of the texts. BIBREF37 propose an ontology-crowd-relevance approach to generate questions from novel text. They encode the original text in a low-dimensional ontology, and then align the question templates obtained via crowd-sourcing to that space. A final ranker is used to select the top relevant templates. There also exists some studies on generating questions from knowledge base BIBREF38 , BIBREF39 . For example, BIBREF39 develop a neural network approach which takes a knowledge fact (including a subject, an object, and a predicate) as input, and generates the question with a recurrent neural network. Recent studies also investigate question generation for the reading comprehension task BIBREF40 , BIBREF29 . The approaches are typically based on the encoder-decoder framework, which could be conventionally learned in an end-to-end way. As the answer is a text span from the sentence/passage, it is helpful to incorporate the position of the answer span BIBREF29 . In addition, the computer vision community also pays attention to generating natural language questions about an image BIBREF41 .

[Paragraph 69; Conclusion]
We focus on jointly training the question answering (QA) model and the question generation (QG) model in this paper. We exploit the “duality” of QA and QG tasks, and introduce a training framework to leverage the probabilistic correlation between the two tasks. In our approach, the “duality” is used as a regularization term to influence the learning of QA and QG models. We implement simple yet effective QA and QG models, both of which are neural network based approaches. Experimental results show that the proposed training framework improves both QA and QG on three datasets.
```

### Previous prose notebook

```text
[Methods]
- Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.
- The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.
- The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .
- We use an additional embedding matrix $L_c \in \mathbb {R}^{d_c \times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size.
[Results]
- The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.
- The QA performance on MARCO and SQUAD datasets are given in Table 2 .
- We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.
- We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.
- Results on the WikiQA dataset is given in Table 3 .
- To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.
- The results of our QG model with or without using joint training are given in Table 5 .
- We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.
- We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.
- The first example in Table 4 also motivates this direction.
- We first report results on the MARCO and SQUAD datasets.
- As the dataset is splitted by ourselves, we do not have previously reported results for comparison.
- WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.
- Basic QA is our QA model which does not use the duality between QA and QG.
- On the SQUAD dataset, Dual QA achieves the best performance among all these methods.
- On the MARCO dataset, Dual QA performs comparably with ABCNN.
- Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.
- We can find that our basic QA model is simple yet effective.
- The Dual QA model achieves comparably to strong baseline methods.
- We would like to investigate how the joint training process improves the QA and QG models.
- To this end, we analyze the results of development set on the SQUAD dataset.
- We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.
- From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.
- Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.
- We find that our QG model not always finds the point of the reference question.
- Therefore, the source side (answer sentence) carries more information than the target side (question sentence).
- Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.
- Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.
- Pushing forward this area also requires large scale sentence level QA datasets.
- We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.
- In this work, “duality” means that the QA task and the QG task are equally important.
- There are different ways to leverage the “duality” of QA and QG to improve both tasks.
- The first group is about the training process and the second group is about the inference process.
- In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.
- Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.
- After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.
- The process could be conducted on separately trained models or the models that jointly trained with our approach.
- In this work we do not apply the duality in the inference process.
```

### Prose target (1,018 stored tokens)

```text
[Results]
- The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.
- The QA performance on MARCO and SQUAD datasets are given in Table 2 .
- We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.
- We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.
- Results on the WikiQA dataset is given in Table 3 .
- To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.
- The results of our QG model with or without using joint training are given in Table 5 .
- We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.
- We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.
- The first example in Table 4 also motivates this direction.
- We first report results on the MARCO and SQUAD datasets.
- As the dataset is splitted by ourselves, we do not have previously reported results for comparison.
- WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.
- Basic QA is our QA model which does not use the duality between QA and QG.
- On the SQUAD dataset, Dual QA achieves the best performance among all these methods.
- On the MARCO dataset, Dual QA performs comparably with ABCNN.
- Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.
- We can find that our basic QA model is simple yet effective.
- The Dual QA model achieves comparably to strong baseline methods.
- We would like to investigate how the joint training process improves the QA and QG models.
- To this end, we analyze the results of development set on the SQUAD dataset.
- We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.
- From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.
- Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.
- We find that our QG model not always finds the point of the reference question.
- Therefore, the source side (answer sentence) carries more information than the target side (question sentence).
- Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.
- Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.
- Pushing forward this area also requires large scale sentence level QA datasets.
- We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.
- In this work, “duality” means that the QA task and the QG task are equally important.
- There are different ways to leverage the “duality” of QA and QG to improve both tasks.
- The first group is about the training process and the second group is about the inference process.
- In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.
- Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.
- After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.
- The process could be conducted on separately trained models or the models that jointly trained with our approach.
- In this work we do not apply the duality in the inference process.
- We use a smoothed language model for both question and answer sentences, which could be replaced by designed neural language models whose parameters are jointly learned together with the parameters in QA and QG models.
- The QG model could be improved as well, for example, by developing more complex neural network architectures to take into account of more information about the answer sentence in the generation process.
- In addition, it is also very important to investigate an automatic evaluation metric to effectively measure the performance of a QG system.
- BLEU score only measures the literal similarity between the generated question and the ground truth.
- A desirable evaluation system should also have the ability to judge whether the generated question could be answered by input sentence, even if the generated question use totally different words to express the meaning.
```

### Previous JSON notebook

```json
{
  "methods": [
    "Accordingly, the training objective of our framework includes three parts, which is described in Algorithm 1.",
    "The QA specific objective aims to minimize the loss function $l_{qa}(f_{qa}(a,q;\\theta _{qa}), label)$ , where $label$ is 0 or 1 that indicates whether $a$ is the correct answer of $q$ or not.",
    "The third objective is the regularization term which satisfies the probabilistic duality constrains as given in Equation 3 .",
    "We use an additional embedding matrix $L_c \\in \\mathbb {R}^{d_c \\times |V_c|}$ , where $d_c$ is the dimension of word co-occurrence vector and $v_a$0 is vocabulary size."
  ],
  "results": [
    "The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.",
    "The QA performance on MARCO and SQUAD datasets are given in Table 2 .",
    "We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.",
    "We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.",
    "Results on the WikiQA dataset is given in Table 3 .",
    "To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.",
    "The results of our QG model with or without using joint training are given in Table 5 .",
    "We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.",
    "We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.",
    "The first example in Table 4 also motivates this direction.",
    "We first report results on the MARCO and SQUAD datasets.",
    "As the dataset is splitted by ourselves, we do not have previously reported results for comparison.",
    "WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.",
    "Basic QA is our QA model which does not use the duality between QA and QG.",
    "On the SQUAD dataset, Dual QA achieves the best performance among all these methods.",
    "On the MARCO dataset, Dual QA performs comparably with ABCNN.",
    "Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.",
    "We can find that our basic QA model is simple yet effective.",
    "The Dual QA model achieves comparably to strong baseline methods.",
    "We would like to investigate how the joint training process improves the QA and QG models.",
    "To this end, we analyze the results of development set on the SQUAD dataset.",
    "We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.",
    "From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.",
    "Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.",
    "We find that our QG model not always finds the point of the reference question.",
    "Therefore, the source side (answer sentence) carries more information than the target side (question sentence).",
    "Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.",
    "Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.",
    "Pushing forward this area also requires large scale sentence level QA datasets.",
    "We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.",
    "In this work, “duality” means that the QA task and the QG task are equally important.",
    "There are different ways to leverage the “duality” of QA and QG to improve both tasks.",
    "The first group is about the training process and the second group is about the inference process.",
    "In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.",
    "Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.",
    "After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.",
    "The process could be conducted on separately trained models or the models that jointly trained with our approach.",
    "In this work we do not apply the duality in the inference process."
  ]
}
```

### JSON target (983 stored tokens)

```json
{
  "results": [
    "The ranker in these two baselines are trained with with FastTree, which performs better than SVMRank and linear regression in our experiments.",
    "The QA performance on MARCO and SQUAD datasets are given in Table 2 .",
    "We can find that CDSSM performs better than the word co-occurrence based method on MARCO dataset.",
    "We can find that Dual QA still yields better accuracy than Basic QA, which shows the effectiveness of the joint training algorithm.",
    "Results on the WikiQA dataset is given in Table 3 .",
    "To give a quantitative evaluation of our training framework on the QG model, we report BLEU-4 scores on MARCO and SQUAD datasets.",
    "The results of our QG model with or without using joint training are given in Table 5 .",
    "We can find that, despite the overall BLEU-4 scores are relatively low, using our training algorithm could improve the performance of the QG model.",
    "We believe this helps QA because the QA model is trained to assign a higher score to the question which looks similar with the generated question.",
    "The first example in Table 4 also motivates this direction.",
    "We first report results on the MARCO and SQUAD datasets.",
    "As the dataset is splitted by ourselves, we do not have previously reported results for comparison.",
    "WordCnt and WgtWordCnt use unnormalized and normalized word co-occurrence.",
    "Basic QA is our QA model which does not use the duality between QA and QG.",
    "On the SQUAD dataset, Dual QA achieves the best performance among all these methods.",
    "On the MARCO dataset, Dual QA performs comparably with ABCNN.",
    "Incorporating sophisticated features might obtain improved performance on both datasets, however, this is not the focus of this work and we leave it to future work.",
    "We can find that our basic QA model is simple yet effective.",
    "The Dual QA model achieves comparably to strong baseline methods.",
    "We would like to investigate how the joint training process improves the QA and QG models.",
    "To this end, we analyze the results of development set on the SQUAD dataset.",
    "We randomly sample several cases that the Basic QA model gets the wrong answers while the Dual QA model obtains the correct results.",
    "From these examples, we can find that the questions generated by Dual QG tend to have more word overlap with the correct question, despite sometimes the point of the question is not correct.",
    "Despite the proposed training framework obtains some improvements on QA and QG, we believe the work could be further improved from several directions.",
    "We find that our QG model not always finds the point of the reference question.",
    "Therefore, the source side (answer sentence) carries more information than the target side (question sentence).",
    "Accordingly, the model may pay attention to the point which is different from the annotator's direction, and generates totally different questions.",
    "Therefore, despite MARCO and SQUAD are of large scale, they are not the desirable datasets for investigating the duality of our QA and QG tasks.",
    "Pushing forward this area also requires large scale sentence level QA datasets.",
    "We would like to discuss our understanding about the duality of QA and QG, and also present our observations based on the experiments.",
    "In this work, “duality” means that the QA task and the QG task are equally important.",
    "There are different ways to leverage the “duality” of QA and QG to improve both tasks.",
    "The first group is about the training process and the second group is about the inference process.",
    "In particular, dual learning first pretrains the models for two tasks separately, and then iteratively fine-tunes the models.",
    "Our approach uses the duality as a regularization item to guide the learning of QA and QG models simultaneously from scratch.",
    "After the QA and QG models are trained, we could also use the duality to improve the inference process, which falls into the second group.",
    "The process could be conducted on separately trained models or the models that jointly trained with our approach.",
    "In this work we do not apply the duality in the inference process.",
    "We use a smoothed language model for both question and answer sentences, which could be replaced by designed neural language models whose parameters are jointly learned together with the parameters in QA and QG models.",
    "The QG model could be improved as well, for example, by developing more complex neural network architectures to take into account of more information about the answer sentence in the generation process.",
    "In addition, it is also very important to investigate an automatic evaluation metric to effectively measure the performance of a QG system.",
    "BLEU score only measures the literal similarity between the generated question and the ground truth.",
    "A desirable evaluation system should also have the ability to judge whether the generated question could be answered by input sentence, even if the generated question use totally different words to express the meaning."
  ]
}
```

## 6. A framework for streamlined statistical prediction using topic models, chunk 1

QASPER paper `1904.06941`

### Source chunk

```text
Title: A framework for streamlined statistical prediction using topic models

Abstract: In the Humanities and Social Sciences, there is increasing interest in approaches to information extraction, prediction, intelligent linkage, and dimension reduction applicable to large text corpora. With approaches in these fields being grounded in traditional statistical techniques, the need arises for frameworks whereby advanced NLP techniques such as topic modelling may be incorporated within classical methodologies. This paper provides a classical, supervised, statistical learning framework for prediction from text, using topic models as a data reduction method and the topics themselves as predictors, alongside typical statistical tools for predictive modelling. We apply this framework in a Social Sciences context (applied animal behaviour) as well as a Humanities context (narrative analysis) as examples of this framework. The results show that topic regression models perform comparably to their much less efficient equivalents that use individual words as predictors.

[Paragraph 0; Introduction]
For the past 20 years, topic models have been used as a means of dimension reduction on text data, in order to ascertain underlying themes, or `topics', from documents. These probabilistic models have frequently been applied to machine learning problems, such as web spam filtering BIBREF0 , database sorting BIBREF1 and trend detection BIBREF2 .

[Paragraph 1; Introduction]
This paper develops a methodology for incorporating topic models into traditional statistical regression frameworks, such as those used in the Social Sciences and Humanities, to make predictions. Statistical regression is a supervised method, however it should be noted the majority of topic models are themselves unsupervised.

[Paragraph 2; Introduction]
When using text data for prediction, we are often confronted with the problem of condensing the data into a manageable form, which still retains the necessary information contained in the text. Methods such as using individual words as predictors, or $n$ -grams, while conceptually quite simple, have a tendency to be extremely computationally expensive (with tens of thousands of predictors in a model). Except on extremely large corpora, this inevitably leads to overfitting. As such, methods that allow text to be summarised by a handful of (semantically meaningful) predictors, like topic models, gives a means to use large amounts of text data more effectively within a supervised predictive context.

[Paragraph 3; Introduction]
This paper outlines a statistical framework for predictive topic modelling in a regression context. First, we discuss the implementation of a relatively simple (and widely used) topic model, latent Dirichlet allocation (LDA) BIBREF3 , as a preprocessing step in a regression model. We then compare this model to an equivalent topic model that incorporates supervised learning, supervised LDA (sLDA) BIBREF4 .

[Paragraph 4; Introduction]
Using topic models in a predictive framework necessitates estimating topic proportions for new documents, however retraining the LDA model to find these is computationally expensive. Hence we derive an efficient likelihood-based method for estimating topic proportions for previously unseen documents, without the need to retrain.

[Paragraph 5; Introduction]
Given these two models hold the `bag of words' assumption (i.e., they assume independence between words in a document), we also investigate the effect of introducing language structure to the model through the hidden Markov topic model (HMTM) BIBREF5 . The implementation of these three topic models as a dimension reduction step for a regression model provides a framework for the implementation of further topic models, dependent on the needs of the corpus and response in question.

[Paragraph 6; Definitions]
The following definitions are used when considering topic models.

[Paragraph 7; Definitions]
Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.

[Paragraph 8; Definitions]
Topic ( $\phi $ ): a probability distribution over the vocabulary. That is, for word $i$ in the vocabulary, a probability $p_{i} \in [0,1]$ is assigned of that word appearing, given the topic, with $\sum _{i = 1}^{v} p_{i} = 1$ . In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .

[Paragraph 9; Definitions]
Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary. Depending on the topic model, the order of these words within the document may or may not matter.

[Paragraph 10; Definitions]
Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied. That is, $\mathbf {D} = \left\lbrace \mathbf {w}_{1},...,\mathbf {w}_{m}\right\rbrace $ , each with length $n_{j}$ , $j = 1,2,...,m$ .

[Paragraph 11; Definitions]
Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ . A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .

[Paragraph 12; LDA regression model]
Latent Dirichlet allocation (LDA) BIBREF3 , due to its simplicity and effectiveness, continues to be the basis for many topic models today. When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.

[Paragraph 13; LDA regression model]
LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions. One reason for its simplicity is that it makes the `bag of words' assumption. LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.

[Paragraph 14; LDA regression model]
 $l = 1,2,...,k$ generate the $k$ topics $\phi _{l} \sim \textrm {Dir}(\beta )$ $j = 1,2,...,m$ let $n_{j} \sim \textrm {Poisson}(\xi )$ , the length of document $j$ choose the topic proportions $\theta _{j} \sim \textrm {Dir}(\alpha )$ $i = 1,2,...,n_{j}$ choose the topic assignment $z_{ji} \sim \textrm {Multi}(\theta _{j})$ choose a word $w_{ji} \sim \textrm {Multi}(\phi _{z_{ji}})$ create the document $k$0 LDA generative process.

[Paragraph 15; LDA regression model]
Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.

[Paragraph 16; LDA regression model]
When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ . That is, we wish to find $
P\left(\theta ,\phi  | \mathbf {D}, \alpha , \beta \right) = \frac{P\left(\theta ,\phi , \mathbf {D} | \alpha , \beta \right)}{P\left( \mathbf {D} | \alpha , \beta \right)}.
$ 

[Paragraph 17; LDA regression model]
The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute. For the purposes of this paper, we use collapsed Gibbs sampling as outlined in BIBREF6 , as an approximate method for finding the LDA model given the corpus.

[Paragraph 18; Regression model and number of topics]
Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model. More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.

[Paragraph 19; Regression model and number of topics]
When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model. While this number is assumed to be fixed in advance, there are various measures for determining the number that best `fits' the corpus, such as perplexity BIBREF3 and the log likelihood measure outlined in BIBREF6 .

[Paragraph 20; Regression model and number of topics]
However, given we are inferring this topic model with a specific purpose in mind, it would be prudent to include this information into the decision making process. For that reason, we choose the `best' number of topics $k$ to be the number that reduces the cross validation prediction error (CVPE) BIBREF7 of the corresponding LDA regression model, found from $K$ -fold cross validation of the model on the corpus. The CVPE is here defined to be $
\textrm {CVPE}_{K} = \sum \limits _{i = 1}^{K} \frac{m_{i}}{m} \textrm {MSE}_{i},
$ 


```

### Previous prose notebook

```text

```

### Prose target (997 stored tokens)

```text
[Overview]
- For the past 20 years, topic models have been used as a means of dimension reduction on text data, in order to ascertain underlying themes, or `topics', from documents.
- In the Humanities and Social Sciences, there is increasing interest in approaches to information extraction, prediction, intelligent linkage, and dimension reduction applicable to large text corpora.
- With approaches in these fields being grounded in traditional statistical techniques, the need arises for frameworks whereby advanced NLP techniques such as topic modelling may be incorporated within classical methodologies.
- We apply this framework in a Social Sciences context (applied animal behaviour) as well as a Humanities context (narrative analysis) as examples of this framework.
- The results show that topic regression models perform comparably to their much less efficient equivalents that use individual words as predictors.
- Statistical regression is a supervised method, however it should be noted the majority of topic models are themselves unsupervised.
- When using text data for prediction, we are often confronted with the problem of condensing the data into a manageable form, which still retains the necessary information contained in the text.
- Methods such as using individual words as predictors, or $n$ -grams, while conceptually quite simple, have a tendency to be extremely computationally expensive (with tens of thousands of predictors in a model).
- Except on extremely large corpora, this inevitably leads to overfitting.
- As such, methods that allow text to be summarised by a handful of (semantically meaningful) predictors, like topic models, gives a means to use large amounts of text data more effectively within a supervised predictive context.
- Using topic models in a predictive framework necessitates estimating topic proportions for new documents, however retraining the LDA model to find these is computationally expensive.
- Hence we derive an efficient likelihood-based method for estimating topic proportions for previously unseen documents, without the need to retrain.
- The implementation of these three topic models as a dimension reduction step for a regression model provides a framework for the implementation of further topic models, dependent on the needs of the corpus and response in question.
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
```

### Previous JSON notebook

```json
{}
```

### JSON target (989 stored tokens)

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model."
  ],
  "overview": [
    "For the past 20 years, topic models have been used as a means of dimension reduction on text data, in order to ascertain underlying themes, or `topics', from documents.",
    "In the Humanities and Social Sciences, there is increasing interest in approaches to information extraction, prediction, intelligent linkage, and dimension reduction applicable to large text corpora.",
    "With approaches in these fields being grounded in traditional statistical techniques, the need arises for frameworks whereby advanced NLP techniques such as topic modelling may be incorporated within classical methodologies.",
    "We apply this framework in a Social Sciences context (applied animal behaviour) as well as a Humanities context (narrative analysis) as examples of this framework.",
    "The results show that topic regression models perform comparably to their much less efficient equivalents that use individual words as predictors.",
    "Statistical regression is a supervised method, however it should be noted the majority of topic models are themselves unsupervised.",
    "When using text data for prediction, we are often confronted with the problem of condensing the data into a manageable form, which still retains the necessary information contained in the text.",
    "Methods such as using individual words as predictors, or $n$ -grams, while conceptually quite simple, have a tendency to be extremely computationally expensive (with tens of thousands of predictors in a model).",
    "Except on extremely large corpora, this inevitably leads to overfitting.",
    "As such, methods that allow text to be summarised by a handful of (semantically meaningful) predictors, like topic models, gives a means to use large amounts of text data more effectively within a supervised predictive context.",
    "Using topic models in a predictive framework necessitates estimating topic proportions for new documents, however retraining the LDA model to find these is computationally expensive.",
    "Hence we derive an efficient likelihood-based method for estimating topic proportions for previously unseen documents, without the need to retrain.",
    "The implementation of these three topic models as a dimension reduction step for a regression model provides a framework for the implementation of further topic models, dependent on the needs of the corpus and response in question."
  ]
}
```

## 7. A framework for streamlined statistical prediction using topic models, chunk 2

QASPER paper `1904.06941`

### Source chunk

```text
[Paragraph 21; Regression model and number of topics]
where $K$ is the number of folds, $m_{i}$ is the number of documents in the $i$ th fold, and $m$ the total number of documents in the corpus. The mean square error for the $i$ th fold, denoted by $\textrm {MSE}_{i}$ , is defined as $
\textrm {MSE}_{i} = \sum \limits _{j \in C_{i}} \frac{1}{m_{i}} \left( y_{j} - \hat{y}_{j} \right)^{2},
$ 

[Paragraph 22; Regression model and number of topics]
where $\hat{y}_{j}$ is the model estimate of response $y_{j}$ for all documents in the set $C_{i}$ , the $i$ th fold. It follows that the better a model performs, the smaller the MSE and thus the CVPE.

[Paragraph 23; Regression model and number of topics]
While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.

[Paragraph 24; Introducing new documents]
When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus. Because our regression model requires us to know $\theta _{j}$ , the topic proportion, for any new document $j$ , we have two options. Either the topic model can be retrained with the new document added to the corpus, and the regression model retrained with the new topics on the old documents, or the topic proportions can be found based on the existing topic model.

[Paragraph 25; Introducing new documents]
For both efficiency's sake (i.e., to avoid retraining the model for every prediction), and for the sake of true prediction, the second option is preferable. Particularly in cross validation, it is necessary to have a completely distinct traning and test set of data. In retraining a topic model with new documents, we do not have a clear distinction between the two sets.

[Paragraph 26; Introducing new documents]
 BIBREF3 outline a procedure for estimating the topic proportions of a held-out document, however this procedure follows a posterior approach that requires variationally inferring the posterior parameters, which are then used to approximate the expected number of words belonging to each topic, as an estimate for $\theta _{j}$ .

[Paragraph 27; Introducing new documents]
We propose here a likelihood-based approach to estimation of topic proportions of new documents, by treating the problem as a case of maximum likelihood estimation. That is, we want to find $\hat{\theta }_{j}$ , the estimate of $\theta _{j}$ that maximises the likelihood of document $j$ occurring, given our existing topic model. Therefore, we aim to maximise $
L(\theta _{j}) &=& f(\mathbf {w}_{j} | \theta _{j}) \\
&=& f(w_{j1},...,w_{jn_{j}} | \theta _{j}),
$ 

[Paragraph 28; Introducing new documents]
where $w_{j1},...,w_{jn_{j}}$ are the words in document $j$ . As LDA is a `bag of words' model, we are able to express this as $
L(\theta _{j}) = \prod \limits _{i = 1}^{n_{j}} f(w_{ji} | \theta _{j}).
$ 

[Paragraph 29; Introducing new documents]
The law of total probability gives $
L(\theta _{j}) = \prod \limits _{i = 1}^{n_{j}} \sum \limits _{l = 1}^{k} f(w_{ji} | z_{ji} = l, \theta _{j}) f(z_{ji} = l | \theta _{j}),
$ 

[Paragraph 30; Introducing new documents]
where $z_{ji}$ is the topic assignment for the $i$ th word in document $j$ . However, as the choice of word $w_{ji}$ is independent of the topic proportions $\theta _{j}$ given its topic assignment $z_{ji}$ , we can write $
L(\theta _{j}) = \prod \limits _{i = 1}^{n_{j}} \sum \limits _{l = 1}^{k} f(w_{ji} | z_{ji} = l) f(z_{ji} = l | \theta _{j}).
$ 

[Paragraph 31; Introducing new documents]
The likelihood is now expressed as the products of the topic proportions and the topics themselves. $
L(\theta _{j}) &=& \prod \limits _{i = 1}^{n_{j}} \sum \limits _{l = 1}^{k} \phi _{l,w_{ji}} \theta _{jl}.
$ 

[Paragraph 32; Introducing new documents]
If we express the document as a set of word counts $\mathbf {N} = \lbrace N_{1},...,N_{v}\rbrace $ , where $N_{i}$ is the number of times the $i$ th word of the vocabulary appears in document $j$ , then we can write the log likelihood of $\theta _{j}$ as $
l(\theta _{j}) = \mathbf {N} \cdot \log \left(\theta _{j} \phi  \right).
$ 

[Paragraph 33; Introducing new documents]
In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.

[Paragraph 34; Introducing new documents]
To demonstrate the effectiveness of this method for estimation, we generate documents for which we know the topics and topic proportions. Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words. Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.

[Paragraph 35; Introducing new documents]
Given our newly generated documents, and known topics $\phi $ , we are able to test the validity of the MLE process outlined above by finding the estimates $\hat{\theta }_{j}$ for each document $j$ and comparing them to known topic proportions $\theta _{j}$ . Figure 1 shows the results of the MLE method for finding topic proportion estimates for documents with certain true values of $\theta _{j}$ . From these figures, there is a tight clustering around the true value $\theta _{j}$ , and thus it is reasonable to assume that the MLE process for estimating the topic proportions of a new document given previously existing topics is sound. This process also holds for greater numbers of topics, as evidenced in Figure 2 , which estimates topic proportions for a three-topic document.

[Paragraph 36; Introducing new documents]
Like with the LDA regression model, we require a method for estimating the topic proportion $\theta _{j}$ of any new documents from which we are predicting a response, that does not involve retraining the entire model. To do so, we rely on techniques used for HMMs; specifically, we use a modified Baum-Welch algorithm.

[Paragraph 37; Introducing new documents]
The Baum-Welch algorithm is used as an approximate method to find an HMM $\Omega = \lbrace  \Theta , \phi , \pi  \rbrace $ , given some observed sequence (in this case, a document). However, the key difference here is that our emission probabilities (or topics) $\phi $ are common across all documents in our corpus, and thus when introducing any new documents for prediction we assume that we already know them. Given the Baum-Welch algorithm calculates forward and backward probabilities based on an assumed model, and updates estimates iteratively, we may simply take our assumed $\phi $ found from the initial HMTM as the truth and refrain from updating the emission probabilities.

[Paragraph 38; Introducing new documents]
We are generally dealing with very small probabilities in topic modelling - $\phi $ generally has tens of thousands of columns (the length of the vocabulary) over which probabilities must sum to one. While in theory this does not change how we would approach parameter estimation, computationally these probabilities are frequently recognised as zero. To make the process more numerically stable, we implement the adapted Baum-Welch algorithm demonstrated and justified in BIBREF11 .

[Paragraph 39; Introducing new documents]
While we are ultimately interested in finding topic proportions $\theta _{j}$ for prediction, the Baum-Welch algorithm finds the transition matrix $\Theta _{j}$ for some document. We are able to deal with this in the same way as finding the original HMTM regression model, by taking $\theta _{j}$ to be the equilibrium probabilities of $\Theta _{j}$ .


```

### Previous prose notebook

```text
[Overview]
- For the past 20 years, topic models have been used as a means of dimension reduction on text data, in order to ascertain underlying themes, or `topics', from documents.
- In the Humanities and Social Sciences, there is increasing interest in approaches to information extraction, prediction, intelligent linkage, and dimension reduction applicable to large text corpora.
- With approaches in these fields being grounded in traditional statistical techniques, the need arises for frameworks whereby advanced NLP techniques such as topic modelling may be incorporated within classical methodologies.
- We apply this framework in a Social Sciences context (applied animal behaviour) as well as a Humanities context (narrative analysis) as examples of this framework.
- The results show that topic regression models perform comparably to their much less efficient equivalents that use individual words as predictors.
- Statistical regression is a supervised method, however it should be noted the majority of topic models are themselves unsupervised.
- When using text data for prediction, we are often confronted with the problem of condensing the data into a manageable form, which still retains the necessary information contained in the text.
- Methods such as using individual words as predictors, or $n$ -grams, while conceptually quite simple, have a tendency to be extremely computationally expensive (with tens of thousands of predictors in a model).
- Except on extremely large corpora, this inevitably leads to overfitting.
- As such, methods that allow text to be summarised by a handful of (semantically meaningful) predictors, like topic models, gives a means to use large amounts of text data more effectively within a supervised predictive context.
- Using topic models in a predictive framework necessitates estimating topic proportions for new documents, however retraining the LDA model to find these is computationally expensive.
- Hence we derive an efficient likelihood-based method for estimating topic proportions for previously unseen documents, without the need to retrain.
- The implementation of these three topic models as a dimension reduction step for a regression model provides a framework for the implementation of further topic models, dependent on the needs of the corpus and response in question.
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
```

### Prose target (1,023 stored tokens)

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
- While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.
- When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.
- Because our regression model requires us to know $\theta _{j}$ , the topic proportion, for any new document $j$ , we have two options.
- Either the topic model can be retrained with the new document added to the corpus, and the regression model retrained with the new topics on the old documents, or the topic proportions can be found based on the existing topic model.
- For both efficiency's sake (i.e., to avoid retraining the model for every prediction), and for the sake of true prediction, the second option is preferable.
- Particularly in cross validation, it is necessary to have a completely distinct traning and test set of data.
- In retraining a topic model with new documents, we do not have a clear distinction between the two sets.
- We propose here a likelihood-based approach to estimation of topic proportions of new documents, by treating the problem as a case of maximum likelihood estimation.
- To demonstrate the effectiveness of this method for estimation, we generate documents for which we know the topics and topic proportions.
- From these figures, there is a tight clustering around the true value $\theta _{j}$ , and thus it is reasonable to assume that the MLE process for estimating the topic proportions of a new document given previously existing topics is sound.
```

### Previous JSON notebook

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model."
  ],
  "overview": [
    "For the past 20 years, topic models have been used as a means of dimension reduction on text data, in order to ascertain underlying themes, or `topics', from documents.",
    "In the Humanities and Social Sciences, there is increasing interest in approaches to information extraction, prediction, intelligent linkage, and dimension reduction applicable to large text corpora.",
    "With approaches in these fields being grounded in traditional statistical techniques, the need arises for frameworks whereby advanced NLP techniques such as topic modelling may be incorporated within classical methodologies.",
    "We apply this framework in a Social Sciences context (applied animal behaviour) as well as a Humanities context (narrative analysis) as examples of this framework.",
    "The results show that topic regression models perform comparably to their much less efficient equivalents that use individual words as predictors.",
    "Statistical regression is a supervised method, however it should be noted the majority of topic models are themselves unsupervised.",
    "When using text data for prediction, we are often confronted with the problem of condensing the data into a manageable form, which still retains the necessary information contained in the text.",
    "Methods such as using individual words as predictors, or $n$ -grams, while conceptually quite simple, have a tendency to be extremely computationally expensive (with tens of thousands of predictors in a model).",
    "Except on extremely large corpora, this inevitably leads to overfitting.",
    "As such, methods that allow text to be summarised by a handful of (semantically meaningful) predictors, like topic models, gives a means to use large amounts of text data more effectively within a supervised predictive context.",
    "Using topic models in a predictive framework necessitates estimating topic proportions for new documents, however retraining the LDA model to find these is computationally expensive.",
    "Hence we derive an efficient likelihood-based method for estimating topic proportions for previously unseen documents, without the need to retrain.",
    "The implementation of these three topic models as a dimension reduction step for a regression model provides a framework for the implementation of further topic models, dependent on the needs of the corpus and response in question."
  ]
}
```

### JSON target (1,016 stored tokens)

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.",
    "While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.",
    "When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.",
    "Because our regression model requires us to know $\\theta _{j}$ , the topic proportion, for any new document $j$ , we have two options.",
    "Either the topic model can be retrained with the new document added to the corpus, and the regression model retrained with the new topics on the old documents, or the topic proportions can be found based on the existing topic model.",
    "For both efficiency's sake (i.e., to avoid retraining the model for every prediction), and for the sake of true prediction, the second option is preferable.",
    "Particularly in cross validation, it is necessary to have a completely distinct traning and test set of data.",
    "In retraining a topic model with new documents, we do not have a clear distinction between the two sets.",
    "We propose here a likelihood-based approach to estimation of topic proportions of new documents, by treating the problem as a case of maximum likelihood estimation.",
    "To demonstrate the effectiveness of this method for estimation, we generate documents for which we know the topics and topic proportions.",
    "From these figures, there is a tight clustering around the true value $\\theta _{j}$ , and thus it is reasonable to assume that the MLE process for estimating the topic proportions of a new document given previously existing topics is sound."
  ]
}
```

## 8. A framework for streamlined statistical prediction using topic models, chunk 3

QASPER paper `1904.06941`

### Source chunk

```text
[Paragraph 40; sLDA regression model]
LDA is an unsupervised process, which does not take into account the response variable we are predicting when inferring topics. Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question. Notably, supervised LDA (sLDA) BIBREF4 builds on the LDA model by assuming that some response $y_{j}$ is generated alongside each document $j = 1,2,...,m$ in the corpus, based on the topics prevalent in the document. When inferring the sLDA model, we are therefore inclined to find topics that best suit the response and therefore the prediction problem at hand.

[Paragraph 41; sLDA regression model]
Unlike LDA, we treat the topics $\phi $ as unknown constants rather than random variables. That is, we are interested in maximising $
P\left( \theta , \mathbf {z} | \mathbf {D}, \mathbf {y}, \phi , \alpha , \eta , \sigma ^{2} \right),
$ 

[Paragraph 42; sLDA regression model]
where $\eta $ and $\sigma ^{2}$ are parameters of the normally distributed response variable, $y_{j} \sim N(\eta ^{T} \bar{z}_{j}, \sigma ^{2})$ , where $\bar{z}_{j} = (1/n_{j}) \sum _{i = 1}^{n_{j}} z_{ji}$ .

[Paragraph 43; sLDA regression model]
As with LDA, this probability is computationally intractable, and thus we require an approximation method for model inference. For the purposes of this paper, we use a variational expectation-maximisation (EM) algorithm, as outlined in BIBREF4 .

[Paragraph 44; sLDA regression model]
When it comes to choosing the model with the most appropriate number of topics for the regression problem at hand, we use the same method as outlined for the LDA regression model in Section "Regression model and number of topics" .

[Paragraph 45; sLDA regression model]
The method behind sLDA is specifically developed for prediction. As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ . For a generalised linear model (as we use in this paper), this is approximated by $
E\left[ Y_{j} | \mathbf {w}_{j}, \alpha , \phi ,\eta , \sigma ^{2} \right] \approx E_{q} \left[\mu \left(\eta ^{T} \bar{\mathbf {z}}_{j} \right)\right],
$ 

[Paragraph 46; sLDA regression model]
where $\mu \left(\eta ^{T} \bar{\mathbf {z}}_{j} \right) = E\left[Y_{j} | \zeta = \eta ^{T} \bar{\mathbf {z}}_{j} \right]$ and $\zeta $ is the natural parameter of the distribution from which the response is taken. Again, further detail on this method is found in BIBREF4 .

[Paragraph 47; HMTM regression model]
Topic modelling is designed as a method of dimension reduction, and as such we often deal with large corpora that cannot otherwise be analysed computationally. Given the complexity of human language, we therefore have to choose what information about our corpus is used to develop the topic model. The previous two models, LDA and sLDA, have relied on the `bag of words' assumption in order to maintain computational efficiency. While for some corpora, the loss of all information relating to language and document structure may not have a particularly large effect on the predictive capability of the topic model, this may not hold for all prediction problems.

[Paragraph 48; HMTM regression model]
One simple way of introducing structure into the model is through a hidden Markov model (HMM) structure BIBREF8 , BIBREF9 ; in fact, there already exist multiple topic models which do so. We look here at the hidden Markov topic model (HMTM) BIBREF5 , which assumes that the topic assignment of a word in a document is dependent on the topic assignment of the word before it. That is, the topic assignments function as the latent states of the HMM, with words in the document being the observations. The HMTM assumes the generative process outlined in Algorithm "HMTM regression model" for documents in a corpus. [h] $l = 1,2,...,k$ generate topics $\phi _{l} \sim \textrm {Dir}(\beta )$ $j = 1,2,...m$ generate starting probabilities $\pi _{j} \sim \textrm {Dir}(\alpha )$ $l = 1,2,...,k$ generate the $l$ th row of the transition matrix, $\Theta _{j}$ , $\Theta _{jl} \sim \textrm {Dir}(\gamma _{l})$ choose the topic assignment for the first word $z_{j1} \sim \textrm {Multi}(\pi _{j})$ select a word from the vocabulary $w_{j1} \sim \textrm {Multi}(\phi _{z_{j1}})$ $\phi _{l} \sim \textrm {Dir}(\beta )$0 choose the topic assignment $\phi _{l} \sim \textrm {Dir}(\beta )$1 based on transition matrix $\phi _{l} \sim \textrm {Dir}(\beta )$2 select a word from the vocabulary $\phi _{l} \sim \textrm {Dir}(\beta )$3 create the document $\phi _{l} \sim \textrm {Dir}(\beta )$4 HMTM generative process.

[Paragraph 49; HMTM regression model]
Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.

[Paragraph 50; HMTM regression model]
When it comes to prediction, we are able to use the transition matrices for each document $\Theta _{j}$ as predictors, but to keep consistency with the previous models we take the equilibrium distributions of the matrices as the topic proportions $\theta _{j}$ . That is, we find $\theta _{j}$ such that $
\theta _{j} \Theta _{j} = \theta _{j}, \quad \textrm {and} \quad \theta _{j} \mathbf {e} = 1.
$ 

[Paragraph 51; HMTM regression model]
This also fits with the concept of topic models as a form of dimension reduction, allowing $k-1$ variables, as opposed to $k(k-1)$ when using the transition matrix $\Theta _{j}$ . As models are often fit using hundreds of topics BIBREF10 , BIBREF6 , this makes models faster to compute. We choose the number of topics $k$ here with the same method outlined in Section "Regression model and number of topics" .

[Paragraph 52; Testing the topic regression models]
To demonstrate the use of topic models in a regression framework, we apply them to a problem involving online advertisements. Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert. Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished. We train a model to predict `relinquished status' from the text of an advertisement, using a topic regression model. A cat is considered to be relinquished if it is being given up by its owner after a period of time, as opposed to cats that are sold, either by breeders or former owners.

[Paragraph 53; Testing the topic regression models]
In order to improve efficiency and model quality, we first clean our text data. Details on the cleaning steps can be found in Appendix "Text cleaning" .

[Paragraph 54; Word count model]
Before investigating regression models that use topic proportions as predictors, it is worth developing a `gold standard' model, i.e., a model whose predictive capability we aim to match with our topic regression models. Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.

[Paragraph 55; Word count model]
In a much larger corpus, this kind of prediction would be cumbersome to compute - hence our reliance on topic models and other dimension reduction techniques.

[Paragraph 56; Word count model]
Because we are predicting a categorical, binary variable, we use logistic regression. Rather than using all words in the corpus (as this would drastically overfit the model), we use a step-up algorithm based on the Akaike information criterion (AIC) BIBREF12 to choose the most significant words for the model, without overfitting.


```

### Previous prose notebook

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
- While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.
- When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.
- Because our regression model requires us to know $\theta _{j}$ , the topic proportion, for any new document $j$ , we have two options.
- Either the topic model can be retrained with the new document added to the corpus, and the regression model retrained with the new topics on the old documents, or the topic proportions can be found based on the existing topic model.
- For both efficiency's sake (i.e., to avoid retraining the model for every prediction), and for the sake of true prediction, the second option is preferable.
- Particularly in cross validation, it is necessary to have a completely distinct traning and test set of data.
- In retraining a topic model with new documents, we do not have a clear distinction between the two sets.
- We propose here a likelihood-based approach to estimation of topic proportions of new documents, by treating the problem as a case of maximum likelihood estimation.
- To demonstrate the effectiveness of this method for estimation, we generate documents for which we know the topics and topic proportions.
- From these figures, there is a tight clustering around the true value $\theta _{j}$ , and thus it is reasonable to assume that the MLE process for estimating the topic proportions of a new document given previously existing topics is sound.
```

### Prose target (1,024 stored tokens)

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.
- As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ .
- Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.
- Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.
- Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.
- Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
- While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.
- When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.
- The method behind sLDA is specifically developed for prediction.
```

### Previous JSON notebook

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.",
    "While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.",
    "When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.",
    "Because our regression model requires us to know $\\theta _{j}$ , the topic proportion, for any new document $j$ , we have two options.",
    "Either the topic model can be retrained with the new document added to the corpus, and the regression model retrained with the new topics on the old documents, or the topic proportions can be found based on the existing topic model.",
    "For both efficiency's sake (i.e., to avoid retraining the model for every prediction), and for the sake of true prediction, the second option is preferable.",
    "Particularly in cross validation, it is necessary to have a completely distinct traning and test set of data.",
    "In retraining a topic model with new documents, we do not have a clear distinction between the two sets.",
    "We propose here a likelihood-based approach to estimation of topic proportions of new documents, by treating the problem as a case of maximum likelihood estimation.",
    "To demonstrate the effectiveness of this method for estimation, we generate documents for which we know the topics and topic proportions.",
    "From these figures, there is a tight clustering around the true value $\\theta _{j}$ , and thus it is reasonable to assume that the MLE process for estimating the topic proportions of a new document given previously existing topics is sound."
  ]
}
```

### JSON target (1,022 stored tokens)

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.",
    "As such, we are able to compute the expected response $y_{j}$ from the document $\\mathbf {w}_{j}$ and the model $\\lbrace  \\alpha , \\phi , \\eta , \\sigma ^{2}\\rbrace $ .",
    "Here, $\\alpha $ , $\\beta $ and $\\gamma  = \\left\\lbrace  \\gamma _{1},...,\\gamma _{k} \\right\\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.",
    "Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.",
    "Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.",
    "Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.",
    "While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.",
    "When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.",
    "The method behind sLDA is specifically developed for prediction."
  ]
}
```

## 9. A framework for streamlined statistical prediction using topic models, chunk 4

QASPER paper `1904.06941`

### Source chunk

```text
[Paragraph 57; Word count model]
Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus). The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.

[Paragraph 58; Word count model]
To assess the predictive capability of this and other models, we require some method by which we can compare the models. For that purpose, we use receiver operating characteristic (ROC) curves as a visual representation of predictive effectiveness. ROC curves compare the true positive rate (TPR) and false positive rate (FPR) of a model's predictions at different threshold levels. The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.

[Paragraph 59; Word count model]
We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus). We then fit the model to the training set, and use it to predict the response of the documents in the test set. We repeat this process 100 times. The threshold-averaged ROC curve BIBREF13 is found from these predictions, and shown in Figure 3 . Table 1 shows the AUC for each model considered.

[Paragraph 60; Word count model]
As with the Gumtree dataset, we first construct a word count model against which we can measure the performance of our topic regression models. Once again, this can be done because we are working with a small corpus; otherwise, we would generally consider this approach to be computationally too heavy.

[Paragraph 61; Word count model]
As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model. We again use a step-up process with AIC as the measure to determine which words in our vocabulary to use as predictors in our model. As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process. After applying this process, the model with three predictors, minister, night and around, is chosen.

[Paragraph 62; Word count model]
We are no longer able to easily apply ROC curves as a measure of performance to this problem, as we are dealing with a non-binary response. We instead use a Brier score BIBREF14 , a measure for comparing the predictive performance of models with categorical responses. The Brier score is $
\textrm {BS} = \frac{1}{m} \sum \limits _{j=1}^{m} \sum \limits _{i=1}^{s} \left( \hat{y}_{ji} - o_{ji} \right)^{2},
$ 

[Paragraph 63; Word count model]
where $\hat{y}_{ji}$ is the probability of document $j$ belonging to storyline $i$ , and $o_{ji} = 1$ if document $j$ belongs to storyline $i$ , and 0 otherwise, for document $j = 1,2,...,m$ and storyline $i = 1,2,...,s$ . Each term in the sum goes to zero the closer the model gets to perfect prediction, and as such our aim is to minimise the Brier score in choosing a model.

[Paragraph 64; Word count model]
For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above. Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split). We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes. However, due to the short length of some scenes, and the fact that unique words must be thrown out, we restrict the testing to 57 of the 79 scenes: the remaining scenes do not generate a numerically stable approximation for $\theta _{j}$ for the HMTM regression model.

[Paragraph 65; Word count model]
The Brier score calculated using this method for the step-up word count model is $0.8255$ .

[Paragraph 66; Topic regression models]
Using the method outlined in Section "Regression model and number of topics" , we choose the LDA regression model with 26 topics as the `best' for this problem. Inspection of the top words included in these 26 topics shows individual topics associated with different breeds (e.g., `persian', `manx') as well as urgency of selling (e.g., `urgent', `asap'), suggesting that the model is not overfit to the data. We generate a threshold-averaged ROC curve using the same cross validation method as earlier, yielding an area under the curve (AUC) of $0.8913$ . The curve can be seen in Figure 3 . While not as high as the AUC for the word count model, the LDA regression model is significantly more efficient, taking only $3\%$ of the time to calculate.

[Paragraph 67; Topic regression models]
We can compare this result to that of an sLDA regression model. The model chosen for this problem has two topics, giving a threshold-averaged ROC curve under cross validation with an AUC of $0.8588$ . It is surprising that the LDA regression model should outperform sLDA, as sLDA incorporates the response variable when finding the most appropriate topics. However, this can be attributed to the number of topics in the model: the sLDA regression model with 26 topics outperforms the LDA model, with an AUC of $0.9030$ .

[Paragraph 68; Topic regression models]
The word count model still outperforms the sLDA model, however once again the topic regression model is significantly more efficient, taking only $0.6\%$ of the time to calculate. Further details on the models and their calculation can be found in Appendix "Topic model inference" .

[Paragraph 69; Topic regression models]
For the LDA regression model for this problem, we determine the `best' number of topics $k$ to be 16. As with the word count model, we use the Brier score to evaluate the performance of this model compared to others in the chapter. We again use the leave-one-out cross validation approach to predict the probabilities of a scene belonging to each storyline.

[Paragraph 70; Topic regression models]
The Brier score found for the LDA regression model is $1.6351$ . While this is higher and therefore worse than the Brier score for the word count model above, this is not unexpected and we are more interested in seeing how the LDA model fares against other topic models.

[Paragraph 71; Topic regression models]
We compare these results to the HMTM regression model, as outlined in Section "HMTM regression model" . We choose the model with 12 topics, according to the CVPE. The Brier score calculated from 57 scenes for the HMTM regression model is $1.5749$ . While still not up to the standard of the word count model at $0.8255$ , this appears to be a slight improvement on the LDA model, meaning that dropping the `bag of words' assumption may in fact improve the predictive performance of the model. However, it should be kept in mind that the LDA model is better at handling short documents. It would be worth applying these models to corpora with longer documents in future, to see how they compare. Further details on the computation of these models can be found in Appendix "Topic model inference" .

[Paragraph 72; Topic regression models]
One of the motivating ideas behind having topic dependencies between consecutive words, as in the HMTM model, is that some documents will have a predisposition to stay in the same topic for a long sequence, such as a sentence or a paragraph. This argument particularly applies to narrative-driven corpora such as the Love Actually corpus. To that end, we may adapt the HMTM described above so that the model favours long sequences of the same topic, by adjusting the Dirichlet priors of the transition probabilities, $\gamma  = \lbrace  \gamma _{1},...,\gamma _{k} \rbrace $ , to favour on-diagonal elements. By specifying these priors to be $
\gamma _{ls} = {\left\lbrace \begin{array}{ll}
0.99 + 0.01/k \quad \text{if} \quad l = s\\
0.01/k \quad \text{elsewhere},
\end{array}\right.}
$ 


```

### Previous prose notebook

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.
- As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ .
- Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.
- Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.
- Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.
- Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.
- The following definitions are used when considering topic models.
- Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.
- Topic ( $\phi $ ): a probability distribution over the vocabulary.
- Document ( $\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.
- Depending on the topic model, the order of these words within the document may or may not matter.
- Corpus ( $\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.
- Topic proportion ( $\theta _{j}$ ): a distribution of topics over the document $j$ .
- When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.
- LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.
- One reason for its simplicity is that it makes the `bag of words' assumption.
- LDA assumes the process outlined in Algorithm "Regression model and number of topics" when generating documents.
- Here, $\alpha $ (length $k$ ) and $\beta $ (length $v$ ) are hyperparameters of the distributions of the $\theta _{j}$ and $\phi _{l}$ respectively.
- The denominator, $P\left( \mathbf {D} | \alpha , \beta \right)$ , the probability of the corpus, is understandably generally intractable to compute.
- Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.
- More specifically, we use the topic proportions $\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.
- When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.
- While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.
- When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.
- The method behind sLDA is specifically developed for prediction.
```

### Prose target (1,023 stored tokens)

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.
- As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ .
- Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.
- Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.
- Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.
- Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.
- Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).
- The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.
- The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.
- We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).
- As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.
- As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.
- For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.
- Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).
- We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.
- The Brier score calculated using this method for the step-up word count model is $0.8255$ .
- Using the method outlined in Section "Regression model and number of topics" , we choose the LDA regression model with 26 topics as the `best' for this problem.
- Inspection of the top words included in these 26 topics shows individual topics associated with different breeds (e.g., `persian', `manx') as well as urgency of selling (e.g., `urgent', `asap'), suggesting that the model is not overfit to the data.
- The curve can be seen in Figure 3 .
- The Brier score found for the LDA regression model is $1.6351$ .
```

### Previous JSON notebook

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.",
    "As such, we are able to compute the expected response $y_{j}$ from the document $\\mathbf {w}_{j}$ and the model $\\lbrace  \\alpha , \\phi , \\eta , \\sigma ^{2}\\rbrace $ .",
    "Here, $\\alpha $ , $\\beta $ and $\\gamma  = \\left\\lbrace  \\gamma _{1},...,\\gamma _{k} \\right\\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.",
    "Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.",
    "Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.",
    "Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.",
    "The following definitions are used when considering topic models.",
    "Vocabulary ( $V$ ): a set of $v$ unique elements (generally words) from which our text is composed.",
    "Topic ( $\\phi $ ): a probability distribution over the vocabulary.",
    "Document ( $\\mathbf {w}$ ): a collection of $n_{j}$ units (or words) from the vocabulary.",
    "Depending on the topic model, the order of these words within the document may or may not matter.",
    "Corpus ( $\\mathbf {D}$ ): a collection of $m$ documents over which the topic model is applied.",
    "Topic proportion ( $\\theta _{j}$ ): a distribution of topics over the document $j$ .",
    "When considering topic regression, we take LDA as our `baseline' model; i.e., we measure all subsequent models against the performance of the LDA regression model.",
    "LDA is an unsupervised process that assumes both topics and topic proportions are drawn from Dirichlet distributions.",
    "One reason for its simplicity is that it makes the `bag of words' assumption.",
    "LDA assumes the process outlined in Algorithm \"Regression model and number of topics\" when generating documents.",
    "Here, $\\alpha $ (length $k$ ) and $\\beta $ (length $v$ ) are hyperparameters of the distributions of the $\\theta _{j}$ and $\\phi _{l}$ respectively.",
    "The denominator, $P\\left( \\mathbf {D} | \\alpha , \\beta \\right)$ , the probability of the corpus, is understandably generally intractable to compute.",
    "Given an LDA model on a corpus with some corresponding response variable, we use the topic proportions generated as predictors in a regression model.",
    "More specifically, we use the topic proportions $\\theta $ as the predictors, as the amount of a document belonging to each topic may be indicative of its response.",
    "When applying LDA as a preprocessing step to a regression model, we must also bear in mind the number of topics $k$ we choose for the LDA model.",
    "While we choose the best number of topics based on the information in the regression model, it should be noted that LDA is still unsupervised, and that the topics have not been generated with the response in mind.",
    "When it comes to prediction, we generally have a corpus for which we find our regression model, and use this model to predict the response of new documents that are not in the original corpus.",
    "The method behind sLDA is specifically developed for prediction."
  ]
}
```

### JSON target (1,020 stored tokens)

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.",
    "As such, we are able to compute the expected response $y_{j}$ from the document $\\mathbf {w}_{j}$ and the model $\\lbrace  \\alpha , \\phi , \\eta , \\sigma ^{2}\\rbrace $ .",
    "Here, $\\alpha $ , $\\beta $ and $\\gamma  = \\left\\lbrace  \\gamma _{1},...,\\gamma _{k} \\right\\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.",
    "Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.",
    "Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.",
    "Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.",
    "Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).",
    "The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.",
    "The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.",
    "We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).",
    "As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.",
    "As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.",
    "For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.",
    "Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).",
    "We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.",
    "The Brier score calculated using this method for the step-up word count model is $0.8255$ .",
    "Using the method outlined in Section \"Regression model and number of topics\" , we choose the LDA regression model with 26 topics as the `best' for this problem.",
    "Inspection of the top words included in these 26 topics shows individual topics associated with different breeds (e.g., `persian', `manx') as well as urgency of selling (e.g., `urgent', `asap'), suggesting that the model is not overfit to the data.",
    "The curve can be seen in Figure 3 .",
    "The Brier score found for the LDA regression model is $1.6351$ ."
  ]
}
```

## 10. A framework for streamlined statistical prediction using topic models, chunk 5

QASPER paper `1904.06941`

### Source chunk

```text
[Paragraph 73; Topic regression models]
for $l = 1,2,...,k$ , we choose the persistent HMTM regression model with three topics. This results in a Brier score of $0.9124$ , which is a massive improvement on the original HMTM regression model and makes it very competitive with the word count model. Table 2 summarises these results.

[Paragraph 74; Incorporating language structure]
When evaluating the usefulness of incorporating document structure into a topic model for regression, we require a corpus and problem that we would expect would be heavily influenced by this structure. To understand the predictive capability of the HMTM regression model over that of the more simplistic LDA, we therefore consider predicting the storylines of the 2003 film Love Actually, known for its interwoven yet still quite distinct storylines. We therefore ask if we are able to predict to which storyline a scene belongs, based on the dialogue in that scene.

[Paragraph 75; Incorporating language structure]
The film consists of 79 scenes, each pertaining to one of 10 storylines. The scenes were hand-classified by storyline, and their dialogue forms the documents of our corpus. We once again clean our data; more detail can be found in Appendix "Text cleaning" .

[Paragraph 76; Discussion and further research]
This paper outlines and implements a streamlined, statistical framework for prediction using topic models as a data processing step in a regression model. In doing so, we investigate how various topic model features affect how well the topic regression model makes predictions.

[Paragraph 77; Discussion and further research]
While this methodology has been applied to three specific topic models, the use of any particular topic model depends heavily on the kind of corpus and problem at hand. For that reason, it may be worth applying this methodology to incorporate different topic models in future, depending on the needs of the problem at hand.

[Paragraph 78; Discussion and further research]
In particular, we investigate here the influence of both supervised methods, and the incorporation of document structure. A logical next step would be to propose a model that incorporates these two qualities, in order to see if this improves predictive capability on corpora with necessary language structure.

[Paragraph 79; Text cleaning]
The following steps were taken to clean the Gumtree corpus:

[Paragraph 80; Text cleaning]
removal of punctuation and numbers,

[Paragraph 81; Text cleaning]
conversion to lower case,

[Paragraph 82; Text cleaning]
removal of stop words (i.e., common words such as the and for that contribute little lexically), and

[Paragraph 83; Text cleaning]
removal of grammatical information from words (i.e., stemming).

[Paragraph 84; Text cleaning]
When stemming words in this paper, we use the stemming algorithm developed by Porter for the Snowball stemmer project BIBREF15 . Similarly, when removing stop words, we use the (English language) list compiled, again, in the Snowball stemmer project.

[Paragraph 85; Text cleaning]
In cleaning the Love Actually corpus, we perform the first three steps outlined here. However, unlike with the Gumtree dataset, we do not stem words, as grammatical information is more pertinent when incorporating language structure.

[Paragraph 86; Topic model inference]
For each topic model, we choose the best number of topics from models generated with between two and 40 topics.

[Paragraph 87; Topic model inference]
For the LDA models found in this paper, we use the LDA function from the R package topicmodels, with the following parameters:

[Paragraph 88; Topic model inference]
 $\tt {burnin} = 1000$ ,

[Paragraph 89; Topic model inference]
 $\tt {iterations} = 1000$ , and

[Paragraph 90; Topic model inference]
 $\tt {keep} = 50$ .

[Paragraph 91; Topic model inference]
The sLDA model in this paper was found using the $\tt {slda.em}$ function from the R package lda, with the following parameters:

[Paragraph 92; Topic model inference]
 $\tt {alpha} = 1.0$ ,

[Paragraph 93; Topic model inference]
 $\tt {eta} = 0.1$ ,

[Paragraph 94; Topic model inference]
 $\tt {variance} = 0.25$ ,

[Paragraph 95; Topic model inference]
 $\tt {num.e.iterations} = 10$ , and

[Paragraph 96; Topic model inference]
 $\tt {num.m.iterations} = 4$ .

[Paragraph 97; Topic model inference]
We use the Python code from BIBREF5 for the generation of our HMTM.
```

### Previous prose notebook

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.
- As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ .
- Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.
- Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.
- Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.
- Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.
- Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).
- The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.
- The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.
- We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).
- As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.
- As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.
- For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.
- Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).
- We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.
- The Brier score calculated using this method for the step-up word count model is $0.8255$ .
- Using the method outlined in Section "Regression model and number of topics" , we choose the LDA regression model with 26 topics as the `best' for this problem.
- Inspection of the top words included in these 26 topics shows individual topics associated with different breeds (e.g., `persian', `manx') as well as urgency of selling (e.g., `urgent', `asap'), suggesting that the model is not overfit to the data.
- The curve can be seen in Figure 3 .
- The Brier score found for the LDA regression model is $1.6351$ .
```

### Prose target (1,019 stored tokens)

```text
[Methods]
- In general, there are a fixed number $k$ of topics, $\phi  = \left\lbrace \phi _{1},...,\phi _{k}\right\rbrace $ .
- A corpus will then have an $m \times k$ matrix $\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .
- When topic modelling, we are generally interested in inferring topic proportions $\theta  = \left\lbrace \theta _{1},...,\theta _{m}\right\rbrace $ and topics $\phi $ themselves, given the corpus $\mathbf {D}$ .
- In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.
- Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.
- Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.
- Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.
- As such, we are able to compute the expected response $y_{j}$ from the document $\mathbf {w}_{j}$ and the model $\lbrace  \alpha , \phi , \eta , \sigma ^{2}\rbrace $ .
- Here, $\alpha $ , $\beta $ and $\gamma  = \left\lbrace  \gamma _{1},...,\gamma _{k} \right\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.
- Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.
- Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.
- Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.
- Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).
- The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.
- The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.
- We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).
- As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.
- As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.
- For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.
- Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).
- We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.
- The curve can be seen in Figure 3 .
[Results]
- In doing so, we investigate how various topic model features affect how well the topic regression model makes predictions.
- While this methodology has been applied to three specific topic models, the use of any particular topic model depends heavily on the kind of corpus and problem at hand.
- For that reason, it may be worth applying this methodology to incorporate different topic models in future, depending on the needs of the problem at hand.
- In particular, we investigate here the influence of both supervised methods, and the incorporation of document structure.
- A logical next step would be to propose a model that incorporates these two qualities, in order to see if this improves predictive capability on corpora with necessary language structure.
```

### Previous JSON notebook

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.",
    "As such, we are able to compute the expected response $y_{j}$ from the document $\\mathbf {w}_{j}$ and the model $\\lbrace  \\alpha , \\phi , \\eta , \\sigma ^{2}\\rbrace $ .",
    "Here, $\\alpha $ , $\\beta $ and $\\gamma  = \\left\\lbrace  \\gamma _{1},...,\\gamma _{k} \\right\\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.",
    "Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.",
    "Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.",
    "Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.",
    "Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).",
    "The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.",
    "The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.",
    "We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).",
    "As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.",
    "As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.",
    "For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.",
    "Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).",
    "We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.",
    "The Brier score calculated using this method for the step-up word count model is $0.8255$ .",
    "Using the method outlined in Section \"Regression model and number of topics\" , we choose the LDA regression model with 26 topics as the `best' for this problem.",
    "Inspection of the top words included in these 26 topics shows individual topics associated with different breeds (e.g., `persian', `manx') as well as urgency of selling (e.g., `urgent', `asap'), suggesting that the model is not overfit to the data.",
    "The curve can be seen in Figure 3 .",
    "The Brier score found for the LDA regression model is $1.6351$ ."
  ]
}
```

### JSON target (1,012 stored tokens)

```json
{
  "methods": [
    "In general, there are a fixed number $k$ of topics, $\\phi  = \\left\\lbrace \\phi _{1},...,\\phi _{k}\\right\\rbrace $ .",
    "A corpus will then have an $m \\times k$ matrix $\\theta $ , where each row $j = 1,2,...,m$ corresponds to the distribution of topics over document $j$ .",
    "When topic modelling, we are generally interested in inferring topic proportions $\\theta  = \\left\\lbrace \\theta _{1},...,\\theta _{m}\\right\\rbrace $ and topics $\\phi $ themselves, given the corpus $\\mathbf {D}$ .",
    "In order to deal with words that appear in a new document, and not the original corpus, we assign a probability of 0 to any such word of appearing in any of the $k$ topics; this is equivalent to removing those words from the document.",
    "Suppose there exists a corpus comprising of two topics, with a vocabulary of 500 words.",
    "Given an assumed LDA model, we generate 500 documents with lengths between 5,000 and 10,000 words.",
    "Several supervised methods have been developed to incorporate this knowledge, generally for the purpose of finding `better' topics for the corpus in question.",
    "As such, we are able to compute the expected response $y_{j}$ from the document $\\mathbf {w}_{j}$ and the model $\\lbrace  \\alpha , \\phi , \\eta , \\sigma ^{2}\\rbrace $ .",
    "Here, $\\alpha $ , $\\beta $ and $\\gamma  = \\left\\lbrace  \\gamma _{1},...,\\gamma _{k} \\right\\rbrace $ are Dirichlet priors of the starting probabilities, topics and transition probabilities respectively.",
    "Specifically, we have a corpus containing 4,151 advertisements taken from the trading website, Gumtree, pertaining to the sale of cats in Australia, and hand-labelled by an expert.",
    "Of these advertisements, 2,187 correspond to relinquished cats and 1,964 to non-relinquished.",
    "Because the problem here involves a relatively small corpus (advertisements with a median word count of 35), we are able to compare our topic regression models to a model that uses individual words as its predictors.",
    "Instead of applying the step-up process to the entire vocabulary (of exactly 13,000 words), we apply it to the 214 most common words (i.e., words that appear in at least 2.5% of the documents in the corpus).",
    "The chosen model uses 97 predictors, with coefficients appearing consistent with what you would expect from the problem: for example, the word kitten is indicative of non-relinquished advertisements, while cat is the opposite, which is expected as younger cats are less likely to be relinquished.",
    "The area under the curve (AUC) (between 0 and 1) is a numerical measure, where the higher the AUC is, the better the model performs.",
    "We cross-validate our model by first randomly splitting the corpus into a training set (95% of the corpus) and test set (5% of the corpus).",
    "As we have a categorical, non-binary response variable (storyline) with 10 levels, we use a multinomial logistic regression model.",
    "As our vocabulary consists of only 1,607 unique words, we consider all of them in our step-up process.",
    "For each document in the corpus, we find the probabilities of each outcome by using the remaining 78 documents (or training dataset) as the corpus in a multinomial logistic regression model with the same three predictors as found above.",
    "Due to the fact that the training dataset here is smaller than the Gumtree dataset, we perform leave-one-out cross validation on each document in the corpus (rather than using a 95/5 split).",
    "We then predict the outcome based on the words found in the left-out document (or test dataset), and repeat for all 79 scenes.",
    "The curve can be seen in Figure 3 ."
  ],
  "results": [
    "In doing so, we investigate how various topic model features affect how well the topic regression model makes predictions.",
    "While this methodology has been applied to three specific topic models, the use of any particular topic model depends heavily on the kind of corpus and problem at hand.",
    "For that reason, it may be worth applying this methodology to incorporate different topic models in future, depending on the needs of the problem at hand.",
    "In particular, we investigate here the influence of both supervised methods, and the incorporation of document structure.",
    "A logical next step would be to propose a model that incorporates these two qualities, in order to see if this improves predictive capability on corpora with necessary language structure."
  ]
}
```

## 11. Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN, chunk 1

QASPER paper `1910.06748`

### Source chunk

```text
Title: Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN

Abstract: Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums. The task has been tackled by either designing a feature set for a traditional classifier (e.g. Naive Bayes) or applying a deep neural network classifier (e.g. Bi-directional Gated Recurrent Unit, Encoder-Decoder). These methods are usually trained and tested on a huge amount of private data, then used and evaluated as off-the-shelf packages by other researchers using their own datasets, and consequently the various results published are not directly comparable. In this paper, we first create a new massive labelled dataset based on one year of Twitter data. We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks. Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism. Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.

[Paragraph 0; Introduction]
Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in. While this task was called "solved" by some authors over a decade ago, it has seen a resurgence in recent years thanks to the rise in popularity of social media BIBREF0, BIBREF1, and the corresponding daily creation of millions of new messages in dozens of different languages including rare ones that are not often included in language identification systems. Moreover, these messages are typically very short (Twitter messages were until recently limited to 140 characters) and very noisy (including an abundance of spelling mistakes, non-word tokens like URLs, emoticons, or hashtags, as well as foreign-language words in messages of another language), whereas LID was solved using long and clean documents. Indeed, several studies have shown that LID systems trained to a high accuracy on traditional documents suffer significant drops in accuracy when applied to short social-media texts BIBREF2, BIBREF3.

[Paragraph 1; Introduction]
Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community. Several attempts have been made to construct LID datasets from that resource. However, a major challenge is to assign each tweet in the dataset to the correct language among the more than 70 languages used on the platform. The three commonly-used approaches are to rely on human labeling BIBREF4, BIBREF5, machine detection BIBREF5, BIBREF6, or user geolocation BIBREF3, BIBREF7, BIBREF8. Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale. Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms. And user geolocation is based on the assumption that users in a geographic region use the language of that region; an assumption that is not always correct, which is why this technique is usually paired with one of the other two. Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets. Our hope is that our new Twitter dataset will become a benchmarking standard in the LID literature.

[Paragraph 2; Introduction]
Traditional LID models BIBREF2, BIBREF3, BIBREF9 proposed different ideas to design a set of useful features. This set of features is then passed to traditional machine learning algorithms such as Naive Bayes (NB). The resulting systems are capable of labeling thousands of inputs per second with moderate accuracy. Meanwhile, neural network models BIBREF10, BIBREF6 approach the problem by designing a deep and complex architecture like gated recurrent unit (GRU) or encoder-decoder net. These models use the message text itself as input using a sequence of character embeddings, and automatically learn its hidden structure via a deep neural network. Consequently, they obtain better results in the task but with an efficiency trade-off. To alleviate these drawbacks, our second contribution in this paper is to propose a shallow but efficient neural LID algorithm. We followed previous neural LID BIBREF10, BIBREF6 in using character embeddings as inputs. However, instead of using a deep neural net, we propose to use a shallow ngram-regional convolution neural network (CNN) with an attention mechanism to learn input representation. We experimentally prove that the ngram-regional CNN is the best choice to tackle the bottleneck problem in neural LID. We also illustrate the behaviour of the attention structure in focusing on the most important features in the text for the task. Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.

[Paragraph 3; Introduction]
The rest of this paper is structured as follows. After a background review in the next section, we will present our Twitter dataset in Section SECREF3. Our novel LID algorithm will be the topic of Section SECREF4. We will then present and analyze some experiments we conducted with our algorithm in Section SECREF5, along with benchmarking tests of popular and literature LID systems, before drawing some concluding remarks in Section SECREF6. Our Twitter dataset and our LID algorithm's source code are publicly available.

[Paragraph 4; Related Work]
In this section, we will consider recent advances on the specific challenge of language identification in short text messages. Readers interested in a general overview of the area of LID, including older work and other challenges in the area, are encouraged to read the thorough survey of BIBREF0.

[Paragraph 5; Related Work ::: Probabilistic LID]
One of the first, if not the first, systems for LID specialized for short text messages is the graph-based method of BIBREF5. Their graph is composed of vertices, or character n-grams (n = 3) observed in messages in all languages, and of edges, or connections between successive n-grams weighted by the observed frequency of that connection in each language. Identifying the language of a new message is then done by identifying the most probable path in the graph that generates that message. Their method achieves an accuracy of 0.975 on their own Twitter corpus.

[Paragraph 6; Related Work ::: Probabilistic LID]
Carter, Weerkamp, and Tsagkias proposed an approach for LID that exploits the very nature of social media text BIBREF3. Their approach computes the prior probability of the message being in a given language independently of the content of the message itself, in five different ways: by identifying the language of external content linked to by the message, the language of previous messages by the same user, the language used by other users explicitly mentioned in the message, the language of previous messages in the on-going conversation, and the language of other messages that share the same hashtags. They achieve a top accuracy of 0.972 when combining these five priors with a linear interpolation.

[Paragraph 7; Related Work ::: Probabilistic LID]
One of the most popular language identification packages is the langid.py library proposed in BIBREF2, thanks to the fact it is an open-source, ready-to-use library written in the Python programming language. It is a multinomial Naïve Bayes classifier trained on character n-grams (1 $\le $ n $\le $ 4) from 97 different languages. The training data comes from longer document sources, both formal ones (government publications, software documentation, and newswire) and informal ones (online encyclopedia articles and websites). While their system is not specialized for short messages, the authors claim their algorithm can generalize across domains off-the-shelf, and they conducted experiments using the Twitter datasets of BIBREF5 and BIBREF3 that achieved accuracies of 0.941 and 0.886 respectively, which is weaker than the specialized short-message LID systems of BIBREF5 and BIBREF3.

[Paragraph 8; Related Work ::: Probabilistic LID]
Starting from the basic observation of Zipf's Law, that each language has a small number of words that occur very frequently in most documents, the authors of BIBREF9 created a dictionary-based algorithm they called Quelingua. This algorithm includes ranked dictionaries of the 1,000 most popular words of each language it is trained to recognize. Given a new message, recognized words are given a weight based on their rank in each language, and the identified language is the one with the highest sum of word weights. Quelingua achieves an F1-score of 0.733 on the TweetLID competition corpus BIBREF11, a narrow improvement over a trigram Naïve Bayes classifier which achieves an F1-Score of 0.727 on the same corpus, but below the best results achieved in the competition.


```

### Previous prose notebook

```text

```

### Prose target (633 stored tokens)

```text
[Overview]
- Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.
- Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.
- Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.
- Consequently, they obtain better results in the task but with an efficiency trade-off.
- Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.
- Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.
- The task has been tackled by either designing a feature set for a traditional classifier (e.g.
- Naive Bayes) or applying a deep neural network classifier (e.g.
- In this paper, we first create a new massive labelled dataset based on one year of Twitter data.
- We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.
- Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.
- Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.
- Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.
- Several attempts have been made to construct LID datasets from that resource.
- Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.
- And user geolocation is based on the assumption that users in a geographic region use the language of that region; an assumption that is not always correct, which is why this technique is usually paired with one of the other two.
- Our hope is that our new Twitter dataset will become a benchmarking standard in the LID literature.
- The resulting systems are capable of labeling thousands of inputs per second with moderate accuracy.
- To alleviate these drawbacks, our second contribution in this paper is to propose a shallow but efficient neural LID algorithm.
- We experimentally prove that the ngram-regional CNN is the best choice to tackle the bottleneck problem in neural LID.
- We also illustrate the behaviour of the attention structure in focusing on the most important features in the text for the task.
- The rest of this paper is structured as follows.
- Our Twitter dataset and our LID algorithm's source code are publicly available.
```

### Previous JSON notebook

```json
{}
```

### JSON target (614 stored tokens)

```json
{
  "overview": [
    "Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.",
    "Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.",
    "Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.",
    "Consequently, they obtain better results in the task but with an efficiency trade-off.",
    "Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.",
    "Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.",
    "The task has been tackled by either designing a feature set for a traditional classifier (e.g.",
    "Naive Bayes) or applying a deep neural network classifier (e.g.",
    "In this paper, we first create a new massive labelled dataset based on one year of Twitter data.",
    "We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.",
    "Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.",
    "Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.",
    "Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.",
    "Several attempts have been made to construct LID datasets from that resource.",
    "Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.",
    "And user geolocation is based on the assumption that users in a geographic region use the language of that region; an assumption that is not always correct, which is why this technique is usually paired with one of the other two.",
    "Our hope is that our new Twitter dataset will become a benchmarking standard in the LID literature.",
    "The resulting systems are capable of labeling thousands of inputs per second with moderate accuracy.",
    "To alleviate these drawbacks, our second contribution in this paper is to propose a shallow but efficient neural LID algorithm.",
    "We experimentally prove that the ngram-regional CNN is the best choice to tackle the bottleneck problem in neural LID.",
    "We also illustrate the behaviour of the attention structure in focusing on the most important features in the text for the task.",
    "The rest of this paper is structured as follows.",
    "Our Twitter dataset and our LID algorithm's source code are publicly available."
  ]
}
```

## 12. Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN, chunk 2

QASPER paper `1910.06748`

### Source chunk

```text
[Paragraph 9; Related Work ::: Neural Network LID]
Neural network models have been applied on many NLP problems in recent years with great success, achieving excellent performance on challenges ranging from text classification BIBREF12 to sequence labeling BIBREF13. In LID, the authors of BIBREF1 built a hierarchical system of two neural networks. The first level is a Convolutional Neural Network (CNN) that converts white-space-delimited words into a word vector. The second level is a Long-Short-Term Memory (LSTM) network (a type of recurrent neural network (RNN)) that takes in sequences of word vectors outputted by the first level and maps them to language labels. They trained and tested their network on Twitter's official Twitter70 dataset, and achieved an F-score of 0.912, compared to langid.py's performance of 0.879 on the same dataset. They also trained and tested their system using the TweetLID corpus and achieved an F1-score of 0.762, above the system of BIBREF9 presented earlier, and above the top system of the TweetLID competition, the SVM LID system of BIBREF14 which achieved an F1-score of 0.752.

[Paragraph 10; Related Work ::: Neural Network LID]
The authors of BIBREF10 also used a RNN system, but preferred the Gated Recurrent Unit (GRU) architecture to the LSTM, indicating it performed slightly better in their experiments. Their system breaks the text into non-overlapping 200-character segments, and feeds character n-grams (n = 8) into the GRU network to classify each letter into a probable language. The segment's language is simply the most probable language over all letters, and the text's language is the most probable language over all segments. The authors tested their system on short messages, but not on tweets; they built their own corpus of short messages by dividing their data into 200-character segments. On that corpus, they achieve an accuracy of 0.955, while langid.py achieves 0.912.

[Paragraph 11; Related Work ::: Neural Network LID]
The authors of BIBREF6 also created a character-level LID network using a GRU architecture, in the form of a three-layer encoder-decoder RNN. They trained and tested their system using their own Twitter dataset, and achieved an F1-score of 0.982, while langid.py achieved 0.960 on the same dataset.

[Paragraph 12; Related Work ::: Neural Network LID]
To summarize, we present the key results of the papers reviewed in this section in Table TABREF1, along with the results langid.py obtained on the same datasets as benchmark.

[Paragraph 13; Our Twitter LID Datasets ::: Source Data and Language Labeling]
Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive. This has two important benefits: this site makes its content freely available for research purposes, unlike Twitter which comes with restrictions (especially on distribution), and the tweets are backed-up permanently, as opposed to Twitter where tweets may be deleted at any time and become unavailable for future research or replication of past studies. The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes. Five of these attributes are of particular importance to us. They are $\it {tweet.id}$, $\it {tweet.user.id}$, $\it {tweet.text}$, $\it {tweet.lang}$, and $\it {tweet.user.lang}$, corresponding respectively to the unique tweet ID number, the unique user ID number, the text content of the tweet in UTF-8 characters, the tweet's language as determined by Twitter's automated LID software, and the user's self-declared language.

[Paragraph 14; Our Twitter LID Datasets ::: Source Data and Language Labeling]
We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label. This operation cuts out roughly half the tweets, and leaves us with a corpus of about 900 million tweets in 54 different languages. Table TABREF6 shows the distribution of languages in that corpus. Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets. This is consistent with other studies and statistics of language use on Twitter, going as far back as 2013. It does however make it very difficult to use this corpus to train a LID system for other languages, especially for one of the dozens of seldom-used languages. This was our motivation for creating a balanced Twitter dataset.

[Paragraph 15; Our Twitter LID Datasets ::: Our Balanced Datasets]
When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages. Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages. To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes. Moreover, since we plan for our datasets to become standard benchmarking tools, we have subdivided the tweets of each language in each dataset into training, validation, and testing sets.

[Paragraph 16; Our Twitter LID Datasets ::: Our Balanced Datasets]
Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets. There is thus a total of 364,000 tweets in this dataset. Referring to Table TABREF6, this dataset includes every language that represents 0.002% or more of the Twitter corpus. To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.

[Paragraph 17; Our Twitter LID Datasets ::: Our Balanced Datasets]
Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language. In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.

[Paragraph 18; Our Twitter LID Datasets ::: Our Balanced Datasets]
Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus. This gives us a dataset where each language has 700,000 tweets in its training set, 300,000 tweets in its validation set, and 300,000 tweets in its testing set, for a total 18,200,000 tweets. Referring to Table TABREF6, this dataset includes every language that represents 0.1% or more of the Twitter corpus.

[Paragraph 19; Proposed Model]
Since many languages have unclear word boundaries, character n-grams, rather than words, have become widely used as input in LID systems BIBREF2, BIBREF10, BIBREF5, BIBREF6. With this in mind, the LID problem can be defined as such: given a tweet $\mathit {tw}$ consisting of $n$ ordered characters ($\mathit {tw}=[ch_1, ch_2, ..., ch_n]$) selected within the vocabulary set $\mathit {char}$ of $V$ unique characters ($\mathit {char}=\lbrace ch_1,ch_2, ..., ch_V\rbrace $) and a set $\mathit {l}$ of $L$ languages ($\mathit {l}=\lbrace l_1,l_2, ..., l_L\rbrace $) , the aim is to predict the language $\mathit {\hat{l}}$ present in $tw$ using a classifier:

[Paragraph 20; Proposed Model]
where $Score(l_i|tw)$ is a scoring function quantifying how likely language $l_i$ was used given the observed message $tw$.

[Paragraph 21; Proposed Model]
Most statistical LID systems follow the model of BIBREF2. They start off by using what is called a one-hot encoding technique, which represents each character $ch_i$ as a one-hot vector $\mathbf {x}_i^{oh} \in \mathbb {Z}_2^V$ according to the index of this character in $\mathit {char}$. This transforms $tw$ into a matrix $\mathbf {X}^{oh}$:


```

### Previous prose notebook

```text
[Overview]
- Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.
- Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.
- Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.
- Consequently, they obtain better results in the task but with an efficiency trade-off.
- Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.
- Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.
- The task has been tackled by either designing a feature set for a traditional classifier (e.g.
- Naive Bayes) or applying a deep neural network classifier (e.g.
- In this paper, we first create a new massive labelled dataset based on one year of Twitter data.
- We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.
- Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.
- Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.
- Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.
- Several attempts have been made to construct LID datasets from that resource.
- Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.
- And user geolocation is based on the assumption that users in a geographic region use the language of that region; an assumption that is not always correct, which is why this technique is usually paired with one of the other two.
- Our hope is that our new Twitter dataset will become a benchmarking standard in the LID literature.
- The resulting systems are capable of labeling thousands of inputs per second with moderate accuracy.
- To alleviate these drawbacks, our second contribution in this paper is to propose a shallow but efficient neural LID algorithm.
- We experimentally prove that the ngram-regional CNN is the best choice to tackle the bottleneck problem in neural LID.
- We also illustrate the behaviour of the attention structure in focusing on the most important features in the text for the task.
- The rest of this paper is structured as follows.
- Our Twitter dataset and our LID algorithm's source code are publicly available.
```

### Prose target (1,024 stored tokens)

```text
[Overview]
- Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.
- Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.
- Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.
- Consequently, they obtain better results in the task but with an efficiency trade-off.
- Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.
- Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.
- The task has been tackled by either designing a feature set for a traditional classifier (e.g.
- Naive Bayes) or applying a deep neural network classifier (e.g.
- In this paper, we first create a new massive labelled dataset based on one year of Twitter data.
- We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.
- Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.
- Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.
- Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.
- Several attempts have been made to construct LID datasets from that resource.
- Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.
[Data]
- The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.
- Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.
- Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.
- There is thus a total of 364,000 tweets in this dataset.
- To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.
- Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.
- In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.
- Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.
- Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.
- Five of these attributes are of particular importance to us.
- We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.
- When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.
- Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.
- To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes.
```

### Previous JSON notebook

```json
{
  "overview": [
    "Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.",
    "Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.",
    "Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.",
    "Consequently, they obtain better results in the task but with an efficiency trade-off.",
    "Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.",
    "Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.",
    "The task has been tackled by either designing a feature set for a traditional classifier (e.g.",
    "Naive Bayes) or applying a deep neural network classifier (e.g.",
    "In this paper, we first create a new massive labelled dataset based on one year of Twitter data.",
    "We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.",
    "Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.",
    "Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.",
    "Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.",
    "Several attempts have been made to construct LID datasets from that resource.",
    "Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.",
    "And user geolocation is based on the assumption that users in a geographic region use the language of that region; an assumption that is not always correct, which is why this technique is usually paired with one of the other two.",
    "Our hope is that our new Twitter dataset will become a benchmarking standard in the LID literature.",
    "The resulting systems are capable of labeling thousands of inputs per second with moderate accuracy.",
    "To alleviate these drawbacks, our second contribution in this paper is to propose a shallow but efficient neural LID algorithm.",
    "We experimentally prove that the ngram-regional CNN is the best choice to tackle the bottleneck problem in neural LID.",
    "We also illustrate the behaviour of the attention structure in focusing on the most important features in the text for the task.",
    "The rest of this paper is structured as follows.",
    "Our Twitter dataset and our LID algorithm's source code are publicly available."
  ]
}
```

### JSON target (999 stored tokens)

```json
{
  "data": [
    "The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.",
    "Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.",
    "Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.",
    "There is thus a total of 364,000 tweets in this dataset.",
    "To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.",
    "Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.",
    "In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.",
    "Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.",
    "Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.",
    "Five of these attributes are of particular importance to us.",
    "We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.",
    "When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.",
    "Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.",
    "To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes."
  ],
  "overview": [
    "Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.",
    "Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.",
    "Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.",
    "Consequently, they obtain better results in the task but with an efficiency trade-off.",
    "Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.",
    "Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.",
    "The task has been tackled by either designing a feature set for a traditional classifier (e.g.",
    "Naive Bayes) or applying a deep neural network classifier (e.g.",
    "In this paper, we first create a new massive labelled dataset based on one year of Twitter data.",
    "We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.",
    "Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.",
    "Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.",
    "Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.",
    "Several attempts have been made to construct LID datasets from that resource.",
    "Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale."
  ]
}
```

## 13. Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN, chunk 3

QASPER paper `1910.06748`

### Source chunk

```text
[Paragraph 22; Proposed Model]
The vector $\mathbf {X}^{oh}$ is passed to a feature extraction function, for example row-wise sum or tf-idf weighting, to obtain a feature vector $\mathbf {h}$. $\mathbf {h}$ is finally fed to a classifier model for either discriminative scoring (e.g. Support Vector Machine) or generative scoring (e.g. Naïve Bayes).

[Paragraph 23; Proposed Model]
Unlike statistical methods, a typical neural network LID system, as illustrated in Figure FIGREF15, first pass this input through an embedding layer to map each character $ch_i \in tw$ to a low-dense vector $\mathbf {x}_i \in \mathbb {R}^d$, where $d$ denotes the dimension of character embedding. Given an input tweet $tw$, after passing through the embedding layer, we obtain an embedded matrix:

[Paragraph 24; Proposed Model]
The embedded matrix $\mathbf {X}$ is then fed through a neural network architecture, which transforms it into an output vector $\mathbf {h}=f(\mathbf {X})$ of length L that represents the likelihood of each language, and which is passed through a $\mathit {Softmax}$ function. This updates equation DISPLAY_FORM18 as:

[Paragraph 25; Proposed Model]
Tweets in particular are noisy messages which can contain a mix of multiple languages. To deal with this challenge, most previous neural network LID systems used deep sequence neural layers, such as an encoder-decoder BIBREF6 or a GRU BIBREF10, to extract global representations at a high computational cost. By contrast, we propose to employ a shallow (single-layer) convolution neural network (CNN) to locally learn region-based features. In addition, we propose to use an attention mechanism to proportionally merge together these local features for an entire tweet $tw$. We hypothesize that the attention mechanism will effectively capture which local features of a particular language are the dominant features of the tweet. There are two major advantages of our proposed architecture: first, the use of the CNN, which has the least number of parameters among other neural networks, simplifies the neural network model and decreases the inference latency; and second, the use of the attention mechanism makes it possible to model the mix of languages while maintaining a competitive performance.

[Paragraph 26; Proposed Model ::: ngam-regional CNN Model]
To begin, we present a traditional CNN with an ngam-regional constrain as our baseline. CNNs have been widely used in both image processing BIBREF15 and NLP BIBREF16. The convolution operation of a filter with a region size $m$ is parameterized by a weight matrix $\mathbf {W}_{cnn} \in \mathbb {R}^{d_{cnn}\times md}$ and a bias vector $\mathbf {b}_{cnn} \in \mathbb {R}^{d_{cnn}}$, where $d_{cnn}$ is the dimension of the CNN. The inputs are a sequence of $m$ consecutive input columns in $\mathbf {X}$, represented by a concatenated vector $\mathbf {X}[i:i+m-1] \in \mathbb {R}^{md}$. The region-based feature vector $\mathbf {c}_i$ is computed as follows:

[Paragraph 27; Proposed Model ::: ngam-regional CNN Model]
where $\oplus $ denotes a concatenation operation and $g$ is a non-linear function. The region filter is slid from the beginning to the end of $\mathbf {X}$ to obtain a convolution matrix $\mathbf {C}$:

[Paragraph 28; Proposed Model ::: ngam-regional CNN Model]
The first novelty of our CNN is that we add a zero-padding constrain at both sides of $\mathbf {X}$ to ensure that the number of columns in $\mathbf {C}$ is equal to the number of columns in $\mathbf {X}$. Consequently, each $\mathbf {c}_i$ feature vector corresponds to an $\mathbf {x}_i$ input vector at the same index position $i$, and is learned from concatenating the surrounding $m$-gram embeddings. Particularly:

[Paragraph 29; Proposed Model ::: ngam-regional CNN Model]
where $p$ is the number of zero-padding columns. Finally, in a normal CNN, a row-wise max-pooling function is applied on $\mathbf {C}$ to extract the $d_{cnn}$ most salient features, as shown in Equation DISPLAY_FORM26. However, one weakness of this approach is that it extracts the most salient features out of sequence.

[Paragraph 30; Proposed Model ::: Attention Mechanism]
Instead of the traditional pooling function of Equation DISPLAY_FORM26, a second important innovation of our CNN model is to use an attention mechanism to model the interaction between region-based features from the beginning to the end of an input. Figure FIGREF15 illustrates our proposed model. Given a sequence of regional feature vectors $\mathbf {C}=[\mathbf {c}_1,\mathbf {c}_2,...,\mathbf {c}_n]$ as computed in Equation DISPLAY_FORM24, we pass it through a fully-connected hidden layer to learn a sequence of regional hidden vectors $\mathbf {H}=[\mathbf {h}_1,\mathbf {h}_2,...,\mathbf {h}_n] \in \mathbb {R}^{d_{hd} \times n}$ using Equation DISPLAY_FORM28.

[Paragraph 31; Proposed Model ::: Attention Mechanism]
where $g_2$ is a non-linear activation function, $\mathbf {W}_{hd}$ and $\mathbf {b}_{hd}$ denote model parameters, and $d_{hd}$ is the dimension of the hidden layer. We followed Yang et al. BIBREF17 in employing a regional context vector $\mathbf {u} \in \mathbb {R}^{d_{hd}}$ to measure the importance of each window-based hidden vector. The regional importance factors are computed by:

[Paragraph 32; Proposed Model ::: Attention Mechanism]
The importance factors are then fed to a $\mathit {Softmax}$ layer to obtain the normalized weight:

[Paragraph 33; Proposed Model ::: Attention Mechanism]
The final representation of a given input is computed by a weighted sum of its regional feature vectors:

[Paragraph 34; Experimental Results ::: Benchmarks]
For the benchmarks, we selected five systems. We picked first the langid.py library which is frequently used to compare systems in the literature. Since our work is in neural-network LID, we selected two neural network systems from the literature, specifically the encoder-decoder EquiLID system of BIBREF6 and the GRU neural network LanideNN system of BIBREF10. Finally, we included CLD2 and CLD3, two implementations of the Naïve Bayes LID software used by Google in their Chrome web browser BIBREF4, BIBREF0, BIBREF8 and sometimes used as a comparison system in the LID literature BIBREF7, BIBREF6, BIBREF8, BIBREF2, BIBREF10. We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets. In Table TABREF33, we report each algorithm's accuracy and F1 score, the two metrics usually reported in the LID literature. We also included precision and recall values, which are necessary for computing F1 score. And finally we included the speed in number of messages handled per second. This metric is not often discussed in the LID literature, but is of particular importance when dealing with a massive dataset such as ours or a massive streaming source such as Twitter.

[Paragraph 35; Experimental Results ::: Benchmarks]
We compare these benchmarks to our two models: the improved CNN as described in Section SECREF22 and our proposed CNN model with an attention mechanism of Section SECREF27. These are labelled CNN and Attention CNN in Table TABREF33. In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$. ADAM optimization algorithm and early stopping techniques are employed during training. The full list of parameters and settings is given in Table TABREF32. It is worth noting that we randomly select this configuration without any tuning process.

[Paragraph 36; Experimental Results ::: Analysis]
The first thing that appears from these results is the speed difference between algorithms. CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second. This is the efficiency trade-off of neural-network LID systems we mentioned in Section SECREF1; although to be fair, we should also point out that those two systems are research prototypes and thus may not have been fully optimized.

[Paragraph 37; Experimental Results ::: Analysis]
In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances. All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002. By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3. In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results.


```

### Previous prose notebook

```text
[Overview]
- Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.
- Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.
- Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.
- Consequently, they obtain better results in the task but with an efficiency trade-off.
- Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.
- Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.
- The task has been tackled by either designing a feature set for a traditional classifier (e.g.
- Naive Bayes) or applying a deep neural network classifier (e.g.
- In this paper, we first create a new massive labelled dataset based on one year of Twitter data.
- We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.
- Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.
- Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.
- Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.
- Several attempts have been made to construct LID datasets from that resource.
- Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale.
[Data]
- The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.
- Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.
- Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.
- There is thus a total of 364,000 tweets in this dataset.
- To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.
- Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.
- In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.
- Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.
- Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.
- Five of these attributes are of particular importance to us.
- We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.
- When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.
- Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.
- To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes.
```

### Prose target (1,013 stored tokens)

```text
[Data]
- The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.
- Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.
- Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.
- There is thus a total of 364,000 tweets in this dataset.
- To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.
- Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.
- In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.
- Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.
- Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.
- Five of these attributes are of particular importance to us.
- We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.
- When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.
- Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.
- To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes.
[Methods]
- The inputs are a sequence of $m$ consecutive input columns in $\mathbf {X}$, represented by a concatenated vector $\mathbf {X}[i:i+m-1] \in \mathbb {R}^{md}$.
- The vector $\mathbf {X}^{oh}$ is passed to a feature extraction function, for example row-wise sum or tf-idf weighting, to obtain a feature vector $\mathbf {h}$. $\mathbf {h}$ is finally fed to a classifier model for either discriminative scoring (e.g.
- Tweets in particular are noisy messages which can contain a mix of multiple languages.
[Results]
- In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.
- CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.
- All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.
- We picked first the langid.py library which is frequently used to compare systems in the literature.
- We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.
- We also included precision and recall values, which are necessary for computing F1 score.
- And finally we included the speed in number of messages handled per second.
- ADAM optimization algorithm and early stopping techniques are employed during training.
- The first thing that appears from these results is the speed difference between algorithms.
- In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.
- By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.
- In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results.
```

### Previous JSON notebook

```json
{
  "data": [
    "The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.",
    "Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.",
    "Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.",
    "There is thus a total of 364,000 tweets in this dataset.",
    "To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.",
    "Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.",
    "In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.",
    "Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.",
    "Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.",
    "Five of these attributes are of particular importance to us.",
    "We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.",
    "When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.",
    "Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.",
    "To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes."
  ],
  "overview": [
    "Experimental results show that our architecture is able to predict tens of thousands of samples per second and surpasses all state-of-the-art systems with an improvement of 5%.",
    "Automated LID labeling of this data creates a noisy and imperfect dataset, which is to be expected since the purpose of these datasets is to create new and better LID algorithms.",
    "Our first contribution in this paper is to propose a new approach to build and automatically label a Twitter LID dataset, and to show that it scales up well by building a dataset of over 18 million labeled tweets.",
    "Consequently, they obtain better results in the task but with an efficiency trade-off.",
    "Compared with other benchmarks on our Twitter datasets, our proposed model consistently achieves new state-of-the-art results with an improvement of 5% in accuracy and F1 score and a competitive inference time.",
    "Language Identification (LID) is a challenging task, especially when the input texts are short and noisy such as posts and statuses on social media or chat logs on gaming forums.",
    "The task has been tackled by either designing a feature set for a traditional classifier (e.g.",
    "Naive Bayes) or applying a deep neural network classifier (e.g.",
    "In this paper, we first create a new massive labelled dataset based on one year of Twitter data.",
    "We use this dataset to test several existing language identification systems, in order to obtain a set of coherent benchmarks, and we make our dataset publicly available so that others can add to this set of benchmarks.",
    "Finally, we propose a shallow but efficient neural LID system, which is a ngram-regional convolution neural network enhanced with an attention mechanism.",
    "Language Identification (LID) is the Natural Language Processing (NLP) task of automatically recognizing the language that a document is written in.",
    "Given its massive scale, multilingual nature, and popularity, Twitter has naturally attracted the attention of the LID research community.",
    "Several attempts have been made to construct LID datasets from that resource.",
    "Human labeling is an expensive process in terms of workload, and it is thus infeasible to apply it to create a massive dataset and get the full benefit of Twitter's scale."
  ]
}
```

### JSON target (992 stored tokens)

```json
{
  "data": [
    "The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.",
    "Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.",
    "Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.",
    "There is thus a total of 364,000 tweets in this dataset.",
    "To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.",
    "Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.",
    "In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.",
    "Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.",
    "Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.",
    "Five of these attributes are of particular importance to us.",
    "We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.",
    "When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.",
    "Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.",
    "To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes."
  ],
  "methods": [
    "The inputs are a sequence of $m$ consecutive input columns in $\\mathbf {X}$, represented by a concatenated vector $\\mathbf {X}[i:i+m-1] \\in \\mathbb {R}^{md}$.",
    "The vector $\\mathbf {X}^{oh}$ is passed to a feature extraction function, for example row-wise sum or tf-idf weighting, to obtain a feature vector $\\mathbf {h}$. $\\mathbf {h}$ is finally fed to a classifier model for either discriminative scoring (e.g.",
    "Tweets in particular are noisy messages which can contain a mix of multiple languages."
  ],
  "results": [
    "In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.",
    "CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.",
    "All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.",
    "We picked first the langid.py library which is frequently used to compare systems in the literature.",
    "We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.",
    "We also included precision and recall values, which are necessary for computing F1 score.",
    "And finally we included the speed in number of messages handled per second.",
    "ADAM optimization algorithm and early stopping techniques are employed during training.",
    "The first thing that appears from these results is the speed difference between algorithms.",
    "In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.",
    "By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.",
    "In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results."
  ]
}
```

## 14. Language Identification on Massive Datasets of Short Message using an Attention Mechanism CNN, chunk 4

QASPER paper `1910.06748`

### Source chunk

```text
[Paragraph 38; Experimental Results ::: Analysis]
All the benchmark systems were tested using the pre-trained models they come with. For comparison purposes, we retrained langid.py from scratch using the training and validation portion of our datasets, and ran the tests again. Surprisingly, we find that the results are worse for all metrics compared to using their pre-trained model, and moreover that using the medium- and large-scale datasets give significantly worse results than using the small-scale dataset. This may be a result of the fact the corpus the langid.py software was trained with and optimized for originally is drastically different from ours: it is a imbalanced dataset of 18,269 tweets in 9 languages. Our larger corpora, being more drastically different from the original, give increasingly worse performances. This observation may also explain the almost 10% variation in performance of langid.py reported in the literature and reproduced in Table TABREF1. The fact that the message handling performance of the library drops massively compared to its pre-trained results further indicates how the software was optimized to use its corpus. Based on this initial result, we decided not to retrain the other benchmark systems.

[Paragraph 39; Experimental Results ::: Analysis]
The last two lines of Table TABREF33 report the results of our basic CNN and our attention CNN LID systems. It can be seen that both of them outperform the benchmark systems in accuracy, precision, recall, and F1 score in all experiments. Moreover, the attention CNN outperforms the basic CNN in every metric (we will explore the benefit of the attention mechanism in the next subsection). In terms of processing speed, only the CLD2 system surpasses ours, but it does so at the cost of a 10% drop in accuracy and F1 score. Looking at the choice of datasets, it can be seen that training with the large-scale dataset leads to a nearly 1% improvement compared to the medium-sized dataset, which also gives a 1% improvement compared to the small-scale dataset. While it is expected that using more training data will lead to a better system and better results, the small improvement indicates that even our small-scale dataset has sufficient messages to allow the network training to converge.

[Paragraph 40; Experimental Results ::: Impact of Attention Mechanism]
We can further illustrate the impact of our attention mechanism by displaying the importance factor $\alpha _i$ corresponding to each character $ch_i$ in selected tweets. Table TABREF41 shows a set of tweets that were correctly identified by the attention CNN but misclassified by the regular CNN in three different languages: English, French, and Vietnamese. The color intensity of a letter's cell is proportional to the attention mechanism's normalized weight $\alpha _i$, or on the focus the network puts on that character. In order words, the attention CNN puts more importance on the features that have the darkest color. The case studies of Table TABREF41 show the noise-tolerance that comes from the attention mechanism. It can be seen that the system puts virtually no weight on URL links (e.g. $tw_{en_1}$, $tw_{fr_2}$, $tw_{vi_2}$), on hashtags (e.g. $tw_{en_3}$), or on usernames (e.g. $tw_{en_2}$, $tw_{fr_1}$, $tw_{vi_1}$). We should emphasize that our system does not implement any text preprocessing steps; the input tweets are kept as-is. Despite that, the network learned to distinguish between words and non-words, and to focus mainly on the former. In fact, when the network does put attention on these elements, it is when they appear to use real words (e.g. “star" and “seed" in the username of $tw_{en_2}$, “mother" and “none" in the hashtag of $tw_{en_3}$). This also illustrates how the attention mechanism can pick out fine-grained features within noisy text: in those examples, it was able to focus on real-word components of longer non-word strings.

[Paragraph 41; Experimental Results ::: Impact of Attention Mechanism]
The examples of Table TABREF41 also show that the attention CNN learns to focus on common words to recognize languages. Some of the highest-weighted characters in the example tweets are found in common determiners, adverbs, and verbs of each language. These include “in" ($tw_{en_1}$), “des" ($tw_{fr_1}$), “le" ($tw_{fr_2}$), “est" ($tw_{fr_3}$), vietnamese“quá" ($tw_{vi_2}$), and vietnamese“nhất" ($tw_{vi_3}$). These letters and words significantly contribute in identifying the language of a given input.

[Paragraph 42; Experimental Results ::: Impact of Attention Mechanism]
Finally, when multiple languages are found within a tweet, the network successfully captures all of them. For example, $tw_{fr_3}$ switches from French to Spanish and $tw_{vi_2}$ mixes both English and Vietnamese. In both cases, the network identifies features of both languages; it focuses strongly on “est" and “y" in $tw_{fr_3}$, and on “Don't" and vietnamese“bài" in $tw_{vi_2}$. The message of $tw_{vi_3}$ mixes three languages, Vietnamese, English, and Korean, and the network focuses on all three parts, by picking out vietnamese“nhật" and vietnamese“mừng" in Vietnamese, “#생일축하해" and “#태형생일" in Korean, and “$\textbf {h}ave$" in English. Since our system is setup to classify each tweet into a single language, the strongest feature of each tweet wins out and the message is classified in the corresponding language. Nonetheless, it is significant to see that features of all languages present in the tweet are picked out, and a future version of our system could successfully decompose the tweets into portions of each language.

[Paragraph 43; Conclusion]
In this paper, we first demonstrated how to build balanced, automatically-labelled, and massive LID datasets. These datasets are taken from Twitter, and are thus composed of real-world and noisy messages. We applied our technique to build three datasets ranging from hundreds of thousands to tens of millions of short texts. Next, we proposed our new neural LID system, a CNN-based network with an attention mechanism to mitigate the performance bottleneck issue while still maintaining a state-of-the-art performance. The results obtained by our system surpassed five benchmark LID systems by 5% to 10%. Moreover, our analysis of the attention mechanism shed some light on the inner workings of the typically-black-box neural network, and demonstrated how it helps pick out the most important linguistic features while ignoring noise. All of our datasets and source code are publicly available at https://github.com/duytinvo/LID_NN.
```

### Previous prose notebook

```text
[Data]
- The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.
- Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.
- Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.
- There is thus a total of 364,000 tweets in this dataset.
- To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.
- Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.
- In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.
- Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.
- Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.
- Five of these attributes are of particular importance to us.
- We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.
- When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.
- Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.
- To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes.
[Methods]
- The inputs are a sequence of $m$ consecutive input columns in $\mathbf {X}$, represented by a concatenated vector $\mathbf {X}[i:i+m-1] \in \mathbb {R}^{md}$.
- The vector $\mathbf {X}^{oh}$ is passed to a feature extraction function, for example row-wise sum or tf-idf weighting, to obtain a feature vector $\mathbf {h}$. $\mathbf {h}$ is finally fed to a classifier model for either discriminative scoring (e.g.
- Tweets in particular are noisy messages which can contain a mix of multiple languages.
[Results]
- In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.
- CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.
- All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.
- We picked first the langid.py library which is frequently used to compare systems in the literature.
- We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.
- We also included precision and recall values, which are necessary for computing F1 score.
- And finally we included the speed in number of messages handled per second.
- ADAM optimization algorithm and early stopping techniques are employed during training.
- The first thing that appears from these results is the speed difference between algorithms.
- In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.
- By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.
- In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results.
```

### Prose target (1,017 stored tokens)

```text
[Results]
- In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.
- CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.
- All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.
- Surprisingly, we find that the results are worse for all metrics compared to using their pre-trained model, and moreover that using the medium- and large-scale datasets give significantly worse results than using the small-scale dataset.
- Our larger corpora, being more drastically different from the original, give increasingly worse performances.
- In terms of processing speed, only the CLD2 system surpasses ours, but it does so at the cost of a 10% drop in accuracy and F1 score.
- Looking at the choice of datasets, it can be seen that training with the large-scale dataset leads to a nearly 1% improvement compared to the medium-sized dataset, which also gives a 1% improvement compared to the small-scale dataset.
- While it is expected that using more training data will lead to a better system and better results, the small improvement indicates that even our small-scale dataset has sufficient messages to allow the network training to converge.
- The results obtained by our system surpassed five benchmark LID systems by 5% to 10%.
- We picked first the langid.py library which is frequently used to compare systems in the literature.
- We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.
- We also included precision and recall values, which are necessary for computing F1 score.
- And finally we included the speed in number of messages handled per second.
- ADAM optimization algorithm and early stopping techniques are employed during training.
- The first thing that appears from these results is the speed difference between algorithms.
- In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.
- By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.
- In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results.
- All the benchmark systems were tested using the pre-trained models they come with.
- For comparison purposes, we retrained langid.py from scratch using the training and validation portion of our datasets, and ran the tests again.
- The fact that the message handling performance of the library drops massively compared to its pre-trained results further indicates how the software was optimized to use its corpus.
- Based on this initial result, we decided not to retrain the other benchmark systems.
- We can further illustrate the impact of our attention mechanism by displaying the importance factor $\alpha _i$ corresponding to each character $ch_i$ in selected tweets.
- The color intensity of a letter's cell is proportional to the attention mechanism's normalized weight $\alpha _i$, or on the focus the network puts on that character.
- In order words, the attention CNN puts more importance on the features that have the darkest color.
- We should emphasize that our system does not implement any text preprocessing steps; the input tweets are kept as-is.
- Despite that, the network learned to distinguish between words and non-words, and to focus mainly on the former.
- In fact, when the network does put attention on these elements, it is when they appear to use real words (e.g. “star" and “seed" in the username of $tw_{en_2}$, “mother" and “none" in the hashtag of $tw_{en_3}$).
- Some of the highest-weighted characters in the example tweets are found in common determiners, adverbs, and verbs of each language.
- Finally, when multiple languages are found within a tweet, the network successfully captures all of them.
- In both cases, the network identifies features of both languages; it focuses strongly on “est" and “y" in $tw_{fr_3}$, and on “Don't" and vietnamese“bài" in $tw_{vi_2}$.
- The message of $tw_{vi_3}$ mixes three languages, Vietnamese, English, and Korean, and the network focuses on all three parts, by picking out vietnamese“nhật" and vietnamese“mừng" in Vietnamese, “#생일축하해" and “#태형생일" in Korean, and “$\textbf {h}ave$" in English.
- In this paper, we first demonstrated how to build balanced, automatically-labelled, and massive LID datasets.
```

### Previous JSON notebook

```json
{
  "data": [
    "The Internet Archive has made available a set of 1.7 billion tweets collected over the year of 2017 in a 600GB JSON file which includes all tweet metadata attributes.",
    "Unsurprisingly, it is a very imbalanced distribution of languages, with English and Japanese together accounting for 60% of all tweets.",
    "Small-scale dataset: This dataset is composed of 28 languages with 13,000 tweets per language, subdivided into 7,000 training set tweets, 3,000 validation set tweets, and 3,000 testing set tweets.",
    "There is thus a total of 364,000 tweets in this dataset.",
    "To be sure, it is possible to create a smaller dataset with all 54 languages but much fewer tweets per language, but we feel that this is the lower limit to be useful for training LID deep neural systems.",
    "Medium scale dataset: This dataset keeps 22 of the 28 languages of the small-scale dataset, but has 10 times as many tweets per language.",
    "In other words, each language has a 70,000-tweet training set, a 30,000-tweet validation set, and a 30,000-tweet testing set, for a total of 2,860,000 tweets.",
    "Large-scale dataset: Once again, we increased tenfold the number of tweets per language, and kept the 14 languages that had sufficient tweets in our initial 900 million tweet corpus.",
    "Unlike other authors who built Twitter datasets, we chose not to mine tweets from Twitter directly through their API, but instead use tweets that have already been downloaded and archived on the Internet Archive.",
    "Five of these attributes are of particular importance to us.",
    "We begin by filtering the corpus to keep only those tweets where the user's self-declared language and the tweet's detected language correspond; that language becomes the tweet's correct language label.",
    "When creating a balanced Twitter LID dataset, we face a design question: should our dataset seek to maximize the number of languages present, to make it more interesting and challenging for the task of LID, but at the cost of having fewer tweets per language to include seldom-used languages.",
    "Or should we maximize the number of tweets per language to make the dataset more useful for training deep neural networks, but at the cost of having fewer languages present and eliminating the seldom-used languages.",
    "To circumvent this issue, we propose to build three datasets: a small-scale one with more languages but fewer tweets, a large-scale one with more tweets but fewer languages, and a medium-scale one that is a compromise between the two extremes."
  ],
  "methods": [
    "The inputs are a sequence of $m$ consecutive input columns in $\\mathbf {X}$, represented by a concatenated vector $\\mathbf {X}[i:i+m-1] \\in \\mathbb {R}^{md}$.",
    "The vector $\\mathbf {X}^{oh}$ is passed to a feature extraction function, for example row-wise sum or tf-idf weighting, to obtain a feature vector $\\mathbf {h}$. $\\mathbf {h}$ is finally fed to a classifier model for either discriminative scoring (e.g.",
    "Tweets in particular are noisy messages which can contain a mix of multiple languages."
  ],
  "results": [
    "In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.",
    "CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.",
    "All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.",
    "We picked first the langid.py library which is frequently used to compare systems in the literature.",
    "We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.",
    "We also included precision and recall values, which are necessary for computing F1 score.",
    "And finally we included the speed in number of messages handled per second.",
    "ADAM optimization algorithm and early stopping techniques are employed during training.",
    "The first thing that appears from these results is the speed difference between algorithms.",
    "In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.",
    "By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.",
    "In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results."
  ]
}
```

### JSON target (991 stored tokens)

```json
{
  "results": [
    "In both models, we filter out characters that appear less than 5 times and apply a dropout approach with a dropout rate of $0.5$.",
    "CLD3 and langid.py both can process several thousands of messages per second, and CLD2 is even an order of magnitude better, but the two neural network software have considerably worse performances, at less than a dozen messages per second.",
    "All three consistently score above 0.90, and each achieves the best accuracy or the best F1 score at some point, if only by 0.002.",
    "Surprisingly, we find that the results are worse for all metrics compared to using their pre-trained model, and moreover that using the medium- and large-scale datasets give significantly worse results than using the small-scale dataset.",
    "Our larger corpora, being more drastically different from the original, give increasingly worse performances.",
    "In terms of processing speed, only the CLD2 system surpasses ours, but it does so at the cost of a 10% drop in accuracy and F1 score.",
    "Looking at the choice of datasets, it can be seen that training with the large-scale dataset leads to a nearly 1% improvement compared to the medium-sized dataset, which also gives a 1% improvement compared to the small-scale dataset.",
    "While it is expected that using more training data will lead to a better system and better results, the small improvement indicates that even our small-scale dataset has sufficient messages to allow the network training to converge.",
    "The results obtained by our system surpassed five benchmark LID systems by 5% to 10%.",
    "We picked first the langid.py library which is frequently used to compare systems in the literature.",
    "We obtained publicly-available implementations of each of these algorithms, and test them all against our three datasets.",
    "We also included precision and recall values, which are necessary for computing F1 score.",
    "And finally we included the speed in number of messages handled per second.",
    "ADAM optimization algorithm and early stopping techniques are employed during training.",
    "The first thing that appears from these results is the speed difference between algorithms.",
    "In terms of accuracy and F1 score, langid.py, LanideNN, and EquiLID have very similar performances.",
    "By contrast, CLD2 and CLD3 have weaker performances; significantly so in the case of CLD3.",
    "In all cases, using our small-, medium-, or large-scale test set does not significantly affect the results.",
    "All the benchmark systems were tested using the pre-trained models they come with.",
    "For comparison purposes, we retrained langid.py from scratch using the training and validation portion of our datasets, and ran the tests again.",
    "The fact that the message handling performance of the library drops massively compared to its pre-trained results further indicates how the software was optimized to use its corpus.",
    "Based on this initial result, we decided not to retrain the other benchmark systems.",
    "We can further illustrate the impact of our attention mechanism by displaying the importance factor $\\alpha _i$ corresponding to each character $ch_i$ in selected tweets.",
    "The color intensity of a letter's cell is proportional to the attention mechanism's normalized weight $\\alpha _i$, or on the focus the network puts on that character.",
    "In order words, the attention CNN puts more importance on the features that have the darkest color.",
    "We should emphasize that our system does not implement any text preprocessing steps; the input tweets are kept as-is.",
    "Despite that, the network learned to distinguish between words and non-words, and to focus mainly on the former.",
    "In fact, when the network does put attention on these elements, it is when they appear to use real words (e.g. “star\" and “seed\" in the username of $tw_{en_2}$, “mother\" and “none\" in the hashtag of $tw_{en_3}$).",
    "Some of the highest-weighted characters in the example tweets are found in common determiners, adverbs, and verbs of each language.",
    "Finally, when multiple languages are found within a tweet, the network successfully captures all of them.",
    "In both cases, the network identifies features of both languages; it focuses strongly on “est\" and “y\" in $tw_{fr_3}$, and on “Don't\" and vietnamese“bài\" in $tw_{vi_2}$.",
    "The message of $tw_{vi_3}$ mixes three languages, Vietnamese, English, and Korean, and the network focuses on all three parts, by picking out vietnamese“nhật\" and vietnamese“mừng\" in Vietnamese, “#생일축하해\" and “#태형생일\" in Korean, and “$\\textbf {h}ave$\" in English.",
    "In this paper, we first demonstrated how to build balanced, automatically-labelled, and massive LID datasets."
  ]
}
```

## 15. CN-CELEB: a challenging Chinese speaker recognition dataset, chunk 1

QASPER paper `1911.01799`

### Source chunk

```text
Title: CN-CELEB: a challenging Chinese speaker recognition dataset

Abstract: Recently, researchers set an ambitious goal of conducting speaker recognition in unconstrained conditions where the variations on ambient, channel and emotion could be arbitrary. However, most publicly available datasets are collected under constrained environments, i.e., with little noise and limited channel variation. These datasets tend to deliver over optimistic performance and do not meet the request of research on speaker recognition in unconstrained conditions. In this paper, we present CN-Celeb, a large-scale speaker recognition dataset collected `in the wild'. This dataset contains more than 130,000 utterances from 1,000 Chinese celebrities, and covers 11 different genres in real world. Experiments conducted with two state-of-the-art speaker recognition approaches (i-vector and x-vector) show that the performance on CN-Celeb is far inferior to the one obtained on VoxCeleb, a widely used speaker recognition dataset. This result demonstrates that in real-life conditions, the performance of existing techniques might be much worse than it was thought. Our database is free for researchers and can be downloaded from this http URL.

[Paragraph 0; Introduction]
Speaker recognition including identification and verification, aims to recognize claimed identities of speakers. After decades of research, performance of speaker recognition systems has been vastly improved, and the technique has been deployed to a wide range of practical applications. Nevertheless, the present speaker recognition approaches are still far from reliable in unconstrained conditions where uncertainties within the speech recordings could be arbitrary. These uncertainties might be caused by multiple factors, including free text, multiple channels, environmental noises, speaking styles, and physiological status. These uncertainties make the speaker recognition task highly challenging BIBREF0, BIBREF1.

[Paragraph 1; Introduction]
Researchers have devoted much effort to address the difficulties in unconstrained conditions. Early methods are based on probabilistic models that treat these uncertainties as an additive Gaussian noise. JFA BIBREF2, BIBREF3 and PLDA BIBREF4 are the most famous among such models. These models, however, are shallow and linear, and therefore cannot deal with the complexity of real-life applications. Recent advance in deep learning methods offers a new opportunity BIBREF5, BIBREF6, BIBREF7, BIBREF8. Resorting to the power of deep neural networks (DNNs) in representation learning, these methods can remove unwanted uncertainties by propagating speech signals through the DNN layer by layer and retain speaker-relevant features only BIBREF9. Significant improvement in robustness has been achieved by the DNN-based approach BIBREF10, which makes it more suitable for applications in unconstrained conditions.

[Paragraph 2; Introduction]
The success of DNN-based methods, however, largely relies on a large amount of data, in particular data that involve the true complexity in unconstrained conditions. Unfortunately, most existing datasets for speaker recognition are collected in constrained conditions, where the acoustic environment, channel and speaking style do not change significantly for each speaker BIBREF11, BIBREF12, BIBREF13. These datasets tend to deliver over optimistic performance and do not meet the request of research on speaker recognition in unconstrained conditions.

[Paragraph 3; Introduction]
To address this shortage in datasets, researchers have started to collect data `in the wild'. The most successful `wild' dataset may be VoxCeleb BIBREF14, BIBREF15, which contains millions of utterances from over thousands of speakers. The utterances were collected from open-source media using a fully automated pipeline based on computer vision techniques, in particular face detection, tracking and recognition, plus video-audio synchronization. The automated pipeline is almost costless, and thus greatly improves the efficiency of data collection.

[Paragraph 4; Introduction]
In this paper, we re-implement the automated pipeline of VoxCeleb and collect a new large-scale speaker dataset, named CN-Celeb. Compared with VoxCeleb, CN-Celeb has three distinct features:

[Paragraph 5; Introduction]
CN-Celeb specially focuses on Chinese celebrities, and contains more than $130,000$ utterances from $1,000$ persons.

[Paragraph 6; Introduction]
CN-Celeb covers more genres of speech. We intentionally collected data from 11 genres, including entertainment, interview, singing, play, movie, vlog, live broadcast, speech, drama, recitation and advertisement. The speech of a particular speaker may be in more than 5 genres. As a comparison, most of the utterances in VoxCeleb were extracted from interview videos. The diversity in genres makes our database more representative for the true scenarios in unconstrained conditions, but also more challenging.

[Paragraph 7; Introduction]
CN-Celeb is not fully automated, but involves human check. We found that more complex the genre is, more errors the automated pipeline tends to produce. Ironically, the error-pron segments could be highly valuable as they tend to be boundary samples. We therefore choose a two-stage strategy that employs the automated pipeline to perform pre-selection, and then perform human check.

[Paragraph 8; Introduction]
The rest of the paper is organized as follows. Section SECREF2 presents a detailed description for CN-Celeb, and Section SECREF3 presents more quantitative comparisons between CN-Celeb and VoxCeleb on the speaker recognition task. Section SECREF4 concludes the entire paper.

[Paragraph 9; The CN-Celeb dataset ::: Data description]
The original purpose of the CN-Celeb dataset is to investigate the true difficulties of speaker recognition techniques in unconstrained conditions, and provide a resource for researchers to build prototype systems and evaluate the performance. Ideally, it can be used as a standalone data source, and can be also used with other datasets together, in particular VoxCeleb which is free and large. For this reason, CN-Celeb tries to be distinguished from but also complementary to VoxCeleb from the beginning of the design. This leads to three features that we have discussed in the previous section: Chinese focused, complex genres, and quality guarantee by human check.

[Paragraph 10; The CN-Celeb dataset ::: Data description]
In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities. It covers 11 genres and the total amount of speech waveforms is 274 hours. Table TABREF5 gives the data distribution over the genres, and Table TABREF6 presents the data distribution over the length of utterances.

[Paragraph 11; The CN-Celeb dataset ::: Challenges with CN-Celeb]
Table TABREF13 summarizes the main difference between CN-Celeb and VoxCeleb. Compared to VoxCeleb, CN-Celeb is a more complex dataset and more challenging for speaker recognition research. More details of these challenges are as follows.

[Paragraph 12; The CN-Celeb dataset ::: Challenges with CN-Celeb]
Most of the utterances involve real-world noise, including ambient noise, background babbling, music, cheers and laugh.

[Paragraph 13; The CN-Celeb dataset ::: Challenges with CN-Celeb]
A certain amount of utterances involve strong and overlapped background speakers, especially in the dram and movie genres.

[Paragraph 14; The CN-Celeb dataset ::: Challenges with CN-Celeb]
Most of speakers have different genres of utterances, which results in significant variation in speaking styles.

[Paragraph 15; The CN-Celeb dataset ::: Challenges with CN-Celeb]
The utterances of the same speaker may be recorded at different time and with different devices, leading to serious cross-time and cross-channel problems.

[Paragraph 16; The CN-Celeb dataset ::: Challenges with CN-Celeb]
Most of the utterances are short, which meets the scenarios of most real applications but leads to unreliable decision.

[Paragraph 17; The CN-Celeb dataset ::: Collection pipeline]
CN-Celeb was collected following a two-stage strategy: firstly we used an automated pipeline to extract potential segments of the Person of Interest (POI), and then applied a human check to remove incorrect segments. This process is much faster than purely human-based segmentation, and reduces errors caused by a purely automated process.

[Paragraph 18; The CN-Celeb dataset ::: Collection pipeline]
Briefly, the automated pipeline we used is similar to the one used to collect VoxCeleb1 BIBREF14 and VoxCeleb2 BIBREF15, though we made some modification to increase efficiency and precision. Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.

[Paragraph 19; The CN-Celeb dataset ::: Collection pipeline]
The detailed steps of the collection process are summarized as follows.

[Paragraph 20; The CN-Celeb dataset ::: Collection pipeline]
STEP 1. POI list design. We manually selected $1,000$ Chinese celebrities as our target speakers. These speakers were mostly from the entertainment sector, such as singers, drama actors/actrees, news reporters, interviewers. Region diversity was also taken into account so that variation in accent was covered.

[Paragraph 21; The CN-Celeb dataset ::: Collection pipeline]
STEP 2. Pictures and videos download. Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons. In order to specify that we were searching for POI names, the word `human' was added in the search queries. The downloaded videos were manually examined and were categorized into the 11 genres.


```

### Previous prose notebook

```text

```

### Prose target (1,020 stored tokens)

```text
[Overview]
- CN-Celeb specially focuses on Chinese celebrities, and contains more than $130,000$ utterances from $1,000$ persons.
- We intentionally collected data from 11 genres, including entertainment, interview, singing, play, movie, vlog, live broadcast, speech, drama, recitation and advertisement.
- The speech of a particular speaker may be in more than 5 genres.
- Recently, researchers set an ambitious goal of conducting speaker recognition in unconstrained conditions where the variations on ambient, channel and emotion could be arbitrary.
- In this paper, we present CN-Celeb, a large-scale speaker recognition dataset collected `in the wild'.
- Experiments conducted with two state-of-the-art speaker recognition approaches (i-vector and x-vector) show that the performance on CN-Celeb is far inferior to the one obtained on VoxCeleb, a widely used speaker recognition dataset.
- Our database is free for researchers and can be downloaded from this http URL.
- Speaker recognition including identification and verification, aims to recognize claimed identities of speakers.
- After decades of research, performance of speaker recognition systems has been vastly improved, and the technique has been deployed to a wide range of practical applications.
- Nevertheless, the present speaker recognition approaches are still far from reliable in unconstrained conditions where uncertainties within the speech recordings could be arbitrary.
- Researchers have devoted much effort to address the difficulties in unconstrained conditions.
- Early methods are based on probabilistic models that treat these uncertainties as an additive Gaussian noise.
- The success of DNN-based methods, however, largely relies on a large amount of data, in particular data that involve the true complexity in unconstrained conditions.
- To address this shortage in datasets, researchers have started to collect data `in the wild'.
- The utterances were collected from open-source media using a fully automated pipeline based on computer vision techniques, in particular face detection, tracking and recognition, plus video-audio synchronization.
- The automated pipeline is almost costless, and thus greatly improves the efficiency of data collection.
- In this paper, we re-implement the automated pipeline of VoxCeleb and collect a new large-scale speaker dataset, named CN-Celeb.
- As a comparison, most of the utterances in VoxCeleb were extracted from interview videos.
- The diversity in genres makes our database more representative for the true scenarios in unconstrained conditions, but also more challenging.
- CN-Celeb is not fully automated, but involves human check.
- We found that more complex the genre is, more errors the automated pipeline tends to produce.
[Data]
- In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.
- Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.
- We manually selected $1,000$ Chinese celebrities as our target speakers.
- Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.
- The downloaded videos were manually examined and were categorized into the 11 genres.
- The original purpose of the CN-Celeb dataset is to investigate the true difficulties of speaker recognition techniques in unconstrained conditions, and provide a resource for researchers to build prototype systems and evaluate the performance.
- Ideally, it can be used as a standalone data source, and can be also used with other datasets together, in particular VoxCeleb which is free and large.
- For this reason, CN-Celeb tries to be distinguished from but also complementary to VoxCeleb from the beginning of the design.
- Compared to VoxCeleb, CN-Celeb is a more complex dataset and more challenging for speaker recognition research.
- Most of the utterances involve real-world noise, including ambient noise, background babbling, music, cheers and laugh.
- A certain amount of utterances involve strong and overlapped background speakers, especially in the dram and movie genres.
- Most of speakers have different genres of utterances, which results in significant variation in speaking styles.
- The utterances of the same speaker may be recorded at different time and with different devices, leading to serious cross-time and cross-channel problems.
- Most of the utterances are short, which meets the scenarios of most real applications but leads to unreliable decision.
- CN-Celeb was collected following a two-stage strategy: firstly we used an automated pipeline to extract potential segments of the Person of Interest (POI), and then applied a human check to remove incorrect segments.
- The detailed steps of the collection process are summarized as follows.
- Region diversity was also taken into account so that variation in accent was covered.
- In order to specify that we were searching for POI names, the word `human' was added in the search queries.
```

### Previous JSON notebook

```json
{}
```

### JSON target (987 stored tokens)

```json
{
  "data": [
    "In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.",
    "Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.",
    "We manually selected $1,000$ Chinese celebrities as our target speakers.",
    "Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.",
    "The downloaded videos were manually examined and were categorized into the 11 genres.",
    "The original purpose of the CN-Celeb dataset is to investigate the true difficulties of speaker recognition techniques in unconstrained conditions, and provide a resource for researchers to build prototype systems and evaluate the performance.",
    "Ideally, it can be used as a standalone data source, and can be also used with other datasets together, in particular VoxCeleb which is free and large.",
    "For this reason, CN-Celeb tries to be distinguished from but also complementary to VoxCeleb from the beginning of the design.",
    "Compared to VoxCeleb, CN-Celeb is a more complex dataset and more challenging for speaker recognition research.",
    "Most of the utterances involve real-world noise, including ambient noise, background babbling, music, cheers and laugh.",
    "A certain amount of utterances involve strong and overlapped background speakers, especially in the dram and movie genres.",
    "Most of speakers have different genres of utterances, which results in significant variation in speaking styles.",
    "The utterances of the same speaker may be recorded at different time and with different devices, leading to serious cross-time and cross-channel problems.",
    "Most of the utterances are short, which meets the scenarios of most real applications but leads to unreliable decision.",
    "CN-Celeb was collected following a two-stage strategy: firstly we used an automated pipeline to extract potential segments of the Person of Interest (POI), and then applied a human check to remove incorrect segments.",
    "The detailed steps of the collection process are summarized as follows.",
    "Region diversity was also taken into account so that variation in accent was covered.",
    "In order to specify that we were searching for POI names, the word `human' was added in the search queries."
  ],
  "overview": [
    "CN-Celeb specially focuses on Chinese celebrities, and contains more than $130,000$ utterances from $1,000$ persons.",
    "We intentionally collected data from 11 genres, including entertainment, interview, singing, play, movie, vlog, live broadcast, speech, drama, recitation and advertisement.",
    "The speech of a particular speaker may be in more than 5 genres.",
    "Recently, researchers set an ambitious goal of conducting speaker recognition in unconstrained conditions where the variations on ambient, channel and emotion could be arbitrary.",
    "In this paper, we present CN-Celeb, a large-scale speaker recognition dataset collected `in the wild'.",
    "Experiments conducted with two state-of-the-art speaker recognition approaches (i-vector and x-vector) show that the performance on CN-Celeb is far inferior to the one obtained on VoxCeleb, a widely used speaker recognition dataset.",
    "Our database is free for researchers and can be downloaded from this http URL.",
    "Speaker recognition including identification and verification, aims to recognize claimed identities of speakers.",
    "After decades of research, performance of speaker recognition systems has been vastly improved, and the technique has been deployed to a wide range of practical applications.",
    "Nevertheless, the present speaker recognition approaches are still far from reliable in unconstrained conditions where uncertainties within the speech recordings could be arbitrary.",
    "Researchers have devoted much effort to address the difficulties in unconstrained conditions.",
    "Early methods are based on probabilistic models that treat these uncertainties as an additive Gaussian noise.",
    "The success of DNN-based methods, however, largely relies on a large amount of data, in particular data that involve the true complexity in unconstrained conditions.",
    "To address this shortage in datasets, researchers have started to collect data `in the wild'.",
    "The utterances were collected from open-source media using a fully automated pipeline based on computer vision techniques, in particular face detection, tracking and recognition, plus video-audio synchronization.",
    "The automated pipeline is almost costless, and thus greatly improves the efficiency of data collection.",
    "In this paper, we re-implement the automated pipeline of VoxCeleb and collect a new large-scale speaker dataset, named CN-Celeb.",
    "As a comparison, most of the utterances in VoxCeleb were extracted from interview videos.",
    "The diversity in genres makes our database more representative for the true scenarios in unconstrained conditions, but also more challenging.",
    "CN-Celeb is not fully automated, but involves human check.",
    "We found that more complex the genre is, more errors the automated pipeline tends to produce."
  ]
}
```

## 16. CN-CELEB: a challenging Chinese speaker recognition dataset, chunk 2

QASPER paper `1911.01799`

### Source chunk

```text
[Paragraph 22; The CN-Celeb dataset ::: Collection pipeline]
STEP 3. Face detection and tracking. For each POI, we first obtained the portrait of the person. This was achieved by detecting and clipping the face images from all pictures of that person. The RetinaFace algorithm was used to perform the detection and clipping BIBREF16. Afterwards, video segments that contain the target person were extracted. This was achieved by three steps: (1) For each frame, detect all the faces appearing in the frame using RetinaFace; (2) Determine if the target person appears by comparing the POI portrait and the faces detected in the frame. We used the ArcFace face recognition system BIBREF17 to perform the comparison; (3) Apply the MOSSE face tracking system BIBREF18 to produce face streams.

[Paragraph 23; The CN-Celeb dataset ::: Collection pipeline]
STEP 4. Active speaker verification. As in BIBREF14, an active speaker verification system was employed to verify if the speech was really spoken by the target person. This is necessary as it is possible that the target person appears in the video but the speech is from other persons. We used the SyncNet model BIBREF19 as in BIBREF14 to perform the task. This model was trained to detect if a stream of mouth movement and a stream of speech are synchronized. In our implementation, the stream of mouth movement was derived from the face stream produced by the MOSSE system.

[Paragraph 24; The CN-Celeb dataset ::: Collection pipeline]
STEP 5. Double check by speaker recognition.

[Paragraph 25; The CN-Celeb dataset ::: Collection pipeline]
Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog. A possible reason is that the video content of these genres may change dramatically in time, which leads to unreliable estimation for the stream of the mouth movement, hence unreliable synchronization detection. In order to improve the robustness of the active speaker verification in complex genres, we introduced a double check procedure based on speaker recognition. The idea is simple: whenever the speaker recognition system states a very low confidence for the target speaker, the segment will be discarded even if the confidence from SyncNet is high; vice versa, if the speaker recognition system states a very high confidence, the segment will be retained. We used an off-the-shelf speaker recognition system BIBREF20 to perform this double check. In our study, this double check improved the recall rate by 30% absolutely.

[Paragraph 26; The CN-Celeb dataset ::: Collection pipeline]
STEP 6. Human check.

[Paragraph 27; The CN-Celeb dataset ::: Collection pipeline]
The segments produced by the above automated pipeline were finally checked by human. According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour. As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.

[Paragraph 28; Experiments on speaker recognition]
In this section, we present a series of experiments on speaker recognition using VoxCeleb and CN-Celeb, to compare the complexity of the two datasets.

[Paragraph 29; Experiments on speaker recognition ::: Data]
VoxCeleb: The entire dataset involves two parts: VoxCeleb1 and VoxCeleb2. We used SITW BIBREF21, a subset of VoxCeleb1 as the evaluation set. The rest of VoxCeleb1 was merged with VoxCeleb2 to form the training set (simply denoted by VoxCeleb). The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval. Core set within SITW).

[Paragraph 30; Experiments on speaker recognition ::: Data]
CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.

[Paragraph 31; Experiments on speaker recognition ::: Settings]
Two state-of-the-art baseline systems were built following the Kaldi SITW recipe BIBREF22: an i-vector system BIBREF3 and an x-vector system BIBREF10.

[Paragraph 32; Experiments on speaker recognition ::: Settings]
For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives. We also applied the cepstral mean normalization (CMN) and the energy-based voice active detection (VAD). The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400. LDA was applied to reduce the dimensionality of the i-vectors to 150. The PLDA model was used for scoring BIBREF4.

[Paragraph 33; Experiments on speaker recognition ::: Settings]
For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN). The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}. The statistic pooling layer computed the mean and standard deviation of the frame-level features from a speech segment. The size of the output layer was consistent with the number of speakers in the training set. Once trained, the activations of the penultimate hidden layer were read out as x-vectors. In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set. Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials. Refer to BIBREF10 for more details.

[Paragraph 34; Experiments on speaker recognition ::: Basic results]
We first present the basic results evaluated on SITW and CN-Celeb(E). Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set. Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E). For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively. These numbers are similar to the statistics of CN-Celeb(E).

[Paragraph 35; Experiments on speaker recognition ::: Basic results]
The results in terms of the equal error rate (EER) are reported in Table TABREF24. It can be observed that for both the i-vector system and the x-vector system, the performance on CN-Celeb(E) is much worse than the performance on SITW and SITW(S). This indicates that there is big difference between these two datasets. From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW).

[Paragraph 36; Experiments on speaker recognition ::: Further comparison]
To further compare CN-Celeb and VoxCeleb in a quantitative way, we built systems based on CN-Celeb and VoxCeleb, respectively. For a fair comparison, we randomly sampled 800 speakers from VoxCeleb and built a new dataset VoxCeleb(L) whose size is comparable to CN-Celeb(T). This data set was used for back-end (LDA-PLDA) training.

[Paragraph 37; Experiments on speaker recognition ::: Further comparison]
The experimental results are shown in Table TABREF26. Note that the performance of all the comparative experiments show the same trend with the i-vector system and the x-vector system, we therefore only analyze the i-vector results.

[Paragraph 38; Experiments on speaker recognition ::: Further comparison]
Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row). This is understandable as VoxCeleb and SITW(S) were collected from the same source. For the pure CN-Celeb system (2nd row), although CN-Celeb(T) and CN-Celeb(E) are from the same source, the performance is still poor (14.24%). More importantly, with re-training the back-end model with VoxCeleb(L) (4th row), the performance on SITW becomes better than the same-source result on CN-Celeb(E) (11.34% vs 14.24%). All these results reconfirmed the significant difference between the two datasets, and indicates that CN-Celeb is more challenging than VoxCeleb.


```

### Previous prose notebook

```text
[Overview]
- CN-Celeb specially focuses on Chinese celebrities, and contains more than $130,000$ utterances from $1,000$ persons.
- We intentionally collected data from 11 genres, including entertainment, interview, singing, play, movie, vlog, live broadcast, speech, drama, recitation and advertisement.
- The speech of a particular speaker may be in more than 5 genres.
- Recently, researchers set an ambitious goal of conducting speaker recognition in unconstrained conditions where the variations on ambient, channel and emotion could be arbitrary.
- In this paper, we present CN-Celeb, a large-scale speaker recognition dataset collected `in the wild'.
- Experiments conducted with two state-of-the-art speaker recognition approaches (i-vector and x-vector) show that the performance on CN-Celeb is far inferior to the one obtained on VoxCeleb, a widely used speaker recognition dataset.
- Our database is free for researchers and can be downloaded from this http URL.
- Speaker recognition including identification and verification, aims to recognize claimed identities of speakers.
- After decades of research, performance of speaker recognition systems has been vastly improved, and the technique has been deployed to a wide range of practical applications.
- Nevertheless, the present speaker recognition approaches are still far from reliable in unconstrained conditions where uncertainties within the speech recordings could be arbitrary.
- Researchers have devoted much effort to address the difficulties in unconstrained conditions.
- Early methods are based on probabilistic models that treat these uncertainties as an additive Gaussian noise.
- The success of DNN-based methods, however, largely relies on a large amount of data, in particular data that involve the true complexity in unconstrained conditions.
- To address this shortage in datasets, researchers have started to collect data `in the wild'.
- The utterances were collected from open-source media using a fully automated pipeline based on computer vision techniques, in particular face detection, tracking and recognition, plus video-audio synchronization.
- The automated pipeline is almost costless, and thus greatly improves the efficiency of data collection.
- In this paper, we re-implement the automated pipeline of VoxCeleb and collect a new large-scale speaker dataset, named CN-Celeb.
- As a comparison, most of the utterances in VoxCeleb were extracted from interview videos.
- The diversity in genres makes our database more representative for the true scenarios in unconstrained conditions, but also more challenging.
- CN-Celeb is not fully automated, but involves human check.
- We found that more complex the genre is, more errors the automated pipeline tends to produce.
[Data]
- In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.
- Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.
- We manually selected $1,000$ Chinese celebrities as our target speakers.
- Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.
- The downloaded videos were manually examined and were categorized into the 11 genres.
- The original purpose of the CN-Celeb dataset is to investigate the true difficulties of speaker recognition techniques in unconstrained conditions, and provide a resource for researchers to build prototype systems and evaluate the performance.
- Ideally, it can be used as a standalone data source, and can be also used with other datasets together, in particular VoxCeleb which is free and large.
- For this reason, CN-Celeb tries to be distinguished from but also complementary to VoxCeleb from the beginning of the design.
- Compared to VoxCeleb, CN-Celeb is a more complex dataset and more challenging for speaker recognition research.
- Most of the utterances involve real-world noise, including ambient noise, background babbling, music, cheers and laugh.
- A certain amount of utterances involve strong and overlapped background speakers, especially in the dram and movie genres.
- Most of speakers have different genres of utterances, which results in significant variation in speaking styles.
- The utterances of the same speaker may be recorded at different time and with different devices, leading to serious cross-time and cross-channel problems.
- Most of the utterances are short, which meets the scenarios of most real applications but leads to unreliable decision.
- CN-Celeb was collected following a two-stage strategy: firstly we used an automated pipeline to extract potential segments of the Person of Interest (POI), and then applied a human check to remove incorrect segments.
- The detailed steps of the collection process are summarized as follows.
- Region diversity was also taken into account so that variation in accent was covered.
- In order to specify that we were searching for POI names, the word `human' was added in the search queries.
```

### Prose target (1,014 stored tokens)

```text
[Data]
- In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.
- Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.
- We manually selected $1,000$ Chinese celebrities as our target speakers.
- Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.
- The downloaded videos were manually examined and were categorized into the 11 genres.
- Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.
- In our study, this double check improved the recall rate by 30% absolutely.
- According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.
- As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.
- The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.
- CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.
- For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.
- The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.
- LDA was applied to reduce the dimensionality of the i-vectors to 150.
- For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).
- The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.
- In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.
- Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.
- For a fair comparison, we randomly sampled 800 speakers from VoxCeleb and built a new dataset VoxCeleb(L) whose size is comparable to CN-Celeb(T).
- Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row).
- For the pure CN-Celeb system (2nd row), although CN-Celeb(T) and CN-Celeb(E) are from the same source, the performance is still poor (14.24%).
- More importantly, with re-training the back-end model with VoxCeleb(L) (4th row), the performance on SITW becomes better than the same-source result on CN-Celeb(E) (11.34% vs 14.24%).
[Results]
- Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).
- For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.
- We first present the basic results evaluated on SITW and CN-Celeb(E).
- Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.
- From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW).
```

### Previous JSON notebook

```json
{
  "data": [
    "In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.",
    "Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.",
    "We manually selected $1,000$ Chinese celebrities as our target speakers.",
    "Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.",
    "The downloaded videos were manually examined and were categorized into the 11 genres.",
    "The original purpose of the CN-Celeb dataset is to investigate the true difficulties of speaker recognition techniques in unconstrained conditions, and provide a resource for researchers to build prototype systems and evaluate the performance.",
    "Ideally, it can be used as a standalone data source, and can be also used with other datasets together, in particular VoxCeleb which is free and large.",
    "For this reason, CN-Celeb tries to be distinguished from but also complementary to VoxCeleb from the beginning of the design.",
    "Compared to VoxCeleb, CN-Celeb is a more complex dataset and more challenging for speaker recognition research.",
    "Most of the utterances involve real-world noise, including ambient noise, background babbling, music, cheers and laugh.",
    "A certain amount of utterances involve strong and overlapped background speakers, especially in the dram and movie genres.",
    "Most of speakers have different genres of utterances, which results in significant variation in speaking styles.",
    "The utterances of the same speaker may be recorded at different time and with different devices, leading to serious cross-time and cross-channel problems.",
    "Most of the utterances are short, which meets the scenarios of most real applications but leads to unreliable decision.",
    "CN-Celeb was collected following a two-stage strategy: firstly we used an automated pipeline to extract potential segments of the Person of Interest (POI), and then applied a human check to remove incorrect segments.",
    "The detailed steps of the collection process are summarized as follows.",
    "Region diversity was also taken into account so that variation in accent was covered.",
    "In order to specify that we were searching for POI names, the word `human' was added in the search queries."
  ],
  "overview": [
    "CN-Celeb specially focuses on Chinese celebrities, and contains more than $130,000$ utterances from $1,000$ persons.",
    "We intentionally collected data from 11 genres, including entertainment, interview, singing, play, movie, vlog, live broadcast, speech, drama, recitation and advertisement.",
    "The speech of a particular speaker may be in more than 5 genres.",
    "Recently, researchers set an ambitious goal of conducting speaker recognition in unconstrained conditions where the variations on ambient, channel and emotion could be arbitrary.",
    "In this paper, we present CN-Celeb, a large-scale speaker recognition dataset collected `in the wild'.",
    "Experiments conducted with two state-of-the-art speaker recognition approaches (i-vector and x-vector) show that the performance on CN-Celeb is far inferior to the one obtained on VoxCeleb, a widely used speaker recognition dataset.",
    "Our database is free for researchers and can be downloaded from this http URL.",
    "Speaker recognition including identification and verification, aims to recognize claimed identities of speakers.",
    "After decades of research, performance of speaker recognition systems has been vastly improved, and the technique has been deployed to a wide range of practical applications.",
    "Nevertheless, the present speaker recognition approaches are still far from reliable in unconstrained conditions where uncertainties within the speech recordings could be arbitrary.",
    "Researchers have devoted much effort to address the difficulties in unconstrained conditions.",
    "Early methods are based on probabilistic models that treat these uncertainties as an additive Gaussian noise.",
    "The success of DNN-based methods, however, largely relies on a large amount of data, in particular data that involve the true complexity in unconstrained conditions.",
    "To address this shortage in datasets, researchers have started to collect data `in the wild'.",
    "The utterances were collected from open-source media using a fully automated pipeline based on computer vision techniques, in particular face detection, tracking and recognition, plus video-audio synchronization.",
    "The automated pipeline is almost costless, and thus greatly improves the efficiency of data collection.",
    "In this paper, we re-implement the automated pipeline of VoxCeleb and collect a new large-scale speaker dataset, named CN-Celeb.",
    "As a comparison, most of the utterances in VoxCeleb were extracted from interview videos.",
    "The diversity in genres makes our database more representative for the true scenarios in unconstrained conditions, but also more challenging.",
    "CN-Celeb is not fully automated, but involves human check.",
    "We found that more complex the genre is, more errors the automated pipeline tends to produce."
  ]
}
```

### JSON target (996 stored tokens)

```json
{
  "data": [
    "In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.",
    "Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.",
    "We manually selected $1,000$ Chinese celebrities as our target speakers.",
    "Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.",
    "The downloaded videos were manually examined and were categorized into the 11 genres.",
    "Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.",
    "In our study, this double check improved the recall rate by 30% absolutely.",
    "According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.",
    "As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.",
    "The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.",
    "CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.",
    "For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.",
    "The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.",
    "LDA was applied to reduce the dimensionality of the i-vectors to 150.",
    "For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).",
    "The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.",
    "In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.",
    "Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.",
    "For a fair comparison, we randomly sampled 800 speakers from VoxCeleb and built a new dataset VoxCeleb(L) whose size is comparable to CN-Celeb(T).",
    "Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row).",
    "For the pure CN-Celeb system (2nd row), although CN-Celeb(T) and CN-Celeb(E) are from the same source, the performance is still poor (14.24%).",
    "More importantly, with re-training the back-end model with VoxCeleb(L) (4th row), the performance on SITW becomes better than the same-source result on CN-Celeb(E) (11.34% vs 14.24%)."
  ],
  "results": [
    "Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).",
    "For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.",
    "We first present the basic results evaluated on SITW and CN-Celeb(E).",
    "Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.",
    "From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW)."
  ]
}
```

## 17. CN-CELEB: a challenging Chinese speaker recognition dataset, chunk 3

QASPER paper `1911.01799`

### Source chunk

```text
[Paragraph 39; Conclusions]
We introduced a free dataset CN-Celeb for speaker recognition research. The dataset contains more than $130k$ utterances from $1,000$ Chinese celebrities, and covers 11 different genres in real world. We compared CN-Celeb and VoxCeleb, a widely used dataset in speaker recognition, by setting up a series of experiments based on two state-of-the-art speaker recognition models. Experimental results demonstrated that CN-Celeb is significantly different from VoxCeleb, and it is more challenging for speaker recognition research. The EER performance we obtained in this paper suggests that in unconstrained conditions, the performance of the current speaker recognition techniques might be much worse than it was thought.
```

### Previous prose notebook

```text
[Data]
- In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.
- Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.
- We manually selected $1,000$ Chinese celebrities as our target speakers.
- Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.
- The downloaded videos were manually examined and were categorized into the 11 genres.
- Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.
- In our study, this double check improved the recall rate by 30% absolutely.
- According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.
- As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.
- The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.
- CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.
- For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.
- The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.
- LDA was applied to reduce the dimensionality of the i-vectors to 150.
- For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).
- The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.
- In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.
- Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.
- For a fair comparison, we randomly sampled 800 speakers from VoxCeleb and built a new dataset VoxCeleb(L) whose size is comparable to CN-Celeb(T).
- Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row).
- For the pure CN-Celeb system (2nd row), although CN-Celeb(T) and CN-Celeb(E) are from the same source, the performance is still poor (14.24%).
- More importantly, with re-training the back-end model with VoxCeleb(L) (4th row), the performance on SITW becomes better than the same-source result on CN-Celeb(E) (11.34% vs 14.24%).
[Results]
- Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).
- For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.
- We first present the basic results evaluated on SITW and CN-Celeb(E).
- Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.
- From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW).
```

### Prose target (1,020 stored tokens)

```text
[Data]
- In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.
- Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.
- We manually selected $1,000$ Chinese celebrities as our target speakers.
- Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.
- The downloaded videos were manually examined and were categorized into the 11 genres.
- Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.
- In our study, this double check improved the recall rate by 30% absolutely.
- According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.
- As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.
- The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.
- CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.
- For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.
- The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.
- LDA was applied to reduce the dimensionality of the i-vectors to 150.
- For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).
- The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.
- In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.
- Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.
- Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row).
[Results]
- Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).
- For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.
- The dataset contains more than $130k$ utterances from $1,000$ Chinese celebrities, and covers 11 different genres in real world.
- The EER performance we obtained in this paper suggests that in unconstrained conditions, the performance of the current speaker recognition techniques might be much worse than it was thought.
- We first present the basic results evaluated on SITW and CN-Celeb(E).
- Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.
- From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW).
- We introduced a free dataset CN-Celeb for speaker recognition research.
- We compared CN-Celeb and VoxCeleb, a widely used dataset in speaker recognition, by setting up a series of experiments based on two state-of-the-art speaker recognition models.
- Experimental results demonstrated that CN-Celeb is significantly different from VoxCeleb, and it is more challenging for speaker recognition research.
```

### Previous JSON notebook

```json
{
  "data": [
    "In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.",
    "Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.",
    "We manually selected $1,000$ Chinese celebrities as our target speakers.",
    "Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.",
    "The downloaded videos were manually examined and were categorized into the 11 genres.",
    "Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.",
    "In our study, this double check improved the recall rate by 30% absolutely.",
    "According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.",
    "As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.",
    "The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.",
    "CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.",
    "For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.",
    "The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.",
    "LDA was applied to reduce the dimensionality of the i-vectors to 150.",
    "For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).",
    "The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.",
    "In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.",
    "Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.",
    "For a fair comparison, we randomly sampled 800 speakers from VoxCeleb and built a new dataset VoxCeleb(L) whose size is comparable to CN-Celeb(T).",
    "Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row).",
    "For the pure CN-Celeb system (2nd row), although CN-Celeb(T) and CN-Celeb(E) are from the same source, the performance is still poor (14.24%).",
    "More importantly, with re-training the back-end model with VoxCeleb(L) (4th row), the performance on SITW becomes better than the same-source result on CN-Celeb(E) (11.34% vs 14.24%)."
  ],
  "results": [
    "Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).",
    "For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.",
    "We first present the basic results evaluated on SITW and CN-Celeb(E).",
    "Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.",
    "From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW)."
  ]
}
```

### JSON target (1,000 stored tokens)

```json
{
  "data": [
    "In summary, CN-Celeb contains over $130,000$ utterances from $1,000$ Chinese celebrities.",
    "Especially, we introduced a new face-speaker double check step that fused the information from both the image and speech signals to increase the recall rate while maintaining the precision.",
    "We manually selected $1,000$ Chinese celebrities as our target speakers.",
    "Pictures and videos of the $1,000$ POIs were downloaded from the data source (https://www.bilibili.com/) by searching for the names of the persons.",
    "The downloaded videos were manually examined and were categorized into the 11 genres.",
    "Although SyncNet worked well for videos in simple genres, it failed for videos of complex genres such as movie and vlog.",
    "In our study, this double check improved the recall rate by 30% absolutely.",
    "According to our experience, this human check is rather efficient: one could check 1 hour of speech in 1 hour.",
    "As a comparison, if we do not apply the automated pre-selection, checking 1 hour of speech requires 4 hours.",
    "The training set involves $1,236,567$ utterances from $7,185$ speakers, and the evaluation set involves $6,445$ utterances from 299 speakers (precisely, this is the Eval.",
    "CN-Celeb: The entire dataset was split into two parts: the first part CN-Celeb(T) involves $111,260$ utterances from 800 speakers and was used as the training set; the second part CN-Celeb(E) involves $18,849$ utterances from 200 speakers and was used as the evaluation set.",
    "For the i-vector system, the acoustic feature involved 24-dimensional MFCCs plus the log energy, augmented by the first- and second-order derivatives.",
    "The universal background model (UBM) consisted of $2,048$ Gaussian components, and the dimensionality of the i-vector space was 400.",
    "LDA was applied to reduce the dimensionality of the i-vectors to 150.",
    "For the x-vector system, the feature-learning component was a 5-layer time-delay neural network (TDNN).",
    "The slicing parameters for the five time-delay layers were: {$t$-2, $t$-1, $t$, $t$+1, $t$+2}, {$t$-2, $t$, $t$+2}, {$t$-3, $t$, $t$+3}, {$t$}, {$t$}.",
    "In our experiments, the dimension of the x-vectors trained on VoxCeleb was set to 512, while for CN-Celeb, it was set to 256, considering the less number of speakers in the training set.",
    "Afterwards, the x-vectors were projected to 150-dimensional vectors by LDA, and finally the PLDA model was employed to score the trials.",
    "Firstly, it can be seen that the system trained purely on VoxCeleb obtained good performance on SITW(S) (1st row)."
  ],
  "results": [
    "Note that for SITW, the averaged length of the utterances is more than 80 seconds, while this number is about 8 seconds for CN-Celeb(E).",
    "For a better comparison, we resegmented the data of SITW and created a new dataset denoted by SITW(S), where the averaged lengths of the enrollment and test utterances are 28 and 8 seconds, respectively.",
    "The dataset contains more than $130k$ utterances from $1,000$ Chinese celebrities, and covers 11 different genres in real world.",
    "The EER performance we obtained in this paper suggests that in unconstrained conditions, the performance of the current speaker recognition techniques might be much worse than it was thought.",
    "We first present the basic results evaluated on SITW and CN-Celeb(E).",
    "Both the front-end (i-vector or x-vector models) and back-end (LDA-PLDA) models were trained with the VoxCeleb training set.",
    "From another perspective, it demonstrates that the model trained with VoxCeleb does not generalize well, although it has achieved reasonable performance on data from a similar source (SITW).",
    "We introduced a free dataset CN-Celeb for speaker recognition research.",
    "We compared CN-Celeb and VoxCeleb, a widely used dataset in speaker recognition, by setting up a series of experiments based on two state-of-the-art speaker recognition models.",
    "Experimental results demonstrated that CN-Celeb is significantly different from VoxCeleb, and it is more challenging for speaker recognition research."
  ]
}
```

## 18. GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception, chunk 1

QASPER paper `1912.03184`

### Source chunk

```text
Title: GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception

Abstract: Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression. Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods. We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline. We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing. Finally, we develop a baseline for the task of automatic prediction of structures and discuss results. The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.

[Paragraph 0; Introduction]
Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise. Emotion analysis has been applied to a variety of tasks including large scale social media mining BIBREF0, literature analysis BIBREF1, BIBREF2, lyrics and music analysis BIBREF3, BIBREF4, and the analysis of the development of emotions over time BIBREF5.

[Paragraph 1; Introduction]
There are at least two types of questions which cannot yet be answered by these emotion analysis systems. Firstly, such systems do not often explicitly model the perspective of understanding the written discourse (reader, writer, or the text's point of view). For example, the headline “Djokovic happy to carry on cruising” BIBREF6 contains an explicit mention of joy carried by the word “happy”. However, it may evoke different emotions in a reader (e. g., the reader is a supporter of Roger Federer), and the same applies to the author of the headline. To the best of our knowledge, only one work takes this point into consideration BIBREF7. Secondly, the structure that can be associated with the emotion description in text is not uncovered. Questions like: “Who feels a particular emotion?” or “What causes that emotion?” still remain unaddressed. There has been almost no work in this direction, with only few exceptions in English BIBREF8, BIBREF9 and Mandarin BIBREF10, BIBREF11.

[Paragraph 2; Introduction]
With this work, we argue that emotion analysis would benefit from a more fine-grained analysis that considers the full structure of an emotion, similar to the research in aspect-based sentiment analysis BIBREF12, BIBREF13, BIBREF14, BIBREF15.

[Paragraph 3; Introduction]
Consider the headline: “A couple infuriated officials by landing their helicopter in the middle of a nature reserve” BIBREF16 depicted on Figure FIGREF1. One could mark “officials” as the experiencer, “a couple” as the target, and “landing their helicopter in the middle of a nature reserve” as the cause of anger. Now let us imagine that the headline starts with “A cheerful couple” instead of “A couple”. A simple approach to emotion detection based on cue words will capture that this sentence contains descriptions of anger (“infuriated”) and joy (“cheerful”). It would, however, fail in attributing correct roles to the couple and the officials, thus, the distinction between their emotion experiences would remain hidden from us.

[Paragraph 4; Introduction]
In this study, we focus on an annotation task with the goal of developing a dataset that would enable addressing the issues raised above. Specifically, we introduce the corpus GoodNewsEveryone, a novel dataset of news English headlines collected from 82 different sources analyzed in the Media Bias Chart BIBREF17 annotated for emotion class, emotion intensity, semantic roles (experiencer, cause, target, cue), and reader perspective. We use semantic roles, since identifying who feels what and why is essentially a semantic role labeling task BIBREF18. The roles we consider are a subset of those defined for the semantic frame for “Emotion” in FrameNet BIBREF19.

[Paragraph 5; Introduction]
We focus on news headlines due to their brevity and density of contained information. Headlines often appeal to a reader's emotions, and hence are a potential good source for emotion analysis. In addition, news headlines are easy-to-obtain data across many languages, void of data privacy issues associated with social media and microblogging.

[Paragraph 6; Introduction]
Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting. We provide our annotations at http://www.romanklinger.de/data-sets/GoodNewsEveryone.zip.

[Paragraph 7; Related Work]
Our annotation is built upon different tasks and inspired by different existing resources, therefore it combines approaches from each of those. In what follows, we look at related work on each task and specify how it relates to our new corpus.

[Paragraph 8; Related Work ::: Emotion Classification]
Emotion classification deals with mapping words, sentences, or documents to a set of emotions following psychological models such as those proposed by Ekman1992 (anger, disgust, fear, joy, sadness and surprise) or Plutchik2001; or continuous values of valence, arousal and dominance BIBREF20.

[Paragraph 9; Related Work ::: Emotion Classification]
One way to create annotated datasets is via expert annotation BIBREF21, BIBREF22, BIBREF23, BIBREF24, BIBREF7. The creators of the ISEAR dataset make use of self-reporting instead, where subjects are asked to describe situations associated with a specific emotion BIBREF25. Crowdsourcing is another popular way to acquire human judgments BIBREF26, BIBREF9, BIBREF9, BIBREF27, BIBREF28. Another recent dataset for emotion recognition reproduces the ISEAR dataset in a crowdsourcing setting for both English and German BIBREF29. Lastly, social network platforms play a central role in data acquisition with distant supervision, because they provide a cheap way to obtain large amounts of noisy data BIBREF26, BIBREF9, BIBREF30, BIBREF31. Table TABREF3 shows an overview of resources. More details could be found in Bostan2018.

[Paragraph 10; Related Work ::: Emotion Intensity]
In emotion intensity prediction, the term intensity refers to the degree an emotion is experienced. For this task, there are only a few datasets available. To our knowledge, the first dataset annotated for emotion intensity is by Aman2007, who ask experts for ratings, followed by the datasets released for the EmoInt shared tasks BIBREF32, BIBREF28, both annotated via crowdsourcing through the best-worst scaling. The annotation task can also be formalized as a classification task, similarly to the emotion classification task, where the goal would be to map some textual input to a class from a set of predefined classes of emotion intensity categories. This approach is used by Aman2007, where they annotate high, moderate, and low.

[Paragraph 11; Related Work ::: Cue or Trigger Words]
The task of finding a function that segments a textual input and finds the span indicating an emotion category is less researched. Cue or trigger words detection could also be formulated as an emotion classification task for which the set of classes to be predicted is extended to cover other emotion categories with cues. First work that annotated cues was done manually by one expert and three annotators on the domain of blog posts BIBREF21. Mohammad2014 annotates the cues of emotions in a corpus of $4,058$ electoral tweets from US via crowdsourcing. Similar in annotation procedure, Yan2016emocues curate a corpus of 15,553 tweets and annotate it with 28 emotion categories, valence, arousal, and cues.

[Paragraph 12; Related Work ::: Cue or Trigger Words]
To the best of our knowledge, there is only one work BIBREF8 that leverages the annotations for cues and considers the task of emotion detection where the exact spans that represent the cues need to be predicted.


```

### Previous prose notebook

```text

```

### Prose target (584 stored tokens)

```text
[Overview]
- We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.
- Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.
- Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.
- Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.
- We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.
- Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.
- The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.
- Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.
- There are at least two types of questions which cannot yet be answered by these emotion analysis systems.
- Firstly, such systems do not often explicitly model the perspective of understanding the written discourse (reader, writer, or the text's point of view).
- Secondly, the structure that can be associated with the emotion description in text is not uncovered.
- Questions like: “Who feels a particular emotion?” or “What causes that emotion?” still remain unaddressed.
- One could mark “officials” as the experiencer, “a couple” as the target, and “landing their helicopter in the middle of a nature reserve” as the cause of anger.
- Now let us imagine that the headline starts with “A cheerful couple” instead of “A couple”.
- A simple approach to emotion detection based on cue words will capture that this sentence contains descriptions of anger (“infuriated”) and joy (“cheerful”).
- In this study, we focus on an annotation task with the goal of developing a dataset that would enable addressing the issues raised above.
- We focus on news headlines due to their brevity and density of contained information.
- Headlines often appeal to a reader's emotions, and hence are a potential good source for emotion analysis.
- In addition, news headlines are easy-to-obtain data across many languages, void of data privacy issues associated with social media and microblogging.
```

### Previous JSON notebook

```json
{}
```

### JSON target (569 stored tokens)

```json
{
  "overview": [
    "We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.",
    "Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.",
    "Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.",
    "Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.",
    "We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.",
    "Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.",
    "The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.",
    "Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.",
    "There are at least two types of questions which cannot yet be answered by these emotion analysis systems.",
    "Firstly, such systems do not often explicitly model the perspective of understanding the written discourse (reader, writer, or the text's point of view).",
    "Secondly, the structure that can be associated with the emotion description in text is not uncovered.",
    "Questions like: “Who feels a particular emotion?” or “What causes that emotion?” still remain unaddressed.",
    "One could mark “officials” as the experiencer, “a couple” as the target, and “landing their helicopter in the middle of a nature reserve” as the cause of anger.",
    "Now let us imagine that the headline starts with “A cheerful couple” instead of “A couple”.",
    "A simple approach to emotion detection based on cue words will capture that this sentence contains descriptions of anger (“infuriated”) and joy (“cheerful”).",
    "In this study, we focus on an annotation task with the goal of developing a dataset that would enable addressing the issues raised above.",
    "We focus on news headlines due to their brevity and density of contained information.",
    "Headlines often appeal to a reader's emotions, and hence are a potential good source for emotion analysis.",
    "In addition, news headlines are easy-to-obtain data across many languages, void of data privacy issues associated with social media and microblogging."
  ]
}
```

## 19. GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception, chunk 2

QASPER paper `1912.03184`

### Source chunk

```text
[Paragraph 13; Related Work ::: Emotion Cause Detection]
Detecting the cause of an expressed emotion in text received relatively little attention, compared to emotion detection. There are only few works on English that focus on creating resources to tackle this task BIBREF23, BIBREF9, BIBREF8, BIBREF33. The task can be formulated in different ways. One is to define a closed set of potential causes after annotation. Then, cause detection is a classification task BIBREF9. Another setting is to find the cause in the text. This is formulated as segmentation or clause classification BIBREF23, BIBREF8. Finding the cause of an emotion is widely researched on Mandarin in both resource creation and methods. Early works build on rule-based systems BIBREF34, BIBREF35, BIBREF36 which examine correlations between emotions and cause events in terms of linguistic cues. The works that follow up focus on both methods and corpus construction, showing large improvements over the early works BIBREF37, BIBREF38, BIBREF33, BIBREF39, BIBREF40, BIBREF41, BIBREF42, BIBREF43, BIBREF11. The most recent work on cause extraction is being done on Mandarin and formulates the task jointly with emotion detection BIBREF10, BIBREF44, BIBREF45. With the exception of Mohammad2014 who is annotating via crowdsourcing, all other datasets are manually labeled, usually by using the W3C Emotion Markup Language.

[Paragraph 14; Related Work ::: Semantic Role Labeling of Emotions]
Semantic role labeling in the context of emotion analysis deals with extracting who feels (experiencer) which emotion (cue, class), towards whom the emotion is expressed (target), and what is the event that caused the emotion (stimulus). The relations are defined akin to FrameNet's Emotion frame BIBREF19.

[Paragraph 15; Related Work ::: Semantic Role Labeling of Emotions]
There are two works that work on annotation of semantic roles in the context of emotion. Firstly, Mohammad2014 annotate a dataset of $4,058$ tweets via crowdsourcing. The tweets were published before the U.S. presidential elections in 2012. The semantic roles considered are the experiencer, the stimulus, and the target. However, in the case of tweets, the experiencer is mostly the author of the tweet. Secondly, Kim2018 annotate and release REMAN (Relational EMotion ANnotation), a corpus of $1,720$ paragraphs based on Project Gutenberg. REMAN was manually annotated for spans which correspond to emotion cues and entities/events in the roles of experiencers, targets, and causes of the emotion. They also provide baseline results for the automatic prediction of these structures and show that their models benefit from joint modeling of emotions with its roles in all subtasks. Our work follows in motivation Kim2018 and in procedure Mohammad2014.

[Paragraph 16; Related Work ::: Reader vs. Writer vs. Text Perspective]
Studying the impact of different annotation perspectives is another little explored area. There are few exceptions in sentiment analysis which investigate the relation between sentiment of a blog post and the sentiment of their comments BIBREF46 or model the emotion of a news reader jointly with the emotion of a comment writer BIBREF47.

[Paragraph 17; Related Work ::: Reader vs. Writer vs. Text Perspective]
Fewer works exist in the context of emotion analysis. 5286061 deal with writer's and reader's emotions on online blogs and find that positive reader emotions tend to be linked to positive writer emotions. Buechel2017b and buechel-hahn-2017-emobank look into the effects of different perspectives on annotation quality and find that the reader perspective yields better inter-annotator agreement values.

[Paragraph 18; Data Collection & Annotation]
We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.

[Paragraph 19; Data Collection & Annotation]
The headlines are then annotated via crowdsourcing in two phases by three annotators in the first phase and by five annotators in the second phase. As a last step, the annotations are adjudicated to form the gold standard. We describe each step in detail below.

[Paragraph 20; Data Collection & Annotation ::: Collecting Headlines]
The first step consists of retrieving news headlines from the news publishers. We further retrieve content related to a news item from social media: tweets mentioning the headlines together with replies and Reddit posts that link to the headlines. We use this additional information for subsampling described later.

[Paragraph 21; Data Collection & Annotation ::: Collecting Headlines]
We manually select all news sources available as RSS feeds (82 out of 124) from the Media Bias Chart BIBREF48, a project that analyzes reliability (from original fact reporting to containing inaccurate/fabricated information) and political bias (from most extreme left to most extreme right) of U.S. news sources.

[Paragraph 22; Data Collection & Annotation ::: Collecting Headlines]
Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019. Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline. In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.

[Paragraph 23; Data Collection & Annotation ::: Collecting Headlines]
The last step in the pipeline is aquiring the top (“hot”) submissions in the /r/news, /r/worldnews subreddits, and their metadata, including the number of up and downvotes, upvote ratio, number of comments, and comments themselves.

[Paragraph 24; Data Collection & Annotation ::: Filtering & Postprocessing]
We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”. We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.

[Paragraph 25; Data Collection & Annotation ::: Sampling Headlines]
We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media. Table TABREF16 shows how many headlines are selected by each sampling method in relation to the most dominant emotion (see Section SECREF25).

[Paragraph 26; Data Collection & Annotation ::: Sampling Headlines ::: Random Sampling.]
The goal of the first sampling method is to collect a random sample of headlines that is representative and not biased towards any source or content type. Note that the sample produced using this strategy might not be as rich with emotional content as the other samples.

[Paragraph 27; Data Collection & Annotation ::: Sampling Headlines ::: Sampling via NRC.]
For the second sampling strategy we hypothesize that headlines containing emotionally charged words are also likely to contain the structures we aim to annotate. This strategy selects headlines whose words are in the NRC dictionary BIBREF49.

[Paragraph 28; Data Collection & Annotation ::: Sampling Headlines ::: Sampling Entities.]
We further hypothesize that headlines that mention named entities may also contain experiencers or targets of emotions, and therefore, they are likely to present a complete emotion structure. This sampling method yields headlines that contain at least one entity name, according to the recognition from spaCy that is trained on OntoNotes 5 and on Wikipedia corpus. We consider organization names, persons, nationalities, religious, political groups, buildings, countries, and other locations.

[Paragraph 29; Data Collection & Annotation ::: Sampling Headlines ::: Sampling based on Reddit & Twitter.]
The last sampling strategy involves our Twitter and Reddit metadata. This enables us to select and sample headlines based on their impact on social media (under the assumption that this correlates with emotion connotation of the headline). This strategy chooses them equally from the most favorited tweets, most retweeted headlines on Twitter, most replied to tweets on Twitter, as well as most upvoted and most commented on posts on Reddit.

[Paragraph 30; Data Collection & Annotation ::: Annotation Procedure]
Using these sampling and filtering methods, we select $9,932$ headlines. Next, we set up two questionnaires (see Table TABREF17) for the two annotation phases that we describe below. We use Figure Eight.


```

### Previous prose notebook

```text
[Overview]
- We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.
- Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.
- Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.
- Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.
- We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.
- Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.
- The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.
- Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.
- There are at least two types of questions which cannot yet be answered by these emotion analysis systems.
- Firstly, such systems do not often explicitly model the perspective of understanding the written discourse (reader, writer, or the text's point of view).
- Secondly, the structure that can be associated with the emotion description in text is not uncovered.
- Questions like: “Who feels a particular emotion?” or “What causes that emotion?” still remain unaddressed.
- One could mark “officials” as the experiencer, “a couple” as the target, and “landing their helicopter in the middle of a nature reserve” as the cause of anger.
- Now let us imagine that the headline starts with “A cheerful couple” instead of “A couple”.
- A simple approach to emotion detection based on cue words will capture that this sentence contains descriptions of anger (“infuriated”) and joy (“cheerful”).
- In this study, we focus on an annotation task with the goal of developing a dataset that would enable addressing the issues raised above.
- We focus on news headlines due to their brevity and density of contained information.
- Headlines often appeal to a reader's emotions, and hence are a potential good source for emotion analysis.
- In addition, news headlines are easy-to-obtain data across many languages, void of data privacy issues associated with social media and microblogging.
```

### Prose target (1,017 stored tokens)

```text
[Overview]
- We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.
- Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.
- Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.
- Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.
- We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.
- Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.
- The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.
- Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.
- There are at least two types of questions which cannot yet be answered by these emotion analysis systems.
- Secondly, the structure that can be associated with the emotion description in text is not uncovered.
[Data]
- We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.
- Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.
- Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.
- In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.
- We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.
- We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.
- We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.
- Using these sampling and filtering methods, we select $9,932$ headlines.
- The headlines are then annotated via crowdsourcing in two phases by three annotators in the first phase and by five annotators in the second phase.
- As a last step, the annotations are adjudicated to form the gold standard.
- The first step consists of retrieving news headlines from the news publishers.
- We further retrieve content related to a news item from social media: tweets mentioning the headlines together with replies and Reddit posts that link to the headlines.
- We use this additional information for subsampling described later.
- The last step in the pipeline is aquiring the top (“hot”) submissions in the /r/news, /r/worldnews subreddits, and their metadata, including the number of up and downvotes, upvote ratio, number of comments, and comments themselves.
- The goal of the first sampling method is to collect a random sample of headlines that is representative and not biased towards any source or content type.
- Note that the sample produced using this strategy might not be as rich with emotional content as the other samples.
- For the second sampling strategy we hypothesize that headlines containing emotionally charged words are also likely to contain the structures we aim to annotate.
- We further hypothesize that headlines that mention named entities may also contain experiencers or targets of emotions, and therefore, they are likely to present a complete emotion structure.
- We consider organization names, persons, nationalities, religious, political groups, buildings, countries, and other locations.
- The last sampling strategy involves our Twitter and Reddit metadata.
```

### Previous JSON notebook

```json
{
  "overview": [
    "We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.",
    "Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.",
    "Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.",
    "Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.",
    "We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.",
    "Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.",
    "The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.",
    "Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.",
    "There are at least two types of questions which cannot yet be answered by these emotion analysis systems.",
    "Firstly, such systems do not often explicitly model the perspective of understanding the written discourse (reader, writer, or the text's point of view).",
    "Secondly, the structure that can be associated with the emotion description in text is not uncovered.",
    "Questions like: “Who feels a particular emotion?” or “What causes that emotion?” still remain unaddressed.",
    "One could mark “officials” as the experiencer, “a couple” as the target, and “landing their helicopter in the middle of a nature reserve” as the cause of anger.",
    "Now let us imagine that the headline starts with “A cheerful couple” instead of “A couple”.",
    "A simple approach to emotion detection based on cue words will capture that this sentence contains descriptions of anger (“infuriated”) and joy (“cheerful”).",
    "In this study, we focus on an annotation task with the goal of developing a dataset that would enable addressing the issues raised above.",
    "We focus on news headlines due to their brevity and density of contained information.",
    "Headlines often appeal to a reader's emotions, and hence are a potential good source for emotion analysis.",
    "In addition, news headlines are easy-to-obtain data across many languages, void of data privacy issues associated with social media and microblogging."
  ]
}
```

### JSON target (989 stored tokens)

```json
{
  "data": [
    "We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.",
    "Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.",
    "Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.",
    "In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.",
    "We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.",
    "We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.",
    "We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.",
    "Using these sampling and filtering methods, we select $9,932$ headlines.",
    "The headlines are then annotated via crowdsourcing in two phases by three annotators in the first phase and by five annotators in the second phase.",
    "As a last step, the annotations are adjudicated to form the gold standard.",
    "The first step consists of retrieving news headlines from the news publishers.",
    "We further retrieve content related to a news item from social media: tweets mentioning the headlines together with replies and Reddit posts that link to the headlines.",
    "We use this additional information for subsampling described later.",
    "The last step in the pipeline is aquiring the top (“hot”) submissions in the /r/news, /r/worldnews subreddits, and their metadata, including the number of up and downvotes, upvote ratio, number of comments, and comments themselves.",
    "The goal of the first sampling method is to collect a random sample of headlines that is representative and not biased towards any source or content type.",
    "Note that the sample produced using this strategy might not be as rich with emotional content as the other samples.",
    "For the second sampling strategy we hypothesize that headlines containing emotionally charged words are also likely to contain the structures we aim to annotate.",
    "We further hypothesize that headlines that mention named entities may also contain experiencers or targets of emotions, and therefore, they are likely to present a complete emotion structure.",
    "We consider organization names, persons, nationalities, religious, political groups, buildings, countries, and other locations.",
    "The last sampling strategy involves our Twitter and Reddit metadata."
  ],
  "overview": [
    "We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.",
    "Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.",
    "Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.",
    "Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.",
    "We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.",
    "Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.",
    "The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.",
    "Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.",
    "There are at least two types of questions which cannot yet be answered by these emotion analysis systems.",
    "Secondly, the structure that can be associated with the emotion description in text is not uncovered."
  ]
}
```

## 20. GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception, chunk 3

QASPER paper `1912.03184`

### Source chunk

```text
[Paragraph 31; Data Collection & Annotation ::: Annotation Procedure ::: Phase 1: Selecting Emotional Headlines]
The first questionnaire is meant to determine the dominant emotion of a headline, if that exists, and whether the headline triggers an emotion in a reader. We hypothesize that these two questions help us to retain only relevant headlines for the next, more expensive, annotation phase.

[Paragraph 32; Data Collection & Annotation ::: Annotation Procedure ::: Phase 1: Selecting Emotional Headlines]
During this phase, $9,932$ headlines were annotated by three annotators. The first question of the first phase (P1Q1) is: “Which emotion is most dominant in the given headline?” and annotators are provided a closed list of 15 emotion categories to which the category No emotion was added. The second question (P1Q2) aims to answer whether a given headline would stir up an emotion in most readers and the annotators are provided with only two possible answers (yes or no, see Table TABREF17 and Figure FIGREF1 for details).

[Paragraph 33; Data Collection & Annotation ::: Annotation Procedure ::: Phase 1: Selecting Emotional Headlines]
Our set of 15 emotion categories is an extended set over Plutchik's emotion classes and comprises anger, annoyance, disgust, fear, guilt, joy, love, pessimism, negative surprise, optimism, positive surprise, pride, sadness, shame, and trust. Such a diverse set of emotion labels is meant to provide a more fine-grained analysis and equip the annotators with a wider range of answer choices.

[Paragraph 34; Data Collection & Annotation ::: Annotation Procedure ::: Phase 2: Emotion and Role Annotation]
The annotations collected during the first phase are automatically ranked and the ranking is used to decide which headlines are further annotated in the second phase. Ranking consists of sorting by agreement on P1Q1, considering P1Q2 in the case of ties.

[Paragraph 35; Data Collection & Annotation ::: Annotation Procedure ::: Phase 2: Emotion and Role Annotation]
The top $5,000$ ranked headlines are annotated by five annotators for emotion class, intensity, reader emotion, and other emotions in case there is not only a dominant emotion. Along with these closed annotation tasks, the annotators are asked to answer several open questions, namely (1) who is the experiencer of the emotion (if mentioned), (2) what event triggered the annotated emotion (if mentioned), (3) if the emotion had a target, and (4) who or what is the target. The annotators are free to select multiple instances related to the dominant emotion by copy-paste into the answer field. For more details on the exact questions and example of answers, see Table TABREF17. Figure FIGREF1 shows a depiction of the procedure.

[Paragraph 36; Data Collection & Annotation ::: Annotation Procedure ::: Quality Control and Results]
To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations). Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.

[Paragraph 37; Data Collection & Annotation ::: Annotation Procedure ::: Quality Control and Results]
We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase. Annotators were required to pass 95%. The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.

[Paragraph 38; Data Collection & Annotation ::: Annotation Procedure ::: Quality Control and Results]
Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.

[Paragraph 39; Data Collection & Annotation ::: Annotation Procedure ::: Quality Control and Results]
After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority. If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.

[Paragraph 40; Data Collection & Annotation ::: Annotation Procedure ::: Quality Control and Results]
On average, 310 distinct annotators needed 15 seconds in the first phase. We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD). For the second phase, 331 distinct annotators needed on average $\approx $1:17 minutes to perform one judgment. Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).

[Paragraph 41; Data Collection & Annotation ::: Adjudication of Annotations]
In this section, we describe the adjudication process we undertook to create the gold dataset and the difficulties we faced in creating a gold set out of the collected annotations.

[Paragraph 42; Data Collection & Annotation ::: Adjudication of Annotations]
The first step was to discard obviously wrong annotations for open questions, such as annotations in other languages than English, or annotations of spans that were not part of the headline. In the next step, we incrementally apply a set of rules to the annotated instances in a one-or-nothing fashion. Specifically, we incrementally test each instance for a number of criteria in such a way that if at least one criteria is satisfied the instance is accepted and its adjudication is finalized. Instances that do not satisfy at least one criterium are adjudicated manually.

[Paragraph 43; Data Collection & Annotation ::: Adjudication of Annotations ::: Relative Majority Rule.]
This filter is applied to all questions regardless of their type. Effectively, whenever an entire annotation is agreed upon by at least two annotators, we use all parts of this annotation as the gold annotation. Given the headline depicted in Figure FIGREF1 with the following target role annotations by different annotators: “A couple”, “None”, “A couple”, “officials”, “their helicopter”. The resulting gold annotation is “A couple” and the adjudication process for the target ends.

[Paragraph 44; Data Collection & Annotation ::: Adjudication of Annotations ::: Most Common Subsequence Rule.]
This rule is only applied to open text questions. It takes the most common smallest string intersection of all annotations. In the headline above, the experiencer annotations “A couple”, “infuriated officials”, “officials”, “officials”, “infuriated officials” would lead to “officials”.

[Paragraph 45; Data Collection & Annotation ::: Adjudication of Annotations ::: Longest Common Subsequence Rule.]
This rule is only applied two different intersections are the most common (previous rule), and these two intersect. We then accept the longest common subsequence. Revisiting the example for deciding on the cause role with the annotations “by landing their helicopter in the nature reserve”, “by landing their helicopter”, “landing their helicopter in the nature reserve”, “a couple infuriated officials”, “infuriated” the adjudicated gold is “landing their helicopter in the nature reserve”.

[Paragraph 46; Data Collection & Annotation ::: Adjudication of Annotations ::: Longest Common Subsequence Rule.]
Table TABREF27 shows through examples of how each rule works and how many instances are “solved” by each adjudication rule.

[Paragraph 47; Data Collection & Annotation ::: Adjudication of Annotations ::: Noun Chunks]
For the role of experiencer, we accept only the most-common noun-chunk(s).

[Paragraph 48; Data Collection & Annotation ::: Adjudication of Annotations ::: Noun Chunks]
The annotations that are left after being processed by all the rules described above are being adjudicated manually by the authors of the paper. We show examples for all roles in Table TABREF29.

[Paragraph 49; Analysis ::: Inter-Annotator Agreement]
We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.

[Paragraph 50; Analysis ::: Inter-Annotator Agreement ::: Emotion]
We use Fleiss' Kappa ($\kappa $) to measure the inter-annotator agreement for closed questions BIBREF50, BIBREF51. In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits. Higher agreement correlates with lower entropy. As Table TABREF38 shows, the agreement on the question whether a headline is emotional or not obtains the highest agreement ($0.34$), followed by the question on intensity ($0.22$). The lowest agreement is on the question to find the most dominant emotion ($0.09$).

[Paragraph 51; Analysis ::: Inter-Annotator Agreement ::: Emotion]
All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion. This is reasonable, given that emotion annotation is an ambiguous, subjective, and difficult task. This aspect lead to the decision of not purely calculating a majority vote label but to consider the diversity in human interpretation of emotion categories and publish the annotations by all annotators.


```

### Previous prose notebook

```text
[Overview]
- We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.
- Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.
- Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.
- Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.
- We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.
- Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.
- The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.
- Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.
- There are at least two types of questions which cannot yet be answered by these emotion analysis systems.
- Secondly, the structure that can be associated with the emotion description in text is not uncovered.
[Data]
- We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.
- Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.
- Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.
- In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.
- We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.
- We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.
- We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.
- Using these sampling and filtering methods, we select $9,932$ headlines.
- The headlines are then annotated via crowdsourcing in two phases by three annotators in the first phase and by five annotators in the second phase.
- As a last step, the annotations are adjudicated to form the gold standard.
- The first step consists of retrieving news headlines from the news publishers.
- We further retrieve content related to a news item from social media: tweets mentioning the headlines together with replies and Reddit posts that link to the headlines.
- We use this additional information for subsampling described later.
- The last step in the pipeline is aquiring the top (“hot”) submissions in the /r/news, /r/worldnews subreddits, and their metadata, including the number of up and downvotes, upvote ratio, number of comments, and comments themselves.
- The goal of the first sampling method is to collect a random sample of headlines that is representative and not biased towards any source or content type.
- Note that the sample produced using this strategy might not be as rich with emotional content as the other samples.
- For the second sampling strategy we hypothesize that headlines containing emotionally charged words are also likely to contain the structures we aim to annotate.
- We further hypothesize that headlines that mention named entities may also contain experiencers or targets of emotions, and therefore, they are likely to present a complete emotion structure.
- We consider organization names, persons, nationalities, religious, political groups, buildings, countries, and other locations.
- The last sampling strategy involves our Twitter and Reddit metadata.
```

### Prose target (1,023 stored tokens)

```text
[Data]
- We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.
- Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.
- Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.
- In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.
- We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.
- We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.
- We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.
- Using these sampling and filtering methods, we select $9,932$ headlines.
- During this phase, $9,932$ headlines were annotated by three annotators.
- The first question of the first phase (P1Q1) is: “Which emotion is most dominant in the given headline?” and annotators are provided a closed list of 15 emotion categories to which the category No emotion was added.
- Our set of 15 emotion categories is an extended set over Plutchik's emotion classes and comprises anger, annoyance, disgust, fear, guilt, joy, love, pessimism, negative surprise, optimism, positive surprise, pride, sadness, shame, and trust.
[Results]
- To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).
- We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.
- Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.
- On average, 310 distinct annotators needed 15 seconds in the first phase.
- We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).
- For the second phase, 331 distinct annotators needed on average $\approx $1:17 minutes to perform one judgment.
- Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).
- The lowest agreement is on the question to find the most dominant emotion ($0.09$).
- Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.
- The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.
- After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.
- If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.
- We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.
- In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.
- All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion.
```

### Previous JSON notebook

```json
{
  "data": [
    "We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.",
    "Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.",
    "Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.",
    "In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.",
    "We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.",
    "We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.",
    "We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.",
    "Using these sampling and filtering methods, we select $9,932$ headlines.",
    "The headlines are then annotated via crowdsourcing in two phases by three annotators in the first phase and by five annotators in the second phase.",
    "As a last step, the annotations are adjudicated to form the gold standard.",
    "The first step consists of retrieving news headlines from the news publishers.",
    "We further retrieve content related to a news item from social media: tweets mentioning the headlines together with replies and Reddit posts that link to the headlines.",
    "We use this additional information for subsampling described later.",
    "The last step in the pipeline is aquiring the top (“hot”) submissions in the /r/news, /r/worldnews subreddits, and their metadata, including the number of up and downvotes, upvote ratio, number of comments, and comments themselves.",
    "The goal of the first sampling method is to collect a random sample of headlines that is representative and not biased towards any source or content type.",
    "Note that the sample produced using this strategy might not be as rich with emotional content as the other samples.",
    "For the second sampling strategy we hypothesize that headlines containing emotionally charged words are also likely to contain the structures we aim to annotate.",
    "We further hypothesize that headlines that mention named entities may also contain experiencers or targets of emotions, and therefore, they are likely to present a complete emotion structure.",
    "We consider organization names, persons, nationalities, religious, political groups, buildings, countries, and other locations.",
    "The last sampling strategy involves our Twitter and Reddit metadata."
  ],
  "overview": [
    "We fill this gap by releasing a dataset of 5000 English news headlines annotated via crowdsourcing with their dominant emotions, emotion experiencers and textual cues, emotion causes and targets, as well as the reader's perception and emotion of the headline.",
    "Our contributions are: (1) we design a two phase annotation procedure for emotion structures via crowdsourcing, (2) present the first resource of news headlines annotated for emotions, cues, intensity, experiencers, causes, targets, and reader emotion, and, (3), provide results of a baseline model to predict such roles in a sequence labeling setting.",
    "Most research on emotion analysis from text focuses on the task of emotion classification or emotion intensity regression.",
    "Fewer works address emotions as structured phenomena, which can be explained by the lack of relevant datasets and methods.",
    "We propose a multiphase annotation procedure which leads to high quality annotations on such a task via crowdsourcing.",
    "Finally, we develop a baseline for the task of automatic prediction of structures and discuss results.",
    "The corpus we release enables further research on emotion classification, emotion intensity prediction, emotion cause detection, and supports further qualitative studies.",
    "Research in emotion analysis from text focuses on mapping words, sentences, or documents to emotion categories based on the models of Ekman1992 or Plutchik2001, which propose the emotion classes of joy, sadness, anger, fear, trust, disgust, anticipation and surprise.",
    "There are at least two types of questions which cannot yet be answered by these emotion analysis systems.",
    "Secondly, the structure that can be associated with the emotion description in text is not uncovered."
  ]
}
```

### JSON target (1,004 stored tokens)

```json
{
  "data": [
    "We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.",
    "Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.",
    "Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.",
    "In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.",
    "We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.",
    "We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.",
    "We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.",
    "Using these sampling and filtering methods, we select $9,932$ headlines.",
    "During this phase, $9,932$ headlines were annotated by three annotators.",
    "The first question of the first phase (P1Q1) is: “Which emotion is most dominant in the given headline?” and annotators are provided a closed list of 15 emotion categories to which the category No emotion was added.",
    "Our set of 15 emotion categories is an extended set over Plutchik's emotion classes and comprises anger, annoyance, disgust, fear, guilt, joy, love, pessimism, negative surprise, optimism, positive surprise, pride, sadness, shame, and trust."
  ],
  "results": [
    "To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).",
    "We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.",
    "Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.",
    "On average, 310 distinct annotators needed 15 seconds in the first phase.",
    "We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).",
    "For the second phase, 331 distinct annotators needed on average $\\approx $1:17 minutes to perform one judgment.",
    "Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).",
    "The lowest agreement is on the question to find the most dominant emotion ($0.09$).",
    "Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.",
    "The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.",
    "After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.",
    "If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.",
    "We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.",
    "In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.",
    "All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion."
  ]
}
```

## 21. GoodNewsEveryone: A Corpus of News Headlines Annotated with Emotions, Semantic Roles, and Reader Perception, chunk 4

QASPER paper `1912.03184`

### Source chunk

```text
[Paragraph 52; Analysis ::: Inter-Annotator Agreement ::: Emotion]
Table TABREF40 shows the counts of annotators agreeing on a particular emotion. We observe that Love, Pride, and Sadness show highest intersubjectivity followed closely by Fear and Joy. Anger and Annoyance show, given their similarity, lower scores. Note that the micro average of the basic emotions (+ love) is $0.21$ for when more than five annotators agree.

[Paragraph 53; Analysis ::: Inter-Annotator Agreement ::: Roles]
Table TABREF41 presents the mean of pair-wise inter-annotator agreement for each role. We report average pair-wise Fleiss' $\kappa $, span-based exact $\textrm {F}_1$ over the annotated spans, accuracy, proportional token overlap, and the measure of agreement on set-valued items, MASI BIBREF52.

[Paragraph 54; Analysis ::: Inter-Annotator Agreement ::: Roles]
We observe a fair agreement on the open annotation tasks. The highest agreement is for the role of the Experiencer, followed by Cue, Cause, and Target.

[Paragraph 55; Analysis ::: Inter-Annotator Agreement ::: Roles]
This seems to correlate with the length of the annotated spans (see Table TABREF42). This finding is consistent with Kim2018. Presumably, Experiencers are easier to annotate as they often are noun phrases whereas causes can be convoluted relative clauses.

[Paragraph 56; Analysis ::: General Corpus Statistics]
In the following, we report numbers of the adjudicated data set for simplicity of discussion. Please note that we publish all annotations by all annotators and suggest that computational models should consider the distribution of annotations instead of one adjudicated gold. The latter for be a simplification which we consider to not be appropriate.

[Paragraph 57; Analysis ::: General Corpus Statistics]
GoodNewsEveryone contains $5,000$ headlines from various news sources described in the Media Bias Chart BIBREF17. Overall, the corpus is composed of $56,612$ words ($354,173$ characters) out of which $17,513$ are unique. The headline length is short with 11 words on average. The shortest headline contains 6 words while the longest headline contains 32 words. The length of a headline in characters ranges from 24 the shortest to 199 the longest.

[Paragraph 58; Analysis ::: General Corpus Statistics]
Table TABREF42 presents the total number of adjudicated annotations for each role in relation to the dominant emotion. GoodNewsEveryone consists of $5,000$ headlines, $3,312$ of which have annotated dominant emotion via majority vote. The rest of $1,688$ headlines (up to $5,000$) ended in ties for the most dominant emotion category and were adjudicated manually. The emotion category Negative Surprise has the highest number of annotations, while Love has the lowest number of annotations. In most cases, Cues are single tokens (e. g., “infuriates”, “slams”), Cause has the largest proportion of annotations that span more than seven tokens on average (65% out of all annotations in this category),

[Paragraph 59; Analysis ::: General Corpus Statistics]
For the role of Experiencer, we see the lowest number of annotations (19%), which is a very different result to the one presented by Kim2018, where the role Experiencer was the most annotated. We hypothesize that this is the effect of the domain we annotated; it is more likely to encounter explicit experiencers in literature (as literary characters) than in news headlines. As we can see, the cue and the cause relations dominate the dataset (27% each), followed by Target (25%) relations.

[Paragraph 60; Analysis ::: General Corpus Statistics]
Table TABREF42 also shows how many times each emotion triggered a certain relation. In this sense, Negative Surprise and Positive Surprise has triggered the most Experiencer, and Cause and Target relations, which due to the prevalence of the annotations for this emotion in the dataset.

[Paragraph 61; Analysis ::: General Corpus Statistics]
Further, Figure FIGREF44, shows the distances of the different roles from the cue. The causes and targets are predominantly realized right of the cue, while the experiencer occurs more often left of the cue.

[Paragraph 62; Baseline]
As an estimate for the difficulty of the task, we provide baseline results. We formulate the task as sequence labeling of emotion cues, mentions of experiencers, targets, and causes with a bidirectional long short-term memory networks with a CRF layer (biLSTM-CRF) that uses Elmo embeddings as input and an IOB alphabet as output. The results are shown in Table TABREF45.

[Paragraph 63; Conclusion & Future Work]
We introduce GoodNewsEveryone, a corpus of $5,000$ headlines annotated for emotion categories, semantic roles, and reader perspective. Such a dataset enables answering instance-based questions, such as, “who is experiencing what emotion and why?” or more general questions, like “what are typical causes of joy in media?”. To annotate the headlines, we employ a two-phase procedure and use crowdsourcing. To obtain a gold dataset, we aggregate the annotations through automatic heuristics.

[Paragraph 64; Conclusion & Future Work]
As the evaluation of the inter-annotator agreement and the baseline model results show, the task of annotating structures encompassing emotions with the corresponding roles is a very difficult one.

[Paragraph 65; Conclusion & Future Work]
However, we also note that developing such a resource via crowdsourcing has its limitations, due to the subjective nature of emotions, it is very challenging to come up with an annotation methodology that would ensure less dissenting annotations for the domain of headlines.

[Paragraph 66; Conclusion & Future Work]
We release the raw dataset, the aggregated gold dataset, the carefully designed questionnaires, and baseline models as a freely available repository (partially only after acceptance of the paper). The released dataset will be useful for social science scholars, since it contains valuable information about the interactions of emotions in news headlines, and gives interesting insights into the language of emotion expression in media. Note that this dataset is also useful since it introduces a new dataset to test on structured prediction models. We are currently investigating the dataset for understanding the interaction between media bias and annotated emotions and roles.

[Paragraph 67; Acknowledgements]
This research has been conducted within the CRETA project (http://www.creta.uni-stuttgart.de/) which is funded by the German Ministry for Education and Research (BMBF) and partially funded by the German Research Council (DFG), projects SEAT (Structured Multi-Domain Emotion Analysis from Text, KL 2869/1-1). We thank Enrica Troiano and Jeremy Barnes for fruitful discussions.

[Paragraph 68; Acknowledgements]
same
```

### Previous prose notebook

```text
[Data]
- We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.
- Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.
- Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.
- In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.
- We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.
- We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.
- We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.
- Using these sampling and filtering methods, we select $9,932$ headlines.
- During this phase, $9,932$ headlines were annotated by three annotators.
- The first question of the first phase (P1Q1) is: “Which emotion is most dominant in the given headline?” and annotators are provided a closed list of 15 emotion categories to which the category No emotion was added.
- Our set of 15 emotion categories is an extended set over Plutchik's emotion classes and comprises anger, annoyance, disgust, fear, guilt, joy, love, pessimism, negative surprise, optimism, positive surprise, pride, sadness, shame, and trust.
[Results]
- To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).
- We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.
- Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.
- On average, 310 distinct annotators needed 15 seconds in the first phase.
- We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).
- For the second phase, 331 distinct annotators needed on average $\approx $1:17 minutes to perform one judgment.
- Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).
- The lowest agreement is on the question to find the most dominant emotion ($0.09$).
- Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.
- The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.
- After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.
- If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.
- We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.
- In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.
- All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion.
```

### Prose target (1,018 stored tokens)

```text
[Results]
- To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).
- We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.
- Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.
- On average, 310 distinct annotators needed 15 seconds in the first phase.
- We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).
- For the second phase, 331 distinct annotators needed on average $\approx $1:17 minutes to perform one judgment.
- Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).
- The lowest agreement is on the question to find the most dominant emotion ($0.09$).
- Anger and Annoyance show, given their similarity, lower scores.
- Note that the micro average of the basic emotions (+ love) is $0.21$ for when more than five annotators agree.
- Overall, the corpus is composed of $56,612$ words ($354,173$ characters) out of which $17,513$ are unique.
- The headline length is short with 11 words on average.
- The shortest headline contains 6 words while the longest headline contains 32 words.
- The length of a headline in characters ranges from 24 the shortest to 199 the longest.
- GoodNewsEveryone consists of $5,000$ headlines, $3,312$ of which have annotated dominant emotion via majority vote.
- The rest of $1,688$ headlines (up to $5,000$) ended in ties for the most dominant emotion category and were adjudicated manually.
- For the role of Experiencer, we see the lowest number of annotations (19%), which is a very different result to the one presented by Kim2018, where the role Experiencer was the most annotated.
- As we can see, the cue and the cause relations dominate the dataset (27% each), followed by Target (25%) relations.
- We introduce GoodNewsEveryone, a corpus of $5,000$ headlines annotated for emotion categories, semantic roles, and reader perspective.
- Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.
- The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.
- After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.
- If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.
- We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.
- In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.
- All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion.
- We observe that Love, Pride, and Sadness show highest intersubjectivity followed closely by Fear and Joy.
- We observe a fair agreement on the open annotation tasks.
- The highest agreement is for the role of the Experiencer, followed by Cue, Cause, and Target.
- Presumably, Experiencers are easier to annotate as they often are noun phrases whereas causes can be convoluted relative clauses.
- In the following, we report numbers of the adjudicated data set for simplicity of discussion.
- Please note that we publish all annotations by all annotators and suggest that computational models should consider the distribution of annotations instead of one adjudicated gold.
- The latter for be a simplification which we consider to not be appropriate.
- The emotion category Negative Surprise has the highest number of annotations, while Love has the lowest number of annotations.
```

### Previous JSON notebook

```json
{
  "data": [
    "We gather the data in three steps: (1) collecting the news and the reactions they elicit in social media, (2) filtering the resulting set to retain relevant items, and (3) sampling the final selection using various metrics.",
    "Our news crawler retrieved daily headlines from the feeds, together with the attached metadata (title, link, and summary of the news article) from March 2019 until October 2019.",
    "Every day, after the news collection finished, Twitter was queried for 50 valid tweets for each headline.",
    "In addition to that, for each collected tweet, we collect all valid replies and counts of being favorited, retweeted and replied to in the first 24 hours after its publication.",
    "We remove any headlines that have less than 6 tokens (e. g., “Small or nothing”, “But Her Emails”, “Red for Higher Ed”), as well as those starting with certain phrases, such as “Ep.”,“Watch Live:”, “Playlist:”, “Guide to”, and “Ten Things”.",
    "We also filter-out headlines that contain a date (e. g., “Headlines for March 15, 2019”) and words from the headlines which refer to visual content, like “video”, “photo”, “image”, “graphic”, “watch”, etc.",
    "We stratify the remaining headlines by source (150 headlines from each source) and subsample equally according to the following strategies: 1) randomly select headlines, 2) select headlines with high count of emotion terms, 3) select headlines that contain named entities, and 4) select the headlines with high impact on social media.",
    "Using these sampling and filtering methods, we select $9,932$ headlines.",
    "During this phase, $9,932$ headlines were annotated by three annotators.",
    "The first question of the first phase (P1Q1) is: “Which emotion is most dominant in the given headline?” and annotators are provided a closed list of 15 emotion categories to which the category No emotion was added.",
    "Our set of 15 emotion categories is an extended set over Plutchik's emotion classes and comprises anger, annoyance, disgust, fear, guilt, joy, love, pessimism, negative surprise, optimism, positive surprise, pride, sadness, shame, and trust."
  ],
  "results": [
    "To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).",
    "We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.",
    "Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.",
    "On average, 310 distinct annotators needed 15 seconds in the first phase.",
    "We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).",
    "For the second phase, 331 distinct annotators needed on average $\\approx $1:17 minutes to perform one judgment.",
    "Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).",
    "The lowest agreement is on the question to find the most dominant emotion ($0.09$).",
    "Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.",
    "The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.",
    "After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.",
    "If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.",
    "We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.",
    "In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.",
    "All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion."
  ]
}
```

### JSON target (991 stored tokens)

```json
{
  "results": [
    "To control the quality, we ensured that a single annotator annotates maximum 120 headlines (this protects the annotators from reading too many news headlines and from dominating the annotations).",
    "We test the annotators on a set of $1,100$ test questions for the first phase (about 10% of the data) and 500 for the second phase.",
    "Further, we exclude Phase 1 annotations that were done in less than 10 seconds and Phase 2 annotations that were done in less than 70 seconds.",
    "On average, 310 distinct annotators needed 15 seconds in the first phase.",
    "We followed the guidelines of the platform regarding payment and decided to pay for each judgment $$0.02$ (USD) for Phase 1 (total of $$816.00$ USD).",
    "For the second phase, 331 distinct annotators needed on average $\\approx $1:17 minutes to perform one judgment.",
    "Each judgment was paid with $0.08$$ USD (total $$2,720.00$ USD).",
    "The lowest agreement is on the question to find the most dominant emotion ($0.09$).",
    "Anger and Annoyance show, given their similarity, lower scores.",
    "Note that the micro average of the basic emotions (+ love) is $0.21$ for when more than five annotators agree.",
    "Overall, the corpus is composed of $56,612$ words ($354,173$ characters) out of which $17,513$ are unique.",
    "The headline length is short with 11 words on average.",
    "The shortest headline contains 6 words while the longest headline contains 32 words.",
    "The length of a headline in characters ranges from 24 the shortest to 199 the longest.",
    "GoodNewsEveryone consists of $5,000$ headlines, $3,312$ of which have annotated dominant emotion via majority vote.",
    "The rest of $1,688$ headlines (up to $5,000$) ended in ties for the most dominant emotion category and were adjudicated manually.",
    "For the role of Experiencer, we see the lowest number of annotations (19%), which is a very different result to the one presented by Kim2018, where the role Experiencer was the most annotated.",
    "As we can see, the cue and the cause relations dominate the dataset (27% each), followed by Target (25%) relations.",
    "We introduce GoodNewsEveryone, a corpus of $5,000$ headlines annotated for emotion categories, semantic roles, and reader perspective.",
    "Secondly, we let only annotators who geographically reside in the U.S. contribute to the task.",
    "The questions were generated based on hand-picked non-ambiguous real headlines through swapping out relevant words from the headline in order to obtain a different annotation, for instance, for “Djokovic happy to carry on cruising”, we would swap “Djokovic” with a different entity, the cue “happy” to a different emotion expression.",
    "After we collected all annotations, we found unreliable annotators for both phases in the following way: for each annotator and for each question, we compute the probability with which the annotator agrees with the response chosen by the majority.",
    "If the computed probability is more than two standard deviations away from the mean we discard all annotations done by that annotator.",
    "We calculate the agreement on the full set of annotations from each phase for the two question types, namely open vs. closed, where the first deal with emotion classification and second with the roles cue, experiencer, cause, and target.",
    "In addition, we report the average percentage of overlaps between all pairs of annotators (%) and the mean entropy of annotations in bits.",
    "All metrics show comparably low agreement on the closed questions, especially on the question of the most dominant emotion.",
    "We observe that Love, Pride, and Sadness show highest intersubjectivity followed closely by Fear and Joy.",
    "We observe a fair agreement on the open annotation tasks.",
    "The highest agreement is for the role of the Experiencer, followed by Cue, Cause, and Target.",
    "Presumably, Experiencers are easier to annotate as they often are noun phrases whereas causes can be convoluted relative clauses.",
    "In the following, we report numbers of the adjudicated data set for simplicity of discussion.",
    "Please note that we publish all annotations by all annotators and suggest that computational models should consider the distribution of annotations instead of one adjudicated gold.",
    "The latter for be a simplification which we consider to not be appropriate.",
    "The emotion category Negative Surprise has the highest number of annotations, while Love has the lowest number of annotations."
  ]
}
```

## 22. Unsung Challenges of Building and Deploying Language Technologies for Low Resource Language Communities, chunk 1

QASPER paper `1912.03457`

### Source chunk

```text
Title: Unsung Challenges of Building and Deploying Language Technologies for Low Resource Language Communities

Abstract: In this paper, we examine and analyze the challenges associated with developing and introducing language technologies to low-resource language communities. While doing so, we bring to light the successes and failures of past work in this area, challenges being faced in doing so, and what they have achieved. Throughout this paper, we take a problem-facing approach and describe essential factors which the success of such technologies hinges upon. We present the various aspects in a manner which clarify and lay out the different tasks involved, which can aid organizations looking to make an impact in this area. We take the example of Gondi, an extremely-low resource Indian language, to reinforce and complement our discussion.

[Paragraph 0; Introduction]
Technology pervades all aspects of society and continues to change the way people access and share information, learn and educate, as well as provide and access services. Language is the main medium through which such transformational technology can be integrated into the socioeconomic processes of a community. Natural Language Processing (NLP) and Speech systems, therefore, break down barriers and enable users and whole communities with easy access to information and services. However, the current trend in building language technology is designed to work on languages with very high resources in terms of data and infrastructure.

[Paragraph 1; Introduction]
Also, as Machine Learning (ML) and NLP practitioners, we get caught up in an information-theoretic view of the problem, e.g., focusing on incremental improvements of performance on benchmarks or capturing accurate distributions over data, and tend to forget that the raison d'être of NLP is to build systems that add value to its users BIBREF0. We want to build models that enable people to read the news that was not written in their language, ask questions about their health when they do not have access to a doctor, etc. And while these technology applications are more and more ubiquitous for languages with a lot of data, a larger majority of languages remain resource-poor and bereft of such systems. As discussed in the United Nations e-government survey BIBREF1, “one of the most important obstacles to e-inclusion, particularly among vulnerable groups with little education, is language”. Thus, by excluding these languages from reaping the benefits of the advancements in language technology, we marginalize the already vulnerable groups even further.

[Paragraph 2; Introduction]
India is a highly multilingual society and home to some of the largest language communities in the world. 6 out of 20 most-spoken (native) languages in the world are Indic. Ethnologue BIBREF2 records 461 tongues in India out of 6912 worldwide (6%), the 4th largest belonging to any single country in the world. 122 of these languages are spoken by more than 10,000 people. 29 languages have more than 1 million speakers, which include indigenous tribal languages like Gondi and Mundari, some without a supported writing system or script. Despite the large numbers of users, most of these languages have very little data available. Figure FIGREF1 shows that as compared to some of the much lesser spoken languages like German, Indic languages are severely low resourced. In a vast country like India, access to information thus becomes a huge concern. This lack of information means that not only do these communities not have information in domains like agriculture, health, weather etc., which could improve their quality of lives, but they may also not be aware of their basic rights as citizens of the country.

[Paragraph 3; Introduction]
In this paper, we take the position that the current direction of advanced language technology towards extremely high data requirements can have severe socio-economic implications for a majority of language communities in the world. We focus on specific aspects of designing and building systems and applications for low resource languages and their speech communities to exemplify viable social impact through language technology. We begin by discussing the aspect of information exchange, which is the core motivation behind enabling low-resource language communities. We then steer our analysis towards the design and creation of an interface for people in these communities to simplify and enrich the process of information exchange. Finally, we gather insights about how to deploy these technologies to ensure extensive impact by studying and taking inspiration from existing technological deployments.

[Paragraph 4; Introduction]
We use Gondi, a South-Central Dravidian language in the vulnerable category on UNESCO's Atlas of the Worlds Languages in Danger BIBREF3, as an example wherever possible. Spoken by nearly 3 million people BIBREF4 in the Indian states of Chhattisgarh, Andhra, Odisha, Maharashtra and Karnataka, it is heavily influenced by the dominant state language. However, it is also one of the least resourced languages in India, with very little available data and technology.

[Paragraph 5; Introduction]
We believe that the components discussed in the sections below encapsulate the spectrum of issues surrounding this field and that all future discussions in this area will also fall under the umbrella of these categories. We believe that by focusing on Gondi, we will not only empower the Gondi community but more importantly, understand and create a pipeline or framework which can serve as a clear guide for potential ventures which plan on introducing disruptive language technologies in under-served communities.

[Paragraph 6; Information Exchange]
The primary element in communication is information exchange. People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers. As a result, they miss out on crucial knowledge required to improve their well-being. There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).

[Paragraph 7; Information Exchange ::: Access]
This section refers to past work and current ventures of making digital resources adequately available and accessible to people.

[Paragraph 8; Information Exchange ::: Access ::: Making information accessible to people]
Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information. Providing more individuals access to the online repositories of information can often help them improve their well-being.

[Paragraph 9; Information Exchange ::: Access ::: Making information accessible to people]
There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals. People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates. Using technical platforms to support the spread of information to these regions is an important goal to keep in mind. LORELEI BIBREF5 is a DARPA funded initiative with the goal of the building of technologies for dealing and responding to disasters in low resource language communities. Similar initiatives in India would be capable of saving lives.

[Paragraph 10; Information Exchange ::: Access ::: Making information accessible to people]
The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information. For example, healthcare and agricultural knowledge can affect the prosperity of a rural household, making them aware of potential solutions and remedies which can be acquired. There has been a considerable body of work focused on technology for healthcare access, which includes telemedicine BIBREF6 and remote diagnosis BIBREF7. While the use of telecenters to spread information on agricultural practises has been employed, persuading users to regularly use the telecenters BIBREF8 is a challenge, which could be addressed by the use of language technologies to simplify access. VideoKheti BIBREF9 is an example of a voice-based application which provides educational videos to farmers about effective agricultural practices. Similar studies have been carried out to assess the effectiveness of voice-activated applications for farming BIBREF10. There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.

[Paragraph 11; Information Exchange ::: Access ::: Making information accessible to people]
Similarly, there are situations where there are certain rights and duties which an individual as a citizen of India is entitled to. Some communities have long been exploited and ill-treated BIBREF11, and providing them information regarding their rights as well as accurate news could foster a sense of solidarity within the community and encourage them to make their voice heard. An extensive study on the impact of CGNet Swara BIBREF12 showed that this citizen journalism platform inspired people in rural communities, gave them a feeling of being heard, and provided a venue to voice their grievances. There are also other promising ventures such as Awaaz De BIBREF10 and Gram Vaani BIBREF13 which aim to boost social activism in a similar manner.

[Paragraph 12; Information Exchange ::: Access ::: Making more digital content available]
The process of enabling more low-resource language communities with tools to access online information alone is not sufficient. There need to be steps taken to make more of the content which exists online interpretable to people in these communities. For example, The Indian Constitution and other similar official communications from the government are written in 22 scheduled languages of India. Lack of access to other related documents deprives them of basic information. This is where building robust machine translation tools for low resource languages can help. Cross-language information retrieval makes extensive use of these translation mechanisms BIBREF14 where information is retrieved in a language different from the language of the user's query. BIBREF15 describes a system making use of minimal resources to perform the same.

[Paragraph 13; Information Exchange ::: Access ::: Making more digital content available]
There is huge potential for language technologies to be involved in content creation and information access. Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.


```

### Previous prose notebook

```text

```

### Prose target (1,011 stored tokens)

```text
[Overview]
- India is a highly multilingual society and home to some of the largest language communities in the world. 6 out of 20 most-spoken (native) languages in the world are Indic.
- In this paper, we examine and analyze the challenges associated with developing and introducing language technologies to low-resource language communities.
- While doing so, we bring to light the successes and failures of past work in this area, challenges being faced in doing so, and what they have achieved.
- Throughout this paper, we take a problem-facing approach and describe essential factors which the success of such technologies hinges upon.
- We present the various aspects in a manner which clarify and lay out the different tasks involved, which can aid organizations looking to make an impact in this area.
- We take the example of Gondi, an extremely-low resource Indian language, to reinforce and complement our discussion.
- Technology pervades all aspects of society and continues to change the way people access and share information, learn and educate, as well as provide and access services.
- Language is the main medium through which such transformational technology can be integrated into the socioeconomic processes of a community.
- Natural Language Processing (NLP) and Speech systems, therefore, break down barriers and enable users and whole communities with easy access to information and services.
- We want to build models that enable people to read the news that was not written in their language, ask questions about their health when they do not have access to a doctor, etc.
- And while these technology applications are more and more ubiquitous for languages with a lot of data, a larger majority of languages remain resource-poor and bereft of such systems.
- Thus, by excluding these languages from reaping the benefits of the advancements in language technology, we marginalize the already vulnerable groups even further.
- Despite the large numbers of users, most of these languages have very little data available.
- In a vast country like India, access to information thus becomes a huge concern.
- In this paper, we take the position that the current direction of advanced language technology towards extremely high data requirements can have severe socio-economic implications for a majority of language communities in the world.
- We focus on specific aspects of designing and building systems and applications for low resource languages and their speech communities to exemplify viable social impact through language technology.
- We begin by discussing the aspect of information exchange, which is the core motivation behind enabling low-resource language communities.
- We then steer our analysis towards the design and creation of an interface for people in these communities to simplify and enrich the process of information exchange.
- Finally, we gather insights about how to deploy these technologies to ensure extensive impact by studying and taking inspiration from existing technological deployments.
- We believe that the components discussed in the sections below encapsulate the spectrum of issues surrounding this field and that all future discussions in this area will also fall under the umbrella of these categories.
- We believe that by focusing on Gondi, we will not only empower the Gondi community but more importantly, understand and create a pipeline or framework which can serve as a clear guide for potential ventures which plan on introducing disruptive language technologies in under-served communities.
[Methods]
- People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.
- As a result, they miss out on crucial knowledge required to improve their well-being.
- There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).
- Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.
- Providing more individuals access to the online repositories of information can often help them improve their well-being.
- There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.
- People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.
- Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.
- Similar initiatives in India would be capable of saving lives.
- The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.
- There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.
- The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.
- There need to be steps taken to make more of the content which exists online interpretable to people in these communities.
- Lack of access to other related documents deprives them of basic information.
- There is huge potential for language technologies to be involved in content creation and information access.
- Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.
```

### Previous JSON notebook

```json
{}
```

### JSON target (978 stored tokens)

```json
{
  "methods": [
    "People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.",
    "As a result, they miss out on crucial knowledge required to improve their well-being.",
    "There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).",
    "Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.",
    "Providing more individuals access to the online repositories of information can often help them improve their well-being.",
    "There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.",
    "People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.",
    "Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.",
    "Similar initiatives in India would be capable of saving lives.",
    "The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.",
    "There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.",
    "The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.",
    "There need to be steps taken to make more of the content which exists online interpretable to people in these communities.",
    "Lack of access to other related documents deprives them of basic information.",
    "There is huge potential for language technologies to be involved in content creation and information access.",
    "Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language."
  ],
  "overview": [
    "India is a highly multilingual society and home to some of the largest language communities in the world. 6 out of 20 most-spoken (native) languages in the world are Indic.",
    "In this paper, we examine and analyze the challenges associated with developing and introducing language technologies to low-resource language communities.",
    "While doing so, we bring to light the successes and failures of past work in this area, challenges being faced in doing so, and what they have achieved.",
    "Throughout this paper, we take a problem-facing approach and describe essential factors which the success of such technologies hinges upon.",
    "We present the various aspects in a manner which clarify and lay out the different tasks involved, which can aid organizations looking to make an impact in this area.",
    "We take the example of Gondi, an extremely-low resource Indian language, to reinforce and complement our discussion.",
    "Technology pervades all aspects of society and continues to change the way people access and share information, learn and educate, as well as provide and access services.",
    "Language is the main medium through which such transformational technology can be integrated into the socioeconomic processes of a community.",
    "Natural Language Processing (NLP) and Speech systems, therefore, break down barriers and enable users and whole communities with easy access to information and services.",
    "We want to build models that enable people to read the news that was not written in their language, ask questions about their health when they do not have access to a doctor, etc.",
    "And while these technology applications are more and more ubiquitous for languages with a lot of data, a larger majority of languages remain resource-poor and bereft of such systems.",
    "Thus, by excluding these languages from reaping the benefits of the advancements in language technology, we marginalize the already vulnerable groups even further.",
    "Despite the large numbers of users, most of these languages have very little data available.",
    "In a vast country like India, access to information thus becomes a huge concern.",
    "In this paper, we take the position that the current direction of advanced language technology towards extremely high data requirements can have severe socio-economic implications for a majority of language communities in the world.",
    "We focus on specific aspects of designing and building systems and applications for low resource languages and their speech communities to exemplify viable social impact through language technology.",
    "We begin by discussing the aspect of information exchange, which is the core motivation behind enabling low-resource language communities.",
    "We then steer our analysis towards the design and creation of an interface for people in these communities to simplify and enrich the process of information exchange.",
    "Finally, we gather insights about how to deploy these technologies to ensure extensive impact by studying and taking inspiration from existing technological deployments.",
    "We believe that the components discussed in the sections below encapsulate the spectrum of issues surrounding this field and that all future discussions in this area will also fall under the umbrella of these categories.",
    "We believe that by focusing on Gondi, we will not only empower the Gondi community but more importantly, understand and create a pipeline or framework which can serve as a clear guide for potential ventures which plan on introducing disruptive language technologies in under-served communities."
  ]
}
```

## 23. Unsung Challenges of Building and Deploying Language Technologies for Low Resource Language Communities, chunk 2

QASPER paper `1912.03457`

### Source chunk

```text
[Paragraph 14; Information Exchange ::: Access ::: Making NLP models more accessible to low resource languages]
Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data. Table TABREF6 describes the various technologies and their presence concerning languages with different levels of resource availability and the ease of data collection. We can observe that for low resource languages, there is considerable difficulty in adopting these tools. Machine Translation can potentially be used as a fix to bridge the gap. Translation engines can help in translating documents from minority languages to majority languages. This allows the pool of data to be used in a number of NLP tasks like sentiment analysis and summarization. Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages. This ensures a quicker and wider impact.BIBREF16 performs sentiment analysis on Chinese customer reviews by translating them to English. They observe that the quality of machine translation systems are sufficient for sentiment analysis to be performed on the automatically translated texts without a substantial trade-off in accuracy.

[Paragraph 15; Information Exchange ::: Generation]
This section refers to the generation of digital content which enriches online repositories with more diverse sets of information.

[Paragraph 16; Information Exchange ::: Generation ::: Digitization of Documents]
There is a need to generate digital information and content for low-resource languages. It not only benefits the community by creating digital content for their needs, but it also provides data which can be used to train data-driven language technologies, such as ASRs, translation systems, and optical character recognition systems. Efforts to digitize content in India have been conducted in the past few years. The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages. Such initiatives have evidently been useful before. For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing. IMPRINT is a similar initiative created by the Ministry of Human Resource Development (MHRD) to drive further research towards addressing such challenges.

[Paragraph 17; Information Exchange ::: Generation ::: Digitization of Documents]
The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents. Such initiatives are already being undertaken to digitize and revive historical languages in Japan BIBREF17. Digital India library is a project that aims towards digitizing books and making them available online. Apart from printed books, a lot of ancient literature is written on palm leaves. The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves. More initiatives such as these will help preserve and revive a number of languages that are part of the Indian heritage.

[Paragraph 18; Information Exchange ::: Generation ::: Crowdsourcing]
Data collection via crowdsourcing can be a challenge for low resource languages, primarily due to the expensive nature of the task coupled with the lack of commercial demand for such data. Thus, collecting this data at low cost becomes an important priority. Project Karya is a crowdsourcing platform which provides digital work to low-income workers. Although the data quality can be a concern, promising results have shown otherwise. BIBREF18 tested the quality of crowdsourced data in rural regions of India, tasking individuals with the digitization of Hindi/Marathi handwritten documents. A 96.7% accuracy of annotation was yielded, proving that there is potential in this area. Recently, collection of Marathi speech data is also being conducted. In a similar fashion, Navana Tech, a startup, has been collecting data in mid and low-resource languages of verbal banking queries so that they can be integrated into various banking application platforms for financial inclusion. Such crowdsourcing platforms not only act as a potential data for low-resource communities, they also benefit low-income workers by increasing their current daily wage. Such ventures would enhance the inclusion of such workers in the digitization process, something which aligns with the aims of the Digital India mission.

[Paragraph 19; Information Exchange ::: Generation ::: Crowdsourcing]
The collection of data in an extremely low-resource language like Gondi can be particularly tricky, additionally considering the fact that Gondi does not have an official script. Pratham Books is a non-profit organization which aims to democratize access to books for children. They recently hosted a workshop where they trained members of the local community to translate books on StoryWeaver, their open-source publication platform. At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script). This was the first time children's books were made available in Gondi, and it also sparked the creation of parallel data for Hindi-Gondi translation systems.

[Paragraph 20; Interface]
The design of a user-friendly interface plays a very crucial role in ensuring that the deployed technology encompasses all strata of society. It is often seen that a majority of target users have not had the privilege of education, and show varying levels of literacy, both foundational and digital. In such scenarios, text-based modalities pose several limitations from both the user and designer perspectives, and graphical user interfaces have been the preferred choice in these applications. BIBREF19 reports that text-based interfaces were completely redundant for illiterate users and severely error-prone for literate but novice users. Further, several languages do not have unique keyboard standards or fonts, and some do not have a script at all BIBREF20.

[Paragraph 21; Interface]
To overcome these issues with text, speech as a modality has also been deployed with varying success. `CGNet Swara', a citizen-run journalism portal, uses a phone-based IVR system to educate illiterate users BIBREF21. ’Avaaj Utalo’ allows users to make simple phone calls to ask questions or browse questions and answers asked on agricultural topics BIBREF10. ’Spoken Web’ is another application wherein users can create ’voice sites’ analogous to ’websites’ which can then be easily accessed through voice interaction on mobile phones BIBREF22. These serve to provide farmers with relevant crop and market information. An attempt to leverage the complementarity of voice and graphic-based inputs was made by VideoKheti, a mobile system with a multi-modal interface for low-literate farmers providing agricultural extension videos on command in their own language or dialect BIBREF9. They report that people in these communities find it difficult to use softkey type keyboards that are extremely common on modern smartphones. Instead, they proposed a system comprising of large buttons, graphics and some voice input. Such a system for delivering information to farmers was made and they showed that the farmers were very comfortable using it. Their results also show that a speech interface alone was not enough for that scenario, except in cases where the search list was long and the results were dependent on keywords or short phrases. Similarly, the Adivasi Radio App , based on text-to-speech (TTS) technology, is developed to read out written reports in Gondi, one of the main tribal languages in Chhattisgarh. Bolo is another mobile application which uses a very simple interface to improve children's literacy in India. Project Karya also proposes to divide massive digital tasks into ”microwork” and crowdsource this work to millions of people in rural India via phones .

[Paragraph 22; Interface]
While voice might solve the foundational literacy problems, the lack of digital literacy is often more challenging to overcome. BIBREF23 demonstrate the use of an app to teach the Mundari language to children. The app comprised of a series of games designed with the help of the community. The content was delivered in the Bangla script, which was what the children were taught in school. Their study noted that children from such communities found the usage of a smartphone to be difficult.

[Paragraph 23; Interface]
Relying on voice-based systems also poses a few challenges. It is not easy to build robust ASR systems for these languages due to severe lack of data, dialect variations and several such constraints. An attempt to resolve this was made with the development of the SALAAM ASR BIBREF24 which uses the acoustic model of an existing ASR and performs a cross-lingual phoneme mapping between the source and target language. This, however, is limited to recognition of a very small set of vocabulary, but finds use due to its' cost-effective and low resource setting.

[Paragraph 24; Deployment and Impact]
After developing technologies to provide information, and ensuring that the applications are designed in such a way that they are accessible to the population, the technology must be effectively deployed. Specialized applications are useless if they are not deployed properly in a way that accesses their end-users. When deploying a specially developed technology, the application must be deployed with consideration of the existing community dynamics. For any deployment to be successful, it usually must be able to be purposefully integrated into the lifestyle of community members - or have strong utilization incentives if it is a transformative technology. In this section, we will review examples of technology dissemination to low-resource/rural communities, and the impacts of effective deployment. While some technologies that we examine are not deployed utilizing low-resource languages specifically, the types of rural communities and villages in which they are deployed are analogous to the contexts in which low-resource languages exist, and clear parallels can be drawn.


```

### Previous prose notebook

```text
[Overview]
- India is a highly multilingual society and home to some of the largest language communities in the world. 6 out of 20 most-spoken (native) languages in the world are Indic.
- In this paper, we examine and analyze the challenges associated with developing and introducing language technologies to low-resource language communities.
- While doing so, we bring to light the successes and failures of past work in this area, challenges being faced in doing so, and what they have achieved.
- Throughout this paper, we take a problem-facing approach and describe essential factors which the success of such technologies hinges upon.
- We present the various aspects in a manner which clarify and lay out the different tasks involved, which can aid organizations looking to make an impact in this area.
- We take the example of Gondi, an extremely-low resource Indian language, to reinforce and complement our discussion.
- Technology pervades all aspects of society and continues to change the way people access and share information, learn and educate, as well as provide and access services.
- Language is the main medium through which such transformational technology can be integrated into the socioeconomic processes of a community.
- Natural Language Processing (NLP) and Speech systems, therefore, break down barriers and enable users and whole communities with easy access to information and services.
- We want to build models that enable people to read the news that was not written in their language, ask questions about their health when they do not have access to a doctor, etc.
- And while these technology applications are more and more ubiquitous for languages with a lot of data, a larger majority of languages remain resource-poor and bereft of such systems.
- Thus, by excluding these languages from reaping the benefits of the advancements in language technology, we marginalize the already vulnerable groups even further.
- Despite the large numbers of users, most of these languages have very little data available.
- In a vast country like India, access to information thus becomes a huge concern.
- In this paper, we take the position that the current direction of advanced language technology towards extremely high data requirements can have severe socio-economic implications for a majority of language communities in the world.
- We focus on specific aspects of designing and building systems and applications for low resource languages and their speech communities to exemplify viable social impact through language technology.
- We begin by discussing the aspect of information exchange, which is the core motivation behind enabling low-resource language communities.
- We then steer our analysis towards the design and creation of an interface for people in these communities to simplify and enrich the process of information exchange.
- Finally, we gather insights about how to deploy these technologies to ensure extensive impact by studying and taking inspiration from existing technological deployments.
- We believe that the components discussed in the sections below encapsulate the spectrum of issues surrounding this field and that all future discussions in this area will also fall under the umbrella of these categories.
- We believe that by focusing on Gondi, we will not only empower the Gondi community but more importantly, understand and create a pipeline or framework which can serve as a clear guide for potential ventures which plan on introducing disruptive language technologies in under-served communities.
[Methods]
- People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.
- As a result, they miss out on crucial knowledge required to improve their well-being.
- There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).
- Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.
- Providing more individuals access to the online repositories of information can often help them improve their well-being.
- There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.
- People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.
- Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.
- Similar initiatives in India would be capable of saving lives.
- The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.
- There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.
- The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.
- There need to be steps taken to make more of the content which exists online interpretable to people in these communities.
- Lack of access to other related documents deprives them of basic information.
- There is huge potential for language technologies to be involved in content creation and information access.
- Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.
```

### Prose target (1,021 stored tokens)

```text
[Methods]
- The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.
- The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.
- A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.
- At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).
- People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.
- As a result, they miss out on crucial knowledge required to improve their well-being.
- There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).
- Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.
- Providing more individuals access to the online repositories of information can often help them improve their well-being.
- There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.
- People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.
- Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.
- Similar initiatives in India would be capable of saving lives.
- The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.
- There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.
- The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.
- There need to be steps taken to make more of the content which exists online interpretable to people in these communities.
- Lack of access to other related documents deprives them of basic information.
- There is huge potential for language technologies to be involved in content creation and information access.
- Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.
- Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.
- We can observe that for low resource languages, there is considerable difficulty in adopting these tools.
- Machine Translation can potentially be used as a fix to bridge the gap.
- Translation engines can help in translating documents from minority languages to majority languages.
- Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.
- There is a need to generate digital information and content for low-resource languages.
- Efforts to digitize content in India have been conducted in the past few years.
- For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.
- IMPRINT is a similar initiative created by the Ministry of Human Resource Development (MHRD) to drive further research towards addressing such challenges.
- The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents.
- Digital India library is a project that aims towards digitizing books and making them available online.
- Apart from printed books, a lot of ancient literature is written on palm leaves.
- More initiatives such as these will help preserve and revive a number of languages that are part of the Indian heritage.
- Data collection via crowdsourcing can be a challenge for low resource languages, primarily due to the expensive nature of the task coupled with the lack of commercial demand for such data.
- Thus, collecting this data at low cost becomes an important priority.
- Project Karya is a crowdsourcing platform which provides digital work to low-income workers.
- Although the data quality can be a concern, promising results have shown otherwise.
- Recently, collection of Marathi speech data is also being conducted.
- In a similar fashion, Navana Tech, a startup, has been collecting data in mid and low-resource languages of verbal banking queries so that they can be integrated into various banking application platforms for financial inclusion.
- The collection of data in an extremely low-resource language like Gondi can be particularly tricky, additionally considering the fact that Gondi does not have an official script.
- Pratham Books is a non-profit organization which aims to democratize access to books for children.
- The design of a user-friendly interface plays a very crucial role in ensuring that the deployed technology encompasses all strata of society.
```

### Previous JSON notebook

```json
{
  "methods": [
    "People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.",
    "As a result, they miss out on crucial knowledge required to improve their well-being.",
    "There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).",
    "Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.",
    "Providing more individuals access to the online repositories of information can often help them improve their well-being.",
    "There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.",
    "People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.",
    "Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.",
    "Similar initiatives in India would be capable of saving lives.",
    "The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.",
    "There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.",
    "The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.",
    "There need to be steps taken to make more of the content which exists online interpretable to people in these communities.",
    "Lack of access to other related documents deprives them of basic information.",
    "There is huge potential for language technologies to be involved in content creation and information access.",
    "Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language."
  ],
  "overview": [
    "India is a highly multilingual society and home to some of the largest language communities in the world. 6 out of 20 most-spoken (native) languages in the world are Indic.",
    "In this paper, we examine and analyze the challenges associated with developing and introducing language technologies to low-resource language communities.",
    "While doing so, we bring to light the successes and failures of past work in this area, challenges being faced in doing so, and what they have achieved.",
    "Throughout this paper, we take a problem-facing approach and describe essential factors which the success of such technologies hinges upon.",
    "We present the various aspects in a manner which clarify and lay out the different tasks involved, which can aid organizations looking to make an impact in this area.",
    "We take the example of Gondi, an extremely-low resource Indian language, to reinforce and complement our discussion.",
    "Technology pervades all aspects of society and continues to change the way people access and share information, learn and educate, as well as provide and access services.",
    "Language is the main medium through which such transformational technology can be integrated into the socioeconomic processes of a community.",
    "Natural Language Processing (NLP) and Speech systems, therefore, break down barriers and enable users and whole communities with easy access to information and services.",
    "We want to build models that enable people to read the news that was not written in their language, ask questions about their health when they do not have access to a doctor, etc.",
    "And while these technology applications are more and more ubiquitous for languages with a lot of data, a larger majority of languages remain resource-poor and bereft of such systems.",
    "Thus, by excluding these languages from reaping the benefits of the advancements in language technology, we marginalize the already vulnerable groups even further.",
    "Despite the large numbers of users, most of these languages have very little data available.",
    "In a vast country like India, access to information thus becomes a huge concern.",
    "In this paper, we take the position that the current direction of advanced language technology towards extremely high data requirements can have severe socio-economic implications for a majority of language communities in the world.",
    "We focus on specific aspects of designing and building systems and applications for low resource languages and their speech communities to exemplify viable social impact through language technology.",
    "We begin by discussing the aspect of information exchange, which is the core motivation behind enabling low-resource language communities.",
    "We then steer our analysis towards the design and creation of an interface for people in these communities to simplify and enrich the process of information exchange.",
    "Finally, we gather insights about how to deploy these technologies to ensure extensive impact by studying and taking inspiration from existing technological deployments.",
    "We believe that the components discussed in the sections below encapsulate the spectrum of issues surrounding this field and that all future discussions in this area will also fall under the umbrella of these categories.",
    "We believe that by focusing on Gondi, we will not only empower the Gondi community but more importantly, understand and create a pipeline or framework which can serve as a clear guide for potential ventures which plan on introducing disruptive language technologies in under-served communities."
  ]
}
```

### JSON target (983 stored tokens)

```json
{
  "methods": [
    "The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.",
    "The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.",
    "A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.",
    "At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).",
    "People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.",
    "As a result, they miss out on crucial knowledge required to improve their well-being.",
    "There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).",
    "Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.",
    "Providing more individuals access to the online repositories of information can often help them improve their well-being.",
    "There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.",
    "People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.",
    "Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.",
    "Similar initiatives in India would be capable of saving lives.",
    "The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.",
    "There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.",
    "The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.",
    "There need to be steps taken to make more of the content which exists online interpretable to people in these communities.",
    "Lack of access to other related documents deprives them of basic information.",
    "There is huge potential for language technologies to be involved in content creation and information access.",
    "Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.",
    "Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.",
    "We can observe that for low resource languages, there is considerable difficulty in adopting these tools.",
    "Machine Translation can potentially be used as a fix to bridge the gap.",
    "Translation engines can help in translating documents from minority languages to majority languages.",
    "Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.",
    "There is a need to generate digital information and content for low-resource languages.",
    "Efforts to digitize content in India have been conducted in the past few years.",
    "For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.",
    "IMPRINT is a similar initiative created by the Ministry of Human Resource Development (MHRD) to drive further research towards addressing such challenges.",
    "The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents.",
    "Digital India library is a project that aims towards digitizing books and making them available online.",
    "Apart from printed books, a lot of ancient literature is written on palm leaves.",
    "More initiatives such as these will help preserve and revive a number of languages that are part of the Indian heritage.",
    "Data collection via crowdsourcing can be a challenge for low resource languages, primarily due to the expensive nature of the task coupled with the lack of commercial demand for such data.",
    "Thus, collecting this data at low cost becomes an important priority.",
    "Project Karya is a crowdsourcing platform which provides digital work to low-income workers.",
    "Although the data quality can be a concern, promising results have shown otherwise.",
    "Recently, collection of Marathi speech data is also being conducted.",
    "In a similar fashion, Navana Tech, a startup, has been collecting data in mid and low-resource languages of verbal banking queries so that they can be integrated into various banking application platforms for financial inclusion.",
    "The collection of data in an extremely low-resource language like Gondi can be particularly tricky, additionally considering the fact that Gondi does not have an official script.",
    "Pratham Books is a non-profit organization which aims to democratize access to books for children.",
    "The design of a user-friendly interface plays a very crucial role in ensuring that the deployed technology encompasses all strata of society."
  ]
}
```

## 24. Unsung Challenges of Building and Deploying Language Technologies for Low Resource Language Communities, chunk 3

QASPER paper `1912.03457`

### Source chunk

```text
[Paragraph 25; Deployment and Impact]
Integrating the usage of a language technology intervention into a community in a low-resource context requires much more simply introducing the technology. Unlike hardware interventions and innovations like solar panels or new agricultural tools, language technologies often rely on the delivery, exchange, and utilization of information, which is much less tangible than physical solutions. This is especially for people with limited previous exposure to digital technology. Upon observing a selection of language-based interventions that were deployed in low-resource contexts, we observed that the most successful deployments of technologies tended to have three components of success. They: 1) Initially launched by seeding with target communities, 2) Worked closely to engage the community itself with the technology and information, and 3) Provided a strong incentive structure to adapt the technology - this incentive could be as simple as payments or as complex as communicated benefits from the technology.

[Paragraph 26; Deployment and Impact ::: Case Studies]
In this section, we will be reviewing and comparing three separate technological systems, Learn2Earn BIBREF25, Mobile Vaani BIBREF13, and the Climate and Agriculture Information Service (CAIS)BIBREF26, and see how they utilized the rules of successful deployment outlined above. Learn2Earn, developed by Microsoft Research, is a simple IVR based mobile language technology app which uses quizzes to educate people and spread public awareness campaigns, launched initially in rural central India. Mobile Vaani is a large-scale and broad community-based IVR media exchange platform, developed by the NGO Gram Vaani. It currently has over 100,000 unique monthly active users, and processes 10,000 calls per day across the three Indian states of Bihar, Jharkhand, and Madhya Pradesh. Finally, the CAIS system is an SMS-based information delivery system designed for farmers who live in a rural, low-resource and no connectivity agricultural village on the Char Islands in the Bangladeshi Chalan Beel Wetland. This application provides weather data and agricultural advice to farmers on a periodic basis and was developed by a collaboration between mPower and two local NGOs. After designing the platform in accessible ways, each deployment process began with the seeding within a target community within itself. All examples that we studied became successful only after a small scale launch of their product. These launches occurred in different ways but were all based on targeting a starting group of users and incentivizing them to utilize and share the product. The initial users were people who were somewhat fluent in the technology (either through training or existing knowledge), and who knew of or had specialized needs that the technology could address.

[Paragraph 27; Deployment and Impact ::: Case Studies ::: Learn2Earn]
Learn2Earn was built as a tech-enabled information dissemination system; its original information awareness campaign centred on informing farmers about their rights as guaranteed in India’s Forest Rights act. Because of the nature of their message content and delivery, the researchers decided to seed the platform with a single advertisement on an existing IVR channel already utilized by farmers. This advertisement reached 150 people, and provided them with distinct financial incentives to both call the platform, and invite friends to the platform. While only 17 of the original listeners of the advertisement went on to call the number, those respondents were members of the relevant community (farmers who were familiar with IVR technology) and were networked through family and friendships to additional ideal users of the platform. Within 7 weeks, the incentive structure allowed the platform to spread from the original 17 users to over 17,000, with little influence from the platform respondents. BIBREF25

[Paragraph 28; Deployment and Impact ::: Case Studies ::: Mobile Vaani]
Mobile Vaani initially tried to launch in 2011 by encouraging employees from their partner NGOs to distribute their platform. The platform was initially imagined as a voice-based, inclusive medium for communities to express their grievances and communicate with each other digitally. The initial employees who recruited for the platform were not from the community but did work closely with them regularly. While there was some initial success in the launch, the mobile Vaani Team were unable to grow at a significant pace because they informed the end-users about their intended design and usage of the technology, which “set unrealistic expectations of the platform in the minds of the participating users” after the technology could not be used in the exact way that it was encouraged. A few months later, the platform decided to re-launch and expand by recruiting a series of trained and compensated volunteers from a variety of communities that they hoped to engage. During the second “launch,” the community members were able to learn about the platform, and adapt it to their specific use cases. The platform began to gain popularity during a teacher’s strike in the state of Jharkhand – where a specific use case for expressing grievances powered by the community arose.

[Paragraph 29; Deployment and Impact ::: Case Studies ::: CAIS]
The CAIS platform launched in direct collaboration with the NGO partner for the village – every available farmer registered their name, number, and crop type with the NGO partner – and consequently the target population was integrated from the start. As the programs grew, each engaged with the community on a high level. In the case of all three platforms, a specific population, and a very specific understanding of that population’s needs had to be identified before the platform could be relatively effective. Even after the deployment of the platform, care and close integration with community systems had to be done. The village in which CAIS worked had a system of self-empowerment groups, that had been organized by the NGO. Each group had a leader; and while not every villager in each group had a basic phone, every group leader did. Consequently, the researchers behind CAIS worked to ensure that every group leader was engaged in with CAIS and that they would relay their CAIS informational updates to the villagers that they lead. Similarly, the CAIS researchers worked closely with village leaders to determine who was able to access the information in SMS form and deployed informational physical posters as a substitute to those portions of the village population who could not. This intensive work led to the successful adaptation of technology to the benefit of the farmer’s yields. The researchers behind the Vaani system also continued to expand the system through a local network of volunteers. BIBREF13

[Paragraph 30; Deployment and Impact ::: Case Studies ::: CGNET Swara]
CGNet Swara, which we introduced earlier in this paper, also increased their initial participation by engaging with the wider community by holding in-person training and awareness sessions. They have conducted over 50 workshops, and have trained more than 2,000 members of various communities BIBREF12. Outreach activities such as these also allowed an increased spread of awareness via word-of-mouth. From these examples, it is clear to see that community engagement is the absolute key to spreading technology. Incentives –both monetary and situational – are a huge way that these platforms were able to engage their initial users. Incentives served to empower individuals to become champions of the platform and increased the enabled them to use their knowledge of the community and existing peer networks to deliver the technology where it was needed. All platforms used incentives of some sort; Learn2Earn used a direct payment for recruitment + participation, and also delivered relevant topics to the users. Mobile Vaani provided financial incentives to the volunteers who mobilized to evangelize the product. CAIS did not provide monetary incentives but instead brought technology that had an actionable and tangential impact on the daily lives of farmers. With the deployment of these technologies, direct needs of the population were solved.

[Paragraph 31; Conclusion]
The boost in recent advancements in NLP research has started breaking down communication and information barriers. This, coupled with in-depth studies on the socio-economic benefits of enabling less-connected communities with technology, provides a strong argument for increasing investment in this area. It is promising to observe increased innovation and steady progress in the empowerment of rural communities using language tools. Increased exposure to the challenges and works in this area can catalyse developments in improving inclusion and information dissemination. We hope that this paper will provide pointers in the right direction for potential ventures that plan on introducing disruptive language technologies to marginalized communities.
```

### Previous prose notebook

```text
[Methods]
- The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.
- The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.
- A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.
- At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).
- People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.
- As a result, they miss out on crucial knowledge required to improve their well-being.
- There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).
- Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.
- Providing more individuals access to the online repositories of information can often help them improve their well-being.
- There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.
- People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.
- Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.
- Similar initiatives in India would be capable of saving lives.
- The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.
- There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.
- The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.
- There need to be steps taken to make more of the content which exists online interpretable to people in these communities.
- Lack of access to other related documents deprives them of basic information.
- There is huge potential for language technologies to be involved in content creation and information access.
- Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.
- Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.
- We can observe that for low resource languages, there is considerable difficulty in adopting these tools.
- Machine Translation can potentially be used as a fix to bridge the gap.
- Translation engines can help in translating documents from minority languages to majority languages.
- Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.
- There is a need to generate digital information and content for low-resource languages.
- Efforts to digitize content in India have been conducted in the past few years.
- For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.
- IMPRINT is a similar initiative created by the Ministry of Human Resource Development (MHRD) to drive further research towards addressing such challenges.
- The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents.
- Digital India library is a project that aims towards digitizing books and making them available online.
- Apart from printed books, a lot of ancient literature is written on palm leaves.
- More initiatives such as these will help preserve and revive a number of languages that are part of the Indian heritage.
- Data collection via crowdsourcing can be a challenge for low resource languages, primarily due to the expensive nature of the task coupled with the lack of commercial demand for such data.
- Thus, collecting this data at low cost becomes an important priority.
- Project Karya is a crowdsourcing platform which provides digital work to low-income workers.
- Although the data quality can be a concern, promising results have shown otherwise.
- Recently, collection of Marathi speech data is also being conducted.
- In a similar fashion, Navana Tech, a startup, has been collecting data in mid and low-resource languages of verbal banking queries so that they can be integrated into various banking application platforms for financial inclusion.
- The collection of data in an extremely low-resource language like Gondi can be particularly tricky, additionally considering the fact that Gondi does not have an official script.
- Pratham Books is a non-profit organization which aims to democratize access to books for children.
- The design of a user-friendly interface plays a very crucial role in ensuring that the deployed technology encompasses all strata of society.
```

### Prose target (1,022 stored tokens)

```text
[Methods]
- The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.
- The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.
- A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.
- At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).
- While only 17 of the original listeners of the advertisement went on to call the number, those respondents were members of the relevant community (farmers who were familiar with IVR technology) and were networked through family and friendships to additional ideal users of the platform.
- Within 7 weeks, the incentive structure allowed the platform to spread from the original 17 users to over 17,000, with little influence from the platform respondents.
- Mobile Vaani initially tried to launch in 2011 by encouraging employees from their partner NGOs to distribute their platform.
- CGNet Swara, which we introduced earlier in this paper, also increased their initial participation by engaging with the wider community by holding in-person training and awareness sessions.
- Outreach activities such as these also allowed an increased spread of awareness via word-of-mouth.
- Incentives served to empower individuals to become champions of the platform and increased the enabled them to use their knowledge of the community and existing peer networks to deliver the technology where it was needed.
- CAIS did not provide monetary incentives but instead brought technology that had an actionable and tangential impact on the daily lives of farmers.
- People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.
- As a result, they miss out on crucial knowledge required to improve their well-being.
- There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).
- Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.
- Providing more individuals access to the online repositories of information can often help them improve their well-being.
- There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.
- People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.
- Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.
- Similar initiatives in India would be capable of saving lives.
- The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.
- There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.
- The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.
- There need to be steps taken to make more of the content which exists online interpretable to people in these communities.
- Lack of access to other related documents deprives them of basic information.
- There is huge potential for language technologies to be involved in content creation and information access.
- Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.
- Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.
- We can observe that for low resource languages, there is considerable difficulty in adopting these tools.
- Machine Translation can potentially be used as a fix to bridge the gap.
- Translation engines can help in translating documents from minority languages to majority languages.
- Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.
- There is a need to generate digital information and content for low-resource languages.
- Efforts to digitize content in India have been conducted in the past few years.
- For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.
- The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents.
[Results]
- Increased exposure to the challenges and works in this area can catalyse developments in improving inclusion and information dissemination.
- The boost in recent advancements in NLP research has started breaking down communication and information barriers.
- We hope that this paper will provide pointers in the right direction for potential ventures that plan on introducing disruptive language technologies to marginalized communities.
```

### Previous JSON notebook

```json
{
  "methods": [
    "The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.",
    "The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.",
    "A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.",
    "At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).",
    "People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.",
    "As a result, they miss out on crucial knowledge required to improve their well-being.",
    "There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).",
    "Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.",
    "Providing more individuals access to the online repositories of information can often help them improve their well-being.",
    "There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.",
    "People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.",
    "Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.",
    "Similar initiatives in India would be capable of saving lives.",
    "The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.",
    "There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.",
    "The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.",
    "There need to be steps taken to make more of the content which exists online interpretable to people in these communities.",
    "Lack of access to other related documents deprives them of basic information.",
    "There is huge potential for language technologies to be involved in content creation and information access.",
    "Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.",
    "Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.",
    "We can observe that for low resource languages, there is considerable difficulty in adopting these tools.",
    "Machine Translation can potentially be used as a fix to bridge the gap.",
    "Translation engines can help in translating documents from minority languages to majority languages.",
    "Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.",
    "There is a need to generate digital information and content for low-resource languages.",
    "Efforts to digitize content in India have been conducted in the past few years.",
    "For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.",
    "IMPRINT is a similar initiative created by the Ministry of Human Resource Development (MHRD) to drive further research towards addressing such challenges.",
    "The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents.",
    "Digital India library is a project that aims towards digitizing books and making them available online.",
    "Apart from printed books, a lot of ancient literature is written on palm leaves.",
    "More initiatives such as these will help preserve and revive a number of languages that are part of the Indian heritage.",
    "Data collection via crowdsourcing can be a challenge for low resource languages, primarily due to the expensive nature of the task coupled with the lack of commercial demand for such data.",
    "Thus, collecting this data at low cost becomes an important priority.",
    "Project Karya is a crowdsourcing platform which provides digital work to low-income workers.",
    "Although the data quality can be a concern, promising results have shown otherwise.",
    "Recently, collection of Marathi speech data is also being conducted.",
    "In a similar fashion, Navana Tech, a startup, has been collecting data in mid and low-resource languages of verbal banking queries so that they can be integrated into various banking application platforms for financial inclusion.",
    "The collection of data in an extremely low-resource language like Gondi can be particularly tricky, additionally considering the fact that Gondi does not have an official script.",
    "Pratham Books is a non-profit organization which aims to democratize access to books for children.",
    "The design of a user-friendly interface plays a very crucial role in ensuring that the deployed technology encompasses all strata of society."
  ]
}
```

### JSON target (989 stored tokens)

```json
{
  "methods": [
    "The Government of India launched the Digital India initiative in 2015, which aims to digitize government documents in one of India's 120+ local languages.",
    "The Regional Mega Scan Centre (RMSC) at IIIT Hyderabad has digitized over 100,000 books, one-third of which are in Indian Languages and additionally, they have also digitized text from scans of palm leaves.",
    "A 96.7% accuracy of annotation was yielded, proving that there is potential in this area.",
    "At the end of this workshop, approximately 200 books were translated from Hindi to Gondi (Devanagiri script).",
    "While only 17 of the original listeners of the advertisement went on to call the number, those respondents were members of the relevant community (farmers who were familiar with IVR technology) and were networked through family and friendships to additional ideal users of the platform.",
    "Within 7 weeks, the incentive structure allowed the platform to spread from the original 17 users to over 17,000, with little influence from the platform respondents.",
    "Mobile Vaani initially tried to launch in 2011 by encouraging employees from their partner NGOs to distribute their platform.",
    "CGNet Swara, which we introduced earlier in this paper, also increased their initial participation by engaging with the wider community by holding in-person training and awareness sessions.",
    "Outreach activities such as these also allowed an increased spread of awareness via word-of-mouth.",
    "Incentives served to empower individuals to become champions of the platform and increased the enabled them to use their knowledge of the community and existing peer networks to deliver the technology where it was needed.",
    "CAIS did not provide monetary incentives but instead brought technology that had an actionable and tangential impact on the daily lives of farmers.",
    "People living in less connected areas are often unable to get the kind of information they need, due to various socio-economical and technological barriers.",
    "As a result, they miss out on crucial knowledge required to improve their well-being.",
    "There are three co-dependent aspects woven into the fabric of information exchange - access of information, quality and coverage of the information and methods to create and digitize available knowledge (generation).",
    "Less-connected and technologically underdeveloped areas often suffer from the limited accessibility of up-to-date information.",
    "Providing more individuals access to the online repositories of information can often help them improve their well-being.",
    "There are some situations particularly during natural calamities where the absence of notifications about potentially disaster-prone areas can result in life and death situations of individuals.",
    "People in regions with sparse connectivity often fall victim to these incidents due to lack of timely updates.",
    "Using technical platforms to support the spread of information to these regions is an important goal to keep in mind.",
    "Similar initiatives in India would be capable of saving lives.",
    "The daily function and health of individuals in a community can be influenced positively by the dissemination of relevant information.",
    "There are considerable challenges, however, to ensure that these solutions are inclusive and accessible to low-literate and less-connected users.",
    "The process of enabling more low-resource language communities with tools to access online information alone is not sufficient.",
    "There need to be steps taken to make more of the content which exists online interpretable to people in these communities.",
    "Lack of access to other related documents deprives them of basic information.",
    "There is huge potential for language technologies to be involved in content creation and information access.",
    "Further, more accurate retrieval methods can help the user get relevant information specific to their needs and context in their own language.",
    "Often, many state-of-the-art tools cannot be applied to low-resource languages due to the lack of data.",
    "We can observe that for low resource languages, there is considerable difficulty in adopting these tools.",
    "Machine Translation can potentially be used as a fix to bridge the gap.",
    "Translation engines can help in translating documents from minority languages to majority languages.",
    "Doing so allows us to leverage the existing body of work in NLP done on resource-rich languages and subsequently apply it to the resource-poor languages, thereby foregoing any attempt to reinvent the wheel for these languages.",
    "There is a need to generate digital information and content for low-resource languages.",
    "Efforts to digitize content in India have been conducted in the past few years.",
    "For instance, the IMPACT project by the European Union was a large scale digitization project which helped push a lot of innovative work towards OCR and language technology for historical text retrieval and processing.",
    "The recent advancements in OCR technologies can propel efforts to digitize more handwritten documents."
  ],
  "results": [
    "Increased exposure to the challenges and works in this area can catalyse developments in improving inclusion and information dissemination.",
    "The boost in recent advancements in NLP research has started breaking down communication and information barriers.",
    "We hope that this paper will provide pointers in the right direction for potential ventures that plan on introducing disruptive language technologies to marginalized communities."
  ]
}
```

