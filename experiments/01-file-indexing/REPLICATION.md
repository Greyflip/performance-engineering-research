# Experiment 01 · Replication guide

[Project overview](../../README.md) · [Original report](REPORT.md) · [Research notes](RESEARCH.md)

The goal is to compare correct answers for the same work. Any language can participate. Begin with the five records below. You can do that check entirely in memory. The files in this directory are data and documentation, with no executable engine or installer.

## Five files by hand

Open [example.json](example.json). The five paths are drawn from the full input. The small integer timestamps are invented for this example. Decode each pair of hexadecimal digits in `payload_hex` as one byte. Treat these names as keys in a table. Do not perform the updates on disk.

| File number | Bytes | Initial time in ns | What it tests |
|---|---:|---:|---|
| 0 | 24 | 1000 | Original content |
| 1 | 24 | 1001 | Identical to file 0 |
| 2 | 26 | 1002 | Supplies replacement content |
| 3 | 27 | 1003 | Moves to a different path |
| 32 | 24 | 1004 | Same size as 0, different first byte |

File 0 starts with four zero bytes. File 32 starts with hex `20 00 00 00`. Both have 20 trailing x bytes. Grouping just by length would incorrectly put three files together.

1. Request keys beginning with `d000/f`, at least 24 bytes long, in ascending ASCII order. Take the first three. Expect files **0, 1, 2** and one duplicate pair **(0, 1)**.
2. In one transaction, give file 1 the contents and size of file 2 and set its time to 1101. Remove file 2. Rename file 3 to 500000. Add the original file 2 under 600000. The JSON specifies the expected time for each existing row. Test every precondition in order.
3. Repeat the query. Expect **0, 1, 32** and duplicate pair **(1, 600000)**. The file count and duplicate group count stayed the same. Check the full sorted rows against `valid_expected.rows` too.
4. Reset to the initial five rows. In one batch, remove file 0 expecting time 1000, then try to remove file 1 expecting 1002. Its actual time is 1001. Reject the entire batch. File 0 must still exist, and every original row, query and group must be unchanged.

A candidate that passes this example has cleared a small correctness test. It still needs verification on the full workload.

## Generate the full workload

Use a new, isolated scratch directory and generated inputs only. Stop if it already contains files. Avoid links, real user data and changes to machine-wide caches or permissions. For an in-memory comparison alone, use logical records and disclose that you skipped the physical traversal.

- For each integer **i** from 0 through 9999, format the key as `dDDD/fIIIIII.bin`. DDD is floor(i / 1000) padded to three digits. IIIIII is i padded to six digits. Use the same rule for new event targets. Keys are case-sensitive.
- If i ends in 1, use k = i − 1. Otherwise use k = i. Encode k in four unsigned little-endian bytes followed by 20 + (k modulo 32) copies of byte `0x78`. A row contains the key, byte length, modification time in nanoseconds and the exact bytes for equality checks.
- For a physical scan, enumerate, stat, read, validate and sort. Record actual file times once and use the same inventory for all resident candidates. Different machines may create different timestamps. For a logical-only run, apply the same documented synthetic times across all candidates.
- Require **10,000 unique paths, 393,872 content bytes and 1,000 exact duplicate pairs**. The full pair set is (10t, 10t + 1) for t = 0…999. Compare full contents before declaring equality. In a separate error test, simulate access denied for 7 and disappearance for 8888. Both must be reported and the remaining 9,998 rows must match.

## Check the 32 queries

[queries.json](queries.json) contains all 32 inputs and complete ordered answers before updates. The answers were generated from the input specification independently of the timed runs. Compare individual lists, including empty results. The combined length of 756 includes repeated matches across queries.

For query q = 0…31, use directory (7 × q) modulo 10 in `dDDD/f`. When q is a multiple of eight, use `d999/f999999` instead. Require size ≥ 24 + (q modulo 30). Sort by path ascending and cycle limits 1, 10, 20, 64. A query returns only the keys. Use a literal prefix, even if your database supports wildcard searches.

