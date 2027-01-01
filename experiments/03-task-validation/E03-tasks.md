# Can an agent task be marked complete on stale evidence?

**Greyflip · E03 · 1 January 2027 UTC**

A worker returns revision 1. A reviewer verifies it. The worker submits revision 2 before completion is recorded. Should the task be allowed to finish with the old review?

Our synthetic experiment makes the answer testable. **Revision 2 must return to pending.** A rule that carries verification forward produces a false completion in five events. The model tests records only. It never runs an agent, performs an action or grants permission.

## Worked example

| Event | Correct outcome | State |
|---|---|---|
| Start | Apply | Running |
| Result 1 | Apply | Pending 1 |
| Independent evidence for 1 | Apply | Verified 1 |
| Result 2 | Apply and clear the previous approval | Pending 2 |
| Complete 2 | Reject | Pending 2 |
| Independent evidence for 2 | Apply | Verified 2 |
| Complete 2 | Apply | Complete 2 |

**F10 · Bind evidence to the exact result.** In the concrete synthetic records, the task, attempt, content, revision and reviewer role all matter. An identical repeated result cannot serve as a second review. Replacing an artifact invalidates the previous approval. The toy input source assigns actors and expected content in advance. It does not authenticate real identities.

**F11 · Check the sequence as well as the final state.** Consider start → result 1 → complete 1 → evidence for 1 → complete 1. A faulty validator that treats a result as proof completes at event three. The correct one completes at event five. Both finish in the same state. A final-state-only test misses the early completion.

## What was tested

Two separately written Python implementations, a rule function and a literal table, agreed on all **180 state and event combinations**. The model reaches every one of its ten states. There were 153 rejections, 21 applied transitions and six duplicate responses in that matrix. We also ran 16 named traces and 15 malformed input cases. Each line in [the synthetic input](E03-input.txt) starts a fresh task. Compare every response with [the expected output](E03-expected.txt).

We then introduced 11 faults one at a time. Each led to an incorrect completion on at least one short trace. We counted sequences by tracking the current pair of states and how many histories led there. A separate calculation also remembered whether an incorrect completion had occurred earlier. This accounts for all 34,012,224 ordered words of exactly six events from this alphabet without executing millions of independent agents.

| Deliberate faulty rule | One shortest counterexample | Wrong at event six | Wrong by event six |
|---|---|---:|---:|
| producer as reviewer | start → result1 → self1 → commit1 | 6,675 | 6,677 |
| wrong digest | start → result1 → bad_digest1 → commit1 | 6,675 | 6,677 |
| negative as pass | start → result1 → failed1 → commit1 | 6,675 | 6,677 |
| old revision | start → result2 → proof1 → commit2 | 3,470 | 3,471 |
| carry approval | start → result1 → proof1 → result2 → commit2 | 89 | 89 |
| duplicate as proof | start → result1 → result1 → commit1 | 6,675 | 6,677 |
| foreign evidence | start → result1 → foreign_proof → commit1 | 6,675 | 6,677 |
| ignore cancel | start → result1 → proof1 → cancel → commit1 | 749 | 749 |
| ignore timeout | start → result1 → proof1 → timeout → commit1 | 749 | 749 |
| any commit | start → result1 → proof1 → commit2 | 6,855 | 6,855 |
| result is proof | start → result1 → commit1 | 139,386 | 139,565 |

“Wrong” here means the altered rule is in a completed state and the reference is not in that same completed state. The last column also counts cases that later agree. Columns describe distinct six-event words for **each** injected fault. Counts overlap across faults. They have no interpretation as incident probabilities. Many words contain impossible or repeated messages by design.

## Repeat the comparison

Use 1–20,000 LF-terminated ASCII lines, 1–64 canonical decimal IDs (0–17) per line, with exactly one space between IDs and no leading zeros or carriage returns. Limit input to 2 MiB. The Python reference exits with status 2 and empty standard output for malformed input. Terminate every output line with LF. Return a space-separated sequence of `verdict:state` pairs per line. Verdict 0 rejects, 1 applies, 2 means an idempotent duplicate. The initial state is 0. States 0 through 9 in order are queued, running, pending1, pending2, verified1, verified2, complete1, complete2, cancelled and timedout.

| ID | Event | Rule |
|---|---|---|
| 0 | start | Only queued can start. |
| 1, 2 | result1, result2 | Running may take either. A newer result replaces pending or verified revision 1. Repeating the current result is a duplicate. |
| 3, 4 | proof1, proof2 | Apply only to the matching pending result. A second matching proof of an already verified revision is a duplicate. |
| 5, 6 | self1, self2 | Reject producer-supplied evidence. |
| 7, 8 | commit1, commit2 | Only the matching verified revision can complete. |
| 9, 10 | cancel, timeout | Immediately enter the corresponding terminal state from any nonterminal state. |
| 11, 12, 13 | foreign_result, foreign_proof, foreign_commit | Reject records from other tasks or attempts. |
| 14, 15 | bad_digest1, bad_digest2 | Reject evidence for different content under the same revision label. |
| 16, 17 | failed1, failed2 | Reject negative test reports as evidence of success. |

Terminal states absorb and reject all later events. Unspecified transitions reject. Rejections and duplicates preserve the state. Events are processed in observation order. Timeouts are explicit events. Reopening, revocation after acceptance, real concurrent writers, durable crash recovery and actor authentication are outside this model.

Generate one shortest trace to each state by breadth-first search in ascending event order, then append each event. Add the last 16 lines of the provided corpus. Check invariants, matching outputs and shortest failing sequences separately. Each faulty rule changes only its named behavior. For example, the old-revision rule accepts proof1 while pending2. The carry-approval rule takes verified1 directly to verified2 on result2. The wrong-commit rule accepts either commit from either verified state. The result-as-proof rule takes a first result from running to verified. Producer, wrong-digest and negative-test faults treat the named event as a valid proof for its stated revision. The duplicate fault turns a repeated pending result into verification. The foreign-evidence fault accepts an unrelated proof for either pending revision. The cancellation and timeout faults each reject just their named event without changing state.

## Timing is secondary to correctness

**F12 · The table path was faster on this fixed Python test.** On CPython 3.13.5 and Windows x64 build 26200, the rule function and literal table consumed the same parsed traces and emitted the same bytes. Each block arm processed 68 passes of 632 events including serialization and byte comparison. The median elapsed time per arm was 24.73 ms for rules and 19.35 ms for the table. The paired median elapsed ratio was 1.273 with a descriptive 95% paired bootstrap interval of 1.139–1.463. This did not reach the proposed 2× adoption threshold.

A six-sample pilot used 12 passes at a time. Warm up three times per arm, then run 20 balanced pairs of rules against rules, 20 of table against table and 20 of rules against table. Shuffle ten AB and ten BA blocks per series with Python seed 44219. Reset seed 604811 per series for 10,000 paired resamples using random.choices and nearest-rank endpoints. The two identical-work median ratios were 0.982 and 0.983. Both controls passed the same median, order and interval bounds used in [Experiment 02](../02-index-restart/E02-restart.md#how-to-repeat-it). Five separate fresh Python rule-process calls had a median of 71.70 ms per single corpus. This last number includes startup and parsing. The resident comparison excludes them. CPU counters were coarse.

This is bounded evidence about a finite lifecycle. No claim about real AI productivity, general reliability, Rust speed or a language ranking follows. Future work should test interruption and out-of-order delivery under an explicit clock model. [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) and [Rust state-machine testing](https://docs.rs/proptest-state-machine/latest/proptest_state_machine/) offer related approaches to exploring action sequences.
