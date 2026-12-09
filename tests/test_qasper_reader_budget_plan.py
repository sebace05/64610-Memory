import json
import pytest

from game_memory import evaluation_io as io
from scripts import qasper_reader_budget_plan as plan


@pytest.mark.parametrize("paper,source,qid", [
    ("old","fresh","fresh-q"), ("new","known","fresh-q"), ("new","fresh","known-q"),
])
def test_cross_fold_identity_fails_even_after_renaming(paper,source,qid):
    with pytest.raises(io.AuditError,match="overlap"):
        plan.assert_disjoint({"old":{"source_sha256":"known","qids":["known-q"]}},
                             {paper:{"source_sha256":source}},{paper:[{"id":qid}]})


def test_owner_grant_bound_to_freeze_and_aggregate_resource_limit(tmp_path,monkeypatch):
    directory = tmp_path/"plan"
    directory.mkdir()
    io.save(directory/"plan.json",{"frozen":True})
    monkeypatch.setattr(plan,"verify_plan",lambda _:{"total_gpu_seconds":86400})
    with pytest.raises(FileNotFoundError):
        plan.authority(directory,"training")
    grant = {"plan_sha256":io.sha(directory/"plan.json"),"instruction":"Authorize this pilot",
             "total_gpu_seconds":100,"training_gpu_seconds":90,"evaluation_gpu_seconds":11}
    io.save(tmp_path/"authority.json",grant)
    with pytest.raises(io.AuditError,match="allocated"):
        plan.authority(directory,"training")
    grant["total_gpu_seconds"]=101
    (tmp_path/"authority.json").write_text(json.dumps(grant))
    assert plan.authority(directory,"training")==90
    (directory/"plan.json").write_text("{}")
    with pytest.raises(io.AuditError,match="different frozen"):
        plan.authority(directory,"evaluation")


def test_same_normalized_body_fails_even_with_distinct_ids_and_renderings():
    training = {"a":dict(source_sha256="first",qids=["q1"],scrolls_body_sha256="same-body")}
    with pytest.raises(io.AuditError,match="SCROLLS"):
        plan.assert_disjoint(training,{"b":{"source_sha256":"second"}},{"b":[{"id":"q2"}]},{"b":"same-body"})
