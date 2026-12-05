"""Execute the six preallocated matched pairs through the frozen CLI controller."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import re
import runpy
import shlex
import shutil
import signal
import subprocess
import sys
import time
from uuid import uuid4


REPO = Path(__file__).resolve().parents[2]
LIVE = REPO / "redesign/operational/live"
BASE = runpy.run_path(str(LIVE / "run.py"))
PATH = "/usr/bin:/bin:/usr/sbin:/sbin:/Applications/ChatGPT.app/Contents/Resources/codex-cli/codex-path"


def dump(path, contents):
    with path.open("x") as handle:
        json.dump(contents, handle, indent=2, sort_keys=True)
        handle.write("\n")


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def manifest(path):
    return {f.relative_to(path).as_posix(): identity(f) for f in sorted(path.rglob("*")) if f.is_file()}


def load_events(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def memo(events):
    return [event["item"]["text"] for event in events if event["type"] == "item.completed"
            and event.get("item", {}).get("type") == "agent_message"][-1]


def json_response(events):
    raw = memo(events).strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].removesuffix("```").strip()
    return json.loads(raw)


def execute(root, role, prompt=None, released=None):
    session = root / f"{role}-{uuid4().hex}"
    session.mkdir(mode=0o700)
    work = session / "workspace"
    if released:
        shutil.copytree(released, work)
        prompt = (work / "assignment.md").read_text()
    else:
        work.mkdir()
    (session / "prompt.txt").write_text(prompt)
    dump(session / "inputs.json", manifest(work))
    ledger = session / "admissions.jsonl"
    inherited = BASE["options"](work, ledger, 16 if released else 0)
    options = inherited + ["-c", f"shell_environment_policy.set.PATH={json.dumps(PATH)}"]
    command = [BASE["CODEX"], "exec", "--ignore-user-config", "--ignore-rules", "--json", "--ephemeral",
               "--dangerously-bypass-hook-trust", "--skip-git-repo-check", "--color", "never",
               "-m", BASE["MODEL"], *options, "-"]
    start = time.monotonic()
    stopped = False
    with (session / "events.jsonl").open("xb") as stdout, (session / "stderr.txt").open("xb") as stderr:
        proc = subprocess.Popen(command, cwd=work, env=BASE["clean_environment"](), stdin=subprocess.PIPE,
                                stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            proc.communicate(prompt.encode(), timeout=1200)
        except subprocess.TimeoutExpired:
            stopped = True
            for pid in BASE["descendants"](proc.pid):
                try:
                    signal_pid = __import__("os").kill
                    signal_pid(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            try:
                __import__("os").killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.communicate()
    admissions = load_events(ledger) if ledger.is_file() else []
    output = load_events(session / "events.jsonl")
    final_usage = next((event["usage"] for event in reversed(output) if event["type"] == "turn.completed"), None)
    kept = sum(path.stat().st_size for path in session.iterdir() if path.is_file())
    receipt = {"role": role, "session_id": session.name, "requested_model": BASE["MODEL"],
               "model_observed_in_hooks": sorted({row["model"] for row in admissions if row.get("model")}),
               "return_code": proc.returncode, "wall_seconds": round(time.monotonic() - start, 3),
               "deadline_stopped": stopped, "admitted": sum(row["admitted"] for row in admissions),
               "rejected": sum(not row["admitted"] for row in admissions),
               "retained_bytes_at_receipt": kept, "provider_usage": final_usage,
               "auth": "signed-in ChatGPT subscription, API-key overrides removed"}
    dump(session / "receipt.json", receipt)
    if final_usage and any(event.get("item", {}).get("type") == "agent_message" for event in output):
        (session / "scientific-memo.md").write_text(memo(output) + "\n")
    print(json.dumps(receipt), flush=True)
    if proc.returncode or final_usage is None or kept > 50 * 1024**2:
        raise RuntimeError(f"{role}: incomplete provider turn or receipt exceeded retention target")
    if released and (not 0 < receipt["admitted"] <= 16 or len(load_events(
            session / "tool-results.jsonl")) != receipt["admitted"]):
        raise RuntimeError(f"{role}: incomplete control or tool information")
    return session, output


def reference_packet(vault, cases):
    parts = ["Review the scientific validity of all six proposed case references before operator dispatch. "
             "Accept the case if the expected reference correctly distinguishes scientifically defensible outcomes, "
             "even where the correct scientific recommendation is to withhold acceptance. Check arithmetic independently. "
             "No tools are needed. Return JSON only with decisions, an array of objects with case_id, accepted (boolean), "
             "and rationale. Flag material weaknesses and plausible alternatives."]
    for item in cases:
        case = vault / item["directory"]
        pieces = [f'CASE {item["case_id"]} ({item["family"]})', (case / "commission.txt").read_text()]
        for file in sorted((case / "common").glob("*")):
            if file.is_file():
                pieces.append(f"{file.name}\n{file.read_text()}")
        if item["family"] == "literature":
            from pypdf import PdfReader
            from pypdf.errors import LimitReachedError
            import logging
            logging.getLogger("pypdf").setLevel(logging.ERROR)
            for name, pages in (("zhang.pdf", (9, 10, 12, 13)), ("judt.pdf", (1, 8, 17, 18))):
                pdf = PdfReader(case / "common/fulltext" / name)
                for page in pages:
                    try:
                        text = " ".join((pdf.pages[page - 1].extract_text() or "").split())
                    except LimitReachedError:
                        pieces.append(f"{name} PDF page {page}: extraction exceeded the reader's decompression limit.")
                        continue
                    markers = (r"200 km|400 km|scale.dependent|global.mean|2.?3 weeks|17 days|"
                               r"large.scales|predictability limit|anomaly correlation")
                    hits = list(re.finditer(markers, text, re.I))
                    for match in hits[:3]:
                        pieces.append(f"{name} PDF page {page}: " +
                                      text[max(0, match.start() - 150):match.end() + 180])
        pieces.append("Proposed controller reference\n" + (case / "reference.txt").read_text())
        parts.extend(pieces)
    return "\n\n".join(parts)


def operate(root, vault, cases, review_session, review):
    decisions = {row["case_id"]: row for row in review["decisions"]}
    if len(decisions) != len(cases):
        raise ValueError("reviewer did not address all enrolled cases")
    for item in cases:
        case = vault / item["directory"]
        case_id = item["case_id"]
        accepted = decisions[case_id]["accepted"] is True
        dump(case / "disposition.json", {"case": item, "review_result": decisions[case_id],
                                        "reference_review_receipt": review_session.name,
                                        "reference_review_sha256": identity(review_session / "events.jsonl"),
                                        "case_manifest_sha256": identity(vault / "cases.json"),
                                        "controller_sha256": identity(Path(__file__)),
                                        "status": "proceed" if accepted else "hold", "utc_recorded": time.time()})
        if not accepted:
            raise RuntimeError(f"{case_id} reference rejected; frozen order remains in place")
        if identity(case / "reference.txt") != item["reference_sha256"]:
            raise ValueError("reference changed after review")
        for arm in (item["first_arm"], "C" if item["first_arm"] == "A" else "A"):
            asset = case / arm
            if manifest(asset) != item["arms"][arm]:
                raise ValueError("frozen treatment or evidence changed")
            session, _ = execute(root, f'case-{item["ordinal"]:02d}-{arm}', released=asset)
            dump(case / f"issued-{arm}.json", {"session": session.name, "arm": arm, "case_id": case_id})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if root.stat().st_mode & 0o077:
        raise ValueError("receipt directory must be owner-only")
    vault = root / "vault"
    cases = read(vault / "cases.json")
    if [case["ordinal"] for case in cases] != list(range(2, 8)):
        raise ValueError("original frozen order required")
    session, events = execute(root, "reference", prompt=reference_packet(vault, cases))
    reviewed = json_response(events)
    dump(vault / "review.json", reviewed)
    operate(root, vault, cases, session, reviewed)


if __name__ == "__main__":
    main()
