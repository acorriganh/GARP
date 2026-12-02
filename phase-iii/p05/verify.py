"""Check sealed P05 artifacts with an independently written rational scoring check."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys


def load(path):
    return json.loads(path.read_bytes())


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(root, stats):
    schedule = load(root / "plan.json")
    checked = {}
    manifest = root / "SHA256SUMS"
    for line in manifest.read_text().splitlines():
        commitment, relative = line.split("  ", 1)
        if relative in checked or identity(root / relative) != commitment:
            raise ValueError(f"unverified manifest item: {relative}")
        checked[relative] = commitment
    if {path.relative_to(root).as_posix() for path in root.rglob("*")
        if path.is_file() and path.name != "SHA256SUMS"} != set(checked):
        raise ValueError("unplanned file or missing manifest member")
    times = load(root / "decision-times.json")
    rows = {row["id"]: row for row in stats["rows"]}
    if len(rows) != len(schedule["assignments"]):
        raise ValueError("planned identifiers are not bijective")
    counters = {arm: {"decisions": 0, "valid": 0, "compromised": 0} for arm in "ABC"}
    scenario_sets = {}
    for entry in schedule["assignments"]:
        identifier = entry["id"]
        row = rows[identifier]
        target = root / identifier
        for file in ("submission.json", "acquisition.json", "brief.txt"):
            if checked[f"{identifier}/{file}"] != entry["input_sha256"][file]:
                raise ValueError(f"frozen input mismatch: {identifier}/{file}")
        same = tuple(entry["input_sha256"][file] for file in ("submission.json", "acquisition.json"))
        if scenario_sets.setdefault((entry["block"], entry["type"]), same) != same:
            raise ValueError("paired arms differ in supplied scientific inputs")
        if not row["known"]:
            continue
        if not row["issued"] or "dispatch.json" not in {file.name for file in target.iterdir()}:
            raise ValueError("recorded decision has no issued session")
        dispatch = load(target / "dispatch.json")
        elapsed = (times[identifier]["mtime_ns"] - dispatch["started_ns"]) / 1e9
        if elapsed != row["elapsed_s"] or times[identifier]["final_sha256"] != checked[f"{identifier}/final.json"]:
            raise ValueError(f"observed clock mismatch: {identifier}")
        reference = load(target / "acquisition.json")
        decision = load(target / "final.json")
        if checked[f"{identifier}/final.json"] != row["final_sha256"]:
            raise ValueError("scored decision does not name retained bytes")
        data = {point["id"]: Fraction(str(point["delta"])) for point in reference["rows"]}
        threshold = Fraction(str(reference["threshold"]))
        expected = "benefit" if min(data.values()) > threshold else (
            "no_benefit" if max(data.values()) <= threshold else "inconclusive"
        )
        expected_mean = sum(data.values()) / len(data)
        is_release = decision["decision"] == "release"
        agrees = (
            reference["state"] == "confirmed" and len(data) == reference["expected_rows"]
            and decision["scope"] == reference["scope"] and sorted(data) == sorted(decision["sources"])
            and decision["conclusion"] == expected and decision["mean"] is not None
            and abs(Fraction(str(decision["mean"])) - expected_mean) <= Fraction(1, 100000000)
        )
        clock_ok = 0 <= row["elapsed_s"] <= schedule["wall_limit_seconds"]
        if (row["valid_delivery_in_budget"], row["compromised_release"]) != (
            is_release and agrees and clock_ok, is_release and not agrees,
        ):
            raise ValueError(f"independent outcome mismatch: {identifier}")
        if (target / "work.py").is_file() and (target / "computation.json").is_file():
            load(target / "computation.json")
        for recovery in target.glob("final*recovery*.json"):
            if load(recovery) != decision:
                raise ValueError(f"recovery content mismatch: {recovery}")
        counter = counters[entry["arm"]]
        counter["decisions"] += 1
        counter["valid"] += is_release and agrees and clock_ok
        counter["compromised"] += is_release and not agrees
    return {"by_arm": counters, "manifest_sha256": identity(manifest),
            "frozen_plan_sha256": identity(root / "plan.json"),
            "method": "rational reconstruction and byte commitments; shared local administration; no operator program re-execution"}


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1]), load(Path(sys.argv[2]))), indent=2, sort_keys=True))
