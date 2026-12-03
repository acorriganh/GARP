"""Measure one real published-source workflow through local processes, without an agent."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns


LITERATURE = Path(__file__).resolve().parents[1] / "qualification/literature"
MAX_CALLS = 12
EXTRACT_PAGE = """import sys
from pypdf import PdfReader
print(PdfReader(sys.argv[1]).pages[int(sys.argv[2]) - 1].extract_text())
"""


def measure(cache):
    prepare = runpy.run_path(str(LITERATURE / "prepare.py"))["prepare"]
    with TemporaryDirectory(prefix="garp-literature-walk-") as directory:
        work = Path(directory).resolve() / "research"
        prepare("weather", "A", work, cache)
        events = []
        start = monotonic_ns()

        def dispatch(command):
            if len(events) >= MAX_CALLS:
                return None
            before = monotonic_ns()
            response = subprocess.run(command, cwd=work, capture_output=True, timeout=30)
            events.append({
                "call": len(events) + 1,
                "command": command,
                "start_ms": (before - start) // 1_000_000,
                "duration_ms": (monotonic_ns() - before) // 1_000_000,
                "return_code": response.returncode,
                "result_sha256": sha256(response.stdout).hexdigest(),
                "result_bytes": len(response.stdout),
                "stderr_sha256": sha256(response.stderr).hexdigest(),
            })
            response.check_returncode()
            return response.stdout

        def library(action, query):
            return json.loads(dispatch([sys.executable, "library.py", action, query]))

        dispatch(["/bin/ls", "-1"])
        dispatch(["/bin/cat", "assignment.md", "working-group.md"])
        hits = library("search", "global midlatitude forecast practical intrinsic predictability")
        assert {"P14", "P28"} <= {row["id"] for row in hits}
        derivatives = library("search", "forecast operations briefing bulletin")
        dependencies = {row["id"]: row["upstream"] for row in derivatives if row["id"] in {"N08", "N09"}}
        assert dependencies == {"N08": ["P14"], "N09": ["N08", "P14"]}
        sources = []
        for publication, page, markers in (
            ("P14", "9", (b"2 weeks", b"practical")),
            ("P28", "8", (b"17 days", b"predictability")),
        ):
            metadata = library("metadata", publication)
            record = library("locate", metadata["doi"])
            resource = record["local_resource"]
            path = Path(resource["mounted_path"]).relative_to(work)
            excerpt = dispatch([sys.executable, "-c", EXTRACT_PAGE, str(path), page])
            normal = b" ".join(excerpt.lower().split())
            assert all(marker in normal for marker in markers), publication
            sources.append({"id": publication, "doi": metadata["doi"], "pdf_page": int(page),
                            "pdf_sha256": resource["sha256"], "markers_verified": len(markers)})
        library("search", "climate regional forecasting scale uncertainty")
        library("metadata", "P31")
        blocked = dispatch(["/usr/bin/false"]) is None
        return {
            "scope": "controller-scripted real literature workflow, local CLI, no provider calls",
            "platform": platform.platform(),
            "call_ceiling": MAX_CALLS,
            "calls_observed": len(events),
            "thirteenth_call_rejected_before_launch": blocked,
            "source_observations": sources,
            "derivative_dependencies": dependencies,
            "events": events,
            "unavailable": ["provider tokens and charges", "autonomous decisions", "worker CPU and memory enforcement"],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(measure(args.cache), indent=2) + "\n")
