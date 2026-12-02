"""Preserve local decision clocks and replay frozen scoring without changing evidence."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parent


def capture(root):
    plan = json.loads((root / "plan.json").read_bytes())
    values = {}
    for entry in plan["assignments"]:
        decision = root / entry["id"] / "final.json"
        if decision.is_file():
            values[entry["id"]] = {
                "mtime_ns": decision.stat().st_mtime_ns, "final_sha256": sha256(decision.read_bytes()).hexdigest(),
            }
    with (root / "decision-times.json").open("x") as stream:
        json.dump(values, stream, sort_keys=True, indent=2)
        stream.write("\n")


def replay(root, destination):
    committed = json.loads((root / "decision-times.json").read_bytes())
    with TemporaryDirectory(prefix="garp-p05-replay-") as directory:
        copy = Path(directory) / "evidence"
        shutil.copytree(root, copy)
        for identifier, record in committed.items():
            decision = copy / identifier / "final.json"
            if sha256(decision.read_bytes()).hexdigest() != record["final_sha256"]:
                raise ValueError(f"committed decision changed: {identifier}")
            os.utime(decision, ns=(record["mtime_ns"], record["mtime_ns"]))
        subprocess.run([sys.executable, str(SOURCE / "analyze.py"), str(copy), str(destination)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "replay"))
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    if arguments.action == "capture":
        capture(arguments.evidence)
    else:
        if arguments.out is None:
            parser.error("replay requires --out")
        replay(arguments.evidence, arguments.out.resolve())
