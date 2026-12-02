import json
import zipfile

import pytest

from game_memory import qasper_replication as study
from game_memory.components import MemoryContext
from test_checked_paper_memory import ScriptedModel
from test_qasper_tool_pilot import fixture


def test_bare_json_goes_directly_to_checker_and_repairs_syntax_and_size():
    writer = study.q.paper.writer_for("json", study.writer.AUTO_PROMPT_VERSION)
    model = ScriptedModel(['{"n": 17', '{"note":"' + "x"*100 + '"}', ' { "n": 17 } '])
    result = writer.update("{}", "The sample has 17 observations.", MemoryContext(50), model)
    assert result.memory == '{"n":17}'
    reports = [json.loads(e.split(":", 1)[1]) for e in result.events if e.startswith("notebook_check:")]
    assert [r["reason"] for r in reports] == ["malformed_json", "over_budget:111>50", None]
    assert "line 1, column 9" in model.calls[1][0][-1].content
    assert "Remove at least 61 tokens" in model.calls[2][0][-1].content
    assert "memory_repair_json_canonicalized" in result.events
    assert "check_notebook" in model.calls[0][0][0].content


def test_rejected_prose_stays_verbatim_until_new_candidate_passes():
    writer = study.writer.AUTO_WRITERS["prose"]()
    result = writer.update(" kept ", "paper", MemoryContext(10), ScriptedModel(["x"*11]*3))
    assert result.memory == " kept " and result.events[-1] == "memory_fallback:previous_valid_memory"
    valid = writer.update(" kept ", "paper", MemoryContext(10), ScriptedModel([" new \n"]))
    assert valid.memory == " new \n"


def test_repeated_cohort_skips_shared_references_and_complete_raw_chains_replay(tmp_path):
    _, data = fixture()
    repeat = next(iter(data["contexts"].values()))["article_id"]
    data.update(version=study.VERSION, namespace=study.VERSION+"/fixture", settings=study.settings(),
                development_article=repeat, parent_manifest=study.PARENT)
    data["jobs"] = study.jobs(data)
    expected = [j for j in data["jobs"] if j["kind"] == "reader"]
    assert len(expected) == 4 + 7*10
    assert {j["condition"] for j in expected if j["article_id"] == repeat} == {"prose", "json"}
    assert {j["condition"] for j in expected if j["article_id"] != repeat} == set(study.q.CONDITIONS)
    model = ScriptedModel('{"evidence":17}' for _ in data["jobs"])
    model.metadata = {"is_fake": True}
    status = study.run_shard(data, tmp_path/"eval", units_root=tmp_path/"units", loader=lambda _:model)
    assert status["complete"] and status["delegated_calls"] == len(data["jobs"])
    with zipfile.ZipFile(tmp_path/"eval/units.zip") as archive:
        archive.extractall(tmp_path/"replay")
    _, writes, _ = study.q._audit_coverage(data, tmp_path/"replay/units", count=len, tok=None, real=False, limits=study.LIMITS)
    assert all(w["update_events"][-1] == "memory_accepted" for w in writes)
    data["questions"][0]["answers"] = ["private"]
    with pytest.raises(study.io.AuditError, match="isolation"):
        study.validate(data)


def test_article_partition_has_no_repeats_or_lost_articles():
    selection = {"eligible_pool": {str(i): {"chunks": ["c"]*(2+i%5)} for i in range(48)},
                 "selected_ids": [str(i) for i in range(8)]}
    blocks = study.block_articles(selection)
    assert [block[0] for block in blocks] == selection["selected_ids"]
    all_ids = [article for block in blocks for article in block]
    assert len(all_ids) == len(set(all_ids)) == 48 and set(all_ids) == set(selection["eligible_pool"])


def test_hardware_retry_requires_evidence_no_model_was_loaded(tmp_path):
    folder = tmp_path/"collection-0/download/evaluation"
    folder.mkdir(parents=True)
    study.io.save(folder/"runtime-cache.json", {"runtime": {"gpu": "NVIDIA A10G"}})
    study.io.save(folder.parent/"worker-outcome.json", {"delegated_calls": 0})
    assert not study.wrong_gpu_before_inference(tmp_path)
    study.io.save(tmp_path/"budget-reconciled.json", {"charged_seconds": 20})
    assert study.wrong_gpu_before_inference(tmp_path)
    study.io.save(folder/"model.json", {"loaded": True})
    assert not study.wrong_gpu_before_inference(tmp_path)
