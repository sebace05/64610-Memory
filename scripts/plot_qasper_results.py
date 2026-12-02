"""Draw the two scored cohorts and the matched writer reliability check."""
import math
from argparse import ArgumentParser
from pathlib import Path

from game_memory import evaluation_io as io


def draw(release, fresh, development, path):
    from matplotlib import pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MultipleLocator

    methods = [("full_article", "Full article"), ("prose", "Prose notebook"),
               ("json", "JSON notebook"), ("recent_text", "Recent text"), ("no_context", "No context")]
    colors = {"prose":"#155c91", "json":"#a34420"}
    cohorts = [release["intervals"], fresh["fresh"]["paired_intervals"]]
    upper = 10 * math.ceil((max(r[k]["upper"] for r in cohorts for k,_ in methods) + 8) / 10)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6),
                             gridspec_kw={"width_ratios":[1.1, 1.1, 1.12]})
    fig.subplots_adjust(left=.12, right=.973, top=.74, bottom=.21, wspace=.33)
    for index, (axis, intervals) in enumerate(zip(axes[:2], cohorts, strict=True)):
        for y, (arm, label) in enumerate(methods):
            values = intervals[arm]
            color = colors.get(arm, "#505b65")
            axis.plot([values["lower"], values["upper"]], [y,y], color=color, linewidth=2.2)
            axis.scatter([values["estimate"]], [y], s=38, color=color, zorder=3, clip_on=False)
            axis.text(values["upper"]+1.4, y, f"{values['estimate']:.1f}", va="center",
                      fontsize=9, color=color)
        axis.set(yticks=range(len(methods)), yticklabels=[v for _,v in methods] if index == 0 else [],
                 ylim=(4.6, -.6), xlim=(0, upper), xlabel="Answer F1 points")
        axis.xaxis.set_major_locator(MultipleLocator(10))
    axes[0].set_title("LongBench release\n200 questions · 148 contexts", loc="left", size=12, pad=11)
    axes[1].set_title("Fresh QASPER articles\n80 questions · 40 articles", loc="left", size=12, pad=11)
    axis = axes[2]
    for y, version in enumerate(("v2","v3","v4")):
        for fmt, offset in (("prose",-.16), ("json",.16)):
            count = development["versions"][version][fmt]["fallbacks"]
            axis.barh(y+offset, count, height=.24, color=colors[fmt])
            axis.text(count+.6, y+offset, str(count), va="center", fontsize=9, color=colors[fmt])
    axis.set(yticks=range(3), yticklabels=["v2 · original","v3 · header","v4 · automatic"],
             ylim=(2.55,-.75), xlim=(0,32), xlabel="Fallbacks per 32 updates")
    axis.xaxis.set_major_locator(MultipleLocator(8))
    axis.set_title("Matched writer versions\n16 questions · 8 reused articles", loc="left", size=12, pad=11)
    axis.legend(handles=[Line2D([0],[0], color=colors[f], lw=6, label=l)
                         for f,l in (("prose","Prose"),("json","JSON"))],
                loc="upper right", frameon=False, fontsize=9, handlelength=1)
    for axis in axes:
        axis.grid(axis="x", color="#dce0e4", linewidth=.65)
        axis.spines[["top","left","right"]].set_visible(False)
        axis.spines["bottom"].set_color("#9199a0")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=4, labelsize=9)
        axis.xaxis.labelpad = 7
    fig.suptitle("Answer quality and writer reliability at 2,048 tokens", x=.021, y=.976,
                 ha="left", fontsize=18, fontweight="bold")
    fig.text(.021,.032,"Bars around F1 estimates show 95% intervals from resampling whole articles or contexts.  "
             "A fallback reuses the previous notebook after every permitted draft fails.", size=9, color="#434c54")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        fig.savefig(stream, format="png", dpi=180, facecolor="white", bbox_inches="tight", pad_inches=.15)
    plt.close(fig)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("replication", type=Path)
    parser.add_argument("figure", type=Path)
    args = parser.parse_args()
    draw(io.read(args.release/"report/secondary-metrics.json"), io.read(args.replication/"report/metrics.json"),
         io.read(args.replication/"report/paired-development.json"), args.figure)
