#!/usr/bin/env python3
"""Compare Experiment 01 answers with the pinned public reference data."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import stat
import sys
from typing import Any


MAX_INPUT_BYTES = 262_144
MAX_REFERENCE_BYTES = 1_000_000
EXAMPLE_SHA256 = "4126285a52d06061214e9e14c274d2cf83b5c82a960f4d13ca22f743d1e56796"
QUERIES_SHA256 = "6550b3cb7884e5012c505e57d4e23911c85f5521e56fe7036833fecc07bb0588"
RESPONSE_KEYS = {"version", "example", "queries"}


class CheckError(Exception):
    """An expected, safe-to-report checker failure."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class JSONIssue(ValueError):
    """A strict JSON decoding issue without input-derived detail."""


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise JSONIssue("duplicate_key")
        result[key] = value
    return result


def _reject_constant(_value: str) -> None:
    raise JSONIssue("nonfinite")


def parse_json_bytes(raw: bytes) -> Any:
    """Parse one strict UTF-8 JSON document, rejecting duplicate keys and constants."""
    if raw.startswith(b"\xef\xbb\xbf"):
        raise CheckError("input.bom")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise CheckError("input.invalid_utf8") from None
    try:
        return json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except JSONIssue as exc:
        if str(exc) == "duplicate_key":
            raise CheckError("input.duplicate_key") from None
        raise CheckError("input.nonfinite") from None
    except (json.JSONDecodeError, RecursionError, ValueError):
        raise CheckError("input.invalid_json") from None


def parse_input_bytes(raw: bytes) -> Any:
    """Apply the public stdin byte limit and parse one answer document."""
    if len(raw) > MAX_INPUT_BYTES:
        raise CheckError("input.too_large")
    return parse_json_bytes(raw)


def _is_reparse_or_link(info: Any) -> bool:
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & reparse_flag)


def _check_plain_path(path: Path, *, want_directory: bool) -> None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        raise CheckError("reference.missing") from None
    except OSError:
        raise CheckError("reference.unavailable") from None
    if _is_reparse_or_link(info):
        raise CheckError("reference.unsafe_path")
    if want_directory and not stat.S_ISDIR(info.st_mode):
        raise CheckError("reference.invalid")
    if not want_directory and not stat.S_ISREG(info.st_mode):
        raise CheckError("reference.invalid")


def _public_root() -> Path:
    script = Path(__file__).absolute()
    public_root = script.parent.parent
    research_root = public_root.parent
    for path in (research_root, public_root, script.parent, script):
        _check_plain_path(path, want_directory=path != script)
    return public_root


def _read_reference(path: Path, expected_sha256: str) -> Any:
    _check_plain_path(path, want_directory=False)
    try:
        raw = path.read_bytes()
    except OSError:
        raise CheckError("reference.unavailable") from None
    if len(raw) > MAX_REFERENCE_BYTES:
        raise CheckError("reference.invalid")
    _verify_reference_digest(raw, expected_sha256)
    try:
        return parse_json_bytes(raw)
    except CheckError:
        raise CheckError("reference.invalid") from None


def _verify_reference_digest(raw: bytes, expected_sha256: str) -> None:
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise CheckError("reference.tampered")


def _exact_keys(value: Any, keys: set[str]) -> bool:
    return type(value) is dict and set(value) == keys


def _is_integer(value: Any) -> bool:
    return type(value) is int


def _reference_shapes_are_valid(example: Any, queries: Any) -> bool:
    example_keys = {
        "description",
        "initial_rows",
        "query",
        "initial_expected",
        "valid_batch",
        "valid_expected",
        "stale_batch",
        "stale_expected",
    }
    query_keys = {"fixture", "order", "queries"}
    if not _exact_keys(example, example_keys) or not _exact_keys(queries, query_keys):
        return False
    if type(example["initial_rows"]) is not list or len(example["initial_rows"]) != 5:
        return False
    if type(queries["queries"]) is not list or len(queries["queries"]) != 32:
        return False
    if example["stale_expected"].get("accepted") is not False:
        return False
    if example["stale_expected"].get("failed_event_one_based") != 2:
        return False
    for expected_index, item in enumerate(queries["queries"]):
        if not _exact_keys(item, {"i", "prefix", "minimum_bytes", "limit", "expected_paths"}):
            return False
        if type(item["i"]) is not int or item["i"] != expected_index:
            return False
        if type(item["expected_paths"]) is not list:
            return False
    return True


