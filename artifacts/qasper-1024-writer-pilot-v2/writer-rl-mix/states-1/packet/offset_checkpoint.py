"""Source-only teacher data compiler for the task/data/method/results layout."""
from dataclasses import asdict
import json
import re

from game_memory import checked_paper_memory as checked, evaluation_io as io
from game_memory import paper_memory as paper, qasper_reader_finetune as reader, qasper_writer_finetune as fit
from game_memory.components import Message
from game_memory.memory import _InvalidMemory, _object

SECTIONS = ("task", "data", "method", "results")
FORMATS = ("prose", "json")
SOFT = 960
HARD = 1024
FULL = 4608
REPAIR = "\nThe prior response failed validation. Return a complete replacement in the exact schema. Recheck offsets, numerical expressions and IDs."
FILLER = re.compile(r"\b(?:shown|given|presented|reported|illustrated|listed|provided)\s+(?:below\s+|above\s+)?in\s+(?:(?:the|our)\s+)?(?:table|figure|fig\.|tab\.)\b", re.I)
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



def messages(prior, chunk, prompt, repair=False):
    facts = [dict(id=f["id"],claim=f["claim"],span=f["span"]) for f in prior]
    return [asdict(Message("system",prompt + (REPAIR if repair else ""))),
            asdict(Message("user",json.dumps(dict(previous_facts=facts,current_chunk=chunk),ensure_ascii=False)))]


def validate_new(entry, chunk, step, index):
    if not isinstance(entry,dict) or set(entry)!={"claim","section","span"}:
        raise io.AuditError("invalid_claim_fields")
    claim, section, span = (entry[k] for k in ("claim","section","span"))
    if not isinstance(claim,str) or not claim.strip() or claim.strip()!=claim or len(claim.splitlines())!=1:
        raise io.AuditError("invalid_claim_text")
    if section not in SECTIONS:
        raise io.AuditError("invalid_section")
    if not isinstance(span,dict) or set(span)!={"start","end"}:
        raise io.AuditError("invalid_span_fields")
    a,b=span["start"],span["end"]
    if type(a) is not int or type(b) is not int or not 0<=a<b<=len(chunk):
        raise io.AuditError("span_outside_current_chunk")
    quote=chunk[a:b]
    if not quote.strip() or sum(c.isalpha() for c in quote)<3:
        raise io.AuditError("empty_or_nontext_span")
    if (FILLER.search(claim) and not re.search(r"\d",FILLER.split(claim)[0])) or sum(c.isalpha() for c in claim)<5:
        raise io.AuditError("pointer_or_notation_only_claim")
    validate_quantities(claim,quote)
    return dict(id=f"c{step}:{a}:{b}:{index}",claim=claim,section=section,
                span=dict(chunk_index=step,start=a,end=b),quote=quote)


def validate(raw, prior, chunk, step):
    rejections=[]
    known={f["id"]:f for f in prior}
    try:
        output=_object(raw)
    except _InvalidMemory as error:
        return [],[dict(entry="response",reason=str(error))],0
    if set(output)!={"retained","new","priority"} or not all(isinstance(v,list) for v in output.values()):
        return [],[dict(entry="response",reason="invalid_output_schema")],0
    found={}
    for tag in output["retained"]:
        if not isinstance(tag,str) or tag not in known or tag in found:
            rejections.append(dict(entry="retained",value=tag,reason="unknown_or_duplicate_retained_id"))
        else:
            found[tag]=known[tag]
    for i,value in enumerate(output["new"]):
        tag=f"new:{i}"
        try:
            found[tag]=validate_new(value,chunk,step,i)
        except io.AuditError as error:
            rejections.append(dict(entry=tag,value=value,reason=str(error)))
    order=[]
    seen=set()
    claimed=set()
    for tag in output["priority"]:
        if not isinstance(tag,str) or tag in seen:
            rejections.append(dict(entry="priority",value=tag,reason="invalid_or_duplicate_priority_id"))
            continue
        seen.add(tag)
        if tag not in found:
            rejections.append(dict(entry="priority",value=tag,reason="priority_id_has_no_valid_fact"))
            continue
        fact=found[tag]
        key=fact["claim"].casefold()
        if key in claimed:
            rejections.append(dict(entry=tag,value=fact,reason="duplicate_claim"))
        else:
            order.append(fact)
            claimed.add(key)
    for tag in sorted(found.keys()-seen):
        rejections.append(dict(entry=tag,value=found[tag],reason="missing_priority_id"))
    return order,rejections,len(output["retained"])+len(output["new"])


