"""Matched evidence additions, distractor additions and isolation of sufficient v4 note lines."""
from collections import Counter
import json
import re

from game_memory import evaluation_io as io
from scripts import qasper_all_questions as run
from scripts import qasper_grounded_review as review
from scripts import qasper_notebook_diagnosis as diag
from scripts import qasper_writer_reliability as study


SENTENCES = {
    "4519afe9":(7,8), "d9c26c1b":(0,), "46ee1cbb":(3,), "4f12b41b":(3,4),
    "482b4cc7":(1,), "aceac4ad":(1,2), "3685bf24":(1,), "f37026f5":(2,),
    "aaec9848":(7,8), "8c0e8a31":(0,), "cdf65116":(0,), "df934aa1":(3,),
    "534f69c8":(1,), "12eba159":(4,), "226ae469":(2,), "2e3265d8":(0,),
    "00d6228b":(0,), "bfa3776c":(0,), "ee876084":(0,), "f0e8f045":(2,),
    "a88a454a":(3,), "4cc5ba40":(1,), "66bf0d61":(1,),
}
NOTE_CUES = {
    "21c104d1":r"\bPAR\b|phoneme.*accuracy", "102a0439":r"BTEC|KFTT|ASPEC",
    "2efdcebe":r"input LSTM|inference LSTM|input.*inference|two.*LSTM",
    "33ccbc40":r"4[.,][58]\s*(?:M|million)|50.?k", "b69ffec1":r"Tencent|Qin et al",
    "c30c3e0f":r"BiDAF|DocQA|self.attention", "090f2b94":r"retrieval|\bIR\b",
    "4b0ba460":r"similarity|distance|clustering|universal sentence encoder",
    "16f33de9":r"21,?093|reference corpus", "8c981f8b":r"DMII|suffix.*rule",
    "08a5f8d3":r"named.entit|entity.*(?:embed|integrat|feature)|(?:integrat|clinical).*entit",
    "bd78483a":r"QANet|BERT.base", "f0e8f045":r"reasoning|irony",
    "f74eaee7":r"per (?:verb|predicate)|coverage|PropBank", "70797f66":r"SRCC|Spearman",
    "2c88b46c":r"BIBREF3|1.layer CNN|baseline.*CNN", "0a82534e":r"2,?000",
    "5f0bb32d":r"simulator|data generated|dialogue outlines",
    "af1439c6":r"RoBERTa|77[.]0", "6090d318":r"Frege|meaning.*context|holis",
    "86a93a2d":r"Frege|holis|meaning.*context", "a08b5018":r"neutral.*(?:error|mislab)|(?:error|mislab).*neutral",
}


def sentences(text):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+",text) if x.strip()]


def isolate(note,fmt,pattern):
    match=lambda s:re.search(pattern,s,re.I) is not None
    if fmt=="prose":
        return "\n".join(line for line in note.splitlines() if match(line))
    obj=json.loads(note)
    kept={k:v for k,v in obj.items() if match(k+" "+json.dumps(v,ensure_ascii=False))}
    return json.dumps(kept,ensure_ascii=False,sort_keys=True,separators=(",",":")) if kept else ""


def append(note,fmt,statement):
    if fmt=="prose":
        return note+"\n- "+statement
    obj=json.loads(note)
    key="supplement"
    if key in obj:raise ValueError("addition would overwrite existing evidence")
    obj[key]=statement
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))


def prepare():
    inventory,native,_,pool=run.frozen_inputs()
    d=review.evidence_data()
    old=io.read(run.PRIOR/"report/semantic-answers.json")["rows"]
    count=study.token_counter()
    items=[];cases=[]
    for row in old:
        if row["arm"]!="blind" or row["grade"]=="C" or row["source"]!="sufficient":
            continue
        pid,qid,fmt=row["article"],row["qid"],row["format"]
        short=qid[:8]; p=d["papers"][pid];question=p["questions"][qid];note=p["contexts"]["blind_"+fmt]
        ps=run.sample.render_article(native[pid])[1]
        def add(label,ctx):
            assert 0<count(ctx)<=2048
            items.append(dict(unit_id=f"{pid}-{fmt}-{short}-{label}",id=qid,paper=pid,arm=label+"_"+fmt,
                              question=question["question"],context=ctx))
        case=dict(paper=pid,id=qid,format=fmt,old_grade=row["grade"],old_support=row["support"])
        if row["support"]=="sufficient":
            selected=isolate(note,fmt,NOTE_CUES[short])
            if not selected or selected==note: raise ValueError(f"review isolation {short} {fmt}")
            add("isolate",selected);case["selected_note"]=selected
        else:
            if short=="58ad7e8f":
                line=sentences(ps[17]["text"])[0]
            else:
                choices=sentences(question["single"])
                line=" ".join(choices[i] for i in SENTENCES[short])
            relevant=append(note,fmt,line)
            assert line in pool[pid]["context"]
            forbidden=diag.terms(question["question"]+" "+" ".join(question["refs"])+" "+line)
            candidates=[]
            for para in ps:
                if line in para["text"] or para["text"] in question["single"]:continue
                for other in sentences(para["text"]):
                    if len(other)<24 or other in question["single"] or other in note:continue
                    # Prefer unrelated sentences of matched length, with no shared response tokens or numbers.
                    overlap=len(diag.terms(other)&forbidden)
                    mismatch=abs(count(other)-count(line))
                    candidates.append((mismatch+3*overlap,overlap,mismatch,other))
            sham=min(candidates)[-1]
            add("evidence",relevant);add("sham",append(note,fmt,sham))
            case.update(evidence=line,sham=sham,source_tokens=count(line),sham_tokens=count(sham))
        cases.append(case)
    assert len(cases)==63 and Counter(x["arm"].split("_")[0] for x in items)=={"evidence":33,"sham":33,"isolate":30}
    # The filtered tweet count is an annotation error. Add the verified labeled count before viewing predictions.
    pid="1909.00338";p=d["papers"][pid];para=run.sample.render_article(native[pid])[1][17]["text"]
    correct=p["contexts"]["oracle"]
    if para not in correct:
        ranges=[tuple(pair) for r in p["questions"].values() for pair in r["ranges"]]
        src=pool[pid]["context"];start=src.index(para)
        correct=diag.source_packet(src,[*ranges,(start,start+len(para))],count)
        for qid,r in p["questions"].items():
            items.append(dict(unit_id=f"source-amend-{qid[:10]}",id=qid,paper=pid,arm="oracle",supersedes=True,
                              question=r["question"],context=correct))
    run.prepare_fixed(review.D,items,protocol=dict(sample="All 63 source-answerable misses in the earlier blinded v4 semantic review. Cases and target lines chosen before viewing new answers.",
          conditions="33 same-position source/sham pairs and 30 isolated existing note selections. Source-only answers are in the main controls.",
          amendment="Correct shared-source evidence for the known labeled vs filtered tweet-count annotation error. Preserve all earlier outputs."))
    io.save(review.D/"cases.json",cases)
    io.save(run.ROOT/"verified-source-amendment.json",dict(reason="Include paragraph 17 with the actual labeled count.",contexts={pid:correct}))


if __name__=="__main__":prepare()
