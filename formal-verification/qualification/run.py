"""Build the pinned proof project and exercise its acceptance controls."""

import argparse
import hashlib
import json
import platform
from pathlib import Path
import re
import resource
import shutil
import subprocess
import sys
import time


PROJECT = Path(__file__).resolve().parents[1]
QUALIFICATION = PROJECT / "qualification"
PERMITTED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
AXIOM_REPORT = re.compile(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)")
REQUIRED_DECLARATIONS = {
    "GarpFV.sidon_iff_injective",
    "GarpFV.checkWitness_iff",
    "GarpFV.checkExhaustion_iff",
    "GarpFV.IMP002.omission_witnesses_179",
    "GarpFV.semiprime_retained_factor_disjoint",
    "GarpFV.semiprime_card_upper",
    "GarpFV.IMP002.omission_witnesses_through_185",
    "GarpFV.IMP002.g82_feasible",
    "GarpFV.IMP002.h34_feasible",
    "GarpFV.IMP002.h125_feasible",
    "GarpFV.IMP002.h178_feasible",
    "GarpFV.IMP002.g200_feasible",
    "GarpFV.IMP002.h256_feasible",
    "GarpFV.IMP002.ten_windows_infeasible",
    "GarpFV.IMP002.h126_infeasible",
    "GarpFV.semiprime_matching",
    "GarpFV.semiprime_sharp",
    "GarpFV.checkTrace_sound",
    "GarpFV.windowRefutation_sound",
    "GarpFV.IMP002.h35_infeasible",
    "GarpFV.IMP002.g83_infeasible",
    "GarpFV.IMP002.h179_infeasible",
    "GarpFV.semiprime_partial_bound",
    "GarpFV.endpointGap_iff_windows",
    "GarpFV.IMP002.g23_infeasible",
    "GarpFV.IMP002.boundary_decisions",
    "GarpFV.IMP002.exact_threshold_ranges",
    "GarpFV.IMP002.exact_omission_witnesses_179_to_185",
    "GarpFV.IMP002.globally_minimal_ten_windows",
    "GarpFV.IMP002.smaller_window_systems_feasible",
    "GarpFV.cover_all_windows_bits",
    "GarpFV.trace_complete",
    "GarpFV.feasible_restrict",
}
FAILURES = {
    "Incomplete": "unsolved goals",
    "AlteredStatement": "type mismatch",
    "IncorrectCertificate": "is false",
    "OmittedBranch": "is false",
}
FORBIDDEN = re.compile(r"\b(?:sorry|admit|sorryAx|axiom|native_decide|ofReduceBool|skipKernelTC)\b")


