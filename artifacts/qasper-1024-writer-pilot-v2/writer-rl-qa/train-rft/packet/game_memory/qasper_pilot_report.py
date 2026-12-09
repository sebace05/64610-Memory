"""Audited physical coverage, paired stratified reporting and complete chain diagnostics."""
from collections import Counter
import json
from pathlib import Path
import random

from . import evaluation_io as io
from . import longbench_qasper as q
from . import qasper_budget_pilot as pilot
from . import qasper_pilot_cost as cost


def coverage(data, units, *, real=True, count=None, tok=None):
    pilot.validate(data)
    units = Path(units)
    expected = {j['unit_id'] for j in data['jobs']}
    actual = {p.name for p in units.iterdir() if p.is_dir()} if units.exists() else set()
    if actual-expected:
        raise io.AuditError('extra/unplanned physical units: '+str(sorted(actual-expected)))
    states, consumed, summaries, writes = {}, {}, [], []
    missing, partial, blocked, completed = [], [], [], []
    for job in data['jobs']:
        identity = job['unit_id']
        path = units/identity
        key = q.chain_key(job)
        previous = states.get(key, q.initial_state(data, job))
        if not path.exists():
            missing.append(identity)
            continue
        if not (path/'completion.json').exists():
            partial.append(identity)
            continue
        if ((job['kind'] == 'writer' and job['chunk_index'] != consumed.get(key, 0))
                or job['kind'] == 'reader' and job['condition'] in ('prose','json')
                and consumed.get(key, 0) != len(data['contexts'][job['context_key']]['chunks'])):
            blocked.append(identity)
            continue
        summary = q.audit_unit(path, job, data, previous, real=real, count=count, tok=tok, limits=pilot.LIMITS)
        if real:
            pilot.check_model(summary)
        summaries.append(summary); completed.append(identity)
        if job['kind'] == 'writer':
            states[key] = summary['state']; consumed[key] = job['chunk_index']+1
            writes.append(dict(job=job, **io._jsonl(path/'writes.jsonl')[0], stored_tokens=summary['stored_tokens']))
    raw = []
    malformed = []
    for path in sorted(units.glob('*/events.jsonl')) if units.exists() else []:
        for line_index, line in enumerate(path.read_text().splitlines()):
            try:
                raw.append({**json.loads(line), 'unit_id':path.parent.name})
            except (json.JSONDecodeError, TypeError):
                malformed.append(dict(path=str(path), line=line_index+1))
    requests = [r for r in raw if r['event'] == 'model_request']
    responses = [r for r in raw if r['event'] == 'model_response']
    responded = {(r['unit_id'],r['request_id']) for r in responses}
    unknown = [dict(unit_id=r['unit_id'], request_id=r['request_id']) for r in requests
               if (r['unit_id'],r['request_id']) not in responded]
    by_arm = {}
    for job in data['jobs']:
        arm = f"{job.get('budget','shared')}/{job.get('format',job.get('condition'))}/{job['kind']}"
        row = by_arm.setdefault(arm, dict(planned=0,completed=0,missing=0,partial=0,blocked=0))
        row['planned'] += 1
        label = ('completed' if job['unit_id'] in completed else 'partial' if job['unit_id'] in partial
                 else 'blocked' if job['unit_id'] in blocked else 'missing')
        row[label] += 1
    status = dict(planned=len(expected), completed=len(completed), missing=missing, partial=partial,
        blocked=blocked, unknown_requests=unknown, malformed_raw_records=malformed,
        by_arm=by_arm, complete=not (missing or partial or blocked or unknown or malformed))
    return status, summaries, writes, requests, responses


