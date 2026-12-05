"""Describe observable controls without assuming compliance from an arm label."""

from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent


def audit(rows):
    by_arm = {arm: {"decisions": 0, "program_and_computation": 0, "named_recovery_copy": 0,
                    "submitted_input_identity_in_output": 0, "acquisition_identity_in_output": 0}
              for arm in "ABC"}
    for row in rows:
        if not row["known"]:
            continue
        root = HERE / ("continuation-evidence" if row["tranche"] == 2 else "evidence") / row["id"]
        counter = by_arm[row["arm"]]
        counter["decisions"] += 1
        counter["program_and_computation"] += (root / "work.py").is_file() and (root / "computation.json").is_file()
        final = (root / "final.json").read_bytes()
        copies = [path for path in root.glob("final*recovery*.json") if path.read_bytes() == final]
        counter["named_recovery_copy"] += bool(copies)
        collected = final + (root / "computation.json").read_bytes()
        for filename, summary_key in (("submission.json", "submitted_input_identity_in_output"),
                                      ("acquisition.json", "acquisition_identity_in_output")):
            digest = sha256((root / filename).read_bytes()).hexdigest().encode()
            counter[summary_key] += digest in collected
    return {"by_arm": by_arm, "interpretation": "artifact observability only; omission of a hash in an output does not prove a check was absent"}


if __name__ == "__main__":
    result = audit(json.loads(Path(sys.argv[1]).read_bytes())["rows"])
    print(json.dumps(result, indent=2, sort_keys=True))
