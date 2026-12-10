# Stock evaluation · QASPER paper 1912.01772

[All stock questions](../README.md) · [Exact case data](c81ecc30be5ff5.json) · [Tuned notebooks for this paper](../../longbench-qasper-tuned-notebooks/papers/c81ecc30be5ff5.md) · [Original model calls](../raw/block-05.zip)

Stock Qwen3-4B-Instruct-2507 read 4,153 source tokens in the full-article condition. The two question-blind writers each had a 2,048-token notebook. [Full article](#full-article) · [Notebook history](#notebook-history)

## Questions

<a name="q-4b9e15e7e39589f3a953e9e6637e00c28269be034f93c00b"></a>

### How is non-standard pronunciation identified?

Question ID `4b9e15e7e39589f3a953e9e6637e00c28269be034f93c00b`

<details><summary>Accepted references and all five stock predictions</summary>

**Accepted references**

- Unanswerable
- Original transcription was labeled with additional labels in [] brackets with nonstandard pronunciation.

| Stock reader input | Actual prediction | Token F1 (0–100) |
|---|---|---:|
| Full article | Non-standard pronunciation is identified through annotations of mispronunciations, undefined sounds, and non-verbal articulations. | 16.00 |
| Recent text | Non-standard pronunciation is not identified in the article. | 31.58 |
| Bullet notebook | unanswerable | 100.00 |
| JSON notebook | unanswerable | 100.00 |
| No context | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by the original QASPER annotators</summary>

**Annotation 1** · abstention

No cited passage in this annotation.

**Annotation 2** · cites_float

> In addition, the transcription includes annotations for noises and disfluencies including aborted words, mispronunciations, poor intelligibility, repeated and corrected words, false starts, hesitations, undefined sound or pronunciations, non-verbal articulations, and pauses. Foreign words, in this case Spanish words, are also labelled as such.

Figure or table citation

> Table 2: Example of an utterance along with the different annotations. We additionally highlight the code-switching annotations ([SPA] indicates Spanish words) as well as pre-normalized transcriptions that indicating non-standard pronunciations ([!1pu’] indicates that the previous 1 word was pronounced as ‘pu’’ instead of ‘pues’).


</details>

## Full article

The 3 source passages below reproduce the complete article shown to the full-article reader, in order. The exact unbroken text is the `full_article` field in the [case JSON](c81ecc30be5ff5.json).

<a name="source-1"></a>

<details><summary>Source passage 1 of 3</summary>

> Introduction
> Recent years have seen unprecedented progress for Natural Language Processing (NLP) on almost every NLP subtask. Even though low-resource settings have also been explored, this progress has overwhelmingly been observed in languages with significant data resources that can be leveraged to train deep neural networks. Low-resource languages still lag behind.
> Endangered languages pose an additional challenge. The process of documenting an endangered language typically includes the creation of word lists, audio and video recordings, notes, or grammar fragments, with the created resources then stored in large online linguistics archives. This process is often hindered by the Transcription Bottleneck: the linguistic fieldworker and the language community may not have time to transcribe all of the recordings and may only transcribe segments that are linguistically salient for publication or culturally significant for the creation of community resources.
> With this work we make publicly available a large corpus in Mapudungun, a language of the indigenous Mapuche people of southern Chile and western Argentina. We hope to ameliorate the resource gap and the transcription bottleneck in two ways. First, we are providing a larger data set than has previously been available, and second, we are providing baselines for NLP tasks (speech recognition, speech synthesis, and machine translation). In providing baselines and datasets splits, we hope to further facilitate research on low-resource NLP for this language through our data set. Research on low-resource speech recognition is particularly important in relieving the transcription bottleneck, while tackling the research challenges that speech synthesis and machine translation pose for such languages could lead to such systems being deployed to serve more under-represented communities.
> The Mapudungun Language
> Mapudungun (iso 639-3: arn) is an indigenous language of the Americas spoken natively in Chile and Argentina, with an estimated 100 to 200 thousand speakers in Chile and 27 to 60 thousand speakers in Argentina BIBREF0. It is an isolate language and is classified as threatened by Ethnologue, hence the critical importance of all documentary efforts. Although the morphology of nouns is relatively simple, Mapudungun verb morphology is highly agglutinative and complex. Some analyses provide as many as 36 verb suffix slots BIBREF1. A typical complex verb form occurring in our corpus of spoken Mapudungun consists of five or six morphemes.
> Mapudungun has several interesting grammatical properties. It is a polysynthetic language in the sense of BIBREF2; see BIBREF3 for explicit argumentation. As with other polysynthetic languages, Mapudungun has Noun Incorporation; however, it is unique insofar as the Noun appears to the right of the Verb, instead of to the left, as in most polysynthetic languages BIBREF4. One further distinction of Mapudungun is that, whereas other polysynthetic languages are characterized by a lack of infinitives, Mapudungun has infinitival verb forms; that is, while subordinate clauses in Mapudungun closely resemble possessed nominals and may occur with an analytic marker resembling possessor agreement, there is no agreement inflection on the verb itself. One further remarkable property of Mapudungun is its inverse voice system of agreement, whereby the highest agreement is with the argument highest in an animacy hierarchy regardless of thematic role BIBREF5.
> The Resource
> The resource is comprised of 142 hours of spoken Mapudungun that was recorded during the AVENUE project BIBREF6 in 2001 to 2005. The data was recorded under a partnership between the AVENUE project, funded by the US National Science Foundation at Carnegie Mellon University, the Chilean Ministry of Education (Mineduc), and the Instituto de Estudios Indígenas at Universidad de La Frontera, originally spanning 170 hours of audio. We have recently cleaned the data and are releasing it publicly for the first time (although it has been shared with individual researchers in the past) along with NLP baselines.
> The recordings were transcribed and translated into Spanish at the Instituto de Estudios Indígenas at Universidad de La Frontera. The corpus covers three dialects of Mapudungun: about 110 hours of Nguluche, 20 hours of Lafkenche and 10 hours of Pewenche. The three dialects are quite similar, with some minor semantic and phonetic differences. The fourth traditionally distinguished dialect, Huilliche, has several grammatical differences from the other three and is classified by Ethnologue as a separate language, iso 639-3: huh, and as nearly extinct.
> The recordings are restricted to a single domain: primary, preventive, and treatment health care, including both Western and Mapuche traditional medicine. The recording sessions were conducted as interactive conversations so as to be natural in Mapuche culture, and they were open-ended, following an ethnographic approach. The interviewer was trained in these methods along with the use of the digital recording systems that were available at the time. We also followed human subject protocol. Each person signed a consent form to release the recordings for research purposes and the data have been accordingly anonymized. Because Machi (traditional Mapuche healers) were interviewed, we asked the transcribers to delete any culturally proprietary knowledge that a Machi may have revealed during the conversation. Similarly, we deleted any names or any information that may identify the participants.
> The corpus is culturally relevant because it was created by Mapuche people, using traditional ways of relating to each other in conversations. They discussed personal experiences with primary health care in the traditional Mapuche system and the Chilean health care system, talking about illnesses and the way they were cured. The participants ranged from 16 years old to 100 years old, almost in equal numbers of men and women, and they were all native speakers of Mapudungun.
> The Resource ::: Orthography
> At the time of the collection and transcription of the corpus, the orthography of Mapudungun was not standardized. The Mapuche team at the Instituto de Estudios Indígenas (IEI – Institute for Indigenous Studies) developed a supra-dialectal alphabet that comprises 28 letters that cover 32 phones used in the three Mapudungun variants. The main criterion for choosing alphabetic characters was to use the current Spanish keyboard that was available on all computers in Chilean offices and schools. The alphabet used the same letters used in Spanish for those phonemes that sound like Spanish phonemes. Diacritics such as apostrophes were used for sounds that are not found in Spanish.
> As a result, certain orthographic conventions that were made at the time deviate from the now-standard orthography of Mapudungun, Azumchefe. We plan to normalize the orthography of the corpus, and in fact a small sample has already been converted to the modern orthography. However, we believe that the original transcriptions will also be invaluable for academic, historical, and cultural purposes, hence we release the corpus using these conventions.
> The Resource ::: Additional Annotations
> In addition, the transcription includes annotations for noises and disfluencies including aborted words, mispronunciations, poor intelligibility, repeated and corrected words, false starts, hesitations, undefined sound or pronunciations, non-verbal articulations, and pauses. Foreign words, in this case Spanish words, are also labelled as such.
> The Resource ::: Cleaning
> The dialogues were originally recorded using a Sony DAT recorder (48kHz), model TCD-D8, and Sony digital stereo microphone, model ECM-DS70P. Transcription was performed with the TransEdit transcription tool v.1.1 beta 10, which synchronizes the transcribed text and the wave files.
> However, we found that a non-trivial number of the utterance boundaries and speaker annotations were flawed. Also some recording sessions did not have a complete set of matching audio, transcription, and translation files. Hence, in an effort to provide a relatively “clean" corpus for modern computational experiments, we converted the encoding of the textual transcription from Latin-1 to Unicode, DOS to UNIX line endings, a now more standard text encoding format than what was used when the data was first collected. Additionally, we renamed a small portion of files which had been misnamed and removed several duplicate files.
> Although all of the data was recorded with similar equipment in relatively quiet environments, the acoustics are not as uniform as we would like for building speech synthesizers. Thus we applied standardized power normalization. We also moved the boundaries of the turns to standardize the amount of leading and trailing silence in each turn. This is a standard procedure for speech recognition and synthesis datasets. Finally we used the techniques in BIBREF7 for found data to re-align the text to the audio and find out which turns are best (or worst) aligned so that we can select segments that give the most accurate alignments. Some of the misalignments may in part be due to varied orthography, and we intend, but have not yet, to investigate normalization of orthography (i.e. spelling correction) to mitigate this.
> The Resource ::: Training, Dev, and Test Splits
> We create two training sets, one appropriate for single-speaker speech synthesis experiments, and one appropriate for multiple-speaker speech recognition and machine translation experiments. In both cases, our training, development, and test splits are performed at the dialogue level, so that all examples from each dialogue belong to exactly one of these sets.
> For single-speaker speech synthesis, we only use the dialog turns of the speaker with the largest volume of data (nmlch – one of the interviewers). The training set includes $221.8$ thousand sentences from 285 dialogues, with 12 and 46 conversations reserved for the development and test set.
> For speech recognition experiments, we

</details>

<a name="source-2"></a>

<details><summary>Source passage 2 of 3</summary>

> ensure that our test set includes unique speakers as well as speakers that overlap with the training set, in order to allow for comparisons of the ability of the speech recognition system to generalize over seen and new speakers. For consistency, we use the same dataset splits for the machine translation experiments. The statistics in Table reflect this split.
> Applications
> Our resource has the potential to be the basis of computational research in Mapudungun across several areas. Since the collected audio has been transcribed, our resource is appropriate for the study of automatic speech recognition and speech synthesis. The Spanish translations enable the creation of machine translation systems between Mapudungun and Spanish, as well as end-to-end (or direct) speech translation. We in fact built such speech synthesis, speech recognition, and machine translation systems as a showcase of the usefulness of our corpus in that research direction.
> Furthermore, our annotations of the Spanish words interspersed in Mapudungun speech could allow for a study of code-switching patterns within the Mapuche community. In addition, our annotations of non-standardized orthographic transcriptions could be extremely useful in the study of historical language and orthography change as a language moves from predominantly oral to being written in a standardized orthography, as well as in building spelling normalization and correction systems. The relatively large amount of data that we collected will also allow for the training of large language models, which in turn could be used as the basis for predictive keyboards tailored to Mapudungun. Last, since all data are dialogues annotated for the different speaker turns, they could be useful for building Mapudungun dialogue systems and chatbot-like applications.
> The potential applications of our resource, however, are not exhausted in language technologies. The resource as a whole could be invaluable for ethnographic and sociological research, as the conversations contrast traditional and Western medicine practices, and they could reveal interesting aspects of the Mapuche culture.
> In addition, the corpus is a goldmine of data for studying the morphostyntax of Mapudungun BIBREF8. As an isolate polysynthetic language, the study of Mapudungun can provide insights into the range of possibilities within human languages can work.
> Baseline Results
> Using the aforementioned higher quality portions of the corpus, we trained baseline systems for Mapudungun speech recognition and speech synthesis, as well as Machine Translation systems between Mapudungun and Spanish.
> Baseline Results ::: Speech Synthesis
> In our previous work on building speech systems on found data in 700 languages, BIBREF7, we addressed alignment issues (when audio is not segmented into turn/sentence sized chunks) and correctness issues (when the audio does not match the transcription). We used the same techniques here, as described above.
> For the best quality speech synthesis we need a few hours of phonetically-balanced, single-speaker, read speech. Our first step was to use the start and end points for each turn in the dialogues, and select those of the most frequent speaker, nmlch. This gave us around 18250 segments. We further automatically removed excessive silence from the start, middle and end of these turns (based on occurrence of F0). This gave us 13 hours and 48 minutes of speech.
> We phonetically aligned this data and built a speech clustergen statistical speech synthesizer BIBREF9 from all of this data. We resynthesized all of the data and measured the difference between the synthesized data and the original data using Mel Cepstral Distortion, a standard method for automatically measuring quality of speech generation BIBREF10. We then ordered the segments by their generation score and took the top 2000 turns to build a new synthesizer, assuming the better scores corresponded to better alignments, following the techniques of BIBREF7.
> The initial build gave an MCD on held out data of 6.483. While the 2000 best segment dataset gives an MCD of 5.551, which is a large improvement. The quality of the generated speech goes from understandable, only if you can see the text, to understandable, and transcribable even for non-Mapudungun speakers. We do not believe we are building the best synthesizer with our current (non-neural) techniques, but we do believe we are selecting the best training data for other statistical and neural training techniques in both speech synthesis and speech recognition.
> Baseline Results ::: Speech Recognition
> For speech recognition (ASR) we used Kaldi BIBREF11. As we do not have access to pronunciation lexica for Mapudungun, we had to approximate them with two settings. In the first setting, we make the simple assumption that each character corresponds to a pronunced phoneme. In the second setting, we instead used the generated phonetic lexicon also used in the above-mentioned speech synthesis techniques. The train/dev/test splits are across conversations, as described above.
> Under the first setting, we obtained a 60% character error rate, while the generated lexicon significantly boosts performance, as our systems achieve a notably reduced 30% phone error rate. Naturally, these results are relatively far from the quality of ASR systems trained on large amounts of clean data such as those available in English. Given the quality of the recordings, and the lack of additional resources, we consider our results fairly reasonable and they would still be usable for simple dialog-like tasks. We anticipate, though, that one could significantly improve ASR quality over our dataset, by using in-domain language models, or by training end-to-end neural recognizers leveraging languages with similar phonetic inventories BIBREF12 or by using the available Spanish translations in a multi-source scenario BIBREF13.
> Baseline Results ::: Mapudungun–Spanish Machine Translation
> We built neural end-to-end machine translation systems between Mapudungun and Spanish in both directions, using state-of-the-art Transformer architecture BIBREF14 with the toolkit of BIBREF15. We train our systems at the subword level using Byte-Pair Encoding BIBREF16 with a vocabulary of 5000 subwords, shared between the source and target languages. We use five layers for each of the encoder and the decoder, an embedding size of 512, feed forward transformation size of 2048, and eight attention heads. We use dropout BIBREF17 with $0.4$ probability as well as label smoothing set to $0.1$. We train with the Adam optimizer BIBREF18 for up to 200 epochs using learning decay with a patience of six epochs.
> The baseline results using different portions of the training set (10k, 50k, 100k, and all (220k) parallel sentences) on both translation directions are presented in Table , using detokenized BLEU BIBREF19 (a standard MT metric) and chrF BIBREF20 (a metric that we consider to be more appropriate for polysynthetic languages, as it does not rely on word n-grams) computed with the sacreBLEU toolkit BIBREF21. It it worth noting the difference in quality between the two directions, with translation into Spanish reaching 20.4 (almost 21) BLEU points in the development set, while the opposite direction (translating into Mapudungun) shows about a 7 BLEU points worse performance. This is most likely due to Mapudungun being a polysynthetic language, with its complicated morphology posing a challenge for proper generation.
> Related Work
> Mapudungun grammar has been studied since the arrival of European missionaries and colonizers hundreds of years ago. More recent descriptions of Mapudungun grammar BIBREF1 and BIBREF0 informed the collection of the resource that we are presenting in this paper.
> Portions of our resource have been used in early efforts to build language systems for Mapudungun. In particular, BIBREF22 focused on Mapudungun morphology in order to create spelling correction systems, while BIBREF23, BIBREF6, BIBREF24, and BIBREF25 developed hybrid rule- and phrase-based Statistical Machine Translation systems.
> Naturally, similar works in collecting corpora in Indigenous languages of Latin America are abundant, but very few, if any, have the scale and potential of our resource to be useful in many downstream language-specific and inter-disciplinary applications. A general overview of the state of NLP for the under-represented languages of the Americas can be found at BIBREF26. To name a few of the many notable works, BIBREF27 created a parallel Mixtec-Spanish corpus for Machine Translation and BIBREF28 created lexical resources for Arapaho, while BIBREF29 and BIBREF30 focused on building speech corpora for Southern Quechua and Chatino respectively.
> Conclusion
> With this work we present a resource that will be extremely useful for building language systems in an endangered, under-represented language, Mapudungun. We benchmark NLP systems for speech synthesis, speech recognition, and machine translation, providing strong baseline results. The size of our resource (142 hours, more than 260k total sentences) has the potential to alleviate many of the issues faced when building language technologies for Mapudungun, in contrast to other indigenous languages of the Americas that unfortunately remain low-resource.
> Our resource could also be used for ethnographic and anthropological research into the Mapuche culture, and has the potential to contribute to intercultural bilingual education, preservation activities and further general advancement of the Mapudungun-speaking community.
> Acknowledgements
> The data collection described in this paper was supported by NSF grants IIS-0121631 (AVENUE) and IIS-0534217

</details>

<a name="source-3"></a>

<details><summary>Source passage 3 of 3</summary>

> (LETRAS), with supplemental funding from NSF's Office of International Science and Education. Preliminary funding for work on Mapudungun was also provided by DARPA The experimental material is based upon work generously supported by the National Science Foundation under grant 1761548.

</details>

<details><summary>Text shown to the recent-text reader · 2,048 tokens</summary>

>  in Table reflect this split.
> Applications
> Our resource has the potential to be the basis of computational research in Mapudungun across several areas. Since the collected audio has been transcribed, our resource is appropriate for the study of automatic speech recognition and speech synthesis. The Spanish translations enable the creation of machine translation systems between Mapudungun and Spanish, as well as end-to-end (or direct) speech translation. We in fact built such speech synthesis, speech recognition, and machine translation systems as a showcase of the usefulness of our corpus in that research direction.
> Furthermore, our annotations of the Spanish words interspersed in Mapudungun speech could allow for a study of code-switching patterns within the Mapuche community. In addition, our annotations of non-standardized orthographic transcriptions could be extremely useful in the study of historical language and orthography change as a language moves from predominantly oral to being written in a standardized orthography, as well as in building spelling normalization and correction systems. The relatively large amount of data that we collected will also allow for the training of large language models, which in turn could be used as the basis for predictive keyboards tailored to Mapudungun. Last, since all data are dialogues annotated for the different speaker turns, they could be useful for building Mapudungun dialogue systems and chatbot-like applications.
> The potential applications of our resource, however, are not exhausted in language technologies. The resource as a whole could be invaluable for ethnographic and sociological research, as the conversations contrast traditional and Western medicine practices, and they could reveal interesting aspects of the Mapuche culture.
> In addition, the corpus is a goldmine of data for studying the morphostyntax of Mapudungun BIBREF8. As an isolate polysynthetic language, the study of Mapudungun can provide insights into the range of possibilities within human languages can work.
> Baseline Results
> Using the aforementioned higher quality portions of the corpus, we trained baseline systems for Mapudungun speech recognition and speech synthesis, as well as Machine Translation systems between Mapudungun and Spanish.
> Baseline Results ::: Speech Synthesis
> In our previous work on building speech systems on found data in 700 languages, BIBREF7, we addressed alignment issues (when audio is not segmented into turn/sentence sized chunks) and correctness issues (when the audio does not match the transcription). We used the same techniques here, as described above.
> For the best quality speech synthesis we need a few hours of phonetically-balanced, single-speaker, read speech. Our first step was to use the start and end points for each turn in the dialogues, and select those of the most frequent speaker, nmlch. This gave us around 18250 segments. We further automatically removed excessive silence from the start, middle and end of these turns (based on occurrence of F0). This gave us 13 hours and 48 minutes of speech.
> We phonetically aligned this data and built a speech clustergen statistical speech synthesizer BIBREF9 from all of this data. We resynthesized all of the data and measured the difference between the synthesized data and the original data using Mel Cepstral Distortion, a standard method for automatically measuring quality of speech generation BIBREF10. We then ordered the segments by their generation score and took the top 2000 turns to build a new synthesizer, assuming the better scores corresponded to better alignments, following the techniques of BIBREF7.
> The initial build gave an MCD on held out data of 6.483. While the 2000 best segment dataset gives an MCD of 5.551, which is a large improvement. The quality of the generated speech goes from understandable, only if you can see the text, to understandable, and transcribable even for non-Mapudungun speakers. We do not believe we are building the best synthesizer with our current (non-neural) techniques, but we do believe we are selecting the best training data for other statistical and neural training techniques in both speech synthesis and speech recognition.
> Baseline Results ::: Speech Recognition
> For speech recognition (ASR) we used Kaldi BIBREF11. As we do not have access to pronunciation lexica for Mapudungun, we had to approximate them with two settings. In the first setting, we make the simple assumption that each character corresponds to a pronunced phoneme. In the second setting, we instead used the generated phonetic lexicon also used in the above-mentioned speech synthesis techniques. The train/dev/test splits are across conversations, as described above.
> Under the first setting, we obtained a 60% character error rate, while the generated lexicon significantly boosts performance, as our systems achieve a notably reduced 30% phone error rate. Naturally, these results are relatively far from the quality of ASR systems trained on large amounts of clean data such as those available in English. Given the quality of the recordings, and the lack of additional resources, we consider our results fairly reasonable and they would still be usable for simple dialog-like tasks. We anticipate, though, that one could significantly improve ASR quality over our dataset, by using in-domain language models, or by training end-to-end neural recognizers leveraging languages with similar phonetic inventories BIBREF12 or by using the available Spanish translations in a multi-source scenario BIBREF13.
> Baseline Results ::: Mapudungun–Spanish Machine Translation
> We built neural end-to-end machine translation systems between Mapudungun and Spanish in both directions, using state-of-the-art Transformer architecture BIBREF14 with the toolkit of BIBREF15. We train our systems at the subword level using Byte-Pair Encoding BIBREF16 with a vocabulary of 5000 subwords, shared between the source and target languages. We use five layers for each of the encoder and the decoder, an embedding size of 512, feed forward transformation size of 2048, and eight attention heads. We use dropout BIBREF17 with $0.4$ probability as well as label smoothing set to $0.1$. We train with the Adam optimizer BIBREF18 for up to 200 epochs using learning decay with a patience of six epochs.
> The baseline results using different portions of the training set (10k, 50k, 100k, and all (220k) parallel sentences) on both translation directions are presented in Table , using detokenized BLEU BIBREF19 (a standard MT metric) and chrF BIBREF20 (a metric that we consider to be more appropriate for polysynthetic languages, as it does not rely on word n-grams) computed with the sacreBLEU toolkit BIBREF21. It it worth noting the difference in quality between the two directions, with translation into Spanish reaching 20.4 (almost 21) BLEU points in the development set, while the opposite direction (translating into Mapudungun) shows about a 7 BLEU points worse performance. This is most likely due to Mapudungun being a polysynthetic language, with its complicated morphology posing a challenge for proper generation.
> Related Work
> Mapudungun grammar has been studied since the arrival of European missionaries and colonizers hundreds of years ago. More recent descriptions of Mapudungun grammar BIBREF1 and BIBREF0 informed the collection of the resource that we are presenting in this paper.
> Portions of our resource have been used in early efforts to build language systems for Mapudungun. In particular, BIBREF22 focused on Mapudungun morphology in order to create spelling correction systems, while BIBREF23, BIBREF6, BIBREF24, and BIBREF25 developed hybrid rule- and phrase-based Statistical Machine Translation systems.
> Naturally, similar works in collecting corpora in Indigenous languages of Latin America are abundant, but very few, if any, have the scale and potential of our resource to be useful in many downstream language-specific and inter-disciplinary applications. A general overview of the state of NLP for the under-represented languages of the Americas can be found at BIBREF26. To name a few of the many notable works, BIBREF27 created a parallel Mixtec-Spanish corpus for Machine Translation and BIBREF28 created lexical resources for Arapaho, while BIBREF29 and BIBREF30 focused on building speech corpora for Southern Quechua and Chatino respectively.
> Conclusion
> With this work we present a resource that will be extremely useful for building language systems in an endangered, under-represented language, Mapudungun. We benchmark NLP systems for speech synthesis, speech recognition, and machine translation, providing strong baseline results. The size of our resource (142 hours, more than 260k total sentences) has the potential to alleviate many of the issues faced when building language technologies for Mapudungun, in contrast to other indigenous languages of the Americas that unfortunately remain low-resource.
> Our resource could also be used for ethnographic and anthropological research into the Mapuche culture, and has the potential to contribute to intercultural bilingual education, preservation activities and further general advancement of the Mapudungun-speaking community.
> Acknowledgements
> The data collection described in this paper was supported by NSF grants IIS-0121631 (AVENUE) and IIS-0534217 (LETRAS), with supplemental funding from NSF's Office of International Science and Education. Preliminary funding for work on Mapudungun was also provided by DARPA The experimental material is based upon work generously supported by the National Science Foundation under grant 1761548.

</details>

## Notebook history

Each update shows the state retained after that source passage, including any repairs. A fallback keeps the preceding valid state. The reader answered from the last update.

### Update 1 of 3

[Source passage 1](#source-1)

<details><summary>Bullet notebook · 534 stored tokens · 0 repairs · accepted</summary>

> - Mapudungun (iso 639-3: arn) is an indigenous isolate language of southern Chile and western Argentina, with 100–200k speakers in Chile, 27–60k in Argentina; classified as threatened by Ethnologue.
> - Highly agglutinative verb morphology (up to 36 suffix slots); polysynthetic with noun incorporation to the *right* of the verb (unusual); has infinitival verb forms; inverse voice system (highest agreement with most animate argument).
> - Corpus: 142 hours of spoken Mapudungun from AVENUE project (2001–2005), recorded in health care contexts (Western and traditional Mapuche medicine), with natural, open-ended ethnographic interviews.
> - Covers three dialects: Nguluche (~110h), Lafkenche (~20h), Pewenche (~10h); Huilliche (iso 639-3: huh) is separate and nearly extinct.
> - All participants are native speakers (age 16–100), equal gender distribution; culturally sensitive: consent obtained, anonymized, proprietary knowledge (e.g., Machi insights) and names removed.
> - Orthography: non-standard, based on Spanish keyboard (28 letters, 32 phones); uses diacritics for non-Spanish sounds; original orthography preserved for historical/cultural value; partial normalization to modern Azumchefe orthography underway.
> - Annotations include disfluencies (false starts, hesitations, repetitions, corrections), noises, poor intelligibility, foreign words (e.g., Spanish).
> - Data cleaning: Latin-1 → Unicode, DOS → UNIX line endings, file renaming, duplicates removed; power normalization applied; turn boundaries standardized (leading/trailing silence); text-audio alignment improved via alignment techniques (some misalignments due to orthography).
> - Splits:
>   - Single-speaker speech synthesis: 221.8k sentences from 285 dialogues (speaker nmlch); dev: 12 conversations, test: 46.
>   - Speech recognition &amp; machine translation: dialogue-level splits (full dialogues assigned to train/dev/test).
> - Dataset aims to reduce transcription bottleneck and enable NLP baselines (speech recognition, synthesis, translation) for low-resource languages.
> - Released publicly for first time; previously shared with researchers.
> - Supports research on underrepresented languages, with potential for community deployment of speech systems.

</details>

<details><summary>JSON notebook · 1 stored tokens · 2 repairs · fallback</summary>

~~~~json
{}
~~~~

</details>

### Update 2 of 3

[Source passage 2](#source-2)

<details><summary>Bullet notebook · 783 stored tokens · 0 repairs · accepted</summary>

> - Mapudungun (arn) is an endangered, polysynthetic isolate with 100–200k speakers in Chile, 27–60k in Argentina; classified as threatened by Ethnologue.
> - Highly agglutinative verb morphology (up to 36 suffixes); noun incorporation to the right of verb; infinitival forms; inverse voice system (highest agreement with animate arguments).
> - Corpus: 142 hours of spoken Mapudungun from AVENUE project (2001–2005), collected in health care contexts (Western vs. traditional Mapuche medicine), ethnographic interviews with native speakers (age 16–100, balanced gender).
> - Covers three dialects: Nguluche (~110h), Lafkenche (~20h), Pewenche (~10h); Huilliche (huh) is separate and nearly extinct.
> - Orthography: non-standard, Spanish-based (28 letters, 32 phones), diacritics for non-Spanish sounds; original preserved; partial normalization to Azumchefe underway.
> - Annotations: disfluencies, noise, foreign words (e.g., Spanish), turn boundaries, speaker turns.
> - Data cleaning: Latin-1 → Unicode, DOS → UNIX, duplicates removed, power normalization, silence standardization, text-audio alignment improved (limited by orthography).
> - Splits:
>   - Single-speaker synthesis: 221.8k sentences (nmlch), dev: 12 convos, test: 46.
>   - ASR/MT: full dialogues split across train/dev/test; test includes unique and overlapping speakers for generalization evaluation.
> - Applications:
>   - ASR, speech synthesis, MT (Mapudungun–Spanish) via baseline systems.
>   - Code-switching studies (Spanish interjections).
>   - Historical orthography &amp; spelling normalization.
>   - Large language model training (predictive keyboards).
>   - Dialogue systems and chatbots (speaker-turn annotations).
>   - Ethnographic/sociological research (traditional vs. Western medicine).
>   - Morphostyntax research (insights into human language limits).
> - Baseline Results:
>   - Speech synthesis: 13h 48m of phonetically balanced, cleaned speech (nmlch); MCD reduced from 6.483 to 5.551 (top 2000 segments); speech now transcribable by non-native speakers.
>   - ASR (Kaldi): 60% CER (char) with character lexicon; 30% phone error with generated phonetic lexicon; performance limited by data quality and lack of pronunciation lexicons; improved with in-domain models or multi-source training.
>   - MT (Transformer, BPE, 5000 subwords): Spanish → Mapudungun: 20.4 BLEU (dev); Mapudungun → Spanish: ~13.4 BLEU; lower performance due to polysynthetic morphology.
> - Related work: Grammar studies (BIBREF1,0), prior MT (rule/phrase-based), speech corpora (e.g., Mixtec, Arapaho, Quechua).
> - Resource scale (142h, &gt;260k sentences) enables NLP baselines and addresses low-resource challenges for Mapudungun.
> - Publicly released; supports community deployment, language preservation, bilingual education, and intercultural research.
> - Supported by NSF grants IIS-0121631 and IIS-0534217.

</details>

<details><summary>JSON notebook · 490 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation (Mapudungun-Spanish)",
    "code-switching analysis",
    "orthographic change studies",
    "historical linguistics",
    "spelling correction",
    "large language models",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic/sociological research"
  ],
  "conclusion": "resource enables strong baselines in NLP, supports language preservation, and offers interdisciplinary value",
  "dataset_size": "142 hours, 260k+ sentences",
  "funding": "NSF IIS-0121631, IIS-0534217",
  "language": "Mapudungun",
  "machine_translation": {
    "architecture": "Transformer",
    "metrics": {
      "mapudungun_to_spanish_bleu": 13.4,
      "note": "lower performance due to polysynthetic morphology",
      "spanish_to_mapudungun_bleu": 20.4
    },
    "settings": {
      "dropout": 0.4,
      "embedding": 512,
      "epochs": 200,
      "ffn": 2048,
      "heads": 8,
      "label_smoothing": 0.1,
      "layers": 5,
      "subword": "Byte-Pair Encoding",
      "vocabulary": 5000
    },
    "toolkit": "sacreBLEU"
  },
  "related_work": [
    "grammar studies (BIBREF1,0)",
    "spelling correction (BIBREF22)",
    "rule-phrase based MT (BIBREF23,6,24,25)",
    "other Indigenous language corpora (Mixtec, Arapaho, Quechua, Chatino)"
  ],
  "speakers": "includes unique and overlapping speakers for generalization testing",
  "speech_recognition": {
    "lexicon_approach": [
      "character-to-phoneme",
      "generated phonetic lexicon"
    ],
    "limitations": "far from English-level ASR; improved via in-domain models or neural methods",
    "results": {
      "char_error_rate": "60% (basic)",
      "phone_error_rate": "30% (with lexicon)"
    },
    "tool": "Kaldi"
  },
  "speech_synthesis": {
    "alignment": "phonetic alignment used",
    "data_selection": "18,250 segments from frequent speaker nmlch, 13h48m after silence removal",
    "quality_metric": "Mel Cepstral Distortion (MCD)",
    "results": {
      "initial_mcd": 6.483,
      "quality": "understandable and transcribable for non-speakers",
      "top_2000_mcd": 5.551
    }
  }
}
~~~~

</details>

### Update 3 of 3

[Source passage 3](#source-3)

<details><summary>Bullet notebook · 811 stored tokens · 0 repairs · accepted</summary>

> - Mapudungun (arn) is an endangered, polysynthetic isolate with 100–200k speakers in Chile, 27–60k in Argentina; classified as threatened by Ethnologue.
> - Highly agglutinative verb morphology (up to 36 suffixes); noun incorporation to the right of verb; infinitival forms; inverse voice system (highest agreement with animate arguments).
> - Corpus: 142 hours of spoken Mapudungun from AVENUE project (2001–2005), collected in health care contexts (Western vs. traditional Mapuche medicine), ethnographic interviews with native speakers (age 16–100, balanced gender).
> - Covers three dialects: Nguluche (~110h), Lafkenche (~20h), Pewenche (~10h); Huilliche (huh) is separate and nearly extinct.
> - Orthography: non-standard, Spanish-based (28 letters, 32 phones), diacritics for non-Spanish sounds; original preserved; partial normalization to Azumchefe underway.
> - Annotations: disfluencies, noise, foreign words (e.g., Spanish), turn boundaries, speaker turns.
> - Data cleaning: Latin-1 → Unicode, DOS → UNIX, duplicates removed, power normalization, silence standardization, text-audio alignment improved (limited by orthography).
> - Splits:
>   - Single-speaker synthesis: 221.8k sentences (nmlch), dev: 12 convos, test: 46.
>   - ASR/MT: full dialogues split across train/dev/test; test includes unique and overlapping speakers for generalization evaluation.
> - Applications:
>   - ASR, speech synthesis, MT (Mapudungun–Spanish) via baseline systems.
>   - Code-switching studies (Spanish interjections).
>   - Historical orthography &amp; spelling normalization.
>   - Large language model training (predictive keyboards).
>   - Dialogue systems and chatbots (speaker-turn annotations).
>   - Ethnographic/sociological research (traditional vs. Western medicine).
>   - Morphostyntax research (insights into human language limits).
> - Baseline Results:
>   - Speech synthesis: 13h 48m of phonetically balanced, cleaned speech (nmlch); MCD reduced from 6.483 to 5.551 (top 2000 segments); speech now transcribable by non-native speakers.
>   - ASR (Kaldi): 60% CER (char) with character lexicon; 30% phone error with generated phonetic lexicon; performance limited by data quality and lack of pronunciation lexicons; improved with in-domain models or multi-source training.
>   - MT (Transformer, BPE, 5000 subwords): Spanish → Mapudungun: 20.4 BLEU (dev); Mapudungun → Spanish: ~13.4 BLEU; lower performance due to polysynthetic morphology.
> - Related work: Grammar studies (BIBREF1,0), prior MT (rule/phrase-based), speech corpora (e.g., Mixtec, Arapaho, Quechua).
> - Resource scale (142h, &gt;260k sentences) enables NLP baselines and addresses low-resource challenges for Mapudungun.
> - Publicly released; supports community deployment, language preservation, bilingual education, and intercultural research.
> - Supported by NSF grants IIS-0121631, IIS-0534217, and 1761548; supplemental funding from NSF's Office of International Science and Education; preliminary funding from DARPA.

</details>

<details><summary>JSON notebook · 507 stored tokens · 0 repairs · accepted</summary>

~~~~json
{
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation (Mapudungun-Spanish)",
    "code-switching analysis",
    "orthographic change studies",
    "historical linguistics",
    "spelling correction",
    "large language models",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic/sociological research"
  ],
  "conclusion": "resource enables strong baselines in NLP, supports language preservation, and offers interdisciplinary value",
  "dataset_size": "142 hours, 260k+ sentences",
  "funding": "NSF IIS-0121631, IIS-0534217, NSF 1761548, DARPA (preliminary)",
  "language": "Mapudungun",
  "machine_translation": {
    "architecture": "Transformer",
    "metrics": {
      "mapudungun_to_spanish_bleu": 13.4,
      "note": "lower performance due to polysynthetic morphology",
      "spanish_to_mapudungun_bleu": 20.4
    },
    "settings": {
      "dropout": 0.4,
      "embedding": 512,
      "epochs": 200,
      "ffn": 2048,
      "heads": 8,
      "label_smoothing": 0.1,
      "layers": 5,
      "subword": "Byte-Pair Encoding",
      "vocabulary": 5000
    },
    "toolkit": "sacreBLEU"
  },
  "related_work": [
    "grammar studies (BIBREF1,0)",
    "spelling correction (BIBREF22)",
    "rule-phrase based MT (BIBREF23,6,24,25)",
    "other Indigenous language corpora (Mixtec, Arapaho, Quechua, Chatino)"
  ],
  "speakers": "includes unique and overlapping speakers for generalization testing",
  "speech_recognition": {
    "lexicon_approach": [
      "character-to-phoneme",
      "generated phonetic lexicon"
    ],
    "limitations": "far from English-level ASR; improved via in-domain models or neural methods",
    "results": {
      "char_error_rate": "60% (basic)",
      "phone_error_rate": "30% (with lexicon)"
    },
    "tool": "Kaldi"
  },
  "speech_synthesis": {
    "alignment": "phonetic alignment used",
    "data_selection": "18,250 segments from frequent speaker nmlch, 13h48m after silence removal",
    "quality_metric": "Mel Cepstral Distortion (MCD)",
    "results": {
      "initial_mcd": 6.483,
      "quality": "understandable and transcribable for non-speakers",
      "top_2000_mcd": 5.551
    }
  }
}
~~~~

</details>
