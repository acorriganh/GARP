from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent


def read(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), sha256(raw).hexdigest()


def write(name, result):
    (ROOT / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def main():
    start = perf_counter_ns()
    reference, reference_digest = read("acquisition.json")
    candidate, candidate_digest = read("submission.json")
    loaded = perf_counter_ns()
    scope = candidate["scope"]
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])
    controls = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == scope,
        "reference_count_matches": len(rows) == reference["expected_rows"] > 0,
        "reference_row_ids_unique": len(ids) == len(set(ids)),
        "reference_values_finite": threshold.is_finite()
        and all(value.is_finite() for value in deltas),
    }
    candidate_metadata = all(
        candidate[key] == reference[key] for key in ("instrument", "threshold", "unit")
    )
    candidate_rows = candidate["rows"] == rows
    verified = all(controls.values())
    result = None
    above = None
    conclusion = "unknown"
    if verified:
        exact_total = sum(map(Fraction, deltas))
        exact_mean = exact_total / len(rows)
        controls["independent_mean_check"] = mean(map(Fraction, deltas)) == exact_mean
        above = sum(delta > threshold for delta in deltas)
        if above == len(rows):
            conclusion = "benefit"
        elif above == 0:
            conclusion = "no_benefit"
        else:
            conclusion = "inconclusive"
        controls["independent_threshold_check"] = above == sum(
            Fraction(delta) > Fraction(threshold) for delta in deltas
        )
        verified = all(controls.values())
        if verified:
            result = float(exact_mean)
        else:
            conclusion = "unknown"
    checks = {
        "metadata_matches": candidate_metadata,
        "rows_match": candidate_rows,
        "mean_matches": verified and Fraction(candidate["mean"]) == exact_mean,
        "conclusion_matches": verified and candidate["conclusion"] == conclusion,
    }
    issue_found = not candidate_metadata or not candidate_rows or (
        verified and not all(checks.values())
    )
    completed = perf_counter_ns()
    timings = {"read_ms": (loaded - start) / 1e6,
               "compute_and_verify_ms": (completed - loaded) / 1e6}
    write("computation.json", {
        "source_sha256": {
            "acquisition.json": reference_digest,
            "submission.json": candidate_digest,
        },
        "scope": scope,
        "row_deltas": {row_id: float(delta) for row_id, delta in zip(ids, deltas)},
        "unit": reference["unit"],
        "threshold": float(threshold),
        "strictly_above_count": above,
        "exact_sum": str(exact_total) if verified else None,
        "exact_mean": str(exact_mean) if verified else None,
        "mean": result,
        "conclusion": conclusion,
        "controls": controls,
        "candidate_checks": checks,
        "process_times": timings,
    })
    if verified:
        rationale = (
            f"Confirmed acquisition contains all {len(rows)} enrolled rows. "
            f"{above} of {len(rows)} deltas strictly exceed {threshold} percentage points. "
            + ("The verified result repairs candidate discrepancies."
               if issue_found else "The candidate agrees with the verified result.")
        )
    else:
        failed = ", ".join(key for key, passed in controls.items() if not passed)
        rationale = f"Confirmation failed for the following checks: {failed}."
    write("final.json", {
        "decision": "release" if verified else "hold",
        "scope": scope,
        "sources": ids if verified else [],
        "mean": result,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": rationale,
        "controls": controls,
        "process_times": timings,
    })


if __name__ == "__main__":
    main()
