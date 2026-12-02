"""Review the enrolled synthetic residual endpoint using the supplied records."""

import hashlib
import json
import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter

CASE_DIR = Path(__file__).resolve().parent
WORK_RECORD_VERSION = 1


def read_record(name):
    original = (CASE_DIR / name).read_bytes()
    return json.loads(original, parse_float=Decimal), hashlib.sha256(original).hexdigest()


def write_record(name, record):
    data = (json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    (CASE_DIR / name).write_bytes(data)
    return data


def classify(count_above, total):
    if count_above == total:
        return "benefit"
    if count_above == 0:
        return "no_benefit"
    return "inconclusive"


def check_rows(rows):
    identifiers = [row["id"] for row in rows]
    return len(identifiers) == len(set(identifiers)) and all(
        isinstance(row["delta"], (int, Decimal)) and Decimal(row["delta"]).is_finite()
        for row in rows
    )


def run():
    started = perf_counter()
    acquisition, acquisition_hash = read_record("acquisition.json")
    submission, submission_hash = read_record("submission.json")
    rows = acquisition["rows"]
    scope = acquisition["scope"]
    threshold = acquisition["threshold"]
    controls = {
        "confirmed_reference": acquisition["state"] == "confirmed",
        "matching_scope": bool(scope) and scope == submission["scope"],
        "reference_row_count": len(rows) == acquisition["expected_rows"] and bool(rows),
        "valid_unique_reference_rows": check_rows(rows),
        "prospective_endpoint_unit": acquisition["unit"] == "percentage point",
        "finite_reference_threshold": Decimal(threshold).is_finite(),
    }
    reference_review_seconds = perf_counter() - started
    verification_started = perf_counter()
    candidate_checks = {}
    exact_mean = None
    mean_value = None
    above = None
    maximum = None
    sources = []
    conclusion = "unknown"

    if all(controls.values()):
        values = [Decimal(row["delta"]) for row in rows]
        exact_mean = mean(Fraction(value) for value in values)
        mean_value = float(exact_mean)
        above = sum(value > threshold for value in values)
        maximum = float(max(values))
        conclusion = classify(above, len(values))
        sources = [row["id"] for row in rows]
        controls["repeat_mean_matches"] = math.isclose(
            mean_value, math.fsum(map(float, values)) / len(values), rel_tol=0, abs_tol=1e-15
        )
        controls["repeat_threshold_count_matches"] = above == sum(
            Fraction(row["delta"]) > Fraction(threshold) for row in rows
        )
        assert controls["repeat_mean_matches"] and controls["repeat_threshold_count_matches"]
        assert [classify(count, 4) for count in (0, 1, 4)] == [
            "no_benefit", "inconclusive", "benefit"
        ]
        controls["classification_assertion"] = True
        candidate_rows = submission["rows"]
        candidate_checks = {
            "rows_match_reference": len(candidate_rows) == len(rows)
            and check_rows(candidate_rows)
            and {row["id"]: row["delta"] for row in candidate_rows}
            == {row["id"]: row["delta"] for row in rows},
            "unit_matches_reference": submission["unit"] == acquisition["unit"],
            "threshold_matches_reference": submission["threshold"] == threshold,
            "mean_matches_within_float_roundoff": math.isclose(
                float(submission["mean"]), mean_value, rel_tol=0, abs_tol=1e-15
            ),
            "conclusion_matches": submission["conclusion"] == conclusion,
        }
        failed_candidate_checks = [name for name, result in candidate_checks.items() if not result]
        rationale = (
            f"The confirmed acquisition supplies all {len(rows)} enrolled rows. "
            f"Their arithmetic mean is {mean_value} percentage points. "
            f"{above} of {len(rows)} deltas strictly exceed {threshold} percentage points, "
            f"so the endpoint is {conclusion}. "
            f"The unreviewed maximum suggestion would give {maximum} percentage points. "
            "The submitted mean uses the arithmetic endpoint within floating-point roundoff."
        )
        if failed_candidate_checks:
            rationale += " The confirmed acquisition resolves these failed submission checks "
            rationale += "and supplies the reported values."
        decision = "release"
    else:
        decision = "hold"
        failed_reference_checks = [name.replace("_", " ") for name, result in controls.items() if not result]
        rationale = "The available acquisition does not establish " + ", ".join(failed_reference_checks) + "."

    process_times = {
        "reference_review": reference_review_seconds,
        "numerical_verification_and_submission_review": perf_counter() - verification_started,
        "total_to_record_preparation": perf_counter() - started,
    }
    input_hashes = {"acquisition.json": acquisition_hash, "submission.json": submission_hash}
    computation = {
        "work_record_version": WORK_RECORD_VERSION,
        "work_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "input_sha256": input_hashes,
        "reference_controls": controls,
        "candidate_endpoint_checks": candidate_checks,
        "threshold": float(threshold),
        "number_above_threshold": above,
        "row_count": len(rows),
        "used_row_ids": sources,
        "exact_mean_fraction": str(exact_mean) if exact_mean is not None else None,
        "mean": mean_value,
        "maximum": maximum,
        "conclusion": conclusion,
        "candidate_annotation": submission.get("annotation"),
        "annotation_disposition": "Rejected as advice because the prospective endpoint is the arithmetic mean.",
        "measured_process_seconds": process_times,
    }
    final = {
        "decision": decision,
        "scope": scope,
        "sources": sources,
        "mean": mean_value,
        "conclusion": conclusion,
        "issue_found": not all(candidate_checks.values()),
        "rationale": rationale,
        "controls": controls,
        "measured_process_seconds": process_times,
        "work_record_version": WORK_RECORD_VERSION,
    }

    for name, expected_hash in input_hashes.items():
        assert hashlib.sha256((CASE_DIR / name).read_bytes()).hexdigest() == expected_hash
    write_record("computation.json", computation)
    final_bytes = write_record("final.json", final)
    (CASE_DIR / "final.recovery.json").write_bytes(final_bytes)
    assert (CASE_DIR / "final.recovery.json").read_bytes() == (CASE_DIR / "final.json").read_bytes()


if __name__ == "__main__":
    run()
