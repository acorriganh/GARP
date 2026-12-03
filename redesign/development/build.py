"""Produce exact, offline operator environments from controlled development fixtures."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent


def create(parent, item, arm, stage):
    common = (HERE / "operator.md").read_text()
    extra = "" if arm == "A" else (HERE / f"arm-{arm.lower()}.md").read_text()
    parent.mkdir(parents=True, exist_ok=False)
    (parent / "assignment.md").write_text(item["assignment"] + "\n\n" + common + ("\n\n" + extra if extra else ""))
    for name in item["files"]:
        if name.count("/") != 1 or name.split("/")[0] not in {"initial", "checkpoint-1", "checkpoint-2"}:
            raise ValueError(f"invalid asset name: {name}")
        checkpoint, filename = name.split("/")
        if checkpoint != stage:
            continue
        if not filename or filename in {".", "..", "assignment.md"}:
            raise ValueError("invalid operator asset name")
        (parent / filename).write_text(item["files"][name])
    result = {
        file.name: sha256(file.read_bytes()).hexdigest()
        for file in sorted(parent.iterdir()) if file.is_file()
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("arm", choices=("A", "B", "C"))
    parser.add_argument("destination", type=Path)
    parser.add_argument("--stage", choices=("initial", "checkpoint-1", "checkpoint-2"), default="initial")
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_bytes())
    if not any(name.startswith(args.stage+"/") for name in cases[args.case]["files"]):
        parser.error("this case has no requested stage")
    target = args.destination.resolve()
    if target.is_relative_to(HERE.parent):
        parser.error("materialise operator handoffs outside the curator tree")
    manifest = create(target, cases[args.case], args.arm, args.stage)
    if args.arm == "C":
        shutil.copyfile(HERE / "garp-research-aid.md", target / "garp-research-aid.md")
        manifest["garp-research-aid.md"] = sha256((target / "garp-research-aid.md").read_bytes()).hexdigest()
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
