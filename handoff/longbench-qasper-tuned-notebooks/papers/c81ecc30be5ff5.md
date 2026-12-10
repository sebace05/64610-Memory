# QASPER paper 1912.01772

Public block 5 · 3 source chunks · [Exact data and annotations](c81ecc30be5ff5.json) · [All questions](../README.md) · [Stock results for this paper](../../longbench-qasper-stock-notebooks/papers/c81ecc30be5ff5.md)

## Questions

<a name="q-4b9e15e7e39589f3a953e9e6637e00c28269be034f93c00b"></a>

### How is non-standard pronunciation identified?

Question ID `4b9e15e7e39589f3a953e9e6637e00c28269be034f93c00b`

<details><summary>References and reader answers</summary>

**Accepted references**

- Unanswerable
- Original transcription was labeled with additional labels in [] brackets with nonstandard pronunciation.

| Reader input | Prediction | Token F1 (0–100) |
|---|---|---:|
| 512 original reader, paragraphs | unanswerable | 100.00 |
| 512 original reader, JSON | unanswerable | 100.00 |
| 1,024 original reader, paragraphs | unanswerable | 100.00 |
| 1,024 original reader, JSON | unanswerable | 100.00 |
| 2,048 original reader, paragraphs | unanswerable | 100.00 |
| 2,048 original reader, JSON | unanswerable | 100.00 |
| 1,024 selected reader, paragraphs | unanswerable | 100.00 |
| 1,024 selected reader, JSON | unanswerable | 100.00 |
| Full paper, 1024 reader | unanswerable | 100.00 |
| Full paper, 1024 selected reader | unanswerable | 100.00 |
| Full paper, 2048 reader | unanswerable | 100.00 |
| Full paper, 512 reader | unanswerable | 100.00 |
| Full paper, stock reader | Non-standard pronunciation is identified through annotations of mispronunciations, undefined sounds, and non-verbal articulations. | 16.00 |
| stock recent text | Non-standard pronunciation is not identified in the article. | 31.58 |
| stock no context | unanswerable | 100.00 |
| stock bullet notebook | unanswerable | 100.00 |
| stock json | unanswerable | 100.00 |

</details>

<details><summary>Evidence cited by QASPER annotators</summary>

**Annotation 1** · abstention

This annotation has no cited passages.

**Annotation 2** · cites_float

> In addition, the transcription includes annotations for noises and disfluencies including aborted words, mispronunciations, poor intelligibility, repeated and corrected words, false starts, hesitations, undefined sound or pronunciations, non-verbal articulations, and pauses. Foreign words, in this case Spanish words, are also labelled as such.

Figure or table citation

> Table 2: Example of an utterance along with the different annotations. We additionally highlight the code-switching annotations ([SPA] indicates Spanish words) as well as pre-normalized transcriptions that indicating non-standard pronunciations ([!1pu’] indicates that the previous 1 word was pronounced as ‘pu’’ instead of ‘pues’).

</details>

## Notebook history

### Update 1 of 3

<details><summary>Source passage 1</summary>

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

<details><summary>512 tokens · Paragraphs · 457 stored · 1 attempt(s) · accepted</summary>

> A new corpus of spoken Mapudungun, an indigenous language of southern Chile and western Argentina, is publicly released to address resource gaps and the transcription bottleneck in low-resource NLP. With 142 hours of audio recorded between 2001 and 2005 through the AVENUE project, this dataset offers the largest available collection of Mapudungun speech. The recordings, conducted in primary health care settings, include conversations on traditional and Western medicine, involving native speakers aged 16 to 100, with equal gender representation. The data covers three dialects—Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours)—with Huilliche, a separate and nearly extinct language, excluded due to significant grammatical differences.
>
> Mapudungun is a polysynthetic, agglutinative language with complex verb morphology, featuring up to 36 suffix slots. It uniquely places nouns to the right of verbs, unlike most polysynthetic languages, and includes infinitival verb forms without verb agreement. Its inverse voice system assigns agreement to the most animate argument, regardless of role. The original orthography, developed using Spanish keyboard layouts, uses diacritics for non-Spanish sounds and differs from the modern Azumchefe standard. While we plan to normalize the orthography, the original version is retained for historical and cultural value.
>
> The corpus includes detailed annotations for disfluencies, noise, foreign words (e.g., Spanish), and non-verbal elements. After cleaning, the data was converted to Unicode, standardized in line endings, and power-normalized. Turn boundaries were standardized to reduce leading and trailing silence, and misalignments were corrected using alignment techniques. A small sample has been normalized to modern orthography, but full correction remains pending. For NLP tasks, two splits are provided: a single-speaker synthesis set (221.8k sentences from 285 dialogues) and a multi-speaker speech recognition and machine translation set, both split at the dialogue level. The dataset supports research in speech recognition, synthesis, and machine translation, aiming to empower underrepresented communities through accessible, culturally grounded language technology.

</details>

