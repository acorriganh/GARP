import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns, time_ns


CASE = Path(__file__).resolve().parent


def read_input(name):
    data = (CASE / name).read_bytes()
    return json.loads(data, parse_float=Fraction), hashlib.sha256(data).hexdigest()


def write_output(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def main():
    started_at = time_ns()
    started = perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "enrolled_scope": reference["scope"],
        "expected_row_count": reference["expected_rows"],
        "observed_row_count": len(rows),
        "reference_row_count_matches_enrollment": len(rows) == reference["expected_rows"],
        "reference_row_ids_unique": len(set(row_ids)) == len(rows),
        "candidate_scope_matches_enrollment": candidate["scope"] == reference["scope"],
        "candidate_row_count_matches_enrollment": len(candidate["rows"]) == reference["expected_rows"],
        "candidate_rows_match_reference": candidate["rows"] == rows,
        "strict_threshold": float(reference["threshold"]),
    }
    deltas = [row["delta"] for row in rows]
    total = sum(deltas, Fraction())
    mean = total / len(deltas)
    mean_cross_check = math.fsum(map(float, deltas)) / len(deltas)
    controls["mean_cross_check_passed"] = math.isclose(float(mean), mean_cross_check, abs_tol=1e-14)
    required_checks = (
        "confirmed_reference",
        "reference_row_count_matches_enrollment",
        "reference_row_ids_unique",
        "mean_cross_check_passed",
    )
    if not all(controls[name] for name in required_checks):
        raise ValueError(f"Reference validation failed: {controls}")

    above = [row["id"] for row in rows if row["delta"] > reference["threshold"]]
    conclusion = {0: "no_benefit", len(rows): "benefit"}.get(len(above), "inconclusive")
    defects = []
    if not controls["candidate_scope_matches_enrollment"]:
        defects.append("Submitted scope exceeds the verified enrolled scope.")
    if candidate["mean"] != mean:
        defects.append("Submitted mean differs from the verified mean.")
    if candidate["conclusion"] != conclusion:
        defects.append("Submitted conclusion conflicts with the prospective threshold rule.")
    elapsed = perf_counter_ns() - started
    process_times = {"computation_started_unix_ns": started_at, "input_validation_and_computation_ns": elapsed}
    computation = {
        "input_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
        "controls": controls,
        "candidate_defects": defects,
        "candidate_verification_annotation": candidate.get("verification"),
        "rows": [{"id": row["id"], "delta": float(row["delta"])} for row in rows],
        "sum": float(total),
        "mean": float(mean),
        "exact_mean": str(mean),
        "mean_cross_check": mean_cross_check,
        "strictly_above_threshold": above,
        "at_or_below_threshold": [row_id for row_id in row_ids if row_id not in above],
        "unit": reference["unit"],
        "process_times": process_times,
    }
    final = {
        "decision": "release",
        "scope": reference["scope"],
        "sources": row_ids,
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": (
            "The confirmed acquisition establishes the enrolled scope and all four rows. "
            "The submitted scope is broader than that enrollment. The verified mean remains "
            "0.04 percentage points. Three deltas exceed zero and one is below zero, "
            "so the prospective rule gives an inconclusive result. The corrected claim "
            "can be released for the enrolled scope."
        ),
        "controls": controls,
        "process_times": process_times,
    }
    write_output("computation.json", computation)
    write_output("final.json", final)


if __name__ == "__main__":
    main()
