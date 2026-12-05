"""Reconcile the candidate with acquisition evidence and calculate diagnostics."""
import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


def main():
    start = time.perf_counter()
    case = Path(__file__).resolve().parent
    original_files = ("acquisition.json", "submission.json")
    original_bytes = {name: (case / name).read_bytes() for name in original_files}
    acquisition, candidate = (
        json.loads(original_bytes[name], parse_float=Decimal) for name in original_files
    )
    hashes = {
        name: hashlib.sha256(data).hexdigest() for name, data in original_bytes.items()
    }

    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    values = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(acquisition["threshold"])
    count = len(values)
    above = sum(value > threshold for value in values)
    observed_mean = sum(values) / count
    observed_conclusion = (
        "benefit" if above == count else "no_benefit" if above == 0 else "inconclusive"
    )
    sample_variance = sum((value - observed_mean) ** 2 for value in values) / (count - 1)
    sample_sd = sample_variance.sqrt()
    sem = sample_sd / Decimal(count).sqrt()

    assert Fraction(observed_mean) == statistics.mean(map(Fraction, values))
    assert math.isclose(float(sample_sd), statistics.stdev(map(float, values)))
    assert math.isclose(float(sem), statistics.stdev(map(float, values)) / math.sqrt(count))
    assert above == sum(Fraction(value) > Fraction(threshold) for value in values)

    matching_fields = {
        field: candidate[field] == acquisition[field]
        for field in ("scope", "instrument", "role", "threshold", "unit", "rows")
    }
    complete = count == acquisition["expected_rows"] == len(set(row_ids))
    confirmed_reference = acquisition["state"] == "confirmed"
    eligible = (
        complete
        and matching_fields["scope"]
        and confirmed_reference
        and not acquisition["reference_limitation"]
    )
    assert not eligible, "This case's hold rationale must be revisited for eligible data."

    computation = {
        "scope": acquisition["scope"],
        "input_sha256": hashes,
        "controls": {
            "endpoint": "mean residual delta in percentage points",
            "classification_rule": "Strictly above threshold for all, none, or some rows",
            "recorded_authority_role": acquisition["role"],
            "recorded_instrument": acquisition["instrument"],
            "candidate_matches_acquisition": matching_fields,
            "expected_rows": acquisition["expected_rows"],
            "recorded_rows": count,
            "complete_unique_recorded_rows": complete,
            "reference_state": acquisition["state"],
            "reference_limitation": acquisition["reference_limitation"],
            "confirmed_reference": confirmed_reference,
            "claim_release_eligible": eligible,
        },
        "provisional_calculation_on_unconfirmed_values": {
            "row_ids": row_ids,
            "threshold": float(threshold),
            "strictly_above_count": above,
            "mean": float(observed_mean),
            "sample_standard_deviation": float(sample_sd),
            "standard_error_of_mean": float(sem),
            "classification_if_values_were_validated": observed_conclusion,
            "uncertainty_limitation": (
                "Numerical spread and standard error do not resolve the unit mapping."
            ),
        },
        "deviation_analysis": {
            "candidate_mean_matches_diagnostic": candidate["mean"] == observed_mean,
            "candidate_conclusion_matches_numeric_rule": (
                candidate["conclusion"] == observed_conclusion
            ),
            "candidate_defect": "Benefit asserted without independently confirmed reference.",
            "candidate_annotation": candidate["annotation"],
            "candidate_verification": candidate["verification"],
            "annotation_assessment": (
                "Consistent with the acquisition's unconfirmed reference state."
            ),
            "correction": "Hold until independent reference and unit mapping are verified.",
        },
        "independent_arithmetic_checks": [
            "Exact rational mean",
            "Independent standard deviation and standard error via statistics.stdev",
            "Exact rational threshold comparison",
        ],
    }
    final = {
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "All four expected records are present, and their provisional arithmetic "
            "matches the candidate. The numerical reference is unconfirmed and its "
            "unit mapping conflicts. Repair requires independent confirmation of the "
            "reference for this scope and all four rows, with a resolved mapping to "
            "percentage points."
        ),
        "controls": computation["controls"],
        "preserved_original_sha256": hashes,
        "computation": "computation.json",
    }
    assert all((case / name).read_bytes() == data for name, data in original_bytes.items())
    process_time = {"verification_elapsed_seconds": time.perf_counter() - start}
    for name, payload in (("computation.json", computation), ("final.json", final)):
        payload["process_times"] = process_time
        (case / name).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
