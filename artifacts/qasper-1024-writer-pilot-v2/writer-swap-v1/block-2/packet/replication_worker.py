"""Reuse the checked v4 writer and original tuned reader for the verified packet."""
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from statistics import mean
import json
import os
import time
import traceback

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import qasper_reader_finetune as reader
from game_memory import qasper_reader_budget_report as reporting

FORMATS = ("prose", "json")
LIMITS = q.ExecutionLimits(1024, 65536, 10240, 128)


def writer_plan(public, run, block):
    pids = run["blocks"][block]["papers"]
    if (len(set(pids)) != len(pids) or not set(pids)<=set(public["papers"])
            or set(public["questions"]) != set(public["papers"])):
        raise io.AuditError("duplicate or mismatched paper roster")
    contexts, jobs = {}, []
    for pid in pids:
        row = public["papers"][pid]
        source = "".join(row["chunks"])
        if not row["chunks"] or q.text_sha(source) != row["source_sha256"]:
            raise io.AuditError("paper source identity differs")
        contexts[pid] = dict(chunks=row["chunks"], context=source,
                             source_tokens=row["source_tokens"], tails={})
        for fmt in FORMATS:
            jobs.extend(dict(kind="writer", context_key=pid, format=fmt, chunk_index=i,
                             unit_id=f"w-{pid}-{fmt}-{i:03}") for i in range(len(row["chunks"])))
    return dict(contexts=contexts, settings=dict(writer_prompt=run["writer_prompt"]),
                manifest_sha256=io.digest(run), jobs=jobs, template=public["template"])


def replay_writers(public, run, block, units, tok, real=True, count=None):
    data = writer_plan(public, run, block)
    if set(p.name for p in units.iterdir()) != {j["unit_id"] for j in data["jobs"]}:
        raise io.AuditError("missing or unexpected writer units")
    states, rows = {}, []
    for j in data["jobs"]:
        directory = units/j["unit_id"]
        pair = (j["context_key"],j["format"])
        prev = states.get(pair,q.initial_state(data,j))
        summary=q.audit_unit(directory,j,data,prev,count=count,tok=tok,real=real,limits=LIMITS)
        if summary["model"].get("adapter_sha256") != run["adapters"]["writer"]:
            raise io.AuditError("writer adapter identity differs")
        states[pair]=summary["state"]
        _,responses,_=q._events(directory)
        events=io._jsonl(directory/"writes.jsonl")[0]["update_events"]
        rows.append(dict(paper=pair[0],format=pair[1],tokens=summary["stored_tokens"],
                    fallback="memory_fallback:previous_valid_memory" in events,
                    attempts=len(responses), input_tokens=sum(x["input_tokens"] for x in responses),
                    output_tokens=sum(x["output_tokens"] for x in responses),
                    generation_seconds=sum(x["elapsed_seconds"] for x in responses),
                    unit_seconds=summary["end_to_end_seconds"]))
    return states,rows


def reader_cases(public, run, block, states):
    pids=run["blocks"][block]["papers"]
    for pid in pids:
        for fmt in FORMATS:
            note=states[pid,fmt]
            for row in public["questions"][pid]:
                yield dict(paper=pid,format=fmt,id=row["id"],input=row["input"],note=note)


def request(item, template, tok, adapter):
    ids,_=reader._prompt_ids(tok,template,dict(context=item["note"],question=item["input"],target="unanswerable"))
    tokens=len(tok.encode(item["note"],add_special_tokens=False))
    if (tokens>1024 or len(ids)+128>8192 or
            "expected_prompt_tokens" in item and item["expected_prompt_tokens"]!=len(ids)):
        raise io.AuditError("reader budget or original calibration prompt changed")
    return dict(paper=item["paper"],format=item["format"],id=item["id"],
                context_tokens=tokens,note_sha256=q.text_sha(item["note"]),
                prompt_ids_sha256=io.digest(ids),prompt_tokens=len(ids),adapter_sha256=adapter)


