"""
OpenIPS — Patient-Owned, Offline-First HL7 FHIR R4 International Patient Summary (IPS) Exporter.
License: Apache-2.0
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

IPS_BUNDLE_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/Bundle-uv-ips"
IPS_COMPOSITION_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/Composition-uv-ips"
IPS_PATIENT_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/Patient-uv-ips"
IPS_CONDITION_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/Condition-uv-ips"
IPS_MEDICATION_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/MedicationStatement-uv-ips"
IPS_ALLERGY_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/AllergyIntolerance-uv-ips"
IPS_OBSERVATION_PROFILE = "http://hl7.org/fhir/uv/ips/StructureDefinition/Observation-results-laboratory-uv-ips"
LOINC_SYSTEM = "http://loinc.org"
SNOMED_SYSTEM = "http://snomed.info/sct"
ATC_SYSTEM = "http://www.whocc.no/atc"
UCUM_SYSTEM = "http://unitsofmeasure.org"

def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def _build_patient(record: Dict[str, Any], patient_id: str) -> Dict[str, Any]:
    p = record["patient"]
    resource: Dict[str, Any] = {
        "resourceType": "Patient",
        "id": patient_id,
        "meta": {"profile": [IPS_PATIENT_PROFILE]},
        "identifier": [{"system": p.get("identifier_system", "https://openips.org/ids/patient"), "value": p["identifier"]}],
        "active": True,
        "name": [{"use": "official", "family": p["family_name"], "given": p["given_names"]}],
        "gender": p.get("gender", "unknown"),
        "birthDate": p["birth_date"],
    }
    if p.get("language"):
        resource["communication"] = [{"language": {"coding": [{"system": "urn:ietf:bcp:47", "code": p["language"]}]}, "preferred": True}]
    return resource

def _build_author(record: Dict[str, Any], author_id: str) -> Dict[str, Any]:
    origin = record.get("origin_clinic", {})
    return {"resourceType": "Organization", "id": author_id, "name": origin.get("name", "Community Last-Mile Health Clinic"), "address": [{"country": origin.get("country", "VE")}]}

def _build_conditions(conditions: List[Dict[str, Any]], patient_urn: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    for cond in conditions:
        cid = str(uuid.uuid4())
        res: Dict[str, Any] = {
            "resourceType": "Condition", "id": cid, "meta": {"profile": [IPS_CONDITION_PROFILE]},
            "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": cond.get("clinical_status", "active")}]},
            "verificationStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status", "code": cond.get("verification_status", "confirmed")}]},
            "code": {"coding": [{"system": cond.get("system", SNOMED_SYSTEM), "code": cond["code"], "display": cond["display"]}], "text": cond["display"]},
            "subject": {"reference": patient_urn},
        }
        if cond.get("onset_date"):
            res["onsetDateTime"] = cond["onset_date"]
        entries.append({"fullUrl": f"urn:uuid:{cid}", "resource": res})
    return entries

def _build_medications(medications: List[Dict[str, Any]], patient_urn: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    if not medications:
        mid = str(uuid.uuid4())
        res = {
            "resourceType": "MedicationStatement", "id": mid, "meta": {"profile": [IPS_MEDICATION_PROFILE]},
            "status": "unknown",
            "medicationCodeableConcept": {"coding": [{"system": "http://hl7.org/fhir/uv/ips/CodeSystem/absent-unknown-uv-ips", "code": "no-medication-info", "display": "No information about medications"}]},
            "subject": {"reference": patient_urn},
        }
        return [{"fullUrl": f"urn:uuid:{mid}", "resource": res}]
    for med in medications:
        mid = str(uuid.uuid4())
        res = {
            "resourceType": "MedicationStatement", "id": mid, "meta": {"profile": [IPS_MEDICATION_PROFILE]},
            "status": med.get("status", "active"),
            "medicationCodeableConcept": {"coding": [{"system": med.get("system", ATC_SYSTEM), "code": med["code"], "display": med["display"]}], "text": med["display"]},
            "subject": {"reference": patient_urn},
        }
        if med.get("effective_start"):
            res["effectivePeriod"] = {"start": med["effective_start"]}
        if med.get("dosage_text"):
            res["dosage"] = [{"text": med["dosage_text"]}]
        entries.append({"fullUrl": f"urn:uuid:{mid}", "resource": res})
    return entries

def _build_allergies(allergies: List[Dict[str, Any]], patient_urn: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    if not allergies:
        aid = str(uuid.uuid4())
        res = {
            "resourceType": "AllergyIntolerance", "id": aid, "meta": {"profile": [IPS_ALLERGY_PROFILE]},
            "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical", "code": "active"}]},
            "code": {"coding": [{"system": "http://hl7.org/fhir/uv/ips/CodeSystem/absent-unknown-uv-ips", "code": "no-known-allergies", "display": "No known allergies"}]},
            "patient": {"reference": patient_urn},
        }
        return [{"fullUrl": f"urn:uuid:{aid}", "resource": res}]
    for alg in allergies:
        aid = str(uuid.uuid4())
        res = {
            "resourceType": "AllergyIntolerance", "id": aid, "meta": {"profile": [IPS_ALLERGY_PROFILE]},
            "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical", "code": "active"}]},
            "verificationStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification", "code": "confirmed"}]},
            "code": {"coding": [{"system": alg.get("system", SNOMED_SYSTEM), "code": alg["code"], "display": alg["display"]}], "text": alg["display"]},
            "patient": {"reference": patient_urn},
        }
        entries.append({"fullUrl": f"urn:uuid:{aid}", "resource": res})
    return entries

def _build_observations(labs: List[Dict[str, Any]], patient_urn: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    for lab in labs:
        oid = str(uuid.uuid4())
        res: Dict[str, Any] = {
            "resourceType": "Observation", "id": oid, "meta": {"profile": [IPS_OBSERVATION_PROFILE]},
            "status": "final",
            "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "laboratory", "display": "Laboratory"}]}],
            "code": {"coding": [{"system": LOINC_SYSTEM, "code": lab["loinc"], "display": lab["display"]}], "text": lab["display"]},
            "subject": {"reference": patient_urn},
            "effectiveDateTime": lab["date"],
        }
        if "value_quantity" in lab:
            vq = lab["value_quantity"]
            res["valueQuantity"] = {"value": vq["value"], "unit": vq["unit"], "system": UCUM_SYSTEM, "code": vq.get("ucum", vq["unit"])}
        elif "value_string" in lab:
            res["valueString"] = lab["value_string"]
        if lab.get("interpretation"):
            res["note"] = [{"text": lab["interpretation"]}]
        entries.append({"fullUrl": f"urn:uuid:{oid}", "resource": res})
    return entries

def _make_section(title: str, loinc_code: str, loinc_display: str, entry_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    section: Dict[str, Any] = {
        "title": title,
        "code": {"coding": [{"system": LOINC_SYSTEM, "code": loinc_code, "display": loinc_display}]},
        "text": {"status": "generated", "div": f'<div xmlns="http://www.w3.org/1999/xhtml"><p>{title}: {len(entry_list)} item(s)</p></div>'},
    }
    if entry_list:
        section["entry"] = [{"reference": e["fullUrl"]} for e in entry_list]
    else:
        section["emptyReason"] = {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/list-empty-reason", "code": "unavailable", "display": "Unavailable"}]}
    return section

def export_ips_bundle(record: Dict[str, Any]) -> Dict[str, Any]:
    timestamp = _now_iso()
    bundle_id, comp_id, patient_id, author_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    patient_urn, author_urn, comp_urn = f"urn:uuid:{patient_id}", f"urn:uuid:{author_id}", f"urn:uuid:{comp_id}"
    patient_res = _build_patient(record, patient_id)
    author_res = _build_author(record, author_id)
    med_entries = _build_medications(record.get("medications", []), patient_urn)
    allergy_entries = _build_allergies(record.get("allergies", []), patient_urn)
    cond_entries = _build_conditions(record.get("conditions", []), patient_urn)
    lab_entries = _build_observations(record.get("labs", []), patient_urn)
    sections = [
        _make_section("Medication Summary", "10160-0", "History of Medication use Narrative", med_entries),
        _make_section("Allergies and Intolerances", "48765-2", "Allergies and adverse reactions Document", allergy_entries),
        _make_section("Problem List", "11450-4", "Problem list - Reported", cond_entries),
    ]
    if lab_entries:
        sections.append(_make_section("Diagnostic Results", "30954-2", "Relevant diagnostic tests/laboratory data Narrative", lab_entries))
    composition_res = {
        "resourceType": "Composition", "id": comp_id, "meta": {"profile": [IPS_COMPOSITION_PROFILE]},
        "status": "final",
        "type": {"coding": [{"system": LOINC_SYSTEM, "code": "60591-5", "display": "Patient summary Document"}]},
        "subject": {"reference": patient_urn}, "date": timestamp, "author": [{"reference": author_urn}],
        "title": "International Patient Summary (OpenIPS)", "confidentiality": "N", "section": sections,
    }
    return {
        "resourceType": "Bundle", "id": bundle_id,
        "meta": {"lastUpdated": timestamp, "profile": [IPS_BUNDLE_PROFILE]},
        "identifier": {"system": "https://openips.org/bundles", "value": f"openips-{bundle_id[:8]}"},
        "type": "document", "timestamp": timestamp,
        "entry": [{"fullUrl": comp_urn, "resource": composition_res}, {"fullUrl": patient_urn, "resource": patient_res}, {"fullUrl": author_urn, "resource": author_res}] + med_entries + allergy_entries + cond_entries + lab_entries,
    }
