"""Complete released LongBench Qasper evaluation of the unchanged automatic writer."""
import argparse
from collections import Counter
from pathlib import Path
import shutil
import sys
import uuid
import zipfile

from . import evaluation_io as io
from . import longbench_qasper as q
from . import qasper_replication as replication

VERSION = "longbench-qasper-release-checked-v4"
WRITER_STUDY = "1b15d7a34256d1ef23695728d6d05affec8e27d6c76bd9a6ddc3c7834ad74f3a"
LIMITS = replication.LIMITS
RELEASE = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
PROMPTS = RELEASE.parent/"upstream/dataset2prompt.json"
BLOCK_SECONDS = 10800


def settings():
    return {**q.settings(), "version": VERSION, "writer_prompt": replication.writer.AUTO_PROMPT_VERSION,
            "writer_output_tokens": LIMITS.writer_output_tokens, "context_tokens": LIMITS.context_tokens,
            "primary": "question-weighted JSON minus prose F1, paired by exact article context"}


def validate(data):
    if (data["version"]!=VERSION or data["settings"]!=settings() or data["data_sha256"]!=q.DATA_SHA
            or data["writer_study"]!=WRITER_STUDY or not data["namespace"].startswith(VERSION+"/")):
        raise io.AuditError("released study identity differs")
    questions=data["questions"]
    if (len(questions)!=200 or len({x["id"] for x in questions})!=200
            or any(set(x)!={"id","input","context_key"} for x in questions)):
        raise io.AuditError("expected 200 original questions without labels")
    for key,g in data["contexts"].items():
        if q.text_sha(g["context"])!=key or "".join(g["chunks"])!=g["context"]:
            raise io.AuditError("incomplete source context")
        if g["row_indices"]!=[i for i,x in enumerate(questions) if x["context_key"]==key] or not g["row_indices"]:
            raise io.AuditError("incorrect question mapping")
        tail=g["tail"]
        if tail["text"]!=g["context"][tail["start"]:] or tail["tokens"]>2048:
            raise io.AuditError("incorrect recent-text reference")
    if data["jobs"]!=q.jobs_from_preflight(data,questions):
        raise io.AuditError("unaligned or incomplete release job list")


def read_block(root, number, *, source=False):
    return replication.read_frozen_block(root,number,validate,"release.jsonl",source)


def run_shard(data, output, *, commit=lambda:None, loader=replication.previous.load_model, deadline=None,
              clock=q.time.monotonic, units_root=None):
    validate(data)
    return replication.execute_block(data, output, commit=commit, loader=loader, deadline=deadline,
                                     clock=clock, units_root=units_root)


def audit(data, units, tok):
    validate(data)
    return replication.audit_block(data,units,tok)


