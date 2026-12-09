"""Validate one causal teacher update and pack matched writer targets."""
from dataclasses import asdict
import json
import re

from build import BUDGET, FORMATS, GROUPS, check_target, decode
from cohort import ROOT, io, q
from compare_retention import render_aligned
from game_memory.components import Message
from game_memory.memory import _InvalidMemory, _object

CHECKPOINT = ROOT / "teacher-checkpoint-v2"
PROMPT = CHECKPOINT / "prompt.txt"
SOFT_LIMIT = 960
ANCHOR_LIMIT = 80
ANCHOR_GROUPS = {"task": "overview", "dataset": "data"}
ROLE_GROUPS = {"other": GROUPS, **{role:(group,) for role,group in ANCHOR_GROUPS.items()}}
_NUMBER = r"[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)(?:[eE][+−-]?\d+)?(?:[kKmMbB](?![A-Za-z]))?"
_WORD = r"(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion)"
_NUMWORD = rf"\b{_WORD}(?:[- ]{_WORD})*\b"
_QUANTITY = rf"(?:{_NUMBER}|{_NUMWORD})"
_RANGE = rf"{_QUANTITY}(?:\s*(?:[–—/:-]|\bto\b)\s*{_QUANTITY})?"
_UNIT = (r"(?:%|‰|°[CF]?|(?:GB|GiB|MB|MiB|TB|kHz|MHz|Hz|ms|s|sec|"
         r"seconds?|minutes?|hours?|days?|years?|percent(?:age points?)?|"
         r"tokens?|documents?|articles?|papers?|sentences?|words?|examples?|"
         r"questions?|answers?|images?|clips?|utterances?|reviews?|"
         r"instances?|samples?|frames?|speakers?|participants?|"
         r"annotators?|models?|datasets?|baselines?|folds?|layers?|epochs?|"
         r"iterations?|dimensions?|dimensional|points?|parameters?|times?)\b)")
MEASURE = re.compile(rf"(?P<value>{_RANGE})(?P<unit>(?:[ \t]*|-){_UNIT})?", re.I)


def quantities(text):
    """Extract exact numeric expressions and their recognized written units."""
    out = {}
    for match in MEASURE.finditer(text):
        out.setdefault(match["value"], set()).add(match["unit"] or "")
    return out


def validate_quantities(claim, quote):
    evidence = quantities(quote)
    for value, units in quantities(claim).items():
        if value not in evidence:
            raise io.AuditError("claim number missing verbatim from its cited span")
        if not units <= evidence[value]:
            raise io.AuditError("claim unit missing verbatim from its cited span")


def aliases(previous):
    return {f"p{i}": fact for i, fact in enumerate(previous, 1)}


def messages(previous, chunk, prompt):
    """Only the accepted claim list and this chunk enter the teacher request."""
    visible = [{"id": tag, "group": f["group"], "claim": f["text"]}
               for tag, f in aliases(previous).items()]
    return [asdict(Message("system", prompt)),
            asdict(Message("user", json.dumps({"previous_facts":visible, "current_chunk":chunk},
                                              ensure_ascii=False)))]


def source_fact(value, chunk, index):
    if not isinstance(value,dict) or set(value)!={"group","role","claim","quote"}:
        raise io.AuditError("unexpected teacher claim fields")
    group, role, claim, quote = (value[k] for k in ("group","role","claim","quote"))
    if (not all(isinstance(x,str) for x in (group,role,claim,quote)) or
        group not in ROLE_GROUPS.get(role, ()) or
        not claim or "\n" in claim or claim.strip()!=claim or not quote.strip()):
        raise io.AuditError("invalid teacher claim or anchor role")
    start = chunk.find(quote)
    if start < 0 or chunk.find(quote,start+1) >= 0:
        raise io.AuditError("cited span is absent or ambiguous in the current chunk")
    validate_quantities(claim,quote)
    return dict(id=f"{index}:{start}", chunk_index=index, start=start, end=start+len(quote),
                text=claim, quote=quote, group=group, role=role)


