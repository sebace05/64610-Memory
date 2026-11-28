"""CPU-only remote orchestration fixtures; never contact Modal or load weights."""
from game_memory import longbench_qasper_remote as remote
from game_memory import memory_probe_modal as tr


def test_inherited_usage_keeps_original_failed_allocations_and_development_sublimit(tmp_path):
    package=tmp_path/'package';package.mkdir()
    original=[dict(name='dev',reservation=dict(development=True,reserved_seconds=1920),
        reconciliation=dict(charged_seconds=262,development=True),shutdown=dict(app_id='old-dev',state='stopped',tasks=0)),
        dict(name='failed-gpu',reservation=dict(development=False,reserved_seconds=7200),
        reconciliation=dict(charged_seconds=58,development=False),shutdown=dict(app_id='old-failed',state='stopped',tasks=0))]
    tr.save(package/'initial-usage.json',original)
    commits=[]
    root=tmp_path/'control'
    remote.initialize_ledger(root,package,lambda:commits.append(True))
    assert sum(tr.read(p)['charged_seconds'] for p in root.glob('*/budget-reconciled.json'))==320
    assert tr.read(root/'prior-dev/budget-reconciled.json')['development']
    assert tr.read(root/'prior-failed-gpu/shutdown-inherited/verified.json')['app_id']=='old-failed'
    remote.initialize_ledger(root,package,lambda:commits.append(True))
    assert len(commits)==1


def test_remaining_projection_includes_repairs_overhead_and_previous_charges():
    manifest=dict(workload=dict(writer_updates=894),estimate=dict(writer_seconds_per_update=135.,
        reader_seconds_per_call=1.3,save_seconds_per_unit=3.4,allocation_overhead_seconds=196.))
    outcome=dict(covered_writer_updates=31,covered_readers=25,covered_writer_seconds=2037.,covered_reader_seconds=16.)
    result=remote.projected_remaining(manifest,outcome,4450)
    assert result['writers_left']==863 and result['readers_left']==975
    assert result['writer_seconds_per_update']==135
    assert result['remaining_overhead_seconds']>0
    assert 4450+863*135 < result['projected_total_seconds'] < 172800
    slower=dict(outcome,covered_writer_seconds=31*240)
    assert remote.projected_remaining(manifest,slower,4450)['projected_total_seconds']>172800


def test_sdk_shutdown_waits_for_stopped_app_and_zero_live_containers(tmp_path,monkeypatch):
    from types import SimpleNamespace as NS
    from game_memory import longbench_qasper_modal as transport
    calls=[]
    live=iter([1,0])
    class App:
        def stop(self):calls.append('stop')
        def info(self,refresh):
            assert refresh is True
            return NS(app_id='owned-app',lifecycle=NS(state=NS(value='stopped')),functions={'worker':'owned-function'},servers={})
    class Function:
        def get_current_stats(self):
            calls.append('stats')
            return NS(num_total_runners=next(live),num_running_inputs=0,backlog=0)
    fake=NS(App=NS(lookup=lambda identity:App()),Function=NS(from_id=lambda identity:Function()))
    tr.save(tmp_path/'plan.json',{})
    tr.save(tmp_path/'app-reference.json',dict(app_id='owned-app'))
    monkeypatch.setattr(transport.tr,'sdk',lambda plan:fake)
    monkeypatch.setattr(transport.time,'sleep',lambda seconds:calls.append('wait'))
    proof=transport.shutdown_verified(tmp_path)
    assert calls==['stop','stats','wait','stats']
    assert tr.read(proof/'verified.json')['tasks']==0
