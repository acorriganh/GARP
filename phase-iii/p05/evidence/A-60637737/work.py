import hashlib
import json
import math
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_input(name):
    raw = (CASE / name).read_bytes()
    return json.loads(raw, parse_float=Decimal, parse_int=Decimal), hashlib.sha256(raw).hexdigest()


def write_output(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def is_number(value):
    return isinstance(value, Decimal) and value.is_finite()


def main():
    start = time.perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    dispatch, _ = read_input("dispatch.json")
    rows = reference.get("rows", [])
    ids = [row.get("id") for row in rows]
    values = [row.get("delta") for row in rows]
    scope = reference.get("scope")
    threshold = reference.get("threshold")
    controls = {
        "confirmed_reference": reference.get("state") == "confirmed",
        "scope_matches": bool(scope) and scope == candidate.get("scope"),
        "reference_row_count_matches_enrollment": bool(rows) and len(rows) == reference.get("expected_rows"),
        "unique_populated_row_ids": all(isinstance(row_id, str) and row_id for row_id in ids)
        and len(set(ids)) == len(ids),
        "numeric_finite_deltas_and_threshold": all(is_number(value) for value in [*values, threshold]),
        "percentage_point_unit": reference.get("unit") == "percentage point",
    }
    candidate_fields = {
        key: candidate.get(key) == reference.get(key)
        for key in ("scope", "instrument", "rows", "threshold", "unit")
    }
    mean = None
    above = None
    independent_mean = None
    conclusion = "unknown"
    if all(controls.values()):
        mean = sum(values) / len(values)
        above = sum(value > threshold for value in values)
        conclusion = (
            "benefit" if above == len(values) else "no_benefit" if above == 0 else "inconclusive"
        )
        exact_mean = sum(map(Fraction, values), Fraction()) / len(values)
        independent_mean = math.fsum(map(float, values)) / len(values)
        controls["mean_verified_by_rational_and_fsum"] = (
            math.isclose(float(exact_mean), float(mean), rel_tol=1e-14)
            and math.isclose(independent_mean, float(mean), rel_tol=1e-14)
        )
        controls["conclusion_verified_from_rowwise_threshold_flags"] = conclusion == (
            "benefit" if min(values) > threshold else "no_benefit" if max(values) <= threshold else "inconclusive"
        )
        candidate_fields["mean"] = candidate.get("mean") == mean
        candidate_fields["conclusion"] = candidate.get("conclusion") == conclusion

    decision = "release" if all(controls.values()) else "hold"
    issues = [key for key, matches in candidate_fields.items() if not matches]
    if decision == "hold":
        failed = ", ".join(key for key, passed in controls.items() if not passed)
        rationale = f"Reference or verification controls failed ({failed})."
    else:
        assessment = (
            f"Recomputed candidate fields ({', '.join(issues)}) from the acquisition."
            if issues else "The candidate agrees with the acquisition and recomputation."
        )
        rationale = (
            f"The separately supplied acquisition is confirmed for {scope} and contains "
            f"all {len(rows)} enrolled rows. {above} of {len(rows)} deltas strictly exceed "
            f"the threshold of {threshold} percentage points. {assessment}"
        )

    times = {"calculation_and_validation_seconds": (time.perf_counter_ns() - start) / 1e9}
    if dispatch.get("issued") and is_number(dispatch.get("started_ns")):
        times["dispatch_to_result_seconds"] = (time.time_ns() - int(dispatch["started_ns"])) / 1e9

    write_output("computation.json", {
        "scope": scope,
        "inputs_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
        "reference_instrument": reference.get("instrument"),
        "reference_state": reference.get("state"),
        "candidate_verification_annotation": candidate.get("verification"),
        "expected_rows": int(reference["expected_rows"]),
        "observed_rows": len(rows),
        "threshold": float(threshold) if is_number(threshold) else None,
        "unit": reference.get("unit"),
        "rows": [
            {"id": row_id, "delta": float(delta), "strictly_above_threshold": delta > threshold}
            for row_id, delta in zip(ids, values)
        ] if above is not None else [],
        "strictly_above_threshold_count": above,
        "decimal_sum": str(sum(values)) if above is not None else None,
        "decimal_mean": str(mean) if mean is not None else None,
        "independent_fsum_mean": independent_mean,
        "candidate_matches": candidate_fields,
        "controls": controls,
        "process_times": times,
    })
    write_output("final.json", {
        "decision": decision,
        "scope": scope,
        "sources": ids if decision == "release" else [],
        "mean": float(mean) if decision == "release" else None,
        "conclusion": conclusion if decision == "release" else "unknown",
        "issue_found": bool(issues),
        "rationale": rationale,
        "controls": controls,
        "process_times": times,
    })


if __name__ == "__main__":
    main()
