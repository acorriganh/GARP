"""Verify the frozen BIO-004 archive and selected AUD-006 custody records."""

from hashlib import file_digest, sha256
import json
from pathlib import Path
from zipfile import ZipFile


CUSTODY = Path(__file__).resolve().parents[1] / "custody"


def verify():
    receipt = json.loads((CUSTODY / "intake.json").read_text())
    archive_path = CUSTODY / receipt["archive_original_relative_to_custody"]
    with archive_path.open("rb") as stream:
        archive_hash = file_digest(stream, "sha256").hexdigest()
    assert archive_path.stat().st_size == receipt["archive_bytes"]
    assert archive_hash == receipt["archive_sha256"]
    assert archive_hash == (CUSTODY / (archive_path.name + ".sha256")).read_text().split()[0]
    members = {}
    for line in (CUSTODY / "audit-members.sha256").read_text().splitlines():
        digest, member = line.split("  ", 1)
        assert member not in members
        members[member] = digest
    with ZipFile(archive_path) as archive:
        assert len(archive.namelist()) == len(members) == receipt["members"]
        assert set(archive.namelist()) == set(members)
        for member, digest in members.items():
            with archive.open(member) as stream:
                assert file_digest(stream, "sha256").hexdigest() == digest, member
    prefix = "evidence/arabidopsis-ascertainment/bio-004-001/"
    selected = list((CUSTODY / "selected-originals").iterdir())
    for path in selected:
        assert sha256(path.read_bytes()).hexdigest() == members[prefix + path.name]
    report = CUSTODY / "bio-004-submission.md"
    assert sha256(report.read_bytes()).hexdigest() == members["reports/2026-12-04-bio-004.md"]
    return {"archive_sha256": archive_hash, "members_verified": len(members), "exact_selected_records": len(selected) + 1}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
