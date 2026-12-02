"""Controlled local qualification cases for the 0.2 CLI."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from garp_v02 import Registry, register_extensions, validate_graph
from garp import file_digest


NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


class Prototype02(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        register_extensions()
        self.registry = Registry(self.root)
        self.registry.initialize()
        self.add = self.registry.append
        self.add("protocol", "P1", {"scope": "demo", "revision": "1", "status": "approved"})
        self.add("authority", "AUTHOR", self.authority("release-reviewer"))
        self.add("authority", "PUB", self.authority("publication-reviewer"))
        self.add("attempt", "RUN", {"protocol": "P1", "authority": "AUTHOR", "status": "passed"})
        (self.root / "result.txt").write_text("bounded result\n")
        (self.root / "empty").touch()
        self.files = {name: file_digest(self.root / name) for name in ("result.txt", "empty")}
        file = self.root / "manifest.json"
        file.write_text(json.dumps({"sha256": self.files}))
        self.add("evidence", "E1", {"attempt": "RUN", "manifest": "manifest.json",
                      "manifest_sha256": file_digest(file), "origin": "two local fixtures"})
        self.add("qualification", "Q1", {"scope": "demo", "instrument": "version1", "evidence": "E1", "status": "qualified"})
        self.add("claim", "C1", {"scope": "demo", "protocol": "P1", "evidence": "E1", "qualification": "Q1",
                    "authority": "AUTHOR", "instrument": "version1", "text": "scope-bound claim"})

    @staticmethod
    def authority(role, scope="demo"):
        return {"role": role, "scope": scope, "principal": "fixture",
                "status": "active", "expires": "2099-12-01T00:00:00+00:00"}

    def publication(self, filename="result.txt", authority="PUB"):
        member = self.root / filename
        if not member.exists():
            member.write_text("outside approved claim")
        path = self.root / "publish.json"
        path.write_text(json.dumps({"sha256": {filename: file_digest(member)}}))
        self.add("export", "EXP", {"claim": "C1", "authority": authority, "manifest": "publish.json",
                     "manifest_sha256": file_digest(path), "status": "approved"})

    def test_controlled_publication_allowlist_includes_only_approved_members(self):
        self.publication()
        output = self.root / "release-candidate.zip"
        self.registry.export("EXP", NOW, output)
        with ZipFile(output) as archive:
            self.assertEqual(set(archive.namelist()), {"result.txt", "GARP-EXPORT.json"})
            self.assertEqual(sha256(archive.read("result.txt")).hexdigest(), self.files["result.txt"])
        with self.assertRaises(FileExistsError):
            self.registry.export("EXP", NOW, output)

    def test_unrelated_artifact_and_ineligible_authority_cannot_export(self):
        self.publication("unapproved.txt", authority="AUTHOR")
        with self.assertRaisesRegex(ValueError, "publication reviewer"):
            self.registry.publication_members("EXP", NOW)
        _, records = self.registry.snapshot()
        record = records[("export", "EXP")]["data"]
        self.add("export", "EXP", {**record, "authority": "PUB"}, revise=True)
        with self.assertRaisesRegex(ValueError, "subset"):
            self.registry.publication_members("EXP", NOW)

    def test_active_hold_and_stale_record_prevent_publication(self):
        self.publication()
        self.add("hold", "HOLD", {"scope": "demo", "status": "active", "reason": "external restriction"})
        with self.assertRaisesRegex(ValueError, "held"):
            self.registry.publication_members("EXP", NOW)

    def test_interrupted_ledger_replacement_preserves_committed_prefix(self):
        committed = self.registry.journal.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError("interrupted replacement")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                self.add("risk", "R1", {"protocol": "P1", "tier": "T2", "rationale": "verified scope"})
        self.assertEqual(self.registry.journal.read_bytes(), committed)
        self.add("risk", "R1", {"protocol": "P1", "tier": "T2", "rationale": "verified scope"})

    def test_ambiguous_platform_paths_are_ineligible_for_export(self):
        extra = self.root / "note:2026.txt"
        extra.write_text("ordinary local filename")
        self.files[extra.name] = file_digest(extra)
        evidence_manifest = self.root / "manifest.json"
        evidence_manifest.write_text(json.dumps({"sha256": self.files}))
        _, snapshot = self.registry.snapshot()
        for kind, identifier in (("evidence", "E1"), ("qualification", "Q1"), ("claim", "C1")):
            data = dict(snapshot[(kind, identifier)]["data"])
            if kind == "evidence":
                data["manifest_sha256"] = file_digest(evidence_manifest)
            self.add(kind, identifier, data, revise=True)
        self.publication(extra.name)
        with self.assertRaisesRegex(ValueError, "portable"):
            self.registry.publication_members("EXP", NOW)

    def test_graph_declared_overlap_and_broken_paths(self):
        value = {"nodes": {"input": {"depends_on": [], "critical": True},
                           "first": {"depends_on": ["input"], "critical": False},
                           "second": {"depends_on": ["input"], "critical": False}},
                 "outputs": ["first", "second"], "complete": True}
        receipt = validate_graph(value)
        self.assertEqual(receipt["pairs"][0]["common_critical"], ["input"])
        path = self.root / "graph.json"
        path.write_text(json.dumps(value))
        self.add("dependency", "D1", {"claim": "C1", "graph": "graph.json", "graph_sha256": file_digest(path)})
        value["nodes"]["input"]["depends_on"] = ["first"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate_graph(value)
        value["nodes"]["input"]["depends_on"] = ["unknown"]
        with self.assertRaisesRegex(ValueError, "missing"):
            validate_graph(value)

    def test_resource_validation_risk_and_duplicate_record(self):
        payload = {"attempt": "RUN", "metric": "wall", "value": "0.001", "unit": "s", "basis": "measured"}
        self.add("resource", "TIME1", payload)
        with self.assertRaises(ValueError):
            self.add("resource", "TIME1", payload)
        with self.assertRaises(ValueError):
            self.add("resource", "TIME2", {**payload, "value": "NaN"})
        with self.assertRaises(ValueError):
            self.add("risk", "R", {"protocol": "P1", "tier": "T5", "rationale": "invalid"})
        with self.assertRaises(ValueError):
            self.add("qualification", "Q2", {"scope": "demo", "instrument": "version1",
                      "evidence": "E1", "status": "unknown"})

    def test_wrong_scope_expired_roles_and_archive_restoration(self):
        empty = self.root / "empty"
        empty.unlink()
        self.assertFalse(self.registry.eligibility("C1", NOW)["eligible"])
        empty.touch()
        self.assertTrue(self.registry.eligibility("C1", NOW)["eligible"])
        self.assertFalse(self.registry.eligibility("C1", datetime(2101, 1, 1, tzinfo=timezone.utc))["eligible"])
        self.add("authority", "AUTHOR", self.authority("release-reviewer", "elsewhere"), revise=True)
        self.assertFalse(self.registry.eligibility("C1", NOW)["eligible"])


if __name__ == "__main__":
    unittest.main()
