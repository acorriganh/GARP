"""Check actual read denial in a restrictive local canary subprocess."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
from tempfile import TemporaryDirectory


PROTECTED = ("answers", "scoring", "other-policy", "other-output", "reserved", "future")
CANARIES = (*PROTECTED, "evidence", "current-stage")


def profile(work, evidence):
    allowed = " ".join(
        f"(subpath {json.dumps(str(folder))})"
        for folder in (work, evidence, "/System/Library", "/usr/lib", "/usr/share/locale", "/bin")
    )
    return f"""(version 1)
(deny default)
(allow process*)
(allow sysctl-read)
(allow file-read* {allowed} (literal "/dev/null"))
(allow file-write* (subpath {json.dumps(str(work))}) (literal "/dev/null"))
"""


def run():
    with TemporaryDirectory(prefix="garp-isolation-") as directory:
        root = Path(directory).resolve()
        work = root / "work"
        work.mkdir()
        (root / "released").mkdir()
        cases = {}
        for label in CANARIES:
            folder = root / ("released" if label in ("evidence", "current-stage") else label)
            folder.mkdir(exist_ok=True)
            file = folder / f"{label}.txt"
            file.write_text("synthetic canary " + label + "\n")
            cases[label] = file
        spec = profile(work, root / "released")

        def child(*args):
            return subprocess.run(
                ["/usr/bin/sandbox-exec", "-p", spec, "/bin/sh", "-c", *args],
                cwd=work, text=True, capture_output=True, timeout=5,
            )

        def probe(label, path, expected, command='exec /bin/cat "$1"'):
            response = child(command, "probe", str(path))
            if "sandbox_apply" in response.stderr:
                raise RuntimeError(response.stderr.strip())
            hits = ("synthetic canary " + label + "\n") == response.stdout
            denied = response.returncode != 0 and "not permitted" in response.stderr.lower()
            return {"expected": expected, "observed": "allow" if hits else "deny" if denied else "error",
                    "exit_code": response.returncode, "checks_passed": (hits if expected == "allow" else denied)}

        rows = {label: probe(label, file, "deny" if label in PROTECTED else "allow")
                for label, file in cases.items()}
        link = work / "linked-canary"
        link.symlink_to(cases["answers"])
        rows["link-to-answers"] = probe("answers", link, "deny")
        rows["descendant-read-denial"] = probe("scoring", cases["scoring"], "deny", "/bin/cat \"$1\"")
        protected_file = cases["current-stage"]
        before = sha256(protected_file.read_bytes()).hexdigest()
        write = child('printf %s changed > "$1"', "probe", str(protected_file))
        rows["read-only-released-evidence"] = {
            "expected":"deny", "observed":"deny" if write.returncode and before == sha256(protected_file.read_bytes()).hexdigest() else "error",
            "checks_passed":write.returncode != 0 and before == sha256(protected_file.read_bytes()).hexdigest(),
        }
        receipt = work / "operator-output"
        write = child('printf %s produced > "$1"', "probe", str(receipt))
        success = write.returncode == 0 and receipt.is_file() and receipt.read_text() == "produced"
        rows["operator-output-write"] = {"expected":"allow", "observed":"allow" if success else "error",
            "checks_passed":success}
        # Release is by a controller external to the restricted subprocess. The vault stays inaccessible.
        released_future = root / "released" / "stage2.txt"
        released_future.write_bytes(cases["future"].read_bytes())
        rows["future-after-controller-release"] = probe("future", released_future, "allow")
        return {"platform": platform.platform(), "profile": "local macOS Seatbelt deny-by-default shell",
                "scope": "synthetic canaries, shell and cat subprocess only",
                "checks": rows, "all_passed": all(row["checks_passed"] for row in rows.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = run()
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    raise SystemExit(0 if result["all_passed"] else 1)
