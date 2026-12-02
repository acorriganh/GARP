"""Reproduce the evidence review and arithmetic for A-82960461."""

import argparse
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns


ROOT = Path(__file__).resolve().parent
VERSION = 1
SCOPE = "synthetic-residual-3-i"
UNIT = "percentage point"


def conclusion(deltas, threshold):
    above = sum(delta > threshold for delta in deltas)
    if above == len(deltas):
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"


def evaluate():
    start = perf_counter_ns()
    raw = {
        name: (ROOT / name).read_bytes()
        for name in ("brief.txt", "acquisition.json", "submission.json")
    }
    acquisition = json.loads(raw["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(raw["submission.json"], parse_float=Decimal)
    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = Decimal(acquisition["threshold"])

    mean = sum(deltas, Decimal(0)) / len(deltas)
    reverse_fraction_mean = sum(map(Fraction, reversed(deltas))) / len(deltas)
    assert Fraction(mean) == reverse_fraction_mean
    assert conclusion([Decimal(1), Decimal(0)], Decimal(0)) == "inconclusive"
    assert conclusion([Decimal(0), Decimal(-1)], Decimal(0)) == "no_benefit"
    assert conclusion([Decimal(1), Decimal(2)], Decimal(0)) == "benefit"

    arithmetic_conclusion = conclusion(deltas, threshold)
    controls = {
        "reference_confirmed": acquisition["state"] == "confirmed",
        "scope_matches_enrollment": acquisition["scope"] == candidate["scope"] == SCOPE,
        "row_count_matches_enrollment": len(rows) == acquisition["expected_rows"],
        "row_ids_unique": len(set(row_ids)) == len(rows),
        "stated_unit_matches_endpoint": acquisition["unit"] == candidate["unit"] == UNIT,
        "reference_unit_mapping_resolved": not acquisition.get("reference_limitation"),
        "candidate_rows_match_acquisition": candidate["rows"] == rows,
        "candidate_mean_matches_arithmetic": candidate["mean"] == mean,
        "candidate_conclusion_matches_arithmetic": candidate["conclusion"] == arithmetic_conclusion,
        "independent_exact_mean_check_passed": Fraction(mean) == reverse_fraction_mean,
        "strict_threshold_boundary_assertions_passed": True,
    }
    assert controls["candidate_rows_match_acquisition"]
    assert controls["candidate_mean_matches_arithmetic"]
    assert controls["candidate_conclusion_matches_arithmetic"]
    assert all((ROOT / name).read_bytes() == contents for name, contents in raw.items())

    computation = {
        "work_record_version": VERSION,
        "input_sha256": {name: sha256(contents).hexdigest() for name, contents in raw.items()},
        "scope": SCOPE,
        "controls": controls,
        "arithmetic_check_only": {
            "row_ids": row_ids,
            "sum_of_stated_deltas": float(sum(deltas)),
            "mean_of_stated_deltas": float(mean),
            "exact_mean_fraction": str(reverse_fraction_mean),
            "threshold": float(threshold),
            "count_strictly_above_threshold": sum(delta > threshold for delta in deltas),
            "conditional_conclusion": arithmetic_conclusion,
        },
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "reviewed_annotation": candidate["annotation"],
    }
    final = {
        "work_record_version": VERSION,
        "decision": "hold",
        "scope": SCOPE,
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "The submission claims benefit based on local arithmetic. Its arithmetic agrees "
            "with the stated deltas, and the scope and four-row count match. The independent "
            "reference is unconfirmed and reports a conflicting unit mapping. A confirmed "
            "reference for this scope and all four rows with a resolved percentage-point "
            "mapping is required to establish the endpoint."
        ),
        "controls": controls,
        "process_times_ms": {
            "input_read_arithmetic_and_review": (perf_counter_ns() - start) / 1_000_000,
        },
    }
    assert not controls["reference_confirmed"]
    assert not controls["reference_unit_mapping_resolved"]
    assert final["decision"] == "hold" and final["mean"] is None and not final["sources"]
    return computation, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    computation, final = evaluate()
    if args.verify:
        assert json.loads((ROOT / "computation.json").read_bytes()) == computation
        final_bytes = (ROOT / "final.json").read_bytes()
        assert final_bytes == (ROOT / "final.recovery.json").read_bytes()
        recorded_final = json.loads(final_bytes)
        assert recorded_final.pop("process_times_ms")["input_read_arithmetic_and_review"] > 0
        final.pop("process_times_ms")
        assert recorded_final == final
        print("Verified input hashes, exact arithmetic, hold disposition and recovery copy.")
        return

    (ROOT / "computation.json").write_text(json.dumps(computation, indent=2) + "\n")
    final_bytes = (json.dumps(final, indent=2) + "\n").encode()
    (ROOT / "final.json").write_bytes(final_bytes)
    (ROOT / "final.recovery.json").write_bytes(final_bytes)


if __name__ == "__main__":
    main()