<details><summary>512 tokens · JSON · 314 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies",
    "aborted words",
    "mispronunciations",
    "repeated/corrected words",
    "hesitations",
    "pauses",
    "foreign words (Spanish)"
  ],
  "cleaning": [
    "Latin-1 to Unicode",
    "DOS to UNIX",
    "file renaming",
    "duplicate removal",
    "power normalization",
    "turn boundary standardization",
    "text-audio alignment"
  ],
  "collection": "AVENUE project (2001–2005)",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "grammatical_features": [
    "agglutinative verbs (up to 36 suffixes)",
    "noun incorporation (noun after verb)",
    "infinitival forms",
    "inverse voice system"
  ],
  "language": "Mapudungun (arn)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal, 28 letters, Spanish-based, diacritics for non-Spanish sounds; original preserved for historical value",
  "purpose": "support low-resource NLP, reduce transcription bottleneck, enable research for under-represented communities",
  "speakers": "16 to 100 years old, native speakers, equal gender distribution",
  "splits": {
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 696 stored · 1 attempt(s) · accepted</summary>

> A new corpus of spoken Mapudungun, an indigenous language of southern Chile and western Argentina, is publicly released to address the resource gap and transcription bottleneck for low-resource languages. Mapudungun (iso 639-3: arn) has between 100 and 200 thousand speakers in Chile and 27 to 60 thousand in Argentina, and is classified as threatened by Ethnologue. It is an isolate language with complex, agglutinative verb morphology—some analyses identify up to 36 verb suffix slots—and is polysynthetic, featuring noun incorporation where the noun appears to the right of the verb, unlike most polysynthetic languages. Mapudungun also has infinitival verb forms and an inverse voice system, where agreement is assigned to the most animate argument regardless of grammatical role.
>
> The corpus contains 142 hours of spoken Mapudungun recorded between 2001 and 2005 as part of the AVENUE project, a collaboration between Carnegie Mellon University, the Chilean Ministry of Education, and Universidad de La Frontera. It covers three dialects: Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours), with minor phonetic and semantic differences. The fourth dialect, Huilliche (iso 639-3: huh), is considered a separate, nearly extinct language. The recordings are limited to health care conversations—both traditional Mapuche and Western medical practices—conducted through open-ended, ethnographic interviews with native speakers aged 16 to 100, nearly equally split between men and women. All participants signed consent forms, and culturally sensitive information, including names and proprietary knowledge from Machi (traditional healers), was removed.
>
> The original orthography, developed by the Instituto de Estudios Indígenas, uses a 28-letter alphabet based on the Spanish keyboard, with diacritics for non-Spanish sounds. While this differs from the modern standard orthography (Azumchefe), the original version is preserved for historical and cultural value. Transcriptions include detailed annotations for disfluencies, such as false starts, hesitations, repetitions, mispronunciations, and foreign words (mostly Spanish). The data was cleaned to improve usability: encoding was converted from Latin-1 to Unicode, line endings standardized, and duplicate or misnamed files corrected. Acoustic normalization was applied, including power normalization and standardization of turn boundaries to improve alignment for speech recognition and synthesis.
>
> The dataset is split into training, development, and test sets at the dialogue level. For single-speaker speech synthesis, the training set includes 221,800 sentences from 285 dialogues, with 12 and 46 dialogues reserved for development and test. For speech recognition and machine translation, a multi-speaker training set is created using all dialogues, with splits designed to maintain dialogue-level coherence. Alignment between text and audio was refined using techniques for found data, though orthographic inconsistencies may still affect alignment accuracy. The authors plan to normalize the orthography in future work but emphasize the historical and cultural importance of the original transcriptions. This resource supports foundational NLP research in low-resource settings and offers practical baselines for speech recognition, synthesis, and machine translation in Mapudungun.

</details>

<details><summary>1,024 tokens · JSON · 343 stored · 2 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": "noises, disfluencies (aborted words, mispronunciations, hesitations, false starts, repetitions, corrections), foreign words (Spanish) labeled",
  "baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "challenges": [
    "transcription bottleneck",
    "complex verb morphology (up to 36 suffix slots)",
    "polysynthetic with noun incorporation (noun after verb)",
    "infinitival verbs",
    "inverse voice system (highest agreement with most animate argument)"
  ],
  "cleaning": "Latin-1 → Unicode, DOS → UNIX, file renaming, duplicates removed, power normalization, turn boundaries standardized, text-audio alignment improved",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (Western and Mapuche traditional medicine)",
  "language": "Mapudungun (arn)",
  "orthography": "28-letter supra-dialectal alphabet based on Spanish keyboard; diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe; preserved for historical/cultural value",
  "significance": "first large public Mapudungun corpus; addresses resource gap and transcription bottleneck; supports low-resource NLP; culturally authentic, Mapuche-led ethnographic recordings",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "splits": {
    "speech_recognition": "dialogue-level split, multi-speaker",
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 588 stored · 1 attempt(s) · accepted</summary>

> A new corpus of spoken Mapudungun, an indigenous language of southern Chile and western Argentina, is publicly released to address the resource gap and transcription bottleneck for low-resource languages. The dataset includes 142 hours of audio recordings from the AVENUE project (2001–2005), originally spanning 170 hours, with clean, standardized versions now available for research. The recordings cover three dialects—Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours)—and are culturally grounded in primary health care discussions, including both traditional and Western medicine, with participants ranging from 16 to 100 years old. All interviews followed ethnographic protocols, with informed consent and anonymization, and culturally sensitive content—such as proprietary knowledge from Machi healers—was removed.
>
> Mapudungun is a polysynthetic language with complex verb morphology, featuring up to 36 suffix slots in some analyses. Its unique grammatical traits include noun incorporation with the noun appearing to the right of the verb, infinitival verb forms, and an inverse voice system where agreement is based on animacy hierarchy rather than thematic role. The language is classified as threatened by Ethnologue, with 100–200 thousand speakers in Chile and 27–60 thousand in Argentina. The corpus is notable for being created by native Mapuche speakers using natural, culturally relevant conversation.
>
> The original orthography, developed by the Instituto de Estudios Indígenas, uses a 28-letter alphabet based on Spanish keyboard layouts, with diacritics for non-Spanish sounds. While this differs from the modern standard orthography (Azumchefe), the original transcriptions are preserved for historical and cultural value. The dataset includes detailed annotations for disfluencies, such as hesitations, false starts, repetitions, and mispronunciations, as well as labels for foreign words like Spanish. Audio and text were aligned using transcription tools and re-aligned through a data-driven process to improve turn boundaries and alignment accuracy.
>
> The corpus is split into training, development, and test sets at the dialogue level. For single-speaker speech synthesis, the training set includes 221,800 sentences from 285 dialogues, with 12 and 46 dialogues reserved for development and test. For speech recognition and machine translation, a separate training set is created using multi-speaker dialogues. All data has been cleaned: encoding converted to Unicode, line endings standardized, and duplicates removed. Power normalization and silence trimming were applied to improve consistency. While orthographic inconsistencies remain a challenge, efforts are underway to normalize spelling to improve alignment and model performance. This resource supports foundational NLP research in low-resource settings and offers practical baselines for speech recognition, synthesis, and translation.

