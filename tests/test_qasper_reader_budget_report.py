from itertools import product
import json
from types import SimpleNamespace

import pytest

from game_memory import evaluation_io as io
from game_memory import qasper_reader_budget_report as reporting


def test_paired_interaction_and_whole_paper_question_weighting():
    cells = {(r,f,b): 0 for r,f,b in product(reporting.READERS,reporting.FORMATS,reporting.BUDGETS)}
    cells["adapter","prose",8192] = 85
    cells["adapter","json",8192] = 35
    cells["adapter","prose",2048] = 50
    cells["adapter","json",2048] = 60
    effects = reporting.group_contrasts(cells)
    assert effects["adapter/8192-2048/prose-json"] == 60
    assert effects["adapter-stock/8192-2048/prose-json"] == 60
    assert effects["adapter-stock/8192/prose"] == 85
    assert effects["adapter-stock/8192/json"] == 35
    assert effects["adapter-stock/8192/recent"] == 0
    sample = {"short":[{"contrast":100}],"many":[{"contrast":0}] * 9}
    ci = reporting.intervals(sample,{"short":"S","many":"S"},500)["contrast"]
    assert ci == dict(estimate_pp=10,lower95_pp=0,upper95_pp=100)
    # With one paper in each stratum every draw retains both, with all their questions.
    assert reporting.intervals(sample,{"short":"A","many":"B"},10)["contrast"] == dict(
        estimate_pp=10, lower95_pp=10, upper95_pp=10)


def tiny_run(root):
    plan, run = root/"plan",root/"run"
    plan.mkdir()
    (run/"packet").mkdir(parents=True)
    io.save(plan/"questions.json", {"p":[dict(id="q",question="Which?",aliases=["blue"])]})
    io.save(plan/"papers.json",{"p":dict(stratum="short")})
    io.save(plan/"plan.json", dict(budgets=list(reporting.BUDGETS),diagnostic_papers=["p"],
        diagnostic_qids={"p":["q"]},files={n:io.sha(plan/n) for n in ("questions.json","papers.json")}))
    tails = {str(b):dict(text="blue", tokens=1) for b in reporting.BUDGETS}
    io.save(run/"packet"/"public.json",dict(contexts={"p":dict(context="blue cat",chunks=["blue"," cat"],tails=tails)}))
    predictions, updates = [],[]
    for f,b in product(reporting.FORMATS,reporting.BUDGETS):
        notes = ["blue", "cat" if f=="json" else "blue"]
        if f!="recent":
            for i,note in enumerate(notes):
                unit = f"w-{f}-{b}-{i}"
                unitdir=run/"raw"/"units"/unit
                unitdir.mkdir(parents=True)
                io.save(unitdir/"summary.json",dict(state=note))
                updates.append(dict(paper="p",representation=f,budget=b,chunk_index=i,unit_id=unit,
                    stored_tokens=1,previous_state_sha256=reporting.q.text_sha(notes[i-1] if i else ""),
                    state_sha256=reporting.q.text_sha(note), calls=1, repairs=0, fallback=False,input_tokens=10,
                    output_tokens=2,generation_seconds=1,end_to_end_seconds=2))
        for r in reporting.READERS:
            predictions.append(dict(paper="p",qid="q",reader=r,representation=f,budget=b,
                context_sha256=reporting.q.text_sha(notes[-1]),prompt_sha256=io.digest([f,b,notes[-1]]),
                answer="unanswerable" if f!="json" else "red", context_tokens=1,
                input_tokens=5,output_tokens=1,generation_seconds=.5,end_to_end_seconds=1))
    io.save(run/"evaluation.json",dict(plan_sha256=io.sha(plan/"plan.json"),public_sha256=io.sha(run/"packet/public.json"),
        complete=True,allocation_seconds=99,reserved_gpu_seconds=120,adapter_sha256="adapter",
        writer_updates=updates,predictions=predictions))
    return plan,run


