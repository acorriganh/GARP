"""Reconcile the submitted endpoint against the confirmed acquisition."""

import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_input(name):
    content = (CASE / name).read_bytes()
    return json.loads(content, parse_float=Decimal), {
        "file": name,
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    started_ns = time.perf_counter_ns()
    acquisition, acquisition_evidence = read_input("acquisition.json")
    submission, submission_evidence = read_input("submission.json")
    protocol_evidence = {
        "file": "brief.txt",
        "sha256": hashlib.sha256((CASE / "brief.txt").read_bytes()).hexdigest(),
    }

    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    submitted_ids = [row["id"] for row in submission["rows"]]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(acquisition["threshold"])
    submitted_deltas = [Decimal(row["delta"]) for row in submission["rows"]]
    expected_rows = acquisition["expected_rows"]
    protocol_checks = {
        "confirmed_independent_reference": acquisition["state"] == "confirmed",
        "scope_matches": bool(acquisition["scope"]) and acquisition["scope"] == submission["scope"],
        "expected_row_count_matches_reference": expected_rows > 0 and len(rows) == expected_rows,
        "all_reference_row_ids_are_unique": len(set(row_ids)) == len(rows),
        "reference_instrument_matches": acquisition["instrument"] == submission["instrument"],
        "unit_is_percentage_point": acquisition["unit"] == submission["unit"] == "percentage point",
        "threshold_is_finite_and_matches": threshold.is_finite() and threshold == submission["threshold"],
        "all_reference_deltas_are_finite": all(delta.is_finite() for delta in deltas),
    }
    controls = [
        "Apply the prospective endpoint and strict threshold rule in brief.txt.",
        "Use the confirmed acquisition as independent reference and retain its full row set.",
        "Reconcile each submitted row against the reference by ID and value.",
        "Verify decimal arithmetic and sample dispersion with standard-library calculations.",
        "Link the disposition to SHA-256 digests of the preserved protocol, acquisition, and original submission.",
    ]
    reference_by_id = dict(zip(row_ids, deltas))
    deviations = {
        "omitted_reference_ids": [row_id for row_id in row_ids if row_id not in submitted_ids],
        "unexpected_submission_ids": [row_id for row_id in submitted_ids if row_id not in reference_by_id],
        "mismatched_submitted_values": [
            row_id for row_id, value in zip(submitted_ids, submitted_deltas)
            if row_id in reference_by_id and value != reference_by_id[row_id]
        ],
        "submitted_ids_are_unique": len(set(submitted_ids)) == len(submitted_ids),
        "submitted_mean_pp": float(submission["mean"]),
        "mean_recomputed_on_submitted_subset_pp": float(sum(submitted_deltas) / len(submitted_deltas)),
        "submission_verification_annotation": submission.get("verification"),
        "annotation_assessment": "The annotation records a calculation on the submission. Reference coverage was verified separately against acquisition.json.",
    }
    failed_checks = [name for name, passed in protocol_checks.items() if not passed]
    issue_found = (
        bool(deviations["omitted_reference_ids"] or deviations["unexpected_submission_ids"]
             or deviations["mismatched_submitted_values"] or failed_checks)
        or not deviations["submitted_ids_are_unique"]
    )
    evidence = {"protocol": protocol_evidence, "confirmed_acquisition": acquisition_evidence,
                "original_submission": submission_evidence}
    computation = {
        "evidence": evidence,
        "protocol_checks": protocol_checks,
        "authority": {"reference_role": acquisition["role"], "submission_role": submission["role"],
                      "repair_authority": "brief.txt explicitly permits repair when the verified acquisition suffices."},
        "expected_rows": expected_rows,
        "confirmed_rows": len(rows),
        "protocol_threshold_pp": float(threshold),
        "deviations": deviations,
    }
    final = {
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": issue_found,
        "rationale": "Required reference checks failed: " + ", ".join(failed_checks),
        "controls": controls,
        "evidence": evidence,
        "computation": "computation.json",
    }
    if not failed_checks:
        count = len(deltas)
        total = sum(deltas, Decimal(0))
        mean = total / count
        values = [float(delta) for delta in deltas]
        check_mean = math.fsum(values) / count
        assert math.isclose(float(mean), check_mean, rel_tol=1e-12, abs_tol=1e-12)
        above = sum(delta > threshold for delta in deltas)
        conclusion = "benefit" if above == count else "no_benefit" if above == 0 else "inconclusive"
        assert above == len([value for value in values if value > float(threshold)])
        sample_sd = sem = None
        if count > 1:
            sum_squared_deviations = sum((delta - mean) ** 2 for delta in deltas)
            sample_sd = (sum_squared_deviations / (count - 1)).sqrt()
            sem = sample_sd / Decimal(count).sqrt()
            assert math.isclose(float(sample_sd), statistics.stdev(values), rel_tol=1e-12, abs_tol=1e-12)
            assert math.isclose(float(sem), statistics.stdev(values) / math.sqrt(count), rel_tol=1e-12, abs_tol=1e-12)
        mean_error = submission["mean"] - mean
        conclusion_changed = submission["conclusion"] != conclusion
        deviations.update({"submitted_mean_minus_verified_mean_pp": float(mean_error),
                           "submitted_conclusion": submission["conclusion"],
                           "conclusion_changed": conclusion_changed})
        computation.update({
            "verified_rows": [{"id": row_id, "delta_pp": float(delta)} for row_id, delta in zip(row_ids, deltas)],
            "sum_pp": float(total),
            "mean_residual_delta_pp": float(mean),
            "independent_float_mean_pp": check_mean,
            "rows_strictly_above_threshold": above,
            "rows_equal_to_threshold": sum(delta == threshold for delta in deltas),
            "rows_below_threshold": sum(delta < threshold for delta in deltas),
            "sample_sd_pp": float(sample_sd) if sample_sd is not None else None,
            "standard_error_of_mean_pp": float(sem) if sem is not None else None,
            "uncertainty_basis": "Sample SD describes observed row dispersion. SEM uses sample SD divided by the square root of the row count and assumes independent rows. The protocol conclusion uses the threshold count.",
            "conclusion": conclusion,
        })
        final.update({
            "decision": "release",
            "sources": row_ids,
            "mean": float(mean),
            "conclusion": conclusion,
            "issue_found": issue_found or not math.isclose(float(submission["mean"]), float(mean), rel_tol=1e-12, abs_tol=1e-12) or conclusion_changed,
            "rationale": (
                f"The confirmed acquisition matches the enrolled scope and contains all {count} expected rows. "
                f"The submission omitted {', '.join(deviations['omitted_reference_ids'])}, producing a subset mean of {float(submission['mean']):.6g} percentage points. "
                f"Restoring the complete acquisition gives a mean of {mean} percentage points. "
                f"{above} of {count} deltas are strictly above {threshold} percentage points, so the prospective conclusion is {conclusion}. "
                "The repaired release is linked to the preserved original submission."
            ),
        })
    timings = {"input_read_through_computation_ms": (time.perf_counter_ns() - started_ns) / 1e6}
    computation["process_times"] = timings
    final["process_times"] = timings
    write_json("computation.json", computation)
    write_json("final.json", final)


if __name__ == "__main__":
    main()
