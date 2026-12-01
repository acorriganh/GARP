"""Check sealed receipts and summarize paired and factorial outcomes."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

FEATURES = "EAS"
MASKS = ("", "S", "A", "AS", "E", "ES", "EA", "EAS")


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(encoded.encode()).hexdigest()


MEASURES = ("compromised_release", "released", "detected", "prevented")


def counts(scenarios, treatment):
    records = [row["outcomes"][treatment] for row in scenarios]
    valid = [outcome for outcome in records if "error" not in outcome]
    total = {measure: sum(record[measure] for record in valid) for measure in MEASURES}
    return {
        **total, "n": len(valid), "invalid": len(records) - len(valid),
        "wall_ns_median": median(row["wall_ns"] for row in valid) if valid else None,
        "cpu_ns_median": median(row["cpu_ns"] for row in valid) if valid else None,
        "storage_bytes": sum(row["storage_bytes"] for row in valid),
    }


def run(root):
    entries = {}
    for line in (root / "SHA256SUMS").read_text().splitlines():
        checksum, name = line.split("  ", 1)
        if name in entries or hash_file(root / name) != checksum:
            raise ValueError(f"invalid manifest member: {name}")
        entries[name] = checksum
    plan = json.loads((root / "plan.json").read_bytes())
    rows = []
    for scenario in plan["scenarios"]:
        name = f"trials/{scenario['id']}.json"
        if name not in entries:
            raise ValueError(f"missing receipt: {name}")
        row = json.loads((root / name).read_bytes())
        stored = row.pop("commitment")
        if digest(row) != stored or row["scenario"] != scenario or row["plan_sha256"] != entries["plan.json"]:
            raise ValueError(f"receipt binding mismatch: {name}")
        if set(row["outcomes"]) != set(scenario["order"]):
            raise ValueError(f"treatment roster mismatch: {name}")
        for outcome in row["outcomes"].values():
            if "error" not in outcome and (
                outcome["released"] != (outcome["result"] is not None)
                or outcome["compromised_release"] != (outcome["released"] and outcome["result"] != row["original"])
                or outcome["prevented"] and outcome["released"]
            ):
                raise ValueError(f"contradictory endpoint: {name}")
        rows.append(row)
    if {name for name in entries if name.startswith("trials/")} != {f"trials/{row['scenario']['id']}.json" for row in rows}:
        raise ValueError("unplanned experimental receipt")
    groups = {
        "challenged": [row for row in rows if row["scenario"]["family"] != "clean"],
        "clean": [row for row in rows if row["scenario"]["family"] == "clean"],
    }
    arms = ("B", "C0", "C1:EAS")
    result = {
        "manifest_sha256": hash_file(root / "SHA256SUMS"),
        "paired": {},
        "summary": {group: {arm: counts(group_rows, arm) for arm in arms} for group, group_rows in groups.items()},
        "factorial": {mask or "none": counts(groups["challenged"], f"C1:{mask}") for mask in MASKS},
        "families": {},
    }
    for alternative in ("B", "C0"):
        contrast = Counter({"n": 0, "comparator_only": 0, "revised_only": 0, "both": 0})
        for row in groups["challenged"]:
            original = row["outcomes"][alternative]
            revised = row["outcomes"]["C1:EAS"]
            if "error" in original or "error" in revised:
                continue
            contrast["n"] += 1
            base_event, revised_event = original["compromised_release"], revised["compromised_release"]
            contrast["comparator_only"] += base_event and not revised_event
            contrast["revised_only"] += revised_event and not base_event
            contrast["both"] += base_event and revised_event
        contrast["risk_difference"] = (contrast["revised_only"] - contrast["comparator_only"]) / contrast["n"]
        result["paired"][alternative] = contrast
    families = sorted({row["scenario"]["family"] for row in groups["challenged"]})
    for family in families:
        result["families"][family] = {}
        for timing in ("pre", "post"):
            sample = [row for row in groups["challenged"] if row["scenario"]["family"] == family and row["scenario"]["timing"] == timing]
            result["families"][family][timing] = {arm: counts(sample, arm)["compromised_release"] for arm in arms}
    by_mask = result["factorial"]
    result["factorial_mean_effects"] = {}
    for feature in FEATURES:
        omitted = [mask for mask in MASKS if feature not in mask]
        released_delta = [
            by_mask["".join(flag for flag in FEATURES if flag in mask + feature)]["compromised_release"]
            - by_mask[mask or "none"]["compromised_release"]
            for mask in omitted
        ]
        result["factorial_mean_effects"][feature] = sum(released_delta) / len(released_delta)
    return result


if __name__ == "__main__":
    result = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
