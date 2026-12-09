import json

import pytest

from game_memory import evaluation_io as io
from scripts import qasper_writer_preference_audit as audit


@pytest.fixture
def archive(tmp_path):
    source = dict(paper="p", question="Which city?", source_status="answerable",
                  native_refs=["Boston"], tag="1.1")
    io.save(tmp_path / "source-review.json", {"rows": {"q": source}})
    io.save(tmp_path / "selection.json", {"papers": {"p": {"qids": ["q"]}}})
    io.save(tmp_path / "chains.json", {"p": {a: ["first", "final"] for a in ("copy", "v4", "recent")}})
    io.save(tmp_path / "trajectory-key.json", {"p": ["copy", "v4", "recent"]})
    io.save(tmp_path / "final-evidence.json", dict(
        grades={"1.1": {"A": "SI", "B": "IS", "C": "PP"}},
        chains_sha256=io.sha(tmp_path / "chains.json"),
        source_sha256=io.sha(tmp_path / "source-review.json"),
    ))
    rows = [
        dict(arm="copy", prediction="Boston", grade="C", f1=1.0, path="SI", final=False),
        dict(arm="v4", prediction="wrong", grade="W", f1=0.0, path="IS", final=True),
    ]
    for row in rows:
        row.update(qid="q", grounded=False, **source)
    io.save(tmp_path / "observations.json", rows)
    return tmp_path


def test_f1_winner_can_have_less_evidence_and_equal_grounded_score(archive):
    summary = audit.audit(archive)
    assert summary["papers"] == summary["questions"] == summary["qualifying_papers"] == 1
    assert summary["qualifying"][0]["winner"] == "copy"
    assert summary["final_evidence"] == {"higher": 0, "equal": 0, "lower": 1}
    assert summary["grounded_qa"] == {"higher": 0, "equal": 1, "lower": 0}


@pytest.mark.parametrize(("corruption", "message"), [
    ("missing", "Incomplete paired"), ("duplicate", "Duplicate"), ("path", "evidence trajectory"),
    ("prediction", "F1 differs"), ("state", "reviewed snapshot"),
])
def test_rejects_incomplete_or_inconsistent_comparison(archive, corruption, message):
    file = archive / "observations.json"
    rows = io.read(file)
    if corruption == "missing":
        rows.pop()
    elif corruption == "duplicate":
        rows.append(rows[0])
    elif corruption == "path":
        rows[0]["path"] = "II"
    elif corruption == "prediction":
        rows[0]["prediction"] = "California"
    else:
        (archive / "chains.json").write_text("{}")
    file.write_text(json.dumps(rows))
    with pytest.raises(io.AuditError, match=message):
        audit.audit(archive)
