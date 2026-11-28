"""One recorded infrastructure exception; original model behavior is unchanged."""
import json

import pytest

from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_recovery as recovery
from game_memory.components import Generation
from test_longbench_qasper import fixture_data, FixtureModel


class InterruptedModel(FixtureModel):
    def generate(self, messages, *, purpose):
        if purpose == "memory_repair":
            self.calls.append((messages, purpose))
            raise KeyboardInterrupt("fixture interrupted forward")
        if purpose == "memory" and 'JSON object' in messages[0].content and 'Gamma' in messages[1].content:
            self.calls.append((messages, purpose))
            text = json.dumps(dict(fact='x'*2200))
            return Generation(text, 20, len(text), .01)
        return super().generate(messages, purpose=purpose)


class ReplacementModel(FixtureModel):
    def generate(self, messages, *, purpose):
        assert purpose == "memory_repair", "completed primary must never be delegated again"
        self.calls.append((messages,purpose))
        text='{"facts":"Gamma has 300 orbits."}'
        return Generation(text,20,len(text),.01)


def interrupted(tmp_path):
    data=fixture_data()
    units=tmp_path/'units'
    with pytest.raises(KeyboardInterrupt,match='interrupted forward'):
        q.run_shard(data,tmp_path/'initial',units_root=units,loader=lambda _:InterruptedModel())
    target='w-second-json-000'
    path=units/target
    events=q.mp._jsonl(path/'events.jsonl')
    data['execution_amendment_sha256']='authorized-fixture-amendment'
    data['authorized_recovery']=dict(version=recovery.VERSION,authorized_replacement_calls=1,
        unit_id=target,previous_notebook_sha256=q.text_sha('{}'),
        original_files={p.name:q.tr.sha(p) for p in path.iterdir()},
        messages_sha256=q.tr.digest(events[2]['messages']),original_worker='original-fixture',
        rendered_prompt_sha256='fake-no-tokenizer',input_tokens=20)
    return data,units,path


def test_recovery_preserves_physical_history_and_calls_only_exact_interrupted_repair(tmp_path):
    data,units,path=interrupted(tmp_path)
    original={p.name:p.read_bytes() for p in path.iterdir()}
    saved={p.relative_to(units):p.read_bytes() for p in units.rglob('*') if p.is_file() and path not in p.parents}
    model=ReplacementModel()
    result=recovery.recover_one(data,tmp_path/'replacement',units_root=units,
        journal_root=tmp_path/'journal',loader=lambda _:model)
    assert result['complete'] and result['delegated_calls']==1
    assert [purpose for _,purpose in model.calls]==['memory_repair']
    assert [q.asdict(m) for m in model.calls[0][0]]==q.mp._jsonl(tmp_path/'journal/original-unit/events.jsonl')[2]['messages']
    assert {p.name:p.read_bytes() for p in (tmp_path/'journal/original-unit').iterdir()}==original
    assert (path/'events.jsonl').read_bytes().splitlines()[:2]==original['events.jsonl'].splitlines()[:2]
    assert all((units/name).read_bytes()==content for name,content in saved.items())
    remaining=FixtureModel()
    status=q.run_shard(data,tmp_path/'resume',units_root=units,loader=lambda _:remaining)
    assert status['complete'] and len(remaining.calls)==5
    assert all(purpose=='action' for _,purpose in remaining.calls)
    summaries,writes,responses=q.audit_coverage(data,units,real=False)
    assert len(summaries)==21 and len(responses)==22
    assert q.tr.read(path/'summary.json')['recovery']['additional_interrupted_physical_requests']==1


def test_recovery_cannot_be_repeated_and_wrong_gpu_leaves_original_unit_untouched(tmp_path):
    data,units,path=interrupted(tmp_path)
    original={p.name:p.read_bytes() for p in path.iterdir()}
    def wrong(_):
        raise RuntimeError('actual NVIDIA A10 required before weights')
    with pytest.raises(RuntimeError,match='actual NVIDIA A10'):
        recovery.recover_one(data,tmp_path/'wrong',units_root=units,journal_root=tmp_path/'journal',loader=wrong)
    assert not (tmp_path/'journal').exists()
    assert {p.name:p.read_bytes() for p in path.iterdir()}==original
    recovery.recover_one(data,tmp_path/'ok',units_root=units,journal_root=tmp_path/'journal',loader=lambda _:ReplacementModel())
    def forbidden(_):
        raise AssertionError('a repeated recovery must refuse before weights')
    with pytest.raises(q.mp.AuditError,match='already started'):
        recovery.recover_one(data,tmp_path/'again',units_root=units,journal_root=tmp_path/'journal',loader=forbidden)