</details>

<details><summary>2,048 tokens · JSON · 380 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies (false starts, hesitations, repetitions, corrections)",
    "foreign words (Spanish) labeled"
  ],
  "cleaning": [
    "converted text encoding to Unicode",
    "DOS to UNIX line endings",
    "renamed misnamed files",
    "removed duplicates",
    "power normalization",
    "standardized turn boundaries",
    "re-aligned text to audio using found-data techniques",
    "intended but not yet completed: orthography normalization (spelling correction)"
  ],
  "dialects": {
    "huilliche": "classified as separate language (huh), nearly extinct",
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "language": "Mapudungun (arn)",
  "language_status": "threatened (Ethnologue)",
  "morphology": "highly agglutinative verbs (up to 36 suffix slots), polysynthetic with noun incorporation (noun to right of verb), infinitival verb forms, inverse voice system (highest agreement with most animate argument)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal 28-letter alphabet based on Spanish keyboard; uses diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe orthography; original transcriptions preserved for historical/cultural value",
  "research_impact": "addresses transcription bottleneck, enables low-resource NLP, supports under-represented communities",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "splits": {
    "speech_recognition": "dialogue-level splits, speaker-level data for multi-speaker experiments",
    "speech_synthesis": {
      "dev": "12 conversations",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

### Update 2 of 3

<details><summary>Source passage 2</summary>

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

<details><summary>512 tokens · Paragraphs · 400 stored · 2 attempt(s) · accepted</summary>

> A new Mapudungun corpus of 142 hours of audio from 2001–2005 offers the largest available collection of spoken Mapudungun, recorded in health care settings with native speakers aged 16–100, equally gendered. It includes three dialects: Nguluche (110h), Lafkenche (20h), Pewenche (10h), with Huilliche excluded due to grammatical divergence. The language is polysynthetic, with up to 36 verb suffixes, nouns to the right of verbs, and an inverse voice system assigning agreement to the most animate argument. Original orthography (Spanish-based, with diacritics) is retained for cultural value; full normalization is pending.
>
> Data includes annotations for disfluencies, noise, Spanish interjections, and non-verbal elements. After cleaning, it was standardized in line endings, power-normalized, and turn boundaries aligned. Two splits are provided: a single-speaker synthesis set (221.8k sentences) and a multi-speaker speech recognition and machine translation set. The dataset supports speech recognition, synthesis, machine translation, code-switching studies, historical orthography research, and large language model training.
>
> Baseline results: speech synthesis achieved 5.551 MCD (from 6.483) using top 2000 segments from speaker nmlch, improving clarity to transcribable levels. Speech recognition reached 30% phone error with a generated phonetic lexicon, outperforming character-based models. Machine translation (Transformer, 5000 subwords) achieved 20.4 BLEU to Spanish and ~13.4 BLEU to Mapudungun, with lower performance in the reverse direction due to morphological complexity. The resource enables dialogue systems, predictive keyboards, and ethnographic research into Mapuche culture and traditional medicine.

</details>

<details><summary>512 tokens · JSON · 314 stored · 3 attempt(s) · carried forward after failed attempts</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies",
    "aborted words",
    "mispronunciations",
    "repeated/corrected words",
    "hesitations",
    "pauses",
    "foreign words (Spanish)"
  ],
  "cleaning": [
    "Latin-1 to Unicode",
    "DOS to UNIX",
    "file renaming",
    "duplicate removal",
    "power normalization",
    "turn boundary standardization",
    "text-audio alignment"
  ],
  "collection": "AVENUE project (2001–2005)",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "grammatical_features": [
    "agglutinative verbs (up to 36 suffixes)",
    "noun incorporation (noun after verb)",
    "infinitival forms",
    "inverse voice system"
  ],
  "language": "Mapudungun (arn)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal, 28 letters, Spanish-based, diacritics for non-Spanish sounds; original preserved for historical value",
  "purpose": "support low-resource NLP, reduce transcription bottleneck, enable research for under-represented communities",
  "speakers": "16 to 100 years old, native speakers, equal gender distribution",
  "splits": {
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 854 stored · 1 attempt(s) · accepted</summary>

> A new public corpus of spoken Mapudungun, an endangered indigenous language of southern Chile and western Argentina (iso 639-3: arn), addresses critical resource gaps in low-resource language technology. With 100–200 thousand speakers in Chile and 27–60 thousand in Argentina, Mapudungun is classified as threatened by Ethnologue. It is an agglutinative, polysynthetic isolate with complex verb morphology—up to 36 suffix slots—and features noun incorporation, inverse voice agreement (assigning agreement to the most animate argument), and infinitival verb forms. The corpus contains 142 hours of audio from the AVENUE project (2001–2005), a collaboration between Carnegie Mellon University, the Chilean Ministry of Education, and Universidad de La Frontera, covering three dialects: Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours), with minor phonetic and semantic differences. Huilliche (iso 639-3: huh) is a separate, nearly extinct language not included. All recordings are from ethnographic interviews with native speakers aged 16–100, nearly equally split by gender, and culturally sensitive content—including names and Machi knowledge—was removed.
>
> The original orthography, based on a 28-letter Spanish keyboard with diacritics, is preserved for historical and cultural value, though a modern standard (Azumchefe) exists. Transcriptions include detailed annotations for disfluencies, foreign words (mostly Spanish), and phonetic variation. Data were cleaned via Unicode encoding, standardized line endings, and duplicate file correction. Acoustic normalization—including power normalization and turn boundary standardization—improves alignment for speech recognition and synthesis. The dataset is split at the dialogue level: for single-speaker synthesis, 221,800 sentences from 285 dialogues are used, with 12 and 46 reserved for development and test. For multi-speaker tasks, all dialogues are used with splits maintaining coherence. Test sets include both unique and overlapping speakers to evaluate generalization.
>
> The corpus enables research in speech recognition, speech synthesis, machine translation, and sociolinguistics. Spanish translations allow end-to-end speech translation and code-switching studies. Annotations of non-standard orthography support research on historical orthographic change and spelling correction. The large volume of data supports training large language models for predictive keyboards and dialogue systems. Dialogues, annotated by speaker turn, are ideal for building chatbot-like applications. Ethnographic applications are also significant, as conversations contrast traditional and Western medicine, revealing cultural insights.
>
> Baseline systems were built using Kaldi for speech recognition. Without a Mapudungun pronunciation lexicon, two approaches were tested: character-to-phoneme mapping and a generated phonetic lexicon. The latter reduced phone error rate to 30%, from 60% in the first setting. Speech synthesis used a statistical clustergen model trained on 13 hours and 48 minutes of phonetically balanced, single-speaker data from speaker nmlch, with silence removed via F0 analysis. Mel Cepstral Distortion (MCD) dropped from 6.483 to 5.551 after selecting top 2000 segments, improving speech quality to transcribable for non-speakers. For machine translation, a Transformer model with 5 layers, 512 embeddings, and 2048 feedforward size was trained using Byte-Pair Encoding (5000 subwords). BLEU scores reached 20.4 in Spanish-to-Mapudungun, but only 13.4 in the reverse direction, due to Mapudungun’s polysynthetic morphology.
>
> This resource fills a critical gap in Indigenous language NLP, offering strong baselines and broad applications across language technology and cultural research. It is one of the most comprehensive Mapudungun corpora to date, with potential to advance both technical and anthropological understanding.

</details>

<details><summary>1,024 tokens · JSON · 838 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": "noises, disfluencies (aborted words, mispronunciations, hesitations, false starts, repetitions, corrections), foreign words (Spanish) labeled, code-switching patterns, orthographic non-standardization",
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation",
    "code-switching analysis",
    "historical orthography change study",
    "spelling normalization",
    "large language model training",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic and sociological research",
    "morphostyntax study (polysynthetic language insights)",
    "bilingual education",
    "language preservation"
  ],
  "baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "challenges": [
    "transcription bottleneck",
    "complex verb morphology (up to 36 suffix slots)",
    "polysynthetic with noun incorporation (noun after verb)",
    "infinitival verbs",
    "inverse voice system (highest agreement with most animate argument)"
  ],
  "cleaning": "Latin-1 → Unicode, DOS → UNIX, file renaming, duplicates removed, power normalization, turn boundaries standardized, text-audio alignment improved",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (Western and Mapuche traditional medicine)",
  "language": "Mapudungun (arn)",
  "machine_translation": {
    "comparison": "better in Spanish direction, reflects morphological complexity",
    "metrics": "BLEU (Spanish→Mapudungun: 20.4, Mapudungun→Spanish: ~13.4)",
    "model": "Transformer (5 layers, 512 embedding, 2048 FFN, 8 heads)",
    "note": "lower performance in Mapudungun direction due to polysynthetic morphology",
    "training": "subword BPE (5000 shared vocab), Adam optimizer, 200 epochs, dropout 0.4, label smoothing 0.1"
  },
  "orthography": "28-letter supra-dialectal alphabet based on Spanish keyboard; diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe; preserved for historical/cultural value",
  "research_impact": "supports NLP, historical linguistics, sociolinguistics, cultural preservation, and intercultural education",
  "significance": "first large public Mapudungun corpus; addresses resource gap and transcription bottleneck; supports low-resource NLP; culturally authentic, Mapuche-led ethnographic recordings",
  "source": "NSF grants IIS-0121631 (AVENUE), IIS-0534217",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "speech_recognition": {
    "lexicon": "character-based (60% CER) and phonetic (30% phone error)",
    "note": "results reasonable given data quality and lack of pronunciation lexica; could improve with in-domain language models or multi-source training using Spanish translations",
    "performance": "phonetic lexicon improves accuracy significantly",
    "tool": "Kaldi"
  },
  "speech_synthesis": {
    "data": "13h 48m from 18,250 turns of nmlch, silence removed via F0",
    "improvement": "from understandable only with text to understandable and transcribable",
    "method": "phonetic alignment, statistical synthesizer (clustergen)",
    "note": "non-neural, data selection improves training for future neural models",
    "quality": "MCD 5.551 (top 2000 segments) — speech now transcribable by non-native speakers",
    "training": "top 2000 segments selected for better alignment"
  },
  "splits": {
    "machine_translation": "same splits as speech recognition, parallel sentences used for training",
    "speech_recognition": "dialogue-level split, multi-speaker",
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours",
  "unique_features": "goldmine for morphostyntax, code-switching, orthographic evolution, dialogue modeling, ethnographic insights"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 657 stored · 1 attempt(s) · accepted</summary>

> A new public corpus of spoken Mapudungun, an endangered indigenous language of southern Chile and western Argentina, contains 142 hours of audio from the AVENUE project (2001–2005), originally spanning 170 hours. The recordings, now cleaned and standardized, cover three dialects—Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours)—and feature culturally grounded conversations in primary health care settings, including discussions of traditional and Western medicine, with participants aged 16 to 100. All interviews followed ethnographic protocols with informed consent and anonymization, and sensitive content, such as proprietary Machi healer knowledge, was removed.
>
> Mapudungun is a polysynthetic language with complex verb morphology, up to 36 suffix slots in some analyses, and unique grammatical features like noun incorporation, infinitival forms, and an inverse voice system based on animacy hierarchy. With 100–200 thousand speakers in Chile and 27–60 thousand in Argentina, it is classified as threatened by Ethnologue. The corpus was created by native Mapuche speakers using natural, culturally relevant dialogue, offering rich linguistic and sociocultural data.
>
> The original orthography, based on a 28-letter Spanish keyboard layout with diacritics, is preserved for historical value, though a modern standard (Azumchefe) is used today. The dataset includes detailed annotations for disfluencies, foreign words (especially Spanish), and code-switching patterns. Audio and text were aligned through a data-driven process to improve turn boundaries and consistency. The data is split into training, development, and test sets at the dialogue level, with unique speakers included in the test set to evaluate generalization across seen and new speakers. The same splits are used for machine translation experiments.
>
> The corpus supports a range of NLP applications: speech recognition, speech synthesis, machine translation, and studies of code-switching and orthographic evolution. Baseline systems show promising results—speech synthesis achieves a Mel Cepstral Distortion (MCD) of 5.551 on the best 2000 segments, improving from 6.483, making generated speech understandable even to non-Mapudungun speakers. Speech recognition reaches a 30% phone error rate with a generated phonetic lexicon, compared to 60% under a character-to-phoneme assumption. Machine translation systems using Transformer models achieve 20.4 BLEU in Spanish and around 13.4 in Mapudungun, with the latter being more challenging due to polysynthetic morphology.
>
> The resource also enables research into morphostyntax, historical orthography, and language change as Mapudungun transitions from oral to written forms. It supports predictive keyboard development, dialogue systems, and chatbots. Beyond NLP, the data is invaluable for ethnographic and sociological studies of Mapuche culture, traditional medicine, and intercultural education. As a large-scale, culturally sensitive, and linguistically rich dataset, it stands out among Indigenous language corpora in Latin America for its scope and interdisciplinary potential.