def render(facts):
    grouped={s:[f["claim"] for f in facts if f["section"]==s] for s in SECTIONS}
    grouped={s:v for s,v in grouped.items() if v}
    prose="\n".join(line for s,v in grouped.items() for line in [f"[{s.title()}]",*(f"- {x}" for x in v)])
    compact=json.dumps(grouped,ensure_ascii=False,separators=(",",":"))
    # This artifact uses an explicitly ordered renderer. The historical
    # writer's alphabetizing renderer stays intact for the baselines.
    if tuple(_object(compact))!=tuple(grouped):
        raise io.AuditError("ordered JSON serialization differs")
    return dict(prose=prose,json=compact)


def pack(ranked, count):
    facts=list(ranked)
    dropped=[]
    targets=render(facts)
    while len(facts)>1 and max(map(count,targets.values()))>SOFT:
        dropped.append(dict(fact=facts.pop(),reason="joint_960_token_target"))
        targets=render(facts)
    if max(map(count,targets.values()))>HARD:
        dropped.append(dict(fact=facts.pop(),reason="hard_1024_token_limit"))
        targets=render(facts)
    return facts,targets,dropped


def training_tokens(tok, row):
    writer=paper.writer_for(row["format"],checked.AUTO_PROMPT_VERSION)
    prompt=tok.encode(fit._prompt(tok,writer,row["previous"],row["chunk"],HARD),add_special_tokens=False)
    answer=tok.encode(row["target"],add_special_tokens=False)+[tok.eos_token_id]
    if len(prompt)+len(answer)>FULL:
        raise io.AuditError("full writer sequence exceeds 4608 tokens")
    return reader.supervised_tokens(prompt,answer)


def execute_step(previous,chunk,step,tok,prompt,generate,record_attempt):
    """At most two calls. After the second, keep only independently valid facts."""
    attempts=[]
    selected=[]
    for attempt in range(2):
        request=messages(previous,chunk,prompt,repair=bool(attempt))
        raw,usage=generate(request)
        selected,rejections,proposed=validate(raw,previous,chunk,step)
        event=dict(attempt=attempt+1,request=request,output=raw,usage=usage,rejections=rejections,proposed=proposed)
        record_attempt(event)
        attempts.append(event)
        if not rejections:
            break
    count=lambda s:len(tok.encode(s,add_special_tokens=False))
    used_previous_on_failure=bool(attempts[-1]["rejections"] and not selected and previous)
    ordered=previous if used_previous_on_failure else selected
    state,values,drops=pack(ordered,count)
    state_ids={f["id"] for f in state}
    old_ids={f["id"] for f in previous}
    added=[f for f in state if f["id"] not in old_ids]
    removals=[dict(fact=f,reason="omitted_by_teacher") for f in previous
              if f["id"] not in state_ids and f["id"] not in {x["fact"]["id"] for x in drops}]
    prior=render(previous)
    rows=[dict(format=fmt,previous=prior[fmt],chunk=chunk,target=values[fmt]) for fmt in FORMATS]
    for row in rows:
        row["full_sequence_tokens"]=len(training_tokens(tok,row)[0])
    return dict(index=step,attempts=attempts,accepted=state,prior=previous,chunk=chunk,rows=rows,
                added=added,dropped=drops+removals,empty_target=not state,
                prior_fallback=used_previous_on_failure,teacher_valid_claims=len(selected),
                stored_tokens={fmt:count(values[fmt]) for fmt in FORMATS})
