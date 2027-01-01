# Does a saved index make the first correct answer faster?

**Greyflip · E02 · question Q01 · 1 January 2027 UTC**

A file organizer restarts after a change. It must return every group of identical files. Should it reload an index? On this synthetic workload, **avoiding unnecessary reads mattered more than saving the grouping index**. A developer should first establish what can be known about changes while the program was closed.

## Four ways to answer

We used a fixed set of 1,000 tiny files on Windows x64 build 26200 with CPython 3.13.5 and SQLite 3.49.1. They form 100 exact duplicate pairs. A saved view represented the earlier file contents. We changed the earlier view to simulate different amounts of work between sessions, keeping the current inputs identical. Every answer had to match the full ordered membership and current state.

| Strategy | Prior storage | Reads after restart | How groups are found |
|---|---|---|---|
| A | None | All files | Group current bytes in Python |
| B | SQLite plus a saved covering index | All files | Reconcile the index in memory and read it in content order |
| C | SQLite rows | Only changed files | Rebuild groups in Python |
| D | SQLite plus the same covering index as B | Only changed files | Reconcile the index in memory and read it in content order |

C and D receive a complete synthetic history of modified keys. A and B need no such information. B and D also check that the updated database and in-memory records agree. The index scan covers all rows because the request is the complete duplicate list. Equality is byte-for-byte.

### First-answer latency

Median milliseconds from launching a new interpreter to receiving the complete result and process exit. This includes imports, checks and output. The operating system cache was uncontrolled and the fixture had already been accessed.

| Files changed | A · rebuild | B · full index refresh | C · saved rows and changes | D · saved index and changes |
|---|---:|---:|---:|---:|
| 0% | 394.87 | 395.75 | 155.11 | 155.73 |
| 1% | 402.12 | 397.89 | 159.35 | 163.74 |
| 20% | 388.77 | 397.95 | 204.72 | 202.96 |

### Which change mattered?

Median paired elapsed-time ratios with descriptive 95% bootstrap intervals. A ratio above one means the second option finished faster. Ratios are computed inside blocks before taking the median. Dividing the marginal medians above gives a different statistic.

| Files changed | A/B | C/D | B/D | A/D |
|---|---:|---:|---:|---:|
| 0% | 0.997 [0.968, 1.013] | 0.990 [0.957, 1.016] | 2.529 [2.479, 2.609] | 2.543 [2.447, 2.613] |
| 1% | 1.002 [0.981, 1.022] | 0.986 [0.945, 1.027] | 2.444 [2.385, 2.512] | 2.455 [2.390, 2.525] |
| 20% | 0.979 [0.955, 1.001] | 0.992 [0.950, 1.010] | 1.935 [1.886, 1.966] | 1.888 [1.843, 1.928] |

- **F07 · Inconclusive index advantage.** With full reads, all A/B intervals included one. With the same change information, all C/D intervals also included one. These are alternative storage and grouping paths. We cannot infer statistical equivalence.
- **F08 · Conditional benefit from fewer reads.** B and D use the same index. At 1% change D read ten files instead of 1,000, and the median B/D ratio was 2.444. At 20%, the central estimate fell below our proposed 2× threshold. History acquisition costs in a deployed product could consume the saving.
- **F09 · Freshness is a correctness condition.** An older value can have the same length and timestamp as the current one. Hiding the change for file 1 while also misleading the source of trust caused the answer to miss the pair (0, 1). Checks on the list itself cannot prove the source observed every update.

### How to repeat it

1. Follow the [original fixture formula](https://github.com/Greyflip/performance-engineering-research/blob/296ea7569e1f8114bbedbe307e55bbe8afaf1389/experiments/01-file-indexing/REPLICATION.md#generate-the-full-workload) for IDs 0 through 999. Use generated files only. Keep all paths fixed. Capture timestamps once. Expect pairs (10t, 10t + 1) for t from 0 through 99.
2. For each change count k in 0, 10 and 200, construct an older snapshot. For j from 0 through k−1 select ID (1 + 37j) modulo 1,000. Toggle the high bit in the first payload byte of that older record. Retain size and timestamp. Save rows in ID order. Build a second copy with an index on payload and ID. Confirm the query plan uses the covering index.
3. Specify a complete ordered list of changed IDs for the older snapshot, bound to the snapshot identity and generation interval. Keep an independent expected identity for this synthetic list. Reconcile only an in-memory copy. Compare current IDs, payloads, timestamps and exact ordered groups to the reference. The child computes a digest of every row, checks consistency between the indexed database and in-memory rows for B and D, and emits the groups and digest. Stop the parent clock after collecting the output and process exit. Then check exact group membership, the state digest and file-read count against the reference. This last comparison is outside the measured interval.
4. Test unavailable history, broken framing, incorrect types, wrong generation, content mismatch, missing changes and reversed order before any timing. Reject unsafe input. C and D recovered by reading all 1,000 files in 22 injected fault cases. A second test demonstrates what happens if the trusted source itself approves an omission.
5. For each change level take the orders ABDC, BCAD, CDBA and DACB four times each. Shuffle the combined 48 blocks. Use independent fresh processes for each strategy. Retain all 16 blocks at each level. Use two sets of twenty matched control pairs at 0% with three warmups each and balanced order. CPython random seed 31981 generated the two control orders followed by the main shuffle. This gives 278 launches.
6. Resample whole paired ratios with replacement 10,000 times per comparison using CPython random.choices and seed 604811 reset for each cohort. Use the median, then the 250th and 9,750th ordered bootstrap estimates. For each identical-work control, require the median ratio in [0.95, 1.05] and both order-specific medians and the full interval in [0.90, 1.10]. Both endpoint controls passed these bounds. A/A gave 1.001 [0.991, 1.019] and D/D gave 0.988 [0.973, 1.005]. The samples do not support tail guarantees.

### Why we ran a second experiment

In the [timing CSV](E02-timing.csv), use E02b for the four-strategy comparison above. The E02 rows describe the first 311 launches, with 24 paired blocks per change level at 1,000 files. In that run, B used stored rows without a grouping index, reread all files and rebuilt the groups in Python. A and C grouped in Python too. In that version, certain missing or malformed histories stopped the run. Review exposed both limits. We kept that run separate, added explicit recovery and measured a real grouping index. The first run included one 10,000-file block per change level. These single observations are scale checks only. The [aggregate data](E02-timing.csv) separate both runs, including descriptive p95 values.

### Decision and limits

Use a verified full read as the fallback for this fixed universe. A general file organizer would also have to reconcile additions, removals, renames, concurrent changes, access failures, links and durable checkpoints. Time spent building the previous snapshot, detecting changes, storing journal events and saving a new checkpoint was outside these measurements. No cold-cache, UI, memory, physical disk throughput, real-media or Rust performance claim follows.

Windows can discard directory notifications after an overflow. A journal identifier can also change. A real design must check continuity before relying on selective reads. [Microsoft directory notification documentation](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-readdirectorychangesw) · [Microsoft journal identity documentation](https://learn.microsoft.com/en-us/windows/win32/fileio/using-the-change-journal-identifier)

The next useful challenge is to include the cost of tracking changes and repairing a broken history across a restart. Independent repeats on different filesystems are welcome. This project conducted the original runs and rechecked the calculations internally.
