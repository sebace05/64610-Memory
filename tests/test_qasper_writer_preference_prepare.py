import pytest

from game_memory import evaluation_io as io
from scripts import qasper_writer_preference_prepare as prep


def case():
    article = dict(title="A study", abstract="word " * 480, full_text=[], qas=[{"question_id": "q"}])
    source, _ = prep.run.sample.render_article(article)
    record = dict(source_sha256=prep.q.text_sha(source), source_tokens=len(source),
                  stratum="2049-4096", qids=["q"])
    return article, source, record


def test_source_only_final_branch_is_lossless_and_excludes_question_metadata():
    article, source, record = case()
    writers, questions = prep.branch_inputs({"p": article}, {"p": record}, set(), len)
    writer = writers["p"]
    assert "".join(writer["chunks"]) == source
    assert writer["final_chunk_index"] == len(writer["chunks"]) - 1 > 0
    assert writer["chunk_sha256"] == [prep.q.text_sha(c) for c in writer["chunks"]]
    assert set(writer) == {"source_sha256", "stratum", "source_tokens", "chunks", "chunk_sha256",
                           "final_chunk_index"}
    assert questions == {"p": ["q"]}


def test_reserved_question_and_duplicate_body_are_rejected():
    article, _, record = case()
    with pytest.raises(io.AuditError, match="identity"):
        prep.branch_inputs({"p": article}, {"p": record}, {"q"}, len)
    copy = {**article, "qas": [{"question_id": "other"}]}
    with pytest.raises(io.AuditError, match="identity"):
        prep.branch_inputs({"p": article, "p2": copy}, {"p": record, "p2": {**record, "qids": ["other"]}},
                           set(), len)


def test_existing_preparation_is_immutable(tmp_path):
    (tmp_path / "marker").write_bytes(b"kept")
    with pytest.raises(FileExistsError):
        prep.prepare(tmp_path)
    assert (tmp_path / "marker").read_bytes() == b"kept"
