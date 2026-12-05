"""Exercise installed GARP 0.2 with isolated native check outputs and CI status."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P04 = ROOT / "phase-ii/native"
TOOLKIT = ROOT / "toolkit"


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def run_cmd(command, cwd):
    start = perf_counter_ns()
    complete = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=30)
    return {"argv": [Path(command[0]).name, *map(str, command[1:])], "exit_code": complete.returncode,
            "wall_ns": perf_counter_ns()-start, "stdout": complete.stdout, "stderr": complete.stderr}


def demo(programme, source, pin, runner, dest):
    with TemporaryDirectory(prefix="garp-native-toolkit-") as directory:
        root = Path(directory).resolve()
        primary = root / "native-result.json"
        replay = root / "native-replay.json"
        shutil.copyfile(source[0], primary)
        shutil.copyfile(source[1], replay)
        trial, repeat = (json.loads(path.read_bytes()) for path in (primary, replay))
        baseline_started = perf_counter_ns()
        valid = (
            trial["exit_code"] == repeat["exit_code"] == 0
            and trial["data"] == repeat["data"] and all(trial["data"]["checks"].values())
        )
        cohort = {"verified": valid, "native_output_sha256": identity(primary), "native_replay_sha256": identity(replay)}
        baseline_elapsed = perf_counter_ns() - baseline_started
        if not valid:
            raise ValueError(f"{programme} native comparison incomplete")
        calls = []

        def command(*args, expected=0, json_result=True):
            result = run_cmd([str(runner), *args], root)
            calls.append(result)
            if result["exit_code"] != expected:
                save(dest, {"programme": programme, "commands": calls, "status": "FAILED"})
                raise ValueError(f"{programme} CLI {args}: {result['stderr']}")
            return json.loads(result["stdout"]) if json_result else result["stdout"]

        def add(kind, ID, data):
            save(root / "record.json", data)
            return command("add", kind, "record.json", "--id", ID)

        git_records = [run_cmd(["git", "init", "--quiet"], root)]
        git_records.append(run_cmd(["git", "add", "native-result.json", "native-replay.json"], root))
        git_records.append(run_cmd(["git", "ls-files", "-s"], root))
        if any(case["exit_code"] for case in git_records):
            raise ValueError(f"{programme} Git staging failed")
        command("init")
        scope = programme + "-bounded-P04-demo"
        add("protocol", "P1", {"scope": scope, "revision": "P04.1", "status": "approved",
                               "instrument_pin": pin, "authority_basis": "Director Phase III isolated demonstration"})
        add("risk", "RISK1", {"protocol": "P1", "tier": "T2", "rationale": "reversible isolated released baseline rehearsal"})
        add("authority", "OP", {"scope": scope, "role": "execution-operator", "principal": "local fixture operator",
                                "status": "active", "expires": "2099-12-01T00:00:00Z"})
        add("authority", "REV", {"scope": scope, "role": "release-reviewer", "principal": "local fixture reviewer",
                                 "status": "active", "expires": "2099-12-01T00:00:00Z"})
        add("attempt", "RUN1", {"protocol": "P1", "authority": "OP", "status": "passed",
                                "execution": "isolated native run and replay"})
        add("resource", "TIME1", {"attempt": "RUN1", "metric": "native wall", "unit": "ns",
                                   "value": str(trial["wall_ns"]), "basis": "measured"})
        save(root / "manifest.json", command("manifest", "native-result.json", "native-replay.json"))
        command("verify", "manifest.json")
        add("evidence", "E1", {"attempt": "RUN1", "manifest": "manifest.json",
                               "manifest_sha256": identity(root / "manifest.json"), "origin": f"same-host isolated Git export {pin}"})
        add("qualification", "Q1", {"scope": scope, "status": "qualified", "instrument": pin, "evidence": "E1",
                                    "basis": "mock local eligibility exercise with actual bounded native reference evidence"})
        add("claim", "C1", {"scope": scope, "protocol": "P1", "evidence": "E1", "qualification": "Q1", "authority": "REV",
                            "instrument": pin, "text": "Selected native workload matched its frozen local reference and replay."})
        eligible = command("release", "C1")
        save(root / "record.json", {"scope": scope, "severity": "material", "status": "open",
                                    "description": "Injected demo hold after clean local eligibility check"})
        deviation = command("add", "deviation", "record.json")
        held = command("release", "C1", expected=2)
        command("verify", "../manifest.json", expected=1, json_result=False)
        error_json = json.loads(calls[-1]["stderr"])
        summary = command("report")
        audit = command("audit")
        ledger = json.loads((root / ".garp/records.json").read_bytes())
        result = {
            "programme": programme, "pin": pin, "ordinary_result": cohort, "ordinary_check_ns": baseline_elapsed,
            "native_wall_ns": trial["wall_ns"], "native_replay_wall_ns": repeat["wall_ns"],
            "record_cli_total_ns": sum(item["wall_ns"] for item in calls),
            "record_cli_calls": len(calls), "record_and_manifest_bytes": sum(
                path.stat().st_size for path in (root / ".garp/records.json", root / "manifest.json")
            ),
            "eligible_clean": eligible, "held_after_deviation": held, "deviation": deviation,
            "error_json": error_json, "summary": summary, "audit": audit, "ledger": ledger,
            "commands": calls, "git_tracked_probe": git_records,
        }
        save(dest, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("garp", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        raise ValueError("use an empty evidence directory")
    native = args.output / "native"
    for action in ("freeze", "run"):
        result = run_cmd([sys.executable, str(P04 / "run.py"), action, str(native.resolve())], ROOT)
        save(args.output / f"native-{action}.json", result)
        if result["exit_code"]:
            raise ValueError(result["stderr"])
    plan = json.loads((native / "plan.json").read_bytes())
    for programme in plan["pins"]:
        pin = plan["pins"][programme]
        payloads = [native / f"{programme.lower()}-{pin['parameters'][0]}-{index}.json" for index in (1, 2)]
        demo(programme, payloads, pin["revision"], args.garp.resolve(), args.output / f"{programme.lower()}-toolkit.json")
    save(args.output / "candidate.json", {
        "qualification_sha256": identity(TOOLKIT / "qualification/FROZEN.sha256"),
        "integration_source_sha256": identity(Path(__file__)), "version": "0.2.0",
    })
    files = sorted(path for path in args.output.rglob("*") if path.is_file())
    (args.output / "SHA256SUMS").write_text("".join(
        f"{identity(file)}  {file.relative_to(args.output).as_posix()}\n" for file in files
    ))


if __name__ == "__main__":
    main()