def axiom_sets(output):
    return {
        name: {axiom.strip() for axiom in listing.split(",") if axiom.strip()}
        for name, listing in AXIOM_REPORT.findall(output)
    }


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--rebuild", action="store_true",
                        help="Remove this project's build outputs before checking, preserving dependencies")
    args = parser.parse_args()
    checks = []
    started = time.monotonic()
    deps = PROJECT / ".lake/packages"
    archived_outputs = PROJECT / ".lake/build"

    def command(name, argv, correct):
        before = time.monotonic()
        cpu_before = resource.getrusage(resource.RUSAGE_CHILDREN)
        result = subprocess.run(argv, cwd=PROJECT, text=True, capture_output=True, check=False)
        cpu_after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = cpu_after.ru_utime + cpu_after.ru_stime - cpu_before.ru_utime - cpu_before.ru_stime
        output = result.stdout + result.stderr
        passed = correct(result.returncode, output)
        checks.append({
            "name": name, "command": argv, "exit_code": result.returncode, "passed": passed,
            "elapsed_seconds": round(time.monotonic() - before, 3),
            "child_cpu_seconds": round(cpu, 3), "output": output,
        })
        print(f"{'PASS' if passed else 'FAIL'} {name}")
        if not passed:
            print(output.rstrip())
        return output

    sources = sorted([*PROJECT.glob("GarpFV*.lean"), *PROJECT.glob("GarpFV/*.lean")])
    for source in sources:
        forbidden = FORBIDDEN.search(source.read_text())
        if forbidden:
            raise SystemExit(f"Rejected production source {source.name}: {forbidden.group()}")

    if args.rebuild and archived_outputs.exists():
        shutil.rmtree(archived_outputs)
    generators = [
        ["import-threshold-witnesses.py", "--check", "GarpFV/Thresholds.lean"],
        ["import-window-upper.py", "--check", "GarpFV/Upper126.lean"],
        ["import-window-lower.py", "GarpFV", "--check"],
    ]
    for claim, module in [("g23", "23"), ("h35", "35"), ("g83", "83"), ("h179", "179")]:
        generators.append(["import-threshold-refutations.py", "--only", claim,
                           "--check", f"GarpFV/Lower{module}.lean"])
    for script, *arguments in generators:
        command("Frozen provenance " + " ".join(arguments),
                [sys.executable, f"qualification/{script}", *arguments], lambda code, _: code == 0)

    command("Elan version", ["elan", "--version"], lambda code, output: code == 0)
    command("Lean version", ["lake", "env", "lean", "--version"],
            lambda code, output: code == 0 and "version 4.24.0," in output)
    command("Lake version", ["lake", "--version"], lambda code, output: code == 0)
    command("Local build", ["lake", "build"], lambda code, output: code == 0)
    lean = ["lake", "env", "lean", "-DwarningAsError=true"]
    scope = command("Statement and transitive axiom inspection", lean + ["qualification/Scope.lean"],
                    lambda code, output: code == 0 and REQUIRED_DECLARATIONS == axiom_sets(output).keys()
                    and all(values <= PERMITTED_AXIOMS for values in axiom_sets(output).values()))
    independent_names = {"independent_cutoffs", "GarpFV.feasible_restrict",
                         "GarpFV.endpointGap_iff_windows", "GarpFV.IMP002.exact_threshold_ranges"}
    command("Independent cutoff proof", lean + ["qualification/IndependentCutoffs.lean"],
            lambda code, output: code == 0 and independent_names == axiom_sets(output).keys()
            and all(values <= PERMITTED_AXIOMS for values in axiom_sets(output).values()))
    command("Aristotle offline Lean preflight", [sys.executable, "integrations/aristotle.py", "--language", "lean"],
            lambda code, output: code == 2 and json.loads(output)["preflight"]
            == {"language": "lean", "decision": "unsupported", "dispatch": False})
    command("Valid proof and certificate controls", lean + ["qualification/fixtures/Valid.lean"],
            lambda code, output: code == 0)
    for name, diagnostic in FAILURES.items():
        command(name, lean + [f"qualification/fixtures/{name}.lean"],
                lambda code, output: code != 0 and diagnostic in output.lower())
    for name, declaration, unexpected in [
        ("Sorry", "qualification_sorry", "sorryAx"),
        ("UnauthorizedAxiom", "qualification_uses_unauthorized", "qualification_unauthorized"),
    ]:
        command(f"{name} rejected by axiom policy", lean + [f"qualification/fixtures/{name}.lean"],
                lambda code, output: code == 0 and axiom_sets(output).get(declaration, set())
                - PERMITTED_AXIOMS == {unexpected})

    inputs = [*sources, PROJECT / "lean-toolchain", PROJECT / "lake-manifest.json",
              PROJECT / "lakefile.toml", QUALIFICATION / "Scope.lean",
              QUALIFICATION / "IndependentCutoffs.lean", PROJECT / "integrations/aristotle.py",
              *sorted(QUALIFICATION.glob("import-*.py")), Path(__file__),
              *sorted((QUALIFICATION / "fixtures").glob("*.lean"))]
    receipt = {
        "clean_project_rebuild": args.rebuild,
        "platform": platform.platform(),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "dependencies_present": deps.is_dir(),
        "compiled_olean_sha256": {str(path.relative_to(archived_outputs / "lib/lean")):
                                   hashlib.sha256(path.read_bytes()).hexdigest()
                                   for path in sorted((archived_outputs / "lib/lean").rglob("*.olean"))},
        "permitted_axioms": sorted(PERMITTED_AXIOMS),
        "inspected_axioms": {key: sorted(value) for key, value in axiom_sets(scope).items()},
        "inputs_sha256": {str(path.relative_to(PROJECT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in inputs},
        "checks": checks,
    }
    if args.receipt:
        args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")
    return 0 if all(check["passed"] for check in checks) else 1


if __name__ == "__main__":
    raise SystemExit(run())
