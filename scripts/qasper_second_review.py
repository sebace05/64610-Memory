"""Independent masked sample for a second evidence and answer reading."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import zipfile

from game_memory import evaluation_io as io
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_grounded_review as gr
from scripts.qasper_notebook_diagnosis import terms


DEST=gr.ROOT/"independent-review"


def available_notes(root,prefix):
    notes={}
    for origin in [root,*sorted(root.parent.glob(root.name+"-place*"))]:
        for f in sorted(origin.glob("raw/*/units.zip")):
            status=io.read(f.parent/"status.json")
            if not status["complete"]:continue
            batch=io.read(origin/"packet"/("shard-"+f.parent.name+".json"))
            with zipfile.ZipFile(f) as archive:
                for job in batch["jobs"]:
                    if job["kind"]!="writer" or job["chunk_index"]!=len(batch["contexts"][job["context_key"]]["chunks"])-1:continue
                    s=json.loads(archive.read("units/"+job["unit_id"]+"/summary.json"))
                    notes[job["context_key"],prefix+job["format"]]=s["state"]
    return notes


def prepare():
    DEST.mkdir(exist_ok=True)
    for label,writer,control,blind in (("D",gr.W,gr.C,None),("F",fresh.FW,fresh.FC,fresh.FB)):
        data=gr.evidence_data() if not blind else io.read(control/"evaluation-only.json")
        papers=data["papers"];notes=available_notes(writer,"all_")
        if blind:notes.update(available_notes(blind,"blind_"))
        sorted_ids=gr.order("double-review-paper-v1/"+label,list(papers))
        arms=list(gr.ARMS)+["rank_blind_prose","rank_all_json"]
        for i,pid in enumerate(sorted_ids):
            p=papers[pid];arm=arms[i%len(arms)];base=arm.removeprefix("rank_")
            note=notes.get((pid,base),p["contexts"].get(base))
            if note is None:continue
            candidates=[qid for qid,v in p["questions"].items() if not v["anchor"]] or list(p["questions"])
            qid=gr.order("double-review-q-v1/"+pid,candidates)[0]
            r=p["questions"][qid]
            if arm.startswith("rank_"):note=gr.ranked(note,base.split("_")[-1],r["question"])
            key=label+f"{i+1:02d}"
            public=dict(question=r["question"],refs=r["refs"],qualification=r["qualification"],note=note,
                        source_evidence=r["single"],source_status=r["source_status"])
            for sub,val in [("packets",public),("key",dict(paper=pid,qid=qid,arm=arm))]:
                folder=DEST/sub;folder.mkdir(exist_ok=True);f=folder/(key+".json")
                if f.exists():
                    assert io.read(f)==val
                else:io.save(f,val)


def highlight(note,question,refs):
    def leaves(v,path=""):
        if isinstance(v,dict):
            for k,val in v.items():yield from leaves(val,path+" "+k)
        elif isinstance(v,list):
            for val in v:yield from leaves(val,path)
        else:yield path+" "+str(v)
    if note.lstrip().startswith("{"):
        rows=list(leaves(json.loads(note)))
    else:
        rows=[x.strip() for x in re.split(r"\n|(?<=[.!?])\s+",note) if x.strip()]
    keys=terms(question); clue=terms(" ".join(refs))
    ranks=sorted(enumerate(rows),key=lambda x:(-len(terms(x[1])&clue)*3-len(terms(x[1])&keys),x[0]))
    return " | ".join(t for _,t in ranks[:5])


def seal():
    covered=sorted((DEST/"evidence").glob("*.json"))
    assert len(covered)==52 and {p.stem for p in covered}=={p.stem for p in (DEST/"packets").glob("*.json")}
    for f in covered:
        assert io.read(f)["packet_sha256"]==io.sha(DEST/"packets"/f.name)
    dest=DEST/"sealed.json"
    if not dest.exists():
        io.save(dest,dict(utc=gr.study.now(),reviewer="Codex, separate masked sample",evidence={f.stem:io.sha(f) for f in covered}))


def reveal(label):
    seal=io.read(DEST/"sealed.json")
    is_fresh=label=="F"
    stem="qasper-allq-"+("fresh-" if is_fresh else "")
    support=gr.ROOT/(stem+"support-r01")
    assert (support/"sealed.json").is_file()
    bundle=io.read(fresh.FC/"evaluation-only.json") if is_fresh else gr.evidence_data()
    predicted=gr.predictions(fresh.FW if is_fresh else gr.W,fresh.FC if is_fresh else gr.C,
        [gr.ROOT/(stem+"ranked-r01")],bundle,fresh.FB if is_fresh else None)
    folder=DEST/"predictions";folder.mkdir(exist_ok=True)
    for tag in sorted(seal["evidence"]):
        if not tag.startswith(label):continue
        k=io.read(DEST/"key"/(tag+".json"))
        data={"prediction":predicted[k["paper"],k["qid"],k["arm"]]}
        f=folder/(tag+".json")
        if f.exists():assert io.read(f)==data
        else:io.save(f,data)


def compare():
    records=[]
    for label,sub in (("D","report"),("F","fresh-report")):
        rows={(r["paper"],r["id"],r["arm"]):r for r in io.read(gr.ROOT/sub/"observations.json")}
        for f in sorted((DEST/"key").glob(label+"*.json")):
            k=io.read(f);r=rows[k["paper"],k["qid"],k["arm"]]
            evidence=io.read(DEST/"evidence"/f.name)["grade"]
            answer=io.read(DEST/"answers"/f.name)["grade"]
            assert io.read(DEST/"predictions"/f.name)["prediction"]==r["prediction"]
            records.append(dict(tag=f.stem,cohort=label,**k,main_evidence=r["support"],second_evidence=evidence,
                                main_answer=r["grade"],second_answer=answer))
    assert len(records)==52
    dest=DEST/"comparison.json"
    if not dest.exists():io.save(dest,records)


if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="prepare":prepare()
    elif mode=="seal":seal()
    elif mode=="reveal":reveal(sys.argv[2])
    elif mode=="compare":compare()
    elif mode in ("show","full","answers"):
        for tag in sys.argv[2:]:
            f=DEST/"packets"/(tag+".json")
            if not f.exists():continue
            v=io.read(f);print("\n",tag,v["question"],v["refs"],v["qualification"])
            if mode=="answers":print(io.read(DEST/"predictions"/(tag+".json"))["prediction"]);continue
            print(v["note"] if mode=="full" else highlight(v["note"],v["question"],v["refs"])[:820])
    elif mode=="record":
        folder=DEST/sys.argv[2];folder.mkdir(exist_ok=True)
        for tag,grade in json.loads(sys.argv[3]).items():
            assert grade in ("SPI" if sys.argv[2]=="evidence" else "CPWA") and len(grade)==1
            io.save(folder/(tag+".json"),dict(grade=grade,packet_sha256=io.sha(DEST/"packets"/(tag+".json"))))
