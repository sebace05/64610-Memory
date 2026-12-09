"""CPU-only tests for the exact teacher request, recovery and packing path."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path.cwd()))
from game_memory import evaluation_io as io, model_runtime as runtime
from offset_checkpoint import execute_step, messages, pack, render, validate, validate_quantities

ROOT=Path(__file__).resolve().parent
TOK=ROOT.parent/"qasper-1024-heldout-replication"/"handoff"/"model-snapshot"/runtime.REVISION


def proposal(chunk, claim, section, quote):
    start=chunk.index(quote)
    return dict(claim=claim,section=section,span=dict(start=start,end=start+len(quote)))


def reply(retained=(), new=(),priority=()):
    return json.dumps(dict(retained=list(retained),new=list(new),priority=list(priority)),ensure_ascii=False)


def preflight():
    tok=runtime.cached_tokenizer(TOK)
    count=lambda s:len(tok.encode(s,add_special_tokens=False))
    chunk="The VQA study tested visual reasoning. The benchmark includes 248,349 training questions and 14,000 images."
    a=proposal(chunk,"The VQA study tested visual reasoning.","task","The VQA study tested visual reasoning.")
    b=proposal(chunk,"The benchmark includes 248,349 training questions.","data",
               "The benchmark includes 248,349 training questions and 14,000 images.")
    # Numeric and unit guards conservatively preserve recognized quantities.
    validate_quantities("The model used 512 tokens and ran for 5 ms.","The model used 512 tokens and ran for 5 ms.")
    changed=proposal(chunk,"The benchmark includes 243,349 training questions.","data",
                     "The benchmark includes 248,349 training questions and 14,000 images.")
    changed_unit=proposal(chunk,"The benchmark has 14,000 examples.","data",
                          "The benchmark includes 248,349 training questions and 14,000 images.")
    tests=[
        (reply(new=[changed],priority=["new:0"]),"number missing"),
        (reply(new=[changed_unit],priority=["new:0"]),"unit missing"),
        (reply(new=[dict(a,span=dict(start=0,end=900))],priority=["new:0"]),"span_outside"),
        (reply(retained=["later"],priority=["later"]),"unknown_or_duplicate"),
        (reply(new=[b],priority=["new:0","new:0"]),"invalid_or_duplicate"),
        (reply(new=[b],priority=[]),"missing_priority_id"),
        ('{"new":[],"new":[],"priority":[],"retained":[]}',"duplicate_json_key"),
    ]
    for response,reason in tests:
        _,errors,_=validate(response,[],chunk,0)
        assert any(reason in e["reason"] for e in errors), errors
    outputs=iter([reply(new=[a,changed],priority=["new:0","new:1"]),
                  reply(new=[a,b],priority=["new:1","new:0"])])
    observed=[]
    def generator(request):
        payload=json.loads(request[1]["content"])
        assert payload==dict(previous_facts=[],current_chunk=chunk)
        return next(outputs),dict(input_tokens=5,output_tokens=5)
    result=execute_step([],chunk,0,tok,"Test prompt",generator,observed.append)
    assert len(observed)==2 and len(result["accepted"])==2
    assert "failed validation" in observed[1]["request"][0]["content"]
    assert list(json.loads(render(result["accepted"])["json"]))==["task","data"]
    visible=json.loads(messages(result["accepted"],"A distinct current chunk.", "Test prompt")[1]["content"])
    assert visible["current_chunk"]=="A distinct current chunk."
    assert all(set(x)=={"id","claim","span"} for x in visible["previous_facts"])
    partial=iter([reply(new=[changed_unit,a],priority=["new:0","new:1"])]*2)
    recovered=execute_step([],chunk,0,tok,"Test prompt",lambda _: (next(partial),{}),lambda _:None)
    assert len(recovered["attempts"])==2 and [f["claim"] for f in recovered["accepted"]]==[a["claim"]]
    # Budget pressure must remove the identical suffix in both formats.
    ranked=[dict(id=str(i),claim=f"Distinct claim {i} for the model. " + "memory "*30,section="results")
            for i in range(75)]
    keep,targets,drops=pack(ranked,count)
    assert len(keep)+len(drops)==len(ranked)
    assert keep==ranked[:len(keep)] and drops[0]["fact"]==ranked[-1]
    assert all(count(text)<=960 for text in targets.values())
    assert [f["claim"] for f in keep]==json.loads(targets["json"])["results"]
    print("7 failure cases, one repair, partial recovery, causal payload, format order and joint packing verified.")


if __name__=="__main__":
    preflight()
