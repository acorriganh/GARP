"""Freeze and replay the isolated expected-threshold sensitivity."""

import argparse
import json
from pathlib import Path
from random import Random
import runpy
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parent
MODULE = runpy.run_path(str(SOURCE / "run.py"))
hash_file = MODULE["hash_file"]
save = MODULE["save"]
digest = MODULE["digest"]


def freeze(output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("use an empty evidence directory")
    random = Random(21022)
    scenarios = [
        {"workload": workload, "family": "clean", "timing": timing, "seed": random.randrange(1 << 60)}
        for workload in ("decay", "nested")
        for timing in ("pre", "post")
        for _ in range(4)
    ]
    random.shuffle(scenarios)
    plan = {
        "scenarios": scenarios,
        "files": {name: hash_file(SOURCE / name) for name in ("threshold.py", "threshold-protocol.md", "run.py")},
        "primary_manifest": hash_file(SOURCE / "evidence/SHA256SUMS"),
    }
    save(output / "plan.json", plan)
    (output / "PLAN.sha256").write_text(hash_file(output / "plan.json") + "  plan.json\n")


def run(output):
    if (output / "PLAN.sha256").read_text() != hash_file(output / "plan.json") + "  plan.json\n":
        raise ValueError("supplement plan checksum mismatch")
    plan = json.loads((output / "plan.json").read_bytes())
    for name, commitment in plan["files"].items():
        if hash_file(SOURCE / name) != commitment:
            raise ValueError(f"source mismatch: {name}")
    if hash_file(SOURCE / "evidence/SHA256SUMS") != plan["primary_manifest"]:
        raise ValueError("primary manifest mismatch")
    if (output / "SHA256SUMS").exists():
        for line in (output / "SHA256SUMS").read_text().splitlines():
            commitment, name = line.split("  ", 1)
            if hash_file(output / name) != commitment:
                raise ValueError(f"sealed artifact mismatch: {name}")
        return
    receipts = []
    for scenario in plan["scenarios"]:
        original, candidate, metadata, admission = MODULE["fixture"](scenario)
        candidate["threshold"] -= 1
        if scenario["timing"] == "pre":
            admission.update(seal=digest(candidate), threshold=candidate["threshold"])
        outcomes = {}
        for profile in ("B", "C0", "C1:AS", "C1:EAS"):
            with TemporaryDirectory(prefix="garp-p02-envelope-") as directory:
                outcomes[profile] = MODULE["evaluate"](
                    original, candidate, metadata, admission, profile, Path(directory) / "record",
                )
        receipts.append({"scenario": scenario, "original": original, "candidate": candidate, "outcomes": outcomes})
    save(output / "results.json", receipts)
    (output / "SHA256SUMS").write_text("".join(
        f"{hash_file(output / name)}  {name}\n" for name in ("plan.json", "PLAN.sha256", "results.json")
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    (freeze if arguments.action == "freeze" else run)(arguments.output)
