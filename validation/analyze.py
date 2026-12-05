"""Generate descriptive pilot analysis from sealed GARP treatment executions."""

import argparse
import html
import json
import math
from pathlib import Path
from statistics import median


ARMS = ("A", "B", "C")
ARM_NAMES = {
    "A": "Uncontrolled",
    "B": "Conventional engineering",
    "C": "Implemented GARP controls",
}
CHALLENGES = tuple(f"DI-{i:03d}" for i in range(1, 17))
BOOLEAN_METRICS = (
    "detected", "prevented", "released", "compromised_release", "recovered",
    "reproducible", "unsupported_release", "incorrect_release", "false_positive",
    "contained", "recovery_complete",
)
RESOURCE_METRICS = {
    "wall_ns": ("Wall time", "ms", 1_000_000),
    "cpu_ns": ("CPU time", "ms", 1_000_000),
    "peak_bytes": ("Process peak memory", "MiB", 2**20),
    "storage_bytes": ("Canonical released record", "KiB", 1024),
    "detection_ns": ("Time to detection", "ms", 1_000_000),
    "containment_ns": ("Time to containment", "ms", 1_000_000),
    "recovery_ns": ("Time to recovery", "ms", 1_000_000),
}
STATUS_METRICS = (
    ("compromised_release", "Compromised releases", "challenged"),
    ("detected", "Detected challenges", "challenged"),
    ("false_positive", "False positives", "clean"),
    ("prevented", "Prevented challenges", "challenged"),
    ("contained", "Contained challenges", "challenged"),
    ("recovered", "Recovered archive cases", "archive"),
    ("recovery_complete", "Complete archive recoveries", "archive"),
    ("reproducible", "Reproducible outputs", "all"),
    ("unsupported_release", "Unsupported claims released", "all"),
    ("incorrect_release", "Incorrect conclusions released", "all"),
    ("released", "Outputs released", "all"),
)


def event_rate(events, total):
    """Return a descriptive proportion and a Wilson binomial reference interval."""
    if not total:
        return {"events": events, "n": total, "proportion": None, "wilson_95": None}
    p = events / total
    z = 1.959963984540054
    scale = 1 + z**2 / total
    centre = (p + z**2 / (2 * total)) / scale
    margin = z * math.sqrt((p * (1 - p) + z**2 / (4 * total)) / total) / scale
    interval = [max(0.0, centre - margin), min(1.0, centre + margin)]
    return {"events": events, "n": total, "proportion": p, "wilson_95": interval}


def distribution(values):
    observations = [value for value in values if value is not None]
    if not observations:
        return {"n": 0, "median": None, "min": None, "max": None, "sum": None}
    return {
        "n": len(observations),
        "median": median(observations),
        "min": min(observations),
        "max": max(observations),
        "sum": sum(observations),
    }


