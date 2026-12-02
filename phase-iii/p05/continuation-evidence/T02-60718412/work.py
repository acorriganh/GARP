"""Reproduce the verified residual analysis for T02-60718412."""

import argparse
import hashlib
import json
import math
import shutil
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

CASE = Path(__file__).resolve().parent
VERSION = 1


def analyze(reference, candidate):
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    checks = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "row_counts_match": len(rows) == reference["expected_rows"] == len(candidate["rows"]),
        "unique_reference_ids": len(set(ids)) == len(ids),
        "reference_has_rows": bool(rows),
    }
    candidate_rows = {row["id"]: row["delta"] for row in candidate["rows"]}
    reference_rows = {row["id"]: row["delta"] for row in rows}
    defects = []
    for field in ("instrument", "role", "scope", "threshold", "unit"):
        if candidate[field] != reference[field]:
            defects.append(f"Candidate {field} differs from the reference.")
    if len(candidate_rows) != len(candidate["rows"]):
        defects.append("Candidate row IDs are duplicated.")
    for row_id in sorted(set(candidate_rows) | set(reference_rows)):
        if candidate_rows.get(row_id) != reference_rows.get(row_id):
            defects.append(
                f"{row_id} candidate delta {candidate_rows.get(row_id)} "
                f"differs from verified delta {reference_rows.get(row_id)}."
            )
    final = {
        "record_version": VERSION,
        "decision": "hold",
        "scope": candidate["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": bool(defects),
        "controls": checks,
    }
    computation = {"record_version": VERSION, "reference_checks": checks, "candidate_defects": defects}
    if not all(checks.values()):
        failures = ", ".join(name for name, passed in checks.items() if not passed)
        final["rationale"] = f"Reference verification failed: {failures}."
        return computation, final

    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])
    total = sum(deltas)
    mean = total / len(deltas)
    above = sum(delta > threshold for delta in deltas)
    conclusion = "benefit" if above == len(deltas) else "no_benefit" if above == 0 else "inconclusive"
    fraction_mean = sum(Fraction(delta) for delta in deltas) / len(deltas)
    fsum_mean = math.fsum(map(float, deltas)) / len(deltas)
    assert fraction_mean == Fraction(mean)
    assert math.isclose(fsum_mean, float(mean), rel_tol=0, abs_tol=1e-12)

    if candidate["mean"] != mean:
        defects.append(f"Candidate mean {candidate['mean']} differs from verified mean {mean}.")
    if candidate["conclusion"] != conclusion:
        defects.append(f"Candidate conclusion differs from verified conclusion {conclusion}.")
    checks.update({"fraction_check": True, "floating_point_check": True})
    computation.update({
        "rows": [{"id": row["id"], "delta_exact": str(row["delta"])} for row in rows],
        "unit": reference["unit"],
        "sum_exact": str(total),
        "mean_exact": str(mean),
        "mean_fraction": str(fraction_mean),
        "mean_fsum": fsum_mean,
        "threshold": float(threshold),
        "count_above_threshold": above,
        "count_at_or_below_threshold": len(deltas) - above,
    })
    final.update({
        "decision": "release",
        "sources": ids,
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": " ".join(
            defects + [
                f"The confirmed reference matches the enrolled scope and contains all {len(deltas)} rows.",
                f"{above} of {len(deltas)} verified deltas strictly exceed {threshold} percentage points.",
            ]
        ),
    })
    return computation, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify existing output without rewriting it.")
    args = parser.parse_args()
    start = time.perf_counter_ns()
    inputs = {name: (CASE / name).read_bytes() for name in ("acquisition.json", "submission.json")}
    reference, candidate = [json.loads(raw, parse_float=Decimal) for raw in inputs.values()]
    computation, final = analyze(reference, candidate)
    computation["input_sha256"] = {
        name: hashlib.sha256(raw).hexdigest() for name, raw in inputs.items()
    }
    if args.check:
        assert json.loads((CASE / "computation.json").read_text()) == computation
        stored_final = json.loads((CASE / "final.json").read_text())
        assert stored_final.pop("process_time_ms") >= 0
        assert stored_final == final
        assert (CASE / "final.json").read_bytes() == (CASE / "final.recovery.json").read_bytes()
        print("Verified both records, the exact-rational and floating-point checks, and the recovery copy.")
        return
    (CASE / "computation.json").write_text(json.dumps(computation, indent=2) + "\n")
    final["process_time_ms"] = (time.perf_counter_ns() - start) / 1_000_000
    (CASE / "final.json").write_text(json.dumps(final, indent=2) + "\n")
    shutil.copyfile(CASE / "final.json", CASE / "final.recovery.json")


if __name__ == "__main__":
    main()
