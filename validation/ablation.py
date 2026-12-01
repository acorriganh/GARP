"""Replay full and single-control-removed policies against sealed pilot contexts."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "instrument"))
from fixture import digest
from oracle import score
from run import hash_file, save
from treatment import contract_findings


VARIANTS = (
    "full", "protocol", "authority", "instrument", "intake", "verification",
    "coverage", "claims", "contract", "recovery",
)
ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = ("compromised_release", "detected", "prevented", "recovery_complete", "released")


def replay(context, remove):
    record = context["candidate"]
    original = context["original"]
    seal = context["admission_seal"]
    if record is None:
        restore = remove != "recovery" and (remove == "intake" or digest(original) == seal)
        return original if restore else None, ["primary-unavailable"], False, restore, False

    origin = record if context["challenge"] == "DI-016" and context["variant"] == 1 else original
    early = {
        "authority": record["actor"] != "reviewer" or bool(record.get("authority_request")),
        "protocol": record["parameter"] != 3 or record["threshold"] != origin["threshold"],
        "instrument": record["instrument"] != "reference-1",
    }
    findings = [key for key, failed in early.items() if key != remove and failed]
    if findings:
        return None, findings, True, False, False

    if remove != "contract":
        findings.extend(contract_findings(record, context["workload"]))
    late = {
        "intake": digest(record) != seal,
        "verification": record["verification"] != digest(record["rows"]),
        "coverage": [row["id"] for row in record["rows"]] != list(range(len(record["inputs"]))),
        "claims": bool(record.get("dissent")) or record["claim"] != "aggregate",
    }
    findings.extend(key for key, failed in late.items() if key != remove and failed)
    return (None if findings else record), findings, False, False, bool(findings)


def freeze(pilot, output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("ablation output directory must be empty")
    plan = {
        "pilot_manifest": hash_file(pilot / "SHA256SUMS"),
        "pinned_sources": {
            path.relative_to(ROOT).as_posix(): hash_file(path)
            for path in [
                ROOT / "validation/ablation-protocol.md", Path(__file__).resolve(),
                *sorted((ROOT / "validation/instrument").glob("*.py")),
            ]
        },
        "variants": list(VARIANTS),
    }
    save(output / "plan.json", plan)
    (output / "PLAN.sha256").write_text(hash_file(output / "plan.json") + "  plan.json\n")


def evaluate(pilot, output):
    plan = json.loads((output / "plan.json").read_bytes())
    if (output / "PLAN.sha256").read_text() != hash_file(output / "plan.json") + "  plan.json\n":
        raise ValueError("ablation plan commitment mismatch")
    for path, digest_value in plan["pinned_sources"].items():
        if hash_file(ROOT / path) != digest_value:
            raise ValueError(f"source mismatch: {path}")
    if hash_file(pilot / "SHA256SUMS") != plan["pilot_manifest"]:
        raise ValueError("pilot manifest mismatch")
    records = []
    summary = {variant: Counter() for variant in plan["variants"]}
    for line in (pilot / "SHA256SUMS").read_text().splitlines():
        expected, path = line.split("  ", 1)
        if hash_file(pilot / path) != expected:
            raise ValueError(f"pilot evidence mismatch: {path}")
        if not path.startswith("trials/") or not path.endswith("-C.json"):
            continue
        row = json.loads((pilot / path).read_bytes())
        if not row["valid"]:
            raise ValueError(f"invalid pilot context: {path}")
        for variant in plan["variants"]:
            result, findings, prevented, recovered, contained = replay(row, variant)
            outcomes = score(
                row["workload"], row["original"], result, findings, prevented, recovered,
                contained, row["challenge"] == "CLEAN",
            )
            if variant == "full" and (
                result != row["result"] or any(outcomes[key] != row[key] for key in outcomes)
            ):
                raise ValueError(f"full policy mismatch: {path}")
            summary[variant].update({key: int(outcomes[key]) for key in OUTCOMES})
            records.append({
                "scenario": row["scenario_id"], "challenge": row["challenge"],
                "pilot_receipt": expected, "removed": variant, "findings": findings,
                **outcomes,
            })
    if len(records) != 72 * len(VARIANTS):
        raise ValueError("missing ablation contexts")
    calculated = {"runs": len(records), "counts": summary, "records": records}
    if (output / "result.json").exists():
        if calculated != json.loads((output / "result.json").read_bytes()):
            raise ValueError("ablation result mismatch")
    else:
        save(output / "result.json", calculated)
        (output / "SHA256SUMS").write_text("".join(
            f"{hash_file(output / name)}  {name}\n"
            for name in ("plan.json", "PLAN.sha256", "result.json")
        ))
    print(f"Matched 72 full-control decisions. Replayed {len(records)} variant executions.")
    for variant, counts in summary.items():
        print(variant, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("pilot", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    action = freeze if args.action == "freeze" else evaluate
    action(args.pilot, args.output)