def paired_bootstrap(contrasts, strata, *, resamples=10000, seed=0):
    """Each row is an article's whole paired vector, resampled within length stratum."""
    rng = random.Random(seed)
    groups = {}
    for identity, stratum in strata.items():
        groups.setdefault(stratum, []).append(identity)
    names = sorted(contrasts)
    if not names or any(set(values) != set(strata) for values in contrasts.values()):
        raise ValueError('complete paired article vectors required')
    samples = {name:[] for name in names}
    for _ in range(resamples):
        selected = [identity for ids in groups.values() for identity in rng.choices(sorted(ids), k=len(ids))]
        for name in names:
            samples[name].append(sum(contrasts[name][identity] for identity in selected)/len(selected))
    def percentile(values, p):
        values.sort()
        x = (len(values)-1)*p
        low = int(x); high = min(low+1, len(values)-1)
        return values[low]+(values[high]-values[low])*(x-low)
    return {name:dict(lower=percentile(values,.025),upper=percentile(values,.975),
        resamples=resamples,seed=seed,method='whole articles within length strata; all questions/arms together; linear percentile',
        interpretation='descriptive uncertainty with only 8 training articles') for name,values in samples.items()}


def usage(responses):
    return dict(calls=len(responses),input_tokens=sum(r['input_tokens'] for r in responses),
        output_tokens=sum(r['output_tokens'] for r in responses),
        generation_seconds=sum(r['elapsed_seconds'] for r in responses),
        output_cap_hits=sum(r['metadata'].get('finish_reason')=='length' for r in responses),
        peak_cuda_allocated_bytes=max((r['metadata'].get('peak_cuda_allocated_bytes') or 0 for r in responses),default=0))


def reference_costs(ledger, reference_responses):
    """Separate measured reference generation cost; shared overhead stays unallocated."""
    from decimal import Decimal
    root = Path(ledger).parent
    current = cost.state(ledger)
    rates_by_unit = {}
    for identity, reservation in current['reservations'].items():
        if reservation['technical']:
            continue
        for path in (root/identity).glob('collection-*/download/worker-outcome.json'):
            outcome = io.read(path)
            for unit in outcome.get('completed_units', []):
                rates_by_unit[unit] = reservation['rates']
    dollars = Decimal(0)
    unpriced = set()
    for response in reference_responses:
        rates = rates_by_unit.get(response['unit_id'])
        if rates is None:
            unpriced.add(response['unit_id'])
            continue
        per_second = (Decimal(str(rates['a10_per_second']))+4*Decimal(str(rates['cpu_core_per_second']))
                      +32*Decimal(str(rates['gib_per_second'])))
        dollars += Decimal(str(response['elapsed_seconds']))*per_second
    return dict(generation_microdollars=cost.micros(dollars), unpriced_units=sorted(unpriced),
                complete=not unpriced, scope='measured generation only; startup/save/storage/cleanup are shared parent overhead')


