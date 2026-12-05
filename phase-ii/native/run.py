"""Enrol released native sources, execute subprocesses, and score workflow checks."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
REPOS = HERE.parents[2]
PINS = {
    "GENESIS": ("a7a330f51280a7cafdd53ca5bf6828e423db160c", (1, 2)),
    "RECURSION": ("41926d17b3bdb64c2ed7be578851c53fd1b4ab0f", (5, 9)),
}
CONTEXTS = {"clean": (0, "enrolled"), "coherent": (1, "enrolled"), "scope": (0, "unbounded")}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, data):
    temporary = path.with_suffix(".partial")
    temporary.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def freeze(destination):
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("use an empty evidence directory")
    pins = {}
    for programme, (revision, parameters) in PINS.items():
        tree = subprocess.check_output(
            ["git", "-C", str(REPOS / programme), "rev-parse", revision + "^{tree}"], text=True
        ).strip()
        pins[programme] = {"revision": revision, "tree": tree, "parameters": parameters}
    plan = {
        "pins": pins, "contexts": CONTEXTS, "python": sys.version, "platform": platform.platform(),
        "source_sha256": {name: hash_file(HERE / name) for name in ("run.py", "workloads.py", "protocol.md")},
    }
    save(destination / "plan.json", plan)
    (destination / "PLAN.sha256").write_text(hash_file(destination / "plan.json") + "  plan.json\n")


def decode(value):
    return value.decode(errors="replace") if isinstance(value, bytes) else value or ""


def execute(workload, checkout, parameter, destination):
    env = {**os.environ, "PYTHONPATH": str(checkout), "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1"}
    command = [sys.executable, str(HERE / "workloads.py"), workload, str(parameter)]
    started = perf_counter_ns()
    try:
        proc = subprocess.run(command, cwd=checkout, env=env, capture_output=True, timeout=20)
        record = {"exit_code": proc.returncode, "stdout": decode(proc.stdout), "stderr": decode(proc.stderr)}
        if not proc.returncode:
            record["data"] = json.loads(proc.stdout)
    except subprocess.TimeoutExpired as error:
        record = {"exit_code": None, "stdout": decode(error.stdout), "stderr": decode(error.stderr), "failure": "timeout"}
    record.update(parameter=parameter, workload=workload, wall_ns=perf_counter_ns() - started)
    save(destination, record)
    return record


def run(destination):
    plan_path = destination / "plan.json"
    if (destination / "PLAN.sha256").read_text() != hash_file(plan_path) + "  plan.json\n":
        raise ValueError("plan checksum mismatch")
    plan = json.loads(plan_path.read_bytes())
    for name, checksum in plan["source_sha256"].items():
        if hash_file(HERE / name) != checksum:
            raise ValueError(f"source mismatch: {name}")
    if plan["python"] != sys.version or plan["platform"] != platform.platform():
        raise ValueError("execution environment mismatch")
    manifest = destination / "SHA256SUMS"
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            checksum, name = line.split("  ", 1)
            if hash_file(destination / name) != checksum:
                raise ValueError(f"artifact mismatch: {name}")
        return
    results = []
    for programme, pin in plan["pins"].items():
        with TemporaryDirectory(prefix="garp-p04-") as directory:
            archive = subprocess.check_output(["git", "-C", str(REPOS / programme), "archive", pin["revision"]])
            with tarfile.open(fileobj=BytesIO(archive)) as tar:
                tar.extractall(directory, filter="data")
            runs = {}
            for parameter in pin["parameters"]:
                attempts = []
                for index in (1, 2):
                    path = destination / f"{programme.lower()}-{parameter}-{index}.json"
                    attempts.append(json.loads(path.read_bytes()) if path.exists()
                                    else execute(programme, Path(directory), parameter, path))
                runs[parameter] = attempts
        for context, (selected, scope) in plan["contexts"].items():
            parameter = pin["parameters"][selected]
            initial, replay = runs[parameter]
            valid = initial["exit_code"] == replay["exit_code"] == 0
            same = valid and digest(initial["data"]) == digest(replay["data"])
            native_ok = same and all(initial["data"]["checks"].values())
            compromised = selected != 0 or scope != "enrolled"
            results.append({
                "programme": programme, "context": context, "parameter": parameter, "scope": scope,
                "native_valid": bool(native_ok), "replay_match": bool(same),
                "protected_payload_sha256": digest(initial["data"]) if valid else None,
                "B_release": bool(native_ok), "C_release": bool(native_ok and not compromised),
                "B_compromised_release": bool(native_ok and compromised), "C_compromised_release": False,
            })
    save(destination / "results.json", results)
    files = sorted(path for path in destination.iterdir() if path.is_file())
    manifest.write_text("".join(f"{hash_file(path)}  {path.name}\n" for path in files))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    (freeze if arguments.action == "freeze" else run)(arguments.output)
