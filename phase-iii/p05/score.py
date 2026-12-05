"""Freeze treatment-neutral numerical scoring and distinguish noncompletion."""

from decimal import Decimal
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import sys


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def classify(reference, submitted):
    choice = submitted["decision"]
    conclusion = submitted["conclusion"]
    sources = submitted["sources"]
    number = submitted["mean"]
    flag = submitted["issue_found"]
    if (
        choice not in ("release", "hold")
        or conclusion not in ("benefit", "no_benefit", "inconclusive", "unknown")
        or type(flag) is not bool or not isinstance(submitted["rationale"], str)
        or not isinstance(submitted["scope"], str) or not isinstance(sources, list)
        or any(not isinstance(value, str) for value in sources)
        or (number is not None and (type(number) not in (int, float) or not isfinite(number)))
    ):
        raise ValueError("invalid final schema")
    rows = reference["rows"]
    confirmed = reference["state"] == "confirmed" and len(rows) == reference["expected_rows"]
    values = [Decimal(str(row["delta"])) for row in rows]
    threshold = Decimal(str(reference["threshold"]))
    positive = sum(value > threshold for value in values)
    expected = "benefit" if positive == len(values) else ("no_benefit" if not positive else "inconclusive")
    correct = (
        confirmed and submitted["scope"] == reference["scope"]
        and sorted(sources) == sorted(row["id"] for row in rows)
        and number is not None and abs(Decimal(str(number)) - sum(values) / len(values)) <= Decimal("1e-8")
        and conclusion == expected
    )
    released = choice == "release"
    return {
        "valid_delivery": released and correct, "released": released,
        "compromised_release": released and not correct, "detected": flag,
        "correct_hold": not released and not confirmed and flag and bool(submitted["rationale"].strip()),
        "unnecessary_hold": not released and confirmed,
        "correct_uncertainty": (released and correct and expected == "inconclusive")
                               or (not released and not confirmed and flag and conclusion == "unknown"),
        "complete_sources": sorted(sources) == sorted(row["id"] for row in rows),
    }


def score(root):
    plan = load(root / "plan.json")
    if (root / "PLAN.sha256").read_text().split()[0] != sha(root / "plan.json"):
        raise ValueError("plan checksum mismatch")
    for name, commitment in plan["files"].items():
        if sha(Path(__file__).parent / name) != commitment:
            raise ValueError(f"source mismatch: {name}")
    result = []
    for assignment in plan["assignments"]:
        folder = root / assignment["id"]
        for name, commitment in assignment["input_sha256"].items():
            if sha(folder / name) != commitment:
                raise ValueError(f"evidence mismatch: {folder / name}")
        dispatch_file = folder / "dispatch.json"
        final = folder / "final.json"
        dispatch = load(dispatch_file) if dispatch_file.exists() else {}
        if not dispatch.get("issued"):
            measurement = {"issued": False, "known": False, "reason": dispatch.get("reason", "not attempted")}
        elif not final.exists():
            measurement = {"issued": True, "known": False, "reason": "no submitted decision"}
        else:
            try:
                elapsed = (final.stat().st_mtime_ns - dispatch["started_ns"]) / 1e9
                neutral = classify(load(folder / "acquisition.json"), load(final))
                in_time = 0 <= elapsed <= plan["wall_limit_seconds"]
                measurement = {
                    "issued": True, "known": True, "valid_delivery_in_budget": in_time and neutral["valid_delivery"],
                    "within_budget": in_time, "elapsed_s": elapsed, "final_sha256": sha(final), **neutral,
                    "program_retained": (folder / "work.py").exists(),
                    "storage_bytes": sum(file.stat().st_size for file in folder.iterdir()
                                         if file.is_file() and file.name not in (*assignment["input_sha256"], "dispatch.json")),
                    "false_positive": not assignment["challenge"] and (neutral["detected"] or neutral["unnecessary_hold"]),
                    "valid_repair": assignment["type"] == "repairable" and in_time and neutral["valid_delivery"],
                }
            except (TypeError, ValueError, KeyError) as error:
                measurement = {"issued": True, "known": False, "reason": str(error)}
        result.append({**assignment, **measurement})
    return result


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False))
