"""One user-authorized replacement of the interrupted Qasper JSON repair.

Original physical traces are archived intact. The effective unit reuses its
returned primary response and makes exactly one new repair call. The frozen
writer, validator, prompt, model configuration and downstream audit are reused.
"""
from dataclasses import asdict
import os
from pathlib import Path
import time
import traceback

from . import longbench_qasper as q
from . import memory_probe_modal as tr
from .components import Generation

VERSION = "longbench-qasper-recovery-exception-v1"
PRIMARY_VERSION = "longbench-qasper-primary-recovery-exception-v1"


class PrimaryReceiptModel:
    def __init__(self, model, primary, response, repair, commit, journal):
        self.model, self.primary, self.response, self.repair = model, primary, response, repair
        self.commit, self.journal = commit, journal
        self.reused = self.replacements = 0

    @property
    def metadata(self):
        return self.model.metadata

    def count_tokens(self, text):
        return self.model.count_tokens(text)

    def generate(self, messages, *, purpose):
        supplied = [asdict(m) for m in messages]
        if purpose == "memory":
            if self.reused or supplied != self.primary["messages"]:
                raise q.mp.AuditError("recovery primary receipt/input differs")
            self.reused += 1
            r = self.response
            return Generation(r["text"], r["input_tokens"], r["output_tokens"], r["elapsed_seconds"], r["metadata"])
        if purpose != "memory_repair" or self.reused != 1 or self.replacements or supplied != self.repair["messages"]:
            raise q.mp.AuditError("only the exact authorized repair may be regenerated")
        tr.save(self.journal/"replacement-delegation-intent.json", dict(
            version=VERSION, messages_sha256=tr.digest(supplied), purpose=purpose,
            exception="User authorized one recorded replacement of the interrupted repair; original attempt retained."))
        self.commit()
        self.replacements += 1
        return self.model.generate(messages, purpose=purpose)


