import pytest

from game_memory import evaluation_io as io
from scripts import qasper_writer_preference_decision as decision


def pilot():
    refs, outcomes = {}, {}
    reviews = [dict(reviewer=name, papers={}) for name in ("one", "two")]
    for i in range(24):
        pid = str(i)
        qids = [f"{pid}-{j}" for j in range(20)]
        refs[pid] = {qid: ["yes"] for qid in qids}
        if i >= 8:
            outcomes[pid] = dict(status="fallback", reason="exhausted attempts")
            continue
        notes = [io.digest([pid, side]) for side in (0, 1)]
        branches = []
        for note, correct in zip(notes, [11, 14]):
            branches.append(dict(prompt_sha256=io.digest(pid), note_sha256=note,
                                 predictions={qid: "yes" if j < correct else "no"
                                              for j, qid in enumerate(qids)}))
        outcomes[pid] = dict(status="complete", branches=branches)
        for idx, r in enumerate(reviews):
            r["papers"][pid] = dict(notes=notes[::-1] if idx else notes,
                                    pick="first" if idx else "second", material_errors=[False, False],
                                    reason="Preserves the source qualifier.")
    reviews[1]["papers"]["0"]["pick"] = "unclear"
    reviews[0]["papers"]["1"]["material_errors"][1] = True
    return refs, outcomes, reviews


def test_boundary_and_failures_retained():
    refs, outcomes, reviews = pilot()
    receipt = decision.tally(refs, outcomes, reviews, 60)
    assert receipt["decision"] == "consider_larger_collection"
    assert receipt["compute_authorized"] is False
    assert (receipt["margin_eligible"], receipt["admitted_count"]) == (8, 6)
    assert receipt["allocation_seconds_per_admitted_pair"] == 10
    assert receipt["dispositions"] == dict(fallback=16, admitted=6, winner_material_error=1,
                                          unconfirmed_preference=1)
    reviews[0]["papers"]["2"]["pick"] = "tie"
    assert decision.tally(refs, outcomes, reviews, 60)["decision"] == "stop_collection"


def test_incomplete_comparisons_never_yield_recommendation():
    refs, outcomes, reviews = pilot()
    outcomes["0"]["branches"][1]["prompt_sha256"] = io.digest("wrong prefix")
    with pytest.raises(io.AuditError, match="same prompt"):
        decision.tally(refs, outcomes, reviews, 5)
    refs, outcomes, reviews = pilot()
    del outcomes["0"]["branches"][1]["predictions"]["0-0"]
    with pytest.raises(io.AuditError, match="coverage"):
        decision.tally(refs, outcomes, reviews, 5)
    refs, outcomes, reviews = pilot()
    outcomes["9"]["status"] = "unknown"
    with pytest.raises(io.AuditError, match="Unresolved"):
        decision.tally(refs, outcomes, reviews, 5)
    del outcomes["9"]
    with pytest.raises(io.AuditError, match="Every frozen paper"):
        decision.tally(refs, outcomes, reviews, 5)


def test_unblinding_requires_complete_distinct_judgments_bound_to_the_notes():
    refs, outcomes, reviews = pilot()
    with pytest.raises(io.AuditError, match="distinct"):
        decision.tally(refs, outcomes, [reviews[0], reviews[0]], 1)
    reviews[0]["papers"]["0"]["notes"][0] = io.digest("another text")
    with pytest.raises(io.AuditError, match="mismatched"):
        decision.tally(refs, outcomes, reviews, 1)


def test_file_entrypoint_checks_seals_and_replays_native_answers(tmp_path, monkeypatch):
    prep, results = tmp_path / "prep", tmp_path / "results"
    prep.mkdir()
    results.mkdir()
    refs, outcomes, reviews = pilot()
    io.save(prep / "writer-inputs.json", {p: {} for p in refs})
    io.save(prep / "private-questions.json", {p: list(by_qid) for p, by_qid in refs.items()})
    def files(root):
        return {p.name: io.sha(p) for p in root.iterdir()}
    io.save(prep / "manifest.json", dict(files=files(prep)))
    io.save(results / "outcomes.json", outcomes)
    for i, review in enumerate(reviews, 1):
        io.save(results / f"review-{i}.json", review)
    io.save(results / "audit.json", dict(files=files(results), traces_verified=True, blinding_verified=True,
                                        manifest_sha256=io.sha(prep / "manifest.json"), allocation_seconds=1))
    native = {p: dict(qas=[dict(question_id=qid, answers=[dict(answer=dict(unanswerable=False, yes_no=True))])
                          for qid in by_qid]) for p, by_qid in refs.items()}
    monkeypatch.setattr(decision, "load_training", lambda _: native)
    assert decision.decide(prep, results)["admitted_count"] == 6
    with (results / "review-1.json").open("a") as f:
        f.write("\n")
    with pytest.raises(io.AuditError, match="Sealed review-1"):
        decision.decide(prep, results)
