"""Pair the eight development articles by question and draw the project result figure."""
import argparse
from pathlib import Path
from statistics import mean

from game_memory import evaluation_io as io
from game_memory import qasper_pilot_report as reporting


def compare(root, pilot):
    output = root/"report"
    metrics = io.read(output/"metrics.json")
    current = io.read(output/"questions.json")
    sample = io.read(root/"private-sample.json")
    old = io.read(pilot/"report/report.json")
    old_usage = io.read(pilot/"prepared/baseline.json")["usage"]
    if not old["complete"] or io.read(pilot/"chain-audit-exit.json")["exit_status"] != 0:
        raise io.AuditError("original pilot audit incomplete")
    ids = sample["selected_ids"]
    strata = {i: sample["eligible_pool"][i]["stratum"] for i in ids}
    scores = {(r["version"],r["format"],r["id"]):r for r in old["questions"]}
    versions = {v: {} for v in ("v2","v3","v4")}
    contrasts = {}
    for fmt in ("prose","json"):
        past = old["formats"][fmt]
        for version in ("v2","v3"):
            versions[version][fmt] = dict(updates=32,fallbacks=past["baseline_fallbacks" if version=="v2" else "fallbacks"],
                                          **past["metrics"][version])
        latest = metrics["development"]
        versions["v4"][fmt] = dict(updates=latest["writer"][fmt]["updates"],
                                     fallbacks=latest["writer"][fmt]["fallbacks"],**latest["metrics"][fmt])
        for article in ids:
            qs = sample["eligible_pool"][article]["questions"]
            for question in qs:
                identity=question["id"]
                scores["v4",fmt,identity]=current[identity][fmt]
            for baseline in ("v2","v3"):
                contrasts.setdefault(f"{fmt}/v4-minus-{baseline}/f1",{})[article]=100*mean(
                    scores["v4",fmt,question["id"]]["f1"]-scores[baseline,fmt,question["id"]]["f1"] for question in qs)
    intervals = reporting.paired_bootstrap(contrasts,strata,resamples=10000,seed=0)
    for key, values in contrasts.items():
        intervals[key]["estimate"]=mean(values.values())
    new_usage=metrics["usage"]["by_cohort"]["development"]
    fields=("calls","input_tokens","output_tokens","generation_seconds")
    usage = {v:{k:u[k] for k in fields} for v,u in (("v2",old_usage),("v3",old["usage"]))}
    usage["v4"]={k:sum(u[k] for u in new_usage.values()) for k in fields}
    result=dict(articles=len(ids),questions=2*len(ids),versions=versions,paired_qa_intervals=intervals,usage=usage,
        v3_manifest=old["manifest_sha256"],v4_manifest=metrics["manifest_sha256"],source_sha256=io.sha(__file__))
    io.save(output/"paired-development.json",result)
    return metrics, result


def plot(metrics, development, filename):
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MultipleLocator
    from matplotlib.lines import Line2D

    fig,(left,right)=plt.subplots(1,2,figsize=(11,4.9),gridspec_kw={"width_ratios":[1.32,1]})
    fig.subplots_adjust(left=.135,right=.975,top=.79,bottom=.19,wspace=.40)
    names=[("full_article","Full article"),("prose","Prose notebook"),("json","JSON notebook"),
           ("recent_text","Recent text"),("no_context","No context")]
    colors={"prose":"#23629b","json":"#a54c24"}
    for y,(arm,label) in enumerate(names):
        interval=metrics["fresh"]["paired_intervals"][arm]
        lo,hi,value=(interval[k] for k in ("lower","upper","estimate"))
        color=colors.get(arm,"#555d67")
        left.plot([lo,hi],[y,y],color=color,lw=2.6)
        left.scatter([value],[y],s=45,color=color,zorder=3,clip_on=False)
        left.text(hi+1.6,y,f"{value:.1f}",va="center",fontsize=10,color=color)
    left.set(yticks=range(5),yticklabels=[label for _,label in names],ylim=(4.6,-.6),xlim=(0,100),
             xlabel="Answer F1 (0–100)")
    left.xaxis.set_major_locator(MultipleLocator(20))
    left.set_title("Answer quality on 40 new articles",loc="left",fontweight="bold",fontsize=13,pad=14)
    for y,version in enumerate(("v2","v3","v4")):
        for delta,fmt in ((-.15,"prose"),(.15,"json")):
            failures=development["versions"][version][fmt]["fallbacks"]
            right.barh(y+delta,failures,height=.23,color=colors[fmt])
            right.text(failures+.5,y+delta,str(failures),va="center",fontsize=9)
    right.set(yticks=range(3),yticklabels=["v2 · original","v3 · tool header","v4 · automatic"],ylim=(2.5,-.5),
              xlim=(0,32),xlabel="Fallbacks per 32 updates")
    right.xaxis.set_major_locator(MultipleLocator(8))
    right.set_title("Fallbacks on 8 reused articles",loc="left",fontweight="bold",fontsize=13,pad=14)
    right.legend(handles=[Line2D([0],[0],color=color,lw=7,label=fmt.upper() if fmt=="json" else "Prose")
                           for fmt,color in colors.items()],loc="upper right",fontsize=9,frameon=False)
    for ax in (left,right):
        ax.spines[["top","right","left"]].set_visible(False)
        ax.spines["bottom"].set_color("#87919b")
        ax.tick_params(axis="both",length=0,pad=5)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#dfe3e6",lw=.7)
    fig.suptitle("QASPER at a 2,048-token notebook budget",x=.03,y=.976,ha="left",fontsize=17,fontweight="bold")
    fig.text(.03,.035,"Intervals use 80 paired questions resampled by article within length strata.  "
             "A fallback keeps the previous notebook after all attempts fail.",fontsize=9,color="#424a53")
    fig.savefig(filename,dpi=200,facecolor="white",bbox_inches="tight",pad_inches=.15)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("pilot",type=Path)
    args=parser.parse_args()
    metrics,results=compare(args.root,args.pilot)
    plot(metrics,results,args.root/"report/figure.png")
