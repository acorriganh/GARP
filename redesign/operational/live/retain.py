"""Preserve local controller receipts without copying source PDFs or protected canary files."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil


FILES = {
    "admissions.jsonl", "events.jsonl", "inputs.json", "prompt.txt", "receipt.json",
    "scientific-memo.md", "stderr.txt", "tool-results.jsonl",
}
ROOT_FILES = {
    "outcome-key.json", "outcome-key-corrected.json", "masked-packet.txt",
    "masked-packet-corrected.txt", "calibration-1.txt", "calibration-2.txt",
    "reconciled-original.json", "reconciled-corrected.json", "calibration-result.json",
    "adjudication-packet.txt", "usage.json", "outcome-key-enrolled.json",
    "masked-packet-enrolled.txt", "reconciled-enrolled.json",
}
VAULT_FILES = {
    "slot-order.json", "commission.txt", "reference.txt", "reference-review.txt",
    "accepted-review.txt", "identities.json", "dispatch.json", "prepare-case.py",
    "enrolled-A/assignment.md", "enrolled-A/readings.csv", "enrolled-A/run-design.md",
    "enrolled-C/assignment.md", "enrolled-C/readings.csv", "enrolled-C/run-design.md",
    "enrolled-C/garp-research-aid.md",
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, mode=0o700, exist_ok=False)
    checksums = []
    for path in sorted(args.source.glob("*")):
        selected = [(child, Path(path.name) / child.name) for child in sorted(path.iterdir())
                    if child.is_file() and child.name in FILES] if path.is_dir() else (
                        [(path, Path(path.name))] if path.name in ROOT_FILES else [])
        if path.name == "enrollment-controller":
            selected = [(path / name, Path(path.name) / name) for name in sorted(VAULT_FILES)
                        if (path / name).is_file()]
        for original, relative in selected:
            target = args.destination / relative
            target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            shutil.copyfile(original, target)
            target.chmod(0o600)
            checksums.append(f"{sha256(target.read_bytes()).hexdigest()}  {relative.as_posix()}\n")
    checksum_file = args.destination / "SHA256SUMS"
    checksum_file.write_text("".join(checksums))
    checksum_file.chmod(0o600)
