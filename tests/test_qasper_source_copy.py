import pytest

from game_memory import longbench_qasper as q
from game_memory import qasper_source_copy as copy
from game_memory.components import MemoryContext
from scripts import qasper_writer_reliability as study
from test_checked_paper_memory import ScriptedModel


def test_selected_values_keep_roles_and_priority_only_controls_eviction():
    old = "Control counted 8.\nRun B had 10."
    chunk = "[Paragraph 2; Results]\nRun C had 12 kg. Run D had 14 kg."
    choices, count = copy.candidates(old, chunk)
    assert choices == ["Control counted 8.", "Run B had 10.", "Run C had 12 kg.", "Run D had 14 kg."]
    assert copy.copy_ranked(choices, count, "4,2,4", 32, len) == "Run B had 10.\nRun D had 14 kg."
    assert copy.copy_ranked(choices, count, "3", 100, len) == old + "\nRun C had 12 kg."
    assert copy.copy_ranked(choices, count, "NONE", 100, len) == old
    assert copy.statements("Jones et al. used 3.5 kg. Each bag was weighed.") == [
        "Jones et al. used 3.5 kg.",
        "Each bag was weighed.",
    ]
    with pytest.raises(ValueError):
        copy.copy_ranked(choices, count, "99", 100, len)


def test_source_copy_replays_true_selection_and_repairs_without_questions(tmp_path):
    source = "Corpus A has 17 samples. Corpus B has 30 samples."
    jobs = [
        dict(kind="writer", unit_id="write", context_key="p", format="prose", chunk_index=0),
        dict(kind="reader", unit_id="read", context_key="p", condition="prose", question_index=0, id="q"),
    ]
    data = dict(
        namespace="unit",
        manifest_sha256="fixture",
        stage="source_copy_matched_papers_v1",
        settings={"writer_prompt": copy.VERSION},
        contexts={"p": dict(context=source, chunks=[source], tails={})},
        questions=[dict(id="q", input="Which has thirty?", context_key="p")],
        template="{context}\n{input}",
        jobs=jobs,
    )
    model = ScriptedModel(["made up", "2", "Corpus B"])
    model.metadata = {"is_fake": True}
    units = tmp_path / "units"
    status = q._run_shard(
        data,
        tmp_path / "worker",
        commit=lambda: None,
        loader=lambda _: model,
        deadline=float("inf"),
        clock=lambda: 1.0,
        units_root=units,
        limits=study.replication.LIMITS,
    )
    assert status["complete"] and status["delegated_calls"] == 3
    summaries, writes, _ = q._audit_coverage(
        data, units, real=False, count=len, limits=study.replication.LIMITS
    )
    assert writes[0]["state"] == "Corpus B has 30 samples." and summaries[-1]["answer"] == "Corpus B"
    assert all(
        "Which has thirty?" not in text.content for messages, _ in model.calls[:2] for text in messages
    )
    fallback = copy.SourceCopyWriter().update(
        "Old claim.", source, MemoryContext(200), ScriptedModel(["0"] * 3)
    )
    assert fallback.memory == "Old claim." and "fallback" in fallback.events[-1]


def test_matched_edits_remove_the_same_complete_lines_and_trace_counts_recovery():
    from scripts.analyze_qasper_source_copy import trajectory
    from scripts.qasper_source_copy_interventions import paired_append

    initial = "First claim.\nSecond claim.\nThird claim."
    a, b, n = paired_append(initial, "Matched fact", "Placebo fact", len, 39)
    assert a == "First claim.\nSecond claim.\nMatched fact"
    assert b == "First claim.\nSecond claim.\nPlacebo fact" and n == 1
    assert trajectory("IPSSIPS") == dict(first=3, ever=True, loss_events=1, lost_by_end=False, final=True)
    with pytest.raises(ValueError):
        paired_append(initial, "too long", "fits", len, 4)


def test_reordering_keeps_context_and_scoring_rejects_unpaired_questions():
    from game_memory.evaluation_io import AuditError
    from scripts.analyze_qasper_source_copy import compare, single_label
    from scripts.qasper_source_copy_position import move_to_end

    note = "Method A\nResult A\nMethod B\nResult B"
    assert move_to_end(note, [2, 0]) == "Result A\nResult B\nMethod A\nMethod B"
    with pytest.raises(ValueError):
        move_to_end(note, [4])
    assert single_label("S S S", "SPI") == ("S", "repeated")
    assert single_label("S I", "SPI") == (None, "invalid")
    rows = [dict(paper="a", qid=k, arm=a, correct=True) for k, a in (("q1", "copy"), ("q2", "v4"))]
    with pytest.raises(AuditError, match="unmatched"):
        compare(rows, "correct", {"a": "short"}, ("copy", "v4"))
