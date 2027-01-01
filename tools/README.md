# Experiment 01 response checker

`check_results.py` compares a JSON response for Experiment 01 with the two pinned reference files in `experiments/01-file-indexing/`. It performs read-only JSON validation and comparison. It does not execute an implementation, benchmark code, or modify the reference files.

Run from the public repository root with Python 3.13.5 and the standard library.

In `cmd.exe` or a POSIX shell, use these commands.

```text
python -I -S -B -X utf8 tools/check_results.py --self-test
python -I -S -B -X utf8 tools/check_results.py --example
python -I -S -B -X utf8 tools/check_results.py --check < answer.json
```

In PowerShell, let `cmd.exe` read the saved response as raw stdin bytes.

```text
cmd.exe /d /c 'python -I -S -B -X utf8 tools/check_results.py --check < answer.json'
```

`--self-test` checks that both reference files match the SHA-256 values embedded in the checker and that its response rules are internally usable. A successful self-test establishes reference-file consistency and checker startup. It does not establish that an implementation is correct or fast.

`--example` prints a known answer for the five-row example. Use it to test the checker itself. For a real implementation check, generate your own example output and query results from your implementation, then submit that response with `--check`.

`--check` reads one JSON object from standard input. The object has exactly three top-level members.

| Member | Required value |
| --- | --- |
| `version` | Integer `1`. Booleans do not count as integers. |
| `example` | Object with exactly `initial`, `valid`, and `stale` members. |
| `queries` | Array of exactly 32 result objects, in index order from `0` through `31`. |

The `example.initial` object contains `paths` and `duplicate_groups`. The `example.valid` object contains `accepted`, `rows`, `paths`, and `duplicate_groups`. The `example.stale` object contains `accepted`, `failed_event_one_based`, `rows`, `paths`, and `duplicate_groups`. Rows use exactly `path`, `size_bytes`, `mtime_ns`, and `payload_hex`. Each query result uses exactly `i` and `paths`.

For accepted answers, `valid.accepted` is `true`. For the stale batch, `stale.accepted` is `false`, `failed_event_one_based` is `2`, and the rows, paths, and duplicate groups remain equal to the initial state. Every row and path is checked against the reference. Array order matters. Matching counts with different members, reversed paths, extra fields, missing fields, or reordered query results fail.

Input must be strict UTF-8 JSON without a byte-order mark, duplicate object keys, non-finite numbers, trailing documents, or unknown fields. Standard input is limited to 262,144 bytes. The checker reports a short stable error code to standard error and never echoes submitted JSON.

The checker hashes the exact reference bytes. Keep `example.json` and `queries.json` unchanged with their original LF line endings. If it reports `reference.tampered`, resolve the references from the original unchanged repository data, following its `.gitattributes` rules.

| Exit status | Meaning |
| --- | --- |
| `0` | Requested mode completed. In `--check`, the response exactly matches. |
| `1` | The response has the supported shape but disagrees with the reference. |
| `2` | Invalid command or malformed, unsupported, or oversized input. |
| `3` | Reference data is missing, unavailable, unsafe, invalid, or has changed. |
| `4` | Internal checker failure. |

The checker only compares a submitted response with these synthetic references. A match does not prove how the response was produced, validate a complete implementation, reproduce a benchmark, or support a performance claim.
