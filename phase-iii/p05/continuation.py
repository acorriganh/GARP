"""Allocate previously unissued scientific slots to a new frozen tranche."""

from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
OLD = HERE / "evidence"


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def freeze(output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("use an empty evidence directory")
    previous = json.loads((OLD / "plan.json").read_bytes())
    for line in (OLD / "SHA256SUMS").read_text().splitlines():
        checksum, name = line.split("  ", 1)
        if hash_file(OLD / name) != checksum:
            raise ValueError(f"prior manifest mismatch {name}")
    entries = []
    for assignment in previous["assignments"]:
        prior_id = assignment["id"]
        prior = OLD / prior_id
        dispatch = prior / "dispatch.json"
        if dispatch.is_file() and json.loads(dispatch.read_bytes())["issued"]:
            continue
        identifier = prior_id.replace("A-", "T02-")
        target = output / identifier
        target.mkdir()
        for filename, commitment in assignment["input_sha256"].items():
            if hash_file(prior / filename) != commitment:
                raise ValueError("changed input in continuation")
            shutil.copyfile(prior / filename, target / filename)
        entries.append({**assignment, "id": identifier, "origin_id": prior_id, "tranche": 2})
    names = ("continuation.py", "continuation.md", "dispatch.py", "protocol.md", "score.py", "prepare.py")
    output_plan = {
        "seed": previous["seed"], "wall_limit_seconds": previous["wall_limit_seconds"], "assignments": entries,
        "files": {name: hash_file(HERE / name) for name in names},
        "tranche_01_sha256": hash_file(OLD / "SHA256SUMS"), "git_parent": previous["git_parent"],
    }
    path = output / "plan.json"
    path.write_text(json.dumps(output_plan, indent=2, sort_keys=True) + "\n")
    (output / "PLAN.sha256").write_text(hash_file(path) + "  plan.json\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]))
