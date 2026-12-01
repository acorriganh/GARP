from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from toolkit.garp import Registry, file_digest, verify_manifest


WHEN = datetime(2026, 12, 1, tzinfo=timezone.utc)


class ToolkitTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.registry = Registry(self.root)
        self.registry.initialize()
        self.artifact = self.root / "artifact.txt"
        self.artifact.write_text("science\n")
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({"sha256": {self.artifact.name: file_digest(self.artifact)}}))

    def eligible_claim(self):
        add = self.registry.append
        add("protocol", "P1", {"scope": "test", "revision": "1", "status": "approved"})
        add("authority", "AUTH1", {"principal": "reviewer", "role": "release-reviewer", "scope": "test",
                                  "status": "active", "expires": "2099-12-01T00:00:00+00:00"})
        add("attempt", "RUN1", {"protocol": "P1", "authority": "AUTH1", "status": "passed"})
        add("evidence", "E1", {"attempt": "RUN1", "manifest": "manifest.json",
                               "manifest_sha256": file_digest(self.manifest), "origin": "local fixture"})
        add("qualification", "Q1", {"scope": "test", "instrument": "fixture-v1", "evidence": "E1", "status": "qualified"})
        add("claim", "C1", {"scope": "test", "protocol": "P1", "evidence": "E1", "qualification": "Q1",
                            "authority": "AUTH1", "instrument": "fixture-v1", "text": "Scoped result"})

    def test_exact_manifest_and_zero_byte_member(self):
        self.artifact.write_bytes(b"")
        self.manifest.write_text(json.dumps({"sha256": {self.artifact.name: file_digest(self.artifact)}}))
        self.assertEqual(verify_manifest(self.root, self.manifest.name)["verified"], 1)
        self.artifact.unlink()
        with self.assertRaises(ValueError):
            verify_manifest(self.root, self.manifest.name)

    def test_scope_and_integrity_eligible(self):
        self.eligible_claim()
        decision = self.registry.eligibility("C1", WHEN)
        self.assertTrue(decision["eligible"], decision)

    def test_archive_changes_hold_claim(self):
        self.eligible_claim()
        self.artifact.write_text("changed")
        self.assertIn("manifest mismatch: artifact.txt", self.registry.eligibility("C1", WHEN)["reasons"])

    def test_active_hold_survives_revocation(self):
        self.eligible_claim()
        self.registry.append("hold", "H1", {"scope": "test", "status": "active", "reason": "review"})
        _, records = self.registry.snapshot()
        authority = records[("authority", "AUTH1")]["data"]
        self.registry.append("authority", "AUTH1", {**authority, "status": "revoked"}, revise=True)
        reasons = self.registry.eligibility("C1", WHEN)["reasons"]
        self.assertIn("active hold H1", reasons)
        self.assertTrue(any("authority" in reason for reason in reasons))

    def test_exact_revision_and_expiry(self):
        self.eligible_claim()
        self.registry.append("protocol", "P1", {"scope": "test", "revision": "2", "status": "approved"}, revise=True)
        now = datetime(2100, 1, 1, tzinfo=timezone.utc)
        self.assertIn("stale referenced identity in claim C1", self.registry.eligibility("C1", now)["reasons"])
        self.assertTrue(any("expired" in reason for reason in self.registry.eligibility("C1", now)["reasons"]))

    def test_sequential_concurrent_deviations(self):
        defect = {"scope": "test", "description": "retained", "status": "open", "severity": "material"}
        with ThreadPoolExecutor(max_workers=4) as executor:
            indices = list(executor.map(lambda _: self.registry.append("deviation", None, defect)["id"], range(8)))
        self.assertEqual(sorted(indices), [f"DEV-{x:06d}" for x in range(1, 9)])

    def test_status_updates_keep_prior_records(self):
        self.eligible_claim()
        defect = {"scope": "test", "description": "retained", "status": "open", "severity": "material"}
        self.registry.append("deviation", None, defect)
        self.assertFalse(self.registry.eligibility("C1", WHEN)["eligible"])
        self.registry.append("capa", "CAPA1",
                             {"deviation": "DEV-000001", "action": "verify source", "status": "verified",
                              "verification": "restored original bytes"})
        self.registry.append("deviation", "DEV-000001", {**defect, "status": "closed"}, revise=True)
        self.assertTrue(self.registry.eligibility("C1", WHEN)["eligible"])
        rows, _ = self.registry.snapshot()
        self.assertEqual(sum(r["kind"] == "deviation" for r in rows), 2)

    def test_tampered_local_ledger_is_rejected(self):
        self.eligible_claim()
        data = json.loads(self.registry.journal.read_text())
        data[0]["data"]["scope"] = "elsewhere"
        self.registry.journal.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            self.registry.snapshot()

    def test_traversal_and_missing_cross_reference_rejected(self):
        with self.assertRaises(ValueError):
            verify_manifest(self.root, "../manifest.json")
        with self.assertRaises(ValueError):
            self.registry.append("attempt", "RUN0", {"protocol": "NO", "authority": "NO", "status": "failed"})

    def test_invalid_transition_does_not_replace_record(self):
        data = {"scope": "test", "status": "approved", "revision": "1"}
        self.registry.append("protocol", "P1", data)
        with self.assertRaises(ValueError):
            self.registry.append("protocol", "P1", {**data, "status": "active"}, revise=True)
        self.assertEqual(self.registry.snapshot()[1][("protocol", "P1")]["data"], data)


if __name__ == "__main__":
    unittest.main()
