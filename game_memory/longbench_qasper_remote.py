"""Durable, serial Modal CPU orchestration for the authorized Qasper recovery.

Each CPU invocation owns at most one successful bounded GPU shard. It verifies
shutdown and usage before handing off to another CPU invocation. The laptop is
not in the execution path. Unknown submissions/outcomes fail closed.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import tempfile
import time
import traceback
import zipfile

from . import longbench_qasper as q
from . import longbench_qasper_modal as m
from . import memory_probe_modal as tr
from .longbench_qasper_recovery import PRIMARY_VERSION

VERSION = "longbench-qasper-remote-control-v4"
AMENDMENT_DIR = "recovery-amendment-v4"
CHECK_PREFIX = "remote-v4-tests"


def snapshot_interrupted_primary(data, release, control_root, output):
    """CPU-only frozen-prefix audit and conservative late usage reconciliation."""
    from .paper_calibration import tokenizer
    import modal
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    control_root=Path(control_root)
    units=Path('/results')/data['namespace']/'units'
    tok=tokenizer();count=lambda s:len(tok.encode(s,add_special_tokens=False))
    rows=[json.loads(line) for line in release.splitlines()]
    states={};completed=[];old_files={};scores=[];writer_updates=[];pending=None
    for job in data['jobs']:
        key=(job.get('context_key'),job.get('format',job.get('condition')))
        previous=states.get(key,q.paper.WRITERS[key[1]]().empty() if key[1] in q.paper.WRITERS else '')
        path=units/job['unit_id']
        if (path/'completion.json').exists():
            summary=q.audit_unit(path,job,data,previous,count=count,tok=tok,real=True)
            completed.append(job['unit_id'])
            old_files.update({str(p.relative_to(units)):tr.sha(p) for p in path.iterdir() if p.is_file()})
            if job['kind']=='writer':
                states[key]=summary['state']
                writer_updates.append(dict(job=job,stored_tokens=summary['stored_tokens'],
                    events=q.mp._jsonl(path/'writes.jsonl')[0]['update_events']))
            else:
                row=rows[job['question_index']]
                scores.append(dict(id=row['_id'],condition=job['condition'],prediction=summary['answer'],
                    accepted_answers=row['answers'],**q.grade(summary['answer'],row['answers'])))
            continue
        if not path.exists():raise q.mp.AuditError('expected interrupted unit absent')
        events=q.mp._jsonl(path/'events.jsonl')
        writer=q.paper.WRITERS[job['format']]()
        messages=writer._messages(previous,'',data['contexts'][job['context_key']]['chunks'][job['chunk_index']],q.paper.PaperContext(q.BUDGET),q.BUDGET)
        if (job['kind']!='writer' or job['format']!='prose' or len(events)!=1
                or events[0]['event']!='model_request' or events[0]['purpose']!='memory'
                or events[0]['request_id']!=0 or events[0]['sequence']!=0
                or events[0]['messages']!=[q.asdict(m) for m in messages]):
            raise q.mp.AuditError('interrupted primary boundary differs')
        rendered=tok.apply_chat_template(events[0]['messages'],tokenize=False,add_generation_prompt=True)
        if count(previous)>q.BUDGET or count(rendered)+q.WRITER_CAP>q.CONTEXT:
            raise q.mp.AuditError('interrupted primary token bounds differ')
        pending=dict(unit_id=job['unit_id'],job=job,previous_notebook_sha256=q.text_sha(previous),
            previous_stored_tokens=count(previous),messages_sha256=tr.digest(events[0]['messages']),
            rendered_prompt_sha256=q.text_sha(rendered),input_tokens=count(rendered),
            original_files={p.name:tr.sha(p) for p in path.iterdir() if p.is_file()})
        break
    if pending is None:raise q.mp.AuditError('no interrupted primary found')
    if {p.name for p in units.iterdir() if p.is_dir()}!=set(completed)|{pending['unit_id']}:
        raise q.mp.AuditError('unexpected unit coverage beyond interrupted boundary')
    usage=[];proofs=[]
    for reservation in sorted(control_root.glob('*/budget-reservation.json')):
        packet=reservation.parent
        reconciled=packet/'budget-reconciled.json'
        if reconciled.exists():
            proof=tr.read(next(packet.glob('shutdown-*/verified.json')))
            record=tr.read(reconciled)
        else:
            plan=tr.read(packet/'plan.json');ref=tr.read(packet/'app-reference.json')
            app=modal.App.lookup(ref['app_id']);info=app.info(refresh=True)
            stats={name:vars(modal.Function.from_id(identity).get_current_stats()) for name,identity in info.functions.items()}
            if info.lifecycle.state.value!='stopped' or any(s['num_total_runners'] or s['num_running_inputs'] or s['backlog'] for s in stats.values()):
                raise RuntimeError('late allocation still live; retain reservation')
            outcome=tr.read(Path('/results')/plan['run_id']/'worker-outcome.json')
            if outcome['complete'] or outcome.get('error')!='KeyboardInterrupt()':
                raise q.mp.AuditError('interrupted worker receipt differs')
            pending['original_worker']=tr.read(packet/'call-reference.json')
            proof=dict(app_id=ref['app_id'],state='stopped',tasks=0,functions=stats,
                observed_utc=datetime.now(timezone.utc).isoformat(),provider_stopped_at=info.lifecycle.stopped_at.isoformat())
            record=dict(charged_seconds=tr.read(reservation)['reserved_seconds'],worker_seconds=outcome['worker_seconds'],
                development=False,accounting='Full reservation conservatively charged at late reconciliation; final worker receipt recovered, original failed collection preserved.',outcome=outcome)
        usage.append(dict(name=packet.name,reservation=tr.read(reservation),reconciliation=record,shutdown=proof))
        proofs.append(proof)
    result=dict(complete=False,independent_cached_tokenizer_audit=True,weights_loaded=False,
        completed_writer_updates=len(writer_updates),completed_reader_calls=len(scores),
        completed_unit_ids=completed,old_completed_files=old_files,old_reader_scores=scores,
        pending_primary=pending,initial_usage=usage,shutdown_proofs=proofs,
        charged_seconds=sum(x['reconciliation']['charged_seconds'] for x in usage),writer_updates=writer_updates)
    tr.save(output/'audit.json',result)
    archive=output/'evidence.zip'
    sources=[units,units.parent/'authorized-recovery-v1',control_root]
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as bundle:
        for source in sources:
            for p in source.rglob('*'):
                if p.is_file():bundle.write(p,p.relative_to(units.parent))
    return dict(audit_path=str(output/'audit.json'),archive_path=str(archive),archive_sha256=tr.sha(archive),
        completed_writer_updates=len(writer_updates),completed_reader_calls=len(scores),charged_seconds=result['charged_seconds'],
        pending_unit_id=pending['unit_id'],model_calls=0)


def verify_package(package, source=None):
    package = Path(package)
    manifest = tr.read(package/"manifest.json")
    identity = manifest["manifest_sha256"]
    if tr.digest({k:v for k,v in manifest.items() if k!="manifest_sha256"}) != identity:
        raise ValueError("remote execution manifest differs")
    for name, sha in manifest["files"].items():
        if tr.sha(package/name) != sha:
            raise ValueError("remote package differs: "+name)
    with zipfile.ZipFile(package/"source.zip") as archive:
        if set(archive.namelist()) != set(manifest["source_files"]):
            raise ValueError("remote source inventory differs")
        for name, sha in manifest["source_files"].items():
            if Path(name).is_absolute() or ".." in Path(name).parts or hashlib.sha256(archive.read(name)).hexdigest()!=sha:
                raise ValueError("remote archived source differs")
            if source is not None and tr.sha(Path(source)/name)!=sha:
                raise ValueError("remote imported source differs: "+name)
    return manifest


def prepare(study_root):
    root = Path(study_root)
    parent = tr.read(root/"frozen/manifest.json")
    if tr.digest({k:v for k,v in parent.items() if k!="manifest_sha256"}) != parent["manifest_sha256"]:
        raise ValueError("parent protocol identity differs")
    for name, sha in parent["files"].items():
        if tr.sha(root/"frozen"/name)!=sha:
            raise ValueError("parent frozen input differs")
    # Only the orchestration and explicit recovery change. Every old source
    # file except the transport and its regression test must remain identical.
    permitted = {"game_memory/longbench_qasper_modal.py", "tests/test_longbench_qasper.py"}
    for name, sha in parent["source_files"].items():
        if name not in permitted and tr.sha(name)!=sha:
            raise ValueError("frozen experimental code changed: "+name)
    authority=tr.read(root/AMENDMENT_DIR/'authorization.json')
    if authority['user_request']!='can we continue with evaluation then':
        raise ValueError('continuation authorization not recorded')
    if tr.read(root/(CHECK_PREFIX+"-exit.json"))["exit_status"]:
        raise ValueError("remote/recovery full suite has not passed")
    audit=tr.read(root/AMENDMENT_DIR/'snapshot-audit.json')
    lost=audit['pending_primary']
    if lost['unit_id']!=authority['pending_unit'] or lost['messages_sha256']!=authority['pending_messages_sha256']:
        raise ValueError('continuation authority does not match interrupted primary')
    data=tr.read(root/'recovery-amendment-v3/remote-package/inference.json')
    data['authorized_primary_recovery']=dict(version=PRIMARY_VERSION,authorized_replacement_primaries=1,
        **{k:lost[k] for k in ('unit_id','previous_notebook_sha256','messages_sha256','rendered_prompt_sha256',
                              'input_tokens','original_files','original_worker')})
    initial_usage=audit['initial_usage']
    old_completed=audit['old_completed_files']
    statuses=[x['reconciliation'].get('outcome',{}) for x in initial_usage]
    statuses=[x.get('evaluation_status',x) for x in statuses]
    previous_status=max(statuses,key=lambda x:x.get('covered_writer_updates',0))
    if previous_status['covered_writer_updates']!=audit['completed_writer_updates']:
        raise ValueError('usage receipt and audited prefix disagree')
    admission=projected_remaining(parent,previous_status,sum(x['reconciliation']['charged_seconds'] for x in initial_usage))
    admission['authorized_repair_extra_reserve_seconds']=300
    admission['projected_total_seconds']+=300
    if admission['projected_total_seconds']>172800:
        raise RuntimeError('continuation projection exceeds unchanged resource ceiling')
    package=root/AMENDMENT_DIR/"remote-package"
    package.mkdir(parents=True,exist_ok=False)
    tr.save(package/"inference.json",data)
    tr.save(package/"parent-protocol.json",parent)
    tr.save(package/"initial-usage.json",initial_usage)
    tr.save(package/"old-completed-files.json",old_completed)
    tr.save(package/"old-reader-scores.json",audit["old_reader_scores"])
    shutil.copyfile(root/"frozen/qasper.jsonl",package/"qasper.jsonl")
    shutil.copyfile(root/AMENDMENT_DIR/'authorization.json',package/'authorization.json')
    shutil.copyfile(root/'recovery-amendment-v1/authorization.json',package/'first-authorization.json')
    shutil.copyfile(root/AMENDMENT_DIR/'snapshot-audit.json',package/'snapshot-audit.json')
    shutil.copyfile(root/(CHECK_PREFIX+".stdout"),package/"offline-tests.stdout")
    shutil.copyfile(root/(CHECK_PREFIX+"-exit.json"),package/"offline-tests-exit.json")
    names=[str(p) for directory in ("game_memory","tests") for p in sorted(Path(directory).glob("*.py"))]
    names += ["AGENTS.md","README.md","requirements.txt","requirements-model.txt","docs/longbench-qasper-evaluation-agent-prompt-v2.md"]
    with zipfile.ZipFile(package/"source.zip","x",compression=zipfile.ZIP_DEFLATED) as archive:
        for name in names:archive.write(name,name)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    manifest=dict(version=VERSION,parent_protocol_sha256=parent["manifest_sha256"],
        created_utc=datetime.now(timezone.utc).isoformat(),app_name="qasper-async-"+stamp,
        control_root=data["namespace"]+"/remote-control-v4",gpu="A10",actual_gpu=q.GPU,cloud="auto",
        initial_charged_seconds=sum(x["reconciliation"]["charged_seconds"] for x in initial_usage),
        resource_projection=admission,
        ceilings=dict(total_gpu_seconds=172800,development_seconds=10800,max_gpu_workers=1),
        protocol_changes="Continue after one additional interrupted prose primary. Keep the earlier JSON recovery and both aborted requests. Non-preemptible CPU controller; observer interruption retains the existing GPU call. Model-facing code, prompts, data, allowance, chunks, decoding and scorer unchanged.",
        source_files={name:tr.sha(name) for name in names},
        files={p.name:tr.sha(p) for p in sorted(package.iterdir()) if p.is_file()})
    manifest["manifest_sha256"]=tr.digest(manifest)
    tr.save(package/"manifest.json",manifest)
    verify_package(package,Path.cwd())
    return manifest


def initialize_ledger(root, package, commit):
    root.mkdir(parents=True,exist_ok=True)
    marker=root/"inherited-ledger.json"
    if marker.exists():
        return
    for item in tr.read(package/"initial-usage.json"):
        path=root/("prior-"+item["name"])
        path.mkdir(exist_ok=False)
        tr.save(path/"budget-reservation.json",item["reservation"])
        tr.save(path/"budget-reconciled.json",item["reconciliation"])
        (path/"shutdown-inherited").mkdir()
        tr.save(path/"shutdown-inherited/verified.json",item["shutdown"])
    tr.save(marker,dict(source_sha256=tr.sha(package/"initial-usage.json")))
    commit()


def projected_remaining(manifest, outcome, charged):
    estimate=manifest["estimate"]
    writers=manifest["workload"]["writer_updates"]-outcome["covered_writer_updates"]
    readers=1000-outcome["covered_readers"]
    wr=max(estimate["writer_seconds_per_update"],outcome["covered_writer_seconds"]/max(1,outcome["covered_writer_updates"]))
    rr=max(estimate["reader_seconds_per_call"],outcome["covered_reader_seconds"]/max(1,outcome["covered_readers"]))
    generation=1.25*(writers*wr+readers*rr)
    save=(writers+readers)*estimate["save_seconds_per_unit"]
    overhead=save+math.ceil((generation+save)/5700)*estimate["allocation_overhead_seconds"]
    return dict(projected_total_seconds=charged+generation+overhead,charged_seconds=charged,
        writers_left=writers,readers_left=readers,writer_seconds_per_update=wr,reader_seconds_per_call=rr,
        generation_uncertainty_factor=1.25,remaining_overhead_seconds=overhead)


def finish_report(root, package, data, execution, commit):
    units=Path('/results')/data['namespace']/'units'
    for relative,sha in tr.read(package/"old-completed-files.json").items():
        if tr.sha(units/relative)!=sha:
            raise q.mp.AuditError("completed pre-interruption output changed: "+relative)
    archived=units.parent/"authorized-recovery-v1/original-unit"
    if {p.name:tr.sha(p) for p in archived.iterdir()}!=data['authorized_recovery']['original_files']:
        raise q.mp.AuditError("aborted physical attempt was not preserved")
    archived_primary=units.parent/'authorized-recovery-v2/original-unit'
    if {p.name:tr.sha(p) for p in archived_primary.iterdir()}!=data['authorized_primary_recovery']['original_files']:
        raise q.mp.AuditError('aborted prose primary was not preserved')
    from .paper_calibration import tokenizer
    tok=tokenizer()
    q.audit_coverage(data,units,real=True,count=lambda s:len(tok.encode(s,add_special_tokens=False)),tok=tok)
    result=q.report(data,package/"qasper.jsonl",units,root/"report")
    exports={c:{r['_id']:r for r in q.mp._jsonl(root/"report"/c/"qasper.jsonl")} for c in q.CONDITIONS}
    for row in tr.read(package/"old-reader-scores.json"):
        exported=exports[row['condition']][row['id']]
        if exported['pred']!=row['prediction'] or exported['answers']!=row['accepted_answers'] or q.grade(exported['pred'],exported['answers'])!={k:row[k] for k in ('f1','exact_match')}:
            raise q.mp.AuditError("pre-interruption reader output/score changed")
    usage=[dict(packet=p.parent.name,**tr.read(p)) for p in root.glob('*/budget-reconciled.json')]
    proofs=[dict(packet=p.parent.name,**tr.read(p)) for p in root.glob('*/shutdown-*/verified.json')]
    accounting=dict(execution_manifest_sha256=execution['manifest_sha256'],parent_protocol_sha256=data['manifest_sha256'],
        authorized_exception=tr.read(package/"authorization.json"),allocations=usage,shutdown_proofs=proofs,
        charged_upper_bound_seconds=sum(x['charged_seconds'] for x in usage),
        development_seconds=sum(x['charged_seconds'] for x in usage if x['development']),
        canonical_completed_model_outputs=result['calls'],additional_aborted_physical_requests=2,
        total_physical_request_attempts=result['calls']+2,unknown_output_usage_requests=2,
        known_aborted_input_tokens=data['authorized_recovery']['input_tokens']+data['authorized_primary_recovery']['input_tokens'],
        total_known_input_tokens_including_aborted=result['input_tokens']+data['authorized_recovery']['input_tokens']+data['authorized_primary_recovery']['input_tokens'],
        known_output_tokens=result['output_tokens'],known_generation_seconds=result['generation_seconds'],
        original_completed_files_verified_unchanged=True,pre_continuation_reader_outputs_verified_unchanged=len(tr.read(package/'old-reader-scores.json')),
        note='Canonical traces include each returned generation once. Both archived interrupted requests are additional physical attempts with unknown generated-token/time usage; their worker time remains in the resource ledger.')
    tr.save(root/"report/recovery-and-usage.json",accounting)
    commit()
    return dict(state='complete',complete=True,report=str(root/'report'),
        metrics=result['metrics'],json_minus_prose_pp=result['json_minus_prose_pp'],
        paired_95_percentile_interval=result['paired_95_percentile_interval'],
        charged_gpu_seconds=accounting['charged_upper_bound_seconds'],
        all_gpu_apps_verified_stopped=True,qualitative_review='Predeclared evidence pack saved; agent review remains after collection.')


def control_step(package, index, results, app_name, mode='run'):
    package=Path(package)
    execution=verify_package(package,Path.cwd())
    root=Path('/results')/execution['control_root']
    initialize_ledger(root,package,results.commit)
    step=root/(('health' if mode=='health' else 'step')+f'-{index:03}')
    step.mkdir(exist_ok=False)
    tr.save(step/'entry.json',dict(index=index,mode=mode,task_id=os.environ.get('MODAL_TASK_ID'),execution_manifest_sha256=execution['manifest_sha256']))
    results.commit()
    import modal
    if modal.__version__!='1.6.4':raise RuntimeError('pinned Modal SDK required for remote control')
    data=tr.read(package/'inference.json')
    data['execution_amendment_sha256']=execution['manifest_sha256']
    original=None
    packet=None
    try:
        if mode=='health':
            payload=dict(release=(package/'qasper.jsonl').read_text(),template=data['template'])
            packet=root/'cpu-health'
            m.prepare(packet,'preflight',payload)
            results.commit()
            m.launch(packet,commit=results.commit)
            def sync_health():results.commit();results.reload()
            downloaded=m.wait_collect_stop(packet,before_collect=sync_health)
            outcome=tr.read(downloaded/'worker-outcome.json')
            if not outcome['complete'] or outcome['delegated_calls']!=0 or outcome['total_chunks']!=447:
                raise RuntimeError('nested CPU health check failed')
            tr.save(root/'health-passed.json',dict(zero_model_calls=True,parent_sdk=modal.__version__,nested_app_stopped=True,outcome=outcome))
            results.commit()
            return dict(health_passed=True,control_root=str(root),app_name=app_name)
        if not (root/'health-passed.json').exists():raise RuntimeError('remote CPU nesting/ledger health check required')
        if (root/'terminal.json').exists():raise RuntimeError('study already terminal; no new inference')
        phase='recover-primary' if index==0 else f'continued-{index:03}'
        for attempt in range(1,4):
            packet=root/f'{phase}-a{attempt}'
            charged=sum(tr.read(p)['charged_seconds'] for p in root.glob('*/budget-reconciled.json'))
            remaining=172800-charged
            if remaining<1500:raise RuntimeError(f'insufficient bounded-shard capacity: {remaining} seconds left')
            m.prepare(packet,phase,data,resource_seconds=min(1920 if index==0 else 7200,remaining))
            m.reserve_budget(root,packet,development=False)
            results.commit()
            try:
                m.launch(packet,commit=results.commit)
                def synchronize():results.commit();results.reload()
                downloaded=m.wait_collect_stop(packet,before_collect=synchronize)
                results.commit()
                outcome=tr.read(downloaded/'worker-outcome.json')
                break
            except BaseException as error:
                tr.save(packet/'controller-error.json',dict(error=repr(error),traceback=traceback.format_exc()))
                results.commit()
                copies=list(packet.glob('collection-*/download'))
                downloaded=copies[-1] if copies else None
                runtime=downloaded/'evaluation/runtime-cache.json' if downloaded else None
                failed=tr.read(downloaded/'worker-outcome.json') if downloaded and (downloaded/'worker-outcome.json').exists() else {}
                wrong=(runtime is not None and runtime.exists() and tr.read(runtime)['runtime']['gpu']!=q.GPU
                    and failed.get('delegated_calls')==0 and not (downloaded/'evaluation/model.json').exists()
                    and (packet/'budget-reconciled.json').exists() and bool(list(packet.glob('shutdown-*/verified.json'))))
                if not wrong or attempt==3:raise
                tr.save(packet/'allocation-retry.json',dict(next_attempt=attempt+1,reason='proved wrong GPU before weights; zero model calls'))
                results.commit()
        if index==0:
            if outcome['delegated_calls'] not in (1,2) or outcome.get('version')!=PRIMARY_VERSION or not outcome['complete']:
                raise RuntimeError('authorized prose replacement/ordinary one-repair policy did not complete')
        elif outcome['evaluation_complete']:
            terminal=finish_report(root,package,data,execution,results.commit)
            tr.save(root/'terminal.json',terminal)
            tr.save(root/'self-stop-intent.json',dict(app_name=app_name,all_gpu_apps_verified_stopped=True,report_committed=True))
            results.commit()
            modal.App.lookup(app_name).stop()
            return terminal
        else:
            if not outcome['completed_units']:raise RuntimeError('bounded shard made no progress')
            charged=sum(tr.read(p)['charged_seconds'] for p in root.glob('*/budget-reconciled.json'))
            projection=projected_remaining(tr.read(package/'parent-protocol.json'),outcome,charged)
            tr.save(packet/'remaining-projection.json',projection)
            if projection['projected_total_seconds']>172800:
                raise RuntimeError(f"updated projection exceeds resource ceiling by {math.ceil(projection['projected_total_seconds']-172800)} seconds")
        tr.save(step/'completed.json',dict(outcome=outcome,next_index=index+1))
        tr.save(step/'handoff-intent.json',dict(next_index=index+1,app_name=app_name))
        results.commit()
        following=modal.Function.from_name(app_name,'control').spawn(index+1,'run')
        tr.save(step/'handoff-reference.json',dict(call_id=following.object_id))
        results.commit()
        return dict(state='handed_off',next_index=index+1,call_id=following.object_id)
    except BaseException as error:
        original=error
        # If a child may be running, retain its reservation. Its explicit worker
        # timeout is still enforced; never launch a replacement for unknown work.
        failure=dict(state='failed',complete=False,index=index,error=repr(error),traceback=traceback.format_exc(),
            packet=str(packet) if packet else None,unknown_reservations=[p.parent.name for p in root.glob('*/budget-reservation.json') if not (p.parent/'budget-reconciled.json').exists()])
        if not (root/'terminal.json').exists():tr.save(root/'terminal.json',failure)
        results.commit()
        raise


def deploy(package):
    package=Path(package).resolve()
    execution=verify_package(package,Path.cwd())
    modal=tr.sdk(dict(local_sdk_site_packages=m.SDK))
    image=(modal.Image.from_id(m.PARENT).env(tr.ENV).add_local_dir(package,'/opt/qasper-control',copy=True))
    results=modal.Volume.from_name('memory-research-results',create_if_missing=False)
    cache=modal.Volume.from_name('memory-research-cache',create_if_missing=False)
    app=modal.App(execution['app_name'])
    @app.function(image=image,gpu=None,nonpreemptible=True,cpu=2,memory=8192,startup_timeout=600,timeout=10000,
        min_containers=0,max_containers=1,max_inputs=1,retries=0,scaledown_window=2,
        volumes={'/results':results,'/cache':cache.read_only()},name='control',serialized=True,include_source=False)
    def invoke(index,mode):
        import os,sys,tempfile,zipfile
        from pathlib import Path
        sys.path.insert(0,'/opt/memory/.venv/lib/python3.12/site-packages')
        with tempfile.TemporaryDirectory(prefix='qasper-control-') as tmp:
            with zipfile.ZipFile('/opt/qasper-control/source.zip') as archive:archive.extractall(tmp)
            sys.path.insert(0,tmp)
            os.chdir(tmp)
            from game_memory import longbench_qasper_remote as remote
            return remote.control_step(Path('/opt/qasper-control'),index,results,execution['app_name'],mode)
    refs=package.parent/'remote-references'
    refs.mkdir(exist_ok=False)
    with modal.enable_output():app.deploy()
    tr.save(refs/'deployment.json',dict(app_id=app.app_id,function_id=invoke.object_id,app_name=execution['app_name'],execution_manifest_sha256=execution['manifest_sha256']))
    health=invoke.spawn(0,'health')
    tr.save(refs/'health-call.json',dict(call_id=health.object_id))
    return refs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','deploy','health','start','status','collect'))
    p.add_argument('root',type=Path)
    args=p.parse_args();root=args.root
    package=root/AMENDMENT_DIR/'remote-package'
    if args.action=='prepare':print(json.dumps(prepare(root)));return
    if args.action=='deploy':print(deploy(package));return
    execution=verify_package(package)
    refs=package.parent/'remote-references'
    modal=tr.sdk(dict(local_sdk_site_packages=m.SDK))
    if args.action=='health':
        print(json.dumps(modal.FunctionCall.from_id(tr.read(refs/'health-call.json')['call_id']).get(timeout=40)));return
    if args.action=='start':
        # Require the successful remote CPU proof before any GPU launch.
        health=modal.FunctionCall.from_id(tr.read(refs/'health-call.json')['call_id']).get(timeout=0)
        if not health['health_passed']:raise RuntimeError('remote health failed')
        tr.save(refs/'start-reservation.json',dict(execution_manifest_sha256=execution['manifest_sha256'],state='one submission; never resubmit'))
        call=modal.Function.from_name(execution['app_name'],'control').spawn(0,'run')
        tr.save(refs/'run-call.json',dict(call_id=call.object_id))
        print(json.dumps(dict(app_name=execution['app_name'],call_id=call.object_id,control_root=execution['control_root'])));return
    volume=modal.Volume.from_name('memory-research-results',create_if_missing=False)
    if args.action=='collect':
        plan=dict(local_sdk_site_packages=m.SDK,results_volume='memory-research-results')
        print(m.collect_namespace(plan,execution['control_root'],root/'remote-collected'));return
    def read(name):
        try:return json.loads(b''.join(volume.read_file(execution['control_root']+'/'+name)))
        except FileNotFoundError:return None
    terminal=read('terminal.json')
    names=[e.path for e in volume.iterdir(tr.read(package/'inference.json')['namespace']+'/units',recursive=True) if e.path.endswith('/completion.json')]
    print(json.dumps(dict(app_name=execution['app_name'],terminal=terminal,
        completed_writer_updates=sum('/w-' in n for n in names),completed_reader_calls=sum('/r-' in n for n in names))))


if __name__=='__main__':main()
