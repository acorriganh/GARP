"""Extract and verify exact archived operator instructions by historical arm."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COHORTS = {
    "P03": "phase-ii/agent/evidence",
    "P05-01": "phase-iii/p05/evidence",
    "P05-02": "phase-iii/p05/continuation-evidence",
}


def collect():
    lines = ["# Historical operator instructions", "",
             "The fenced text is reproduced from the exact committed brief bytes. "
             "Each arm file has its own SHA-256. All archived per-assignment input digests agreed. "
             "Allocation counts include prepared and refused cells. Consult the original study for actual session counts.", ""]
    index = {}
    for cohort, directory in COHORTS.items():
        plan = json.loads((ROOT / directory / "plan.json").read_bytes())
        by_arm = defaultdict(list)
        for row in plan["assignments"]:
            source = ROOT / directory / row["id"] / "brief.txt"
            brief = source.read_bytes()
            digest = sha256(brief).hexdigest()
            if digest != row["input_sha256"]["brief.txt"]:
                raise ValueError(f"unverified brief: {source}")
            by_arm[row["arm"]].append((source, brief, digest))
        lines.extend([f"## {cohort}", ""])
        for arm, records in sorted(by_arm.items()):
            representative, text, digest = records[0]
            if any(other != text for _, other, _ in records):
                raise ValueError(f"briefs differ in {cohort} {arm}")
            filename = f"{cohort}-{arm}.txt"
            (HERE / filename).write_bytes(text)
            lines.extend([f"### Arm {arm}", "",
                          f"{len(records)} allocated copies, SHA-256 `{digest}`. [Exact bytes]({filename})", "",
                          "```text", text.decode().removesuffix("\n"), "```", ""])
            index[f"{cohort}-{arm}"] = {"copies": len(records), "sha256": digest,
                                         "representative": representative.relative_to(ROOT).as_posix()}
    (HERE / "briefs.md").write_text("\n".join(lines))
    (HERE / "index.json").write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    collect()
