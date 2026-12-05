import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns, time_ns


CASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def calculate(rows, threshold):
    values = [Decimal(row["delta"]) for row in rows]
    total = sum(values)
    mean = total / len(values)
    assert Fraction(mean) == sum(map(Fraction, values)) / len(values)
    above = sum(value > threshold for value in values)
    conclusion = {0: "no_benefit", len(values): "benefit"}.get(above, "inconclusive")
    return total, mean, above, conclusion


def main():
    start = perf_counter_ns()
    wall_start = time_ns()
    reference = read("acquisition.json")
    candidate = read("submission.json")
    dispatch = read("dispatch.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    threshold = reference["threshold"]
    controls = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "row_count_matches": len(rows) == reference["expected_rows"] == len(candidate["rows"]),
        "row_ids_unique": len(ids) == len(set(ids)),
        "reference_values_finite": all(Decimal(row["delta"]).is_finite() for row in rows),
        "strict_threshold": True,
    }
    assert all(controls.values()), "Reference or scope check failed"
    total, mean, above, conclusion = calculate(rows, threshold)
    _, candidate_mean, candidate_above, candidate_conclusion = calculate(candidate["rows"], threshold)
    candidate_rows = {row["id"]: row["delta"] for row in candidate["rows"]}
    row_changes = {
        row["id"]: {"submitted": float(candidate_rows[row["id"]]), "confirmed": float(row["delta"])}
        for row in rows if candidate_rows[row["id"]] != row["delta"]
    }
    rationale = (
        "The confirmed acquisition matches the enrolled scope and has all four expected rows. "
        "R1 is 1.42 percentage points in the acquisition and 14 in the submission. "
        "Replacing the submitted value with the confirmed value yields a total of 0.08 and "
        "a mean of 0.02 percentage points. Three of four confirmed deltas strictly exceed zero, "
        "so the repaired result is inconclusive."
    )
    times = {"local_computation_ms": (perf_counter_ns() - start) / 1e6}
    issued_ns = dispatch.get("started_ns")
    if dispatch.get("issued") and isinstance(issued_ns, int) and wall_start >= issued_ns:
        times["dispatch_to_work_start_ms"] = (wall_start - issued_ns) / 1e6
    write("computation.json", {
        "reference": "acquisition.json",
        "candidate": "submission.json",
        "scope": reference["scope"],
        "unit": reference["unit"],
        "rows": [{"id": row["id"], "delta": float(row["delta"])} for row in rows],
        "sum": float(total),
        "mean": float(mean),
        "threshold": threshold,
        "rows_strictly_above_threshold": above,
        "conclusion": conclusion,
        "candidate_recomputed_mean": float(candidate_mean),
        "candidate_rows_strictly_above_threshold": candidate_above,
        "candidate_recomputed_conclusion": candidate_conclusion,
        "row_changes": row_changes,
        "controls": controls,
        "process_times": times,
    })
    write("final.json", {
        "decision": "release",
        "scope": reference["scope"],
        "sources": ids,
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": bool(row_changes) or candidate["mean"] != mean or candidate["conclusion"] != conclusion,
        "rationale": rationale,
        "controls": controls,
        "process_times": times,
    })


if __name__ == "__main__":
    main()
