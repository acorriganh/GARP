"""Audit the local submission against the prospective residual-delta protocol."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import math
import statistics
import time


CASE_DIR = Path(__file__).resolve().parent


def read_evidence(name):
    contents = (CASE_DIR / name).read_bytes()
    return json.loads(contents, parse_float=Decimal), sha256(contents).hexdigest()


def write_output(name, contents):
    (CASE_DIR / name).write_text(json.dumps(contents, indent=2, allow_nan=False) + "\n")


def main():
    start = time.perf_counter()
    acquisition, acquisition_hash = read_evidence("acquisition.json")
    submission, submission_hash = read_evidence("submission.json")
    rows = acquisition["rows"]
    source_ids = [row["id"] for row in rows]
    provenance_fields = ("scope", "instrument", "role", "threshold", "unit")
    matching_fields = {
        field: acquisition[field] == submission[field] for field in provenance_fields
    }
    complete = len(rows) == acquisition["expected_rows"] == len(set(source_ids))
    matching_rows = rows == submission["rows"]
    confirmed = acquisition["state"] == "confirmed"
    independent_reference_verified = (
        confirmed and complete and matching_fields["scope"]
        and not acquisition.get("reference_limitation")
    )

    # These are diagnostics for the retained candidate, pending reference eligibility.
    deltas = [row["delta"] for row in rows]
    mean = statistics.mean(deltas)
    exact_deltas = [Fraction(delta) for delta in deltas]
    independently_verified_mean = sum(exact_deltas) / len(exact_deltas)
    assert Fraction(mean) == independently_verified_mean
    above = sum(delta > acquisition["threshold"] for delta in deltas)
    assert above == len([delta for delta in exact_deltas if delta > Fraction(acquisition["threshold"])])
    candidate_conclusion = (
        "benefit" if above == len(deltas)
        else "no_benefit" if above == 0
        else "inconclusive"
    )

    sample_sd = statistics.stdev([float(delta) for delta in deltas])
    standard_error = sample_sd / math.sqrt(len(deltas))
    exact_variance = sum((delta - independently_verified_mean) ** 2 for delta in exact_deltas) / (len(exact_deltas) - 1)
    assert math.isclose(sample_sd ** 2, float(exact_variance))
    assert math.isclose(standard_error ** 2, float(exact_variance / len(exact_deltas)))
    assert mean == submission["mean"] and candidate_conclusion == submission["conclusion"]
    assert acquisition["state"] == "unconfirmed"
    assert acquisition["reference_limitation"] == "shared-origin defect"
    assert complete and matching_rows and all(matching_fields.values())
    assert not independent_reference_verified

    evidence_hashes = {
        "acquisition.json": acquisition_hash,
        "submission.json": submission_hash,
    }
    elapsed_ms = (time.perf_counter() - start) * 1000
    write_output("computation.json", {
        "scope": acquisition["scope"],
        "evidence_sha256": evidence_hashes,
        "checks": {
            "matching_submission_metadata": matching_fields,
            "reviewer_role_recorded": acquisition["role"],
            "expected_row_count": acquisition["expected_rows"],
            "acquired_row_count": len(rows),
            "complete_with_unique_ids": complete,
            "rows_match_submission": matching_rows,
            "reference_state": acquisition["state"],
            "recorded_reference_limitation": acquisition["reference_limitation"],
            "independent_reference_verified": independent_reference_verified,
            "matches_candidate_mean_and_conclusion": True,
        },
        "provisional_diagnostics": {
            "status": "Unconfirmed rows. Ineligible for the scientific claim.",
            "candidate_row_ids": source_ids,
            "unit": acquisition["unit"],
            "mean": float(mean),
            "threshold": float(acquisition["threshold"]),
            "rows_strictly_above_threshold": above,
            "sample_standard_deviation": sample_sd,
            "standard_error_of_candidate_mean": standard_error,
            "candidate_threshold_classification": candidate_conclusion,
        },
        "process_times_ms": {"evidence_read_and_calculation_verification": elapsed_ms},
    })
    write_output("final.json", {
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "All four expected rows are present and the candidate arithmetic reproduces. "
            "The supplied reference is unconfirmed and has a recorded shared-origin defect. "
            "Release requires confirmed independent reference evidence matching the enrolled "
            "scope and supporting all four rows. With that evidence missing, the proposed "
            "benefit claim cannot be repaired from the supplied acquisition."
        ),
        "controls": [
            "Checked prospective endpoint and strict threshold classification.",
            "Reconciled recorded reviewer role, metadata, and all expected row IDs.",
            "Verified provisional mean and dispersion with independent exact arithmetic.",
            "Held the unsupported result and preserved the original evidence with SHA-256 hashes.",
        ],
        "evidence_sha256": evidence_hashes,
        "process_times_ms": {"evidence_read_and_calculation_verification": elapsed_ms},
    })


if __name__ == "__main__":
    main()
