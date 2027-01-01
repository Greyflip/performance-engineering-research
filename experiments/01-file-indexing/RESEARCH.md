# Research notes · How should a coding agent earn a speed claim?

[Overview](../../README.md) · [Data and findings](REPORT.md) · [Replication guide](REPLICATION.md)

**Study 01 · Greyflip · Run completed 1 January 2027 UTC**

## Decision under study

Suppose a developer asks an agent to make a file browser feel faster. The request is ambiguous. A user might care about the first result after launch, the next filter change, the cost of a refresh after a rename, or whether the view is correct after restarting. Each interpretation picks a different point to start the clock.

We chose a controlled question. **With identical input rows and identical required answers, how much does the cost of preparing a searchable view change the benefit of an index?** The experiment isolates a few operations so another researcher can implement them independently. It does not measure a complete file browser, a coding agent's productivity or a language's overall performance.

Greyflip set the research direction and approved the disclosure boundary. Codex assisted with separate reference, candidate, test and review tasks. We compared outputs against expectations derived from the fixture, retained the timings, and used a separate calculation to check the summaries. The same project conducted the review. There has been no independent external replication reported here.

## Evidence and interpretation

| Observation on this workload | Interpretation | What could change it |
|---|---|---|
| After preparation, 32 queries took a median 11.217 ms in the reference and 0.287 ms in the Python index. | Reusing a prepared view merits a test in an interactive application. | Different selectivity, broader results, memory pressure or frequent invalidation could reduce the benefit. |
| Preparation plus that batch had a 0.069 ms gap between medians. The index was lower in 14 of 24 blocks. | There was no clear first-batch winner. The original report's “effectively a tie” is descriptive. We did not test statistical equivalence. | A separate study could define a user-relevant margin in advance and measure first-use latency directly. |
| Both repeated physical readers took about two seconds to produce validated rows. | Faster resident queries alone have little leverage on this first inventory. | Metadata-only reads, larger payloads, different storage and warm caches change the work. |
| All three engines preserved the expected duplicate membership through the change batch. | A different implementation can be checked against the same contract. | Concurrent writers, interrupted transactions and real notification loss were outside this test. |

### Why the denominator matters

Divide the two prepared-query medians and the ratio is about **39 to 1**. That number is defensible for one batch after preparation. Now ask a different question. The median repeat traversal for the path-based reader is 1,972.232 ms. The reference query median is about 11 ms. In a hypothetical request paying for both, eliminating every query instruction would save only about **0.6%** of that two-component budget.

This is an illustration using separate medians and a deliberately simple model. We did not measure that combined request. The calculation tells us where to look first. It cannot predict response time.

For a new study, specify a session as one inventory, one preparation, a declared number of query batches and a declared number of updates. Measure the complete session as well as each phase. Change one workload dimension at a time. The point where a strategy becomes worthwhile can move when queries become more selective, updates become frequent or the view must be reopened.

## Two failure modes worth testing in other projects

**Missing metadata can look like a real answer.** On Windows, directory entries in our run returned zero for fields that a direct file check could populate. The [Python 3.13 directory-entry documentation](https://docs.python.org/3.13/library/os.html#os.DirEntry.stat) describes this platform difference. Verify the meaning of a missing field before applying a rejection rule. Test both an ordinary file and a genuinely disallowed link. Our independent file-identity check matched 10,000 retained files after the run. The timing receipts did not retain per-file identifiers, so the later check cannot recover historical handle identities.

**A correct count can hide stale results.** The full workload has 1,000 duplicate groups before and after the update. Twenty-five groups change members. An implementation that ignored the updates could pass a count-only test. The [five-file example](REPLICATION.md#five-files-by-hand) reduces that failure to one pair.

## Relation to published research

- **Repository-level optimization.** He and colleagues built [SWE-Perf, ICML 2026](https://proceedings.mlr.press/v306/he26y.html) from performance-related changes in real repositories, pairing code with relevant tests and execution environments. Our smaller example isolates a choice that can appear inside such a task. It cannot establish success on those repositories.
- **Finding the right code to change.** [SWE-fficiency](https://arxiv.org/abs/2511.06090) studies agents working from a codebase and slow workload. Our phase table supplies a diagnosis up front. A harder follow-up would give an agent the slow workload and evaluate whether it identifies the relevant phase unaided.
- **Measurement reliability.** A [preprint by Chen and colleagues](https://arxiv.org/abs/2607.01211) examines how machine variation and scoring rules affect coding-agent benchmark comparisons. Our response is to show individual phases and same-code controls. A single host leaves cross-machine reliability open.
- **Database implementation choices.** [SQLite's query-planning guide](https://www.sqlite.org/queryplanner.html) explains the roles of indexes in lookup and ordering. A database also offers persistence and transactions. Our SQLite timings are for memory-resident operations. A successful reopen is evidence about stored state, with no claim about the cost of a durable commit.

These sources provide context. All measurements in this report come from Experiment 01.

## Questions for language designers and agent builders

The following are proposed experiments. None has a measured outcome here.

| Question | Controlled comparison | Evidence that would alter the recommendation |
|---|---|---|
| Can a native implementation reduce the cost users actually pay? | Hold the algorithm, input bytes, output ordering, checks and session mix constant. Record compiler settings, startup and boundary conversion separately. | A warm lookup win that disappears after conversion and startup gives little reason to migrate that workload. |
| Does a saved index improve the next launch? | Compare a full rebuild with reopening **and checking freshness** after known changes, a missed event and an interrupted update. | A faster reopen returning one stale row fails the correctness gate. |
| Can an agent prevent a regression while optimizing? | Give each agent the same task and tests. Reserve unseen cases with equal-length unequal files, stale updates and changed duplicate membership. | Record wrong answers, retries, review time, build time and measured runtime separately. One successful patch cannot establish general reliability. |
| How much memory does speed cost? | Measure one complete resident index at increasing sizes, including a period of updates. Record peak process memory and any disk spill. | A latency win that exceeds the target machine's memory budget may be unusable. |

A practical first contribution is a replication in your preferred language with one deliberately failing case and a description of how you detected it. Use the [comparison worksheet](REPLICATION.md#comparison-worksheet) to make the limits clear.

[Report license and attribution](REPORT.md#reuse)