def prepare(root, writer_study, tokenizer, instruction):
    from scripts.analyze_qasper_replication import verified_block
    prior=io.read(writer_study/"manifest.json")
    if prior["manifest_sha256"]!=WRITER_STUDY or not instruction.strip():
        raise io.AuditError("fixed writer study and separate execution instruction required")
    for module in ("checked_paper_memory","memory","notebook_check","paper_memory","transformers_model"):
        name=f"game_memory/{module}.py"
        if io.sha(name)!=prior["source_files"][name]:
            raise io.AuditError("writer, tokenizer or model behavior changed since development")
    tok=q.runtime.cached_tokenizer(tokenizer)
    count=lambda s:len(tok.encode(s,add_special_tokens=False))
    tokenizer_files=replication.baseline.tokenizer_assets(tokenizer)
    # A fixed development block supplies fit, decoding, saving and GPU evidence. No QA scores enter preparation.
    dev,summaries,writes,_,_,timings=verified_block(writer_study,1,tok)
    if tokenizer_files!=dev["tokenizer_files"] or not writes:
        raise io.AuditError("actual GPU/tokenizer evidence required")
    per_kind={kind:sum(timings[s["job"]["unit_id"]] for s in summaries if s["job"]["kind"]==kind)
              /sum(s["job"]["kind"]==kind for s in summaries) for kind in ("writer","reader")}
    rows, groups=q.load_release(RELEASE)
    template=q.reader_template(PROMPTS)
    questions=[dict(id=x["_id"],input=x["input"],context_key=q.text_sha(x["context"])) for x in rows]
    contexts={}
    largest_reader=largest_writer=0
    for key,g in groups.items():
        text=g["context"]
        chunks=q.paper.chunk_text(text,2048,count)
        contexts[key]=dict(**g,chunks=chunks,source_tokens=count(text),tail=q.recent_tail(text,count,2048))
        for chunk in chunks:
            for cls in replication.writer.AUTO_WRITERS.values():
                n=q.paper.prompt_tokens(tok,cls()._messages(cls().empty(),chunk,2048))
                largest_writer=max(largest_writer,n+2048+3*LIMITS.writer_output_tokens+1024)
        for i in g["row_indices"]:
            n=q.paper.prompt_tokens(tok,q.reader_messages(template,text,questions[i]["input"]))
            largest_reader=max(largest_reader,n+LIMITS.reader_output_tokens)
    if max(largest_writer,largest_reader)>LIMITS.context_tokens:
        raise io.AuditError("complete benchmark preflight exceeds serving context")
    cost={k:2*len(g["chunks"])*per_kind["writer"]+5*len(g["row_indices"])*per_kind["reader"] for k,g in contexts.items()}
    blocks=[{} for _ in range(replication.BLOCKS)]
    loads=[0.0]*len(blocks)
    for key in sorted(contexts,key=lambda k:(-cost[k],k)):
        i=min(range(len(loads)),key=lambda j:(loads[j],j))
        blocks[i][key]=contexts[key]
        loads[i]+=cost[key]
    chunks=sum(len(g["chunks"]) for g in contexts.values())
    if (len(rows),len(contexts),chunks)!=(200,148,447):
        raise io.AuditError("released question, context or chunk coverage differs")
    root.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(RELEASE,root/"release.jsonl")
    sources=q._source_files()+["scripts/analyze_qasper_replication.py"]
    with zipfile.ZipFile(root/"source.zip","x",zipfile.ZIP_DEFLATED) as archive:
        for name in sources:
            archive.write(name)
    master=dict(version=VERSION,settings=settings(),sample_sha256=q.DATA_SHA,
        writer_study=WRITER_STUDY,source_files={p:io.sha(p) for p in sources},source_zip_sha256=io.sha(root/"source.zip"),
        authorization=instruction,blocks=[],contexts=148,questions=200,writer_updates=2*chunks,readers=1000,
        total_allocation_seconds=BLOCK_SECONDS*len(blocks),
        development_gate=dict(block="block-01",audited_units=len(summaries),actual_gpu=q.GPU,
            stored_max=max(w["stored_tokens"] for w in writes),observed_unit_seconds=per_kind,
            projected_aggregate_unit_seconds=sum(cost.values()),max_reader_bound=largest_reader,max_writer_bound=largest_writer),
        uncertainty="10000 paired bootstrap resamples of exact contexts, question weighted, seed 0. Historical public benchmark previously examined; report separately from 40 fresh training articles.")
    namespace=VERSION+"/"+uuid.uuid4().hex
    for number,part in enumerate(blocks):
        block=root/f"block-{number:02}"
        block.mkdir()
        data=dict(version=VERSION,settings=settings(),namespace=f"{namespace}/{block.name}",
            data_sha256=q.DATA_SHA,writer_study=WRITER_STUDY,authorization=instruction,tokenizer_files=tokenizer_files,
            resource_limits=dict(total_gpu_seconds=BLOCK_SECONDS,development_gpu_seconds=BLOCK_SECONDS),
            template=template,contexts=part,questions=questions)
        # JSON files are saved with sorted keys. Use that same order when scheduling and replaying.
        data["contexts"]=dict(sorted(part.items()))
        data["jobs"]=q.jobs_from_preflight(data,questions)
        validate(data)
        io.save(block/"inputs.json",data)
        master["blocks"].append(dict(name=block.name,input_sha256=io.sha(block/"inputs.json"),
            context_keys=sorted(part),job_counts=dict(Counter(j["kind"] for j in data["jobs"]))))
    master["manifest_sha256"]=io.digest(master)
    io.save(root/"manifest.json",master)
    return master


