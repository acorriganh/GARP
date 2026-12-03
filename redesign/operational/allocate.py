"""Generate a private, pre-outcome A/C allocation and print only its digest."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from random import SystemRandom
import re


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DEVELOPMENT = HERE.parent / "development"
SLOTS = (
    "literature", "preliminary", "transfer-control", "experimental-unit",
    "instrument", "instrument-control", "recovery",
)
COMMITMENTS = ("commission_sha256", "evidence_manifest_sha256", "reference_card_sha256")
DIGEST = re.compile(r"[0-9a-f]{64}")
CASE_ID = re.compile(r"F01-[0-9a-f]{16}")


def private_path(path):
    resolved = path.resolve()
    if resolved.is_relative_to(REPO) or resolved.parent.stat().st_mode & 0o077:
        raise ValueError("use a controller-private directory outside the shared repository")
    return resolved


def allocation(cases):
    if set(cases) != set(SLOTS):
        raise ValueError("one fresh case per approved slot required")
    identities = set()
    for case in cases.values():
        identity = case.get("case_id", "")
        if not CASE_ID.fullmatch(identity) or identity in identities:
            raise ValueError("unique opaque F01 case IDs required")
        identities.add(identity)
        if set(case) != {"case_id", *COMMITMENTS} or any(not DIGEST.fullmatch(case[key]) for key in COMMITMENTS):
            raise ValueError("every case requires exact commission, evidence and reference commitments")

    random = SystemRandom()
    slots = list(SLOTS)
    random.shuffle(slots)
    first_arms = ["A"] * 3 + ["C"] * 3 + [random.choice("AC")]
    random.shuffle(first_arms)
    sessions = []
    for slot, first in zip(slots, first_arms):
        second = "C" if first == "A" else "A"
        for arm in (first, second):
            sessions.append({"ordinal": len(sessions) + 1, "slot": slot, "arm": arm, **cases[slot]})
    templates = ("operator.md", "arm-c.md", "garp-research-aid.md")
    return {
        "cohort": "GARP-VAL-001-F01",
        "status": "private proposed allocation, pending approval",
        "treatment_templates": {
            name: sha256((DEVELOPMENT / name).read_bytes()).hexdigest() for name in templates
        },
        "sessions": sessions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("private_plan", type=Path)
    args = parser.parse_args()
    source = private_path(args.cases)
    if source.stat().st_mode & 0o077:
        parser.error("case manifest must have owner-only permissions")
    plan = allocation(json.loads(source.read_text()))
    output = private_path(args.private_plan)
    encoded = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as file:
        file.write(encoded)
    print(sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
