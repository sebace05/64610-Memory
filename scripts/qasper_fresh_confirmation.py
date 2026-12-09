"""Paper-disjoint development confirmation of memory and reader interventions."""
from collections import Counter
from hashlib import sha256
import re

from game_memory import checked_paper_memory as checked
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import paper_memory as memory
from scripts import qasper_all_questions as run
from scripts import qasper_notebook_diagnosis as diag
from scripts import qasper_writer_reliability as study


ROOT=run.ROOT
F=ROOT/"fresh-selection.json"
FW=ROOT/"qasper-allq-fresh-aware-r01"
FB=ROOT/"qasper-allq-fresh-blind-r01"
FC=ROOT/"qasper-allq-fresh-controls-r01"


def select(destination=F, *, additional_papers=(), per_stratum=4, order_prefix="qasper-fresh-diagnostic-v1"):
    inventory,native,_,pool=run.frozen_inputs()
    reserved=io.read("artifacts/qasper-writer-reliability/reserved-scrolls-qasper-test.json")
    protected={qid for ids in reserved["papers"].values() for qid in ids}
    history=set(pool)|set(run.sample.EXCLUDED)
    previous=io.read("data/paper-memory-v1/papers.json")
    history.update(re.findall(r"\d{4}\.\d{4,5}",str(previous)))
    released=q.load_release("data/longbench-qasper-memory-a10-v1/qasper.jsonl",real=True)[0]
    comparison=[dict(normalized_context=run.sample.normalized(r["context"])) for r in released]
    comparison.extend(dict(normalized_context=run.sample.normalized(p["context"])) for p in pool.values())
    official_prior=io.read(study.STUDY/"private-sample.json")["overlap_checks"]["excluded_ids"]
    history.update(official_prior)
    for pid in additional_papers:
        source, _ = run.sample.render_article(native[pid])
        comparison.append(dict(normalized_context=run.sample.normalized(source)))
        protected.update(q["question_id"] for q in native[pid]["qas"])
        history.add(pid)
    count=study.token_counter(); chosen={};sizes=Counter()
    ordered=sorted(native,key=lambda p:sha256((order_prefix+"/"+p).encode()).digest())
    for pid in ordered:
        if pid in history:continue
        a=native[pid];ids={r["question_id"] for r in a["qas"]}
        if len(ids) != len(a["qas"]) or not 2<=len(ids)<=12 or ids & protected:continue
        if len({r["question"].strip() for r in a["qas"]})!=len(ids):continue
        source,ps=run.sample.render_article(a);n=count(source)
        stratum=next((f"{lo}-{hi}" for lo,hi,_ in run.sample.STRATA if lo<=n<=hi),None)
        if not stratum or sizes[stratum]>=per_stratum or run.sample.overlap(pid,a,ps,comparison,history):continue
        chosen[pid]=dict(stratum=stratum,source_sha256=q.text_sha(source),source_tokens=n,
                         qids=sorted(ids,key=lambda x:sha256(("fresh-question-order/"+pid+"/"+x).encode()).digest()))
        comparison.append(dict(normalized_context=run.sample.normalized(source)))
        sizes[stratum]+=1
        if len(chosen)==per_stratum*len(run.sample.STRATA):break
    if len(chosen)!=per_stratum*len(run.sample.STRATA):raise io.AuditError("fresh cohort shortage")
    io.save(destination,dict(utc=study.now(),papers=chosen,strata=dict(sizes),order_prefix=order_prefix,
        rule=f"First {per_stratum} per original length stratum in SHA256 paper order. Original train, 2-12 distinct questions, exclusions for previous papers and protected question IDs and released/development titles/body anchors. Selection independent of answers and model predictions."))


def prepare():
    if not F.exists():select()
    selection=io.read(F)["papers"];native=run.sample.load_training(run.TRAINING);count=study.token_counter()
    block=io.read(study.STUDY/"block-03/inputs.json")
    papers={};controls=[]
    works={}
    for pid,r in selection.items():
        article=native[pid];source,pars=run.sample.render_article(article)
        assert q.text_sha(source)==r["source_sha256"]
        chunks=memory.chunk_text(source,2048,count);indices={x["question_id"]:x for x in article["qas"]}
        ranges=[];rows={}
        for qid in r["qids"]:
            question=indices[qid];rr=diag.source_locations(source,pars,question);ranges.extend(rr)
            refs,kind=diag.reference_answers(question)
            rows[qid]=dict(question=question["question"],refs=refs,kind=kind,ranges=rr,anchor=False,
                         source_status="unanswerable" if kind=="unanswerable" else "answerable" if rr else "limited",
                         qualification="",single=diag.source_packet(source,rr,count))
        questions=[x["question"] for x in rows.values()]
        contexts=dict(oracle=diag.source_packet(source,ranges,count),recent=q.recent_tail(source,count,2048)["text"],
                      lexical=diag.extract_memory(chunks,questions,count))
        works[pid]=dict(context=source,chunks=chunks,source_tokens=count(source),tails={},writer_questions=questions)
        for qid,row in rows.items():
            for arm,ctx in {**contexts,"single":row["single"]}.items():
                controls.append(dict(unit_id=f"{pid}-{arm}-{qid[:10]}",id=qid,paper=pid,arm=arm,
                                     context=ctx,question=row["question"]))
        papers[pid]=dict(questions=rows,contexts=contexts,stratum=r["stratum"])
    for root,ver in [(FW,run.aware.ALL_VERSION),(FB,checked.AUTO_PROMPT_VERSION)]:
        shards=run.new_shards(root,"fresh_development_complete_chains_v1",block,n=4)
        for shard in shards:shard["settings"]["writer_prompt"]=ver
        for pid,g in sorted(works.items(),key=lambda item:(-len(item[1]["chunks"]),item[0])):
            sh=min(shards,key=lambda s:len(s["jobs"]));group=g.copy()
            if ver==checked.AUTO_PROMPT_VERSION:group.pop("writer_questions")
            sh["contexts"][pid]=group; rows=papers[pid]["questions"];first=len(sh["questions"])
            sh["questions"].extend(dict(id=qid,input=row["question"],context_key=pid) for qid,row in rows.items())
            for fmt in run.FORMATS:
                for i in range(len(group["chunks"])):
                    sh["jobs"].append(dict(kind="writer",unit_id=f"{pid}-{fmt}-w{i:03d}",context_key=pid,format=fmt,chunk_index=i))
                for i,qid in enumerate(rows):
                    sh["jobs"].append(dict(kind="reader",unit_id=f"{pid}-{fmt}-r{i:02d}",context_key=pid,condition=fmt,
                                           question_index=first+i,id=qid))
        run.freeze(root,shards,{"selection":io.sha(F)},dict(selection=io.sha(F),role="Fresh, paper-disjoint confirmation."))
    run.prepare_fixed(FC,controls,protocol=dict(selection=io.sha(F),role="Fixed development controls."),shards=4)
    io.save(FC/"evaluation-only.json",dict(papers=papers,cache={}))


if __name__=="__main__":prepare()
