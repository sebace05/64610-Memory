"""Paper-paired diagnostic outcomes from sealed evidence judgments and separately masked answers."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import sys

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory.qasper_pilot_report import paired_bootstrap
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_grounded_review as gr
from scripts import qasper_writer_reliability as study
from scripts.analyze_qasper_replication import rescore_upstream


GROUPS = {
    "blind":("blind_prose","blind_json"), "all":("all_prose","all_json"),
    "rank_blind":("rank_blind_prose","rank_blind_json"),"rank_all":("rank_all_prose","rank_all_json"),
    **{s:(s,) for s in (*gr.ARMS,*gr.RANKED,"single")},
}
CONTRASTS = (("all","blind"),("all","recent"),("blind","recent"),("lexical","all"),("oracle","all"),
             ("oracle","blind"),("rank_blind","blind"),("rank_all","all"),("all_prose","blind_prose"),
             ("all_json","blind_json"),("lexical","recent"))


def getgrades(root):
    results,bad=gr.unpack(root,"answer")
    if bad:
        if not (root/"malformed.json").exists():io.save(root/"malformed.json",bad)
        fixes=io.read(root/"reviewed-corrections.json") if (root/"reviewed-corrections.json").exists() else {}
        if set(fixes)!=set(bad):raise io.AuditError(f"{len(bad)} answer outputs require independent review")
        for k,v in fixes.items():results[k]=gr.decode(v,"CPWA",len(bad[k]["key"]["responses"]))
    return results


def score_rows(papers,support,answers,pred):
    sk=io.read(support/"key.json");sg=io.read(support/"sealed.json")["ratings"]
    ev={(s["paper"],qid,s["arm"]):value for uid,s in sk.items() for qid,value in zip(s["qids"],sg[uid],strict=True)}
    ak=io.read(answers/"key.json");ag=getgrades(answers)
    grades={(s["paper"],s["qid"],arm):g for uid,s in ak.items() for arms,g in zip(s["arms"],ag[uid],strict=True) for arm in arms}
    rows=[]
    for (pid,qid,arm),answer in sorted(pred.items()):
        row=papers[pid]["questions"][qid];support_grade=ev.get((pid,qid,arm));grade=grades[pid,qid,arm]
        # Unavailable source facts cannot be recovered by guessing a table entry. A qualified or explicit abstention is credited.
        unavailable=row["source_status"] in ("limited","unanswerable")
        grounded=(grade=="A" if unavailable else grade=="C" and support_grade=="S") if support_grade is not None else None
        rows.append(dict(paper=pid,id=qid,arm=arm,kind=row["kind"],anchor=row["anchor"],source=row["source_status"],
                 question=row["question"],prediction=answer,refs=row["refs"],support=support_grade,
                 grade=grade,grounded=grounded,correct=grade=="C" if not unavailable else grade=="A",
                 unsupported_assertion=grade!="A" and (unavailable or support_grade=="I") if support_grade else None,
                 abstain=grade=="A",sufficient=support_grade=="S" if support_grade else None,
                 f1=q.grade(answer,row["refs"])["f1"]))
    return rows


def aggregate(rows,papers):
    by=defaultdict(list)
    for r in rows:by[r["arm"]].append(r)
    summaries={};per={};out_slices={}
    strata={pid:p["stratum"] for pid,p in papers.items()}
    oracle_sufficient={(r["paper"],r["id"]) for r in by["oracle"] if r["source"]=="answerable" and r["support"]=="S"}
    for group,arms in GROUPS.items():
        subset=[r for arm in arms for r in by[arm]]
        if not subset:continue
        scores=defaultdict(dict)
        for pid in strata:
            part=[r for r in subset if r["paper"]==pid]
            assert len(part)==len(papers[pid]["questions"])*len(arms)
            for metric in ("f1","grounded","correct","sufficient","abstain","unsupported_assertion"):
                vals=[r[metric] for r in part if r[metric] is not None]
                if vals:scores[metric][pid]=100*mean(vals)
        per[group]=scores
        scoresummary={m:mean(d.values()) for m,d in scores.items()}
        summaries[group]=dict(n=len(subset),paper_count=len(strata),macro=scoresummary,
            sufficient=sum(r["support"]=="S" for r in subset),
            correct_among_sufficient=sum(r["grade"]=="C" and r["support"]=="S" for r in subset),
            source_answerable_sufficient=sum(r["source"]=="answerable" and r["support"]=="S" for r in subset),
            correct_on_source_answerable_sufficient=sum(r["source"]=="answerable" and r["grade"]=="C" and r["support"]=="S" for r in subset),
            grades=Counter(r["grade"] for r in subset),zero_f1_semantically_correct=sum(r["grade"]=="C" and r["f1"]==0 for r in subset))
        for label,chosen in [
                ("anchor",[r for r in subset if r["anchor"]]),("source_answerable",[r for r in subset if r["source"]=="answerable"]),
                ("verified_oracle",[r for r in subset if (r["paper"],r["id"]) in oracle_sufficient]),
                *[("kind/"+k,[r for r in subset if r["kind"]==k]) for k in sorted({r["kind"] for r in subset})]]:
            if not chosen:continue
            byp=defaultdict(list)
            for r in chosen:byp[r["paper"]].append(r)
            out_slices.setdefault(label,{})[group]=dict(n=len(chosen),papers=len(byp),
                f1=100*mean(mean(r["f1"] for r in values) for values in byp.values()),
                grounded=(100*mean(mean(r["grounded"] for r in group_rows) for group_rows in byp.values()) if chosen[0]["grounded"] is not None else None))
            if label=="source_answerable" and group in ("all","blind"):
                per[group]["grounded_source_answerable"]={pid:100*mean(r["grounded"] for r in group_rows) for pid,group_rows in byp.items()}
    differences={}
    for a,b in CONTRASTS:
        for metric in ("f1","grounded","sufficient","unsupported_assertion"):
            differences[f"{a}-{b}/{metric}"]={p:per[a][metric][p]-per[b][metric][p] for p in strata}
    intervals=paired_bootstrap(differences,strata,resamples=10000,seed=0)
    for k,v in intervals.items():v.update(estimate=mean(differences[k].values()),interpretation="Cohort-specific paper-paired estimate.")
    source_ids=per["all"]["grounded_source_answerable"]
    d={pid:source_ids[pid]-per["blind"]["grounded_source_answerable"][pid] for pid in source_ids}
    k="all-blind/grounded_source_answerable"
    intervals[k]=paired_bootstrap({k:d},{p:strata[p] for p in d},resamples=10000,seed=0)[k]
    intervals[k].update(estimate=mean(d.values()),interpretation="Common source-answerable questions on papers represented in this slice.")
    return dict(summary=summaries,paired=intervals,slices=out_slices,paper_scores=per)


def report(is_fresh=False):
    base=gr.ROOT;stem="qasper-allq-"+("fresh-" if is_fresh else "")
    writer,control,blind=(fresh.FW,fresh.FC,fresh.FB) if is_fresh else (gr.W,gr.C,None)
    bundle=io.read(control/"evaluation-only.json") if is_fresh else gr.evidence_data()
    rank=base/(stem+"ranked-r01");support=base/(stem+"support-r01");answers=base/(stem+"answers-r01")
    out=base/("fresh-report" if is_fresh else "report")
    extra=[rank] if is_fresh else [rank,gr.D]
    predictions=gr.predictions(writer,control,extra,bundle,blind)
    rows=score_rows(bundle["papers"],support,answers,predictions)
    metrics=aggregate(rows,bundle["papers"])
    scores=defaultdict(dict); gold={}
    for r in rows:
        scores[r["id"]][r["arm"]]=r
        gold[r["id"]]={"answers":r["refs"]}
    metrics["upstream_f1_check"]=rescore_upstream(scores,gold)
    if not is_fresh:
        old=io.read(gr.run.PRIOR/"report/semantic-answers.json")["rows"]
        lookup={(r["paper"],r["id"],r["arm"]):r for r in rows}
        validation=[]
        for r in old:
            if r["arm"]!="blind":continue
            v=lookup[r["article"],r["qid"],"blind_"+r["format"]]
            assert v["prediction"]==r["prediction"] and v["f1"]==r["f1"]
            validation.append(dict(paper=v["paper"],id=v["id"],arm=v["arm"],new_support=v["support"],
                prior_support=r["support"][0].upper(),new_grade=v["grade"],prior_grade=r["grade"]))
        metrics["prior_review"]=dict(n=len(validation),support_binary_agreement=sum((v["new_support"]=="S")== (v["prior_support"]=="S") for v in validation),
            complete_correct_agreement=sum((v["new_grade"]=="C")==(v["prior_grade"]=="C") for v in validation),rows=validation)
        interventions=[]
        for c in io.read(gr.D/"cases.json"):
            pid,qid,f=c["paper"],c["id"],c["format"]
            arms=["blind_"+f,"single"]+(["isolate_"+f] if c["old_support"]=="sufficient" else ["evidence_"+f,"sham_"+f])
            interventions.append(dict(paper=pid,id=qid,format=f,old_grade=c["old_grade"],old_support=c["old_support"],
                    responses={a:{k:lookup[pid,qid,a][k] for k in ("prediction","grade","f1")} for a in arms}))
        metrics["interventions"]=interventions
        comparison={}
        for label,sufficient,a,b in (("source_vs_sham",False,"evidence_","sham_"),
                ("isolate_vs_whole",True,"isolate_","blind_")):
            pool=[r for r in interventions if (r["old_support"]=="sufficient")==sufficient]
            pairs=Counter()
            for r in pool:
                x=r["responses"][a+r["format"]]["grade"]=="C"
                y=r["responses"][b+r["format"]]["grade"]=="C"
                pairs["both" if x and y else "first_only" if x else "second_only" if y else "neither"]+=1
            comparison[label]=dict(pairs=pairs,rows=len(pool),papers=len({r["paper"] for r in pool}),
                questions=len({r["id"] for r in pool}),source_alone_correct=sum(r["responses"]["single"]["grade"]=="C" for r in pool),
                original_now_correct=sum(r["responses"]["blind_"+r["format"]]["grade"]=="C" for r in pool))
        metrics["paired_interventions"]=comparison
    out.mkdir(exist_ok=True)
    io.save(out/"observations.json",rows)
    io.save(out/"metrics.json",metrics)
    print("Saved",out,len(rows),"reader outcomes")


if __name__=="__main__":report(sys.argv[1:]==["fresh"])
