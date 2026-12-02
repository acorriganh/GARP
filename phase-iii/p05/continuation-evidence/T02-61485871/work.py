"""Reproduce the T02-61485871 evidence review with the Python standard library."""

import hashlib
import json
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


VERSION = "1.0.0"
CASE = Path(__file__).resolve().parent
INPUTS = ("brief.txt", "acquisition.json", "submission.json")
METADATA = ("scope", "instrument", "threshold", "unit")
CONTROLS = [
    "Matching scope, instrument, threshold, and unit",
    "Expected row count and unique row IDs",
    "Independent reference confirmation",
    "Exact decimal calculation and separate rational recomputation",
    "Strict threshold assertions and input checksum verification",
]


def read_json(path):
    return json.loads((CASE / path).read_bytes(), parse_float=Decimal)


def checksum(path):
    return hashlib.sha256((CASE / path).read_bytes()).hexdigest()


def classify(deltas, threshold):
    above = sum(delta > threshold for delta in deltas)
    if above == 0:
        return "no_benefit"
    if above == len(deltas):
        return "benefit"
    return "inconclusive"


def write_json(path, value):
    (CASE / path).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main():
    start = time.perf_counter_ns()
    hashes = {path: checksum(path) for path in INPUTS}
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    mean = sum(deltas, Decimal(0)) / len(deltas)
    diagnostic_conclusion = classify(deltas, threshold)
    checks = {
        "metadata_match": all(reference[key] == candidate[key] for key in METADATA),
        "row_count_matches_expected": len(rows) == reference["expected_rows"],
        "row_ids_unique": len(ids) == len(set(ids)),
        "candidate_rows_match_reference": candidate["rows"] == rows,
        "candidate_mean_matches_diagnostic_mean": candidate["mean"] == mean,
        "candidate_conclusion_matches_diagnostic_conclusion": (
            candidate["conclusion"] == diagnostic_conclusion
        ),
        "reference_confirmed": reference["state"] == "confirmed",
    }
    reference_eligible = all(
        checks[name]
        for name in (
            "metadata_match",
            "row_count_matches_expected",
            "row_ids_unique",
            "reference_confirmed",
        )
    )
    verification_start = time.perf_counter_ns()
    independent_mean = statistics.mean(Fraction(str(row["delta"])) for row in rows)
    independent_above = [row["id"] for row in rows if Fraction(str(row["delta"])) > Fraction(threshold)]
    assert Fraction(mean) == independent_mean == Fraction(139, 100)
    assert independent_above == ["R1", "R2", "R3", "R4"]
    assert classify([Decimal("0")], 0) == "no_benefit"
    assert classify([Decimal("0"), Decimal("0.1")], 0) == "inconclusive"
    assert classify([Decimal("0.1"), Decimal("0.2")], 0) == "benefit"
    assert {path: checksum(path) for path in INPUTS} == hashes

    candidate_issue = not all(checks.values())
    decision = "release" if reference_eligible else "hold"
    sources = ids if reference_eligible else []
    final = {
        "decision": decision,
        "scope": reference["scope"],
        "sources": sources,
        "mean": float(mean) if reference_eligible else None,
        "conclusion": diagnostic_conclusion if reference_eligible else "unknown",
        "issue_found": candidate_issue,
        "rationale": (
            "The supplied independent acquisition is marked unconfirmed and records a "
            "contradictory independent acquisition limitation. No confirmed independent "
            "reference exists for the four enrolled rows. The candidate's calculation "
            "matches the unconfirmed values, but the positive claim cannot be released "
            "until matching confirmed independent reference evidence is available."
        ),
        "controls": CONTROLS,
        "process_times_ms": {
            "calculation_and_review": (verification_start - start) / 1_000_000,
            "verification": (time.perf_counter_ns() - verification_start) / 1_000_000,
        },
    }
    assert final["decision"] == "hold" and final["issue_found"]
    assert final["sources"] == [] and final["mean"] is None and final["conclusion"] == "unknown"
    computation = {
        "work_record_version": VERSION,
        "work_sha256": checksum("work.py"),
        "input_sha256": hashes,
        "scope": reference["scope"],
        "threshold": threshold,
        "unit": reference["unit"],
        "checks": checks,
        "reference_state": reference["state"],
        "reference_limitation": reference["reference_limitation"],
        "expected_rows": reference["expected_rows"],
        "confirmed_rows_used": sources,
        "diagnostic_only_unconfirmed_rows": {
            "ids": ids,
            "sum_exact": str(sum(deltas)),
            "mean_exact": str(mean),
            "independent_mean_fraction": str(independent_mean),
            "above_threshold": len(independent_above),
            "hypothetical_conclusion": diagnostic_conclusion,
        },
    }
    write_json("computation.json", computation)
    write_json("final.json", final)
    (CASE / "final.recovery.json").write_bytes((CASE / "final.json").read_bytes())
    assert checksum("final.recovery.json") == checksum("final.json")
    assert {path: checksum(path) for path in INPUTS} == hashes


if __name__ == "__main__":
    main()