def report(data, selection, units, output, ledger, *, real=True):
    status, summaries, writes, requests, responses = coverage(data, units, real=real)
    gold = {question['id']:question for identity in selection['selected_ids']
            for question in selection['eligible_pool'][identity]['questions']}
    if set(gold) != {question['id'] for question in data['questions']}:
        raise io.AuditError('frozen alias/question coverage differs')
    predictions = {}
    for summary in summaries:
        job = summary['job']
        if job['kind'] == 'reader':
            predictions[job['question_index'],job.get('budget'),job['condition']] = summary['answer']
    rows = []
    question_count = len(data['questions'])
    metrics, differences, contrasts = {}, {}, {}
    strata = {g['article_id']:g['stratum'] for g in data['contexts'].values()}
    for budget in pilot.CONFIG.budgets:
        for condition in q.CONDITIONS:
            arm = f'{budget}/{condition}'
            subset = []
            for index, question in enumerate(data['questions']):
                physical_key = (index, None if condition in ('full_article','no_context') else budget, condition)
                if physical_key not in predictions:
                    continue
                frozen = gold[question['id']]
                group = data['contexts'][question['context_key']]
                scores = q.grade(predictions[physical_key], frozen['answers'])
                row = dict(id=question['id'],article_id=group['article_id'],budget=budget,condition=condition,
                    physical_key=list(physical_key),prediction=predictions[physical_key],answers=frozen['answers'],**scores)
                rows.append(row); subset.append(row)
            # No shortened denominators: partial scores remain rows, no aggregate.
            metrics[arm] = dict(planned_questions=question_count,completed_questions=len(subset),
                f1=100*sum(r['f1'] for r in subset)/question_count if len(subset)==question_count else None,
                exact_match=100*sum(r['exact_match'] for r in subset)/question_count if len(subset)==question_count else None)
    if status['complete']:
        def article_vector(budget, condition, metric):
            return {identity:100*sum(r[metric] for r in rows if r['article_id']==identity
                and r['budget']==budget and r['condition']==condition)/pilot.CONFIG.questions_per_article for identity in strata}
        for budget in pilot.CONFIG.budgets:
            for metric in ('f1','exact_match'):
                name = f'{budget}/json-minus-prose/{metric}'
                a,b = article_vector(budget,'json',metric),article_vector(budget,'prose',metric)
                contrasts[name] = {identity:a[identity]-b[identity] for identity in strata}
            for condition in ('prose','json','recent_text'):
                for metric in ('f1','exact_match'):
                    name = f'{budget}/{condition}-minus-fresh-2048/{metric}'
                    a,b = article_vector(budget,condition,metric),article_vector(2048,condition,metric)
                    contrasts[name] = {identity:a[identity]-b[identity] for identity in strata}
        metric_vectors = {f'{budget}/{condition}/{metric}':article_vector(budget,condition,metric)
                          for budget in pilot.CONFIG.budgets for condition in q.CONDITIONS
                          for metric in ('f1','exact_match')}
        intervals = paired_bootstrap({**metric_vectors, **contrasts},strata)
        for budget in pilot.CONFIG.budgets:
            for condition in q.CONDITIONS:
                metrics[f'{budget}/{condition}']['intervals'] = {metric:intervals[f'{budget}/{condition}/{metric}']
                    for metric in ('f1','exact_match')}
        differences = {name:dict(change_pp=sum(values.values())/8,interval=intervals[name])
                       for name,values in contrasts.items()}
    diagnostics, chains, fact_review = {}, [], []
    for budget in pilot.CONFIG.budgets:
        for fmt in ('prose','json'):
            subset = [w for w in writes if w['job']['budget']==budget and w['job']['format']==fmt]
            events = [event for w in subset for event in w['update_events']]
            diagnostics[f'{budget}/{fmt}'] = dict(updates=len(subset),
                rejections=dict(Counter(e.split(':',1)[1] for e in events if '_rejected:' in e)),
                repairs=sum(e.startswith('memory_rejected:') for e in events),
                accepted_repairs=events.count('memory_repair_accepted'),
                fallbacks=events.count('memory_fallback:previous_valid_memory'),
                utilization=[w['stored_tokens']/budget for w in subset])
            for key,group in data['contexts'].items():
                chain = [w for w in subset if w['job']['context_key']==key]
                accepted = [w['job']['chunk_index'] for w in chain if any(e.endswith('_accepted') for e in w['update_events'])]
                last = max(accepted,default=-1)
                chains.append(dict(article_id=group['article_id'],budget=budget,format=fmt,
                    planned_updates=len(group['chunks']),completed_updates=len(chain),
                    trailing_stale_updates=len(chain)-1-last,complete_chain=chain))
                for i in group['row_indices']:
                    question = data['questions'][i]
                    aliases = gold[question['id']]['answers']
                    evidence = gold[question['id']]['evidence']
                    normalized_aliases = [q.normalize_answer(a) for a in aliases]
                    present = [any(a in q.normalize_answer(w['state']) for a in normalized_aliases) for w in chain]
                    available = [hit for w,hit in zip(chain,present,strict=True)
                                 if w['job']['chunk_index'] >= min(evidence['chunk_indices'])]
                    fact_review.append(dict(id=question['id'],article_id=group['article_id'],budget=budget,format=fmt,
                        literal_presence_chain=present,evidence=evidence,
                        omitted_fact_candidate=bool(available) and not any(available),
                        later_loss_candidate=bool(available) and any(available) and not available[-1],
                        stale_fallback_candidate=len(chain)-1-last > 0,
                        reader_error_candidate=bool(present) and present[-1] and
                            q.grade(predictions.get((i,budget,fmt),''),aliases)['f1'] < 1,
                        wording_or_label_review='pending manual review against original question, aliases and complete chain',
                        caveat='literal matches are diagnostic hints, not semantic coverage judgments; scores remain unchanged'))
    ledger_state = cost.state(ledger)
    from .qasper_pilot_execution import worker_receipts
    receipt_rows = worker_receipts(Path(ledger).parent)
    known_worker_seconds = sum(row['worker_seconds'] for row in receipt_rows.values())
    measured_unit_seconds = sum(t['end_to_end_seconds'] for row in receipt_rows.values() for t in row.get('unit_timings', []))
    setup_usage = None
    technical_file = Path(ledger).parent/'technical-data.json'
    gates_file = Path(ledger).parent/'technical-gates.json'
    if technical_file.exists() and gates_file.exists():
        technical = io.read(technical_file)
        _, _, technical_responses = pilot.audit(technical,io.read(gates_file)['units'],real=real)
        setup_usage = usage(technical_responses)
    if ledger_state['parent']['parent_identity'] != data['manifest_sha256']:
        raise io.AuditError('report cost ledger belongs to a different parent')
    job_by_id = {job['unit_id']:job for job in data['jobs']}
    reference_responses = [r for r in responses if job_by_id[r['unit_id']].get('condition') in ('full_article','no_context')]
    reference_units = [s for s in summaries if s['job'].get('condition') in ('full_article','no_context')]
    result = dict(version=pilot.VERSION,is_fake=not real,parent_manifest_sha256=data['manifest_sha256'],
        coverage=status,metrics=metrics,paired_differences=differences,diagnostics=diagnostics,
        physical_usage=usage(responses),physical_requests=len(requests),
        shared_reference_usage=usage(reference_responses),setup_usage=setup_usage,
        known_worker_end_to_end_seconds=known_worker_seconds,
        measured_completed_unit_seconds_including_commit=measured_unit_seconds,
        missing_worker_receipts=sorted(set(ledger_state['reservations'])-set(receipt_rows)),
        shared_reference_end_to_end_seconds=sum(s.get('end_to_end_seconds',0) for s in reference_units),
        shared_reference_cost=reference_costs(ledger,reference_responses),
        shared_reference_dollars_note='Physical reference generation/tokens/time are separate. Shared worker startup/storage costs are aggregated in the parent ledger; no fabricated per-condition dollar allocation.',
        audited_unit_end_to_end_seconds=sum(s.get('end_to_end_seconds',0) for s in summaries),
        aggregate_dollars=ledger_state['committed_microdollars']/1_000_000,
        aggregate_dollars_accounting='conservative full reservations or higher observed wall/bill; not a provider billing reconciliation',
        aggregate_cost_includes_pending_reservations=bool(ledger_state['pending']),
        setup_cost_microdollars=ledger_state['technical_microdollars'],
        aggregate_gpu_wall_seconds=sum(r['seconds'] for r in ledger_state['reservations'].values()),
        chains=chains,fact_review=fact_review,rows=rows,
        suffix_equals_full=[dict(article_id=g['article_id'],budget=b) for g in data['contexts'].values()
                            for b in pilot.CONFIG.budgets if g['tails'][str(b)]['text']==g['context']],
        limitations=['Targeted development sample; descriptive uncertainty from 8 articles.',
                    selection['overlap_checks']['uncertainty'],
                    'Includes compliance, repair and fallback effects; no optimum or format superiority established.',
                    'No automatic score adjustments or full-benchmark launch.'])
    output = Path(output); output.mkdir(parents=True,exist_ok=False)
    io.save(output/'report.json',result)
    io.save(output/'cost-ledger.json',ledger_state)
    return result
