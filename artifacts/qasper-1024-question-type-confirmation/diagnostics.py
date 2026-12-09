"""Prespecify native-study cases and seal evidence labels before showing answers."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory.qasper_reader_budget_report import error_summary, read_judgments
from screen import ROOT, VERSION

PACKET = ROOT/"packet"
PLAN = ROOT/"diagnostic-plan.json"
DEST = ROOT/"diagnostics"
FORMATS = ("prose", "json")
BUDGET = 1024


def prespecify():
    public = io.read(PACKET/"public.json")
    strata = defaultdict(list)
    for p, row in public["papers"].items():
        strata[row["stratum"]].append(p)
    chosen = {s: sorted(papers, key=lambda p:io.digest([VERSION,"chain-review",p]))[:2]
              for s,papers in sorted(strata.items())}
    questions = {p: [row["id"] for row in public["questions"][p]]
                 for papers in chosen.values() for p in papers}
    plan = dict(study_manifest_sha256=io.sha(PACKET/"manifest.json"),papers_by_stratum=chosen,
                questions=questions, selection="Two hash-ordered papers by length band where available; both questions.",
                evidence_rule="Sufficient means all required relations, quantities and qualifiers are recoverable. Accept paraphrase.")
    io.save(PLAN, plan)
    print(len(questions), "papers;", sum(map(len,questions.values())), "questions selected before reader outputs")


def verified_chain(units, job_scope, paper, fmt, predicted_note_sha):
    first = dict(kind="writer",context_key=paper,format=fmt)
    predecessor = q.text_sha(q.initial_state(job_scope, first))
    states = []
    for i, chunk in enumerate(job_scope["contexts"][paper]["chunks"]):
        directory = units/f"w-{paper}-{fmt}-{i:03}"
        receipt = io.read(directory/"completion.json")
        if not receipt["complete"] or receipt["files"]["summary.json"] != io.sha(directory/"summary.json"):
            raise io.AuditError("diagnostic writer summary differs from its completion receipt")
        row = io.read(directory/"summary.json")
        job = row["job"]
        state = row["state"]
        if (job["context_key"]!=paper or job["format"]!=fmt or job["chunk_index"]!=i
                or row["predecessor_sha256"]!=predecessor or row["stored_tokens"]>BUDGET):
            raise io.AuditError("diagnostic writer chain order, predecessor or budget differs")
        predecessor = q.text_sha(state)
        states.append(state)
    if not states or predecessor != predicted_note_sha:
        raise io.AuditError("diagnostic final note differs from audited reader input")
    return states


def native_outputs():
    path = ROOT/"results.json"
    study = io.read(PACKET/"manifest.json")
    if (io.read(PLAN)["study_manifest_sha256"] != io.sha(PACKET/"manifest.json")
            or any(io.sha(PACKET/f)!=sha for f,sha in study["packet_hashes"].items())
            or io.read(ROOT/"question-type-results.json")["results_sha256"] != io.sha(path)):
        raise io.AuditError("diagnostics require unchanged frozen inputs and scored native results")
    rows = io.read(path)["fresh_predictions"]
    predictions={(r["paper"],r["id"],r["format"]):r for r in rows}
    public=io.read(PACKET/"public.json")
    expected={(p,r["id"],f) for p, questions in public["questions"].items() for r in questions for f in FORMATS}
    if len(predictions)!=len(rows) or set(predictions)!=expected:
        raise io.AuditError("native prediction coverage changed")
    return study, public, io.read(PACKET/"scoring.json"), predictions


def evidence():
    study, public, scoring, predictions = native_outputs()
    plan = io.read(PLAN)
    blocks = {p:i for i,b in enumerate(study["blocks"]) for p in b["papers"]}
    scope = dict(settings=dict(writer_prompt=study["writer_prompt"]),contexts=public["papers"])
    questions, cases, paths = {}, {}, []
    for p,qids in sorted(plan["questions"].items()):
        units = ROOT/f"{VERSION}-block-{blocks[p]:02d}"/"raw/units"
        for qid in qids:
            question = next(r for r in public["questions"][p] if r["id"]==qid)
            gold = next(r for r in scoring["fresh"][p] if r["id"]==qid)
            tag = io.digest(["budget-review-v1",p,qid])
            questions[tag] = dict(question=question["input"],aliases=gold["aliases"],
                                  source="".join(public["papers"][p]["chunks"]))
            for fmt in FORMATS:
                final = predictions[p,qid,fmt]["note_sha256"]
                sequence = verified_chain(units,scope,p,fmt,final)
                identifiers=[]
                for note in sequence:
                    ident=io.digest([tag,note])
                    identifiers.append(ident)
                    cases[ident]=dict(question_key=tag,context=note)
                paths.append(dict(paper=p,qid=qid,format=fmt,group=gold["group"],sequence=identifiers))
    DEST.mkdir(exist_ok=False)
    io.save(DEST/"evidence.json",dict(version="reader-budget-evidence-v1",questions=questions,cases=dict(sorted(cases.items()))))
    io.save(DEST/"paths.json",paths)


def answers():
    _, _, _, predictions = native_outputs()
    packet = io.read(DEST/"evidence.json")
    reviews = read_judgments(packet,DEST/"evidence-labels.json")
    cases, lookup = {}, []
    for path in io.read(DEST/"paths.json"):
        p,qid,f,seq=(path[k] for k in ("paper","qid","format","sequence"))
        state=packet["cases"][seq[-1]]
        answer=predictions[p,qid,f]["prediction"]
        tag=io.digest([seq[-1],answer])
        cases[tag]=dict(**state,answer=answer,reviewed_support=reviews["cases"][seq[-1]]["support"],
                        source_status=reviews["sources"][state["question_key"]]["status"])
        lookup.append(dict(**path,answer_review_id=tag))
    io.save(DEST/"answers.json",dict(version="reader-budget-answers-v1",sealed_evidence_sha256=io.digest(reviews),
                 questions=packet["questions"],cases=dict(sorted(cases.items()))))
    io.save(DEST/"answer-paths.json",lookup)


def classify_trace(states):
    if states[-1]=="sufficient":
        return "sufficient_at_end"
    if states[-1]=="ambiguous":
        return "ambiguous_final_state"
    if "sufficient" in states[:-1]:
        return "lost_after_capture"
    if "ambiguous" in states[:-1]:
        return "ambiguous_earlier_state"
    return "never_sufficient"


def summarize():
    _, public, scoring, predictions = native_outputs()
    ep = io.read(DEST/"evidence.json")
    ev = read_judgments(ep,DEST/"evidence-labels.json")
    ap = io.read(DEST/"answers.json")
    if ap["sealed_evidence_sha256"] != io.digest(ev):
        raise io.AuditError("evidence labels changed after predictions were released")
    ratings = read_judgments(ap,DEST/"answer-labels.json")
    refs = {(p,r["id"]):{**r,"question": next(x["input"] for x in public["questions"][p] if x["id"]==r["id"])}
            for p,rows in scoring["fresh"].items() for r in rows}
    paths, mapped, normalized, scores = {}, {}, {}, {}
    counts = defaultdict(Counter)
    for row in io.read(DEST/"answer-paths.json"):
        p,qid,f,seq = (row[k] for k in ("paper","qid","format","sequence"))
        k = (p,qid,"adapter",f,BUDGET)
        aid=row["answer_review_id"]
        answer=predictions[p,qid,f]["prediction"]
        if aid!=io.digest([seq[-1],answer]) or ap["cases"][aid]["answer"]!=answer:
            raise io.AuditError("reviewed answer differs from the verified reader output")
        paths[p,qid,f,BUDGET]=seq
        mapped[k]=aid
        normalized[k]={"answer":answer}
        scores[k]=q.grade(answer,refs[p,qid]["aliases"])["f1"]
        support=[ev["cases"][key]["support"] for key in seq]
        classification=classify_trace(support) if ap["cases"][aid]["source_status"]=="answerable" else "source_not_verified_sufficient"
        counts[f+"/"+row["group"]][classification]+=1
    derived=error_summary((None,None,refs,None,normalized),paths,ev,mapped,ratings,scores)
    derived["support_trajectories_by_format_and_type"]=counts
    derived["diagnostic_plan_sha256"]=io.sha(PLAN)
    io.save(DEST/"summary.json",derived)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prespecify","evidence","answers","summarize"))
    globals()[parser.parse_args().action]()
