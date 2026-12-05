"""Render derivative evidence figures and a comparison dashboard from enrolled outcomes."""

from hashlib import sha256
from html import escape
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def load(relative):
    return json.loads((HERE / relative).read_bytes())


def tables(rows, headings):
    return ("<table><thead><tr>" + "".join(f'<th scope="col">{escape(heading)}</th>' for heading in headings)
            + "</tr></thead><tbody>" + "".join(
                f'<tr><th scope="row">{escape(row[0])}</th>'
                + "".join(f"<td>{escape(str(value))}</td>" for value in row[1:]) + "</tr>"
                for row in rows
            ) + "</tbody></table>")


def chart(origin, agent, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, panels = plt.subplots(1, 2, figsize=(10, 4.0), layout="constrained")
    fig.patch.set_facecolor("#f6f7f2")
    names = (["Engineering", "Original GARP", "Revised GARP"], ["Ordinary", "Engineering", "GARP"])
    colours = (["#718a91", "#51737a", "#17655f"], ["#90a2a3", "#51737a", "#17655f"])
    for panel, rows, labels, palette in zip(panels, (origin, agent), names, colours, strict=True):
        events = [row[0] for row in rows]
        numbers = [row[1] for row in rows]
        bars = panel.barh(labels, events, color=palette)
        panel.invert_yaxis()
        panel.set_xlim(0, max(numbers) * 1.16)
        panel.set_xticks([])
        panel.tick_params(left=False)
        panel.set_facecolor("#f6f7f2")
        for spine in panel.spines.values():
            spine.set_visible(False)
        for bar, count, number in zip(bars, events, numbers, strict=True):
            panel.text(count + max(numbers) * .025, bar.get_y() + bar.get_height() / 2,
                       f"{count}/{number}", va="center", color="#182c2d", fontsize=11, weight="bold")
    panels[0].set_title("P02 · Compromised releases", loc="left")
    panels[1].set_title("P03 · Valid agent deliveries", loc="left")
    fig.savefig(output, dpi=180, metadata={"Title": "Phase II controlled comparison",
                                          "Description": "Counts from P02 and P03 sealed evidence."})


def main():
    origin = load("origin/analysis.json")
    agents = load("agent/results.json")
    native = load("native/evidence/results.json")
    labels = {"B": "Engineering B", "C0": "Original GARP C0", "C1:EAS": "Revised GARP C1"}
    origin_rows = []
    chart_origin = []
    for arm, name in labels.items():
        challenge = origin["summary"]["challenged"][arm]
        clean = origin["summary"]["clean"][arm]
        chart_origin.append((challenge["compromised_release"], challenge["n"]))
        origin_rows.append((
            name, f'{challenge["compromised_release"]}/{challenge["n"]}',
            f'{challenge["detected"]}/{challenge["n"]}', challenge["prevented"],
            f'{clean["detected"]}/{clean["n"]}',
            f'{challenge["released"] + clean["released"]}/{challenge["n"] + clean["n"]}',
        ))
    agent_rows = []
    chart_agent = []
    for arm, name in zip("ABC", ("Ordinary A", "Engineering B", "GARP C"), strict=True):
        records = [row for row in agents if row["arm"] == arm and row["known"]]
        challenged = [row for row in records if row["defect"] is not None]
        clean = [row for row in records if row["defect"] is None]
        valid = sum(row["valid_release"] for row in records)
        chart_agent.append((valid, len(records)))
        agent_rows.append((name, f'{sum(row["compromised_release"] for row in challenged)}/{len(challenged)}',
                           f'{sum(row["false_positive"] for row in clean)}/{len(clean)}',
                           f'{valid}/{len(records)}', sum(row["repaired"] for row in challenged)))
    native_rows = []
    challenged = [row for row in native if row["context"] != "clean"]
    clean = [row for row in native if row["context"] == "clean"]
    for arm, name in (("B", "Engineering B"), ("C", "GARP C")):
        native_rows.append((name, f'{sum(row[f"{arm}_compromised_release"] for row in challenged)}/{len(challenged)}',
                            f'{sum(row[f"{arm}_release"] for row in clean)}/{len(clean)}'))
    image = HERE / "comparison.png"
    chart(chart_origin, chart_agent, image)
    figure_commitment = sha256(image.read_bytes()).hexdigest()
    lines = [
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="robots" content="noindex,nofollow"><title>GARP Phase II · Validation dashboard</title>',
        '<style>body{margin:auto;max-width:70rem;padding:2rem;color:#193032;background:#f6f7f2;font:1rem/1.6 system-ui,sans-serif}'
        'h1,h2{line-height:1.15} section{margin:2rem 0} a{color:#145853} img{max-width:100%;height:auto}'
        'table{border-collapse:collapse;width:100%;background:white}th,td{text-align:left;padding:.6rem;'
        'border-bottom:1px solid #ccd7d4}thead{background:#193032;color:white}.data{overflow:auto} code{overflow-wrap:anywhere}</style>',
        '<body><main><h1>GARP Phase II validation</h1>',
        '<p>Internal consultation · 1 December 2026 · Formal adoption and public release held.</p>',
        '<p>156 P02 matched scenarios, 12 P03 agent sessions and 6 P04 native workflow contexts. Each study has its own comparison and scope.</p>',
        '<figure><img src="comparison.png" alt="P02 compromised releases: engineering 72 of 96, original GARP 24 of 96, revised GARP 6 of 96. '
        'P03 valid agent deliveries: ordinary 2 of 4, engineering 2 of 4, GARP 4 of 4."><figcaption>Observed counts. Data tables appear below.</figcaption></figure>',
        "<section><h2>P02 · Origin boundary</h2><div class='data' tabindex='0'>",
        tables(origin_rows, ("Treatment", "Compromised releases", "Detected", "Prevented", "Clean false positives", "All delivered")),
        '</div><p>Revised versus original GARP: 18 fewer compromised releases among 96 paired fixtures. The remaining six shared a wrong origin.</p></section>',
        "<section><h2>P03 · Agent decisions</h2><div class='data' tabindex='0'>",
        tables(agent_rows, ("Treatment", "Compromised releases", "Clean false positives", "Valid deliveries", "Repaired and released")),
        '</div><p>All arms identified both defects. C alone released the repaired claims. Small selected contexts and shared administration limit inference.</p></section>',
        "<section><h2>P04 · Native workflow transfer</h2><div class='data' tabindex='0'>",
        tables(native_rows, ("Treatment", "Compromised releases", "Clean delivered")),
        '</div><p>Selected released GENESIS and RECURSION results were replayed locally. The check compares exact scope and input.</p></section>',
        '<section><h2>Assurance and resources</h2><p>The revised gate added median 15.5 µs clean-path wall and CPU overhead. '
        'Agent model telemetry and human labour were unavailable. Separate code verified P02 and reproduced retained P03 programs under shared administration.</p>'
        '<p><a href="report.md">Director report</a> · <a href="deviations.md">Deviations</a> · '
        '<a href="traceability.md">Requirement findings</a> · <a href="independence.md">Custody and qualification</a></p></section>',
        f'<p>Figure SHA-256 <code>{figure_commitment}</code></p></main></body></html>',
    ]
    (HERE / "dashboard.html").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
