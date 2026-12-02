"""Render aggregate Phase III data and build the private Starlight candidate."""

from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
PHASE = HERE.parent
OUTPUT = PROJECT / "output/publication/garp-phase-iii-review.zip"
PAGES = {
    "volume-i": ("standard/volume-i-0.3.md", "Volume I · Proposed consultation revision 0.3"),
    "annexes": ("standard/annex-register-0.3.md", "Technical annex register · Proposed revision 0.3"),
    "products": ("phase-iii/products.md", "GARP Standard, Validate and Toolkit"),
    "toolkit": ("toolkit/README-0.2.md", "Implementation toolkit 0.2"),
    "studies": ("phase-iii/publication/studies.md", "Research programme and revision register"),
    "context": ("phase-iii/context.md", "Scientific context and reference practices"),
    "findings": ("phase-iii/publication/findings.md", "Phase III methodology and findings"),
}
LINK = re.compile(r'\[([^\]]+)\]\(([^ )]+)\)')
ROUTES = {(PROJECT / name).resolve(): slug for slug, (name, _) in PAGES.items()}


def load(path):
    return json.loads(path.read_bytes())


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def bars(title, rows):
    return {"title": title, "rows": [dict(label=label, events=values[0], total=values[1]) for label, values in rows]}


def table(panel):
    rows = "".join(
        f'<tr><th scope="row">{escape(row["label"])}</th><td>{row["events"]}</td><td>{row["total"]}</td></tr>'
        for row in panel["rows"]
    )
    return (f'<section><h2>{escape(panel["title"])}</h2><table><thead><tr>'
            '<th scope="col">Treatment</th><th scope="col">Events</th><th scope="col">Denominator</th>'
            '</tr></thead><tbody>' + rows + '</tbody></table></section>')


def dashboard(agent, common):
    labels = {"A": "Ordinary A", "B": "Engineering B", "C": "GARP C"}
    panels = {
        "delivery": bars("P05 · Valid deliveries within budget", [
            (labels[k], (row["valid_in_budget"], row["issued"])) for k, row in agent["by_arm"].items()]),
        "compromise": bars("P05 · Compromised challenged releases", [
            (labels[k], (row["compromised"], row["challenged_observed"])) for k, row in agent["by_arm"].items()]),
        "repair": bars("P05 · Valid repair and delivery", [
            (labels[k], row["repair_success_observed"]) for k, row in agent["by_arm"].items()]),
        "common": bars("P06 · Compromised releases on common-origin panel", [
            (label, (common["summary"][key]["compromised_release"], 10))
            for key, label in (("agreement", "Agreement"), ("graph", "Dependency map"), ("orthogonal", "Map + reference"))]),
    }
    options = "".join(f'<option value="{name}">{escape(panel["title"])}</option>' for name, panel in panels.items())
    data = json.dumps(panels).replace("<", "\\u003c")
    script = (HERE / "dashboard.js").read_text()
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>GARP Phase III · Comparison dashboard</title>
<style>
body{{margin:auto;max-width:60rem;padding:2rem;color:#172c3c;background:#fbfaf4;font:1rem/1.6 system-ui,sans-serif}}
h1,h2{{line-height:1.16}} select{{font:inherit;max-width:100%;margin-bottom:1rem}} label{{display:block;font-weight:650}}
svg{{width:100%;max-width:47rem;height:auto;background:white;border-radius:.5rem}} .bar-label,.bar-count{{fill:#172c3c;font-size:13px;font-weight:650}}
section{{margin-block:2rem}} table{{width:100%;border-collapse:collapse;background:white}}
th,td{{padding:.5rem;text-align:left;border-bottom:1px solid #d6dddf}}thead{{background:#163449;color:white}}
code{{overflow-wrap:anywhere}} :focus-visible{{outline:3px solid #8a5706;outline-offset:3px}}
</style></head>
<body><main><h1>GARP Phase III validation</h1>
<p>Internal consultation · 2 December 2026 · Public release held.</p>
<p>P05 uses fresh Codex research contexts. P06 uses deterministic lineage fixtures. The counts apply to the observed cohort.</p>
<label for="panel-input">Compare an outcome</label><select id="panel-input">{options}</select>
<svg id="comparative-chart" viewBox="0 0 510 210" role="img" aria-labelledby="chart-name chart-description"></svg>
<noscript><p>The data tables below provide all values.</p></noscript>
{"".join(table(panel) for panel in panels.values())}
<p>P05 scoring data SHA-256 <code>{identity(PHASE / "p05/analysis.json")}</code></p>
<p>P06 score SHA-256 <code>{identity(PHASE / "p06/evidence/results.json")}</code></p>
<script type="application/json" id="chart-data">{data}</script><script>{script}</script>
</main></body></html>
"""
    (PHASE / "dashboard.html").write_text(html)


def document(source, title):
    path = PROJECT / source
    text = path.read_text()
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    if text.lstrip().startswith("# "):
        text = re.sub(r"^\s*# [^\n]+\n", "", text, count=1)

    def convert(match):
        label, url = match.groups()
        if url.startswith(("#", "https://")):
            return match.group(0)
        if url.endswith("/dashboard.html"):
            return f"[{label}](/garp-phase-iii/compare/)"
        slug = ROUTES.get((path.parent / url).resolve())
        return f"[{label}](/garp-phase-iii/{slug}/)" if slug else label

    body = LINK.sub(convert, text).lstrip()
    return ('---\n' + f'title: "{title}"\n' + 'description: "Restricted GARP Institute review candidate."\n---\n\n' + body).encode()


def package():
    entries = {
        f"src/content/docs/garp-phase-iii/{slug}.md": document(source, title)
        for slug, (source, title) in PAGES.items()
    }
    entries["public/garp-phase-iii/compare/index.html"] = (PHASE / "dashboard.html").read_bytes()
    entries["REVIEW.md"] = (HERE / "README.md").read_bytes()
    entries["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(entries.items())
    ).encode()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w") as archive:
        for name, data in sorted(entries.items()):
            member = ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(OUTPUT) as archive:
        if archive.testzip() is not None:
            raise ValueError("review archive verification failed")
    print(f"{identity(OUTPUT)}  {OUTPUT}")


if __name__ == "__main__":
    dashboard(load(PHASE / "p05/analysis.json"), load(PHASE / "p06/evidence/results.json"))
    package()
