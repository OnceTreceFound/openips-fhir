import json
import unittest
from pathlib import Path

from openips import (
    export_ips_bundle,
    pack_portable_bundle,
    unpack_portable_bundle,
    validate_ips_bundle,
)

EXAMPLES_PATH = Path(__file__).resolve().parents[1] / "examples" / "synthetic_patients.json"


class TestOpenIPS(unittest.TestCase):
    def setUp(self) -> None:
        self.records = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))

    def test_all_synthetic_records_export_valid_ips(self) -> None:
        self.assertGreaterEqual(len(self.records), 3)
        for rec in self.records:
            bundle = export_ips_bundle(rec)
            report = validate_ips_bundle(bundle)
            self.assertTrue(report.valid, f"Failed for {rec['case_id']}: {report.errors}")
            self.assertEqual(bundle["resourceType"], "Bundle")
            self.assertEqual(bundle["type"], "document")
            self.assertEqual(bundle["entry"][0]["resource"]["resourceType"], "Composition")

    def test_portable_roundtrip_and_integrity(self) -> None:
        bundle = export_ips_bundle(self.records[0])
        packet = pack_portable_bundle(bundle)
        self.assertEqual(packet["format"], "openips-portable-v1")
        self.assertLess(packet["compressed_bytes"], packet["raw_bytes"])
        self.assertEqual(unpack_portable_bundle(packet), bundle)

    def test_tampered_portable_packet_fails_integrity(self) -> None:
        bundle = export_ips_bundle(self.records[0])
        packet = pack_portable_bundle(bundle)
        packet["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            unpack_portable_bundle(packet)

    def test_validator_catches_missing_mandatory_section(self) -> None:
        bundle = export_ips_bundle(self.records[0])
        comp = bundle["entry"][0]["resource"]
        comp["section"] = [
            s for s in comp["section"] if s["code"]["coding"][0]["code"] != "48765-2"
        ]
        report = validate_ips_bundle(bundle)
        self.assertFalse(report.valid)
        self.assertTrue(any("48765-2" in e for e in report.errors))


if __name__ == "__main__":
    unittest.main()
