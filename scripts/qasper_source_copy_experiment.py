"""Prepare fresh, matched source-copy, v4 and recent-text QA runs. Keep annotation files local."""

from pathlib import Path

from game_memory import checked_paper_memory as checked
from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import paper_memory as paper
from game_memory import qasper_source_copy as copy
from scripts import qasper_all_questions as run
from scripts import qasper_fresh_confirmation as fresh
from scripts import qasper_notebook_diagnosis as diagnosis
from scripts import qasper_writer_reliability as study


ROOT = Path("artifacts/qasper-source-copy-v1")
SELECTION = ROOT / "selection.json"
AUTHORITY = (
    "run this experiment then and report the results and continue with next steps. let's get this done!"
)
STAGES = {arm: ROOT / ("qasper-sourcecopy-" + arm + "-r01") for arm in ("v4", "copy", "controls")}
PROTOCOL = dict(
    primary="Grounded accuracy, equally weighted papers, on all original questions. Correct answers need sufficient notebook evidence. Correct abstentions count on questions confirmed unavailable in the rendered body. Mask arms for source, evidence and answer judgments.",
    comparison="Source-copy prose versus v4 prose and contiguous recent 2048 source tokens. One question-blind shared note per paper per arm. Same pinned greedy Qwen reader and prompt. Same 2048-token chunks and storage. Every paper in the selection is new.",
    diagnostics="Record entire state chains. Track ever sufficient, first sufficient step, subsequent loss, final sufficient, and QA on final sufficient notes, on body-answerable questions. Evaluate normalized exact reference spans separately from semantic sufficiency. Audit masked grades against actual paper passages.",
    next_step="Read the annotated source with the same reader as a positive control. If capture fails, check extraction of source statements and matched recoveries before training. If the note is sufficient and answers fail, repeat with isolated sufficient evidence. Preserve all raw answers and all results.",
    statistics="LongBench maximum-reference token F1 and grounded accuracy. 10000 paired whole-paper bootstrap resamples within fixed length strata, seed 0. Accept a writer as a new baseline only with a positive lower 95% bound on grounded QA versus v4 and no clear deterioration against recent text or increase in unsupported answers.",
    limits="One learned prose format to match the source-copy representation. Development only. AI evidence and answer review, supplemented with deterministic abstention checks. No training or use of the reserved 397-paper test set.",
)


def source_excerpts(source, ranges, count):
    """Return annotated, ordered source evidence within the reader allowance, and disclose omissions."""
    excerpts = []
    omitted = 0
    for start, end in ranges:
        candidate = source[start:end]
        if any(candidate in old for old in excerpts):
            continue
        if count("\n\n".join([*excerpts, candidate])) <= q.BUDGET:
            excerpts.append(candidate)
        else:
            omitted += 1
    return "\n\n".join(excerpts), omitted


def prepare():
    ROOT.mkdir(exist_ok=True)
    if not SELECTION.exists():
        fresh.select(
            SELECTION,
            additional_papers=io.read(fresh.F)["papers"],
            per_stratum=8,
            order_prefix="qasper-source-copy-v1",
        )
    selected = io.read(SELECTION)["papers"]
    native = run.sample.load_training(run.TRAINING)
    count = study.token_counter()
    block = io.read(study.STUDY / "block-03/inputs.json")
    protocol = {**PROTOCOL, "selection_sha256": io.sha(SELECTION)}
    contexts, annotations, controls = {}, {}, []
    for pid, sample in selected.items():
        article = native[pid]
        source, paragraphs = run.sample.render_article(article)
        if q.text_sha(source) != sample["source_sha256"]:
            raise io.AuditError("Selected source differs")
        chunks = paper.chunk_text(source, q.CHUNK, count)
        contexts[pid] = dict(context=source, chunks=chunks, source_tokens=count(source), tails={})
        recent = q.recent_tail(source, count)["text"]
        questions = {item["question_id"]: item for item in article["qas"]}
        rows = {}
        for qid in sample["qids"]:
            item = questions[qid]
            refs, kind = diagnosis.reference_answers(item)
            ranges = diagnosis.source_locations(source, paragraphs, item)
            excerpt, omitted = source_excerpts(source, ranges, count)
            rows[qid] = dict(
                question=item["question"],
                refs=refs,
                kind=kind,
                ranges=ranges,
                excerpt=excerpt,
                omitted=omitted,
            )
            for arm, note in (("recent", recent), ("source", excerpt)):
                controls.append(
                    dict(
                        id=qid,
                        unit_id=f"{pid}-{arm}-{qid}",
                        paper=pid,
                        arm=arm,
                        context=note,
                        question=item["question"],
                    )
                )
        annotations[pid] = dict(questions=rows, stratum=sample["stratum"])
    io.save(ROOT / "evaluator-only.json", annotations)
    io.save(ROOT / "protocol.json", protocol)
    for arm, version in (("v4", checked.AUTO_PROMPT_VERSION), ("copy", copy.VERSION)):
        root = STAGES[arm]
        shards = run.new_shards(root, "source_copy_matched_papers_v1", block, n=6, authority=AUTHORITY)
        for shard in shards:
            shard["settings"]["writer_prompt"] = version
        for pid, context in sorted(contexts.items(), key=lambda x: (-len(x[1]["chunks"]), x[0])):
            shard = min(shards, key=lambda s: len(s["jobs"]))
            shard["contexts"][pid] = context
            for index in range(len(context["chunks"])):
                shard["jobs"].append(
                    dict(
                        kind="writer",
                        unit_id=f"{pid}-w{index:03}",
                        context_key=pid,
                        format="prose",
                        chunk_index=index,
                    )
                )
            for qid, row in annotations[pid]["questions"].items():
                index = len(shard["questions"])
                shard["questions"].append(dict(id=qid, input=row["question"], context_key=pid))
                shard["jobs"].append(
                    dict(
                        kind="reader",
                        unit_id=f"{pid}-r{index:03}",
                        context_key=pid,
                        condition="prose",
                        question_index=index,
                        id=qid,
                    )
                )
        run.freeze(root, shards, {"selection": io.sha(SELECTION)}, protocol, preparation=__file__)
    run.prepare_fixed(
        STAGES["controls"],
        controls,
        protocol=protocol,
        stage="source_copy_controls_v1",
        shards=4,
        authority=AUTHORITY,
        preparation=__file__,
    )
    print(
        f"{len(contexts)} papers; {len(controls)//2} questions; {sum(len(c['chunks']) for c in contexts.values())} writes per learned arm"
    )


if __name__ == "__main__":
    prepare()
