"""Render Phase III overview from frozen and observed source artifacts."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def fd(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def assemble():
    analysis = json.loads((HERE / "p05/analysis.json").read_bytes())
    arms = analysis["by_arm"]
    scored = sum(arm["known"] for arm in arms.values())
    plan = sum(arm["planned"] for arm in arms.values())
    comp = sum(arm["compromised"] for arm in arms.values())
    c, b = arms["C"], arms["B"]
    comparison = analysis["paired"]["C-B"]["delivery"]
    fair = (f'{comparison["difference"]*100:+.1f} percentage points among {comparison["n"]} complete pairs'
            if comparison["difference"] is not None else "no complete pairs")
    conclusion = (
        f"**Phase III observed {scored} genuine AI-agent decisions out of {plan} planned.** "
        f'GARP delivered {c["valid_in_budget"]}/{c["issued"]} eligible outcomes within budget versus '
        f'{b["valid_in_budget"]}/{b["issued"]} with conventional engineering and identical repair instructions '
        f'({fair}). Neither treatment showed an incremental delivery advantage over the other in this panel. '
        f'The panel observed {comp} compromised challenged releases in total. '
        "The separate dependency study showed a residual common-origin failure under the tested controls and available observations."
    )
    table = [
        "| Endpoint | Ordinary A | Engineering B | GARP C |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, numerator, denominator in (
        ("Valid delivery within budget", "valid_in_budget", "issued"),
        ("Compromised releases", "compromised", "challenged_observed"),
    ):
        vals = [f'{arm[numerator]}/{arm[denominator]}' for arm in arms.values()]
        table.append("| " + " | ".join([name, *vals]) + " |")
    for title, key in (("Repairs delivered within budget", "repair_success_observed"), ("Correct targeted holds", "correct_hold_observed")):
        table.append("| " + " | ".join([title, *["/".join(map(str, arm[key])) for arm in arms.values()]]) + " |")
    sources = {
        "P05 prospectively frozen plan": "phase-iii/p05/evidence/plan.json",
        "P05 exact tranche 01 evidence manifest": "phase-iii/p05/evidence/SHA256SUMS",
        "P05 exact tranche 02 evidence manifest": "phase-iii/p05/continuation-evidence/SHA256SUMS",
        "P05 verification receipt": "phase-iii/p05/verification.json",
        "P06 exact cases and results": "phase-iii/p06/evidence/SHA256SUMS",
        "Toolkit exact qualification candidate": "toolkit/qualification/FROZEN.sha256",
        "Native installed CLI evidence manifest": "phase-iii/native/evidence/SHA256SUMS",
        "Website review archive": "output/publication/garp-phase-iii-review.zip",
    }
    id_table = ["| Subject | Identity |", "| --- | --- |",
                "| Phase II baseline commit | `6b25904439a8eff7922981887bca5a9bb6a7f37a` |",
                "| GARP-Website target commit | `8f429de98013926aa7016aea714759f9374c4ea5` |",
                "| Director instruction attachment SHA-256 | `7be39311d71c1d12c18ffd5eb05be1e9503974dfcd65e132f79c624ee1c3624c` |"]
    id_table.extend(f"| {name} | `{fd(path)}` |" for name, path in sources.items())
    template = (HERE / "report-template.md").read_text()
    report = template.replace("{{MAIN}}", conclusion).replace("{{AGENT_TABLE}}", "\n".join(table))
    (HERE / "report.md").write_text(report.replace("{{IDENTITIES}}", "\n".join(id_table)))


if __name__ == "__main__":
    assemble()
