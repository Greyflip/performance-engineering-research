# Findings and open questions

[Research home](README.md) · [Machine-readable catalog](catalog.json) · [How to contribute](CONTRIBUTING.md)

**Three completed studies · Twelve findings · Four proposed tests**

The studies cover [preparation](experiments/01-file-indexing/REPORT.md), [restart](experiments/02-index-restart/E02-restart.md) and [task validation](experiments/03-task-validation/E03-tasks.md). F02, F03 and F07 remain inconclusive. All three studies use synthetic inputs. No language ranking or general claim about agent behavior follows.

| Decision | Finding | Evidence status |
|---|---|---|
| When should a search index be reused? | [F01](#f01) | observation |
| Does indexing win on the first request? | [F02](#f02) | inconclusive |
| Which reader should handle the initial walk? | [F03](#f03) | inconclusive |
| Can an unchanged count hide a wrong index? | [F04](#f04) | observation |
| How should missing identity metadata be handled? | [F05](#f05) | observation |
| Can the timing procedure detect its own noise? | [F06](#f06) | observation |
| Does the saved grouping index itself help? | [F07](#f07) | inconclusive |
| Where did the restart time go? | [F08](#f08) | observation |
| What happens when change history is incomplete? | [F09](#f09) | observation |
| Can a replacement artifact inherit approval? | [F10](#f10) | observation |
| Can a correct final state conceal an earlier error? | [F11](#f11) | observation |
| How much did a table change validation time? | [F12](#f12) | observation |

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

### F07

**Does the saved grouping index itself help?**

With all inputs reread, the paired rebuild/index intervals included one at 0%, 1% and 20% change. The corresponding comparisons with selective reads also included one. [Evidence](experiments/02-index-restart/E02-restart.md)

**Use it.** Compare the index with saved rows under the same freshness guarantee. These full-list queries do not establish equivalence or predict a selective lookup.

**Next test.** Measure repeated selective queries and save costs.

### F08

**Where did the restart time go?**

At 1% change, the same indexed design had a median elapsed ratio of 2.444 for full versus selective reads. [Evidence](experiments/02-index-restart/E02-restart.md)

**Use it.** Measure freshness checks and the number of file reads separately. The simulation supplied a complete change list. Producing and retaining that history was outside the clock.

**Next test.** Include the cost of tracking changes across shutdown.

### F09

**What happens when change history is incomplete?**

A missed change hid a genuine duplicate despite matching file size and timestamp. The revised experiment recovered from 22 detectable history faults. [Evidence](experiments/02-index-restart/E02-restart.md)

**Use it.** Use a full read or withhold an answer when continuity is uncertain. A trusted source that approves an incomplete history can defeat the check.

**Next test.** Inject removals, renames, interrupted checkpoints and generation changes.

### F10

**Can a replacement artifact inherit approval?**

A five-event counterexample let a faulty rule complete revision 2 using the review of revision 1. [Evidence](experiments/03-task-validation/E03-tasks.md)

**Use it.** Clear approval when the result changes and require evidence for the current task, attempt, revision and content. The model assigns synthetic identities. It cannot authenticate real reviewers.

**Next test.** Test reordered messages and repeated attempts with durable records.

### F11

**Can a correct final state conceal an earlier error?**

For the result-as-proof fault, 139,565 six-event sequences had a wrong completion at some point. Only 139,386 ended with a wrong completion. [Evidence](experiments/03-task-validation/E03-tasks.md)

**Use it.** Compare every transition and retain the first incorrect completion. The 179 additional cases are synthetic sequence counts. Their frequency in real systems is unknown.

**Next test.** Test a delayed valid review after a premature completion.

### F12

**How much did a table change validation time?**

The median paired Python rule/table elapsed ratio was 1.273 for the resident task workload including serialization and byte comparison. [Evidence](experiments/03-task-validation/E03-tasks.md)

**Use it.** Include a simple table baseline before changing languages. The experiment excludes process startup and input parsing from that ratio. It measures no AI productivity or native language speed.

**Next test.** Compare the same input, output and launch boundary in each implementation.

## Q01 · Restart study completed

[Experiment 02](experiments/02-index-restart/E02-restart.md) tested our original question on a fixed synthetic inventory. The cost of collecting and repairing real change history remains open. See [F08](#f08) and [F09](#f09).

## Open research questions

Q02–Q05 are proposals. Experiment 03 tested a deterministic validator. Q03 and Q05 would require studying actual coding behavior. [Propose a study](CONTRIBUTING.md) and explain what result would change your recommendation.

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
