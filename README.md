# What does a file index buy you?

**Experiment 01 · Synthetic file metadata · Windows x64 · CPython 3.13.5 · SQLite 3.49.1**

A user asks for the first few matching files. The cost depends on whether the program has already read the directory, organized its contents and kept that view current. We measured those steps separately so that a warm lookup never gets credited with the work of a filesystem scan.

The prebuilt Python index answered 32 queries in a median of **0.287 ms**. Building that index took **11.727 ms** after the files had been read. The reference spent **11.217 ms** on the same queries and **0.890 ms** on preparation. For a one-off task, count the cost of preparation. For repeated requests, count how often the index must be updated or rebuilt.

**The first batch was effectively a tie.** Adding the observed preparation and query times within each of the 24 blocks gave medians of 12.093 ms for the reference and 12.024 ms for the Python index. The index had a lower sum in 14 of 24 blocks. These sums exclude traversal and are a secondary calculation from the recorded phases. The repeat traversals took about two seconds each. Keeping an accurate index available across requests is worth investigating before changing languages.

## Measurements

Times are milliseconds. Each cell gives the **median** followed by the observed **minimum to maximum**. Smaller is faster. Each row has its own unit of work.

| Work on 10,000 already-read rows | Python reference | Python in-memory index | SQLite in memory |
|:--|--:|--:|--:|
| Prepare a fresh view | 0.890 (0.733–1.229) | 11.727 (10.790–15.456) | 26.917 (25.547–29.858) |
| Answer 32 queries | 11.217 (10.385–13.143) | 0.287 (0.266–0.502) | 0.561 (0.545–0.697) |
| Return all exact duplicate groups | 2.416 (2.107–3.284) | 0.477 (0.448–0.791) | 2.727 (2.617–3.811) |
| Apply 100 changes | 20.171 (19.539–23.081) | 0.681 (0.589–1.216) | 0.966 (0.888–1.217) |

The reference examines the rows for every search. Both alternatives prepare an index. The database column uses an in-memory database for the measurements. We tested saving and reopening a separate file-backed database for correctness only. Implementations differ in internal validation, materialization and ordering costs. The comparison describes three implementations of the same operations. It cannot isolate language effects.

| Traverse, inspect, read, validate and sort 10,000 files | Median (range), ms |
|:--|--:|
| pathlib | 1972.232 (1900.838–2603.813) |
| scandir | 2021.532 (1946.797–2260.144) |

The first inventory after fixture creation took **2403.384 ms** with the path-based reader. It is one observation. File creation can warm the operating system's caches. We did not flush caches or induce a cold disk. Both repeat readers confirmed file identity and link counts where cached directory information was incomplete.

## Test it independently

Build an isolated disposable directory of generated files. Do not point a test at personal files. Use binary data and case-sensitive relative keys. The generator is specified here for independent implementation.

1. Number the files from 0 through 9,999. Use a directory named `d` plus the file number divided by 1,000 and rounded down, formatted with three zero-padded digits, then a filename `f` plus the six-digit zero-padded number and `.bin`. For example, file 42 is `d000/f000042.bin`.
2. Let **k** be the file number, except that a number ending in 1 uses its predecessor. Write k as a four-byte unsigned little-endian integer. Append the ASCII byte for x exactly 20 + (k modulo 32) times. Read the file length, modification time in nanoseconds, relative key and contents. A complete tree contains **393,872 bytes** of file content. Keep the ordering and observed timestamps identical across arms.
3. Group equal bytes exactly, omitting singletons. Expect **1,000 groups of two**. Files 0 and 1 match. File 32 has the same length as 0 and different bytes. A length match alone would give the wrong answer.
4. For query i from 0 through 31, use the directory number (7 × i) modulo 10 and prefix `dNNN/f`. Every eighth query starting at zero uses `d999/f999999` instead. Minimum length is 24 + (i modulo 30), inclusive. Cycle the limits 1, 10, 20, 64. Return matching keys in ascending ASCII order up to the limit. Expect **756 returned paths across 32 queries**, including repeated hits.
5. Simulate changes on index state only. For j = 0, 10, …, 240, give j+1 the bytes and length of j+2 and advance its timestamp by 100 ns. Remove j+2, move j+3 to number 500,000 + j and add a copy of the original j+2 as number 600,000 + j. Preserve metadata on moves and copies. Apply all 100 operations atomically with the original timestamps as preconditions for existing rows. Expect 10,000 keys and 1,000 duplicate groups. The membership changes. Compare every row and every group against the expected state.
6. Simulate a denied read and a vanished file separately from the timings. Use numbers 7 and 8,888 in one traversal, require two explicit errors and exactly 9,998 good rows. Test a stale second event after a valid first event. All views must remain unchanged. Close and reopen the saved index and check the updated state.

## How we checked the comparison

- The three executable implementations agreed on the full inventories, query outputs, exact groups and post-change records. The stored database passed an integrity check. We also regenerated one million logical records in **ten separate 100,000-record partitions**. This checks partition-level correctness. The largest physical tree was 10,000 files.
- We used six repeated paired traversals, three starting with each reader. For resident comparisons, we ran one untimed warmup per implementation followed by 24 blocks. Every permutation of the three implementation orders occurred four times. A fixed shuffle used seed 17. Each trial built a fresh index, ran 32 queries, grouped duplicates and applied 100 changes. Checks were outside each timed phase. No samples were trimmed.
- Two controls compared the same reference query implementation against itself. Each used 20 pairs, 10 starting in each order. Each arm ran 16 two-query slices, alternating order between slices. We resampled whole pairs 10,000 times with replacement for descriptive 95% bootstrap intervals of the median ratio, using seed 1729. The expected ratio is 1. We required median ratios from 0.95 through 1.05 and each order median and interval endpoint from 0.90 through 1.10.

| Control | Median A/B | Bootstrap interval | A-first / B-first medians | Within bounds |
|:--|--:|--:|--:|:--|
| 1 | 1.0045 | 0.9705–1.0272 | 1.0072 / 0.9940 | Yes |
| 2 | 0.9935 | 0.9782–1.0078 | 0.9948 / 0.9916 | Yes |

**Both same-code controls met the stated bounds.** These controls only cover the reference query workload. They cannot certify other phases. Samples share one host and caches. Observed ranges are descriptive and do not establish tail latency, memory use or production speedups.

## What this means for coding agents

Before recommending a rewrite, make the agent specify when an index becomes usable, how it stays current and what happens if an update fails halfway through. Have it return a test case that would catch a stale answer even if the result count were correct. Report the first scan, preparation, repeated lookups and changes as different operations. A fast answer from an out-of-date index is a failed test.

**Limits.** All files were generated, tiny and local. The test reads entire contents to make equality independently checkable. Large media, real permissions changes, concurrent mutation, filesystem watchers, network storage and full application startup were outside scope. There is no native-language performance comparison here. The protocol and aggregate results are public. The engine source, tuning and raw observations are private. Others can reproduce the workload and compare outputs independently. Exact timings require the original implementation and environment.

## Reuse

© Greyflip. This report, including the test description and aggregate results, is licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Please credit Greyflip, link to the license and indicate changes. The license covers this report only.

