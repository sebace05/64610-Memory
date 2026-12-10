# Completed LongBench Qasper evaluations

All eight public blocks are complete at each of 512, 1,024 and 2,048 notebook tokens. Every budget covers the same 200 questions from 148 papers. Each case links the source passages, every paragraph and JSON rewrite, the original evidence annotations and the readers’ answers.

[Browse the questions](#question-index) · [Prediction table, 3,400 rows](predictions.csv) · [All scored results and controls](results/README.md) · [Stock review pages](../longbench-qasper-stock-notebooks/README.md) · [Raw run archives](raw)

| Tuned reader and notebook budget | Paragraph F1 | JSON F1 | Full-article F1, same reader |
|---|---:|---:|---:|
| 512, original | 24.64 | 24.49 | 40.53 |
| 1,024, original | 28.72 | 29.02 | 43.77 |
| 2,048, original | 30.04 | 29.89 | 40.47 |
| 1,024, evidence-trained | 33.89 | 33.31 | 45.84 |

The stock full-article reader scored 44.70 on these questions. The two 1,024-token readers answered from the same notes. The [paired estimates and intervals](results/all-budgets.json) keep questions about each paper together.

## Notebook coverage

| Notebook allowance | Audited public blocks | Papers | Questions | Notebook histories | Updates | Fallbacks |
|---:|---|---:|---:|---:|---:|---:|
| 512 | 0, 1, 2, 3, 4, 5, 6, 7 | 148 | 200 | 296 | 894 | 83 |
| 1,024 | 0, 1, 2, 3, 4, 5, 6, 7 | 148 | 200 | 296 | 894 | 37 |
| 2,048 | 0, 1, 2, 3, 4, 5, 6, 7 | 148 | 200 | 296 | 894 | 23 |

The 888 tuned histories contain 2,682 writer updates. Each stored state follows its recorded predecessor. The combined CSV includes eight tuned notebook conditions, four tuned full-article readers and five stock baselines. Each system contributes exactly 200 predictions.

## Reviewing a case

Open a question in the index. With the references and predictions folded, follow the needed fact through the source passages and notebook updates. Record the paper ID, question ID, budget, format and first relevant update. Check whether the fact entered the notebook, survived the final rewrite, and supported what the reader eventually answered. A fallback repeats the preceding valid note. Some questions depend on a table or figure missing from the released text.

Expand **References and reader answers** to compare predictions with every accepted reference. F1 measures token overlap and can penalize an equivalent abbreviation or credit an incomplete list. The JSON next to each paper contains exact stored strings, source chunks, native QASPER annotations, update events and unrounded F1 on a 0–1 scale. The Markdown pretty-prints the JSON notes for reading. No model calls are needed to use this handoff.

Two examples with all three budgets are [the language of the OLID tweets](papers/8ffb1640814f38.md) and [the English–German translation experiment](papers/2772fa21db4322.md). Each question has an expandable panel with the passages its QASPER annotators cited.

[Run identities and archive hashes](manifest.json) · [Released examples](../../data/longbench-qasper-memory-a10-v1/qasper.jsonl) · [Earlier partial snapshot](https://github.com/sebace05/64610-Memory/tree/a0c79c46bc3efcb002cf76693e38cf9a8d4b6369/handoff/longbench-qasper-tuned-notebooks)

## Question index

| Block | Question | Native paper ID | Available notebook budgets |
|---:|---|---|---|
| 0 | [What are the languages they use in their experiment?](papers/00f62da9de9758.md#q-443d051a54d96c296d9135dad3794d09f89ff91d6433d092) | 2004.04721 | 512, 1024, 2048 |
| 0 | [Which languages are similar to each other?](papers/1200dfbaf212cc.md#q-93004cdb0e6d24f5de0568ed952fd50655e42900dc9dbfdb) | 1911.07555 | 512, 1024, 2048 |
| 0 | [What is the GhostVLAD approach?](papers/1704f1d50b2554.md#q-db6c4d611b78c840972b57ee0b245003566b982feaff1084) | 2002.01664 | 512, 1024, 2048 |
| 0 | [Which 7 Indian languages do they experiment with?](papers/1704f1d50b2554.md#q-5acdda9ea1342cee04400bab5f4e3d23f394c14fa42f784d) | 2002.01664 | 512, 1024, 2048 |
| 0 | [Do they test their framework performance on commonly used language pairs, such as English-to-German?](papers/2772fa21db4322.md#q-d1d93cefe6e2c643ecf128643f9362e3fa137ff54253a3ec) | 1611.04798 | 512, 1024, 2048 |
| 0 | [How many users do they look at?](papers/2cc2b77f9f35b5.md#q-18576b9ee9994a46dc0c7d916a009ff6d0964991541010ee) | 1612.08205 | 512, 1024, 2048 |
| 0 | [What model did they use for their system?](papers/2cc2b77f9f35b5.md#q-679cbfcf05ceb304bfbc0f4ea24597aeff90611a76a374a2) | 1612.08205 | 512, 1024, 2048 |
| 0 | [Which component is the least impactful?](papers/2ea2e50d721680.md#q-c6bf18dbbe6ad2c777f3b2db9f35a1b23c9e3ec2d138b186) | 1908.06267 | 512, 1024, 2048 |
| 0 | [Which methods are considered to find examples of biases and unwarranted inferences??](papers/490449da0cf082.md#q-c6464e3b2dbf1c8412496fdef56cafcccd0ccb9dd1937886) | 1605.06083 | 512, 1024, 2048 |
| 0 | [what previous RNN models do they compare with?](papers/49d0688adeda5c.md#q-eeab2b9167f294f68d3058752acc01e1145eb7d89437d5c4) | 1808.09029 | 512, 1024, 2048 |
| 0 | [What are the three regularization terms?](papers/6429ddeb179844.md#q-159a474e0a7155a2d0b984cbb5215cdc853d721605b90154) | 1503.00841 | 512, 1024, 2048 |
| 0 | [How do they define robustness of a model?](papers/6429ddeb179844.md#q-6f949074854fa472b5be66cc1c3cf9d2c3dfe301bd437515) | 1503.00841 | 512, 1024, 2048 |
| 0 | [What NLP tasks do they consider?](papers/6429ddeb179844.md#q-eb64a6b64d9837a23cd1824be1986861b0b23d98ff1c52b1) | 1503.00841 | 512, 1024, 2048 |
| 0 | [what were the baselines?](papers/7b23cfa70e8aa1.md#q-39352d304bd452de69fcc492ad458b72614e329b4509eb48) | 1904.03288 | 512, 1024, 2048 |
| 0 | [On top of BERT does the RNN layer work better or the transformer layer?](papers/89376fc48caf74.md#q-d696cd0b146419d53d72071d8b8949fc562ea4addb87eb96) | 1910.10781 | 512, 1024, 2048 |
| 0 | [What datasets did they use for evaluation?](papers/89376fc48caf74.md#q-466bd29bcab1cdfdef327777808236bd2677e2a54414a32a) | 1910.10781 | 512, 1024, 2048 |
| 0 | [What are the datasets used for evaluation?](papers/8bd512af0c4c37.md#q-8fa5af6a36dd0b6b73900b2ec6f6e43a652a3e7d2b827a58) | 1908.08345 | 512, 1024, 2048 |
| 0 | [What sentiment classification dataset is used?](papers/9a6b2c2de39065.md#q-e7efd3969adf95459805233e580d6e0c7539a4de09b4441e) | 1611.01576 | 512, 1024, 2048 |
| 0 | [Does the paper explore extraction from electronic health records?](papers/af9cda93774cc0.md#q-901f735b1582acacb606002ab77c6c7a3fe6017d38349aa2) | 1705.05437 | 512, 1024, 2048 |
| 0 | [What cyberbulling topics did they address?](papers/b1a5c5c0156828.md#q-b805e336d2e8cce895100cfde3a536e632ddd5296ddece21) | 1801.06482 | 512, 1024, 2048 |
| 0 | [What are the 12 languages covered?](papers/d3ac91b457a20b.md#q-388c857ed1b4175e114a0ce9f3489766797a32cd183f10ff) | 2003.04866 | 512, 1024, 2048 |
| 0 | [which lstm models did they compare with?](papers/df748158dc9955.md#q-3598040772b4950e6241b50125f7ab7038a8149060e3c381) | 1703.07090 | 512, 1024, 2048 |
| 0 | [What language model architectures are used?](papers/f50d5473a1686f.md#q-0d39f8e4a71796ad340444ae3e5fe23b51beb9f47247d8a1) | 1903.09722 | 512, 1024, 2048 |
| 1 | [What is the model performance on target language reading comprehension?](papers/1b7fd29071b653.md#q-7fc2e4d78ed71fd9cb767560f9f8f69124754bf212e2e3dc) | 1909.09587 | 512, 1024, 2048 |
| 1 | [LDA is an unsupervised method; is this paper introducing an unsupervised approach to spam detection?](papers/1d2699adbcc941.md#q-091b4028a3b5e9d8248c58f17a62fd16c878da69693cfbfb) | 1604.08504 | 512, 1024, 2048 |
| 1 | [What is the benchmark dataset and is its quality high?](papers/1d2699adbcc941.md#q-9c46084d667b60a92a3cebfb8fa56436fa1497668ce2af56) | 1604.08504 | 512, 1024, 2048 |
| 1 | [By how much does their model outperform the state of the art results?](papers/26f13986c049c7.md#q-e419f2bff9d2ab7c3b60b3250caccd2d9ae1285ec3e8e818) | 1810.04635 | 512, 1024, 2048 |
| 1 | [How do they combine audio and text sequences in their RNN?](papers/26f13986c049c7.md#q-7e2663bb13493e18205f6aab469fee8b2a9df281a0ba0e2a) | 1810.04635 | 512, 1024, 2048 |
| 1 | [What metrics are used for evaluation?](papers/3174413df42bbc.md#q-3b069a546d5417be546f57d02981cf5ac68b4d3d6c55624a) | 2002.07306 | 512, 1024, 2048 |
| 1 | [Which sports clubs are the targets?](papers/4c1aa4b582fbaa.md#q-9694f6b846301d401e87c4d0456a400913361db16c05503c) | 1706.06894 | 512, 1024, 2048 |
| 1 | [What previous methods is their model compared to?](papers/535f47c8b21b58.md#q-b5481f9dfee2d9dd2154b3396a702c72f00b86508b001651) | 1908.05441 | 512, 1024, 2048 |
| 1 | [Do the authors hypothesize that humans' robustness to noise is due to their general knowledge?](papers/59f84d4deb6ff5.md#q-04174ea6c9849bfa946452cdbc20fc0c4ff9d27596099dcc) | 1809.03449 | 512, 1024, 2048 |
| 1 | [What datasets are used?](papers/7c5d0624b70140.md#q-7fb2af0c4759875dc623bdfa5024e13f06a9288f1930470a) | 1904.01548 | 512, 1024, 2048 |
| 1 | [What models are used in the experiment?](papers/8ffb1640814f38.md#q-32e71ab83380bf828bc42ff6e76f4e8ae42d356a6988a79c) | 1902.09666 | 512, 1024, 2048 |
| 1 | [In what language are the tweets?](papers/8ffb1640814f38.md#q-85a7083bae278e83df0fea37003937a9294638f488a18a83) | 1902.09666 | 512, 1024, 2048 |
| 1 | [How large is their data set?](papers/9ac12bea5535cf.md#q-ecf37304ab84334d46491b0bd3d8bdc7cda33d54a15870f0) | 1901.01010 | 512, 1024, 2048 |
| 1 | [What is te core component for KBQA?](papers/abe843b4411037.md#q-f028740d1aa46f5337578cc37bb55f6c8ac0864856b26096) | 1704.06194 | 512, 1024, 2048 |
| 1 | [On which benchmarks they achieve the state of the art?](papers/abe843b4411037.md#q-9de7829de79f59d8deeb2d8ecc1652d081394c258cbce691) | 1704.06194 | 512, 1024, 2048 |
| 1 | [How do they match words before reordering them?](papers/b1a7f83050f7b3.md#q-d7fcca67f5487a55282f8217e4f05bc54ee67e2ddb578e73) | 1811.00383 | 512, 1024, 2048 |
| 1 | [What was the previous state of the art for this task?](papers/b2117dfa3600b3.md#q-37555b3a43b9c65a02a522310fe737913a5863a33bf81c32) | 1905.10851 | 512, 1024, 2048 |
| 1 | [What type of classifiers are used?](papers/cad6176f1f386c.md#q-4a244628cbffa02d2240d412aeeed45c53fec95e66595a00) | 1912.00667 | 512, 1024, 2048 |
| 1 | [what NMT models did they compare with?](papers/e3748a88e6d322.md#q-1614ea21f8d039debfc655015f8133d0ef220837804ddf62) | 1808.03738 | 512, 1024, 2048 |
| 1 | [Where does the ancient Chinese dataset come from?](papers/e3748a88e6d322.md#q-72bf7a9599ea8ea1cf309f0dfe07f16f2e05d59ff82f4a37) | 1808.03738 | 512, 1024, 2048 |
| 1 | [What argument components do the ML methods aim to identify?](papers/f3033a0bc264a5.md#q-90b2dc5aba0e95b2f541da4efa36c414b93bb33d56f2c31e) | 1601.02403 | 512, 1024, 2048 |
| 1 | [What other sentence embeddings methods are evaluated?](papers/f5b05f655f3cfb.md#q-c509e3bda123ac08967781ad78a55a157b876e9d0aa97adc) | 1908.10084 | 512, 1024, 2048 |
| 1 | [Which hyperparameters were varied in the experiments on the four tasks?](papers/f5fff885e21d55.md#q-9c415874c0c9fba5d1111bf3d9cb379fcbeff17fcccb560a) | 1705.01265 | 512, 1024, 2048 |
| 2 | [What kind of stylistic features are obtained?](papers/0106eba4f14548.md#q-036bfbdbfff8294f59afd5860663bbb4349924c9853b2151) | 1701.05574 | 512, 1024, 2048 |
| 2 | [What traditional linguistics features did they use?](papers/0106eba4f14548.md#q-ed98266f89745750cb92ebc16c941888f1b0291d405d14e2) | 1701.05574 | 512, 1024, 2048 |
| 2 | [What is a semicharacter architecture?](papers/075a03802d56f7.md#q-715229da03cdd7077f0ea02c5b4f67489abe24d42e4ece22) | 1905.11268 | 512, 1024, 2048 |
| 2 | [Do they employ their indexing-based method to create a sample of a QA Wikipedia dataset?](papers/384b5551652b01.md#q-be6e56c9310a931e883d529da75b125058563bcf4d8d16d0) | 1801.02073 | 512, 1024, 2048 |
| 2 | [Are the images from a specific domain?](papers/3a7703dd4995bf.md#q-df3b5e07ec132472a8fc5b7f30b6ce3d942c8488a3d8ff7c) | 1912.08960 | 512, 1024, 2048 |
| 2 | [How were the human judgements assembled?](papers/46654aec1f5d57.md#q-1a1daeb5809cde7c7131d972f42ee43654a378c78d5182c8) | 1612.02482 | 512, 1024, 2048 |
| 2 | [What is the tagging scheme employed?](papers/4a189ff9c9480a.md#q-c276162e5903240b254238163922fb0ef59df8b8c706790f) | 1909.00175 | 512, 1024, 2048 |
| 2 | [What baselines do they compare with?](papers/4a189ff9c9480a.md#q-2561836b391d69be52ba4d97583238407f2fa80afef9a15b) | 1909.00175 | 512, 1024, 2048 |
| 2 | [How is the ground truth for fake news established?](papers/4ba1808cd160ee.md#q-3ac3eef636db11635a21a61804cb28e92c546a5686dd1e12) | 1712.05999 | 512, 1024, 2048 |
| 2 | [What is their definition of tweets going viral?](papers/4ba1808cd160ee.md#q-51cd01004f7bc29798a9671b991c5223ada1d40ccb8141e0) | 1712.05999 | 512, 1024, 2048 |
| 2 | [What were their distribution results?](papers/4ba1808cd160ee.md#q-5663b4bd81cbb6b052e49e8df64f91f4fa3146f4067b2f94) | 1712.05999 | 512, 1024, 2048 |
| 2 | [Which dataset do they use?](papers/5fe0f0e8a7749d.md#q-f3b5a2a6642523c5347d7612ee64a3378c6592ea58a0857e) | 1706.09673 | 512, 1024, 2048 |
| 2 | [what are the existing approaches?](papers/7e6f6262aadebe.md#q-a80067307d72e349f14a1f6765d914acf0b43764afe77ab7) | 1810.12091 | 512, 1024, 2048 |
| 2 | [what dataset is used in this paper?](papers/7e6f6262aadebe.md#q-3f3d64d45cd4761fa7a9da94fbc4c41b27f3a7b856117638) | 1810.12091 | 512, 1024, 2048 |
| 2 | [What embedding techniques are explored in the paper?](papers/828e1927cf0926.md#q-710f7452388fe5d22e2329697dbc4fa17d2c9a53daedafa6) | 1609.00559 | 512, 1024, 2048 |
| 2 | [What datasets are used?](papers/8a64cdd4f18648.md#q-f27a64d129091a6c8973c001ff789b8f68955b8ff0ae70af) | 1705.01214 | 512, 1024, 2048 |
| 2 | [What are strong baselines model is compared to?](papers/964d476624da8b.md#q-4f6f6dfa672ed697a94d1d1ee528e50645f01f568707b0b5) | 1910.14537 | 512, 1024, 2048 |
| 2 | [How does Gaussian-masked directional multi-head attention works?](papers/964d476624da8b.md#q-34e4bb298d4e2c19c2fce8670a00196cddd9f361eeb09a9a) | 1910.14537 | 512, 1024, 2048 |
| 2 | [How are models evaluated in this human-machine communication game?](papers/9d5b2acc8346d6.md#q-92da01e7242f30f5266e431b4269fee1b0ca5fcc23aee095) | 1911.06964 | 512, 1024, 2048 |
| 2 | [Which models did they experiment with?](papers/abf8d069e619ad.md#q-1b96562949f4722fed7766bb0be032ca10cb98c89192068f) | 1809.02279 | 512, 1024, 2048 |
| 2 | [What are the network's baseline features?](papers/b62b1db0586c8e.md#q-c6aff9577f2b48117cc4b4d11e8acfc1ffb55ec48717b69b) | 1610.08815 | 512, 1024, 2048 |
| 2 | [What type of evaluation is proposed for this task?](papers/b6d13ce2ff92a1.md#q-072d3de1a7122730a13a31db3eede4113af2d920814f0aaa) | 1704.04452 | 512, 1024, 2048 |
| 2 | [Was PolyReponse evaluated against some baseline?](papers/d9719c78ae54c9.md#q-f545e80cf01375e891406755e35019032cb4b7621338b707) | 1909.01296 | 512, 1024, 2048 |
| 2 | [By how much did they improve?](papers/e4e7543717ac09.md#q-680ef767fe2a990615d0bc1cb1bf5f7d23c8766209138826) | 1707.03569 | 512, 1024, 2048 |
| 2 | [What dataset did they use?](papers/e4e7543717ac09.md#q-981e544c9c90888f266707622e41e2c06b1b9b8ce6af525f) | 1707.03569 | 512, 1024, 2048 |
| 3 | [How large is the Twitter dataset?](papers/065acc445ab57c.md#q-a3aadf47eb153a70559416ba375c57883aec1538a2b17fb5) | 1911.01371 | 512, 1024, 2048 |
| 3 | [what language does this paper focus on?](papers/1499a1624a4f52.md#q-51b9066a5f2845e2fdf0d1dcde6833f70ae49ed01aa306db) | 1810.04428 | 512, 1024, 2048 |
| 3 | [by how much did their model improve?](papers/1499a1624a4f52.md#q-6b9d0c1e63714067fc0b54c024dc065e63f64cbaf44ab4d0) | 1810.04428 | 512, 1024, 2048 |
| 3 | [what are the sizes of both datasets?](papers/1499a1624a4f52.md#q-0ce1ee7ab0f1557704a9d7f937e6f5182c665687a3e2b0d9) | 1810.04428 | 512, 1024, 2048 |
| 3 | [Is it possible to convert a cloze-style questions to a naturally-looking questions?](papers/3387b04e363997.md#q-ca91b274c44baec976e7acbd926d7d823fd5a81e34dfcce1) | 1804.00720 | 512, 1024, 2048 |
| 3 | [Did they experiment with this new dataset?](papers/38a634c68d4fa2.md#q-43279ddf85ada1b163aa1b316a4df1418957058206501c26) | 1912.00903 | 512, 1024, 2048 |
| 3 | [What are the baselines?](papers/3e814f3a2a5920.md#q-d426a2d42f3dffc8771498ba64ed0e383b91939398e83dce) | 1611.03599 | 512, 1024, 2048 |
| 3 | [How many layers does the UTCNN model have?](papers/3e814f3a2a5920.md#q-c8ddf1d2e1192893ee5bf9e0ffdeb6762a7a2f719d299c28) | 1611.03599 | 512, 1024, 2048 |
| 3 | [What are two datasets model is applied to?](papers/3ed492ea59dd08.md#q-2589b46ee58a7600e17fa89a0d4fffd9a0faf1df49b3c035) | 1909.01362 | 512, 1024, 2048 |
| 3 | [Which basic neural architecture perform best by itself?](papers/484d15c0b88508.md#q-3dd2d62c046f3b559c34003f570ed35211000500b8f0145f) | 1909.06162 | 512, 1024, 2048 |
| 3 | [What is best performing model among author's submissions, what performance it had?](papers/484d15c0b88508.md#q-d25cf05e9fda9bdadb01c26a57122079766a565269fac749) | 1909.06162 | 512, 1024, 2048 |
| 3 | [What were the baselines?](papers/59fe5ecfd22e32.md#q-c9d48df129798d2aed0161fa805a289e5f75306af3e22336) | 2001.02885 | 512, 1024, 2048 |
| 3 | [How does their model improve interpretability compared to softmax transformers?](papers/67631a9f6fd1ea.md#q-8b6bf313950a892cbda035f2c7b3d8b01472ff34749f028d) | 1909.00015 | 512, 1024, 2048 |
| 3 | [What tasks are used for evaluation?](papers/67631a9f6fd1ea.md#q-11be2f14f540e957e9797cc962203b8186ca10561228f81f) | 1909.00015 | 512, 1024, 2048 |
| 3 | [where did they obtain the annotated clinical notes from?](papers/7fbb00ea3a7893.md#q-e7860b94e9aedb1f9b1e5a8839cb1424486c3f2dd69ee124) | 1912.06262 | 512, 1024, 2048 |
| 3 | [How does this approach compare to other WSD approaches employing word embeddings?](papers/92bd83eaef8ba1.md#q-5f00d4f6e62f4b99484eb78491f803f8143cc1b13ad33816) | 1911.06118 | 512, 1024, 2048 |
| 3 | [What can word subspace represent?](papers/a1b11d6e5ae734.md#q-26eccf323630722b689e91abd27fbbae0da4097e74865c33) | 1806.03125 | 512, 1024, 2048 |
| 3 | [How much improvement is gained from Adversarial Reward Augmented Maximum Likelihood (ARAML)?](papers/a8d3111f6fcf69.md#q-a8f155f6d0b86040e21fdb913b07c5fa675b82dbacc0674e) | 1908.07195 | 512, 1024, 2048 |
| 3 | [Why masking words in the decoder is helpful?](papers/b48e5e16fc3434.md#q-ea4db579b5224fe0fa413ee436a5f4f56777dfa3e25d99d7) | 1902.09243 | 512, 1024, 2048 |
| 3 | [What data was presented to the subjects to elicit event-related responses?](papers/c93365de1df309.md#q-ec83bdfec205fe7374404faa05fe5420a2a7922e251c573d) | 1904.04358 | 512, 1024, 2048 |
| 3 | [Which stock market sector achieved the best performance?](papers/d5be6d06d11c72.md#q-c47ca982b6c4681c4741d4708801fa79a3e1cab17d0a2c4a) | 1812.10479 | 512, 1024, 2048 |
| 3 | [What architecture does the encoder have?](papers/e47bea5ef93699.md#q-8595332098adaabcfd8ae199f754a9b06cdde08cdd4cc64a) | 1809.01541 | 512, 1024, 2048 |
| 3 | [What architecture does the decoder have?](papers/e47bea5ef93699.md#q-f755dcbd288905ec07a63f18ddee7ed22103c45e887a091e) | 1809.01541 | 512, 1024, 2048 |
| 3 | [How many different types of entities exist in the dataset?](papers/e482d0865ba305.md#q-ac6538e9c173ba7b453d6bf62480d56eb3761b5f6f73c328) | 1908.05828 | 512, 1024, 2048 |
| 3 | [What is the size of the dataset?](papers/e482d0865ba305.md#q-9c060535b14310dff1d863489d6ecd52f7ecffda0dcc9fcb) | 1908.05828 | 512, 1024, 2048 |
| 3 | [How many sentences does the dataset contain?](papers/e482d0865ba305.md#q-547c0b203cd3f5e26ebf4709ca03599db12e8d1bb08bc1ba) | 1908.05828 | 512, 1024, 2048 |
| 4 | [Which models/frameworks do they compare to?](papers/0898527b4e47c7.md#q-d999910bed46747299b4c315cc345dc978d979252f65d39e) | 1712.05608 | 512, 1024, 2048 |
| 4 | [How does proposed qualitative annotation schema looks like?](papers/1b3ecc85293454.md#q-894a0e08b526f2093c854d91c680190c898ae6acbc1ba131) | 2003.04642 | 512, 1024, 2048 |
| 4 | [What sentiment analysis dataset is used?](papers/25532784d34188.md#q-bae15e10e0f414a92fb0e943871ed25c3fc16183a3028012) | 2003.11645 | 512, 1024, 2048 |
| 4 | [How much data is needed to train the task-specific encoder?](papers/2578f282dddc54.md#q-2ecd2808617740f222a4e2f3b2df546da046d876b1580952) | 1905.07791 | 512, 1024, 2048 |
| 4 | [How much higher quality is the resulting annotated data?](papers/2578f282dddc54.md#q-8f650cd8021e553a4106d292af9908f29595f88fc39385b2) | 1905.07791 | 512, 1024, 2048 |
| 4 | [What is the attention module pretrained on?](papers/2cd25be0de1c62.md#q-ebd4ae480fe1596841b2132e96f40eac8437c800db8ef59e) | 1909.07575 | 512, 1024, 2048 |
| 4 | [What are the baselines?](papers/2cd25be0de1c62.md#q-ecb62b0ffa918a2faef02edcbcab0090da78c2c6e92612d1) | 1909.07575 | 512, 1024, 2048 |
| 4 | [What was the baseline for this task?](papers/40b556039ee3ae.md#q-03e03cd498cae30eb47667209de54bfe6545647ddfe4457d) | 1910.09982 | 512, 1024, 2048 |
| 4 | [What background do they have?](papers/41d322673a0acb.md#q-65f7bdb541fd6f01fe866dcf694891f92533186085fcba20) | 1907.01468 | 512, 1024, 2048 |
| 4 | [What features are used?](papers/52c6cee9b9c644.md#q-10f50fd914b227d12f503b3ef4ac5fe772e70f44557c17b5) | 1903.07406 | 512, 1024, 2048 |
| 4 | [How do they obtain psychological dimensions of people?](papers/561459edd7a994.md#q-43ffd7775c3b4a541e227c120bffcc7c7b31fb184ba94d69) | 1612.06685 | 512, 1024, 2048 |
| 4 | [What is the invertibility condition?](papers/5fe8bb792448b7.md#q-0e83a6f7ee840931e1851402cc87bd34f52fe8bfa4dc1cab) | 1808.09111 | 512, 1024, 2048 |
| 4 | [Do they evaluate only on English datasets?](papers/5fe8bb792448b7.md#q-2f457d7ab54cb1afc5be7e5171425354617f49b8f75d90fa) | 1808.09111 | 512, 1024, 2048 |
| 4 | [What datasets do they evaluate on?](papers/5fe8bb792448b7.md#q-dd771b6e98a15ceb55e41e4c6e948e1ab1248d51111fb5c1) | 1808.09111 | 512, 1024, 2048 |
| 4 | [How big is the difference in performance between proposed model and baselines?](papers/7b872ba2d0d0fc.md#q-c3dc6e575eeee19145547b339ae1c7af914dfde59a652000) | 1910.08293 | 512, 1024, 2048 |
| 4 | [which chinese datasets were used?](papers/82d4d92a861b23.md#q-6ab7a0f094ebc681c85b0bdbf251970c5fc6bc638da5e3b5) | 1906.10225 | 512, 1024, 2048 |
| 4 | [On what datasets are experiments performed?](papers/82f3470f946719.md#q-5f7af98db66df4388108e26cde4781423ca2580bb48de4fa) | 1910.06036 | 512, 1024, 2048 |
| 4 | [What metrics are used for evaluation?](papers/8f673b48b0058e.md#q-86c75d2a9157cb601a49f8424fa1e6e90fcd724132490bbd) | 1909.00105 | 512, 1024, 2048 |
| 4 | [What were their results on the new dataset?](papers/8f673b48b0058e.md#q-d3dac3676da5685f20bae39814f760368752f5bd8db93500) | 1909.00105 | 512, 1024, 2048 |
| 4 | [What are the baseline models?](papers/8f673b48b0058e.md#q-78ec3790de7582388e6f9f2e428ddd2f6cccef851a8fcd57) | 1909.00105 | 512, 1024, 2048 |
| 4 | [what is the source of the data?](papers/973d0855c09618.md#q-d230ce079b2e4ecf5d9a987fb750dcbc319a537bdcfcc3d4) | 1912.03627 | 512, 1024, 2048 |
| 4 | [what accents are present in the corpus?](papers/973d0855c09618.md#q-06feabc1e5ca23dbfd79cbb2ea42b436c85bf6ac6a8d4b14) | 1912.03627 | 512, 1024, 2048 |
| 4 | [Which toolkits do they use?](papers/aabe69dda92df0.md#q-4f1d5a7b6c42269c845959f8a8d7ef95cb7e0c122c9a721c) | 2002.04181 | 512, 1024, 2048 |
| 4 | [Is datasets for sentiment analysis balanced?](papers/aabe69dda92df0.md#q-188fe9331293312465b4564e11ab36dfbcb37191e62a969c) | 2002.04181 | 512, 1024, 2048 |
| 4 | [Ngrams of which length are aligned using PARENT?](papers/ae5c8ada4d5c1a.md#q-7e339da53449dbd58a1e815d55e440e712af6a1950f342b7) | 1906.01081 | 512, 1024, 2048 |
| 4 | [What other tasks do they test their method on?](papers/ba9d6840b42daf.md#q-c2df5ec4b6b7dd1c56e05d6b3c0e244d0c44d68f117caf0e) | 1605.03481 | 512, 1024, 2048 |
| 4 | [Do they report results only on English data?](papers/c21b83bb359fc7.md#q-db4afd55783aaf6d069c5228152492cf0804e9cf310cb238) | 1908.09246 | 512, 1024, 2048 |
| 5 | [Which baselines are used for evaluation?](papers/09a8bd3684c0ed.md#q-57de270868df43af983000c70076588676aaf9bfb5fbfca5) | 1909.03582 | 512, 1024, 2048 |
| 5 | [Do the hashtag and SemEval datasets contain only English data?](papers/0c1be0a4bce3ab.md#q-c109a25d23a8c5c95af8697ef1ac51cd3bee93c67521af6d) | 1906.00790 | 512, 1024, 2048 |
| 5 | [How is the dataset of hashtags sourced?](papers/0c1be0a4bce3ab.md#q-3278efeb1fb7f569dfd6ef8627cdefb5955b93b612fe2902) | 1906.00790 | 512, 1024, 2048 |
| 5 | [What does an individual model consist of?](papers/0f34db0247f6ec.md#q-aad6558e94d7056e2b8acd03fbdac6448c16b0bf28d1f033) | 1603.01514 | 512, 1024, 2048 |
| 5 | [Is WordNet useful for taxonomic reasoning for this task?](papers/21371768afd521.md#q-3ca65b23b3cb316653709b469b4a9b42b790e0350c76ae1a) | 1912.13337 | 512, 1024, 2048 |
| 5 | [Are the automatically constructed datasets subject to quality control?](papers/21371768afd521.md#q-a65a814bec0bd2085660d75fc5eeb39935a7cea44abab2b1) | 1912.13337 | 512, 1024, 2048 |
| 5 | [How large is the corpus?](papers/2b707472d0a460.md#q-3b3fcd0ee773501a21c5eb6159746fa29bdc3498329525e5) | 2003.13032 | 512, 1024, 2048 |
| 5 | [Does their NER model learn NER from both text and images?](papers/4641c9b3093797.md#q-b3d9af44008c13b316e929ad00b8eeea477fdbf5aa50eab7) | 1802.07862 | 512, 1024, 2048 |
| 5 | [What are method's improvements of F1 for NER task for English and Chinese datasets?](papers/5724368043143d.md#q-76f663a13234c9da9f1d78c72b52d73ab37da0977e0001d8) | 1911.02855 | 512, 1024, 2048 |
| 5 | [What are method improvements of F1 for paraphrase identification?](papers/5724368043143d.md#q-c624b6d8a5c2cbf6ad3c24de6e42d7b1b6504fe608ee3733) | 1911.02855 | 512, 1024, 2048 |
| 5 | [How are weights dynamically adjusted?](papers/5724368043143d.md#q-677dad703988e8f26b322211803fad38ffe9e58d1725f51a) | 1911.02855 | 512, 1024, 2048 |
| 5 | [What are the results from these proposed strategies?](papers/59187f3bb6c531.md#q-3c1ef39c9ae5336afa8c7d3501bd8d24dc655c17ebf6c75f) | 2002.08795 | 512, 1024, 2048 |
| 5 | [How is the political bias of different sources included in the model?](papers/700d0b98f22b5c.md#q-acb71edfecd0645219cfd258956141fe666557f8debad399) | 2002.12612 | 512, 1024, 2048 |
| 5 | [Which natural language(s) are studied in this paper?](papers/85e36e0d155129.md#q-03ac54754b9162f6632212ca481920db17fc953e73af3a1f) | 2003.11563 | 512, 1024, 2048 |
| 5 | [What language do they explore?](papers/8b40e7f0ad3ae7.md#q-aaaf5a6e22afc0f84ee63ab9e8dfe9484462ef105aa44ec6) | 1608.01884 | 512, 1024, 2048 |
| 5 | [What is the combination of rewards for reinforcement learning?](papers/9bbabd24a8439a.md#q-4eb3ad14a5fbb16b03f54ef42febd2f167f8b2a9f5a26343) | 1909.06200 | 512, 1024, 2048 |
| 5 | [What experiments are conducted?](papers/9bbabd24a8439a.md#q-78224546bfb859e5412a0d5ef1b030ea0b3844c9987c79ff) | 1909.06200 | 512, 1024, 2048 |
| 5 | [How effective is their NCEL approach overall?](papers/af26c34ca92de0.md#q-914ecea04fa73d3a61afe04a4dabd1dc5b80a0aa66784a9b) | 1811.08603 | 512, 1024, 2048 |
| 5 | [How is the quality of the data empirically evaluated? ](papers/b41a0ed6ba7554.md#q-bee3efb92996570d990ab04bfdf054835ef720b9dd1c6f5a) | 2002.01320 | 512, 1024, 2048 |
| 5 | [How big is Augmented LibriSpeech dataset?](papers/b41a0ed6ba7554.md#q-e73ea6012e4dfc66d353142915ef35e7ea2c315e1566adfe) | 2002.01320 | 512, 1024, 2048 |
| 5 | [Is Arabic one of the 11 languages in CoVost?](papers/b41a0ed6ba7554.md#q-b69e327bf637183397c7d975df8e1c45fa1ad9866b71e6d1) | 2002.01320 | 512, 1024, 2048 |
| 5 | [What additional features and context are proposed?](papers/b7b78956bd7438.md#q-9fb085a1f47673d1907f2378c90843b4b6e8622a14fe1fa9) | 1808.10245 | 512, 1024, 2048 |
| 5 | [What learning models are used on the dataset?](papers/b7b78956bd7438.md#q-bd9de91e4f20f4d0e8cbd1d442c97022e5410cc9a814aa0e) | 1808.10245 | 512, 1024, 2048 |
| 5 | [On which tasks do they test their conflict method?](papers/c51c7ae22cf7ea.md#q-e57ea6390f796b88ab34da666c6576609db900eb9d0d9b24) | 1906.08593 | 512, 1024, 2048 |
| 5 | [Do the answered questions measure for the usefulness of the answer?](papers/c80e6ea2a87913.md#q-37f06d3a413beef1661730ae1049e7adccd6308032ae1fc5) | 1703.04001 | 512, 1024, 2048 |
| 5 | [How is non-standard pronunciation identified?](papers/c81ecc30be5ff5.md#q-4b9e15e7e39589f3a953e9e6637e00c28269be034f93c00b) | 1912.01772 | 512, 1024, 2048 |
| 5 | [What accuracy does the proposed system achieve?](papers/cf098618276fcf.md#q-d022dfe02fb2a55b4baa40fe436f616aecd3f3ced1a58d7c) | 1801.05147 | 512, 1024, 2048 |
| 6 | [Do they use attention?](papers/08d3554e914096.md#q-f3aba3579b9e3373ce708f10b33510d6a198c3bae58c5ad7) | 1809.09194 | 512, 1024, 2048 |
| 6 | [Is SemCor3.0 reflective of English language data in general?](papers/0cc8f73bdbf9b9.md#q-3bb91d7f22ae15ff9fc6475233052ad0981ad7e812f7eaa7) | 1908.07245 | 512, 1024, 2048 |
| 6 | [Do they use large or small BERT?](papers/0cc8f73bdbf9b9.md#q-168484fbdc83fc2e0c374e1d92ed08edca0c33669cd88a33) | 1908.07245 | 512, 1024, 2048 |
| 6 | [what was the baseline?](papers/0effeaabad15bb.md#q-04af9dc96013a1bc7faecbc589f7ea5c207e92c7d9a3495e) | 1909.01383 | 512, 1024, 2048 |
| 6 | [how many humans evaluated the results?](papers/0effeaabad15bb.md#q-ea58638e132307bb3f2c24abeb0e2d07eaf162e3e1d12b57) | 1909.01383 | 512, 1024, 2048 |
| 6 | [How big is imbalance in analyzed corpora?](papers/17da848299284a.md#q-07484380079dcec47eb573ab62eaff39a1a44b32006ec74e) | 1908.08717 | 512, 1024, 2048 |
| 6 | [What are the source and target domains?](papers/1a1ac0aba08ac8.md#q-c92d96ed55bc5dcd92f963d3c5d26e52661b74e71090f24a) | 1809.00530 | 512, 1024, 2048 |
| 6 | [What was the baseline used?](papers/440590ce4115b5.md#q-1fc62062641bf85a160d7465aefb91870235e6c815b392cf) | 1707.05236 | 512, 1024, 2048 |
| 6 | [What are the sources of the datasets?](papers/48d9750a9bc0d6.md#q-fe6e5087f91071369646d9d868d784a290d0d13013292b61) | 1908.06264 | 512, 1024, 2048 |
| 6 | [Which Facebook pages did they look at?](papers/5bd4f773836dc5.md#q-14e88916523197e066dbb743339685621db47c4beb503abb) | 1611.02988 | 512, 1024, 2048 |
| 6 | [Which existing benchmarks did they compare to?](papers/5bd4f773836dc5.md#q-88d89e5b02c860bd1fdac17796e2b6048a6d2b86950c4c12) | 1611.02988 | 512, 1024, 2048 |
| 6 | [What was their performance on emotion detection?](papers/5bd4f773836dc5.md#q-f4aa62dcbb2bac20bc9ef1361ad811d6822f66df83f0930d) | 1611.02988 | 512, 1024, 2048 |
| 6 | [what pretrained word embeddings were used?](papers/65e68a19e9e6fd.md#q-d17f6335089f3dd922f3d5400e3fc2ad1ca15202f4ac6467) | 1708.06185 | 512, 1024, 2048 |
| 6 | [what was the baseline?](papers/7683714da7a1bc.md#q-f55efaaee938369fc4be8a430e531c164168be643b3cfe57) | 1907.03060 | 512, 1024, 2048 |
| 6 | [How was the training data translated?](papers/816a258d92f645.md#q-c09598fc924dab440fb92fcd82dff116759ed11f5947b3c0) | 1805.10824 | 512, 1024, 2048 |
| 6 | [What were the scores of their system?](papers/816a258d92f645.md#q-021d8b537118d33026257c7aa79d0405d126e2d35962d221) | 1805.10824 | 512, 1024, 2048 |
| 6 | [What evidence do the authors present that the model can capture some biases in data annotation and collection?](papers/918c227c129f2c.md#q-f7c52845824592155b90b879209bfaf82e6a8598c9cb9db0) | 1910.12574 | 512, 1024, 2048 |
| 6 | [which languages are explored?](papers/a762168655372c.md#q-b96a5e2e8d4b32aff5401e97c66942bf33f6c3c62a43609d) | 1606.03676 | 512, 1024, 2048 |
| 6 | [What types of social media did they consider?](papers/b069eabfd46d9f.md#q-b80ef6cf65d0728f2a3a6c812d50121f97dc555c71d8871d) | 1809.01202 | 512, 1024, 2048 |
| 6 | [What was their highest recall score?](papers/c87fcae9f22ef7.md#q-6ceab4edd1d0e37d217958e7e962697124ccb6a4f449f4af) | 2002.01984 | 512, 1024, 2048 |
| 6 | [What was their highest MRR score?](papers/c87fcae9f22ef7.md#q-160075b535e7b0c17c873ce4ffc5bfc9735ba43fcff32757) | 2002.01984 | 512, 1024, 2048 |
| 6 | [What is the improvement in performance for Estonian in the NER task?](papers/dc8134f13db23d.md#q-bfc5d4d72997fdcc0107cd5cab9b9718777c43b86be45eb2) | 1911.10049 | 512, 1024, 2048 |
| 6 | [How larger are the training sets of these versions of ELMo compared to the previous ones?](papers/dc8134f13db23d.md#q-0012658ce252037bf12bb47de21ea785b1ee2731e5bd809f) | 1911.10049 | 512, 1024, 2048 |
| 6 | [Which eight NER tasks did they evaluate on?](papers/dc89f3ad4924c4.md#q-591249c5522d87dcf4eeb6e1fc35bbf56a2290d23c83544d) | 2004.03354 | 512, 1024, 2048 |
| 6 | [What metrics are used to establish that this makes chatbots more knowledgeable and better at learning and conversation? ](papers/e725dd0f965823.md#q-ede810c7fa069014dc1b6fe66c54079ce1fe81903c684600) | 1802.06024 | 512, 1024, 2048 |
| 6 | [What dataset does this approach achieve state of the art results on?](papers/edf1c55a412cc3.md#q-65e11f98300887fc3b0d3912db406f8d8825d3f61c7a12a2) | 1906.07701 | 512, 1024, 2048 |
| 7 | [Do they report results only on English data?](papers/05b9074ec3beff.md#q-08034d93200eb0b2207fc07921f81e95f4a801c0961f3724) | 1807.07279 | 512, 1024, 2048 |
| 7 | [What is the corpus used for the task?](papers/1f01f14721af5a.md#q-d0c52dceef7d3b347e2f4543e601576d4d68324e7c543a6d) | 2001.07786 | 512, 1024, 2048 |
| 7 | [What evaluation metrics are looked at for classification tasks?](papers/299b8384aae2a4.md#q-b5f62b7acf975c5454df077adf727c1bcc62985be5e5a660) | 1712.00991 | 512, 1024, 2048 |
| 7 | [What summarization algorithms did the authors experiment with?](papers/299b8384aae2a4.md#q-36dd6c4714fb80bd70d4dc3805324eb2055fe272b85fa5c0) | 1712.00991 | 512, 1024, 2048 |
| 7 | [What are the clinical datasets used in the paper?](papers/32dff8070cbe36.md#q-806667777a33e5aede1bd3a62cbb5562f99b2223f68b98fe) | 2003.03106 | 512, 1024, 2048 |
| 7 | [What neural network modules are included in NeuronBlocks?](papers/35f7937c146ca1.md#q-d5280384a4496ef3358dc45dc0199b9198bd0d927be302ef) | 1904.09535 | 512, 1024, 2048 |
| 7 | [How do the authors evidence the claim that many engineers find it a big overhead to choose from multiple frameworks, models and optimization techniques?](papers/35f7937c146ca1.md#q-f0f715a6867aa0e4b6ef1eab6827162fba00296faa55114e) | 1904.09535 | 512, 1024, 2048 |
| 7 | [What machine learning and deep learning methods are used for RQE?](papers/37b469fecf371c.md#q-89a4fd3fce6114c3401790c6f9b5243fda094597657f348a) | 1901.08079 | 512, 1024, 2048 |
| 7 | [How do they obtain the new context represetation?](papers/4d51770225494e.md#q-06baf6c4ae0f97a3131aa06bfa2b4878bd99ef96659cbf9c) | 1605.07333 | 512, 1024, 2048 |
| 7 | [Were any of these tasks evaluated in any previous work?](papers/54fd39740fc505.md#q-6a78dbe4f8e30d35c13ea1f80e52df286f9e1f664f9c3d98) | 1901.05287 | 512, 1024, 2048 |
| 7 | [Which baselines did they compare against?](papers/62fe8b1697f505.md#q-debdd11c3c5802df0fbef5055ef8d57888c833e2a230e0b9) | 1809.02286 | 512, 1024, 2048 |
| 7 | [What labels do they create on their dataset?](papers/65e627b65613fc.md#q-b72f9154e71c03d0403e06e50063325961ea2ad27c245763) | 1903.03530 | 512, 1024, 2048 |
| 7 | [What baseline model is used?](papers/7fd854666c9cb5.md#q-8861331a4438449d0fd62132eff72f24413fab1daf990780) | 1703.10344 | 512, 1024, 2048 |
| 7 | [Were any of the pipeline components based on deep learning models?](papers/7ff6e3e4886e44.md#q-4c9552eec5c238657f8ed5237bf66067d3fdda2409a903b6) | 1909.05359 | 512, 1024, 2048 |
| 7 | [what datasets did they use?](papers/9e6c641a6f617b.md#q-0b90a0a4b2cdceda62a9e2b165f0cfa1a34d34d800a46086) | 1708.01464 | 512, 1024, 2048 |
| 7 | [What models are used for painting embedding and what for language style transfer?](papers/9fec1055f0d87e.md#q-6eec5b0ef38f64f6a545677f730b4ea1c980db6d380de966) | 1910.03634 | 512, 1024, 2048 |
| 7 | [What limitations do the authors demnostrate of their model?](papers/9fec1055f0d87e.md#q-3b83a9c5c4dc7fa170724ce8378a276b8cbef90a62b13603) | 1910.03634 | 512, 1024, 2048 |
| 7 | [How does their ensemble method work?](papers/b23483a85d1045.md#q-91dd7b7a6ead4025763812d70dc51c6674b0acf31bd5a5f0) | 1610.00956 | 512, 1024, 2048 |
| 7 | [How is the dataset annotated?](papers/b376542a4988b3.md#q-a49d38fea6e6ffd631d227f17753ce20624d17bd8a04ee03) | 1701.08229 | 512, 1024, 2048 |
| 7 | [Who were the experts used for annotation?](papers/f7798d92261fd6.md#q-17a2b96e126ab914e1179b4794d18513627ade82d5c35554) | 1911.00841 | 512, 1024, 2048 |
| 7 | [Were other baselines tested to compare with the neural baseline?](papers/f7798d92261fd6.md#q-e48405471fa8e3af3ddf67e7e9deb109523dfab05dc9d659) | 1911.00841 | 512, 1024, 2048 |
| 7 | [Is the data de-identified?](papers/f9e1d0de90a81f.md#q-757c3e92861be1ad45a06d157bb10fe162bd2163bc3baa6c) | 1912.04961 | 512, 1024, 2048 |
| 7 | [Do they use pretrained embeddings?](papers/ffd78bef3fabc7.md#q-e0a92574e7c31adb9146851dcc95729b585305d15cf491d4) | 1804.07789 | 512, 1024, 2048 |
