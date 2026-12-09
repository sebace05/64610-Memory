"""Publish a local Markdown readout when all audited blocks have finished."""
from math import isfinite
from os import link
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io
from verify_results import ROOT, verify


def interpretation(difference):
    lower = difference["lower95_pp"]
    upper = difference["upper95_pp"]
    estimate = difference["estimate_pp"]
    if not all(isfinite(value) for value in (estimate, lower, upper)) or lower > upper:
        raise io.AuditError("invalid paired F1 estimate or interval")
    if lower > 0:
        return (
            "Evidence favors JSON",
            "The interval lies above zero, supporting a JSON advantage at 1,024 tokens on this held-out cohort.",
        )
    if upper < 0:
        return (
            "Evidence favors prose",
            "The interval lies below zero, supporting a prose advantage at 1,024 tokens on this held-out cohort.",
        )
    return (
        "Format difference uncertain",
        "The interval includes zero. The comparison leaves the direction of the difference uncertain. "
        "A claim of practical equivalence would require a prespecified margin and tighter uncertainty.",
    )


def notify(message):
    if sys.platform != "darwin":
        return
    script = (
        'on run argv\n'
        'display notification (item 1 of argv) with title "QASPER results ready"\n'
        'end run'
    )
    try:
        subprocess.run(["/usr/bin/osascript", "-e", script, message], check=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Report saved. Desktop notification failed: {exc}", file=sys.stderr)


def render(result, proof, calibration):
    primary=result["metrics"]["primary"]
    scores=primary["estimates"]
    difference=scores["difference"]
    headline,conclusion=interpretation(difference)
    lower,upper=difference["lower95_pp"],difference["upper95_pp"]
    estimate=difference["estimate_pp"]
    unanswerable=result["metrics"]["abstention"]["questions"]
    evaluated_papers=len({row["paper"] for row in result["fresh_predictions"]})
    before=[
        "# Held-out 1,024-token prose versus JSON",
        "",
        f"**{headline}.** {conclusion}",
        "",
        (f"Both formats used the same pair of budget-trained adapters on **{evaluated_papers} papers**. "
         f"The primary analysis used **{primary['questions']} originally answerable questions from "
         f"{primary['papers']} papers**. The separate "
         f"A10 calibration matched all {calibration['cases']} original answers after normalization."),
        "",
        "| Reader input | Answer F1 |",
        "| --- | ---: |",
        f"| Prose | {scores['prose']['estimate_pp']:.2f} |",
        f"| JSON | {scores['json']['estimate_pp']:.2f} |",
        f"| JSON minus prose | {estimate:+.2f} |",
        "",
        f"The paired 95% interval was **[{lower:+.2f}, {upper:+.2f}] F1 points**. The interval resamples whole papers within source-length strata and weights questions equally.",
        "",
        "## How to use this result",
        "",
        "The original 1,024-token pilot observed a +29.8-point JSON advantage on eight selected extractive questions. This held-out cohort covers a broader mix of answer types, so compare the direction and uncertainty of the estimates. Cite the new gap and interval for the larger cohort.",
        "",
        "The comparison measures the two complete memory workflows at one shared budget. The writer can retain different facts in each format. The result therefore speaks to the practical choice of format at 1,024 tokens with these adapters. An experiment that renders the same facts in both formats would isolate the effect of how the reader sees those facts.",
        "",
        "## Answer behavior and usage",
        "",
        f"On the primary questions, JSON scored higher on {proof['primary_question_wins'].get('json',0)}, prose scored higher on {proof['primary_question_wins'].get('prose',0)}, and {proof['primary_question_wins'].get('tie',0)} tied.",
        "",
        f"Correct abstentions on the {unanswerable} unanswerable questions were {proof['abstentions'].get('prose',0)} for prose and {proof['abstentions'].get('json',0)} for JSON.",
        f"False abstentions on the {primary['questions']} answerable questions were {proof['false_abstentions'].get('prose',0)} for prose and {proof['false_abstentions'].get('json',0)} for JSON.",
        "",
        "| Format | Median final notebook tokens | Fallbacks / updates | Writer calls | Writer generation seconds | Reader generation seconds |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for fmt in ("prose","json"):
        r=proof["usage"][fmt]
        label = "JSON" if fmt == "json" else "Prose"
        before.append(f"| {label} | {r['median_final_tokens']:g} | {r['fallbacks']} / {r['updates']} | {r['writer_calls']} | {r['writer_generation_seconds']:.1f} | {r['reader_generation_seconds']:.1f} |")
    before.extend(["",
        f"Aggregate allocation was {result['allocation_seconds']/3600:.2f} A10 hours including calibration, startup and shutdown. The independent scorer reproduced all {proof['upstream']['predictions']} fresh F1 values.",
        "",
        "[Machine-readable results](results.json) · [Independent verification](independent-verification.json) · [Frozen manifest](packet/manifest.json)",
        ""])
    message=f"{headline}. JSON − prose {estimate:+.2f} F1 points (95% CI {lower:+.2f} to {upper:+.2f})."
    return "\n".join(before),message


def report():
    result_path=ROOT/"results.json"
    result=io.read(result_path)
    verify_path=ROOT/"independent-verification.json"
    if not verify_path.exists():
        verify()
    proof=io.read(verify_path)
    if proof["results_sha256"]!=io.sha(result_path):
        raise io.AuditError("independent score verification does not match the results")
    calibration=io.read(ROOT/"qasper-1024-heldout-v1-calibration/calibration-verified.json")
    markdown,message=render(result,proof,calibration)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=ROOT) as handle:
        handle.write(markdown)
        handle.flush()
        link(handle.name,ROOT/"report.md")
    print(message,flush=True)
    notify(message)


if __name__=="__main__":
    report()