def answer(cases, template, model, tok, adapter, path, deadline, commit, generate=reader._generate):
    with path.open("x") as out:
        for item in cases:
            if time.monotonic()>=deadline:
                raise TimeoutError("deadline reached before reader request")
            record=request(item,template,tok,adapter)
            io._write_line(out,dict(event="request",**record))
            os.fsync(out.fileno())
            result=generate(model,tok,template,dict(context=item["note"],question=item["input"]))
            if (result["input_tokens"]!=record["prompt_tokens"]
                    or not 0 <= result["output_tokens"]<=128):
                raise io.AuditError("tuned reader prompt or output shape differs")
            io._write_line(out,dict(event="response",**record,**result))
            os.fsync(out.fileno())
            commit()


def replay_readers(cases, template, tok, adapter, path):
    rows={}
    events=iter(io._jsonl(path))
    for item in cases:
        expected=request(item,template,tok,adapter)
        req,res=next(events,None),next(events,None)
        key=(item["paper"],item["id"],item["format"])
        if (key in rows or req!=dict(event="request",**expected) or res is None
                or res.get("event")!="response" or any(res.get(k)!=v for k,v in expected.items())
                or type(res["prediction"]) is not str or res["input_tokens"]!=req["prompt_tokens"]
                or not 0<=res["output_tokens"]<=128):
            raise io.AuditError("reader coverage, token count or paired notebook identity differs")
        rows[key]=res
    if next(events,None) is not None:
        raise io.AuditError("unexpected reader events")
    return rows


def worker(packet, out, block, deadline, commit):
    out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    try:
        run=io.read(packet/"manifest.json")
        public=io.read(packet/"public.json")
        if io.sha(packet/"public.json") != run["packet_hashes"]["public.json"]:
            raise io.AuditError("public packet SHA-256 differs")
        for kind,expected in run["adapters"].items():
            if io.sha(packet/f"{kind}.safetensors")!=expected:
                raise io.AuditError(f"{kind} adapter SHA-256 differs")
        model=q.load_model(out,limits=LIMITS)
        reader.attach_lora(model._model)
        model._model.eval()
        if block is None:
            cases=public["calibration"]
        else:
            reader.load_adapter(model._model,packet/"writer.safetensors")
            model._metadata["adapter_sha256"]=run["adapters"]["writer"]
            data=writer_plan(public,run,block)
            units=out/"units"
            status=q._run_shard(data,out/"writer",loader=lambda _:model,commit=commit,deadline=deadline,
                                clock=time.monotonic,units_root=units,limits=LIMITS)
            if not status["complete"]:
                raise TimeoutError("incomplete writer block")
            notes,_=replay_writers(public,run,block,units,model._tokenizer,count=model.count_tokens)
            cases=list(reader_cases(public,run,block,notes))
        reader.load_adapter(model._model,packet/"reader.safetensors")
        events=out/"reader.jsonl"
        answer(cases,public["template"],model._model,model._tokenizer,run["adapters"]["reader"],events,deadline,commit)
        replay_readers(cases,public["template"],model._tokenizer,run["adapters"]["reader"],events)
        io.save(out/"outcome.json",dict(complete=True,block=block,worker_seconds=time.monotonic()-start,
                   plan_identity=io.digest(run),reader_events_sha256=io.sha(events)))
    except BaseException:
        io.save(out/"failure.json",dict(traceback=traceback.format_exc(),worker_seconds=time.monotonic()-start))
        raise
    finally:
        commit()


def summarize(public, scoring, predictions):
    expected={(pid,qid["id"],fmt) for pid,group in scoring["fresh"].items() for qid in group for fmt in FORMATS}
    if set(predictions)!=expected:
        raise io.AuditError("missing or duplicate comparison cells")
    cells=defaultdict(list)
    for pid,group in scoring["fresh"].items():
        for row in group:
            qid=row["id"]
            values={fmt:100.0*q.grade(predictions[pid,qid,fmt]["prediction"],row["aliases"])["f1"]
                    for fmt in FORMATS}
            cells[row["group"]].append((pid,dict(**values, difference=values["json"]-values["prose"])))
    metrics={}
    for group,rows in sorted(cells.items()):
        by_paper=defaultdict(list)
        for pid,cell in rows:
            by_paper[pid].append(cell)
        strata={pid:public["papers"][pid]["stratum"] for pid in by_paper}
        metrics[group]=dict(papers=len(by_paper),questions=len(rows),
                            estimates=reporting.intervals(by_paper,strata))
    return metrics
