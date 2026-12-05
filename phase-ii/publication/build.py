"""Produce a local review archive compatible with the existing Starlight content layout."""

from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "output/publication/garp-phase-ii-review.zip"
PAGES = {
    "volume-i-01": ("standard/volume-i.md", "Volume I · Consultation revision 0.1"),
    "volume-i-02": ("standard/volume-i-0.2.md", "Volume I · Proposed revision 0.2"),
    "annex-register-01": ("standard/annex-register.md", "Annex register · Consultation revision 0.1"),
    "annex-register-02": ("standard/annex-register-0.2.md", "Annex register · Proposed revision 0.2"),
    "toolkit": ("toolkit/README.md", "Implementation toolkit"),
    "phase-ii-review": ("phase-ii/publication/scientific-summary.md", "Phase II experimental validation"),
}
ROUTES = {(ROOT / source).resolve(): slug for slug, (source, _) in PAGES.items()}
LINK = re.compile(r'\[([^\]]+)\]\(([^ )]+)\)')


def page(source, title):
    path = ROOT / source
    text = path.read_text()
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    text = re.sub(r"^\s*# [^\n]+\n", "", text, count=1) if text.lstrip().startswith("# ") else text

    def replace(match):
        label, target = match.groups()
        if target == "comparison.png" and path.name == "scientific-summary.md":
            return f"[{label}](/garp-review/comparison.png)"
        if target.startswith("#"):
            return match.group(0)
        slug = ROUTES.get((path.parent / target).resolve())
        return f"[{label}](/garp-review/{slug}/)" if slug else label

    body = LINK.sub(replace, text).lstrip()
    return f'---\ntitle: "{title}"\ndescription: "GARP Institute Director review candidate."\n---\n\n' + body


def add(archive, name, data):
    entry = ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def main():
    resources = {
        f"src/content/docs/garp-review/{slug}.md": page(source, title).encode()
        for slug, (source, title) in PAGES.items()
    }
    resources["public/garp-review/comparison.png"] = (ROOT / "phase-ii/comparison.png").read_bytes()
    resources["REVIEW.md"] = (HERE / "README.md").read_bytes()
    manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(resources.items()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUT, "w") as archive:
        for name, data in sorted(resources.items()):
            add(archive, name, data)
        add(archive, "SHA256SUMS", manifest.encode())
    with ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise ValueError("review archive integrity check failed")
    print(f"{sha256(OUT.read_bytes()).hexdigest()}  {OUT}")


if __name__ == "__main__":
    main()