def test_tampered_interrupted_prompt_is_not_regenerated(tmp_path):
    data,units,path=interrupted(tmp_path)
    events=q.mp._jsonl(path/'events.jsonl')
    events[2]['messages'][-1]['content']+=' hidden instruction'
    (path/'events.jsonl').write_text('\n'.join(json.dumps(e) for e in events)+'\n')
    model=ReplacementModel()
    with pytest.raises(q.mp.AuditError,match='physical evidence differs'):
        recovery.recover_one(data,tmp_path/'tampered',units_root=units,journal_root=tmp_path/'journal',loader=lambda _:model)
    assert not model.calls and not (tmp_path/'journal').exists()


class InterruptedPrimaryModel(FixtureModel):
    def generate(self,messages,*,purpose):
        if purpose=='memory' and 'JSON object' not in messages[0].content and 'Gamma' in messages[1].content:
            self.calls.append((messages,purpose));raise KeyboardInterrupt('interrupted prose primary')
        return super().generate(messages,purpose=purpose)


def interrupted_primary(tmp_path):
    data=fixture_data();units=tmp_path/'units'
    with pytest.raises(KeyboardInterrupt,match='interrupted prose primary'):
        q.run_shard(data,tmp_path/'initial',units_root=units,loader=lambda _:InterruptedPrimaryModel())
    path=units/'w-second-prose-000'
    events=q.mp._jsonl(path/'events.jsonl')
    assert len(events)==1 and events[0]['event']=='model_request'
    data['execution_amendment_sha256']='primary-fixture-amendment'
    data['authorized_primary_recovery']=dict(version=recovery.PRIMARY_VERSION,authorized_replacement_primaries=1,
        unit_id=path.name,previous_notebook_sha256=q.text_sha(''),
        original_files={p.name:q.tr.sha(p) for p in path.iterdir()},
        messages_sha256=q.tr.digest(events[0]['messages']),original_worker='interrupted-worker',
        rendered_prompt_sha256='fake-no-tokenizer',input_tokens=20)
    return data,units,path


@pytest.mark.parametrize('reject',[False,True])
def test_primary_recovery_preserves_prefix_and_uses_original_repair_fallback(tmp_path,reject):
    data,units,path=interrupted_primary(tmp_path)
    original={p.name:p.read_bytes() for p in path.iterdir()}
    saved={p.relative_to(units):p.read_bytes() for p in units.rglob('*') if p.is_file() and path not in p.parents}
    model=FixtureModel(reject=reject)
    result=recovery.recover_primary(data,tmp_path/'replacement',units_root=units,
        journal_root=tmp_path/'journal',loader=lambda _:model)
    assert result['complete'] and result['delegated_calls']==(2 if reject else 1)
    assert [purpose for _,purpose in model.calls]==(['memory','memory_repair'] if reject else ['memory'])
    assert [q.asdict(m) for m in model.calls[0][0]]==json.loads(original['events.jsonl'])['messages']
    assert {p.name:p.read_bytes() for p in (tmp_path/'journal/original-unit').iterdir()}==original
    assert all((units/name).read_bytes()==content for name,content in saved.items())
    summary=q.tr.read(path/'summary.json')
    if reject:assert summary['state']==''
    assert summary['recovery']['additional_interrupted_physical_requests']==1
    remaining=FixtureModel()
    assert q.run_shard(data,tmp_path/'resume',units_root=units,loader=lambda _:remaining)['complete']
    assert len(q.audit_coverage(data,units,real=False)[0])==21
    def forbidden(_):raise AssertionError('repeated recovery must refuse before weights')
    with pytest.raises(q.mp.AuditError,match='already started'):
        recovery.recover_primary(data,tmp_path/'again',units_root=units,journal_root=tmp_path/'journal',loader=forbidden)


def test_primary_recovery_rejects_changed_evidence_before_new_inference(tmp_path):
    data,units,path=interrupted_primary(tmp_path)
    (path/'events.jsonl').write_text((path/'events.jsonl').read_text().replace('Gamma','tampered'))
    model=FixtureModel()
    with pytest.raises(q.mp.AuditError,match='primary evidence differs'):
        recovery.recover_primary(data,tmp_path/'tampered',units_root=units,
            journal_root=tmp_path/'journal',loader=lambda _:model)
    assert not model.calls and not (tmp_path/'journal').exists()
