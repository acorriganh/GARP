"""Check AUD-005 receipt identity and original report-to-result consistency."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile


AUDIT = Path(__file__).resolve().parents[1]
CUSTODY = AUDIT / "custody"
RUN = "evidence/yeast-replication/bio-003-001/"


def verify():
    receipt = json.loads((CUSTODY / "intake.json").read_text())
    path = CUSTODY / receipt["archive"]
    archive_bytes = path.read_bytes()
    assert len(archive_bytes) == receipt["bytes"]
    assert sha256(archive_bytes).hexdigest() == receipt["archive_sha256"]
    assert receipt["archive_sha256"] == path.with_suffix(".zip.sha256").read_text().split()[0]
    assert sha256((CUSTODY / "director-commission.md").read_bytes()).hexdigest() == receipt["commission_sha256"]
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        members = archive.namelist()
        assert len(members) == len(set(members)) == receipt["member_count"]
        hashes = {}
        for line in archive.read("SHA256SUMS").decode().splitlines():
            digest, member = line.split("  ", 1)
            assert member not in hashes
            assert sha256(archive.read(member)).hexdigest() == digest, member
            hashes[member] = digest
        assert set(members) == set(hashes) | {"SHA256SUMS"}
        assert len(hashes) == receipt["manifested_members"]
        ledger = json.loads(archive.read("research/compute.json"))["commissions"]["BIO-003"]
        results = json.loads(archive.read(RUN + "results.json"))
        bytes_in_subtree = sum(item.file_size for item in archive.infolist() if item.filename.startswith(RUN))
    cpu = round(sum(item["user_seconds"] + item["system_seconds"] for item in ledger["runs"]), 2)
    assert cpu == ledger["timed_cpu_seconds"]
    assert bytes_in_subtree == ledger["evidence_payload_bytes"]
    return {
        "archive_sha256": receipt["archive_sha256"],
        "members_verified": len(hashes),
        "supplier_resource_subtotal": {
            "cpu_seconds": cpu,
            "summed_stage_elapsed_seconds": round(sum(item["elapsed_seconds"] for item in ledger["runs"]), 2),
            "analysis_process_peak_rss_bytes": ledger["analysis_peak_rss_bytes"],
            "evidence_subtree_bytes": bytes_in_subtree,
            "declared_incremental_paid_spend": ledger["incremental_paid_spend"],
            "scope": ledger["scope"],
        },
        "report_precision_corrections": {
            "A_normalized_PSM_point": format(results["A"]["sensitivity"]["normalized_psm_response"]["estimate"], "+.3f"),
            "B_common_set_Christiano_point": format(results["B"]["sensitivity"]["common_christiano_lawless"]["estimate"], "+.3f"),
        },
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
