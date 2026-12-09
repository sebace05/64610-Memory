"""Deterministic, training-only QASPER v0.3 sample. No generation or network I/O."""
from pathlib import Path
import json
import random
import re
import unicodedata

from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper

RENDERER = "paper-memory-title-abstract-paragraph-v1"
EXCLUDED = frozenset(('1611.02550', '1701.08118', '1707.06939',
                      '2003.05377', '1910.03814', '1912.05066'))
STRATA = ((2049, 4096, 2), (4097, 8192, 3), (8193, 12288, 3))
QUESTIONS_PER_ARTICLE = 2
QUESTION_SELECTION = "earliest-latest-both-halves-v2"


def normalized(text):
    return ' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC', text).casefold()))


def load_training(path):
    if io.sha(path) != runtime.TRAIN_SHA:
        raise ValueError('original QASPER v0.3 training bytes differ')
    data = io.read(path)
    if not isinstance(data, dict) or not data:
        raise ValueError('nonempty original training pool required')
    return data


def render_article(article):
    paragraphs = [dict(section=section['section_name'], text=text)
                  for section in article['full_text'] for text in section['paragraphs']]
    rendered = dict(title=article['title'], abstract=article['abstract'], paragraphs=paragraphs)
    return paper.full_text(rendered), paragraphs


def prior_development(paths):
    """Conservative ID inventory from current historical metadata, never predictions."""
    ids, files = set(EXCLUDED), {}
    for path in sorted(set(map(Path, paths))):
        text = path.read_text(encoding='utf-8')
        files[str(path)] = io.sha(path)
        if path.name == 'inputs.json':
            data = json.loads(text)
            if isinstance(data, dict) and 'candidates' in data:
                # Candidate pools are not evidence that those articles ran.
                text = json.dumps({k:v for k,v in data.items() if k != 'candidates'})
        # Historical source records and guides identify articles by arXiv ID.
        ids.update(re.findall(r'(?<!\d)\d{4}\.\d{4,5}(?!\d)', text))
    return ids, files


def history_paths():
    paths = list(Path('docs').glob('*.md')) + [Path('data/paper-memory-v1/papers.json')]
    for name in ('selection.json', 'paper.json', 'inputs.json', 'development.json'):
        paths.extend(Path('artifacts').rglob(name))
    return [p for p in paths if p.is_file()]


def overlap(article_id, article, paragraphs, benchmark, excluded):
    reasons = []
    title = normalized(article['title'])
    if article_id in excluded:
        reasons.append('prior_development_id')
    anchors = [normalized(p['text'])[:200] for p in paragraphs if len(normalized(p['text'])) >= 200]
    for row in benchmark:
        if article_id in (row.get('qasper_id'), row.get('paper_id'), row.get('arxiv_id')):
            reasons.append('benchmark_id')
        body = row.get('normalized_context') or normalized(row['context'])
        if len(title) >= 20 and title in body:
            reasons.append('benchmark_normalized_title')
        if any(anchor in body for anchor in anchors):
            reasons.append('benchmark_body_anchor')
    return sorted(set(reasons))


