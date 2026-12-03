# QASPER v4 writer notebooks

Each JSONL row is one complete, question-blind writer notebook for one paper and format. The final reader input is `row["steps"][-1]["state"]`. Earlier steps hold the exact notebook after each source chunk, including the 27 updates that fell back to the preceding state. The export contains 238 prose notebooks and 208 JSON notebooks across 238 distinct source contexts. All 1,391 updates were replayed against the saved run records and checked with the pinned tokenizer. [Counts, file hashes and run provenance](manifest.json)

| File | Original use | Paper contexts | Format | Updates |
| --- | --- | ---: | --- | ---: |
| [reader-smoke-train.jsonl](reader-smoke-train.jsonl) | Reader fine-tuning smoke test, training fold | 3 | Prose | 11 |
| [reader-smoke-validation.jsonl](reader-smoke-validation.jsonl) | Same test, paper-disjoint validation fold | 3 | Prose | 11 |
| [replication-development.jsonl](replication-development.jsonl) | Original development papers | 8 | Prose and JSON | 64 |
| [replication-fresh.jsonl](replication-fresh.jsonl) | Writer replication on fresh papers | 40 | Prose and JSON | 244 |
| [fresh-confirmation.jsonl](fresh-confirmation.jsonl) | Question-blind arm of the development confirmation | 12 | Prose and JSON | 80 |
| [source-copy-v4-control.jsonl](source-copy-v4-control.jsonl) | Original v4 control in the source-copy experiment | 24 | Prose | 87 |
| [longbench-release.jsonl](longbench-release.jsonl) | Published LongBench Qasper evaluation, 200 questions | 148 | Prose and JSON | 894 |

Run this from the repository root to load the three final reader-smoke training notebooks.

```python
import json
from pathlib import Path

path = Path("handoff/qasper-v4-notebooks/reader-smoke-train.jsonl")
with path.open(encoding="utf-8") as stream:
    final_notes = {
        row["paper_id"]: row["steps"][-1]["state"]
        for row in map(json.loads, stream)
    }
```

**For writer transitions**, the initial state is the empty string for prose and the string `{}` for JSON. For step `i`, the observation is `source[step["source_start"]:step["source_end"]]` in Python Unicode character offsets. The previous notebook is the initial state or the preceding step's `state`. The result is the current step's `state`. A JSON-format state is stored as the exact string seen by the reader. Use `json.loads(state)` when you need its fields. Each step records the chunk, predecessor and result SHA-256 hashes, the stored token count, repair count and fallback flag. The v4 memory allowance and source chunk limit are both 2,048 Qwen tokens.

**For QA or reward scoring**, `question_ids` joins a notebook to the original questions for its paper. On native QASPER, `paper_id` is the key in the v0.3 training JSON and `question_ids` contains every original question on that paper. The study may have scored a subset. Recreate the source with `render_article(article)[0]`. For the LongBench release, `paper_id` is the SHA-256 of the exact released `context` and the question IDs are the released `_id` values. In both cases, hashing the UTF-8 source gives `source_sha256`. Use the recorded cohorts to preserve the reader validation fold and published evaluation when fitting a policy. [Native QASPER source](https://huggingface.co/datasets/allenai/qasper) · [Native renderer](../../game_memory/qasper_pilot_sample.py) · [Pinned LongBench rows](../../data/longbench-qasper-memory-a10-v1/qasper.jsonl)

Verify the downloaded data and manifest from this directory with `shasum -a 256 -c SHA256SUMS`. [Checksums](SHA256SUMS)
