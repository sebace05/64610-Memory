import pytest

from scripts import analyze_qasper_replication as analysis


def test_alias_tracing_respects_token_and_json_field_boundaries():
    assert not analysis.mentions("normalization", "prose", ["no"])
    assert not analysis.mentions('{"method":"deep","name":"dive"}', "json", ["deep dive"])
    assert analysis.mentions('{"method":"English–Japanese"}', "json", ["english-japanese"])
    assert analysis.mentions("PAR score = 3.2", "prose", ["par score"])


def test_upstream_replay_rejects_inflated_score_for_partial_list():
    scores={"q":{"prose":{"prediction":"red","f1":2/3}}}
    gold={"q":{"answers":["red blue"]}}
    assert analysis.rescore_upstream(scores,gold)["predictions"] == 1
    scores["q"]["prose"]["f1"]=1
    with pytest.raises(analysis.io.AuditError,match="upstream"):
        analysis.rescore_upstream(scores,gold)


def test_article_bootstrap_stays_paired_when_both_methods_vary_by_article():
    ids=["paper1","paper2"]
    sample={"eligible_pool":{i:{"stratum":"same","questions":[{"id":i+"a"},{"id":i+"b"}]} for i in ids}}
    scores={i+suffix:{arm:{"f1":float(i=="paper2"),"exact_match":i=="paper2"} for arm in ("prose","json")}
            for i in ids for suffix in ("a","b")}
    out=analysis.score_cohort(ids,scores,sample,("prose","json"))
    interval=out["paired_intervals"]["json-minus-prose"]
    assert out["questions"]==4 and out["metrics"]["prose"]["f1"]==50
    assert interval["estimate"]==interval["lower"]==interval["upper"]==0
