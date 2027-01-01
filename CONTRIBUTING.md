# Contributing

Contributions can check a published result, correct a factual error, or propose a study. A useful report may be negative or inconclusive. Keep every claim tied to the workload and evidence that support it.

## Read the study material

- Start with [Experiment 01](experiments/01-file-indexing/REPORT.md) and its [replication guide](experiments/01-file-indexing/REPLICATION.md).
- Read the [tool instructions](tools/README.md) and [research methodology](METHODOLOGY.md) before reporting measurements.
- Cite the study ID, any relevant finding ID, and the exact repository revision you used.

## Submit a replication result

Use the [replication issue template](.github/ISSUE_TEMPLATE/replication.md). Report correctness separately from timing. Include the public workload, the revision, a broad environment description, the checks you ran, sample counts and units, control results, deviations, failures, and limitations. Keep failed or inconclusive controls visible. Do not paste raw logs or claim that matching outputs establish a performance result.

A submitted result is an observation until another person can independently follow the stated procedure, check the same revision and confirm the important correctness cases, including an adverse case. A small synthetic study cannot establish a universal default, production performance, large-media behavior, or a language ranking.

## Suggest a correction

Use the [correction issue template](.github/ISSUE_TEMPLATE/correction.md). Point to the exact public claim and revision, explain what appears wrong, and provide the smallest public source or synthetic example that demonstrates the issue. Say what evidence could contradict your interpretation. Mark an uncertain interpretation as a question rather than a confirmed error.

## Propose a study

Use the [study proposal template](.github/ISSUE_TEMPLATE/proposal.md). State the question, the decision it could inform, the comparison, correctness checks, measurement boundary, controls, and a result that would count against the proposal. A proposal is a request for review. It does not authorize an experiment or establish a result.

## Protect privacy and handle credit

Share only public-safe, synthetic information. Do not include personal or customer data, work material, credentials, private paths, machine identifiers, proprietary code, raw logs, or real file listings. Summarize measurements and retain only the detail needed to review the claim.

Credit is optional. If you want attribution, provide the exact public name or handle to use for this contribution. Otherwise write `No attribution`. Do not include a legal name, email address, contact details, or other private information.