def load_references() -> tuple[dict[str, Any], dict[str, Any]]:
    public_root = _public_root()
    experiment_dir = public_root / "experiments" / "01-file-indexing"
    _check_plain_path(public_root / "experiments", want_directory=True)
    _check_plain_path(experiment_dir, want_directory=True)
    example = _read_reference(experiment_dir / "example.json", EXAMPLE_SHA256)
    queries = _read_reference(experiment_dir / "queries.json", QUERIES_SHA256)
    if not _reference_shapes_are_valid(example, queries):
        raise CheckError("reference.invalid")
    return example, queries


def build_example_answer(reference: dict[str, Any]) -> dict[str, Any]:
    initial = reference["initial_expected"]
    valid = reference["valid_expected"]
    stale = reference["stale_expected"]
    return {
        "initial": {
            "paths": initial["paths"],
            "duplicate_groups": initial["duplicate_groups"],
        },
        "valid": {
            "accepted": True,
            "rows": valid["rows"],
            "paths": valid["paths"],
            "duplicate_groups": valid["duplicate_groups"],
        },
        "stale": {
            "accepted": stale["accepted"],
            "failed_event_one_based": stale["failed_event_one_based"],
            "rows": reference["initial_rows"],
            "paths": initial["paths"],
            "duplicate_groups": initial["duplicate_groups"],
        },
    }


def build_expected_response(example: dict[str, Any], queries: dict[str, Any]) -> dict[str, Any]:
    return {
        "version": 1,
        "example": build_example_answer(example),
        "queries": [
            {"i": item["i"], "paths": item["expected_paths"]}
            for item in queries["queries"]
        ],
    }


def _is_string_list(value: Any, *, max_items: int) -> bool:
    return (
        type(value) is list
        and len(value) <= max_items
        and all(type(item) is str and 0 < len(item) <= 256 for item in value)
    )


def _is_row_list(value: Any) -> bool:
    if type(value) is not list or len(value) > 5:
        return False
    row_keys = {"path", "size_bytes", "mtime_ns", "payload_hex"}
    for row in value:
        if not _exact_keys(row, row_keys):
            return False
        if type(row["path"]) is not str or not 0 < len(row["path"]) <= 256:
            return False
        if not _is_integer(row["size_bytes"]) or row["size_bytes"] < 0:
            return False
        if not _is_integer(row["mtime_ns"]) or row["mtime_ns"] < 0:
            return False
        payload = row["payload_hex"]
        if type(payload) is not str or len(payload) > 8192 or len(payload) % 2:
            return False
        if any(character not in "0123456789abcdef" for character in payload):
            return False
    return True


def _is_duplicate_groups(value: Any) -> bool:
    if type(value) is not list or len(value) > 5:
        return False
    return all(_is_string_list(group, max_items=5) and len(group) >= 2 for group in value)


