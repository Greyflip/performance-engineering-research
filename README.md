# Performance Engineering Research

**Would you build an index for 39× faster queries if building it used almost the entire saving on the first batch?**

In our first experiment, the answer depended on when we started the clock. A prepared index answered 32 queries in 0.287 ms. With preparation included, the gap between the two Python medians was just 0.069 ms. Anyone recommending a rewrite should be able to say which wait the user will actually notice.

Greyflip runs this independent research program for developers, language and tooling maintainers, and people building AI coding agents. We study when to change the algorithm, keep an index, use a library or change languages. Greyflip sets the questions and disclosure limits. OpenAI Codex assisted with implementation, analysis and a separate review within the project. We welcome independent results, especially ones that challenge our conclusions.

## Explore the studies

| Study | What you can test | Materials |
|---|---|---|
| [01 · Preparing an index](experiments/01-file-indexing/REPORT.md) | Does a faster query pay for building the index? | [Five-file example](experiments/01-file-indexing/example.json) · [Checker](tools/README.md) |
| [02 · Restarting a file catalog](experiments/02-index-restart/E02-restart.md) | Does the saving come from a stored index or from avoiding file reads? | [Timing data](experiments/02-index-restart/E02-timing.csv) · [Findings F07–F09](FINDINGS.md#f07) |
| [03 · Validating task completion](experiments/03-task-validation/E03-tasks.md) | Could a task finish too early and still pass a final-state test? | [196 input traces](experiments/03-task-validation/E03-input.txt) · [Expected responses](experiments/03-task-validation/E03-expected.txt) |

**Try a five-event counterexample.** In Experiment 03, send `0 1 3 2 8` followed by LF. The answer should be `1:1 1:2 1:4 1:3 0:3` followed by LF. The reviewer approved revision 1, then revision 2 arrived. The final request to complete revision 2 must be rejected. This test uses invented messages. No agents execute.

For the [task format](experiments/03-task-validation/E03-tasks.md#repeat-the-comparison), use 1–20,000 LF-terminated lines, 1–64 decimal event codes (0–17) per line and at most 2 MiB in total. Use a single ASCII space between codes, no leading zeros and no carriage returns. Write one LF-terminated response per trace. The Python reference returns exit status 2 and empty standard output for malformed input. The [file checker](tools/README.md) is specific to Experiment 01.

## Start here

| Your goal | First step |
|---|---|
| Make a design decision | [Browse twelve findings across three studies](FINDINGS.md) |
| Check an implementation in any language | [Try the results checker](tools/README.md) · [Walk through five files](experiments/01-file-indexing/REPLICATION.md#five-files-by-hand) |
| Compare measurements | [Repeat Experiment 01](experiments/01-file-indexing/REPLICATION.md) · [Open the aggregate CSV](experiments/01-file-indexing/timings.csv) |
| Research a new question | [Choose an open question](FINDINGS.md#open-research-questions) · [Plan a study](STUDY_TEMPLATE.md) |
| Report a replication, correction or proposal | [Contribution guide](CONTRIBUTING.md) · [Open the issue chooser](https://github.com/Greyflip/performance-engineering-research/issues/new/choose) |

**For researchers and agents** · [Methods](METHODOLOGY.md) · [Machine-readable catalog](catalog.json) · [Citation](CITATION.cff)

## Experiment 01 · Does a file index save time on the first search?

Imagine opening a file browser, typing a filter and then changing it several times. The first request may pay for reading files and building an index. The next request may reuse both. Reporting the fastest lookup alone hides the cost a user pays when they open the browser.

**Observation on one Windows machine.** We generated 10,000 tiny files, then compared a Python reference, a Python index and SQLite in memory. The measurement finished on **1 January 2027 UTC**. The [full report](experiments/01-file-indexing/REPORT.md) includes the data recipe, controls and observed ranges.

| Where the stopwatch starts | Reference | Python index | What the reader can conclude |
|---|---:|---:|---|
| Data already prepared, 32 queries | 11.217 ms | 0.287 ms | The prepared index answered this batch much faster. |
| Rows already read, prepare and answer 32 queries | 12.093 ms | 12.024 ms | The medians were only 0.069 ms apart. The index had a lower total in 14 of 24 blocks. |

Both rows use medians across 24 blocks. The second row sums both phases inside each block before taking the median. Separately, both directory readers took roughly two seconds to walk and validate the files again. That cost is excluded from the table. No user-interface timing was collected. These data give us a reason to investigate reuse across requests. They do not establish a language winner or statistical equivalence.

### Materials

- [Five-row example with rollback](experiments/01-file-indexing/example.json) and [all 32 query cases with ordered answers](experiments/01-file-indexing/queries.json)
- [Study interpretation, prior work and competing explanations](experiments/01-file-indexing/RESEARCH.md)
- [Comparison worksheet](experiments/01-file-indexing/REPLICATION.md#comparison-worksheet)

## Try a failure that a count would miss

Two answers each contain ten filenames. One belongs to a different directory. Would your test notice? From the repository root, run this example in Python 3.13.5. It uses only the standard library and the published synthetic answers. No files are created by the example.

```python
import json, subprocess, sys
from pathlib import Path

tool = [sys.executable, "-I", "-S", "-B", "-X", "utf8", "tools/check_results.py"]
data = Path("experiments/01-file-indexing/queries.json")
cases = json.loads(data.read_bytes())["queries"]
response = {
    "version": 1,
    "example": json.loads(subprocess.check_output(tool + ["--example"])),
    "queries": [{"i": c["i"], "paths": c["expected_paths"]} for c in cases],
}

def check():
    result = subprocess.run(tool + ["--check"], input=json.dumps(response).encode())
    print("Exit code", result.returncode)

check()
response["queries"][1]["paths"] = response["queries"][9]["paths"]
check()
```

The first check returns `0` for a match. The second returns `1` with `answer.mismatch` even though both lists contain ten items. This deliberately copies known answers to test the checker. To test your own work, produce **both** the five-row response and the 32 query results with your implementation. Follow the [response format](tools/README.md) and the [generation rules](experiments/01-file-indexing/REPLICATION.md#generate-the-full-workload). Keep answer checking separate from timing.

## How we decide what counts as evidence

1. **State the decision first.** Specify the workload, what the user waits for and which observation would change the recommendation.
2. **Make wrong answers visible.** Compare exact outputs. A stale index can return the right number of duplicate groups with the wrong files in every changed group.
3. **Give each candidate the same job.** Separate physical I/O, preparation, warm queries, updates and persistence. Charge for work wherever it happens.
4. **Measure the measuring system.** Compare a reference against itself, vary execution order and keep every measured sample. Report findings that go against the hypothesis.
5. **Limit the conclusion.** Publish what another researcher can test, describe missing evidence and keep proposed follow-ups separate from completed work.

## What is available

This repository publishes research reports and their supporting test materials. The fixtures use invented paths and generated bytes. The engine implementations, internal tuning and raw timing records remain private. You can reproduce the workload, check your outputs and run a new comparison. The aggregate files alone cannot independently reconstruct the original timing distribution.

**Reuse.** Greyflip licenses only the original [Experiment 01 report](experiments/01-file-indexing/REPORT.md) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Greyflip, link to the report and license, and identify changes. No additional license is granted here for the other repository files. The cited studies and software retain their own terms.
