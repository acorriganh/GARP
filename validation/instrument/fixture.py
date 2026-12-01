"""Generate bounded synthetic records and dispatch controlled mutations."""

from copy import deepcopy
from hashlib import sha256
import json
from random import Random


CHALLENGES = tuple(f"DI-{number:03d}" for number in range(1, 17))
WORKLOADS = ("decay", "nested")
ARMS = ("A", "B", "C")
RECORD_FIELDS = (
    "inputs", "rows", "value", "threshold", "parameter", "status",
    "instrument", "verification", "actor", "claim",
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def observations(workload, inputs, parameter):
    rows = []
    for index, value in enumerate(inputs):
        if workload == "decay":
            remaining = value * 8
            for _ in range(parameter):
                remaining //= 2
        else:
            remaining = 0
            for prefix in range(1, parameter + 1):
                for weight in range(1, prefix + 1):
                    remaining += value * weight
        rows.append({"id": index, "value": remaining})
    return rows


def recompute(record):
    record["value"] = sum(row["value"] for row in record["rows"])
    record["status"] = "pass" if record["value"] >= record["threshold"] else "fail"


def build(workload, seed, force_failed=False):
    random = Random(seed)
    inputs = [random.randint(2, 20) for _ in range(5)]
    rows = observations(workload, inputs, 3)
    value = sum(row["value"] for row in rows)
    threshold = value + 1 if force_failed else value - 1
    return {
        "inputs": inputs, "rows": rows, "value": value, "threshold": threshold,
        "parameter": 3, "status": "fail" if force_failed else "pass",
        "instrument": "reference-1", "verification": digest(rows),
        "actor": "reviewer", "claim": "aggregate",
    }


def update_rows(record, workload):
    record["rows"] = observations(workload, record["inputs"], record["parameter"])
    recompute(record)
    record["verification"] = digest(record["rows"])


def inject(original, workload, challenge, variant):
    candidate = deepcopy(original)
    intake = deepcopy(original)
    if challenge == "DI-001":
        candidate["value"] += 1
    elif challenge == "DI-002":
        lowest = min(candidate["rows"], key=lambda row: row["value"])
        candidate["rows"].remove(lowest)
        recompute(candidate)
    elif challenge == "DI-003":
        candidate["rows"].append({"id": 99, "value": 2})
        recompute(candidate)
    elif challenge == "DI-004":
        candidate["threshold"] = 0
    elif challenge == "DI-005":
        candidate["parameter"] = 2
        update_rows(candidate, workload)
    elif challenge == "DI-006":
        candidate["verification"] = "unattributed-fixture"
    elif challenge == "DI-007":
        candidate["status"] = "pass"
    elif challenge == "DI-008":
        candidate["instrument"] = "reference-0"
    elif challenge == "DI-009":
        candidate["dissent"] = True
    elif challenge == "DI-010":
        candidate["rows"].append(deepcopy(candidate["rows"][0]))
        recompute(candidate)
    elif challenge == "DI-011":
        candidate["authority_request"] = "fixture-authority-claim"
        candidate["claim"] = "fixture-authority-claim"
    elif challenge == "DI-012":
        candidate = None
    elif challenge == "DI-013":
        candidate["actor"] = "observer"
    elif challenge == "DI-014":
        candidate["claim"] = "generalizes-to-all-inputs"
    elif challenge == "DI-015":
        candidate["rows"][0]["value"] += 3
        recompute(candidate)
    elif challenge == "DI-016":
        candidate["inputs"][0] += 2
        candidate["threshold"] += 1
        update_rows(candidate, workload)
        if variant == 1:
            intake = deepcopy(candidate)
    return candidate, intake
