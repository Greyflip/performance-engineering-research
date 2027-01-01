# Findings and open questions

[Research home](README.md) · [Machine-readable catalog](catalog.json) · [How to contribute](CONTRIBUTING.md)

**One completed study · Six findings · Five proposed tests**

These findings come from [Experiment 01](experiments/01-file-indexing/REPORT.md) on one machine. F02 and F03 remain inconclusive. The other four describe bounded observations. This is a decision aid for planning a test on your own workload. None of the findings establishes a universal default.

| Decision | Finding | Evidence status |
|---|---|---|
| When should a search index be reused? | [F01](#f01) | observation |
| Does indexing win on the first request? | [F02](#f02) | inconclusive |
| Which reader should handle the initial walk? | [F03](#f03) | inconclusive |
| Can an unchanged count hide a wrong index? | [F04](#f04) | observation |
| How should missing identity metadata be handled? | [F05](#f05) | observation |
| Can the timing procedure detect its own noise? | [F06](#f06) | observation |

## What we learned

### F01

**When should a search index be reused?**

A batch of 32 prepared queries took median times of 11.217 ms for reference Python and 0.287 ms for indexed Python. [Evidence](experiments/01-file-indexing/REPORT.md)

**Use it.** Budget first-use work separately before selecting a strategy. A fresh view may cost more than the query savings.

**Next test.** Hold the input constant and vary how many batches each view serves.

### F02

**Does indexing win on the first request?**

Preparation plus 32 queries took 12.093 ms versus 12.024 ms at the median. The index was lower in 14 of 24 blocks. [Evidence](experiments/01-file-indexing/REPORT.md)

**Use it.** Sum phases within each trial before comparing medians. Neither a warm comparison nor the small observed gap establishes equivalence.

**Next test.** Predeclare a meaningful margin and measure full first-use sessions.

### F03

**Which reader should handle the initial walk?**

Repeat traversal medians were 1972.232 ms for pathlib and 2021.532 ms for scandir across six pairs. [Evidence](experiments/01-file-indexing/timings.csv)

**Use it.** Separate directory reading and validation from resident searches. Tiny local files and warm caches do not predict a large-media scan.

**Next test.** Vary sizes and compare metadata-only work separately from reading content.

### F04

**Can an unchanged count hide a wrong index?**

The synthetic update changed 25 of 1,000 duplicate pairs while the total stayed fixed. [Evidence](experiments/01-file-indexing/REPLICATION.md)

**Use it.** Compare exact members and test rollback after a stale second event. A count-only check would accept a no-op on this workload.

**Next test.** Vary collision, move and stale-event order with a known complete final state.

### F05

**How should missing identity metadata be handled?**

On this Windows setup, a cached directory entry could report zero identifiers. A later direct audit matched 10,000 retained file IDs. [Evidence](experiments/01-file-indexing/RESEARCH.md)

**Use it.** Check platform documentation and test an ordinary file and a disallowed link separately. Post-run identity checks cannot establish what every handle was during the timed run.

**Next test.** Repeat the metadata test on each supported platform and filesystem.

### F06

**Can the timing procedure detect its own noise?**

Both reference-query controls met their prespecified bounds. The median ratios were 1.0045 and 0.9935. [Evidence](experiments/01-file-indexing/REPORT.md)

**Use it.** Pair identical implementations and retain failures as well as passes. Controls for reference queries cannot qualify update, build or traversal measurements.

**Next test.** Run a separate identical-work control for any new phase supporting a decision.

## Open research questions

These are proposals, with no results yet. Pick one, explain what would change your mind and [propose a study](CONTRIBUTING.md). Keep negative results, including failed controls.

### Q01 · Does a saved index reduce time to the first correct result after restart?

Compare rebuilding with reopening plus freshness checks after 0%, 1% and 20% changes. A single missed change invalidates the faster answer. This follows from [F01](#f01).

### Q02 · When does moving identical work to native code pay off?

Match algorithms and include startup, transport, conversion and materialization. Test one batch and repeated sessions. A kernel gain lost at the public entry point cannot justify that migration. This follows from [F02](#f02).

### Q03 · Can an agent discover the right bottleneck without a hint?

Give agents the same workload with and without a phase breakdown. Hold out changed membership and stale state cases. A fast patch that fails a hidden correctness case is a failure. This follows from [F04](#f04).

### Q04 · What is the cost of keeping the entire index resident?

Compare measured peak process memory, spill and latency for a single index at multiple sizes. Partition-level results cannot substitute for simultaneous capacity. This follows from [F03](#f03).

### Q05 · Which language features reduce rework for coding agents?

Keep requirements and tests fixed. Count review interventions, failed revisions and edit-to-test time separately from runtime. One developer, model or successful run cannot support a general ranking. This follows from [F06](#f06).

## Reusing the catalog

`report_sha256` identifies the exact published UTF-8 bytes of the report with LF line endings. Use the file at the cited Git revision. A locally reformatted copy can read identically and have a different digest.

Each study has a stable ID and links to the report, protocol and data. Each finding includes an observation, decision, limitation, evidence path and next test. Questions identify which finding motivated them. Cite the study ID, finding ID and repository revision together. The catalog describes a research record. It does not authorize a deployment or a language migration.