def report(root, tokenizer, output):
    from scripts.analyze_qasper_replication import verified_block,rescore_upstream
    rows,groups=q.load_release(root/"release.jsonl")
    tok=q.runtime.cached_tokenizer(tokenizer)
    questions=[dict(id=row["_id"],input=row["input"],context_key=q.text_sha(row["context"])) for row in rows]
    count=lambda text:len(tok.encode(text,add_special_tokens=False))
    contexts, summaries, writes, responses, allocations, timings = {}, [], [], [], [], {}
    for i in range(replication.BLOCKS):
        data, ss, ws, rs, expenses, times=verified_block(root,i,tok,protocol=sys.modules[__name__])
        if data["questions"]!=questions or data["template"]!=q.reader_template(PROMPTS):
            raise io.AuditError("questions or reader template differ from the released bytes")
        for key,group in data["contexts"].items():
            original=groups[key]
            source=original["context"]
            if (group["context"]!=source or group["row_indices"]!=original["row_indices"]
                    or group["chunks"]!=q.paper.chunk_text(source,2048,count)
                    or group["source_tokens"]!=count(source) or group["tail"]!=q.recent_tail(source,count,2048)):
                raise io.AuditError("released source, chunking or suffix differs")
        if contexts.keys() & data["contexts"].keys() or times.keys() & timings.keys():
            raise io.AuditError("release partitions overlap")
        contexts.update(data["contexts"]); summaries.extend(ss); writes.extend(ws); responses.extend(rs)
        allocations.extend(expenses); timings.update(times)
    if set(contexts)!=set(groups) or len(summaries)!=1894 or len(writes)!=894:
        raise io.AuditError("incomplete full release")
    verified=dict(version=VERSION,contexts=contexts)
    result=q._report_audited_release(verified,rows,groups,(summaries,writes,responses),output,real=True)
    all_predictions={row["_id"]:{} for row in rows}
    for summary in summaries:
        j=summary["job"]
        if j["kind"]=="reader":
            i=j["question_index"]; arm=j["condition"]
            all_predictions[rows[i]["_id"]][arm]=dict(prediction=summary["answer"],**result["rows"][i]["scores"][arm])
    io.save(output/"upstream-replay.json",rescore_upstream(all_predictions,{r["_id"]:r for r in rows}))
    io.save(output/"complete-chains.json",writes)
    io.save(output/"run-accounting.json",dict(allocations=allocations,unit_seconds=sum(timings.values()),
        max_stored_tokens=max(w["stored_tokens"] for w in writes),manifest_sha256=io.read(root/"manifest.json")["manifest_sha256"]))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prepare","run","run-block","report"))
    parser.add_argument("root",type=Path)
    parser.add_argument("--tokenizer",type=Path)
    parser.add_argument("--writer-study",type=Path)
    parser.add_argument("--instruction")
    parser.add_argument("--block",type=int)
    args=parser.parse_args()
    if args.action=="prepare":
        print(prepare(args.root,args.writer_study,args.tokenizer,args.instruction)["manifest_sha256"])
    elif args.action=="run":
        replication.run_all(args.root.resolve(),"game_memory.qasper_release_v4")
    elif args.action=="run-block":
        replication.run_block(args.root.resolve(),args.block,read=read_block,development=False)
    else:
        print(report(args.root,args.tokenizer,args.root/"report")["metrics"])


if __name__=="__main__":
    main()
