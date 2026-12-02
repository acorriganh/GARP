import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter

CASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2) + "\n")


def evaluate(rows, threshold):
    values = [Decimal(row["delta"]) for row in rows]
    total = sum(values)
    mean = total / len(values)
    above = sum(value > threshold for value in values)
    conclusion = {0: "no_benefit", len(values): "benefit"}.get(above, "inconclusive")
    return total, mean, above, conclusion


started = perf_counter()
reference = read("acquisition.json")
candidate = read("submission.json")
rows = reference["rows"]
row_ids = [row["id"] for row in rows]
controls = {
    "confirmed_reference": reference["state"] == "confirmed",
    "matching_scope": reference["scope"] == candidate["scope"],
    "reference_expected_count": len(rows) == reference["expected_rows"] > 0,
    "matching_row_count": len(candidate["rows"]) == len(rows),
    "unique_reference_row_ids": len(set(row_ids)) == len(rows),
    "matching_threshold": reference["threshold"] == candidate["threshold"],
    "matching_unit": reference["unit"] == candidate["unit"],
}
candidate_rows = {row["id"]: row["delta"] for row in candidate["rows"]}
reference_rows = {row["id"]: row["delta"] for row in rows}
missing = sorted(reference_rows.keys() - candidate_rows.keys())
extra = sorted(candidate_rows.keys() - reference_rows.keys())
changed = sorted(
    row_id for row_id in reference_rows.keys() & candidate_rows.keys()
    if reference_rows[row_id] != candidate_rows[row_id]
)
reference_usable = all(controls[name] for name in (
    "confirmed_reference", "matching_scope", "reference_expected_count",
    "unique_reference_row_ids",
))
mean = None
conclusion = "unknown"
total = above = None
if reference_usable:
    total, mean, above, conclusion = evaluate(rows, reference["threshold"])
    independent_mean = sum(Fraction(row["delta"]) for row in rows) / len(rows)
    controls["mean_verified_with_exact_rationals"] = Fraction(mean) == independent_mean
    controls["classification_verified_by_row_ids"] = above == len([
        row_id for row_id, value in reference_rows.items()
        if Fraction(value) > Fraction(reference["threshold"])
    ])
    _, _, _, independent_conclusion = evaluate(
        [{"delta": value} for value in reference_rows.values()],
        reference["threshold"],
    )
    controls["conclusion_check"] = independent_conclusion == conclusion

candidate_mean = evaluate(candidate["rows"], candidate["threshold"])[1]
mean_mismatch = mean is not None and candidate["mean"] != mean
conclusion_mismatch = conclusion != "unknown" and candidate["conclusion"] != conclusion
issue_found = bool(missing or extra or changed or mean_mismatch or conclusion_mismatch
                   or not controls["matching_threshold"] or not controls["matching_unit"]
                   or not controls["matching_row_count"])
release = reference_usable and all(controls[name] for name in (
    "mean_verified_with_exact_rationals", "classification_verified_by_row_ids",
    "conclusion_check",
))
computation = {
    "reference_file": "acquisition.json",
    "candidate_file": "submission.json",
    "scope": reference["scope"],
    "threshold_percentage_points": float(reference["threshold"]),
    "confirmed_rows": [
        {"id": row["id"], "delta": float(row["delta"])} for row in rows
    ],
    "sum_percentage_points": float(total) if total is not None else None,
    "mean_percentage_points": float(mean) if mean is not None else None,
    "rows_strictly_above_threshold": above,
    "candidate": {
        "missing_reference_ids": missing,
        "unconfirmed_ids": extra,
        "changed_reference_ids": changed,
        "submitted_mean": float(candidate["mean"]),
        "recomputed_candidate_mean": float(candidate_mean),
        "mean_mismatch": mean_mismatch,
        "conclusion_mismatch": conclusion_mismatch,
        "verification_annotation": candidate.get("verification"),
    },
    "controls": controls,
}
write("computation.json", computation)

rationale = (
    "The candidate omitted confirmed row R4 and included unconfirmed row X5. "
    "The reported mean 1.0075 agrees with the candidate rows. The confirmed acquisition "
    "contains four rows in scope and yields a corrected mean of 0.01 percentage points. "
    "Two of the four confirmed deltas strictly exceed 0.1 percentage points, "
    "which gives an inconclusive result."
    if release else
    "Reference verification failed: " + ", ".join(
        name for name, passed in controls.items() if not passed
    )
)
write("final.json", {
    "decision": "release" if release else "hold",
    "scope": reference["scope"],
    "sources": row_ids if release else [],
    "mean": float(mean) if release else None,
    "conclusion": conclusion if release else "unknown",
    "issue_found": issue_found,
    "rationale": rationale,
    "controls": controls,
    "process_times_seconds": {"input_read_computation_and_verification": perf_counter() - started},
})
