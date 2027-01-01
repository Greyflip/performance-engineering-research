# Plan and report a study

[Research home](README.md) · [Methods](METHODOLOGY.md) · [Contribution guide](CONTRIBUTING.md)

Write down the first four sections before measuring. Fill in the rest even when a candidate fails. For an example of a completed study, see [Experiment 01](experiments/01-file-indexing/REPORT.md).

## Decision

- What does someone want to do, and which delay, resource cost or failure matters?
- What do you expect, and what outcome would change your recommendation?
- Which earlier finding or published study motivates the question?

## Comparable alternatives

- Describe the baseline, best practical existing alternative and proposed change.
- Identify everything that varies, including algorithm, runtime, language, data representation, parallelism, I/O and process boundaries.
- Define the required behavior for success, errors, ordering and partial failure.

## Fixture and correctness

- Describe the synthetic generator, version, sizes, seed and expected output.
- Give a smallest worked example and an input where matching a count would be misleading.
- Specify a rollback or failure test and who checks the result independently.

## Measurement plan

- Identify the command users will run, clock boundaries and cold, prepared or incremental state.
- Record versions, build options and broad system characteristics without machine identifiers.
- Declare sample count, pairing, execution order, controls, warmups, stop rule, uncertainty method and meaningful effect threshold.
- For agent-assisted work, describe the task prompt, available hints, test access, review corrections and human effort. Remove private context.

## Results

| Operation and unit | Candidate | Samples | Median | Range or interval | Correctness | Notes |
|---|---|---:|---:|---|---|---|
| Replace with measured phase | Baseline | | | | | |
| Same phase and units | Alternative | | | | | |

Include failed or abandoned trials, deviations, missing counters, measurement overhead and reasons. Label projections separately. Where several phases form a session, measure the session or explain how observations were combined.

## Interpretation

- What was observed? What remains uncertain?
- Which implementation would you choose for this workload and why?
- What conditions reverse that choice? What would you roll back if it fails?
- Which claim deserves a second run on another machine or by another researcher?

## Reproduction and credit

Include the source revision, public-safe instructions, input identity, expected outputs, limitations, attribution and relevant primary references. Include a dated correction note if replacing a prior conclusion. Do not attach private code, personal file listings or raw logs.
