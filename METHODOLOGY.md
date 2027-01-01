# How we run a study

[Research home](README.md) · [Study template](STUDY_TEMPLATE.md) · [Findings](FINDINGS.md) · [Submit a result](CONTRIBUTING.md)

A result should make it easier to decide what to do next. The same observation can support different decisions under different workloads. We keep a question, a measurement, an interpretation and a recommendation separate.

## 1. Define the decision before the run

Use the [study template](STUDY_TEMPLATE.md) to identify the person waiting for an answer, the operation they perform and the cost they pay. Choose a practical baseline, including an existing library or improved architecture when applicable. Specify the smallest difference worth acting on, the sample plan, resource limits and the evidence that would make you reject the change. Record deviations and their reasons.

For a language comparison, hold algorithms, inputs, output format and error behavior constant. For an architecture comparison, name the changed algorithm or data structure. A comparison that changes both can be useful for selecting a product implementation, but cannot isolate a language effect.

## 2. Establish correctness first

Use generated inputs. Publish a small example with exact expected results and at least one case where an appealing shortcut is wrong. Capture error handling, order, duplicates and the state after a failed change. Check the actual entry point. A self-test of an answer checker establishes only that the checker recognized the included cases.

In [Experiment 01](experiments/01-file-indexing/REPORT.md), a stale index could return 1,000 groups after the change batch and still contain 25 incorrect pairs. [Try that failure by hand](experiments/01-file-indexing/REPLICATION.md#five-files-by-hand).

## 3. Match the work

Record environment, versions, runtime configuration, build settings and whether a cache or index already exists. Define start and stop points. A user-facing result includes startup, transfers, conversion, validation and cleanup when the user actually waits for those costs. If you omit a phase, say so. Report memory and I/O when measured. Keep missing counters explicitly unknown.

Use complete paired blocks with a balanced order and declared warmups. Check measurement variability with identical work where appropriate. Preserve failed attempts and uncertainty. Distinguish an exploratory observation from a prespecified comparison. The [reference controls](experiments/01-file-indexing/REPLICATION.md#check-the-clock-and-workload-together) apply only to that study's query workload.

## 4. Review the evidence

| Record | Minimum evidence | How we use it |
|---|---|---|
| Proposal | Question, fixture, alternatives and rejection criterion | Prioritize a test. It has no measured outcome. |
| Observation | Reproducible procedure, revision, expected outputs, environment, results and limits | Inform a decision within the observed scope. |
| Inconclusive comparison | Identified uncertainty or failed control with retained observations | Explain why the evidence does not identify a winner. |
| Replication report | Separate run, source revision, comparison with the original protocol and all deviations | Evaluate agreement or disagreement. A submitted issue alone is unverified. |
| Correction | Affected finding, supporting evidence and replacement interpretation | Link the old and new versions and retain the prior record. |

A second calculation of the same samples checks arithmetic. A fresh run checks repeatability. A different team performing its own run supplies stronger evidence of external reproducibility. We say which occurred.

## 5. Publish what can be checked

For each experiment, keep a stable study ID, question, results, limitations, test instructions and source links. Give a finding its own ID when another developer could use it or challenge it. Link follow-up questions to the observation that motivated them. The [catalog](catalog.json) stores these relationships in JSON. A public study can inform a local practice without making it a universal rule.

Before release we check the proposed file list, measurements, generated examples, attribution, links and exposure of sensitive material. After publication we compare the files with the reviewed revision. Material corrections should identify the affected version. No raw private logs or identifiable datasets are required.

## Background and citation

[Research notes](experiments/01-file-indexing/RESEARCH.md#relation-to-published-research) explain how the first question relates to repository-level optimization benchmarks. The examples are much smaller than production workloads. Results here cannot rank coding agents.

Cite Greyflip, *Performance Engineering Research*, the study and finding identifiers, and the immutable commit you used. For example, [the first complete Experiment 01 materials](https://github.com/Greyflip/performance-engineering-research/tree/bb50028854f6c6543da14787483779e95664e6cc/experiments/01-file-indexing) preserve the initial report and test data. Use [CITATION.cff](CITATION.cff) for repository citation metadata. The [report license](experiments/01-file-indexing/REPORT.md#reuse) applies only to that report.
