"""Screen source-only QASPER training papers before any scored inference."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path.cwd()))
from game_memory import evaluation_io as io, longbench_qasper as q
from game_memory import model_runtime as runtime, qasper_pilot_sample as sample
from scripts import qasper_reader_rows as reader_rows
from scripts.qasper_notebook_diagnosis import reference_answers

ROOT = Path(__file__).resolve().parent
OLD = Path("artifacts/qasper-1024-heldout-replication")
HANDOFF = OLD / "handoff"
NATIVE = HANDOFF / "artifacts/qasper-reader-v1/source/qasper-train-v0.3.json"
RELEASE = Path("data/longbench-qasper-memory-a10-v1/qasper.jsonl")
VERSION = "qasper-1024-question-type-v1"
PREVIOUS = (
    "artifacts/qasper-reader-budget-v1/cohort/selection.json",
    "artifacts/qasper-reader-sft-v1/selection.json",
    "artifacts/qasper-all-questions-diagnostic/fresh-selection.json",
    "artifacts/qasper-source-copy-v1/selection.json",
)
OLD_POOL = Path("artifacts/qasper-writer-replication/attempt-20261201T2046Z/private-sample.json")
OLD_BUDGET = Path("artifacts/qasper-budget-pilot/attempt-20261130T210512Z/prepared-16q-v2/inference.json")
WRITER_PREP = Path("artifacts/qasper-writer-preference-v1/preparation")
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
DIGITS = r"(?<![\w.])[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?!\d)"
EXACT_QUANTITY = re.compile(
    r"\b(how many|how much|by how|how (?:large|big|long|fast|faster|high)|"
    r"(?:data(?:set)?|corpus|vocabulary|batch|sample|training|test) size|"
    r"(?:percentage|percent|proportion|accuracy|score|precision|recall|perplexity)|"
    r"performance (?:improvement|gain|change)|number of|size of|count of|"
    r"\bhow (?:better|worse)|what (?:were|are|was|is) (?:their |the )?(?:results|performance))\b",
    re.I,
)
NUMERIC_AS_ENTITY = re.compile(r"^(?:which|what)(?: specific)? (?:data(?:sets?)?|corpora|language|model|architecture|baseline|metrics?|methods?)\b", re.I)
EXPLAIN = re.compile(
    r"^(?:why\b|how(?: exactly| specifically)? (?!(?:many|much|large|big|long|fast|high)\b)|"
    r"what (?:is|are|was|were) (?:the |their )?(?:main |key |specific |proposed |"
    r"novel |primary |major )?(?:method(?:ology)?|approach|reason|motivation|purpose|"
    r"idea|finding|contribution|difference|problem|limitation|technique|advantage|"
    r"conclusion|challenge|strategy|task|goal)\b|what makes\b|what does\b|"
    r"describe\b|explain\b)", re.I)
EXPLANATION_REFERENCE = re.compile(
    r"\b(?:using|use|uses|used|predict|models?|trains?|collect|"
    r"combines?|employs?|allows?|relies|learns?|outputs?|computes?|"
    r"because|to|from|which|with|through|by|obtains?|generates?|creates?|"
    r"gives?|improves?|returns?|adds?|contains?|reduces?|has|have|is|are)\b", re.I
)
CITATIONS = re.compile(r"\b(?:BIBREF|TABREF|FIGREF|SECREF|INLINEFORM|DISPLAYFORM)\d+\b", re.I)


def quantities(text):
    text = CITATIONS.sub("", text)
    nums = {Decimal(m.replace(",", "")) for m in re.findall(DIGITS, text)}
    nums.update(Decimal(i) for i, word in enumerate(WORDS) if re.search(r"\b" + word + r"\b", text, re.I))
    return nums


def anchors(source, texts):
    found = set()
    for text in texts:
        if len(text.strip()) < 12 or text.startswith("FLOAT SELECTED"):
            continue
        start = source.find(text)
        if start >= 0:
            found.add((start, start + len(text)))
    return sorted(found)


def question_candidate(question, source):
    aliases, declared = reference_answers(question)
    if {"unanswerable", "yes_no"}.intersection(declared.split("/")):
        return None
    name = question["question"].strip()
    evidence = []
    for entry in question["answers"]:
        item = entry["answer"]
        found = anchors(source, item["evidence"])
        if not found:
            return None
        evidence.extend(found)
    evidence = sorted(set(evidence))
    passages = "\n".join(source[a:b] for a, b in evidence)
    taken = [quantities(a) for a in aliases]
    if not NUMERIC_AS_ENTITY.search(name) and (EXACT_QUANTITY.search(name) or re.match(r"^what (?:is|was) the (?:range|total|rate|highest|lowest|average)", name, re.I)) \
        and all(values and values <= quantities(passages) for values in taken):
        kind = "numeric"
    elif (not EXACT_QUANTITY.search(name) and EXPLAIN.search(name) and
          all(len(sample.normalized(a).split()) >= 5 and EXPLANATION_REFERENCE.search(a) for a in aliases)):
        kind = "explanation"
    else:
        return None
    refs = list(dict.fromkeys(aliases + [re.sub(r"\bBIBREF\d+\b", "", a).strip()
        for a in aliases if re.search(r"\bBIBREF\d+\b", a)]))
    return dict(id=question["question_id"], input=question["question"], aliases=refs, group=kind,
                evidence=evidence, native_type=declared)


def exclusion_index(native, loaded_development):
    path = HANDOFF / "handoff/overlap-denylist.json"
    inventory = io.read(path)
    files = [path, OLD_POOL, OLD_BUDGET, *map(Path, PREVIOUS), WRITER_PREP/"writer-inputs.json",
             WRITER_PREP/"manifest.json", OLD/"packet/public.json", reader_rows.RESERVED, reader_rows.SCROLLS]
    excluded = {x["article_id"] for x in inventory} | set(sample.EXCLUDED)
    for name in PREVIOUS:
        excluded.update(io.read(name)["papers"])
    old_pool = io.read(OLD_POOL)
    excluded.update(old_pool["eligible_pool"])
    excluded.update(old_pool["overlap_checks"]["excluded_ids"])
    excluded.update(v["article_id"] for v in io.read(OLD_BUDGET)["contexts"].values())
    excluded.update(io.read(WRITER_PREP/"writer-inputs.json"))
    excluded.update(io.read(WRITER_PREP/"manifest.json")["additional_identity_exclusions"])
    excluded.update(io.read(OLD/"packet/public.json")["papers"])
    held_ids = {qid for rows in io.read(reader_rows.RESERVED)["papers"].values() for qid in rows}
    for item in inventory:
        held_ids.update(item["question_ids"])
    titles, exact, bodies, long_anchors = set(), set(), set(), set()
    for pid in excluded:
        paper = native.get(pid) or loaded_development.get(pid)
        if paper is None:
            continue
        source, paragraphs = sample.render_article(paper)
        exact.add(q.text_sha(source))
        bodies.add(q.text_sha(sample.normalized(source)))
        titles.add(sample.normalized(paper["title"]))
        long_anchors.update(s[:200] for v in paragraphs if len(s := sample.normalized(v["text"])) >= 200)
        held_ids.update(item["question_id"] for item in paper["qas"])
    return excluded, held_ids, titles, exact, bodies, long_anchors, files


def screen():
    native = sample.load_training(NATIVE)
    dev_file = NATIVE.with_name("qasper-dev-v0.3.json")
    excluded, held_ids, titles, exact, bodies, long_anchors, files = exclusion_index(native, io.read(dev_file))
    tokenizer = runtime.cached_tokenizer(HANDOFF / "model-snapshot" / runtime.REVISION)
    count = lambda text: len(tokenizer.encode(text, add_special_tokens=False))
    released, _ = q.load_release(RELEASE, real=True)
    benchmark = [dict(normalized_context=x) for x in {sample.normalized(r["context"]) for r in released}]
    source_pool, result, excluded_counts = {}, {}, Counter()
    for pid, article in sorted(native.items()):
        if pid in excluded:
            excluded_counts["prior_paper"] += 1
            continue
        qids = [row["question_id"] for row in article["qas"]]
        if len(qids) < 2 or len(qids) != len(set(qids)) or held_ids.intersection(qids):
            excluded_counts["question_overlap_or_too_few"] += 1
            continue
        source, ps = sample.render_article(article)
        types = dict(numeric=[], explanation=[])
        for row in article["qas"]:
            try:
                item = question_candidate(row, source)
            except ValueError:
                continue
            if item:
                types[item["group"]].append(item)
        if not all(types.values()):
            excluded_counts["no_pair"] += 1
            continue
        body = q.text_sha(sample.normalized(source))
        sha = q.text_sha(source)
        if (sample.normalized(article["title"]) in titles or body in bodies or sha in exact or
            any(s[:200] in long_anchors for p in ps if len(s := sample.normalized(p["text"])) >= 200) or
            sample.overlap(pid, article, ps, benchmark, ())):
            excluded_counts["source_overlap"] += 1
            continue
        source_tokens = count(source)
        if not 2049 <= source_tokens <= 16384:
            excluded_counts["source_length"] += 1
            continue
        if source_tokens <= 4096:
            stratum = "2049-4096"
        elif source_tokens <= 8192:
            stratum = "4097-8192"
        else:
            stratum = "8193-16384"
        result[pid] = dict(title=article["title"], source_sha256=sha, source_tokens=source_tokens,
                           stratum=stratum, qids=qids, **types)
        source_pool[pid] = {"qids": qids}
    reader_rows.check_reserved_bodies(source_pool, io.read(reader_rows.RESERVED), reader_rows.SCROLLS)
    out = dict(study=VERSION, candidates=result, counts=dict(excluded_counts),
               eligible_strata=Counter(r["stratum"] for r in result.values()),
               denylist_papers=len(excluded), excluded_question_ids=len(held_ids),
               input_hashes={str(f):io.sha(f) for f in [*files, RELEASE, NATIVE,dev_file,Path(__file__)]})
    io.save(ROOT / "candidates-v1.json", out)
    print(len(result), out["eligible_strata"], out["counts"])


if __name__ == "__main__":
    screen()
