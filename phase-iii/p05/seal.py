"""Commit to every assigned input, issued clock receipt and preserved output."""

from hashlib import sha256
from pathlib import Path
import sys


root = Path(sys.argv[1])
files = sorted(file for file in root.rglob("*") if file.is_file() and file.name != "SHA256SUMS")
if any("__pycache__" in file.parts for file in files):
    raise ValueError("unexpected Python cache artifact in case evidence")
content = "".join(f"{sha256(file.read_bytes()).hexdigest()}  {file.relative_to(root).as_posix()}\n" for file in files)
manifest = root / "SHA256SUMS"
if manifest.exists():
    if manifest.read_text() != content:
        raise ValueError("published evidence commitment differs from current artifacts")
else:
    manifest.write_text(content)
print(sha256(content.encode()).hexdigest())