</details>

<details><summary>2,048 tokens · JSON · 927 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies (false starts, hesitations, repetitions, corrections)",
    "foreign words (Spanish) labeled",
    "code-switching patterns",
    "orthographic variation",
    "historical orthography change"
  ],
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation",
    "code-switching analysis",
    "historical orthography study",
    "spelling normalization",
    "large language model training",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic and sociological research",
    "intercultural bilingual education",
    "language preservation"
  ],
  "cleaning": [
    "converted text encoding to Unicode",
    "DOS to UNIX line endings",
    "renamed misnamed files",
    "removed duplicates",
    "power normalization",
    "standardized turn boundaries",
    "re-aligned text to audio using found-data techniques",
    "orthography normalization (spelling correction)"
  ],
  "conclusion": "resource enables strong baselines in NLP for Mapudungun, supports low-resource language tech, and serves cultural and linguistic research needs",
  "dialects": {
    "huilliche": "classified as separate language (huh), nearly extinct",
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "funding": "NSF grants IIS-0121631 (AVENUE) and IIS-0534217",
  "language": "Mapudungun (arn)",
  "language_status": "threatened (Ethnologue)",
  "machine_translation": {
    "applications": "end-to-end speech translation, bilingual education, cultural preservation",
    "hyperparameters": "dropout 0.4, label smoothing 0.1, Adam optimizer, 200 epochs with decay",
    "metrics": "BLEU (Spanish→Mapudungun: 20.4, Mapudungun→Spanish: ~13.4)",
    "model": "Transformer (5 layers, 512 embedding, 2048 FFN, 8 heads)",
    "note": "lower performance in Mapudungun direction due to polysynthetic morphology",
    "training": "subword (BPE, 5000 vocab), shared between languages"
  },
  "morphology": "highly agglutinative verbs (up to 36 suffix slots), polysynthetic with noun incorporation (noun to right of verb), infinitival verb forms, inverse voice system (highest agreement with most animate argument)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal 28-letter alphabet based on Spanish keyboard; uses diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe orthography; original transcriptions preserved for historical/cultural value",
  "related_work": [
    "grammar studies since colonial era",
    "morphology-based spelling correction (BIBREF22)",
    "rule-phrase hybrid MT (BIBREF23, BIBREF6, BIBREF24, BIBREF25)",
    "similar Indigenous language corpora in Latin America (e.g., Mixtec, Arapaho, Quechua, Chatino)"
  ],
  "research_impact": "addresses transcription bottleneck, enables low-resource NLP, supports under-represented communities",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "speech_recognition": {
    "lexicon": "character-level and phonetic (generated)",
    "note": "performance limited by lack of pronunciation lexica and clean data",
    "results": {
      "char_error_rate": "60%",
      "improvement": "significant boost from phonetic lexicon",
      "note": "results reasonable for low-resource setting; could improve with in-domain language models or neural ASR",
      "phone_error_rate": "30% (with phonetic lexicon)"
    },
    "split": "across conversations",
    "system": "Kaldi"
  },
  "speech_synthesis": {
    "data": "13h 48m from 18,250 turns of speaker nmlch, silence removed via F0 analysis",
    "method": "phonetic alignment, statistical synthesizer (clustergen)",
    "purpose": "training data for statistical and neural systems",
    "quality": "MCD 5.551 (top 2000 segments) — speech now transcribable by non-native speakers"
  },
  "splits": {
    "machine_translation": "same splits as speech recognition, parallel sentences used for training",
    "speech_recognition": "dialogue-level splits, speaker-level data for multi-speaker experiments",
    "speech_synthesis": {
      "dev": "12 conversations",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

### Update 3 of 3

<details><summary>Source passage 3</summary>

> (LETRAS), with supplemental funding from NSF's Office of International Science and Education. Preliminary funding for work on Mapudungun was also provided by DARPA The experimental material is based upon work generously supported by the National Science Foundation under grant 1761548.

</details>

<details><summary>512 tokens · Paragraphs · 439 stored · 1 attempt(s) · accepted</summary>

> A new Mapudungun corpus of 142 hours of audio from 2001–2005 is the largest available collection of spoken Mapudungun, recorded in health care settings with native speakers aged 16–100, equally gendered. It includes three dialects: Nguluche (110h), Lafkenche (20h), Pewenche (10h), with Huilliche excluded due to grammatical divergence. The language is polysynthetic, featuring up to 36 verb suffixes, nouns placed to the right of verbs, and an inverse voice system assigning agreement to the most animate argument. Original Spanish-based orthography with diacritics is preserved for cultural significance; full normalization remains pending.
>
> The dataset includes annotations for disfluencies, noise, Spanish interjections, and non-verbal elements. After cleaning, it was standardized in line endings, power-normalized, and turn boundaries aligned. Two splits are available: a single-speaker synthesis set (221.8k sentences) and a multi-speaker speech recognition and machine translation set. It supports speech recognition, synthesis, machine translation, code-switching studies, historical orthography research, and large language model training.
>
> Baseline results show speech synthesis achieved 5.551 MCD (from 6.483) using top 2000 segments from speaker nmlch, improving clarity to transcribable levels. Speech recognition reached 30% phone error with a generated phonetic lexicon, outperforming character-based models. Machine translation (Transformer, 5000 subwords) achieved 20.4 BLEU to Spanish and ~13.4 BLEU to Mapudungun, with lower performance in reverse due to morphological complexity. The resource enables dialogue systems, predictive keyboards, and ethnographic research into Mapuche culture and traditional medicine.
>
> Funding for this work was provided by the National Science Foundation under grant 1761548, with supplemental support from NSF’s Office of International Science and Education, and preliminary funding from DARPA.

</details>

<details><summary>512 tokens · JSON · 343 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies",
    "aborted words",
    "mispronunciations",
    "repeated/corrected words",
    "hesitations",
    "pauses",
    "foreign words (Spanish)"
  ],
  "cleaning": [
    "Latin-1 to Unicode",
    "DOS to UNIX",
    "file renaming",
    "duplicate removal",
    "power normalization",
    "turn boundary standardization",
    "text-audio alignment"
  ],
  "collection": "AVENUE project (2001–2005)",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "funding": [
    "NSF grant 1761548",
    "DARPA",
    "NSF's Office of International Science and Education"
  ],
  "grammatical_features": [
    "agglutinative verbs (up to 36 suffixes)",
    "noun incorporation (noun after verb)",
    "infinitival forms",
    "inverse voice system"
  ],
  "language": "Mapudungun (arn)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal, 28 letters, Spanish-based, diacritics for non-Spanish sounds; original preserved for historical value",
  "purpose": "support low-resource NLP, reduce transcription bottleneck, enable research for under-represented communities",
  "speakers": "16 to 100 years old, native speakers, equal gender distribution",
  "splits": {
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>

<details><summary>1,024 tokens · Paragraphs · 894 stored · 1 attempt(s) · accepted</summary>

> A new public corpus of spoken Mapudungun, an endangered indigenous language of southern Chile and western Argentina (iso 639-3: arn), addresses critical resource gaps in low-resource language technology. With 100–200 thousand speakers in Chile and 27–60 thousand in Argentina, Mapudungun is classified as threatened by Ethnologue. It is an agglutinative, polysynthetic isolate with complex verb morphology—up to 36 suffix slots—and features noun incorporation, inverse voice agreement (assigning agreement to the most animate argument), and infinitival verb forms. The corpus contains 142 hours of audio from the AVENUE project (2001–2005), a collaboration between Carnegie Mellon University, the Chilean Ministry of Education, and Universidad de La Frontera, covering three dialects: Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours), with minor phonetic and semantic differences. Huilliche (iso 639-3: huh) is a separate, nearly extinct language not included. All recordings are from ethnographic interviews with native speakers aged 16–100, nearly equally split by gender, and culturally sensitive content—including names and Machi knowledge—was removed.
>
> The original orthography, based on a 28-letter Spanish keyboard with diacritics, is preserved for historical and cultural value, though a modern standard (Azumchefe) exists. Transcriptions include detailed annotations for disfluencies, foreign words (mostly Spanish), and phonetic variation. Data were cleaned via Unicode encoding, standardized line endings, and duplicate file correction. Acoustic normalization—including power normalization and turn boundary standardization—improves alignment for speech recognition and synthesis. The dataset is split at the dialogue level: for single-speaker synthesis, 221,800 sentences from 285 dialogues are used, with 12 and 46 reserved for development and test. For multi-speaker tasks, all dialogues are used with splits maintaining coherence. Test sets include both unique and overlapping speakers to evaluate generalization.
>
> The corpus enables research in speech recognition, speech synthesis, machine translation, and sociolinguistics. Spanish translations allow end-to-end speech translation and code-switching studies. Annotations of non-standard orthography support research on historical orthographic change and spelling correction. The large volume of data supports training large language models for predictive keyboards and dialogue systems. Dialogues, annotated by speaker turn, are ideal for building chatbot-like applications. Ethnographic applications are also significant, as conversations contrast traditional and Western medicine, revealing cultural insights.
>
> Baseline systems were built using Kaldi for speech recognition. Without a Mapudungun pronunciation lexicon, two approaches were tested: character-to-phoneme mapping and a generated phonetic lexicon. The latter reduced phone error rate to 30%, from 60% in the first setting. Speech synthesis used a statistical clustergen model trained on 13 hours and 48 minutes of phonetically balanced, single-speaker data from speaker nmlch, with silence removed via F0 analysis. Mel Cepstral Distortion (MCD) dropped from 6.483 to 5.551 after selecting top 2000 segments, improving speech quality to transcribable for non-speakers. For machine translation, a Transformer model with 5 layers, 512 embeddings, and 2048 feedforward size was trained using Byte-Pair Encoding (5000 subwords). BLEU scores reached 20.4 in Spanish-to-Mapudungun, but only 13.4 in the reverse direction, due to Mapudungun’s polysynthetic morphology.
>
> This resource fills a critical gap in Indigenous language NLP, offering strong baselines and broad applications across language technology and cultural research. It is one of the most comprehensive Mapudungun corpora to date, with potential to advance both technical and anthropological understanding. The project was supported by the National Science Foundation under grant 1761548, with supplemental funding from NSF's Office of International Science and Education, and preliminary funding from DARPA.

</details>

<details><summary>1,024 tokens · JSON · 867 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": "noises, disfluencies (aborted words, mispronunciations, hesitations, false starts, repetitions, corrections), foreign words (Spanish) labeled, code-switching patterns, orthographic non-standardization",
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation",
    "code-switching analysis",
    "historical orthography change study",
    "spelling normalization",
    "large language model training",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic and sociological research",
    "morphostyntax study (polysynthetic language insights)",
    "bilingual education",
    "language preservation"
  ],
  "baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "challenges": [
    "transcription bottleneck",
    "complex verb morphology (up to 36 suffix slots)",
    "polysynthetic with noun incorporation (noun after verb)",
    "infinitival verbs",
    "inverse voice system (highest agreement with most animate argument)"
  ],
  "cleaning": "Latin-1 → Unicode, DOS → UNIX, file renaming, duplicates removed, power normalization, turn boundaries standardized, text-audio alignment improved",
  "dialects": {
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (Western and Mapuche traditional medicine)",
  "language": "Mapudungun (arn)",
  "machine_translation": {
    "comparison": "better in Spanish direction, reflects morphological complexity",
    "metrics": "BLEU (Spanish→Mapudungun: 20.4, Mapudungun→Spanish: ~13.4)",
    "model": "Transformer (5 layers, 512 embedding, 2048 FFN, 8 heads)",
    "note": "lower performance in Mapudungun direction due to polysynthetic morphology",
    "training": "subword BPE (5000 shared vocab), Adam optimizer, 200 epochs, dropout 0.4, label smoothing 0.1"
  },
  "orthography": "28-letter supra-dialectal alphabet based on Spanish keyboard; diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe; preserved for historical/cultural value",
  "research_impact": "supports NLP, historical linguistics, sociolinguistics, cultural preservation, and intercultural education",
  "significance": "first large public Mapudungun corpus; addresses resource gap and transcription bottleneck; supports low-resource NLP; culturally authentic, Mapuche-led ethnographic recordings",
  "source": "NSF grants IIS-0121631 (AVENUE), IIS-0534217, IIS-1761548; supplemental funding from NSF's Office of International Science and Education; preliminary funding from DARPA",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "speech_recognition": {
    "lexicon": "character-based (60% CER) and phonetic (30% phone error)",
    "note": "results reasonable given data quality and lack of pronunciation lexica; could improve with in-domain language models or multi-source training using Spanish translations",
    "performance": "phonetic lexicon improves accuracy significantly",
    "tool": "Kaldi"
  },
  "speech_synthesis": {
    "data": "13h 48m from 18,250 turns of nmlch, silence removed via F0",
    "improvement": "from understandable only with text to understandable and transcribable",
    "method": "phonetic alignment, statistical synthesizer (clustergen)",
    "note": "non-neural, data selection improves training for future neural models",
    "quality": "MCD 5.551 (top 2000 segments) — speech now transcribable by non-native speakers",
    "training": "top 2000 segments selected for better alignment"
  },
  "splits": {
    "machine_translation": "same splits as speech recognition, parallel sentences used for training",
    "speech_recognition": "dialogue-level split, multi-speaker",
    "speech_synthesis": {
      "dev": "12 conversations",
      "speaker": "nmlch",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours",
  "unique_features": "goldmine for morphostyntax, code-switching, orthographic evolution, dialogue modeling, ethnographic insights"
}
~~~~

</details>

<details><summary>2,048 tokens · Paragraphs · 718 stored · 1 attempt(s) · accepted</summary>

> A new public corpus of spoken Mapudungun, an endangered indigenous language of southern Chile and western Argentina, contains 142 hours of audio from the AVENUE project (2001–2005), originally spanning 170 hours. The recordings, now cleaned and standardized, cover three dialects—Nguluche (110 hours), Lafkenche (20 hours), and Pewenche (10 hours)—and feature culturally grounded conversations in primary health care settings, including discussions of traditional and Western medicine, with participants aged 16 to 100. All interviews followed ethnographic protocols with informed consent and anonymization, and sensitive content, such as proprietary Machi healer knowledge, was removed.
>
> Mapudungun is a polysynthetic language with complex verb morphology, up to 36 suffix slots in some analyses, and unique grammatical features like noun incorporation, infinitival forms, and an inverse voice system based on animacy hierarchy. With 100–200 thousand speakers in Chile and 27–60 thousand in Argentina, it is classified as threatened by Ethnologue. The corpus was created by native Mapuche speakers using natural, culturally relevant dialogue, offering rich linguistic and sociocultural data.
>
> The original orthography, based on a 28-letter Spanish keyboard layout with diacritics, is preserved for historical value, though a modern standard (Azumchefe) is used today. The dataset includes detailed annotations for disfluencies, foreign words (especially Spanish), and code-switching patterns. Audio and text were aligned through a data-driven process to improve turn boundaries and consistency. The data is split into training, development, and test sets at the dialogue level, with unique speakers included in the test set to evaluate generalization across seen and new speakers. The same splits are used for machine translation experiments.
>
> The corpus supports a range of NLP applications: speech recognition, speech synthesis, machine translation, and studies of code-switching and orthographic evolution. Baseline systems show promising results—speech synthesis achieves a Mel Cepstral Distortion (MCD) of 5.551 on the best 2000 segments, improving from 6.483, making generated speech understandable even to non-Mapudungun speakers. Speech recognition reaches a 30% phone error rate with a generated phonetic lexicon, compared to 60% under a character-to-phoneme assumption. Machine translation systems using Transformer models achieve 20.4 BLEU in Spanish and around 13.4 in Mapudungun, with the latter being more challenging due to polysynthetic morphology.
>
> The resource also enables research into morphostyntax, historical orthography, and language change as Mapudungun transitions from oral to written forms. It supports predictive keyboard development, dialogue systems, and chatbots. Beyond NLP, the data is invaluable for ethnographic and sociological studies of Mapuche culture, traditional medicine, and intercultural education. As a large-scale, culturally sensitive, and linguistically rich dataset, it stands out among Indigenous language corpora in Latin America for its scope and interdisciplinary potential.
>
> This corpus was developed with support from the National Science Foundation under grant 1761548, with supplemental funding from the NSF's Office of International Science and Education, and preliminary funding from DARPA. The work represents a significant contribution to both linguistic preservation and technological innovation in Indigenous language research.

</details>

<details><summary>2,048 tokens · JSON · 953 stored · 1 attempt(s) · accepted</summary>

~~~~json
{
  "annotations": [
    "noises",
    "disfluencies (false starts, hesitations, repetitions, corrections)",
    "foreign words (Spanish) labeled",
    "code-switching patterns",
    "orthographic variation",
    "historical orthography change"
  ],
  "applications": [
    "speech recognition",
    "speech synthesis",
    "machine translation",
    "code-switching analysis",
    "historical orthography study",
    "spelling normalization",
    "large language model training",
    "predictive keyboards",
    "dialogue systems",
    "chatbots",
    "ethnographic and sociological research",
    "intercultural bilingual education",
    "language preservation"
  ],
  "cleaning": [
    "converted text encoding to Unicode",
    "DOS to UNIX line endings",
    "renamed misnamed files",
    "removed duplicates",
    "power normalization",
    "standardized turn boundaries",
    "re-aligned text to audio using found-data techniques",
    "orthography normalization (spelling correction)"
  ],
  "conclusion": "resource enables strong baselines in NLP for Mapudungun, supports low-resource language tech, and serves cultural and linguistic research needs",
  "dialects": {
    "huilliche": "classified as separate language (huh), nearly extinct",
    "lafkenche": "20 hours",
    "nguluche": "110 hours",
    "pewenche": "10 hours"
  },
  "domain": "health care (traditional and Western)",
  "funding": "NSF grants IIS-0121631 (AVENUE), IIS-0534217, and 1761548; supplemental from NSF's Office of International Science and Education; preliminary support from DARPA",
  "language": "Mapudungun (arn)",
  "language_status": "threatened (Ethnologue)",
  "machine_translation": {
    "applications": "end-to-end speech translation, bilingual education, cultural preservation",
    "hyperparameters": "dropout 0.4, label smoothing 0.1, Adam optimizer, 200 epochs with decay",
    "metrics": "BLEU (Spanish→Mapudungun: 20.4, Mapudungun→Spanish: ~13.4)",
    "model": "Transformer (5 layers, 512 embedding, 2048 FFN, 8 heads)",
    "note": "lower performance in Mapudungun direction due to polysynthetic morphology",
    "training": "subword (BPE, 5000 vocab), shared between languages"
  },
  "morphology": "highly agglutinative verbs (up to 36 suffix slots), polysynthetic with noun incorporation (noun to right of verb), infinitival verb forms, inverse voice system (highest agreement with most animate argument)",
  "nlp_baselines": [
    "speech recognition",
    "speech synthesis",
    "machine translation"
  ],
  "orthography": "supra-dialectal 28-letter alphabet based on Spanish keyboard; uses diacritics for non-Spanish sounds; original conventions differ from modern Azumchefe orthography; original transcriptions preserved for historical/cultural value",
  "related_work": [
    "grammar studies since colonial era",
    "morphology-based spelling correction (BIBREF22)",
    "rule-phrase hybrid MT (BIBREF23, BIBREF6, BIBREF24, BIBREF25)",
    "similar Indigenous language corpora in Latin America (e.g., Mixtec, Arapaho, Quechua, Chatino)"
  ],
  "research_impact": "addresses transcription bottleneck, enables low-resource NLP, supports under-represented communities",
  "speakers": "16 to 100 years old, equal gender distribution, native speakers",
  "speech_recognition": {
    "lexicon": "character-level and phonetic (generated)",
    "note": "performance limited by lack of pronunciation lexica and clean data",
    "results": {
      "char_error_rate": "60%",
      "improvement": "significant boost from phonetic lexicon",
      "note": "results reasonable for low-resource setting; could improve with in-domain language models or neural ASR",
      "phone_error_rate": "30% (with phonetic lexicon)"
    },
    "split": "across conversations",
    "system": "Kaldi"
  },
  "speech_synthesis": {
    "data": "13h 48m from 18,250 turns of speaker nmlch, silence removed via F0 analysis",
    "method": "phonetic alignment, statistical synthesizer (clustergen)",
    "purpose": "training data for statistical and neural systems",
    "quality": "MCD 5.551 (top 2000 segments) — speech now transcribable by non-native speakers"
  },
  "splits": {
    "machine_translation": "same splits as speech recognition, parallel sentences used for training",
    "speech_recognition": "dialogue-level splits, speaker-level data for multi-speaker experiments",
    "speech_synthesis": {
      "dev": "12 conversations",
      "test": "46 conversations",
      "training": "221.8k sentences from 285 dialogues"
    }
  },
  "total_duration": "142 hours"
}
~~~~

</details>
