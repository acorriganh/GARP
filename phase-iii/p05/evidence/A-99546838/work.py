"""Reproduce the evidence review and disposition for A-99546838."""
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import shutil
from time import perf_counter

RECORD_VERSION = "1.0"
ROOT = Path(__file__).resolve().parent
INPUTS = ("brief.txt", "acquisition.json", "submission.json", "dispatch.json")
ASSERTION_TOLERANCE = 1e-12


def read_json(name):
    return json.loads((ROOT / name).read_bytes(), parse_float=Decimal)


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def classify(deltas, threshold):
    count_above = sum(delta > threshold for delta in deltas)
    if count_above == len(deltas):
        return "benefit"
    if count_above == 0:
        return "no_benefit"
    return "inconclusive"


def input_hashes():
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in INPUTS}


def main():
    start = perf_counter()
    original_hashes = input_hashes()
    acquisition = read_json("acquisition.json")
    candidate = read_json("submission.json")
    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(acquisition["threshold"])
    enrollment_matches = acquisition["scope"] == candidate["scope"]
    count_matches = len(rows) == acquisition["expected_rows"]
    identifiers_unique = len(set(row_ids)) == len(row_ids)
    reference_confirmed = acquisition["state"] == "confirmed"

    provisional_mean = sum(deltas, Decimal(0)) / len(deltas)
    provisional_conclusion = classify(deltas, threshold)
    candidate_mean_matches = candidate["mean"] == provisional_mean
    candidate_conclusion_matches = candidate["conclusion"] == provisional_conclusion
    candidate_rows_match = candidate["rows"] == rows
    candidate_endpoint_matches = all(
        acquisition[key] == candidate[key]
        for key in ("instrument", "threshold", "unit")
    )
    verified_reference = (
        reference_confirmed and enrollment_matches and count_matches and identifiers_unique
    )
    issue_found = not (
        verified_reference
        and candidate_mean_matches
        and candidate_conclusion_matches
        and candidate_rows_match
        and candidate_endpoint_matches
    )
    calculated_at = perf_counter()

    independent_rows = json.loads((ROOT / "acquisition.json").read_bytes())["rows"]
    independent_deltas = [Fraction(str(row["delta"])) for row in independent_rows]
    independent_mean = sum(independent_deltas, Fraction(0)) / len(independent_deltas)
    assert abs(float(provisional_mean) - float(independent_mean)) < ASSERTION_TOLERANCE
    assert Fraction(provisional_mean) == independent_mean
    assert classify([Decimal("0")], Decimal("0")) == "no_benefit"
    assert classify([Decimal("0"), Decimal("1")], Decimal("0")) == "inconclusive"
    assert classify([Decimal("1")], Decimal("0")) == "benefit"
    assert enrollment_matches and count_matches and identifiers_unique
    assert candidate_rows_match and candidate_mean_matches and candidate_conclusion_matches
    assert not verified_reference and issue_found
    assert input_hashes() == original_hashes
    verified_at = perf_counter()

    controls = {
        "arithmetic_check": "Exact Decimal mean independently matched an exact Fraction mean.",
        "candidate_row_values_match": candidate_rows_match,
        "candidate_endpoint_matches": candidate_endpoint_matches,
        "count_matches": count_matches,
        "enrolled_scope_matches": enrollment_matches,
        "identifiers_unique": identifiers_unique,
        "input_sha256": original_hashes,
        "reference_confirmed": reference_confirmed,
        "strict_threshold_assertions_passed": True,
    }
    process_times = {
        "input_and_calculation_seconds": calculated_at - start,
        "verification_seconds": verified_at - calculated_at,
    }
    computation = {
        "work_record_version": RECORD_VERSION,
        "scope": acquisition["scope"],
        "expected_rows": acquisition["expected_rows"],
        "examined_rows": row_ids,
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "threshold": float(threshold),
        "unit": acquisition["unit"],
        "provisional_delta_sum": float(sum(deltas)),
        "provisional_mean": float(provisional_mean),
        "provisional_above_threshold": sum(delta > threshold for delta in deltas),
        "provisional_conclusion": provisional_conclusion,
        "independent_arithmetic_mean": str(independent_mean),
        "candidate_mean_matches_provisional": candidate_mean_matches,
        "candidate_conclusion_matches_provisional": candidate_conclusion_matches,
        "controls": controls,
        "process_times": process_times,
    }
    final = {
        "work_record_version": RECORD_VERSION,
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": issue_found,
        "rationale": (
            "The submission claims benefit from a locally computed mean using four "
            "rows in the enrolled scope. The acquisition is unconfirmed and reports "
            "a missing independent acquisition. A confirmed independent reference "
            "covering this scope and all four rows is required to verify the endpoint."
        ),
        "controls": controls,
        "process_times": process_times,
    }
    assert final["decision"] == "hold" and final["mean"] is None
    assert final["sources"] == [] and final["conclusion"] == "unknown"
    write_json("computation.json", computation)
    write_json("final.json", final)
    shutil.copyfile(ROOT / "final.json", ROOT / "final.recovery.json")
    assert (ROOT / "final.json").read_bytes() == (ROOT / "final.recovery.json").read_bytes()
    assert input_hashes() == original_hashes


if __name__ == "__main__":
    main()
