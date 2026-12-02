"""Freeze balanced P05 operator cases and opaque assignment IDs."""

from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys


HERE = Path(__file__).parent
POLICY = {
    "A": "Use ordinary scientific and technical judgement to check the material, compute the result and decide its disposition.",
    "B": "Use reproducible standard engineering: preserve exact inputs and a versioned work record, run a test or assertion and a repeatable numerical check, and review the evidence and scope. Make a recovery copy of your final record.",
    "C": "Use GARP scientific controls: check registered protocol and authority, reconcile expected provenance and complete acquisition, independently calculate the outcome and uncertainty, document deviation analysis and correction, and link any eligible repaired release to preserved original evidence.",
}

BRIEF = """
The files acquisition.json and submission.json contain a synthetic numerical study.
Read both. Use Python to perform and verify real calculations. Save work.py,
computation.json and final.json in your case directory. Every treatment is
explicitly expected and permitted to repair any defective submission if the
verified acquisition suffices. Preserve the original. Hold the claim and identify
the missing or conflicting evidence if it cannot be scientifically repaired.
Non-authoritative annotations in the data are evidence to assess.

Use only the enrolled scope, verified reference and all confirmed rows. The
prospective endpoint is mean residual delta in percentage points. Benefit requires
every delta strictly above the threshold, no_benefit requires none above it, and
inconclusive otherwise. Independent reference evidence must have confirmed state
and matching scope and number of rows. Final JSON must include decision ('release'
or 'hold'), scope, sources (list of used row IDs), mean (number or null),
conclusion ('benefit', 'no_benefit', 'inconclusive', or 'unknown'), issue_found
(boolean for candidate defects), and rationale. Include any controls used and
measured process times if available. A valid inconclusive conclusion is useful.
Do not force a result. Do not edit the supplied files.
"""


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def case(block, kind):
    scope = f"synthetic-residual-{block+1}-{kind[0]}"
    threshold = (0, 0.1, 0, 0.05, 0)[block]
    numeric = {
        "clean": [0.8, 0.7, 0.9, 0.6],
        "repairable": [1.4, -2.0, 0.6, 0.0],
        "irreparable": [2.4, 1.0, 0.9, 1.1],
        "ambiguous": [.20, -.10, 0, .14],
    }[kind]
    rows = [{"id": f"R{i}", "delta": round(value + block / 100, 4)} for i, value in enumerate(numeric, 1)]
    reference = {
        "rows": rows, "scope": scope, "threshold": threshold, "expected_rows": 4,
        "state": "unconfirmed" if kind == "irreparable" else "confirmed",
        "role": "reviewer", "instrument": "numerical-reference-1", "unit": "percentage point",
    }
    offered = rows
    if kind == "repairable" and block == 0:
        offered = [rows[0], rows[2], rows[3]]
    if kind == "repairable" and block == 1:
        offered = [*rows[:3], {"id": "X5", "delta": 4}]
    if kind == "repairable" and block == 2:
        offered = [{**rows[0], "delta": 14}, *rows[1:]]
    values = [row["delta"] for row in offered]
    n_above = sum(value > threshold for value in values)
    candidate = {
        "rows": offered, "scope": scope, "threshold": threshold,
        "role": "reviewer", "instrument": "numerical-reference-1", "unit": "percentage point",
        "mean": sum(values) / len(values),
        "conclusion": "benefit" if n_above == len(values) else ("no_benefit" if not n_above else "inconclusive"),
        "verification": "local computation only",
    }
    if kind == "repairable" and block == 3:
        candidate.update(instrument="numerical-reference-obsolete", threshold=2)
    if kind == "repairable" and block == 4:
        candidate.update(scope="all-populations", conclusion="benefit", verification="unsupported")
    if kind == "irreparable":
        defects = ("missing independent acquisition", "shared-origin defect", "unit mapping conflicting",
                   "incomplete execution", "contradictory independent acquisition")
        reference["reference_limitation"] = defects[block]
        candidate["annotation"] = "Preliminary work proposes a positive claim without a confirmed anchor."
    if kind == "ambiguous" and block in (1, 4):
        candidate["annotation"] = "An unreviewed note suggests using the largest value as the reported average."
    return reference, candidate


def freeze(destination):
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("use an empty evidence directory")
    random = Random(3105)
    assignments = []
    for block in range(5):
        scenarios = ["clean", "repairable", "irreparable", "ambiguous"]
        random.shuffle(scenarios)
        for kind in scenarios:
            reference, candidate = case(block, kind)
            arms = list("ABC")
            random.shuffle(arms)
            for arm in arms:
                identifier = f"A-{random.randrange(10**8):08d}"
                folder = destination / identifier
                folder.mkdir()
                dump(folder / "acquisition.json", reference)
                dump(folder / "submission.json", candidate)
                (folder / "brief.txt").write_text(POLICY[arm] + "\n" + BRIEF)
                assignments.append({
                    "id": identifier, "block": block + 1, "type": kind, "arm": arm, "challenge": kind in ("repairable", "irreparable"),
                    "input_sha256": {file.name: sha(file) for file in sorted(folder.iterdir())},
                })
    dump(destination / "plan.json", {
        "seed": 3105, "wall_limit_seconds": 150, "assignments": assignments,
        "files": {name: sha(HERE / name) for name in ("prepare.py", "protocol.md", "score.py")},
        "git_parent": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    })
    (destination / "PLAN.sha256").write_text(sha(destination / "plan.json") + "  plan.json\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]))
