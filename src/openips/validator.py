"""
OpenIPS — Structural HL7 FHIR R4 + International Patient Summary (IPS) Validator.
License: Apache-2.0
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Set

REQUIRED_IPS_SECTIONS = {
    "10160-0": "Medication Summary",
    "48765-2": "Allergies and Intolerances",
    "11450-4": "Problem List",
}

@dataclass
class ValidationReport:
    valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)

def _collect_references(obj: Any, refs: Set[str]) -> None:
    if isinstance(obj, dict):
        if "reference" in obj and isinstance(obj["reference"], str):
            refs.add(obj["reference"])
        for val in obj.values():
            _collect_references(val, refs)
    elif isinstance(obj, list):
        for item in obj:
            _collect_references(item, refs)

def validate_ips_bundle(bundle: Dict[str, Any]) -> ValidationReport:
    errors: List[str] = []
    warnings: List[str] = []
    if bundle.get("resourceType") != "Bundle":
        errors.append("Root resourceType must be 'Bundle'.")
    if bundle.get("type") != "document":
        errors.append("IPS Bundle.type must be 'document'.")
    if not bundle.get("identifier"):
        errors.append("IPS Bundle.identifier is mandatory.")
    if not bundle.get("timestamp"):
        errors.append("IPS Bundle.timestamp is mandatory.")
    entries = bundle.get("entry")
    if not isinstance(entries, list) or len(entries) < 2:
        errors.append("IPS Bundle must contain at least Composition and Patient entries.")
        return ValidationReport(valid=False, errors=errors, warnings=warnings)
    first_res = entries[0].get("resource", {})
    if first_res.get("resourceType") != "Composition":
        errors.append("First entry of a FHIR document Bundle must be a Composition resource.")
    else:
        codings = first_res.get("type", {}).get("coding", [])
        if not any(c.get("system") == "http://loinc.org" and c.get("code") == "60591-5" for c in codings):
            errors.append("Composition.type must include LOINC 60591-5.")
        found_sections: Set[str] = set()
        for sec in first_res.get("section", []):
            for c in sec.get("code", {}).get("coding", []):
                if c.get("system") == "http://loinc.org" and c.get("code"):
                    found_sections.add(c["code"])
            if not sec.get("entry") and not sec.get("emptyReason"):
                errors.append(f"Section '{sec.get('title', 'unnamed')}' must have entries or emptyReason.")
        for code, label in REQUIRED_IPS_SECTIONS.items():
            if code not in found_sections:
                errors.append(f"Missing mandatory IPS section: {label} (LOINC {code}).")
    full_urls: Set[str] = set()
    resource_counts: Dict[str, int] = {}
    for idx, entry in enumerate(entries):
        fu = entry.get("fullUrl")
        res = entry.get("resource", {})
        if not fu:
            errors.append(f"Entry[{idx}] is missing fullUrl.")
        elif fu in full_urls:
            errors.append(f"Duplicate fullUrl detected: {fu}.")
        else:
            full_urls.add(fu)
        rtype = res.get("resourceType", "Unknown")
        resource_counts[rtype] = resource_counts.get(rtype, 0) + 1
    if resource_counts.get("Patient", 0) != 1:
        errors.append(f"IPS Bundle must contain exactly 1 Patient resource.")
    all_refs: Set[str] = set()
    _collect_references(bundle, all_refs)
    for ref in sorted(all_refs):
        if ref.startswith("urn:uuid:") and ref not in full_urls:
            errors.append(f"Unresolved internal reference: {ref}.")
    if "Observation" not in resource_counts:
        warnings.append("No diagnostic Observations included.")
    return ValidationReport(valid=len(errors) == 0, errors=errors, warnings=warnings, stats={"total_entries": len(entries), "resource_counts": resource_counts, "resolved_references": len(all_refs)})
