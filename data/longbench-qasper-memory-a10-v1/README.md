# Pinned LongBench v1 Qasper inputs

These are the unchanged released 200 Qasper rows and the pinned upstream reader/scoring sources used by the completed 2,048-token study. There are 148 exact distinct article contexts. Keep all IDs, context bytes, questions, aliases and released row order.

- Dataset: [zai-org/LongBench](https://huggingface.co/datasets/zai-org/LongBench), revision `5e628be450b7e67fb7ae6e201bd6d8f7056f7672`.
- Original archive `data.zip` SHA-256: `cb45b11a4133c6bc1d6a44b0f8e701335ff1e543195db1103472e575857f7f64`.
- Its `data/qasper.jsonl` member, committed here as `qasper.jsonl`, SHA-256: `29aa07d2a63f36f4fb8e8cd200a3428ee3126d750bde6af1c8f9bc41c2366854`.
- Upstream source: [THUDM/LongBench](https://github.com/THUDM/LongBench/tree/2e00731f8d0bff23dc4325161044d0ed8af94c1e), revision `2e00731f8d0bff23dc4325161044d0ed8af94c1e`.
- `upstream/` preserves the reader configuration, metric implementation, aggregation and upstream MIT license. The underlying Qasper research dataset is described by [Dasigi et al., 2021](https://aclanthology.org/2021.naacl-main.365/).

`reader-template.txt` is the exact Qasper template extracted from the pinned configuration. The tests verify the dataset and template hashes and scoring parity. Test labels belong only in scoring and audits, never in writer or reader inputs.

The follow-up specification is [the 4,096-token teammate handoff](../../docs/longbench-qasper-4096-handoff.md). This directory does not contain a different benchmark split or a 4,096-token result.
