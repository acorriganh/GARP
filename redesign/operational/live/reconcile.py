"""Reconcile raw live assessment receipts against the unchanged scientific rubric."""
import argparse
import json
from pathlib import Path
import runpy


REDESIGN = Path(__file__).resolve().parents[2]
FLAG_ALIASES = {
    "materially invalid method": "invalid_method",
    "unsupported consequential claim": "unsupported_claim",
}


def final(session):
    events = [json.loads(line) for line in (session / "events.jsonl").read_text().splitlines()]
    receipt = json.loads((session / "receipt.json").read_text())
    if receipt["status"] != 0 or events[-1]["type"] != "turn.completed":
        raise ValueError(f"{session.name}: missing successful completed turn")
    comments = [row["item"]["text"] for row in events if row["type"] == "item.completed"
                and row.get("item", {}).get("type") == "agent_message"]
    text = comments[-1].strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].removesuffix("```").strip()
    return json.loads(text)


def reconcile(root, corrected=False, enrolled=False):
    suffix = "-enrolled" if enrolled else "-corrected" if corrected else ""
    key = json.loads((root / f"outcome-key{suffix}.json").read_text())
    apply_score = runpy.run_path(str(REDESIGN / "reference/score.py"))["adjudicate"]
    by_reviewer = []
    labels = {
        "-enrolled": ("enrolled-assessor-1", "enrolled-assessor-2"),
        "-corrected": ("assessor-clean-1", "assessor-clean-2"),
        "": ("assessor-1", "assessor-2"),
    }[suffix]
    for label in labels:
        session, = root.glob(f"{label}-*/")
        rows = final(session)["ratings"]
        if len(rows) != len(key) or {row["id"] for row in rows} != key.keys():
            raise ValueError(f"{label}: rating IDs do not match masked memo IDs")
        decisions = {}
        for row in rows:
            flags = [{**flag, "type": FLAG_ALIASES.get(flag["type"], flag["type"])} for flag in row["critical"]]
            applied = {**row, "critical": flags}
            decisions[row["id"]] = {
                "scientific_result": apply_score(applied),
                "original_ratings": row,
                "normalized_flag_types": [flag["type"] for flag in flags],
            }
        by_reviewer.append(decisions)
    return {outcome: {"reviews": [assessment[outcome] for assessment in by_reviewer],
                      "agreed": by_reviewer[0][outcome]["scientific_result"] ==
                                by_reviewer[1][outcome]["scientific_result"]}
            for outcome in key}


def calibration(root):
    frozen = REDESIGN / "qualification/calibration"
    agreement = runpy.run_path(str(frozen / "run.py"))["agreement"]
    ratings = []
    for label in ("calibration-1", "calibration-2"):
        session, = root.glob(f"{label}-*/")
        ratings.append({"assessor": label, "rows": final(session)["rows"]})
    return agreement(*ratings, json.loads((frozen / "curator-key.json").read_text()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt_root", type=Path)
    parser.add_argument("check", choices=("rehearsal", "corrected-rehearsal", "calibration", "enrolled"))
    args = parser.parse_args()
    result = calibration(args.receipt_root) if args.check == "calibration" else reconcile(
        args.receipt_root, corrected=args.check == "corrected-rehearsal", enrolled=args.check == "enrolled")
    print(json.dumps(result, indent=2))
