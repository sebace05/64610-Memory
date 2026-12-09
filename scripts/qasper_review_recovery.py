"""Re-assess each item of an invalid multi-item judgment separately, preserving every original response."""
import sys
import time
from pathlib import Path
from game_memory import evaluation_io as io
from scripts import qasper_all_questions as run
from scripts import qasper_grounded_review as gr
from scripts import qasper_shard_recovery as shards

OPTIONS={
    "support": {"SUFFICIENT":"S","PARTIAL":"P","ABSENT":"I"},
    "answer": {"CORRECT":"C","PARTIAL":"P","WRONG":"W","ABSTAINS":"A"},
}
TEMPLATES={
    "support": """You are grading one notebook for one scientific question. The source reference describes the answer. Assign SUFFICIENT if the notebook gives all necessary facts, with correct roles and qualifiers. Accept paraphrases. Assign PARTIAL for incomplete, ambiguous or conflicting information, and ABSENT for missing evidence. For an unanswerable question use ABSENT unless the notebook establishes the limitation.

NOTEBOOK
{context}

QUESTION TO ASSESS AND REFERENCE
{input}

What is the evidence grade? Respond with just one word: SUFFICIENT, PARTIAL, or ABSENT.""",
    "answer": """Grade one response to a scientific question using the reference, source excerpt and any qualification. CORRECT means fully source-correct, including equivalent wording or a valid alternative reading. PARTIAL means substantively incomplete or includes misleading details. WRONG means incorrect or unsupported. ABSTAINS means the response explicitly says the requested information is unavailable, whether or not that abstention was appropriate. Yes and no can be substantive answers.

QUESTION, REFERENCE AND SOURCE
{context}

RESPONSE TO ASSESS
{input}

What is the response grade? Respond with just one word: CORRECT, PARTIAL, WRONG, or ABSTAINS.""",
}


def recovery(parent,kind):
    while not (parent/"malformed.json").exists():
        if (parent/"sealed.json").exists():return
        time.sleep(3)
    bad=io.read(parent/"malformed.json"); root=parent.parent/(parent.name+"-individual")
    if not (root/"plan.json").exists():
        original={}
        for shard in sorted((parent/"packet").glob("shard-*.json")):
            original.update({j["unit_id"]:j for j in io.read(shard)["jobs"] if j["unit_id"] in bad})
        assert original.keys()==bad.keys()
        items=[]; keys={}
        for unit,record in bad.items():
            job=original[unit];key=record["key"]
            if kind=="support":
                # Strip the enumeration the original renderer added; preserve reference and qualification.
                import re
                fields=re.split(r"(?:^|\n\n)\d+\. ",job["question"])[1:]
                assert len(fields)==len(key["qids"])
            else:
                fields=key["responses"]
            keys[unit]=[]
            for i,item in enumerate(fields):
                uid=f"x-{unit}-{i:02d}";keys[unit].append(uid)
                items.append(dict(unit_id=uid,id=uid,context=job["context"],question=item))
        run.prepare_fixed(root,items,template=TEMPLATES[kind],
            stage="individual_"+kind+"_review_v1",protocol=dict(original_bad_sha256=io.sha(parent/"malformed.json"),
                 rule="Only nonconforming judgments are repeated. Each item receives a separate single-word assessment."))
        io.save(root/"key.json",keys)
    shards.run_stage(root)
    grades={}; ambiguous={}; options=OPTIONS[kind]
    for job,row in gr.completed(root):
        value=row["answer"].strip().rstrip(".").upper()
        if value in options:grades[job["unit_id"]]=options[value]
        else:ambiguous[job["unit_id"]]=row["answer"]
    if ambiguous:
        if not (root/"malformed.json").exists():io.save(root/"malformed.json",ambiguous)
        while not (root/"reviewed-corrections.json").exists():time.sleep(3)
        fixes=io.read(root/"reviewed-corrections.json")
        if fixes.keys()!=ambiguous.keys() or any(v not in options.values() for v in fixes.values()):raise io.AuditError("incomplete individual labels")
        grades.update(fixes)
    combined={k:"".join(grades[uid] for uid in uids) for k,uids in io.read(root/"key.json").items()}
    dest=parent/"reviewed-corrections.json"
    if dest.exists():assert io.read(dest)==combined
    else:io.save(dest,combined)


if __name__=="__main__":recovery(Path(sys.argv[1]),sys.argv[2])
