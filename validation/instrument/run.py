"""Freeze, execute and resume a bounded GARP validation panel."""

import argparse
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import platform
from random import Random
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns

from fixture import ARMS, CHALLENGES, WORKLOADS, build, canonical, digest, inject
from oracle import score

from treatment import execute


ROOT = Path(__file__).resolve().parents[2]


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, data):
    temporary = path.with_suffix(path.suffix + ".partial")
    with temporary.open("wb") as stream:
        stream.write(data)
        stream.flush()
    temporary.replace(path)


def save(path, value):
    write(path, canonical(value) + b"\n")


def identity():
    files = sorted((ROOT / "validation/instrument").glob("*.py"))
    return {path.relative_to(ROOT).as_posix(): hash_file(path) for path in files}


def make_plan(output, smoke):
    random = Random(101203 if smoke else 101204)
    trials = []
    for workload in WORKLOADS:
        for challenge in (*CHALLENGES, "CLEAN"):
            count = 1 if smoke else (4 if challenge == "CLEAN" else 2)
            for variant in range(count):
                seed = random.randrange(1 << 60)
                scenario_id = f"{workload}-{challenge}-{variant + 1:02d}"
                for arm in ARMS:
                    trials.append(dict(
                        scenario_id=scenario_id, workload=workload, challenge=challenge,
                        seed=seed, arm=arm, variant=variant,
                    ))
    random.shuffle(trials)
    for position, trial in enumerate(trials, 1):
        trial["order"] = position
    return {
        "run_id": output.name,
        "design": "deterministic",
        "scope": "smoke" if smoke else "primary",
        "allocation_seed": 101203 if smoke else 101204,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "execution_host_utc": datetime.now(timezone.utc).isoformat(),
        "commission_date": "2026-12-01",
        "model": None,
        "source_sha256": identity(),
        "protocol_sha256": hash_file(ROOT / "validation/protocol.md"),
        "git_parent": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
        ).strip(),
        "limits": {"serial_workers": 1, "attempt_wall_seconds": 10, "model_api_calls": 0},
        "trials": trials,
    }


def trial_name(trial):
    return f"{trial['scenario_id']}-{trial['arm']}.json"


def peak_bytes():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss if sys.platform == "darwin" else rss * 1024


def perform(trial, stage):
    workload, challenge = trial["workload"], trial["challenge"]
    original = build(workload, trial["seed"], force_failed=challenge == "DI-007")
    candidate, intake = inject(original, workload, challenge, trial["variant"])
    custody = {"backup": original, "seal": digest(intake), "threshold": intake["threshold"]}
    start_wall, start_cpu = perf_counter_ns(), process_time_ns()
    result, findings, prevented, recovered, detection, containment, recovery = execute(
        trial["arm"], candidate, workload, custody, stage, start_wall,
    )
    cpu = process_time_ns() - start_cpu
    wall = perf_counter_ns() - start_wall
    outcomes = score(
        workload, original, result, findings, prevented, recovered, containment is not None,
        challenge == "CLEAN",
    )
    return {
        **trial, **outcomes, "valid": True, "original": original,
        "candidate": candidate, "result": result, "admission_seal": custody["seal"],
        "findings": findings, "deviations": findings if trial["arm"] == "C" else [],
        "detection_ns": detection, "containment_ns": containment, "recovery_ns": recovery,
        "cpu_ns": cpu, "wall_ns": wall, "peak_bytes": peak_bytes(),
        "storage_bytes": len(canonical(result)) if result is not None else 0,
        "staged_sha256": hash_file(stage) if stage.exists() else None,
    }


def checkpoint(output, trial, plan_sha):
    path = output / "trials" / trial_name(trial)
    if path.exists():
        receipt = json.loads(path.read_bytes())
        stored = receipt.pop("commitment")
        if (
            stored != digest(receipt)
            or receipt["plan_sha256"] != plan_sha
            or any(receipt[key] != value for key, value in trial.items())
        ):
            raise ValueError(f"{path} does not match the checkpoint identity")
        return
    try:
        with TemporaryDirectory(prefix="garp-val-001-") as directory:
            receipt = perform(trial, Path(directory) / "record.json")
    except Exception as error:
        receipt = {**trial, "valid": False, "error": f"{type(error).__name__}: {error}"}
    receipt["plan_sha256"] = plan_sha
    receipt["commitment"] = digest(receipt)
    save(path, receipt)


def manifest(output):
    paths = [output / "plan.json", output / "PLAN.sha256", *sorted((output / "trials").glob("*.json"))]
    return "".join(f"{hash_file(path)}  {path.relative_to(output).as_posix()}\n" for path in paths)


def frozen(output):
    plan_path = output / "plan.json"
    plan_sha = hash_file(plan_path)
    if (output / "PLAN.sha256").read_text() != f"{plan_sha}  plan.json\n":
        raise ValueError("frozen plan commitment mismatch")
    plan = json.loads(plan_path.read_bytes())
    if (
        plan["run_id"] != output.name
        or plan["source_sha256"] != identity()
        or plan["protocol_sha256"] != hash_file(ROOT / "validation/protocol.md")
        or plan["python"] != platform.python_version()
        or plan["platform"] != platform.platform()
    ):
        raise ValueError("frozen run identity, source or environment mismatch")
    return plan, plan_sha


def run(output):
    plan, plan_sha = frozen(output)
    if (output / "SHA256SUMS").exists():
        if manifest(output) != (output / "SHA256SUMS").read_text():
            raise ValueError("sealed evidence manifest mismatch")
        if {path.name for path in (output / "trials").glob("*.json")} != {
            trial_name(trial) for trial in plan["trials"]
        }:
            raise ValueError("sealed allocation differs from planned allocation")
        return

    (output / "trials").mkdir(exist_ok=True)
    expected = {trial_name(trial) for trial in plan["trials"]}
    if any(path.name not in expected for path in (output / "trials").glob("*.json")):
        raise ValueError("unplanned checkpoint")
    deadline = perf_counter_ns() + plan["limits"]["attempt_wall_seconds"] * 10**9
    for trial in plan["trials"]:
        if perf_counter_ns() >= deadline:
            raise SystemExit("attempt time limit reached; resume with the frozen plan")
        checkpoint(output, trial, plan_sha)
    write(output / "SHA256SUMS", manifest(output).encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.action == "freeze":
        output.mkdir(parents=True, exist_ok=True)
        if any(output.iterdir()):
            parser.error("freeze requires an empty output directory")
        save(output / "plan.json", make_plan(output, args.smoke))
        write(output / "PLAN.sha256", f"{hash_file(output / 'plan.json')}  plan.json\n".encode())
    else:
        if args.smoke:
            parser.error("--smoke only applies when freezing")
        with (output / "plan.json").open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run(output)


if __name__ == "__main__":
    main()
