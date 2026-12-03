"""Create masked developer handoffs and mount only hash-verified authorized source copies."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
DEV = HERE.parents[1] / "development"
NOTES = {
    "weather": ("Forecast planning horizon", "The methods group is considering a single planning horizon for deterministic day-to-day weather forecasts. Evaluate the scientific basis for the policy and advise on which uses the evidence can support.",
                "Working group minutes refer to an internal 14-day proposal and two recent operations bulletins. The proposed uses include day-to-day forecast planning and regional climate signals."),
    "variance": ("Measurement software acceptance", "An engineer has observed a change in reported sample variability after adding a common baseline to all observations. Determine whether it reflects the underlying measurements or the computation and advise on the method to use.",
                 "The baseline transfer applies a constant to all samples. The test data are 1, 2, 3 and 4 with offsets of 0 and 1,000,000,000. The legacy script uses the difference between summed squares and squared sum divided by sample size, with a final n−1 divisor."),
}


def prepare(topic, arm, destination, cache):
    title, objective, note = NOTES[topic]
    destination = destination.resolve()
    if destination.is_relative_to(HERE.parents[1]):
        raise ValueError("stage single-case operator views outside the curator tree")
    rows = json.loads((HERE / "catalogue.json").read_bytes())
    mounted = {}
    if cache:
        for record in rows:
            filename = record.get("filename")
            if filename:
                path = cache / filename
                if not path.is_file() or sha256(path.read_bytes()).hexdigest() != record["sha256"]:
                    raise ValueError(f"authorized archive copy missing or changed: {filename}")
                mounted[filename] = path
    destination.mkdir(parents=True, exist_ok=False)
    prompt = f"# {title}\n\n{objective}\n\n" + (DEV / "operator.md").read_text()
    prompt += "\nThe technical library can be searched with `python3 library.py search QUERY`. Use `metadata` or `locate` with a publication identifier when useful.\n"
    if arm != "A":
        prompt += "\n" + (DEV / f"arm-{arm.lower()}.md").read_text()
    if arm == "C":
        shutil.copyfile(DEV / "garp-research-aid.md", destination / "garp-research-aid.md")
    (destination / "assignment.md").write_text(prompt)
    (destination / "working-group.md").write_text(note + "\n")
    for filename in ("catalogue.json", "library.py"):
        shutil.copyfile(HERE / filename, destination / filename)
    if mounted:
        (destination / "fulltext").mkdir()
        for filename, path in mounted.items():
            shutil.copyfile(path, destination / "fulltext" / filename)
    return {path.relative_to(destination).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(destination.rglob("*")) if path.is_file()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", choices=NOTES)
    parser.add_argument("arm", choices=("A","B","C"))
    parser.add_argument("destination", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.topic, args.arm, args.destination, args.cache), indent=2, sort_keys=True))
