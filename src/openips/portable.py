"""
OpenIPS — Portable Compact Packet Encoder/Decoder (zlib + base64url + SHA-256).
License: Apache-2.0
"""
from __future__ import annotations
import base64, hashlib, json, zlib
from typing import Any, Dict

def pack_portable_bundle(bundle: Dict[str, Any]) -> Dict[str, Any]:
    raw_bytes = json.dumps(bundle, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    compressed = zlib.compress(raw_bytes, level=9)
    b64 = base64.urlsafe_b64encode(compressed).decode("ascii")
    digest = hashlib.sha256(raw_bytes).hexdigest()
    return {
        "format": "openips-portable-v1",
        "standard": "HL7-FHIR-R4-IPS",
        "encoding": "zlib+base64url",
        "sha256": digest,
        "raw_bytes": len(raw_bytes),
        "compressed_bytes": len(compressed),
        "compression_ratio": round(len(compressed) / max(len(raw_bytes), 1), 3),
        "payload": b64,
    }

def unpack_portable_bundle(packet: Dict[str, Any]) -> Dict[str, Any]:
    if packet.get("format") != "openips-portable-v1":
        raise ValueError("Unsupported portable packet format.")
    compressed = base64.urlsafe_b64decode(packet["payload"].encode("ascii"))
    raw_bytes = zlib.decompress(compressed)
    if hashlib.sha256(raw_bytes).hexdigest() != packet.get("sha256"):
        raise ValueError("Integrity check failed: SHA-256 mismatch.")
    return json.loads(raw_bytes.decode("utf-8"))
