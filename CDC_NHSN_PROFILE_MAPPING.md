# CDC NHSN Profile Mapping for ACHMeasureMing

This document explains the relationship between QICore profiles used in CQL and CDC NHSN profiles used for submission.

---

## Question: Can CDC NHSN Profiles Be Added to QICore CQL?

**Answer: No** - Custom CDC NHSN profiles cannot be added to QICore data model retrieves in CQL.

---

## Why It Won't Work

### 1. QICore Model Binding

When you declare `using QICore version '6.0.0'`, the CQL engine uses the **QICore modelinfo** which defines:
- What profiles are available for retrieves
- What elements each profile has
- The mapping between CQL types and FHIR profiles

The QICore modelinfo only includes profiles defined in QICore (which extends US Core), not external profiles like CDC NHSN.

### 2. Profile-Based Retrieves Are Limited

In CQL, retrieves like `[ServiceRequest]` or `[MedicationRequest]` are bound to profiles defined in the modelinfo:

```cql
// This works - defined in QICore modelinfo
[ServiceRequest]

// This would NOT work - not in QICore modelinfo
[ACHServiceRequest]  // CDC profile not recognized
```

### 3. What CDC NHSN Measures Do Instead

Looking at measures like NHSNHypoglycemia, they:
1. Use standard QICore retrieves (`[ServiceRequest]`, `[MedicationRequest]`, etc.)
2. Return data with generic QICore profiles
3. The **submission/transformation layer** handles mapping to CDC profiles

---

## Alternatives

### Option 1: Document the Expected Profile (Recommended)

Add a comment in CQL noting the intended target profile:

```cql
// SDE Service Request
// Target profile for submission: http://www.cdc.gov/nhsn/fhirportal/dqm/ig/StructureDefinition/ach-monthly-servicerequest
define "SDE Service Request":
  [ServiceRequest] ServiceRequests
    where ...
```

### Option 2: Validate Profile in Test Cases

Ensure your test case JSON files use the CDC profile in the `meta.profile`:

```json
{
  "resourceType": "ServiceRequest",
  "meta": {
    "profile": [
      "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-servicerequest",
      "http://www.cdc.gov/nhsn/fhirportal/dqm/ig/StructureDefinition/ach-monthly-servicerequest"
    ]
  }
}
```

### Option 3: Post-Processing Transformation

The CQL outputs data, and a separate transformation step converts it to CDC NHSN format with appropriate profiles.

---

## Summary

| Approach | Feasibility |
|----------|-------------|
| Add CDC profile to CQL retrieve | ❌ Not possible |
| Add comment documenting target profile | ✅ Recommended |
| Add CDC profile to test case meta.profile | ✅ Works for validation |
| Post-processing transformation | ✅ Standard approach |

---

## Expected CDC NHSN Profile Mapping

Below is the mapping between CQL SDE definitions and their expected CDC NHSN target profiles:

| CQL SDE Definition | QICore Profile Used | CDC NHSN Target Profile |
|--------------------|---------------------|-------------------------|
| `"SDE Condition"` | `qicore-condition-problems-health-concerns` | `ach-monthly-condition` |
| `"SDE Coverage"` | `qicore-coverage` | `ach-monthly-coverage` |
| `"SDE Device"` | `qicore-device` | `ach-monthly-device` |
| `"SDE DiagnosticReport Lab"` | `qicore-diagnosticreport-lab` | `ach-monthly-diagnosticreport-lab` |
| `"SDE DiagnosticReport Note"` | `qicore-diagnosticreport-note` | `ach-monthly-diagnosticreport-note` |
| `"SDE Encounter"` | `qicore-encounter` | `ach-monthly-encounter` |
| `"SDE IP Encounters"` | `qicore-encounter` | `ach-monthly-encounter` |
| `"SDE Location"` | `qicore-location` | `ach-monthly-location` |
| `"SDE Medication"` | `qicore-medication` | `ach-monthly-medication` |
| `"SDE Medication Administration"` | `qicore-medicationadministration` | `ach-monthly-medicationadministration` |
| `"SDE Medication Request"` | `qicore-medicationrequest` | `ach-monthly-medicationrequest` |
| `"SDE Minimal Patient"` | `qicore-patient` | `ach-monthly-patient` |
| `"SDE Observation Lab Category"` | `qicore-observation-lab` | `ach-monthly-observation-lab` |
| `"SDE Observation Vital Signs Category"` | `qicore-observation-clinical-result` | `ach-monthly-observation-vitalsigns` |
| `"SDE Procedure"` | `qicore-procedure` | `ach-monthly-procedure` |
| `"SDE Service Request"` | `qicore-servicerequest` | `ach-monthly-servicerequest` |
| `"SDE Specimen"` | `us-core-specimen` | `ach-monthly-specimen` |

**Note**: The CDC NHSN profile URLs follow the pattern:
```
http://www.cdc.gov/nhsn/fhirportal/dqm/ig/StructureDefinition/{profile-name}
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        CQL Execution                             │
│  ┌───────────────┐    ┌───────────────┐    ┌───────────────┐   │
│  │ QICore 6.0.0  │ -> │  CQL Engine   │ -> │  SDE Tuples   │   │
│  │  modelinfo    │    │  (MADiE)      │    │  (Generic)    │   │
│  └───────────────┘    └───────────────┘    └───────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Transformation Layer                           │
│  ┌───────────────┐    ┌───────────────┐    ┌───────────────┐   │
│  │  SDE Tuples   │ -> │  Profile      │ -> │  CDC NHSN     │   │
│  │  (Generic)    │    │  Mapping      │    │  Resources    │   │
│  └───────────────┘    └───────────────┘    └───────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     NHSN Submission                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  Bundle with CDC NHSN Profiles                             │ │
│  │  - ach-monthly-servicerequest                              │ │
│  │  - ach-monthly-medicationrequest                           │ │
│  │  - ach-monthly-observation-lab                             │ │
│  │  - etc.                                                    │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## References

- CDC NHSN DQM IG: https://www.cdc.gov/nhsn/fhirportal/dqm/ig/
- QICore 6.0.0: http://hl7.org/fhir/us/qicore/STU6/
- CQL Authoring Patterns: https://github.com/cqframework/CQL-Formatting-and-Usage-Wiki/wiki/Authoring-Patterns-QICore-v6.0.0
