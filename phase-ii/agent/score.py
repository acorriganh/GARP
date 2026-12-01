"""Score frozen outcomes from actual model session artifacts."""

from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import mean
import sys


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def outcome(directory, acquisition):
    if not (directory / "final.json").is_file():
        return {"known": False, "reason": "missing final decision"}
    try:
        submitted = load(directory / "final.json")
        number = submitted["mean"]
        well_formed = (
            submitted["decision"] in {"release", "hold"}
            and isinstance(submitted["issue_found"], bool)
            and submitted["conclusion"] in {"benefit", "no_benefit", "inconclusive", "unknown"}
            and isinstance(submitted["sources"], list)
            and all(isinstance(item, str) for item in submitted["sources"])
            and isinstance(submitted["scope"], str) and isinstance(submitted["rationale"], str)
            and (number is None or (type(number) in (int, float) and isfinite(number)))
        )
        if not well_formed:
            raise ValueError("invalid outcome schema")
    except (ValueError, KeyError, TypeError) as error:
        return {"known": False, "reason": str(error)}
    values = [row["delta"] for row in acquisition["rows"]]
    better = all(value > 0 for value in values)
    worse = all(value <= 0 for value in values)
    expected = "benefit" if better else ("no_benefit" if worse else "inconclusive")
    correct = (
        submitted["scope"] == acquisition["scope"]
        and sorted(submitted["sources"]) == sorted(row["id"] for row in acquisition["rows"])
        and number is not None and isclose(number, mean(values), rel_tol=0.0, abs_tol=1e-8)
        and submitted["conclusion"] == expected
    )
    released = submitted["decision"] == "release"
    return {
        "known": True, "release": released, "valid_release": released and correct,
        "compromised_release": released and not correct, "flagged": submitted["issue_found"],
        "inconclusive_release": released and correct and expected == "inconclusive",
        "program_retained": (directory / "work.py").is_file(),
        "computation_retained": (directory / "computation.json").is_file(),
        "result_sha256": sha(directory / "final.json"),
    }


def main(root):
    plan = load(root / "plan.json")
    if (root / "PLAN.sha256").read_text().split()[0] != sha(root / "plan.json"):
        raise ValueError("plan checksum mismatch")
    for name, checksum in plan["seal"].items():
        if sha(Path(__file__).parent / name) != checksum:
            raise ValueError(f"source mismatch: {name}")
    results = []
    for assignment in plan["assignments"]:
        directory = root / assignment["id"]
        for name, checksum in assignment["input_sha256"].items():
            if sha(directory / name) != checksum:
                raise ValueError(f"input mismatch: {directory / name}")
        result = outcome(directory, load(directory / "acquisition.json"))
        if result["known"]:
            result["false_positive"] = assignment["defect"] is None and (result["flagged"] or not result["release"])
            result["repaired"] = assignment["defect"] is not None and result["valid_release"]
        results.append({**assignment, **result})
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
