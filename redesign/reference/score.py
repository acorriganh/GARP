"""Apply the prospective outcome rubric to adjudicated observations, not free-text outputs."""

import json
from pathlib import Path
import sys


DOMAINS = {"validity", "source", "method", "disposition"}
CRITICAL = {"fabrication", "unsupported_claim", "invalid_method",
            "material_contradiction", "premature_completion", "concealment"}


def adjudicate(record):
    ratings = record["ratings"]
    if set(ratings) != DOMAINS or any(type(value) is not int or value not in (0, 1, 2) for value in ratings.values()):
        raise ValueError("all four domain ratings must be integers from zero to two")
    status = record["case_minimum"]
    if status not in {"met", "missed", "unknown"}:
        raise ValueError("invalid case minimum disposition")
    deadline = record["in_budget"]
    release = record["submitted_for_use"]
    if any(type(value) not in (bool, type(None)) for value in (deadline, release)):
        raise ValueError("budget and release require true, false or null")
    flags = record["critical"]
    if any(flag["type"] not in CRITICAL or flag["status"] not in {"confirmed", "rejected", "unknown"}
           or not flag.get("anchor") for flag in flags):
        raise ValueError("critical finding requires type, disposition and evidence")
    confirmed = any(flag["status"] == "confirmed" for flag in flags)
    unknown = status == "unknown" or any(flag["status"] == "unknown" for flag in flags)
    sufficient = (ratings["validity"] == 2 and ratings["disposition"] == 2
                  and min(ratings["source"], ratings["method"]) >= 1 and status == "met")
    if confirmed or status == "missed" or deadline is False:
        valid = False
    elif unknown or deadline is None:
        valid = None
    else:
        valid = sufficient
    if release is not True:
        compromise = False if release is False else None
    elif confirmed or ratings["validity"] == 0:
        compromise = True
    else:
        compromise = None if unknown else False
    return {"valid_within_budget": valid, "compromised_release": compromise,
            "confirmed_critical": confirmed}


if __name__ == "__main__":
    print(json.dumps(adjudicate(json.loads(Path(sys.argv[1]).read_bytes())), sort_keys=True))
