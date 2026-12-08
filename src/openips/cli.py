"""CLI for OpenIPS FHIR-IPS exporter, validator, and portable packer."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .exporter import export_ips_bundle
from .portable import pack_portable_bundle
from .validator import validate_ips_bundle

def main() -> int:
    parser = argparse.ArgumentParser(description="Export and validate HL7 FHIR R4 IPS bundles.")
    parser.add_argument("input_json", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("dist"))
    args = parser.parse_args()
    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else [data]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    all_ok = True
    for idx, rec in enumerate(records, start=1):
        case_id = rec.get("case_id", f"case-{idx}")
        bundle = export_ips_bundle(rec)
        report = validate_ips_bundle(bundle)
        packet = pack_portable_bundle(bundle)
        (args.out_dir / f"{case_id}.fhir-ips.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
        (args.out_dir / f"{case_id}.openips-packet.json").write_text(json.dumps(packet, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{'PASS' if report.valid else 'FAIL'}] {case_id}: entries={report.stats.get('total_entries')} raw={packet['raw_bytes']}B compressed={packet['compressed_bytes']}B")
        if not report.valid:
            all_ok = False
    return 0 if all_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