def prioritized(raw, previous, chunk, index):
    try:
        response = _object(raw)
    except _InvalidMemory as e:
        raise io.AuditError(str(e)) from e
    if set(response)!={"priority_order"} or not isinstance(response["priority_order"],list):
        raise io.AuditError("teacher response requires one priority list")
    known = aliases(previous)
    result, seen_ids, seen_claims = [], set(), set()
    prior_texts = {r["text"] for r in previous}
    for entry in response["priority_order"]:
        if not isinstance(entry,dict):
            raise io.AuditError("invalid teacher priority entry")
        if set(entry)=={"keep"} and isinstance(entry["keep"],str) and entry["keep"] in known:
            fact = known[entry["keep"]]
        elif set(entry)=={"add"}:
            fact = source_fact(entry["add"],chunk,index)
            if fact["text"] in prior_texts:
                raise io.AuditError("repeated prior claim must use its keep identifier")
        else:
            raise io.AuditError("unknown prior fact or invalid priority entry")
        if fact["id"] in seen_ids or fact["text"] in seen_claims:
            raise io.AuditError("repeated teacher fact")
        seen_ids.add(fact["id"])
        seen_claims.add(fact["text"])
        result.append(fact)
    return result


def select_anchors(ranked, previous, count):
    anchors = []
    for role in ANCHOR_GROUPS:
        choices = (f for f in [*ranked,*previous] if f["role"]==role)
        fact = next((f for f in choices if all(count(render_aligned([f],fmt)) <= ANCHOR_LIMIT
                                              for fmt in FORMATS)), None)
        if fact is not None:
            anchors.append(fact)
    return anchors


def build_targets(raw, previous, chunk, index, count):
    ranked = prioritized(raw,previous,chunk,index)
    anchors = select_anchors(ranked,previous,count)
    selected = {f["id"]:f for f in anchors}
    for fact in ranked:
        trial = selected | {fact["id"]:fact}
        if all(count(render_aligned(trial.values(),fmt))<=SOFT_LIMIT for fmt in FORMATS):
            selected = trial
    if not selected:
        raise io.AuditError("teacher update has no accepted claims")
    # Preserve teacher priority within each section after reserving anchor space.
    order = {f["id"]:i for i,f in enumerate(ranked)}
    selected = sorted(selected.values(),key=lambda r:order.get(r["id"],len(ranked)))
    targets = {fmt:render_aligned(selected,fmt) for fmt in FORMATS}
    check_target(selected,targets,count)
    if list(decode(targets["prose"],"prose")) != list(decode(targets["json"],"json")):
        raise io.AuditError("cross-format order differs")
    return dict(facts=selected, targets=targets,
                tokens={fmt:count(targets[fmt]) for fmt in FORMATS},
                protected_anchor_ids=[f["id"] for f in anchors],
                unselected_ranked_ids=[f["id"] for f in ranked if f not in selected],
                current_chunk_sha256=q.text_sha(chunk))


def seal_plan():
    prior = io.read(ROOT/"teacher-plan.json")
    cohort_path = ROOT/"cohort.json"
    if io.sha(cohort_path)!=prior["source_cohort_sha256"]:
        raise io.AuditError("frozen source cohort differs")
    cohort = io.read(cohort_path)
    roster = prior["staged_quality_gate"]["train_papers"]
    if len(roster)!=3 or len(set(roster))!=3 or any(cohort["papers"][p]["split"]!="train" for p in roster):
        raise io.AuditError("checkpoint requires three distinct training papers")
    chains = {p:cohort["papers"][p]["chunks"] for p in roster}
    if any(len(c)!=4 or q.text_sha("".join(c))!=cohort["papers"][p]["source_sha256"] for p,c in chains.items()):
        raise io.AuditError("checkpoint source lineage differs")
    # Transport holds source chunks but no question, answer or scoring fields.
    io.save(CHECKPOINT/"source-chains.json",chains)
    plan = dict(
        version="qasper-1024-teacher-checkpoint-v2", launch_state="pending_authorization",
        scope="first 12 teacher updates only", teacher=prior["proposed_teacher"],
        gpu=prior["proposed_gpu"], max_gpu_concurrency=1, aggregate_gpu_seconds=2700,
        expected_calls=12, max_calls=24, max_repairs_per_update=1, automatic_relaunches=0,
        source_roster=roster, cohort_sha256=io.sha(cohort_path),
        packet_sha256=io.sha(CHECKPOINT/"source-chains.json"),
        prompt_sha256=io.sha(PROMPT), compiler_sha256=io.sha(__file__),
        soft_notebook_tokens=SOFT_LIMIT, hard_notebook_tokens=BUDGET,
        per_anchor_tokens=ANCHOR_LIMIT, proposed_future_student_sequence_tokens=4608,
        required_before_scaling=["inspect all 12 complete targets for entailment and numerical scope",
            "compare fixed-policy evidence retention once after target freeze"],
        later_teacher_generation_authorized=False, training_authorized=False)
    io.save(CHECKPOINT/"plan.json",plan)
    print(f"Frozen {len(roster)} chains and {sum(map(len,chains.values()))} teacher updates.")


if __name__=="__main__":
    seal_plan()
