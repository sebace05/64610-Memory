"""Build matched extractive candidates and verify full bounded writer chains.

These local candidates rehearse the fact-state pipeline. They use exact source
sentences. They are not teacher-generated targets for the v4 writer.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import median

from cohort import ROOT, TOKENIZER, VERSION, io, q, runtime
from game_memory import checked_paper_memory as checked, paper_memory as paper
from game_memory import qasper_writer_finetune as fit
from game_memory.notebook_check import check_notebook

BUDGET = 1024
NEAR_CAP = 922
FORMATS = ("prose", "json")
PARAGRAPH = re.compile(r"\[Paragraph \d+; ([^\]\n]+)\]\n")
NEXT_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")
BAD_LEAD = re.compile(r"^(?:It|Its|They|Their|These|Those|Such|This|That|However|Moreover|Furthermore|Similarly|In this case|For example|Table \d|Figure \d)\b")
PLACEHOLDER = re.compile(r"\b(?:BIBREF|TABREF|FIGREF|SECREF|INLINEFORM|DISPLAYFORM)\d+\b")
VALUE = re.compile(r"(?<![\w])\d+(?:[.,]\d+)*\s*%?|\b(?:higher|lower|better|worse|increase[ds]?|decrease[ds]?|failed|did not)\b", re.I)
PRIORITY = {"results": 5, "methods": 4, "data": 4, "limitations": 4, "overview": 2}
GROUPS = ("overview", "data", "methods", "results", "limitations")


def group_for(section):
    section = section.lower()
    if re.search(r"related work|background|acknowledg|references|contribution statement", section):
        return None
    if re.search(r"limit|error analysis|ablation", section):
        return "limitations" if "ablation" not in section else "results"
    if re.search(r"result|analysis|conclusion|discussion|performance", section):
        return "results"
    if re.search(r"data\b|dataset|corpus|annotation|setting|evaluation|experiment", section):
        return "data"
    if re.search(r"abstract|introduction|overview", section):
        return "overview"
    return "methods"


def extracts(chunks):
    """Extract whole sentences from lossless source offsets inside one chunk."""
    source = "".join(chunks)
    headers = list(PARAGRAPH.finditer(source))
    abstract = re.search(r"(?m)^Abstract: ", source)
    if not headers or not abstract:
        raise io.AuditError("paper lacks expected source headings")
    boundaries = [(abstract.end(), headers[0].start(), "overview")]
    for i, h in enumerate(headers):
        end = headers[i+1].start() if i+1 < len(headers) else len(source)
        group = group_for(h.group(1))
        if group is not None:
            boundaries.append((h.end(), end, group))

    groups = defaultdict(list)
    chunk_ends, cursor = [], 0
    for chunk in chunks:
        cursor += len(chunk)
        chunk_ends.append(cursor)
    for start, end, group in boundaries:
        left = start
        for right, following in [(start+m.start(), start+m.end()) for m in NEXT_SENTENCE.finditer(source[start:end])] + [(end, end)]:
            raw = source[left:right]
            clean = raw.strip()
            quote_start = left + len(raw) - len(raw.lstrip())
            quote_end = quote_start + len(clean)
            left = following
            words = clean.split()
            if (not 9 <= len(words) <= 54 or not clean.endswith((".", "!", "?")) or
                BAD_LEAD.search(clean) or PLACEHOLDER.search(clean) or "\n" in clean or
                not clean[0].isupper() or clean.endswith((" et al.", " e.g.", " i.e."))):
                continue
            step = next(i for i, chunk_end in enumerate(chunk_ends) if quote_start < chunk_end)
            if quote_end > chunk_ends[step]:
                continue
            offset = chunk_ends[step - 1] if step else 0
            groups[step].append(dict(id=f"{step}:{quote_start-offset}", chunk_index=step,
                start=quote_start-offset, end=quote_end-offset, text=clean, group=group))
    return groups


def grouped(records):
    return {group:[r["text"] for r in records if r["group"] == group]
            for group in GROUPS if any(r["group"] == group for r in records)}


def render(records, fmt):
    fields = grouped(records)
    if fmt == "json":
        return json.dumps(fields, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "\n".join(line for group, lines in fields.items()
                     for line in [f"[{group.capitalize()}]", *(f"- {text}" for text in lines)])


def decode(rendered, fmt):
    if fmt == "json":
        return json.loads(rendered)
    fields = {}
    for line in rendered.splitlines():
        if re.fullmatch(r"\[[A-Z][a-z]+\]", line):
            group = line[1:-1].lower()
            if group not in GROUPS or group in fields:
                raise io.AuditError("invalid prose group")
            fields[group] = []
        elif line.startswith("- ") and fields:
            fields[group].append(line[2:])
        else:
            raise io.AuditError("invalid prose fact")
    return fields


def check_target(records, values, count):
    expected = grouped(records)
    for fmt in FORMATS:
        text = values[fmt]
        result = check_notebook(text, format=fmt, limit=BUDGET, count_tokens=count)
        if not result.valid or result.state != text:
            raise io.AuditError("invalid or over-budget notebook")
        if decode(text, fmt) != expected:
            raise io.AuditError("rendering changes fact set")


def verify_source(chunks, record, current):
    step, start, end = (record[k] for k in ("chunk_index", "start", "end"))
    if not 0 <= step <= current:
        raise io.AuditError("future evidence in bounded state")
    if (not 0 <= start < end <= len(chunks[step]) or chunks[step][start:end] != record["text"]
        or record["id"] != f"{step}:{start}"):
        raise io.AuditError("fact differs from exact source span")


def select(records, count):
    ranked = sorted(records, key=lambda f: (-PRIORITY[f["group"]], -bool(VALUE.search(f["text"])),
                                           f["chunk_index"], f["start"]))
    result = []
    for fact in ranked:
        trial = [*result, fact]
        if all(count(render(trial, fmt)) <= BUDGET for fmt in FORMATS):
            result = trial
    return result


def full_tokens(tok, row):
    writer = paper.writer_for(row["format"], checked.AUTO_PROMPT_VERSION)
    prompt = fit._prompt(tok, writer, row["previous"], row["chunk"], BUDGET)
    return len(tok.encode(prompt, add_special_tokens=False)) + len(tok.encode(row["target"], add_special_tokens=False)) + 1


def replay_article(pid, item, tok, count):
    chunks = item["chunks"]
    if q.text_sha("".join(chunks)) != item["source_sha256"] or any(count(c)>q.CHUNK for c in chunks):
        raise io.AuditError("bad source lineage or oversize chunk")
    available = extracts(chunks)
    previous, trace, rows = [], [], []
    for step, chunk in enumerate(chunks):
        new = available[step]
        unique = {f["text"]: f for f in reversed(previous+new)}
        candidates = list(unique.values())
        selected = select(candidates, count)
        values = {fmt:render(selected, fmt) for fmt in FORMATS}
        if not selected:
            raise io.AuditError(f"{pid} has no source-supported starting facts")
        check_target(selected, values, count)
        for f in selected:
            verify_source(chunks, f, step)
        old_ids = {f["id"] for f in previous}
        selected_ids = {f["id"] for f in selected}
        current_ids = {f["id"] for f in new}
        if selected_ids - (old_ids | current_ids):
            raise io.AuditError("update restores a fact outside model-visible inputs")
        before = {fmt: count(render(candidates, fmt)) for fmt in FORMATS}
        after = {fmt: count(values[fmt]) for fmt in FORMATS}
        previous_lengths = {fmt: count(render(previous, fmt)) for fmt in FORMATS}
        stored = dict(index=step, chunk_sha256=q.text_sha(chunk), selected_facts=selected,
            added_ids=sorted(selected_ids-old_ids), dropped_prior_ids=sorted(old_ids-selected_ids),
            rejected_current_ids=sorted(current_ids-selected_ids),
            candidate_tokens=before, stored_tokens=after, previous_tokens=previous_lengths,
            target_sha256={fmt:q.text_sha(values[fmt]) for fmt in FORMATS})
        for fmt in FORMATS:
            row = dict(article_id=pid, format=fmt, chunk_index=step, previous=render(previous, fmt),
                       chunk=chunk, target=values[fmt])
            row["full_sequence_tokens"] = full_tokens(tok, row)
            rows.append(row)
        trace.append(stored)
        previous = selected
    return trace, rows


def verify_roster(rows, papers):
    keys = [(r["article_id"], r["format"], r["chunk_index"]) for r in rows]
    expected = {(pid, fmt, i) for pid, entry in papers.items()
                for fmt in FORMATS for i in range(len(entry["chunks"]))}
    if len(keys) != len(expected) or set(keys) != expected:
        raise io.AuditError("missing or duplicate format rows")


def stats(rows, traces):
    out = {}
    for fmt in FORMATS:
        lengths = [t["stored_tokens"][fmt] for t in traces]
        prompts = [r["full_sequence_tokens"] for r in rows if r["format"] == fmt]
        out[fmt] = dict(rows=len(lengths), min_target=min(lengths), median_target=median(lengths),
            max_target=max(lengths), near_cap=sum(x>=NEAR_CAP for x in lengths),
            noninitial_near_cap=sum(t["index"]>0 and t["stored_tokens"][fmt]>=NEAR_CAP for t in traces),
            nonempty_previous=sum(t["index"]>0 for t in traces),
            full_sequence_max=max(prompts), full_sequence_tokens=sum(prompts),
            over_original_training_limit=sum(x>fit.MAX_TRAIN_TOKENS for x in prompts))
    return out


def run():
    cohort_path = ROOT/"cohort.json"
    cohort = io.read(cohort_path)
    tok = runtime.cached_tokenizer(TOKENIZER)
    count = lambda s:len(tok.encode(s, add_special_tokens=False))
    papers = cohort["papers"]
    by_split, traces = defaultdict(list), {}
    for pid, entry in papers.items():
        traces[pid], rows = replay_article(pid, entry, tok, count)
        by_split[entry["split"]].extend(rows)
    verify_roster(by_split["train"]+by_split["validation"], papers)
    folder = ROOT/"candidates"
    folder.mkdir()
    for split, rows in by_split.items():
        io.save(folder/f"{split}.json", rows)
    io.save(folder/"chains.json", traces)
    train = [step for pid, history in traces.items() if papers[pid]["split"]=="train" for step in history]
    val = [step for pid, history in traces.items() if papers[pid]["split"]=="validation" for step in history]
    pressure = [t for t in train if t["index"]>0 and max(t["candidate_tokens"].values())>BUDGET]
    manifest = dict(version=VERSION, status="local-extractive-candidates-review-required",
        source_cohort_sha256=io.sha(cohort_path), tokenizer_sha256=io.sha(TOKENIZER/"tokenizer.json"),
        build_sha256=io.sha(Path(__file__)), budget=BUDGET, near_cap_tokens=NEAR_CAP,
        heldout_eval_papers=cohort["disjoint_from_fixed_evaluation"],
        files={p.name:io.sha(p) for p in folder.iterdir()},
        train=stats(by_split["train"],train), validation=stats(by_split["validation"],val),
        prior_fact_drops=sum(bool(t["dropped_prior_ids"]) for t in train),
        near_cap_either=sum(max(t["stored_tokens"].values())>=NEAR_CAP for t in train),
        near_cap_both=sum(min(t["stored_tokens"].values())>=NEAR_CAP for t in train),
        later_candidate_union_over_budget=len(pressure),
        later_new_fact_preserved=sum(t["index"]>0 and bool(t["added_ids"]) for t in train))
    io.save(folder/"manifest.json",manifest)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    run()
