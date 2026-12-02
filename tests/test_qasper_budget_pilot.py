"""Offline fixtures only: sampling, paired execution, immutable identities and cost failures."""
from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

import pytest

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport
from game_memory import qasper_budget_pilot as p
from game_memory import qasper_pilot_sample as sample
from game_memory import qasper_pilot_cost as cost
from game_memory import qasper_pilot_report as reports
from game_memory.components import Generation


class Tokenizer:
    """Character counts exercise wiring only; never claimed to be Qwen tokens."""
    def encode(self,text,**kwargs): return list(text)
    def apply_chat_template(self,messages,**kwargs): return '\n'.join(m['content'] for m in messages)


def article(identity, size=3000):
    paragraphs, questions = [], []
    for i, position in enumerate(('early','middle','late')):
        answer = f'fact-{identity}-{i}'
        evidence = f'The {position} instrument measures {answer} precisely. '
        text = evidence+'z '*((size//3-len(evidence))//2)
        paragraphs.append(dict(section_name=position, paragraphs=[text]))
        questions.append(dict(question_id=f'{identity}-q{i}', question=f'What does {position} {identity} measure?',
            answers=[dict(answer=dict(unanswerable=False,yes_no=None,free_form_answer='',
                                     extractive_spans=[answer],evidence=[text]))]))
    return dict(title='Article '+identity,abstract='An experiment.',full_text=paragraphs,qas=questions)


def selection_fixture():
    training = {f'9000.{i:05}':article(str(i),size) for i,size in enumerate((2900,3100,4900,5900,6900,8900,9900,10900))}
    result = sample.select(training,[],len)
    assert not result['shortage']
    return training,result


def data_fixture():
    _, selection = selection_fixture()
    data = p.build_data(selection,len,'Article: {context}\nQuestion: {input}',namespace=p.VERSION+'/software-fixture')
    data['manifest_sha256'] = 'offline-software-fixture'
    return data,selection


class Model:
    metadata = dict(is_fake=True)
    def __init__(self,fail_at=None,reject=False): self.calls=[]; self.fail_at=fail_at; self.reject=reject
    def count_tokens(self,text): return len(text)
    def generate(self,messages,*,purpose):
        self.calls.append((messages,purpose))
        if len(self.calls)==self.fail_at: raise RuntimeError('original fixture failure')
        if purpose=='reader': text='unknown'
        elif self.reject: text='x'*9000
        else:
            payload=messages[1].content
            chunk=payload.split('\n\nNew article chunk:\n',1)[1].removesuffix('\n\nReturn the complete replacement notebook.')
            fmt='json' if 'JSON object' in messages[0].content else 'prose'
            text=json.dumps({'note':chunk[:200]}) if fmt=='json' else chunk[:200]
        return Generation(text,20,len(text),.01,dict(finish_reason='eos'))


def test_fixed_config_full_defaults_and_dedicated_verified_loader(tmp_path):
    with pytest.raises(FrozenInstanceError): p.CONFIG.context_tokens=7
    assert (q.BUDGET,q.WRITER_CAP,q.CONTEXT)==(2048,5120,32768)
    assert p.settings()['budgets']==[2048,4096,8192]
    path=tmp_path/'curated.json'; path.write_text('{}')
    with pytest.raises(ValueError,match='training bytes'): sample.load_training(path)
    with pytest.raises(ValueError,match='released Qasper bytes'): q.load_release(path)
    data,_=data_fixture(); data['settings']['writer_output_tokens']=5120
    with pytest.raises(io.AuditError,match='settings'): p.validate(data)


def test_selection_is_deterministic_source_lossless_evidence_both_halves_and_overlap():
    training,selection=selection_fixture()
    assert sample.select(dict(reversed(list(training.items()))),[],len)==selection
    assert len(selection['selected_ids'])==8
    for identity in selection['selected_ids']:
        item=selection['eligible_pool'][identity]
        assert ''.join(item['chunks'])==item['context']
        assert all(len(c)<=2048 for c in item['chunks'])
        first,last=item['questions']
        assert first['evidence']['token_position'] < item['source_tokens']/2 <= last['evidence']['token_position']
        assert len({tuple(c['answer_set']) for c in item['questions']})==2
        for c in item['questions']:
            ev=c['evidence']; paragraph=item['context'][ev['start']:ev['end']]
            assert c['answers'][0] in paragraph
    identity=next(iter(training)); original=training[identity]
    _, paragraphs=sample.render_article(original)
    assert 'benchmark_normalized_title' in sample.overlap(identity,original,paragraphs,[dict(context='Title '+original['title']+' '+paragraphs[0]['text'])],set()) if len(sample.normalized(original['title']))>=20 else True
    overlap=sample.overlap(identity,original,paragraphs,[dict(context=paragraphs[0]['text'])],set())
    assert 'benchmark_body_anchor' in overlap
    shortage=sample.select(training,[],len,set(training))
    assert shortage['shortage']
    with pytest.raises(ValueError,match='shortage'): p.build_data(shortage,len,'{context} {input}')


@pytest.mark.parametrize('failure',['multispan','conflicting','table','duplicate','no_evidence','long','yes_no'])
def test_question_eligibility_rejects_unmatched_facts(failure):
    a=article('one')
    answer=a['qas'][0]['answers'][0]['answer']
    if failure=='multispan': answer['extractive_spans'].append('precisely')
    elif failure=='conflicting':
        a['qas'][0]['answers'].append(dict(answer=dict(answer,extractive_spans=['instrument'])))
    elif failure=='table': a['qas'][0]['question']='What does Table 2 show?'
    elif failure=='duplicate': a['qas'][0]['question']=a['qas'][1]['question']
    elif failure=='no_evidence': answer['evidence']=[]
    elif failure=='long': answer['extractive_spans']=['x'*101]
    elif failure=='yes_no': answer['yes_no']=True
    source,paragraphs=sample.render_article(a)
    eligible,rejected=sample.eligible_questions(a,source,paragraphs,len,q.paper.chunk_text(source,2048,len))
    assert len(eligible)==2 and len(rejected)==1


def test_metadata_order_rotates_and_references_are_physically_shared():
    data,_=data_fixture()
    groups=list(data['contexts'].values())
    for index,group in enumerate(groups):
        jobs=[j for j in data['jobs'] if j['article_id']==group['article_id']]
        writers=[j for j in jobs if j['kind']=='writer']
        budgets=list(dict.fromkeys(j['budget'] for j in writers))
        order=[8192,4096,2048]; rotate=index%3
        assert budgets==order[rotate:]+order[:rotate]
        assert writers[0]['format']==('prose' if index%2==0 else 'json')
        assert all(j['parent_sweep']==data['namespace'] for j in jobs)
    writer_count=sum(len(g['chunks']) for g in groups)*6
    assert sum(j['kind']=='writer' for j in data['jobs'])==writer_count
    assert sum(j['kind']=='reader' for j in data['jobs'])==176
    assert sum(j.get('condition') in ('full_article','no_context') for j in data['jobs'])==32
    assert len({j['unit_id'] for j in data['jobs']})==len(data['jobs'])
    data['jobs'][0]['budget']=2048
    with pytest.raises(io.AuditError,match='scheduling'): p.validate(data)


def test_all_budgets_use_current_prompts_reset_reuse_and_never_leak_gold(tmp_path):
    data,selection=data_fixture(); model=Model(); units=tmp_path/'units'
    status=p.run_shard(data,tmp_path/'one',units_root=units,loader=lambda _:model)
    assert status['complete']
    assert len(model.calls)==len(data['jobs'])
    summaries,writes,responses=p.audit(data,units,real=False)
    assert len(responses)==len(data['jobs'])
    for summary in summaries:
        job=summary['job']
        req,_,_=q._events(units/job['unit_id'])
        if job['kind']=='writer':
            contents=json.dumps(req[0]['messages'])
            assert 'What does' not in contents
            assert 'evidence' not in req[0]['messages'][1]['content'].split('Previous notebook:')[0]
            assert f"Notebook allowance: {job['budget']} Qwen tokens" in contents
            if job['chunk_index']==0:
                assert 'Previous notebook:\n'+('' if job['format']=='prose' else '{}')+'\n\nNew article chunk:' in req[0]['messages'][1]['content']
        elif job['condition']=='recent_text':
            group=data['contexts'][job['context_key']]
            assert group['tails'][str(job['budget'])]['text'] in req[0]['messages'][0]['content']
    reused=Model()
    status=p.run_shard(data,tmp_path/'two',units_root=units,loader=lambda _:reused)
    assert not reused.calls and status['reused_units']==len(data['jobs'])
    # Moving a completed notebook into another budget is detected even if files
    # retain internally valid hashes. The job/predecessor identity is audited.
    job=next(j for j in data['jobs'] if j['kind']=='writer' and j['budget']==4096)
    wrong=next(j for j in data['jobs'] if j['kind']=='writer' and j['budget']==8192)
    with pytest.raises(io.AuditError,match='identity'):
        q.audit_unit(units/wrong['unit_id'],job,data,'',real=False,limits=p.LIMITS)


def test_one_repair_exact_fallback_and_unknown_requests_never_replay(tmp_path):
    data,_=data_fixture(); model=Model(reject=True)
    # End after the first complete atomic update, which can include one repair.
    ticks=iter([0,0,1,2,3,4])
    status=p.run_shard(data,tmp_path/'reject',units_root=tmp_path/'rejected',loader=lambda _:model,
                       deadline=1,clock=lambda:next(ticks))
    assert len(model.calls)==2 and not status['complete']
    first=tmp_path/'rejected'/data['jobs'][0]['unit_id']
    write=io._jsonl(first/'writes.jsonl')[0]
    assert write['state']==write['previous_state'] and write['update_events'][-1]=='memory_fallback:previous_valid_memory'
    failing=Model(fail_at=2)
    with pytest.raises(RuntimeError,match='original fixture failure'):
        p.run_shard(data,tmp_path/'fail',units_root=tmp_path/'failed',loader=lambda _:failing)
    requests=(tmp_path/'failed'/data['jobs'][1]['unit_id']/'events.jsonl').read_text()
    assert 'model_request' in requests and 'model_error' in requests
    resumed=Model()
    with pytest.raises(io.AuditError):
        p.run_shard(data,tmp_path/'resume',units_root=tmp_path/'failed',loader=lambda _:resumed)
    assert not resumed.calls
    status,*_=reports.coverage(data,tmp_path/'failed',real=False)
    assert len(status['unknown_requests'])==1 and len(status['partial'])==1


def rates():
    return dict(checked_utc=datetime.now(timezone.utc).isoformat(),source='fixture://not-real-pricing',
        verification='synthetic offline rate fixture, not execution approval',a10_per_second='.0003',
        cpu_core_per_second='.00001',gib_per_second='.000001')


def extras(): return dict(build_cpu='0.01',storage='0.01',egress='0.01',other_preparation='0.01',cleanup='0.01')


def ledger(tmp_path,parent='fixture'):
    root=tmp_path/'cost'
    cost.initialize(root,parent,dict(instruction='Offline fixture only: no compute authority',ceiling_dollars=15,plan_dollars=13))
    return root


def proof(root,seconds=1):
    start=datetime.fromisoformat(io.read(root/'events/00000.json')['observed_utc'])
    return dict(state='stopped',tasks=0,app_id='synthetic',evidence='offline stopped-state fixture',
                observed_utc=(start+timedelta(seconds=seconds)).isoformat())


def test_one_parent_cost_boundary_reserves_across_all_conditions_and_phases(tmp_path):
    root=ledger(tmp_path)
    reservation=cost.reserve(root,'fixture','technical',3000,rates(),extras(),technical=True)
    with pytest.raises(RuntimeError,match='unknown'):
        cost.reserve(root,'fixture','8192-prose',1000,rates(),extras(),technical=False)
    with pytest.raises(RuntimeError,match='proof'): cost.settle(root,'technical',dict(state='stopped',tasks=1))
    charge=cost.settle(root,'technical',proof(root))
    assert charge<reservation['reserved_microdollars']
    assert cost.state(root)['technical_seconds']==1
    with pytest.raises(RuntimeError,match='technical'):
        cost.reserve(root,'fixture','technical2',3600,rates(),extras(),technical=True)
    with pytest.raises(RuntimeError,match='same parent'):
        cost.reserve(root,'different','4096-json',1000,rates(),extras(),technical=False)
    with pytest.raises(RuntimeError,match='already used'):
        cost.reserve(root,'fixture','technical',1000,rates(),extras(),technical=False)
    inflated=rates(); inflated['a10_per_second']='.02'
    with pytest.raises(RuntimeError,match='spending boundary'):
        cost.reserve(root,'fixture','main',1000,inflated,extras(),technical=False)
    assert cost.state(root)['committed_microdollars']==charge
    assert cost.state(root)['remaining_hard_microdollars']-cost.state(root)['remaining_work_microdollars']==2_000_000


def test_reservation_overrun_preserves_charge_and_stale_rates_fail_closed(tmp_path):
    root=ledger(tmp_path)
    old=rates(); old['checked_utc']=(datetime.now(timezone.utc)-timedelta(days=2)).isoformat()
    with pytest.raises(ValueError,match='execution time'): cost.reserve(root,'fixture','stale',10,old,extras(),technical=True)
    cost.reserve(root,'fixture','failed-worker',100,rates(),extras(),technical=True)
    with pytest.raises(RuntimeError,match='exceeded reservation'):
        cost.settle(root,'failed-worker',proof(root,seconds=200))
    state=cost.state(root)
    assert state['settlements']['failed-worker']['charged_seconds']==200
    assert not state['pending'] and state['overrun']
    with pytest.raises(RuntimeError,match='boundary'):
        cost.reserve(root,'fixture','after-overrun',1,rates(),extras(),technical=False)


def test_partial_report_never_shortens_denominators_and_complete_references_not_triple_counted(tmp_path):
    data,selection=data_fixture(); root=ledger(tmp_path,data['manifest_sha256'])
    partial=reports.report(data,selection,tmp_path/'absent',tmp_path/'partial-report',root,real=False)
    assert not partial['coverage']['complete']
    assert all(m['f1'] is None for m in partial['metrics'].values())
    p.run_shard(data,tmp_path/'run',units_root=tmp_path/'units',loader=lambda _:Model())
    result=reports.report(data,selection,tmp_path/'units',tmp_path/'report',root,real=False)
    assert result['coverage']['complete']
    assert result['shared_reference_usage']['calls']==32
    assert result['physical_usage']['calls']==len(data['jobs'])
    assert len(result['rows'])==16*15
    assert result['paired_differences']['8192/json-minus-prose/f1']['change_pp']==0
    assert len(result['chains'])==8*6 and len(result['fact_review'])==16*6
    assert all(len(c['complete_chain'])==c['planned_updates'] for c in result['chains'])


def test_stratified_bootstrap_resamples_entire_article_vectors_and_is_reproducible():
    strata={'a':'short','b':'short','c':'long'}
    values={'json-prose':{'a':100.,'b':-100.,'c':40.},'tied':{'a':0.,'b':0.,'c':0.}}
    result=reports.paired_bootstrap(values,strata)
    assert result==reports.paired_bootstrap(values,strata)
    assert result['tied']['lower']==result['tied']['upper']==0
    assert result['json-prose']['lower']==pytest.approx(-160/3)
    assert result['json-prose']['upper']==pytest.approx(240/3)


def test_pilot_cannot_load_weights_or_launch_without_new_authority(tmp_path,monkeypatch):
    data,_=data_fixture()
    with pytest.raises(ValueError,match='separate inference authorization'):
        p.run_shard(data,tmp_path/'forbidden')
    assert not (tmp_path/'forbidden').exists()
    data['pilot_execution']=dict(execution_seconds=2880,reservation_seconds=3600,finish_margin_seconds=2168)
    target=tmp_path/'packet'
    transport.prepare(target,'technical-fixture',data)
    with pytest.raises(ValueError,match='authority|authorization'): transport.launch(target)
    assert not (target/'submission-reservation.json').exists()


def test_prepare_and_verify_round_trip_freezes_real_source_contracts(tmp_path,monkeypatch):
    # Synthetic bytes exercise the real verified loader contract by pinning this
    # test's hash, never by using fixture flags or real=False in preparation.
    training,_=selection_fixture()
    train=tmp_path/'train.json'; train.write_text(json.dumps(training))
    monkeypatch.setattr(sample.runtime,'TRAIN_SHA',io.sha(train))
    cache=tmp_path/'snapshots'/sample.runtime.REVISION; cache.mkdir(parents=True)
    for name in ('tokenizer.json','tokenizer_config.json'): (cache/name).write_text('{}')
    monkeypatch.setattr(p.runtime,'cached_tokenizer',lambda _:Tokenizer())
    package=tmp_path/'prepared'
    manifest=p.prepare(train,Path('data/longbench-qasper-memory-a10-v1/qasper.jsonl'),
        Path('data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json'),package,cache,history=[])
    actual,data=p.verify(package,source=Path.cwd())
    assert actual==manifest and actual['gates']['passed'] is False
    assert actual['workload']['reader_calls']==176
    assert (package/'schemas.json').is_file()
    assert len(io.read(package/'sample.json')['selected_ids'])==8
    assert 'answers' not in json.dumps(data['questions'])
    with pytest.raises(FileExistsError):
        p.prepare(train,Path('data/longbench-qasper-memory-a10-v1/qasper.jsonl'),
            Path('data/longbench-qasper-memory-a10-v1/upstream/dataset2prompt.json'),package,cache,history=[])
    payload=io.read(package/'sample.json')
    identity=payload['selected_ids'][0]
    payload['eligible_pool'][identity]['questions'][0]['answers']=['changed alias']
    (package/'sample.json').write_text(json.dumps(payload))
    with pytest.raises(io.AuditError,match='bytes differ'): p.verify(package)


def test_parent_ledger_initialization_cannot_replenish_one_prepared_pilot(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    package=tmp_path/'prepared'; package.mkdir()
    manifest=dict(manifest_sha256='fixture-parent')
    monkeypatch.setattr(p,'verify',lambda *args,**kwargs:(manifest,dict(namespace=p.VERSION+'/fixture')))
    authority=tmp_path/'authority.json'
    io.save(authority,dict(instruction='Offline fixture only',ceiling_dollars=15,plan_dollars=13))
    execution.initialize(tmp_path/'first',package,authority)
    with pytest.raises(FileExistsError): execution.initialize(tmp_path/'second',package,authority)
    assert not (tmp_path/'second/cost/parent.json').exists()


def test_concurrent_reservations_share_one_exclusive_parent(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    root=ledger(tmp_path)
    def attempt(identity):
        try:
            return cost.reserve(root,'fixture',identity,100,rates(),extras(),technical=False)
        except RuntimeError as error:
            return str(error)
    with ThreadPoolExecutor(max_workers=2) as workers:
        outcomes=list(workers.map(attempt,['8192-json','2048-prose']))
    assert sum(isinstance(row,dict) for row in outcomes)==1
    assert len(cost.state(root)['pending'])==1


def test_interrupted_observer_retains_child_and_reservation_then_reobserves(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    root=ledger(tmp_path)
    packet=tmp_path/'child'; packet.mkdir()
    io.save(packet/'plan.json',dict(pilot_execution=dict(root=str(tmp_path))))
    io.save(packet/'call-reference.json',dict(call_id='original-child'))
    cost.reserve(root,'fixture','child',100,rates(),extras(),technical=False)
    def interrupt(_): raise KeyboardInterrupt('local observer interrupted')
    monkeypatch.setattr(transport,'wait_collect_stop',interrupt)
    with pytest.raises(KeyboardInterrupt): execution.observe(packet)
    assert cost.state(root)['pending']==['child']
    assert io.read(packet/'call-reference.json')['call_id']=='original-child'
    shutdown=packet/'shutdown-fixture'; shutdown.mkdir()
    io.save(shutdown/'verified.json',proof(root))
    def reobserve(path):
        assert io.read(path/'call-reference.json')['call_id']=='original-child'
        return tmp_path/'preserved-receipts'
    monkeypatch.setattr(transport,'wait_collect_stop',reobserve)
    assert execution.observe(packet)==tmp_path/'preserved-receipts'
    assert not cost.state(root)['pending']
    assert (packet/'cost-reconciled.json').exists()


def test_worker_restart_fails_at_durable_entry_before_any_replay(tmp_path,monkeypatch):
    from types import SimpleNamespace
    packet=tmp_path/'packet'; packet.mkdir()
    results_root=tmp_path/'results'; results_root.mkdir()
    plan=dict(run_id='one-exclusive-worker',phase='technical',execution_seconds=2880,
              pilot_execution=dict(finish_margin_seconds=2168))
    io.save(packet/'data.json',dict(version=p.VERSION))
    delegated=[]
    def run_shard(*args,**kwargs):
        delegated.append('single fixture delegation')
        return dict(complete=True,delegated_calls=1)
    monkeypatch.setattr(transport,'verify',lambda _:plan)
    monkeypatch.setattr(transport,'study_for',lambda _:SimpleNamespace(run_shard=run_shard))
    real_path=Path
    monkeypatch.setattr(transport,'Path',lambda x: packet if x=='/opt/qasper' else results_root if x=='/results' else real_path(x))
    results=SimpleNamespace(commit=lambda:None)
    transport.worker(dict(plan_sha256=io.digest(plan)),results)
    with pytest.raises(FileExistsError): transport.worker(dict(plan_sha256=io.digest(plan)),results)
    assert len(delegated)==1
    assert (results_root/'one-exclusive-worker/entry.json').exists()


def test_pilot_load_model_passes_larger_explicit_limits_and_rejects_a10g(tmp_path,monkeypatch):
    from game_memory import transformers_model as tm
    captured=[]
    def runtime_check(_,config,cache):
        captured.append(config)
        return dict(runtime=dict(gpu='NVIDIA A10G')),dict(max_position_embeddings=65536)
    monkeypatch.setattr(q.runtime,'runtime_and_cache',runtime_check)
    monkeypatch.setattr(tm,'TransformersModel',lambda _:pytest.fail('wrong GPU reached weights'))
    with pytest.raises(RuntimeError,match='actual NVIDIA A10'): p.load_model(tmp_path)
    assert captured[0].context_limit==65536
    assert captured[0].memory_max_new_tokens==10240
    assert q.settings()['writer_output_tokens']==5120


def test_measured_projection_stops_instead_of_shrinking_unaffordable_design(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    root=tmp_path; ledger(root)
    workload=dict(writer_updates=200,reader_calls=176,main_calls=376)
    data=dict(namespace=p.VERSION+'/projection-fixture')
    monkeypatch.setattr(execution,'parent',lambda _:(root,{},dict(workload=workload),data))
    gates=dict(finish_margin_seconds=2500)
    estimate=dict(writer_seconds_per_update=1500,reader_seconds_per_call=20,measured_load_seconds=30)
    result=execution.project(root,gates,estimate,rates(),extras())
    assert result['fits'] is False and result['projected_total_microdollars']>cost.WORK
    assert result['remaining_writer_updates']==200 and result['remaining_reader_calls']==176
    assert not cost.state(root/'cost')['pending']
    gates['finish_margin_seconds']=7000
    result=execution.project(root,gates,estimate,rates(),extras())
    assert result['fits'] is False and 'margin' in result['reason']


def test_shared_reference_generation_dollars_are_priced_once_from_physical_worker_receipt(tmp_path):
    root=ledger(tmp_path)
    cost.reserve(root,'fixture','main',100,rates(),extras(),technical=False)
    folder=tmp_path/'main/collection-fixture/download'; folder.mkdir(parents=True)
    outcome=dict(completed_units=['shared-q0','shared-q1'])
    io.save(folder/'worker-outcome.json',outcome)
    rows=[dict(unit_id='shared-q0',elapsed_seconds=1.),dict(unit_id='shared-q1',elapsed_seconds=2.)]
    result=reports.reference_costs(root,rows)
    assert result['complete'] and result['generation_microdollars']==1116
    rows.append(dict(unit_id='missing',elapsed_seconds=1.))
    result=reports.reference_costs(root,rows)
    assert not result['complete'] and result['unpriced_units']==['missing']


def test_checked_model_uses_pilot_output_reservations_before_delegation():
    class Backend(Model):
        _tokenizer=Tokenizer()
        def generate(self,*args,**kwargs): pytest.fail('overflow reached inference')
    checked=q.CheckedModel(Backend(),p.LIMITS)
    from game_memory.components import Message
    with pytest.raises(ValueError,match='actual prompt overflow'):
        checked.generate((Message('user','x'*(65536-10240+1)),),purpose='memory_repair')
    assert checked.calls==0


def test_technical_path_freezes_separate_large_primary_and_repair_fit_requests(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    training,selection=selection_fixture(); data,_=data_fixture()
    training['9000.88888']=article('setup-short',3200)
    training['9000.99999']=article('setup-long',14000)
    manifest=dict(manifest_sha256=data['manifest_sha256'],tokenizer_files={'fixture':'not-real'},
                  workload=p.preflight(data,Tokenizer()))
    monkeypatch.setattr(p,'verify',lambda *args,**kwargs:(manifest,data))
    monkeypatch.setattr(sample,'load_training',lambda _:training)
    io.save(tmp_path/'sample.json',dict(overlap_checks=dict(excluded_ids=[])))
    (tmp_path/'qasper-benchmark.jsonl').write_bytes(Path('data/longbench-qasper-memory-a10-v1/qasper.jsonl').read_bytes())
    technical=execution.setup_data(tmp_path,Tokenizer())
    p.validate(json.loads(json.dumps(technical,sort_keys=True)))
    assert not set(technical['sample_article_ids']) & set(technical['setup_article_ids'])
    fit_jobs=[j for j in technical['jobs'] if j.get('fit_purpose')=='memory_repair']
    assert {j['fit_format'] for j in fit_jobs}=={'prose','json'}
    for job in fit_jobs:
        assert len(job['fit_messages'])==4
        assert len(job['fit_messages'][2]['content'])==10240
        assert q.paper.prompt_tokens(Tokenizer(),tuple(q.Message(**m) for m in job['fit_messages']))+10240<=65536
        assert 'What does' not in json.dumps(job['fit_messages'])
    model=Model()
    status=p.run_shard(technical,tmp_path/'run',units_root=tmp_path/'units',loader=lambda _:model)
    assert status['complete']
    p.audit(technical,tmp_path/'units',real=False)
    assert sum(purpose=='memory_repair' for _,purpose in model.calls)==2
    with pytest.raises(io.AuditError,match='model identity'):
        p.audit(technical,tmp_path/'units',real=True)


def test_launch_failure_retains_original_status_and_refuses_second_controller_attempt(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    def failure(_): raise RuntimeError('original launch failure fixture')
    monkeypatch.setattr(transport,'launch',failure)
    with pytest.raises(RuntimeError,match='original launch failure'): execution.launch(tmp_path)
    first=(tmp_path/'controller-exit.json').read_bytes()
    assert io.read(tmp_path/'controller-exit.json')['exit_status']==1
    with pytest.raises(RuntimeError,match='already attempted'): execution.launch(tmp_path)
    assert (tmp_path/'controller-exit.json').read_bytes()==first


def test_body_fact_does_not_require_an_incidentally_referenced_figure():
    a=article('body-supported')
    text=a['full_text'][0]['paragraphs'][0]+' An illustration appears in Figure 2.'
    a['full_text'][0]['paragraphs'][0]=text
    a['qas'][0]['answers'][0]['answer']['evidence']=[text]
    source,paragraphs=sample.render_article(a)
    eligible,rejected=sample.eligible_questions(a,source,paragraphs,len,[source])
    assert len(eligible)==3 and not rejected
    a['qas'][0]['question']='Which instrument appears in Figure 2?'
    eligible,rejected=sample.eligible_questions(a,source,paragraphs,len,[source])
    assert len(eligible)==2 and rejected[a['qas'][0]['question_id']]=='table_or_figure_dependent'


def test_unselected_calibration_candidates_are_not_previous_development_use(tmp_path):
    path=tmp_path/'inputs.json'
    io.save(path,dict(candidates=[dict(qasper_id='1809.10644')],selected=dict(qasper_id='1910.03814')))
    excluded,files=sample.prior_development([path])
    assert '1809.10644' not in excluded
    assert '1910.03814' in excluded and sample.EXCLUDED <= excluded
    assert files[str(path)]==io.sha(path)


def test_two_original_questions_are_enough_and_old_selection_policy_is_rejected():
    a=article('two-original')
    a['qas']=[a['qas'][0],a['qas'][2]]
    source,paragraphs=sample.render_article(a)
    eligible,rejected=sample.eligible_questions(a,source,paragraphs,len,[source])
    chosen=sample.choose_questions(eligible,len(source))
    assert not rejected and [q['id'] for q in chosen]==['two-original-q0','two-original-q2']
    _,selection=selection_fixture()
    selection['questions_per_article']=3
    with pytest.raises(io.AuditError,match='question selection policy'):
        p.build_data(selection,len,'{context} {input}')
    data,_=data_fixture(); data['version']='qasper-v2-budget-pilot-v1'
    with pytest.raises(io.AuditError,match='version/settings'): p.validate(data)


def test_revised_report_uses_sixteen_question_and_two_per_article_denominators(tmp_path):
    class CorrectModel(Model):
        def generate(self,messages,*,purpose):
            if purpose!='reader':return super().generate(messages,purpose=purpose)
            self.calls.append((messages,purpose))
            question=messages[0].content.split('\nQuestion: ',1)[1]
            words=question.split()
            answer=f"fact-{words[3]}-{0 if words[2]=='early' else 2}"
            return Generation(answer,20,4,.01,dict(finish_reason='eos'))
    data,selection=data_fixture(); root=ledger(tmp_path,data['manifest_sha256'])
    p.run_shard(data,tmp_path/'run',units_root=tmp_path/'units',loader=lambda _:CorrectModel())
    result=reports.report(data,selection,tmp_path/'units',tmp_path/'report',root,real=False)
    assert all(m['planned_questions']==16 and m['completed_questions']==16 for m in result['metrics'].values())
    assert all(m['f1']==100 and m['exact_match']==100 for m in result['metrics'].values())
    assert all(m['intervals']['f1']['lower']==100 for m in result['metrics'].values())


def test_verified_unused_reservation_is_released_without_resetting_parent(tmp_path):
    root=ledger(tmp_path)
    reservation=cost.reserve(root,'fixture','wrong-gpu',1000,rates(),extras(),technical=True)
    shutdown=proof(root,seconds=59)
    # Historical v1 accounting held the entire envelope even after shutdown.
    current=cost.state(root)
    cost.append(root,current,dict(event='settle',identity='wrong-gpu',
        charged_seconds=1000,charged_microdollars=reservation['reserved_microdollars'],
        shutdown_proof=shutdown,accounting='full reserved envelope or larger observed wall/bill; no free credits assumed'))
    original=(root/'events/00001.json').read_bytes()
    charge=cost.reconcile_verified_envelope(root,'wrong-gpu')
    current=cost.state(root)
    assert current['technical_seconds']==59 and current['event_count']==3
    assert current['committed_microdollars']==charge<reservation['reserved_microdollars']
    assert current['parent']['parent_identity']=='fixture'
    assert (root/'events/00001.json').read_bytes()==original
    assert current['remaining_hard_microdollars']-current['remaining_work_microdollars']==2_000_000
    with pytest.raises(RuntimeError,match='uncorrected legacy'):
        cost.reconcile_verified_envelope(root,'wrong-gpu')
    cost.reserve(root,'fixture','new-allocation',3000,rates(),extras(),technical=True)
    assert current['technical_seconds']+3000<3600


def test_controller_recovery_cannot_change_scientific_source(tmp_path):
    import zipfile
    from game_memory import qasper_pilot_execution as execution
    names=['game_memory/qasper_pilot_cost.py','game_memory/memory.py']
    actual={name:io.sha(name) for name in names}
    manifest=dict(manifest_sha256='parent-fixture',source_files={**actual,names[0]:'old-controller-hash'})
    archive=tmp_path/'recovery.zip'
    with zipfile.ZipFile(archive,'x') as handle:
        for name in names:handle.write(name,name)
    rejected=tmp_path/'rejected'; rejected.mkdir()
    io.save(rejected/'cost-reconciled.json',dict(proof=dict(state='stopped',tasks=0)))
    folder=rejected/'collection-fixture/download';folder.mkdir(parents=True)
    io.save(folder/'worker-outcome.json',dict(delegated_calls=0))
    record=dict(parent_manifest_sha256='parent-fixture',settings_sha256=io.digest(p.settings()),
        changed_files={names[0]:actual[names[0]]},source_archive='recovery.zip',source_archive_sha256=io.sha(archive),
        rejection_packet='rejected',cloud='oci')
    io.save(tmp_path/'controller-recovery.json',record)
    execution.verify_controller_source(tmp_path,manifest)
    record['changed_files'][names[1]]=actual[names[1]]
    (tmp_path/'controller-recovery.json').write_text(json.dumps(record))
    with pytest.raises(io.AuditError,match='source scope'):
        execution.verify_controller_source(tmp_path,manifest)


def test_service_stop_time_bounds_cost_without_charging_late_observation(tmp_path):
    root=ledger(tmp_path)
    cost.reserve(root,'fixture','failed-creation',1000,rates(),extras(),technical=True)
    shutdown=proof(root,seconds=800)
    stopped=proof(root,seconds=44)['observed_utc']
    shutdown.update(service_stopped_utc=stopped,service_stop_evidence='App.info(refresh=True).lifecycle.stopped_at')
    charge=cost.settle(root,'failed-creation',shutdown)
    current=cost.state(root)
    assert current['technical_seconds']==44
    assert charge==cost.bounded_cost(rates(),44,extras())
    invalid=dict(shutdown,service_stopped_utc=proof(root,seconds=900)['observed_utc'])
    with pytest.raises(ValueError,match='invalid verified shutdown'):
        cost.observed_bound(current['reservations']['failed-creation'],invalid)


def test_unit_specific_soft_stops_keep_write_and_repair_atomic(tmp_path):
    data,_=data_fixture(); model=Model(reject=True)
    first=data['jobs'][0]['unit_id']; observed=[]
    def deadline(job):
        observed.append(job['unit_id'])
        return 1 if job['unit_id']==first else 0
    ticks=iter([0,0,1,2,3,4])
    status=p.run_shard(data,tmp_path/'run',units_root=tmp_path/'units',loader=lambda _:model,
                       deadline=deadline,clock=lambda:next(ticks))
    assert len(model.calls)==2 and status['completed_units']==[first]
    assert observed==[first,data['jobs'][1]['unit_id']]
    assert not status['complete']


def test_scheduler_source_recovery_allows_only_the_exact_deadline_change():
    from game_memory import qasper_pilot_execution as execution
    original=b'def score(): return 1\n                if clock() >= deadline:\n                    break\n'
    changed=original.replace(b'if clock() >= deadline:',b'if clock() >= (deadline(job) if callable(deadline) else deadline):')
    execution.verify_scheduler_recovery(original,changed)
    with pytest.raises(io.AuditError,match='model/scoring'):
        execution.verify_scheduler_recovery(original,changed.replace(b'return 1',b'return 0'))


def test_explicit_budget_override_preserves_history_and_enforces_revised_limits(tmp_path):
    root=ledger(tmp_path)
    original_parent=(root/'parent.json').read_bytes()
    cost.reserve(root,'fixture','first',100,rates(),extras(),technical=True)
    authority=dict(instruction='User explicitly permits exceeding original budgets',scope='budget_override',
        limits=dict(work_microdollars=250_000_000,hard_microdollars=275_000_000,
                    technical_microdollars=10_000_000,technical_gpu_seconds=7200))
    with pytest.raises(RuntimeError,match='pending'):
        cost.amend_limits(root,authority)
    charge=cost.settle(root,'first',proof(root))
    before={p.name:p.read_bytes() for p in (root/'events').glob('*.json')}
    with pytest.raises(ValueError,match='override'):
        cost.amend_limits(root,{**authority,'scope':'ordinary_execution'})
    current=cost.amend_limits(root,authority)
    assert current['committed_microdollars']==charge and current['technical_seconds']==1
    assert (root/'parent.json').read_bytes()==original_parent
    assert all((root/'events'/name).read_bytes()==value for name,value in before.items())
    cost.reserve(root,'fixture','continued',5000,rates(),extras(),technical=True)
    with pytest.raises(RuntimeError,match='unknown'):
        cost.reserve(root,'fixture','parallel',1,rates(),extras(),technical=False)
    amendment=root/'events/00002.json'
    row=io.read(amendment); row['authority']['limits']['work_microdollars']+=1
    amendment.write_text(json.dumps(row))
    with pytest.raises(io.AuditError,match='authority/chain'):
        cost.state(root)


def test_full_design_projection_uses_explicitly_amended_allowance(tmp_path,monkeypatch):
    from game_memory import qasper_pilot_execution as execution
    root=tmp_path; ledger(root)
    workload=dict(writer_updates=200,reader_calls=176,main_calls=376)
    monkeypatch.setattr(execution,'parent',lambda _:(root,{},dict(workload=workload),dict(namespace='fixture')))
    gates=dict(finish_margin_seconds=2500)
    estimate=dict(writer_seconds_per_update=1500,reader_seconds_per_call=20,measured_load_seconds=30)
    assert not execution.project(root,gates,estimate,rates(),extras())['fits']
    cost.amend_limits(root/'cost',dict(instruction='User explicitly permits exceeding budgets',scope='budget_override',
        limits=dict(work_microdollars=250_000_000,hard_microdollars=275_000_000,
                    technical_microdollars=10_000_000,technical_gpu_seconds=7200)))
    result=execution.project(root,gates,estimate,rates(),extras())
    assert result['fits'] and result['remaining_writer_updates']==200 and result['remaining_reader_calls']==176
    assert result['work_limit_microdollars']==250_000_000


def test_short_reader_prefill_does_not_set_long_writer_decode_projection():
    from game_memory import qasper_pilot_execution as execution
    responses=[dict(purpose='memory',output_tokens=10000,elapsed_seconds=400),
               dict(purpose='memory_repair',output_tokens=10000,elapsed_seconds=500),
               dict(purpose='reader',output_tokens=2,elapsed_seconds=2.6)]
    rates_by_purpose=execution.purpose_throughput(responses)
    assert 2*10240*rates_by_purpose['writer']*1.5==1536
    assert 128*rates_by_purpose['reader']*1.5==pytest.approx(249.6)
    with pytest.raises(ValueError,match='both writer and reader'):
        execution.purpose_throughput(responses[:2])
    with pytest.raises(ValueError,match='positive actual'):
        execution.purpose_throughput([*responses,dict(purpose='reader',output_tokens=0,elapsed_seconds=1)])
