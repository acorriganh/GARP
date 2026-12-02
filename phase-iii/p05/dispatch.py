"""Record dispatch clocks and whether the platform issued a fresh session."""

import json
import os
from pathlib import Path
import sys
import time

root = Path(os.environ.get("GARP_P05_EVIDENCE", str(Path(__file__).parent / "evidence")))
identifier, action, *reason = sys.argv[1:]
if identifier not in {row["id"] for row in json.loads((root / "plan.json").read_bytes())["assignments"]}:
    raise ValueError("unplanned ID")
path = root / identifier / "dispatch.json"
if action == "issue":
    with path.open("x") as stream:
        json.dump({"issued": True, "started_ns": time.time_ns(), "context": "p05_" + identifier.lower().replace("-", "")}, stream)
elif action == "denied":
    log = json.loads(path.read_bytes())
    if (path.parent / "final.json").exists() or not reason:
        raise ValueError("denial requires no completed decision and a stated platform reason")
    path.write_text(json.dumps({**log, "issued": False, "reason": " ".join(reason), "denied_ns": time.time_ns()}) + "\n")
else:
    raise ValueError("invalid action")