def eligible_questions(article, source, paragraphs, count, chunks):
    """Conservative literal evidence; never convert required multi-spans to aliases."""
    candidates, rejected = [], {}
    # Renderer offsets are calculated structurally, not by searching title/abstract.
    cursor = len('Title: '+article['title']+'\n\nAbstract: '+article['abstract'])
    offsets = []
    for i, p in enumerate(paragraphs):
        prefix = f"\n\n[Paragraph {i}; {p['section']}]\n"
        cursor += len(prefix)
        offsets.append(cursor)
        cursor += len(p['text'])
    seen_q, seen_answers, seen_ids = set(), set(), set()
    for question in sorted(article['qas'], key=lambda x:x['question_id']):
        identity, text = question['question_id'], question['question']
        reason = None
        annotations = [a['answer'] for a in question.get('answers', [])]
        aliases, evidence_indices = [], set()
        if not annotations or not text.strip() or identity in seen_ids:
            reason = 'missing_or_duplicate_question'
        seen_ids.add(identity)
        for answer in annotations:
            spans = answer.get('extractive_spans', [])
            if (answer.get('unanswerable') or answer.get('yes_no') is not None
                    or answer.get('free_form_answer', '').strip() or len(spans) != 1):
                reason = 'conflicting_or_non_single_span_type'
                break
            span = spans[0]
            if not span.strip() or len(span) > 100 or len(span.split()) > 15 or not q.normalize_answer(span):
                reason = 'answer_length_or_empty'
                break
            evidence = answer.get('evidence', [])
            matches = [i for i, p in enumerate(paragraphs)
                       if p['text'] in evidence and span in p['text']]
            if len(matches) != 1:
                reason = 'ambiguous_or_unavailable_body_evidence'
                break
            evidence_indices.add(matches[0])
            aliases.append(span)
        if len(evidence_indices) != 1:
            reason = reason or 'conflicting_evidence'
        # Nested literal variants can be aliases. Disjoint spans in one paragraph
        # cannot be established as equivalent without semantic annotation.
        if any(a.casefold() not in b.casefold() and b.casefold() not in a.casefold()
               for a in aliases for b in aliases):
            reason = 'conflicting_answer_annotations'
        if reason is None:
            index = next(iter(evidence_indices))
            evidence = paragraphs[index]['text']
            if re.search(r'\b(table|figure|fig\.|tab\.)', text, re.I):
                reason = 'table_or_figure_dependent'
        answer_set = tuple(sorted({q.normalize_answer(a) for a in aliases}))
        nq = normalized(text)
        if nq in seen_q or answer_set in seen_answers:
            reason = reason or 'duplicate_question_or_answer_set'
        if reason:
            rejected[identity] = reason
            continue
        seen_q.add(nq); seen_answers.add(answer_set)
        start, end = offsets[index], offsets[index]+len(evidence)
        answer_start = start+evidence.index(aliases[0])
        token_position = count(source[:answer_start])
        boundaries, n = [], 0
        for chunk in chunks:
            boundaries.append((n, n+len(chunk)))
            n += len(chunk)
        candidates.append(dict(id=identity, input=text, answers=list(dict.fromkeys(aliases)),
            normalized_question=nq, answer_set=list(answer_set), evidence=dict(
                paragraph_index=index, start=start, end=end, answer_start=answer_start,
                token_position=token_position, chunk_indices=[i for i,(a,b) in enumerate(boundaries)
                                                             if a < end and b > start])))
    return candidates, rejected


def choose_questions(candidates, source_tokens):
    ordered = sorted(candidates, key=lambda c:(c['evidence']['token_position'], c['id']))
    if len(ordered) < QUESTIONS_PER_ARTICLE:
        return None
    first = ordered[0]
    last = min(ordered[1:], key=lambda c:(-c['evidence']['token_position'], c['id']))
    if not first['evidence']['token_position'] < source_tokens/2 <= last['evidence']['token_position']:
        return None
    return [first, last]


def select(training, benchmark, count, excluded=EXCLUDED):
    benchmark = [dict(row, normalized_context=normalized(row['context'])) for row in benchmark]
    pool, exclusions = {}, {}
    for identity in sorted(training):
        article = training[identity]
        source, paragraphs = render_article(article)
        reasons = overlap(identity, article, paragraphs, benchmark, excluded)
        size = count(source)
        stratum = next((f'{lo}-{hi}' for lo,hi,_ in STRATA if lo <= size <= hi), None)
        if stratum is None:
            reasons.append('outside_length_strata')
        if reasons:
            exclusions[identity] = reasons
            continue
        chunks = paper.chunk_text(source, q.CHUNK, count)
        eligible, rejected = eligible_questions(article, source, paragraphs, count, chunks)
        questions = choose_questions(eligible, size)
        if questions is None:
            exclusions[identity] = ['insufficient_distinct_questions_in_both_halves']
            continue
        pool[identity] = dict(article_id=identity, title=article['title'], context=source,
            source_sha256=q.text_sha(source), source_tokens=size, chunks=chunks, stratum=stratum,
            questions=questions, eligible_questions=eligible, rejected_questions=rejected)
    rng = random.Random(0)
    selected, used_q, used_a, shortage = [], set(), set(), {}
    for lo, hi, required in STRATA:
        name = f'{lo}-{hi}'
        ids = sorted(k for k,v in pool.items() if v['stratum'] == name)
        rng.shuffle(ids)
        accepted = 0
        for identity in ids:
            item = pool[identity]
            nq = {x['normalized_question'] for x in item['questions']}
            na = {tuple(x['answer_set']) for x in item['questions']}
            if nq & used_q or na & used_a:
                continue
            selected.append(identity); used_q.update(nq); used_a.update(na)
            accepted += 1
            if accepted == required:
                break
        if accepted != required:
            shortage[name] = dict(required=required, available=accepted)
    return dict(renderer=RENDERER, eligibility_policy='original-single-span-body-v2',
                questions_per_article=QUESTIONS_PER_ARTICLE, question_selection=QUESTION_SELECTION, selection_seed=0, eligible_pool=pool, exclusions=exclusions,
                selected_ids=selected, shortage=shortage, overlap_checks=dict(
                    ids=True, normalized_titles=True, minimum_title_normalized_characters=20,
                    body_anchor_normalized_characters=200,
                    excluded_ids=sorted(excluded), uncertainty='Original benchmark paper IDs unavailable in released metadata; title/anchor checks cannot prove absence of overlap.'))
