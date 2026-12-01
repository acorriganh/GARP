"""Build the offline Director review package from an allowlist of GARP files."""

import argparse
from hashlib import sha256
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION = ROOT / "publication"
SOURCE = PUBLICATION / "site"
DIST = PUBLICATION / "dist"
PDF = Path("output/pdf/garp-volume-i-consultation-draft.pdf")
PACKAGE = ROOT / "output/publication/garp-website-consultation.zip"
RUN = Path("validation/evidence/PILOT-001")
ABLATION = Path("validation/evidence/ABLATION-001")
ANALYSIS = Path("validation/analysis")
DASHBOARD = ANALYSIS / "dashboard.html"
DOCUMENTS = {
    Path("standard/volume-i.md"): ("volume-i.html", "Good Agentic Research Practices — Volume I"),
    Path("standard/annex-register.md"): ("annexes.html", "Technical annex register"),
    Path("standard/implementation-templates.md"): ("implementation.html", "Implementation guidance and templates"),
    Path("standard/chi-crosswalk.md"): ("crosswalk.html", "Institutional source crosswalk"),
    Path("validation/protocol.md"): ("protocol.html", "Pilot protocol"),
    Path("validation/ablation-protocol.md"): ("ablation.html", "Exploratory control ablation addendum"),
    ANALYSIS / "report.md": ("report.html", "Statistical analysis report"),
    Path("validation/traceability.md"): ("traceability.html", "Requirement-to-evidence traceability"),
    Path("validation/challenge-register.md"): ("challenges.html", "Executed challenge register"),
    Path("validation/deviations.md"): ("deviations.html", "Programme deviation register"),
    Path("validation/resources.md"): ("resources.html", "Computational and credit consumption"),
    Path("validation/custody.md"): ("custody.html", "Verification and custody assessment"),
    Path("publication/limitations.md"): ("limitations.html", "Scope and known limitations"),
    Path("publication/register.md"): ("publications.html", "Research publication register"),
    Path("publication/revisions.md"): ("revisions.html", "Revision history and citation"),
    Path("publication/qualification.md"): ("qualification.html", "Qualification tools and pilot replay"),
}
RAW = {
    Path("standard/volume-i.md"): "downloads/volume-i.md",
    PDF: "downloads/garp-volume-i-consultation-draft.pdf",
    ANALYSIS / "analysis.json": "downloads/analysis.json",
    ANALYSIS / "verification.json": "downloads/verification.json",
    ABLATION / "result.json": "downloads/ablation-result.json",
    RUN / "SHA256SUMS": "downloads/evidence-SHA256SUMS",
}
ROUTES = {source: name for source, (name, _) in DOCUMENTS.items()}
ROUTES.update({DASHBOARD: "dashboard.html", **{path: name for path, name in RAW.items() if path not in ROUTES}})
EXISTING_ROUTES = {
    "downloads/garp-val-001-pilot.zip",
    "downloads/analysis.json",
    "downloads/evidence-SHA256SUMS",
}
LINK = re.compile(r' href="([^"]*)"')
FIXED_TIME = (2026, 12, 1, 0, 0, 0)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest_paths(manifest):
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe manifest member {name}")
        path = manifest.parent / relative
        if digest(path) != expected:
            raise ValueError(f"Hash mismatch for {path}")
        yield path


def make_zip(path, entries):
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(entries):
            member = ZipInfo(name, date_time=FIXED_TIME)
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, content, compress_type=ZIP_DEFLATED, compresslevel=9)


def zip_entry(path):
    return path.relative_to(ROOT).as_posix(), path.read_bytes()


def pilot_download(target):
    evidence = ROOT / RUN
    manifest = evidence / "SHA256SUMS"
    plan = json.loads((evidence / "plan.json").read_bytes())
    source_files = []
    for name, expected in plan["source_sha256"].items():
        path = ROOT / name
        if path.parent != ROOT / "validation/instrument" or digest(path) != expected:
            raise ValueError(f"Unrecognised or changed instrument source {name}")
        source_files.append(path)
    protocol = ROOT / "validation/protocol.md"
    if digest(protocol) != plan["protocol_sha256"]:
        raise ValueError("Frozen protocol content mismatch")
    ablation = ROOT / ABLATION
    ablation_manifest = ablation / "SHA256SUMS"
    ablation_plan = json.loads((ablation / "plan.json").read_bytes())
    ablation_code = ROOT / "validation/ablation.py"
    ablation_protocol = ROOT / "validation/ablation-protocol.md"
    for path in (ablation_code, ablation_protocol, *source_files):
        if digest(path) != ablation_plan["pinned_sources"][path.relative_to(ROOT).as_posix()]:
            raise ValueError(f"Frozen ablation source mismatch: {path.name}")
    if digest(manifest) != ablation_plan["pilot_manifest"]:
        raise ValueError("Ablation input manifest mismatch")
    files = [
        manifest, *manifest_paths(manifest), *source_files, protocol,
        ablation_manifest, *manifest_paths(ablation_manifest), ablation_code, ablation_protocol,
        ROOT / "validation/analyze.py", ROOT / "validation/verify.py",
        ROOT / "validation/traceability.md", ROOT / "validation/deviations.md",
        ROOT / ANALYSIS / "analysis.json", ROOT / ANALYSIS / "report.md", ROOT / ANALYSIS / "verification.json",
    ]
    readme = (PUBLICATION / "qualification.md").read_text(encoding="utf-8")
    readme = readme.split("## Check the sealed evidence", 1)[1]
    readme = "# GARP-VAL-001 pilot evidence and tools\n\n## Check the sealed evidence" + readme
    readme = readme.rsplit("\n[Protocol]", 1)[0].rstrip() + "\n"
    make_zip(target, [("README.md", readme.encode()), *(zip_entry(path) for path in files)])


