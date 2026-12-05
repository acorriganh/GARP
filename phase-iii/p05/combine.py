"""Combine tranches by prospective scientific slot without replacing any observation."""

import json
from pathlib import Path
import sys

from analyze import summarize


def load(path):
    return json.loads(path.read_bytes())


def keyed(rows):
    result = {}
    for row in rows:
        key = (row["block"], row["type"], row["arm"])
        if key in result:
            raise ValueError(f"duplicate assignment {key}")
        result[key] = row
    return result


def combine(first, following):
    baseline, continuation = keyed(first["rows"]), keyed(following["rows"])
    if not continuation.keys() <= baseline.keys():
        raise ValueError("continuation has unplanned slots")
    result = []
    for key, row in baseline.items():
        alternate = continuation.get(key)
        if alternate is None:
            result.append({**row, "tranche": 1})
            continue
        if row["issued"] or row["known"] or alternate["origin_id"] != row["id"]:
            raise ValueError("continuation would overwrite an issued attempt")
        if alternate["input_sha256"] != row["input_sha256"]:
            raise ValueError("scientific inputs or treatment policies changed")
        result.append(alternate)
    by_scenario = {}
    for row in result:
        if row["issued"]:
            key = row["block"], row["type"]
            if by_scenario.setdefault(key, row["tranche"]) != row["tranche"]:
                raise ValueError("a matched scenario straddles tranches")
    combined = summarize(result)
    combined["tranches"] = {
        "01": {"by_arm": first["by_arm"], "paired": first["paired"], "complete_blocks": first["complete_blocks"]},
        "02": {"by_arm": following["by_arm"], "paired": following["paired"], "complete_blocks": following["complete_blocks"]},
    }
    combined["refused_original_dispatches"] = [
        {"id": row["id"], "reason": row["reason"]}
        for row in first["rows"] if not row["issued"] and row["reason"] != "not attempted"
    ]
    combined["refused_continuation_dispatches"] = [
        {"id": row["id"], "reason": row["reason"]}
        for row in following["rows"] if not row["issued"] and row["reason"] != "not attempted"
    ]
    return combined


if __name__ == "__main__":
    result = combine(load(Path(sys.argv[1])), load(Path(sys.argv[2])))
    Path(sys.argv[3]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