## Verify a complete update

Use the [four-event recipe](REPORT.md#test-it-independently) for j = 0, 10, …, 240. Capture the original row j + 2 before removing it. The modification adds 100 ns to the original time of j + 1. Moves and copies retain their source timestamps. Apply all 25 bundles in one 100-event transaction. Require matching current timestamps for existing keys and absent destinations for newly created keys.

Afterward, keys j + 2 and j + 3 have gone. The new keys are 500000 + j and 600000 + j. Replace exactly 25 pairs (j, j + 1) with (j + 1, 600000 + j) and retain the other 975. Check every key, time, size and byte sequence. Rerun the queries against a fresh expected view of the updated rows. The provided query file covers the original state only.

For a persistent variant, close the database, reopen it and compare all rows and groups again. Reopening proves that a state was saved. A separate freshness check is needed before trusting it against a changing filesystem.

## Measure equivalent work

The original run used CPython 3.13.5 and SQLite 3.49.1 on Windows x64. Use a monotonic, high-resolution clock. The original used [Python's perf_counter_ns](https://docs.python.org/3.13/library/time.html#time.perf_counter_ns). Use consistent units, force results to materialize and keep the validation of returned answers outside the timed region. Include each reader's own input checks in traversal.

| Phase | Start and stop boundaries |
|---|---|
| Physical traversal | Begin before directory enumeration. End after metadata, contents, file checks and sorted rows are ready. Report first and repeat scans separately. |
| Preparation | Start with identical, validated rows in memory. Stop when the candidate can answer a query. Exclude closing the candidate. |
| Query batch | Start with a prepared view. Stop after all 32 ordered result lists have been materialized. |
| Duplicate grouping | Time the production of all exact sorted groups from that same view. |
| Update | Start with 100 prepared events. Stop when the state change completes. Keep subsequent validation queries outside this time. |

Use six paired repeat scans with each reader first three times. For resident comparisons, use one complete untimed warmup per implementation. Make 24 blocks with a fresh view for every candidate in each block. Repeat the six possible orders of three candidates four times each and shuffle the order list with seed 17. The original used Python's random generator. A different generator can yield another valid balanced order. Record the exact order you used.

For each candidate and phase, report the sample count, median, minimum and maximum. See [timings.csv](timings.csv) for the original 14 aggregate rows in milliseconds. It excludes the single first inventory, calculated phase sums and same-code controls. For a preparation-plus-query comparison, add those two durations **within each block**, then take the median. Adding medians can give a different answer.

### Check the clock and workload together

An A/A control gives both sides the same reference implementation. Run two controls with seeds 17 and 18. Warm up each side with three batches. Use 20 complete pairs per control with ten starting each way. Split each batch into 16 slices of two queries per side. Alternate which side goes first for each slice, then sum the 16 durations for each side. Each pair contributes one A/B ratio.

Resample the 20 ratios with replacement 10,000 times using seed 1729, taking a median each time. Sort those medians and use one-based positions 250 and 9750. The original rule required the median ratio in 0.95–1.05, both starting-order medians and both interval endpoints in 0.90–1.10. If either control fails, label the search comparison exploratory. Keep failed attempts. These are study-specific checks on the reference query batch.

## Comparison worksheet

Copy the following into your own research notes or a GitHub issue in this repository. Include disappointing or inconclusive results. Share only public-safe, synthetic information.

```text
Question and expected outcome
Language, compiler/runtime, library versions and build mode
OS and broad hardware class, storage and cache conditions
Implementation revision, fixture size and deviations from the protocol
Exact inventory, query, duplicate, update, rollback and reopen checks
Warmups, clock, trial order, sample counts and A/A results
Per-phase median and range with units
First use versus reuse, failed attempts and uncertainty
What changed your conclusion and what remains unknown
```

Avoid personal paths, machine identifiers, credentials, proprietary code and real file listings. A different result is useful when the baseline, workload and failure conditions are clear.

[Back to the research overview](../../README.md) · [Report license and attribution](REPORT.md#reuse)
