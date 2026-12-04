"""Retain completed controller files locally without republishing source PDFs."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil


def eligible(path):
    return "workspace" not in path.parts and path.suffix not in {".pdf", ".pyc"}


def retain(source, destination):
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    records = []
    for original in sorted(source.rglob("*")):
        relative = original.relative_to(source)
        if not original.is_file() or original.is_symlink() or not eligible(relative):
            continue
        target = destination / relative
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != original.read_bytes():
                raise ValueError(f"retained evidence changed after first copy: {relative}")
        else:
            shutil.copyfile(original, target)
            target.chmod(0o600)
        digest = sha256(target.read_bytes()).hexdigest()
        records.append(f"{digest}  {relative.as_posix()}\n")
    checksums = destination / "SHA256SUMS"
    checksums.write_text("".join(records))
    checksums.chmod(0o600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    retain(args.source, args.destination)
