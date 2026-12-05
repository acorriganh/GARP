"""Render positive boundary witnesses from IMP-002's embedded frozen IMP-001 archive."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = Path(__file__).resolve().parents[2] / "audit/AUD-003/custody/2026-12-03-imp-002-verification.zip"
BOUNDARIES = {
    "threshold-082-g-3": ("g82_feasible", "∅"),
    "pilot-034-h-upper": ("h34_feasible", "(primes 34)"),
    "threshold-125-h-4": ("h125_feasible", "(primes 125)"),
    "threshold-178-h-5": ("h178_feasible", "(primes 178)"),
    "threshold-200-g-4": ("g200_feasible", "∅"),
    "threshold-256-h-6": ("h256_feasible", "(primes 256)"),
}


def render():
    with ZipFile(ARCHIVE) as frozen:
        predecessor = frozen.read("reports/2026-12-03-imp-001-original.zip")
    with ZipFile(BytesIO(predecessor)) as frozen:
        decisions = frozen.read("evidence/imp-001/run-001/decisions.jsonl")
    rows = {item["id"]: item for item in map(json.loads, decisions.splitlines())}
    yield "import GarpFV.WindowWitness\n\nnamespace GarpFV.IMP002\n"
    yield f"-- Source member SHA-256: {sha256(decisions).hexdigest()}\n"
    for identifier, (name, pins) in BOUNDARIES.items():
        row = rows[identifier]
        assert row["status"] == "feasible"
        n, gap, witness = row["n"], row["gap"], row["witness"]
        yield f"""-- {identifier}
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem {name} : feasible {n} {gap} {pins} := by
  let values : List ℕ := {witness}
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel
"""
    yield "end GarpFV.IMP002\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = "\n".join(render())
    if args.check:
        if args.check.read_text() != text:
            raise SystemExit("threshold witness module differs from frozen source rendering")
    else:
        print(text, end="")