def rewrite_links(body, source):
    def rewrite(match):
        href = unescape(match.group(1))
        parsed = urlsplit(href)
        if parsed.scheme in {"https", "http", "mailto"}:
            return match.group(0)
        if parsed.scheme or parsed.netloc:
            return ' class="restricted-source"'
        if not parsed.path or parsed.path in EXISTING_ROUTES:
            return match.group(0)
        source_path = (ROOT / source).parent
        target = (source_path / unquote(parsed.path)).resolve()
        if target.is_relative_to(ROOT):
            route = ROUTES.get(target.relative_to(ROOT))
            if route:
                anchor = f"#{parsed.fragment}" if parsed.fragment else ""
                return f' href="{escape(route + anchor, quote=True)}"'
        return ' class="restricted-source" title="Reference identified in the controlled source"'

    return LINK.sub(rewrite, body)


def document_page(title, body):
    label = escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <title>{label} | GARP Institute</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="masthead">
    <div class="frame bar">
      <a class="mark" href="index.html">GARP <span>Institute</span></a>
      <nav aria-label="Primary">
        <a href="volume-i.html">Volume I</a>
        <a href="annexes.html">Annexes</a>
        <a href="implementation.html">Implementation</a>
        <a href="dashboard.html">Results</a>
      </nav>
    </div>
  </header>
  <main class="frame document" id="main">
    <div class="notice" role="note">Director review copy · First Edition consultation package</div>
    {body}
  </main>
  <footer>
    <div class="frame foot">
      <strong>GARP Institute</strong>
      <nav aria-label="Publication status">
        <a href="limitations.html">Known limitations</a>
        <a href="revisions.html">Revision history</a>
      </nav>
    </div>
  </footer>
</body>
</html>
"""


def rendered_document(source, title):
    manuscript = source == Path("standard/volume-i.md")
    body = subprocess.check_output(
        ["pandoc", "-f", "markdown-raw_html", "-t", "html5",
         "--shift-heading-level-by=" + ("1" if manuscript else "0"), str(ROOT / source)],
        text=True,
    )
    if manuscript:
        body = (
            f"<h1>{escape(title)}</h1>"
            '<p class="lead">Fundamental Principles, Governance and Scientific Assurance</p>'
            '<p>First Edition, 2026 · Consultation draft 0.1</p>'
            + body
        )
    body = rewrite_links(body, source)
    table_start = '<div class="table-wrap" role="region" aria-label="Scrollable table" tabindex="0"><table'
    body = re.sub(r"<table(?=[\s>])", table_start, body).replace("</table>", "</table></div>")
    return document_page(title, body)


def rendered_dashboard():
    content = rewrite_links((ROOT / DASHBOARD).read_text(encoding="utf-8"), DASHBOARD)
    return (
        content.replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
        .replace("<main>", '<main>\n<nav aria-label="Publication"><a href="index.html">GARP Institute</a></nav>', 1)
    )


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        for attr in ("href", "src"):
            if attr in attributes:
                self.links.append(attributes[attr])


def validate_links(stage):
    pages = {}
    for path in sorted(stage.glob("*.html")):
        parser = PageLinks()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path] = parser
    for page, data in pages.items():
        for link in data.links:
            parsed = urlsplit(link)
            if parsed.scheme in {"https", "http", "mailto"}:
                continue
            if parsed.scheme or parsed.netloc:
                raise ValueError(f"Unexpected URL in {page.name}: {link}")
            target = (page.parent / unquote(parsed.path)).resolve() if parsed.path else page
            if not target.is_relative_to(stage) or not target.is_file():
                raise ValueError(f"Broken local link in {page.name}: {link}")
            if parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
                raise ValueError(f"Missing anchor in {page.name}: {link}")
    return len(pages)


def build():
    with TemporaryDirectory(prefix="garp-publication-", dir=PUBLICATION) as directory:
        state = Path(directory)
        stage = state / "dist"
        stage.mkdir()
        (stage / "downloads").mkdir()
        for asset in ("index.html", "style.css", "robots.txt"):
            shutil.copyfile(SOURCE / asset, stage / asset)
        for source, (name, title) in DOCUMENTS.items():
            (stage / name).write_text(rendered_document(source, title), encoding="utf-8")
        (stage / "dashboard.html").write_text(rendered_dashboard(), encoding="utf-8")
        for source, name in RAW.items():
            shutil.copyfile(ROOT / source, stage / name)
        pilot_download(stage / "downloads/garp-val-001-pilot.zip")
        downloads = sorted((stage / "downloads").iterdir())
        checksums = "".join(f"{digest(path)}  {path.name}\n" for path in downloads)
        (stage / "downloads/SHA256SUMS").write_text(checksums, encoding="utf-8")
        count = validate_links(stage)
        staged_package = state / PACKAGE.name
        make_zip(staged_package, [
            (path.relative_to(stage).as_posix(), path.read_bytes())
            for path in stage.rglob("*") if path.is_file()
        ])
        if DIST.exists():
            if not (DIST / ".garp-publication-build").is_file():
                raise ValueError(f"Refusing to replace non-generated directory {DIST}")
            shutil.rmtree(DIST)
        (stage / ".garp-publication-build").touch()
        stage.rename(DIST)
        PACKAGE.parent.mkdir(parents=True, exist_ok=True)
        staged_package.replace(PACKAGE)
        print(f"Checked local links across {count} HTML pages")
        print(DIST / "index.html")
        print(f"{digest(PACKAGE)}  {PACKAGE}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    build()


if __name__ == "__main__":
    main()