def recover_one(data, output, *, loader=q.load_model, commit=lambda: None,
                units_root=None, journal_root=None):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    units = Path(units_root) if units_root is not None else Path("/results")/data["namespace"]/"units"
    journal = Path(journal_root) if journal_root is not None else units.parent/"authorized-recovery-v1"
    specification = data["authorized_recovery"]
    if specification["version"] != VERSION or specification["authorized_replacement_calls"] != 1:
        raise ValueError("recorded one-call recovery authorization required")
    status = dict(complete=False, evaluation_complete=False, delegated_calls=0, version=VERSION)
    original, checked, unit = None, None, None
    started = time.monotonic()
    try:
        if journal.exists():
            raise q.mp.AuditError("authorized recovery already started; reconcile without replay")
        # Wrong-GPU failures leave the original interrupted unit untouched.
        model = loader(output)
        checked = q.CheckedModel(model)
        tok = getattr(model, "_tokenizer", None)
        states, found = {}, False
        for job in data["jobs"]:
            key = (job.get("context_key"), job.get("format", job.get("condition")))
            previous = states.get(key, q.paper.WRITERS[key[1]]().empty() if key[1] in q.paper.WRITERS else "")
            path = units/job["unit_id"]
            if job["unit_id"] == specification["unit_id"]:
                found = True
                break
            summary = q.audit_unit(path, job, data, previous, count=checked.count_tokens,
                                   tok=tok, real=model.metadata.get("is_fake") is False)
            if job["kind"] == "writer":
                states[key] = summary["state"]
        if not found or job["kind"] != "writer" or job["format"] != "json":
            raise q.mp.AuditError("authorized interrupted writer missing")
        if q.text_sha(previous) != specification["previous_notebook_sha256"]:
            raise q.mp.AuditError("authorized predecessor differs")
        actual = {p.name:tr.sha(p) for p in path.iterdir() if p.is_file()}
        if actual != specification["original_files"]:
            raise q.mp.AuditError("interrupted physical evidence differs")
        events = q.mp._jsonl(path/"events.jsonl")
        if ([e["event"] for e in events] != ["model_request", "model_response", "model_request"]
                or [e["request_id"] for e in events] != [0,0,1]
                or [e["sequence"] for e in events] != [0,1,2]
                or events[2]["purpose"] != "memory_repair"
                or tr.digest(events[2]["messages"]) != specification["messages_sha256"]):
            raise q.mp.AuditError("exact interrupted repair receipt differs")
        writer = q.paper.WRITERS["json"]()
        chunk = data["contexts"][job["context_key"]]["chunks"][job["chunk_index"]]
        primary = writer._messages(previous, "", chunk, q.paper.PaperContext(q.BUDGET), q.BUDGET)
        if events[0]["messages"] != [asdict(m) for m in primary]:
            raise q.mp.AuditError("original primary evidence differs")
        candidate, reason = q.mp._candidate("json", events[1]["text"])
        if candidate is not None and checked.count_tokens(candidate) > q.BUDGET:
            reason = f"over_budget:{checked.count_tokens(candidate)}>{q.BUDGET}"
        if reason is None:
            raise q.mp.AuditError("original primary was not rejected")
        repair = (*primary, q.Message("assistant", events[1]["text"]), q.Message("user",
            q.mp.REPAIR_INSTRUCTION.format(reason=reason, limit=q.BUDGET)))
        if events[2]["messages"] != [asdict(m) for m in repair]:
            raise q.mp.AuditError("original repair evidence differs")
        if tok is not None:
            rendered = tok.apply_chat_template(events[2]["messages"], tokenize=False, add_generation_prompt=True)
            if (q.text_sha(rendered) != specification["rendered_prompt_sha256"]
                    or checked.count_tokens(rendered) != specification["input_tokens"]):
                raise q.mp.AuditError("authorized rendered repair prompt differs")
        journal.mkdir(parents=True, exist_ok=False)
        tr.save(journal/"intent.json", dict(version=VERSION, authorization=specification,
            manifest_sha256=data["manifest_sha256"], original_files=actual,
            predecessor_sha256=q.text_sha(previous), original_worker=specification["original_worker"]))
        commit()
        # Rename preserves the complete original trace, including the unanswered
        # physical request. It is outside the effective completed-unit tree.
        os.rename(path, journal/"original-unit")
        commit()
        receipt_model = PrimaryReceiptModel(checked, events[0], events[1], events[2], commit, journal)
        unit = q.DurableUnit(path, receipt_model, float("inf"), time.monotonic, commit=commit)
        unit.context = dict(step=0, **job)
        result = writer.update(previous, "", chunk, q.paper.PaperContext(q.BUDGET), unit.logged)
        if receipt_model.reused != 1 or checked.calls != 1:
            raise q.mp.AuditError("recovery physical-call allowance differs")
        q.mp._write_line(unit.files["writes.jsonl"], dict(previous_state=previous,
            state=result.memory, update_events=list(result.events)))
        texts = [previous, result.memory]
        for event in q.mp._jsonl(path/"events.jsonl"):
            if event["event"] == "model_response":
                candidate, _ = q.mp._candidate("json", event["text"])
                if candidate is not None:
                    texts.append(candidate)
        summary = dict(job=job, manifest_sha256=data["manifest_sha256"],
            predecessor_sha256=q.text_sha(previous), model=model.metadata, state=result.memory,
            stored_tokens=checked.count_tokens(result.memory), recounts=q.paper._recounts(model, texts),
            recovery=dict(version=VERSION, original_unit=str(journal/"original-unit"),
                original_files=actual, reused_primary_physical_requests=1,
                additional_interrupted_physical_requests=1, new_physical_requests=1,
                original_worker=specification["original_worker"],
                execution_amendment_sha256=data["execution_amendment_sha256"]))
        unit.complete(summary, commit)
        unit = None
        q.audit_unit(path, job, data, previous, count=checked.count_tokens, tok=tok,
                     real=model.metadata.get("is_fake") is False)
        status.update(complete=True, completed_units=[job["unit_id"]], reused_primary_requests=1)
    except BaseException as error:
        original = error
        status.update(error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        if unit is not None:
            unit.close()
        status.update(delegated_calls=checked.calls if checked else 0, end_to_end_seconds=time.monotonic()-started)
        try:
            tr.save(output/"status.json", status)
            commit()
        except BaseException as cleanup:
            if original is None:
                raise
            original.add_note(f"Persisting recovery status also failed: {cleanup!r}")
    return status


def recover_primary(data, output, *, loader=q.load_model, commit=lambda: None,
                    units_root=None, journal_root=None):
    """Replace the one interrupted prose primary; preserve the aborted request.

    The ordinary frozen writer still has at most one repair after this returned
    primary. No completed generation is replayed, edited, or selected between.
    """
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    units=Path(units_root) if units_root is not None else Path('/results')/data['namespace']/'units'
    journal=Path(journal_root) if journal_root is not None else units.parent/'authorized-recovery-v2'
    spec=data['authorized_primary_recovery']
    if spec['version']!=PRIMARY_VERSION or spec['authorized_replacement_primaries']!=1:
        raise ValueError('recorded interrupted-primary continuation authorization required')
    checked=unit=original=None;started=time.monotonic()
    status=dict(complete=False,evaluation_complete=False,delegated_calls=0,version=PRIMARY_VERSION)
    try:
        if journal.exists():raise q.mp.AuditError('primary recovery already started; reconcile without replay')
        model=loader(output);checked=q.CheckedModel(model);tok=getattr(model,'_tokenizer',None)
        states={};found=False
        for job in data['jobs']:
            key=(job.get('context_key'),job.get('format',job.get('condition')))
            previous=states.get(key,q.paper.WRITERS[key[1]]().empty() if key[1] in q.paper.WRITERS else '')
            path=units/job['unit_id']
            if job['unit_id']==spec['unit_id']:found=True;break
            summary=q.audit_unit(path,job,data,previous,count=checked.count_tokens,tok=tok,
                                 real=model.metadata.get('is_fake') is False)
            if job['kind']=='writer':states[key]=summary['state']
        if not found or job['kind']!='writer' or job['format']!='prose':
            raise q.mp.AuditError('authorized interrupted prose writer missing')
        if q.text_sha(previous)!=spec['previous_notebook_sha256']:
            raise q.mp.AuditError('authorized predecessor differs')
        actual={p.name:tr.sha(p) for p in path.iterdir() if p.is_file()}
        if actual!=spec['original_files']:raise q.mp.AuditError('interrupted primary evidence differs')
        events=q.mp._jsonl(path/'events.jsonl')
        writer=q.paper.WRITERS['prose']()
        chunk=data['contexts'][job['context_key']]['chunks'][job['chunk_index']]
        messages=writer._messages(previous,'',chunk,q.paper.PaperContext(q.BUDGET),q.BUDGET)
        if (len(events)!=1 or events[0]['event']!='model_request' or events[0]['purpose']!='memory'
                or events[0]['request_id']!=0 or events[0]['sequence']!=0
                or events[0]['messages']!=[asdict(m) for m in messages]
                or tr.digest(events[0]['messages'])!=spec['messages_sha256']):
            raise q.mp.AuditError('exact interrupted primary request differs')
        if tok is not None:
            rendered=tok.apply_chat_template(events[0]['messages'],tokenize=False,add_generation_prompt=True)
            if q.text_sha(rendered)!=spec['rendered_prompt_sha256'] or checked.count_tokens(rendered)!=spec['input_tokens']:
                raise q.mp.AuditError('authorized rendered primary differs')
        journal.mkdir(parents=True,exist_ok=False)
        tr.save(journal/'intent.json',dict(version=PRIMARY_VERSION,authorization=spec,
            manifest_sha256=data['manifest_sha256'],original_files=actual,original_worker=spec['original_worker']))
        commit();os.rename(path,journal/'original-unit');commit()
        unit=q.DurableUnit(path,checked,float('inf'),time.monotonic,commit=commit)
        unit.context=dict(step=0,**job)
        result=writer.update(previous,'',chunk,q.paper.PaperContext(q.BUDGET),unit.logged)
        if checked.calls not in (1,2):raise q.mp.AuditError('primary replacement/one-repair allowance differs')
        q.mp._write_line(unit.files['writes.jsonl'],dict(previous_state=previous,state=result.memory,
                                                     update_events=list(result.events)))
        texts=[previous,result.memory]+[e['text'] for e in q.mp._jsonl(path/'events.jsonl') if e['event']=='model_response']
        summary=dict(job=job,manifest_sha256=data['manifest_sha256'],predecessor_sha256=q.text_sha(previous),
            model=model.metadata,state=result.memory,stored_tokens=checked.count_tokens(result.memory),
            recounts=q.paper._recounts(model,texts),recovery=dict(version=PRIMARY_VERSION,
                original_unit=str(journal/'original-unit'),original_files=actual,additional_interrupted_physical_requests=1,
                new_physical_requests=checked.calls,original_worker=spec['original_worker'],
                execution_amendment_sha256=data['execution_amendment_sha256']))
        unit.complete(summary,commit);unit=None
        q.audit_unit(path,job,data,previous,count=checked.count_tokens,tok=tok,real=model.metadata.get('is_fake') is False)
        status.update(complete=True,completed_units=[job['unit_id']])
    except BaseException as error:
        original=error;status.update(error=repr(error),traceback=traceback.format_exc());raise
    finally:
        if unit is not None:unit.close()
        status.update(delegated_calls=checked.calls if checked else 0,end_to_end_seconds=time.monotonic()-started)
        try:tr.save(output/'status.json',status);commit()
        except BaseException as cleanup:
            if original is None:raise
            original.add_note(f'Persisting primary recovery also failed: {cleanup!r}')
    return status
