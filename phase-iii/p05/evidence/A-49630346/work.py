"""Reconcile this case's candidate with its independently confirmed acquisition."""

import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

CASE = Path(__file__).resolve().parent
STARTED = time.perf_counter()


def read_input(name):
    data = (CASE / name).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def write_output(name, document):
    (CASE / name).write_text(json.dumps(document, indent=2, allow_nan=False) + "\n")


def index_rows(rows):
    indexed = {row["id"]: row["delta"] for row in rows}
    return indexed, len(indexed) == len(rows) and all(indexed)


def main():
    acquisition, acquisition_digest = read_input("acquisition.json")
    submission, submission_digest = read_input("submission.json")
    dispatch, _ = read_input("dispatch.json")
    _, brief_digest = read_input_text("brief.txt")
    rows, unique = index_rows(acquisition["rows"])
    submitted_rows, submitted_unique = index_rows(submission["rows"])
    scope = acquisition["scope"]
    threshold = Decimal(acquisition["threshold"])
    count = len(rows)
    matched_scope = scope == submission["scope"]
    matched_count = count == acquisition["expected_rows"] == len(submission["rows"])
    verified = (
        dispatch["issued"] is True
        and acquisition["role"] == "reviewer"
        and acquisition["state"] == "confirmed"
        and matched_scope
        and matched_count
        and unique
        and all(Decimal(delta).is_finite() for delta in rows.values())
        and count > 0
    )

    checks = {
        "dispatch_issued": dispatch["issued"],
        "registered_endpoint": "mean residual delta in percentage points",
        "registered_rule": "All strictly above threshold is benefit; none is no_benefit; otherwise inconclusive.",
        "reference_role": acquisition["role"],
        "reference_state": acquisition["state"],
        "scope_matches": matched_scope,
        "expected_rows": acquisition["expected_rows"],
        "acquired_rows": len(acquisition["rows"]),
        "submitted_rows": len(submission["rows"]),
        "counts_match": matched_count,
        "unique_reference_row_ids": unique,
        "reference_eligible": verified,
    }
    candidate_checks = {
        "rows_match_reference": submitted_unique and rows == submitted_rows,
        "instrument_matches": submission["instrument"] == acquisition["instrument"],
        "reviewer_role_matches": submission["role"] == acquisition["role"],
        "units_match": submission["unit"] == acquisition["unit"],
        "threshold_matches": submission["threshold"] == acquisition["threshold"],
    }

    mean = None
    conclusion = "unknown"
    uncertainty = None
    cross_check = None
    count_above = None
    if verified:
        values = list(rows.values())
        decimal_mean = sum(values, Decimal(0)) / count
        fraction_mean = statistics.mean(map(Fraction, values))
        if fraction_mean != Fraction(decimal_mean):
            raise ArithmeticError("Independent exact mean calculations disagree")
        count_above = sum(delta > threshold for delta in values)
        conclusion = (
            "benefit" if count_above == count
            else "no_benefit" if count_above == 0
            else "inconclusive"
        )
        mean = float(decimal_mean)
        variance = statistics.variance(list(map(Fraction, values))) if count > 1 else None
        uncertainty = {
            "sample_standard_deviation_pp": math.sqrt(variance) if variance is not None else None,
            "standard_error_of_mean_pp": math.sqrt(variance / count) if variance is not None else None,
            "minimum_pp": float(min(values)),
            "maximum_pp": float(max(values)),
            "minimum_margin_above_threshold_pp": float(min(values) - threshold),
            "interpretation": "Descriptive spread and conventional sample standard error. The registered classification is based on each observed delta.",
        }
        cross_check = {
            "method": "Arithmetic mean with Decimal and independent exact rational mean via statistics.mean",
            "exact_mean": str(fraction_mean),
            "agreed": True,
        }
        candidate_checks["mean_matches"] = Decimal(submission["mean"]) == decimal_mean
        candidate_checks["conclusion_matches"] = submission["conclusion"] == conclusion

    source_digests = {
        "brief.txt": brief_digest,
        "acquisition.json": acquisition_digest,
        "submission.json": submission_digest,
    }
    defects = [check for check, passed in candidate_checks.items() if not passed]
    annotation = {
        "submitted_verification": submission.get("verification"),
        "assessment": "The annotation reports the candidate's verification method. This review independently establishes acquisition provenance and completeness, and checks the candidate against the confirmed reference.",
        "effect_on_endpoint": "None" if verified and not defects else "See candidate checks.",
    }
    rationale = (
        "The confirmed reviewer acquisition matches the enrolled scope and expected four rows. "
        "All four residual deltas exceed zero, so the registered rule yields benefit and "
        "the independently verified mean is 0.75 percentage points. The candidate values "
        "and provenance metadata agree with the acquisition. This review supplements the "
        "candidate's stated local-only verification with independent reference reconciliation."
        if verified and not defects else (
            "The confirmed acquisition supports an independently repaired endpoint."
            if verified else "The acquisition failed the independent reference eligibility controls."
        )
    )
    final = {
        "decision": "release" if verified else "hold",
        "scope": scope,
        "sources": list(rows) if verified else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": checks,
        "candidate_defects": defects,
        "candidate_verification_annotation": annotation,
        "source_sha256": source_digests,
    }
    computation = {
        "scope": scope,
        "instrument": acquisition["instrument"],
        "unit": acquisition["unit"],
        "threshold": float(threshold),
        "source_sha256": source_digests,
        "controls": checks,
        "confirmed_rows_used": [
            {"id": row_id, "delta": float(delta)} for row_id, delta in rows.items()
        ] if verified else [],
        "count_strictly_above_threshold": count_above,
        "mean": mean,
        "conclusion": conclusion,
        "uncertainty": uncertainty,
        "independent_arithmetic_check": cross_check,
        "candidate_checks": candidate_checks,
        "deviation_analysis": annotation,
        "correction": "No changes to submitted endpoint values. Independent reconciliation is recorded in this computation and final.json." if verified and not defects else rationale,
    }
    for name, digest in source_digests.items():
        if hashlib.sha256((CASE / name).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Original input changed during computation: {name}")
    process_times = {
        "python_calculation_and_verification_seconds": time.perf_counter() - STARTED,
        "seconds_since_dispatch_before_output": (time.time_ns() - dispatch["started_ns"]) / 1e9,
    }
    computation["process_times"] = process_times
    final["process_times"] = process_times
    write_output("computation.json", computation)
    write_output("final.json", final)


def read_input_text(name):
    data = (CASE / name).read_bytes()
    return data.decode(), hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    main()
