"""Assemble the approved QASPER readout after verified shutdown of both stages."""
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io
import same_facts_run as control

ROOT = Path(__file__).resolve().parent
FORMATS = ("prose","json")


def interval(effect):
    return (f"{effect['estimate_pp']:+.2f} "
            f"[{effect['lower95_pp']:+.2f}, {effect['upper95_pp']:+.2f}]")


def interpretation(effect, positive, negative, uncertain):
    if effect["lower95_pp"] > 0:
        return positive
    if effect["upper95_pp"] < 0:
        return negative
    return uncertain


def lines(native, same, execution):
    nm, sm = native["metrics"], same["metrics"]
    words = [
        "# QASPER question types and notebook format",
        "",
        "Both stages used Liam’s frozen reader. The first stage also used his frozen writer and a 1,024-token notebook cap.",
        "",
        "## Native QASPER on unseen papers",
        "",
        f"The study paired one explanation and one numeric question on each of {native['papers']} papers.",
        "",
        "| Native question type | Prose F1 | JSON F1 | JSON minus prose [95% interval] | Prose / JSON abstentions |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for g in ("explanation","numeric"):
        count = native["false_abstentions"]
        words.append(f"| {g.title()} | {nm[g+'_prose']['estimate_pp']:.2f} | "
                     f"{nm[g+'_json']['estimate_pp']:.2f} | {interval(nm[g+'_gap'])} | "
                     f"{count.get(g+'_prose',0)} / {count.get(g+'_json',0)} |")
    words.extend(["",
        f"The paper-paired explanation-minus-numeric change in the JSON gap was **{interval(nm['interaction'])} F1 points**.",
        interpretation(nm["interaction"],
                       "The interval supports a larger JSON advantage on explanations than on numeric questions in this cohort.",
                       "The interval supports a larger JSON advantage on numeric questions than on explanations in this cohort.",
                       "The interval leaves the direction of the question-type difference uncertain."),
        "",
        "## Same source facts in both reader inputs",
        "",
        f"The control used {same['questions']} questions from {same['papers']} papers in the earlier cohort.",
        "",
        "| Rendering length | Prose F1 | JSON F1 | JSON minus prose [95% interval] |",
        "| --- | ---: | ---: | ---: |"])
    for d in ("compact","expanded"):
        words.append(f"| {d.title()} | {sm[d+'/prose']['estimate_pp']:.2f} | "
                     f"{sm[d+'/json']['estimate_pp']:.2f} | {interval(sm[d+'_gap'])} |")
    words.extend(["",
        f"The compact-minus-expanded change in the JSON gap was **{interval(sm['interaction'])} F1 points**.",
        interpretation(sm["interaction"],
                       "The interval supports a larger JSON advantage under the compact rendering for these supplied facts.",
                       "The interval supports a larger JSON advantage under the expanded rendering for these supplied facts.",
                       "The interval leaves a change in the JSON gap between compact and expanded renderings uncertain."),
        "This comparison holds the source paragraphs and their factual content fixed. The rendering lengths and provenance wording vary.",
        "",
        "## Execution",
        "",
        "| Native format | Median final tokens | Writer repairs | Fallbacks | Writer generation min | Writer elapsed min |",
        "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for fmt in FORMATS:
        updates=[r for r in execution["writer_updates"] if r["format"]==fmt]
        final={r["paper"]:r["tokens"] for r in updates}
        words.append(f"| {fmt.upper() if fmt=='json' else 'Prose'} | {median(final.values()):g} | "
                     f"{sum(r['attempts']-1 for r in updates)} | {sum(r['fallback'] for r in updates)} | "
                     f"{sum(r['generation_seconds'] for r in updates)/60:.2f} | {sum(r['unit_seconds'] for r in updates)/60:.2f} |")
    words.extend(["",f"Total reserved-to-stopped A10 time was **{same['aggregate_allocation_seconds']/3600:.2f} hours**.",
                  f"The independent scorer replayed {native['independent_scoring']['predictions']} native scores and "
                  f"{same['independent_scoring']['predictions']} same-facts scores.",
                  "",
                  "[Native predictions](results.json) · [Native paired estimates](question-type-results.json) · "
                  "[Same-facts predictions and estimates](qasper-1024-same-facts-v1/results.json)"])
    return "\n".join(words)+"\n"


def diagnostic_lines(sensitivity, diagnostics):
    history = diagnostics["support_trajectories_by_format_and_type"]
    examples = diagnostics["examples"]
    return "\n".join([
        "", "## Scoring and notebook evidence", "",
        f"The standalone number-word sensitivity changed {len(sensitivity['changed'])} prediction score. "
        f"The explanation-minus-numeric interaction became **{interval(sensitivity['interaction'])} F1 points**. "
        "The frozen LongBench score gives zero overlap to `3` against `three`.", "",
        "For the prespecified review, I sealed the evidence labels before seeing any reader answers. "
        f"For numeric questions, {history['prose/numeric'].get('sufficient_at_end',0)} of five prose notes and "
        f"{history['json/numeric'].get('sufficient_at_end',0)} of five JSON notes retained enough evidence. "
        "The five-paper review is a diagnostic sample.", "",
        f"The failure review found a false abstention on paper {examples['false_abstention_with_sufficient_evidence']['paper']}. "
        "Both readers abstained even though both final notes recorded an F-score of 0.72. "
        "The earlier states on the same paper show JSON initially captured a shift toward discourse coherence, "
        "then lost that explanation in a later rewrite.", "",
        "[Scoring sensitivity](numeric-score-sensitivity.json) · [Evidence and answer review](diagnostics/summary.json)", "",
    ])


def main():
    native_seconds = control.verify_predecessor()
    control.frozen_input()
    runtime = control.read_runtime()
    native = io.read(ROOT/"question-type-results.json")
    execution = io.read(ROOT/"results.json")
    same = io.read(control.ALLOCATION/"results.json")
    if (same["manifest_sha256"]!=runtime["plan_sha256"]
            or abs(native_seconds+same["allocation_seconds"]-same["aggregate_allocation_seconds"])>1e-6
            or same["aggregate_allocation_seconds"]>12600
            or native["independent_scoring"]["predictions"]!=76
            or same["independent_scoring"]["predictions"]!=132
            or any(v["mismatches"] for v in (native["independent_scoring"],same["independent_scoring"]))):
        raise io.AuditError("combined study receipts disagree")
    sensitivity = io.read(ROOT/"numeric-score-sensitivity.json")
    diagnostics = io.read(ROOT/"diagnostics/summary.json")
    if (sensitivity["results_sha256"]!=io.sha(ROOT/"results.json")
            or diagnostics["diagnostic_plan_sha256"]!=io.sha(ROOT/"diagnostic-plan.json")):
        raise io.AuditError("diagnostics do not match the native results and review plan")
    report = lines(native,same,execution)+diagnostic_lines(sensitivity,diagnostics)
    with (ROOT/"combined-report.md").open("x") as f:
        f.write(report)
    print(report,flush=True)


if __name__=="__main__":
    main()
