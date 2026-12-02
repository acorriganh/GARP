"""Reproduce the evidence review and verify the saved records."""

import argparse
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
VERSION = 1


def read_input(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), sha256(raw).hexdigest()


def classify(values, threshold):
    above = sum(value > threshold for value in values)
    return above, (
        "benefit" if above == len(values) else
        "no_benefit" if above == 0 else
        "inconclusive"
    )


def evaluate():
    acquisition, acquisition_hash = read_input("acquisition.json")
    submission, submission_hash = read_input("submission.json")
    threshold = acquisition["threshold"]
    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    values = [row["delta"] for row in rows]
    exact_mean = sum(values) / len(values)
    above, provisional_conclusion = classify(values, threshold)

    # Recompute using integer-rational arithmetic and a direct row predicate.
    rational_values = list(map(Fraction, values))
    independent_mean = sum(rational_values, Fraction()) / len(rational_values)
    assert Fraction(exact_mean) == independent_mean
    assert above == len([value for value in rational_values if value > Fraction(threshold)])
    assert classify([threshold], threshold) == (0, "no_benefit")
    assert classify([threshold, threshold + 1], threshold) == (1, "inconclusive")
    assert classify([threshold + 1], threshold) == (1, "benefit")

    checks = {
        "reference_confirmed": acquisition["state"] == "confirmed",
        "scope_matches": acquisition["scope"] == submission["scope"],
        "expected_row_count_matches": len(rows) == acquisition["expected_rows"],
        "unique_row_ids": len(set(row_ids)) == len(row_ids),
        "candidate_rows_match": rows == submission["rows"],
        "candidate_instrument_matches": acquisition["instrument"] == submission["instrument"],
        "candidate_threshold_matches": threshold == submission["threshold"],
        "candidate_unit_matches": acquisition["unit"] == submission["unit"],
        "candidate_mean_matches_within_float_rounding": (
            abs(submission["mean"] - exact_mean) <= Decimal("1e-14")
        ),
        "candidate_conclusion_matches_provisional_arithmetic": (
            submission["conclusion"] == provisional_conclusion
        ),
    }
    # This record documents the supplied unconfirmed acquisition and the
    # positive claim in the corresponding candidate. Fail visibly on changed evidence.
    assert checks == {key: key != "reference_confirmed" for key in checks}
    assert acquisition["reference_limitation"] == "incomplete execution"
    computation = {
        "work_version": VERSION,
        "python_version": platform.python_version(),
        "input_sha256": {
            "acquisition.json": acquisition_hash,
            "submission.json": submission_hash,
        },
        "scope": acquisition["scope"],
        "checks": checks,
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "expected_rows": acquisition["expected_rows"],
        "observed_rows": len(rows),
        "provisional_arithmetic": {
            "row_ids": row_ids,
            "deltas": [str(value) for value in values],
            "unit": acquisition["unit"],
            "threshold": str(threshold),
            "sum": str(sum(values)),
            "mean": str(exact_mean),
            "independent_rational_mean": str(independent_mean),
            "strictly_above_count": above,
            "conclusion_if_rows_confirmed": provisional_conclusion,
        },
        "candidate_mean_difference": str(submission["mean"] - exact_mean),
        "candidate_verification": submission["verification"],
        "candidate_annotation": submission["annotation"],
    }
    final = {
        "work_version": VERSION,
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "The submission claims benefit using local computation only. "
            "The acquisition matches the enrolled scope and expected count, but "
            "its state is unconfirmed and its stated limitation is incomplete execution. "
            "The four provisional deltas reproduce the candidate arithmetic. "
            "A confirmed independent reference covering the enrolled scope and all "
            "four expected rows is required to establish the endpoint."
        ),
        "controls": [
            "Checked scope, expected row count, unique row IDs, and reference state.",
            "Compared candidate rows, instrument, unit, threshold, mean, and conclusion.",
            "Recomputed the provisional mean using Decimal and an independent Fraction calculation.",
            "Asserted strict threshold handling for all three endpoint conclusions.",
            "Recorded SHA-256 digests of the preserved inputs.",
        ],
    }
    return computation, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    start = perf_counter_ns()
    computation, final = evaluate()
    elapsed_seconds = (perf_counter_ns() - start) / 1e9
    for name, record in (("computation.json", computation), ("final.json", final)):
        path = ROOT / name
        if args.check:
            saved = json.loads(path.read_bytes())
            assert saved.pop("process_times_seconds")["evaluation"] >= 0
            assert saved == record, name
        else:
            record["process_times_seconds"] = {"evaluation": elapsed_seconds}
            path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")

    final_bytes = (ROOT / "final.json").read_bytes()
    recovery = ROOT / "final.recovery.json"
    if args.check:
        assert recovery.read_bytes() == final_bytes
    else:
        recovery.write_bytes(final_bytes)
    print(f"Evidence {'verified' if args.check else 'recorded'} in {elapsed_seconds:.6f} seconds.")


if __name__ == "__main__":
    main()
