# OpenIPS — Patient-Owned, Offline-First Clinical Records (HL7 FHIR R4 + IPS)

**OpenIPS** is an open-source, offline-first toolkit that converts lightweight clinical records from last-mile community clinics into standards-compliant **HL7 FHIR R4 International Patient Summary (IPS)** bundles (`http://hl7.org/fhir/uv/ips/StructureDefinition/Bundle-uv-ips`).

It is designed for environments where internet connectivity, electricity, clinic continuity, and cross-border access cannot be taken for granted — putting clinical continuity in the hands of the patient rather than locked inside a proprietary EHR or a single donor-funded database.

---

## Live Interactive Demo (Zero-Server, Offline-First)

Try the live browser-only prototype on GitHub Pages: **https://oncetrecefound.github.io/openips-fhir/**

---

## Why This Exists

Across collapsed health systems and forced migration corridors, millions of people living with HIV, tuberculosis, and chronic conditions lose their clinical history whenever they cross a border, a grant ends, or a clinic closes. Losing a viral load trajectory, resistance profile, or allergy history forces expensive repeat testing and causes dangerous treatment interruptions.

OpenIPS was born out of eight years operating free last-mile clinical infrastructure (16,168+ patients in follow-up, molecular diagnostics, and riverine outreach brigades). Its core thesis is simple:

- **Agency:** The patient holds a portable, verifiable clinical summary that works even if the originating clinic disappears.
- **Commons:** Built strictly on open international standards (**HL7 FHIR R4**, **IPS**, **LOINC**, **SNOMED CT**, **ATC**, **UCUM**) under an **Apache-2.0** license.
- **Offline-first & lightweight:** Runs without cloud dependencies, vendor lock-in, or recurring license fees.

---

## What Is Included in This Prototype

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **FHIR-IPS Exporter** | `src/openips/exporter.py` | Transforms simple clinic JSON records into HL7 FHIR R4 `Bundle` (`type: document`) conforming to `Bundle-uv-ips` with mandatory sections (`10160-0`, `48765-2`, `11450-4`) and lab results (`30954-2`). |
| **Offline IPS Validator** | `src/openips/validator.py` | Validates structural FHIR-IPS rules, LOINC section codes, single-patient integrity, and full internal `urn:uuid:` reference resolution offline. |
| **Portable Packet Encoder** | `src/openips/portable.py` | Compresses bundles (`zlib + base64url`) with SHA-256 integrity hashing for low-bandwidth transfer and QR/card storage (~1.7–1.9 KB). |
| **Zero-Server Web Demo** | `docs/index.html` | Interactive browser-only prototype (GitHub Pages) to generate, validate, and download FHIR-IPS bundles from synthetic cases with zero backend. |
| **Synthetic Clinical Cases** | `examples/synthetic_patients.json` | 3 realistic, **100% synthetic** cases (cross-border HIV viral suppression, remote molecular TB brigade, preventive PrEP continuity). |
| **Automated Tests** | `tests/test_openips.py` | Unit tests verifying IPS generation, structural validation, tamper detection, and missing-section rejection. |

> **Privacy Notice:** This repository contains **zero real patient data**. Every clinical record in `examples/` and `docs/` is 100% synthetic.

---

## Quickstart (Zero External Dependencies — Python 3.9+)

```bash
# 1. Run automated test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 2. Export, validate, and pack all synthetic clinical records
PYTHONPATH=src python3 -m openips.cli examples/synthetic_patients.json --out-dir dist/
```

---

## Roadmap (12-Month Open Infrastructure Plan)

1. **Q1:** Open FHIR-IPS implementation profile for HIV, TB, and primary care in crisis settings; automated validation against official HL7 FHIR Validator; patient-held encryption layer (AES-256-GCM / key derivation).
2. **Q2:** Offline-first mobile/browser reader & verifiable QR/smart-card portable summary generator; independent security & privacy audit.
3. **Q3:** Controlled field pilot across urban and remote riverine clinical settings, measuring consultation read time and cross-system interoperability.
4. **Q4:** Production v1.0 release (Apache-2.0), bilingual deployment toolkit for community clinics across the Global South, and open impact publication.

---

## Author & License

Created by **Elias El Hage** (Co-Founder & Technical Director, [Once Trece](https://oncetrece.org)).
Licensed under the **Apache License 2.0**. See [LICENSE](LICENSE).
