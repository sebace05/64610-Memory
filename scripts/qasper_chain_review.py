"""Review each intermediate notebook for the missing fact on the 33 source-answerable intervention cases."""
import importlib.util
import json
from pathlib import Path
import re
import sys
from game_memory import evaluation_io as io
from scripts import qasper_grounded_review as gr
from scripts import qasper_writer_reliability as study

DEST=gr.ROOT/"chain-review"


def inventory(arm):
    cases=[row for row in io.read(gr.D/"cases.json") if row["old_support"]!="sufficient"]
    data=io.read(study.STUDY/"private-sample.json")["eligible_pool"]
    packet=gr.evidence_data()["papers"]
    if arm=="blind":
        steps={(row["article_id"],row["format"]):row["steps"] for row in io.read(study.STUDY/"report/chains.json")}
    else:
        steps={}
        for j,s in gr.completed(gr.W,only_writers=True):
            group=steps.setdefault((j["context_key"],j["format"]),[])
            assert len(group)==j["chunk_index"]
            group.append(dict(state=s["state"],tokens=s["stored_tokens"]))
    spec=importlib.util.spec_from_file_location("archive_review_material",gr.run.PRIOR.parent/"review_cases.py")
    lookup=importlib.util.module_from_spec(spec);spec.loader.exec_module(lookup)
    result=[]
    for row in cases:
        pid,qid,fmt=row["paper"],row["id"],row["format"];info=data[pid]
        anchor={q["id"]:q for q in info["questions"]}
        pat=lookup.SEARCH[lookup.IDS.index(pid)][sorted(anchor).index(qid)]
        result.append(dict(paper=pid,qid=qid,format=fmt,question=anchor[qid]["input"],ref=packet[pid]["questions"][qid]["refs"],
            qualifying_source=packet[pid]["questions"][qid]["qualification"],source_steps=anchor[qid]["evidence"]["chunk_indices"],
            source_sentence=row["evidence"],pattern=pat,states=steps[pid,fmt]))
    return result,lookup


def main():
    mode,arm,*args=sys.argv[1:];cases,lookup=inventory(arm)
    if mode=="record":
        dest=DEST/arm;dest.mkdir(parents=True,exist_ok=True)
        for key,codes in json.loads(args[0]).items():
            case=cases[int(key)-1]
            assert len(codes)==len(case["states"]) and set(codes)<=set("SPI")
            io.save(dest/f"{int(key):02d}.json",dict(paper=case["paper"],qid=case["qid"],format=case["format"],source_steps=case["source_steps"],
                ratings=codes,tokens=[s["tokens"] for s in case["states"]],
                state_hashes=[gr.q.text_sha(s["state"]) for s in case["states"]]))
        return
    for key in args:
        case=cases[int(key)-1];print(key,case["question"],case["ref"],case["qualifying_source"],"source",case["source_steps"])
        for i,s in enumerate(case["states"]):
            units=lookup.units(s["state"],case["format"]); relevant=[u for u in units if re.search(case["pattern"],u,re.I)]
            if mode=="full":print(i,s["state"]);continue
            text=" | ".join(relevant)
            if len(text)>430:text=text[:290]+" … "+text[-125:]
            print(i,s["tokens"],text or "∅")


if __name__=="__main__":main()