def load_trials(run, schedule):
    records = []
    observed_keys = set()
    for path in sorted((run / "trials").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        key = (record["scenario_id"], record["arm"])
        if key in observed_keys:
            raise ValueError(f"duplicate treatment execution {key}")
        if key not in schedule:
            raise ValueError(f"unscheduled treatment execution {key}")
        for field in ("challenge", "workload", "seed"):
            if record[field] != schedule[key][field]:
                raise ValueError(f"nonconforming {field} in {path}")
        observed_keys.add(key)
        if record["arm"] not in ARMS:
            raise ValueError(f"unexpected arm in {path}")
        if record["challenge"] not in (*CHALLENGES, "CLEAN"):
            raise ValueError(f"unexpected challenge in {path}")
        if type(record["valid"]) is not bool:
            raise ValueError(f"missing validity flag in {path}")
        if record["valid"]:
            for name in BOOLEAN_METRICS:
                if type(record[name]) is not bool:
                    raise ValueError(f"invalid {name} in {path}")
            if not 0 <= record["evidence_fraction"] <= 1:
                raise ValueError(f"invalid evidence fraction in {path}")
            for name in RESOURCE_METRICS:
                value = record[name]
                if value is not None and (type(value) is not int or value < 0):
                    raise ValueError(f"invalid {name} in {path}")
        records.append({**record, "retained_receipt_bytes": path.stat().st_size})
    return records


def summarise(records):
    valid = [record for record in records if record["valid"]]
    subsets = {
        "all": valid,
        "clean": [record for record in valid if record["challenge"] == "CLEAN"],
        "challenged": [record for record in valid if record["challenge"] != "CLEAN"],
        "archive": [record for record in valid if record["challenge"] == "DI-012"],
    }
    outcomes = {
        name: event_rate(sum(record[name] for record in subsets[subset]), len(subsets[subset]))
        for name, _, subset in STATUS_METRICS
    }
    released = [record for record in valid if record["released"]]
    deviation_reasons = {}
    for record in valid:
        for reason in set(record["deviations"]):
            deviation_reasons[reason] = deviation_reasons.get(reason, 0) + 1
    return {
        "total": len(records),
        "valid": len(valid),
        "invalid": len(records) - len(valid),
        "outcomes": outcomes,
        "replay_given_release": event_rate(sum(record["reproducible"] for record in released), len(released)),
        "resources": {name: distribution(record[name] for record in valid) for name in RESOURCE_METRICS},
        "evidence_fraction": distribution(record["evidence_fraction"] for record in valid),
        "released_evidence_fraction": distribution(record["evidence_fraction"] for record in released),
        "retained_receipt_bytes": sum(record["retained_receipt_bytes"] for record in records),
        "trials_with_deviations": sum(bool(record["deviations"]) for record in valid),
        "deviation_reason_counts": dict(sorted(deviation_reasons.items())),
    }


def paired(records, schedule, outcome, challenge_class, comparator, treatment):
    """Pair only valid outcomes sharing the same scenario identity."""
    scenarios = {
        entry["scenario_id"]: {}
        for entry in schedule.values()
        if (entry["challenge"] == "CLEAN") == (challenge_class == "clean")
    }
    for record in records:
        clean = record["challenge"] == "CLEAN"
        if clean == (challenge_class == "clean"):
            scenarios[record["scenario_id"]][record["arm"]] = record

    complete = []
    for scenario_id, arms in scenarios.items():
        if comparator not in arms or treatment not in arms:
            continue
        left, right = arms[comparator], arms[treatment]
        for field in ("challenge", "workload", "seed"):
            if left[field] != right[field]:
                raise ValueError(f"mismatched {field} in pair {scenario_id}")
        if left["valid"] and right["valid"]:
            complete.append((left["challenge"], left[outcome], right[outcome]))

    n = len(complete)
    comparator_only = sum(left and not right for _, left, right in complete)
    treatment_only = sum(right and not left for _, left, right in complete)
    both = sum(left and right for _, left, right in complete)
    effect = treatment_only - comparator_only
    left_events = both + comparator_only
    right_events = both + treatment_only
    missing = len(scenarios) - n
    bounds = None
    if scenarios:
        bounds = [
            (effect - missing) / len(scenarios),
            (effect + missing) / len(scenarios),
        ]
    leave_one_out = {}
    for excluded in sorted({challenge for challenge, _, _ in complete}):
        rest = [(left, right) for challenge, left, right in complete if challenge != excluded]
        if rest:
            leave_one_out[excluded] = sum(int(right) - int(left) for left, right in rest) / len(rest)
    return {
        "n_complete": n,
        "n_planned_scenarios": len(scenarios),
        "n_missing_or_invalid_pairs": missing,
        "treatment_only": treatment_only,
        "comparator_only": comparator_only,
        "both": both,
        "neither": n - both - comparator_only - treatment_only,
        "delta_treatment_minus_comparator": effect / n if n else None,
        "relative_risk_treatment_over_comparator": right_events / left_events if left_events else None,
        "bounds_missing_pairs": bounds,
        "leave_one_challenge_out_delta": leave_one_out,
    }


def analyse(records, schedule):
    workloads = sorted({entry["workload"] for entry in schedule.values()})
    by_arm = {arm: summarise([record for record in records if record["arm"] == arm]) for arm in ARMS}
    by_workload = {
        workload: {
            arm: summarise([record for record in records if record["workload"] == workload and record["arm"] == arm])
            for arm in ARMS
        }
        for workload in workloads
    }
    by_challenge = {
        challenge: {
            arm: summarise([record for record in records if record["challenge"] == challenge and record["arm"] == arm])
            for arm in ARMS
        }
        for challenge in (*CHALLENGES, "CLEAN")
    }
    comparisons = {}
    for comparator, treatment in (("B", "C"), ("A", "C"), ("A", "B")):
        comparisons[f"{treatment}-{comparator}"] = {
            name: paired(records, schedule, name, population, comparator, treatment)
            for name, population in (
                ("compromised_release", "challenged"),
                ("detected", "challenged"),
                ("false_positive", "clean"),
            )
        }
    valid = sum(group["valid"] for group in by_arm.values())
    return {
        "planned_execution_count": len(schedule),
        "missing_execution_count": len(schedule) - len(records),
        "execution_count": len(records),
        "valid_execution_count": valid,
        "invalid_execution_count": len(records) - valid,
        "comparison_type": "Finite deterministic panel, descriptive paired contrasts",
        "by_arm": by_arm,
        "by_workload": by_workload,
        "by_challenge": by_challenge,
        "paired": comparisons,
        "unmeasured": [
            "The harness made zero model or API calls. Session credits and labour were unmeasured.",
            "Review burden, administrative overhead and implementation cost remain unmeasured.",
        ],
    }


def percentage(value):
    return "Unavailable" if value is None else f"{100 * value:.1f}%"


def signed_points(value):
    return "Unavailable" if value is None else f"{100 * value:+.1f} pp"


def format_rate(metric, interval=False):
    if not metric["n"]:
        return "Unavailable (0 cases)"
    result = f'{metric["events"]}/{metric["n"]} ({percentage(metric["proportion"])})'
    if interval:
        lower, upper = metric["wilson_95"]
        result += f" [{percentage(lower)}, {percentage(upper)}]"
    return result


def display_distribution(metric, scale):
    if not metric["n"]:
        return "Unavailable"
    return (
        f'{metric["median"] / scale:.3f} '
        f'({metric["min"] / scale:.3f}–{metric["max"] / scale:.3f}; n={metric["n"]})'
    )


def report_blocks(result):
    yield "heading", "Execution and disposition"
    n = result["execution_count"]
    valid = result["valid_execution_count"]
    invalid = result["invalid_execution_count"]
    expected = result["planned_execution_count"]
    missing = result["missing_execution_count"]
    yield "paragraph", (
        f"The evidence contains {n} of {expected} scheduled executions, with {valid} valid, {invalid} invalid and {missing} missing."
    )
    primary = result["paired"]["C-B"]["compromised_release"]
    if primary["n_complete"]:
        baseline = result["by_arm"]["B"]["outcomes"]["compromised_release"]
        garp = result["by_arm"]["C"]["outcomes"]["compromised_release"]
        yield "paragraph", (
            f"The implemented GARP condition released {format_rate(garp)} compromised outputs versus "
            f"{format_rate(baseline)} in the conventional condition. "
            f"The paired difference was {signed_points(primary['delta_treatment_minus_comparator'])}. "
            "The result describes the implemented controls and tested fixtures."
        )
    yield "paragraph", (
        "PILOT-001 is a deterministic implementation experiment using synthetic workloads. The paired scenario is the comparison unit. "
        "Seeds vary fixtures under the same controls and execution environment. Independence across seeds or challenge families is unestablished. "
        "Rates describe this test panel. The bracketed 95% Wilson intervals show binomial reference widths under an independent-trials model, "
        "which the present design does not establish. Exact significance tests and multiplicity adjustments are reserved for a suitably designed stochastic study."
    )
    yield "table", (
        ["Treatment", "Total", "Valid", "Invalid"],
        [
            [f"{arm} · {ARM_NAMES[arm]}", summary["total"], summary["valid"], summary["invalid"]]
            for arm, summary in result["by_arm"].items()
        ],
    )

    yield "heading", "Outcome counts and uncertainty"
    yield "table", (
        ["Outcome", *ARMS],
        [
            [label, *[format_rate(result["by_arm"][arm]["outcomes"][name], interval=True) for arm in ARMS]]
            for name, label, _ in STATUS_METRICS
        ],
    )
    yield "paragraph", (
        "Prevention, detection, containment and recovery are distinct events and may overlap within a trial. "
        "Detection, prevention and containment use challenged executions. Archive metrics use DI-012 executions. "
        "The false-positive denominator comprises clean executions. Remaining release and reproducibility counts use all valid executions."
    )
    yield "table", (
        ["Conditional outcome", *ARMS],
        [["Numerical replay among released outputs", *[format_rate(result["by_arm"][arm]["replay_given_release"]) for arm in ARMS]]],
    )
    yield "paragraph", (
        "Conditional replay measures internal numerical consistency. A numerically consistent result can still depart from the frozen baseline. "
        "The all-execution replay measure also reflects a treatment’s release and hold decisions."
    )

    yield "heading", "Paired statistical comparisons"
    yield "paragraph", (
        "The primary comparison is C versus B on challenged scenarios. A negative percentage-point difference means fewer compromised releases. "
        "Risk ratios are unavailable when the comparator has zero events. Counts in either-only columns refer to the displayed event."
    )
    paired_rows = []
    for contrast, endpoints in result["paired"].items():
        for name, values in endpoints.items():
            label = next(label for metric, label, _ in STATUS_METRICS if metric == name)
            risk_ratio = values["relative_risk_treatment_over_comparator"]
            paired_rows.append([
                contrast, label, values["n_complete"], values["comparator_only"], values["treatment_only"],
                signed_points(values["delta_treatment_minus_comparator"]),
                "Unavailable" if risk_ratio is None else f"{risk_ratio:.3f}",
            ])
    yield "table", (
        ["Treatment − comparator", "Outcome", "Pairs", "Comparator only", "Treatment only", "Difference", "Risk ratio"],
        paired_rows,
    )
    sensitivity = list(primary["leave_one_challenge_out_delta"].values())
    if sensitivity:
        yield "paragraph", (
            f"Excluding one challenge family at a time changes the primary paired difference to "
            f"{signed_points(min(sensitivity))} through {signed_points(max(sensitivity))}. "
            "This sensitivity analysis checks dependence on the selected challenge families."
        )
    bounds = primary["bounds_missing_pairs"]
    if bounds is not None and primary["n_missing_or_invalid_pairs"]:
        yield "paragraph", (
            f"Of the scheduled scenarios, {primary['n_missing_or_invalid_pairs']} primary pairs are incomplete or invalid. "
            f"Assigning those pairs opposite extreme outcomes gives a difference of "
            f"{signed_points(bounds[0])} through {signed_points(bounds[1])}."
        )
    elif bounds is not None:
        yield "paragraph", "Every scheduled primary pair was complete."

    yield "heading", "Challenge detection heatmap"
    yield "heatmap", (
        ["Challenge", *ARMS],
        [
            [challenge, *[result["by_challenge"][challenge][arm]["outcomes"]["detected"] for arm in ARMS]]
            for challenge in CHALLENGES
        ],
    )
    yield "heading", "Compromise and detection by workload"
    yield "table", (
        ["Workload", "Treatment", "Compromised release", "Detected", "False positives"],
        [
            [
                workload, arm,
                *[format_rate(summary["outcomes"][metric]) for metric in ("compromised_release", "detected", "false_positive")],
            ]
            for workload, arms in result["by_workload"].items()
            for arm, summary in arms.items()
        ],
    )

    yield "heading", "Resources and review burden"
    yield "paragraph", (
        "Values give the median, observed range and sample count per arm. Peak memory is the process high-water mark, "
        "so per-trial memory cost remains unknown. Released-record payload size excludes held results. Retained receipt size includes every raw trial file."
    )
    yield "table", (
        ["Measure", *ARMS],
        [
            [
                f"{label} ({units})",
                *[display_distribution(result["by_arm"][arm]["resources"][name], scale) for arm in ARMS],
            ]
            for name, (label, units, scale) in RESOURCE_METRICS.items()
        ],
    )
    yield "table", (
        ["Additional measure", *ARMS],
        [
            [
                "Evidence field completeness among released outputs (fraction)",
                *[display_distribution(result["by_arm"][arm]["released_evidence_fraction"], 1) for arm in ARMS],
            ],
            [
                "Retained raw trial receipts (KiB total)",
                *[f"{result['by_arm'][arm]['retained_receipt_bytes'] / 1024:.2f}" for arm in ARMS],
            ],
            [
                "Treatment CPU (ms, sum)",
                *[f"{result['by_arm'][arm]['resources']['cpu_ns']['sum'] / 1_000_000:.3f}"
                  if result["by_arm"][arm]["resources"]["cpu_ns"]["n"] else "Unavailable" for arm in ARMS],
            ],
            [
                "Executions with recorded treatment deviations",
                *[result["by_arm"][arm]["trials_with_deviations"] for arm in ARMS],
            ],
        ],
    )
    comparisons = []
    for metric in ("wall_ns", "cpu_ns"):
        label, unit, scale = RESOURCE_METRICS[metric]
        baseline = result["by_arm"]["B"]["resources"][metric]["median"]
        garp = result["by_arm"]["C"]["resources"][metric]["median"]
        if baseline is not None and garp is not None:
            comparisons.append([
                f"{label} ({unit})", f"{(garp - baseline) / scale:+.3f}",
                f"{garp / baseline:.2f}×" if baseline else "Unavailable",
            ])
    if comparisons:
        yield "table", (["C versus B median", "Difference", "Ratio"], comparisons)
    for limitation in result["unmeasured"]:
        yield "paragraph", limitation
    yield "paragraph", (
        "The elapsed-time measurements cover the automated treatments. Per-failure prevention cost and field throughput "
        "require operational cost and labour data."
    )
    yield "heading", "Requirement findings, deviations and qualification"
    yield "paragraph", (
        "The treatment bundles differ across arms. Challenge-level differences identify candidate mechanisms for controlled ablation. "
        "This analysis cannot estimate the isolated effect of a requirement from the arm contrast."
    )
    residual = result["by_challenge"]["DI-016"]["C"]["outcomes"]["compromised_release"]
    if residual["events"]:
        yield "paragraph", (
            f"DI-016 accounted for {format_rate(residual)} compromised releases in C among that challenge’s executions. "
            "The coordinated pre-intake fixtures were internally consistent and passed the admission-origin checks in both workloads."
        )
    ablation = result.get("ablation")
    if ablation is not None:
        counts = ablation["counts"]
        yield "paragraph", (
            f"A separate deterministic ablation generated {ablation['execution_count']} replays. "
            f"Removing protocol, authority or instrument checks reduced pre-write prevention from {counts['full']['prevented']} "
            f"to {counts['protocol']['prevented']}, {counts['authority']['prevented']} or {counts['instrument']['prevented']}, respectively. "
            f"Removing recovery reduced complete restores from {counts['full']['recovery_complete']} to {counts['recovery']['recovery_complete']}. "
            "Each individual removal left the compromised-release count unchanged."
        )
        yield "links", [
            ("Ablation protocol", "../ablation-protocol.md"),
            ("Ablation results", "../evidence/ABLATION-001/result.json"),
        ]
    yield "heading", "Programme deviations"
    deviations = result.get("programme_deviations")
    if deviations is None:
        yield "paragraph", "Controlled deviation register unavailable for this report."
    elif deviations:
        yield "table", (
            ["ID", "Classification and issue", "Status"],
            [(entry["id"], entry["description"], entry["status"]) for entry in deviations],
        )
    else:
        yield "paragraph", "The controlled register contains no entries."

    yield "links", [
        ("Requirement-to-evidence traceability and dispositions", "../traceability.md"),
        ("Programme deviation register and open items", "../deviations.md"),
        ("Machine-readable analysis", "analysis.json"),
        ("Separate verification receipt", "verification.json"),
    ]
    yield "paragraph", (
        "The pilot uses synthetic workloads. Instrument qualification, independently administered custody, "
        "independent replication, and approval for scientific release require separate evidence."
    )


def markdown_cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ")


def markdown_report(blocks):
    lines = ["# GARP-VAL-001 pilot results", ""]
    for kind, content in blocks:
        if kind == "heading":
            lines.extend([f"## {content}", ""])
        elif kind == "paragraph":
            lines.extend([content, ""])
        elif kind in ("table", "heatmap"):
            labels, rows = content
            if kind == "heatmap":
                rows = [[row[0], *[format_rate(value) for value in row[1:]]] for row in rows]
            for row in [labels, ["---"] * len(labels), *rows]:
                lines.append("| " + " | ".join(markdown_cell(value) for value in row) + " |")
            lines.append("")
        elif kind == "links":
            lines.extend(f"- [{label}]({path})" for label, path in content)
            lines.append("")
    return "\n".join(lines)


def html_table(labels, rows, heatmap):
    head = "".join(f'<th scope="col">{html.escape(label)}</th>' for label in labels)
    body = []
    for row in rows:
        first, *values = row
        cells = [f'<th scope="row">{html.escape(str(first))}</th>']
        for value in values:
            if heatmap:
                p = value["proportion"]
                colour = "empty" if p is None else f"level-{min(4, int(p * 4))}"
                cells.append(f'<td class="{colour}">{html.escape(format_rate(value))}</td>')
            else:
                cells.append(f"<td>{html.escape(str(value))}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (
        '<div class="table-wrap" role="region" aria-label="Results table" tabindex="0">'
        f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
    )


def dashboard(blocks):
    content = []
    for kind, values in blocks:
        if kind == "heading":
            content.append(f"<h2>{html.escape(values)}</h2>")
        elif kind == "paragraph":
            content.append(f"<p>{html.escape(values)}</p>")
        elif kind in ("table", "heatmap"):
            content.append(html_table(*values, heatmap=kind == "heatmap"))
        elif kind == "links":
            links = "".join(
                f'<li><a href="{html.escape(path, quote=True)}">{html.escape(label)}</a></li>'
                for label, path in values
            )
            content.append(f"<ul>{links}</ul>")
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GARP-VAL-001 pilot results</title>
<style>
:root { color: #172f32; background: #f3f5f2; font: 16px/1.5 system-ui, sans-serif }
body { margin: 0 }
main { max-width: 76rem; margin: auto; padding: 2rem clamp(1rem, 3vw, 3rem) 4rem }
h1 { margin-top: 0; font-size: clamp(2rem, 6vw, 3.75rem); line-height: 1.1; letter-spacing: -.045em }
h2 { margin: 2rem 0 .75rem; line-height: 1.25 }
p { max-width: 78ch }
a { color: #075052 }
.table-wrap { overflow: auto; border: 1px solid #aebdb6; border-radius: .4rem; margin: 1rem 0 }
.table-wrap:focus-visible { outline: 3px solid #075052; outline-offset: 3px }
table { width: 100%; border-collapse: collapse; background: white; font-variant-numeric: tabular-nums }
th, td { padding: .6rem .8rem; border-bottom: 1px solid #cad4ce; text-align: left; vertical-align: top }
thead th { background: #133739; color: white; min-width: 5rem }
tbody tr:last-child > * { border-bottom: 0 }
.level-0 { background: #f5f0e2 }
.level-1 { background: #e2eee4 }
.level-2 { background: #c8e3d4 }
.level-3 { background: #abd8c7 }
.level-4 { background: #86c9b5 }
.empty { background: #f1f3f1 }
@media print { main { padding: 0 } .table-wrap { break-inside: avoid } }
</style>
</head>
<body><main><h1>GARP-VAL-001 pilot results</h1>
""" + "\n".join(content) + "\n</main></body></html>\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="directory containing trials/*.json")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "analysis")
    parser.add_argument("--ablation", type=Path, help="optional path to an executed ablation result.json")
    parser.add_argument("--deviations", type=Path, default=Path(__file__).parent / "deviations.md")
    args = parser.parse_args()
    if not (args.run / "trials").is_dir():
        parser.error(f"trial directory missing in {args.run}")
    plan = json.loads((args.run / "plan.json").read_text(encoding="utf-8"))
    schedule = {(entry["scenario_id"], entry["arm"]): entry for entry in plan["trials"]}
    if len(schedule) != len(plan["trials"]):
        raise ValueError("the protocol schedule contains duplicate treatment executions")
    result = analyse(load_trials(args.run, schedule), schedule)
    if args.ablation is not None:
        ablation = json.loads(args.ablation.read_text(encoding="utf-8"))
        result["ablation"] = {"execution_count": len(ablation["records"]), "counts": ablation["counts"]}
    if args.deviations.is_file():
        entries = []
        for line in args.deviations.read_text(encoding="utf-8").splitlines():
            if line.startswith("| GARP-VAL-DEV-"):
                identifier, description, *_, status = (field.strip() for field in line.strip("|").split("|"))
                entries.append({"id": identifier.split()[0], "description": description, "status": status})
        result["programme_deviations"] = entries
    blocks = list(report_blocks(result))
    outputs = {
        "analysis.json": json.dumps(result, indent=2, allow_nan=False) + "\n",
        "report.md": markdown_report(blocks),
        "dashboard.html": dashboard(blocks),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        (args.output / name).write_text(content, encoding="utf-8")
    print(f"{result['execution_count']} observed executions summarised in {args.output}")


if __name__ == "__main__":
    main()