@pytest.mark.parametrize("source_status", ["answerable","limited","ambiguous"])
def test_masked_diagnostics_and_reproducible_interpretable_failure(tmp_path,source_status):
    plan,run = tiny_run(tmp_path)
    args = SimpleNamespace(action="evidence",plan=plan,run=run,output=tmp_path/"evidence.json")
    reporting.run(args)
    ep = io.read(args.output)
    assert all(set(case)=={"question_key","context"} for case in ep["cases"].values())
    assert len(ep["cases"]) == 2
    args.evidence_labels=tmp_path/"evidence-labels.json"
    io.save(args.evidence_labels,dict(packet_sha256=io.digest(ep),reviewer="e",
        sources={k:dict(status=source_status,quotes=["blue cat"],reason="Reviewed the full rendered paper.")
                 for k in ep["questions"]},cases={
        k:dict(support="sufficient" if case["context"]=="blue" else "insufficient",reason="Color question.",
               quotes=["blue"] if case["context"]=="blue" else []) for k,case in ep["cases"].items()}))
    args.action,args.output = "answers",tmp_path/"answers.json"
    reporting.run(args)
    ap=io.read(args.output)
    args.answer_labels=tmp_path/"answer-labels.json"
    io.save(args.answer_labels,dict(packet_sha256=io.digest(ap),reviewer="r",cases={
        k:dict(outcome="abstain" if case["answer"]=="unanswerable" else "wrong",
               assertion="none" if case["answer"]=="unanswerable" else "unsupported",reason="Compared exact color.")
        for k,case in ap["cases"].items()}))
    args.action,args.output="report",tmp_path/"report"
    reporting.run(args)
    result=io.read(args.output/"metrics.json")
    assert result["diagnostics"]["by_arm"]["stock/json/2048"]["unsupported_on_insufficient"]["numerator"]==1
    assert result["diagnostics"]["by_arm"]["adapter/prose/8192"]["false_abstention"]["denominator"]==int(source_status=="answerable")
    assert result["diagnostics"]["by_arm"]["adapter/json/8192"]["false_abstention"]["fraction"] is None
    if source_status=="answerable":
        assert result["diagnostics"]["examples"]["lost_evidence_by_final_update"]["states"]==["sufficient","insufficient"]
    else:
        assert "lost_evidence_by_final_update" not in result["diagnostics"]["examples"]
        assert "never_sufficient" not in result["diagnostics"]["examples"]
    assert result["diagnostics"]["source_reviews"]["p/q"]["status"]==source_status
    assert result["accounting"]["by_arm"]["writer/prose/2048"]["updates"]==2
    assert (args.output/"report.md").is_file()


def test_incomplete_cells_and_diagnostic_binding_fail(tmp_path):
    plan,run = tiny_run(tmp_path)
    study = reporting.load_study(plan,run)
    ep,_=reporting.evidence_packet(study,run)
    f=tmp_path/"invalid.json"
    io.save(f,dict(reviewer="e",packet_sha256="wrong",cases={}))
    with pytest.raises(io.AuditError,match="mismatched"):
        reporting.read_judgments(ep,f)
    ledger=io.read(run/"evaluation.json")
    ledger["predictions"].pop()
    (run/"evaluation.json").write_text(json.dumps(ledger))
    with pytest.raises(io.AuditError,match="paired reader coverage"):
        reporting.load_study(plan,run)


@pytest.mark.parametrize("field,value,error", [
    ("prompt_sha256",io.digest("swapped question"),"reader prompts differ"),
    ("context_tokens",2049,"exceeds the budget"),
])
def test_report_rejects_tampered_audited_reader_context(tmp_path,field,value,error):
    plan,run=tiny_run(tmp_path)
    path=run/"evaluation.json"
    ledger=io.read(path)
    row=next(r for r in ledger["predictions"] if r["reader"]=="adapter" and r["budget"]==2048)
    row[field]=value
    path.write_text(json.dumps(ledger))
    with pytest.raises(io.AuditError,match=error):
        reporting.load_study(plan,run)


def test_source_judgment_requires_complete_roster_and_verbatim_source(tmp_path):
    plan,run=tiny_run(tmp_path)
    ep,_=reporting.evidence_packet(reporting.load_study(plan,run),run)
    labels=dict(reviewer="e",packet_sha256=io.digest(ep),cases=dict.fromkeys(ep["cases"]))
    path=tmp_path/"labels.json"
    io.save(path,labels)
    with pytest.raises(io.AuditError,match="full-paper judgment"):
        reporting.read_judgments(ep,path)
    labels["sources"]={k:dict(status="answerable",quotes=["missing table"],reason="checked") for k in ep["questions"]}
    path.write_text(json.dumps(labels))
    with pytest.raises(io.AuditError,match="exact source quotations"):
        reporting.read_judgments(ep,path)