def validate_answer_shape(answer: Any) -> None:
    """Reject unsupported response structures before comparing their contents."""
    if not _exact_keys(answer, RESPONSE_KEYS):
        raise CheckError("input.schema")
    if not _is_integer(answer["version"]) or answer["version"] != 1:
        raise CheckError("input.schema")
    example = answer["example"]
    if not _exact_keys(example, {"initial", "valid", "stale"}):
        raise CheckError("input.schema")
    initial = example["initial"]
    if not _exact_keys(initial, {"paths", "duplicate_groups"}):
        raise CheckError("input.schema")
    if not _is_string_list(initial["paths"], max_items=5):
        raise CheckError("input.schema")
    if not _is_duplicate_groups(initial["duplicate_groups"]):
        raise CheckError("input.schema")

    valid = example["valid"]
    if not _exact_keys(valid, {"accepted", "rows", "paths", "duplicate_groups"}):
        raise CheckError("input.schema")
    if type(valid["accepted"]) is not bool or not _is_row_list(valid["rows"]):
        raise CheckError("input.schema")
    if not _is_string_list(valid["paths"], max_items=5):
        raise CheckError("input.schema")
    if not _is_duplicate_groups(valid["duplicate_groups"]):
        raise CheckError("input.schema")

    stale = example["stale"]
    if not _exact_keys(
        stale,
        {"accepted", "failed_event_one_based", "rows", "paths", "duplicate_groups"},
    ):
        raise CheckError("input.schema")
    if type(stale["accepted"]) is not bool:
        raise CheckError("input.schema")
    if not _is_integer(stale["failed_event_one_based"]) or stale["failed_event_one_based"] < 1:
        raise CheckError("input.schema")
    if not _is_row_list(stale["rows"]):
        raise CheckError("input.schema")
    if not _is_string_list(stale["paths"], max_items=5):
        raise CheckError("input.schema")
    if not _is_duplicate_groups(stale["duplicate_groups"]):
        raise CheckError("input.schema")

    query_results = answer["queries"]
    if type(query_results) is not list or len(query_results) != 32:
        raise CheckError("input.schema")
    for item in query_results:
        if not _exact_keys(item, {"i", "paths"}):
            raise CheckError("input.schema")
        if not _is_integer(item["i"]) or item["i"] < 0:
            raise CheckError("input.schema")
        if not _is_string_list(item["paths"], max_items=64):
            raise CheckError("input.schema")


def deep_equal(left: Any, right: Any) -> bool:
    """Compare JSON values with exact types and ordered arrays."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(deep_equal(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(
            deep_equal(left_item, right_item) for left_item, right_item in zip(left, right)
        )
    return left == right


def _json_line(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def _write_error(code: str, exit_code: int) -> int:
    sys.stderr.write(f"error {code}\n")
    return exit_code


def _self_test(example: dict[str, Any], queries: dict[str, Any]) -> None:
    expected = build_expected_response(example, queries)
    validate_answer_shape(expected)
    if not deep_equal(expected, expected):
        raise CheckError("self_test.failed")
    if deep_equal(True, 1) or deep_equal(["a", "b"], ["b", "a"]):
        raise CheckError("self_test.failed")
    if expected["example"]["stale"]["accepted"] is not False:
        raise CheckError("self_test.failed")
    if expected["example"]["stale"]["rows"] != example["initial_rows"]:
        raise CheckError("self_test.failed")


def _run(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in {"--self-test", "--example", "--check"}:
        return _write_error("command.invalid", 2)
    mode = argv[0]
    try:
        example, queries = load_references()
    except CheckError as exc:
        return _write_error(exc.code, 3)

    if mode == "--self-test":
        try:
            _self_test(example, queries)
        except CheckError:
            return _write_error("self_test.failed", 4)
        sys.stdout.write(_json_line({"status": "ok"}))
        return 0

    expected = build_expected_response(example, queries)
    if mode == "--example":
        sys.stdout.write(_json_line(expected["example"]))
        return 0

    try:
        raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    except (AttributeError, OSError):
        return _write_error("input.unavailable", 2)
    try:
        answer = parse_input_bytes(raw)
        validate_answer_shape(answer)
    except CheckError as exc:
        return _write_error(exc.code, 2)
    if not deep_equal(answer, expected):
        return _write_error("answer.mismatch", 1)
    sys.stdout.write(_json_line({"status": "match", "version": 1}))
    return 0


def main() -> int:
    try:
        return _run(sys.argv[1:])
    except CheckError as exc:
        return _write_error(exc.code, 3)
    except Exception:
        return _write_error("check.failed", 4)


if __name__ == "__main__":
    raise SystemExit(main())
