# ACHMeasureMing Test Case Documentation

This document describes all test cases generated for the ACHMeasureMing measure, explaining the naming convention, purpose, and expected outcomes.

## Naming Convention

Test case names follow the format: `{Series}{Title}`

- **Series**: Groups related test cases by the CQL definition or path being tested
- **Title**: Specific variation or scenario within that series

Example: `QualEncTypePassEncInpatient`
- Series: `QualEncTypePass` (Qualifying Encounter via Type - should Pass)
- Title: `EncInpatient` (using Encounter Inpatient type code)

---

## Test Case Summary Table (44 Total)

### 1. Qualifying Encounters - Type-Based Path (3 test cases)

Tests the CQL: `[Encounter: "Encounter Inpatient"] union [Encounter: "Emergency Department Visit"] union [Encounter: "Observation Services"]`

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `QualEncTypePassEncInpatient` | Encounter type in 'Encounter Inpatient' valueset | Verify encounters with SNOMED code `32485007` (Hospital admission) qualify via type-based retrieve | 1 |
| `QualEncTypePassEDVisit` | Encounter type in 'Emergency Department Visit' valueset | Verify encounters with SNOMED code `4525004` (ED visit) qualify via type-based retrieve | 1 |
| `QualEncTypePassObsServices` | Encounter type in 'Observation Services' valueset | Verify encounters with SNOMED code `448951000124107` (Observation services) qualify via type-based retrieve | 1 |

---

### 2. Qualifying Encounters - Class-Based Path (6 test cases)

Tests the CQL: `"Encounters with NHSN Inpatient Class"` and class equivalence `[Encounter: class ~ "emergency"]` / `[Encounter: class ~ "observation encounter"]`

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `QualEncClassPassNHSNClassIMP` | Class code IMP in NHSN Inpatient Encounter Class Codes | Verify encounters with class `IMP` (inpatient encounter) qualify via NHSN class matching | 1 |
| `QualEncClassPassNHSNClassACUTE` | Class code ACUTE in NHSN Inpatient Encounter Class Codes | Verify encounters with class `ACUTE` (inpatient acute) qualify via NHSN class matching | 1 |
| `QualEncClassPassNHSNClassNONAC` | Class code NONAC in NHSN Inpatient Encounter Class Codes | Verify encounters with class `NONAC` (inpatient non-acute) qualify via NHSN class matching | 1 |
| `QualEncClassPassNHSNClassSS` | Class code SS (short stay) in NHSN Inpatient Encounter Class Codes | Verify encounters with class `SS` (short stay) qualify via NHSN class matching | 1 |
| `QualEncClassPassClassEmer` | Class code EMER matches ~emergency | Verify encounters with class `EMER` qualify via equivalence matching to "emergency" code | 1 |
| `QualEncClassPassClassObs` | Class code OBSENC matches ~observation encounter | Verify encounters with class `OBSENC` qualify via equivalence matching to "observation encounter" code | 1 |

---

### 3. Qualifying Encounters - Status Tests (4 test cases)

Tests the CQL: `QualifyingEncounters.status in {'in-progress', 'finished', 'triaged', 'onleave', 'entered-in-error'}`

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `QualEncStatusPassStatusInProgress` | Encounter status 'in-progress' is valid | Verify status `in-progress` is accepted as valid qualifying status | 1 |
| `QualEncStatusPassStatusTriaged` | Encounter status 'triaged' is valid | Verify status `triaged` is accepted as valid qualifying status | 1 |
| `QualEncStatusPassStatusOnleave` | Encounter status 'onleave' is valid | Verify status `onleave` is accepted as valid qualifying status | 1 |
| `QualEncStatusPassStatusEIE` | Encounter status 'entered-in-error' is valid | Verify status `entered-in-error` is accepted as valid qualifying status | 1 |

---

### 4. Qualifying Encounters - Period Overlap Tests (2 test cases)

Tests the CQL: `QualifyingEncounters.period overlaps "Measurement Period"`

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `QualEncPeriodPassPeriodStartsInMP` | Encounter starts in MP, ends after MP | Verify encounter that starts during MP but ends after qualifies (partial overlap) | 1 |
| `QualEncPeriodPassPeriodEndsInMP` | Encounter starts before MP, ends in MP | Verify encounter that starts before MP but ends during qualifies (partial overlap) | 1 |

---

### 5. Qualifying Encounters - Fail Tests (4 test cases)

Tests negative scenarios where encounters should NOT qualify.

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `QualEncFailStatusCancelled` | Encounter status 'cancelled' is NOT valid | Verify status `cancelled` is rejected - encounter should not qualify | 0 |
| `QualEncFailPeriodBeforeMP` | Encounter entirely before MP fails | Verify encounter that ends before MP starts does not qualify (no overlap) | 0 |
| `QualEncFailPeriodAfterMP` | Encounter entirely after MP fails | Verify encounter that starts after MP ends does not qualify (no overlap) | 0 |
| `QualEncFailNoQualCriteria` | No qualifying type or class fails | Verify encounter with non-qualifying type AND non-qualifying class does not qualify | 0 |

---

### 6. Encounters with Patient Hospital Locations - Pass Tests (4 test cases)

Tests the CQL: `"Encounters with Patient Hospital Locations"` - the location-based qualification path using HSLOC codes from valueset `2.16.840.1.113762.1.4.1046.265`.

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `EncLocPassValidLoc` | Location type in valueset (HSLOC), overlapping period, valid status | Verify complete location-based qualification with valid HSLOC code, overlapping location period, and valid encounter status | 1 |
| `EncLocPassICU` | Location type Trauma Critical Care (HSLOC 1025-6) | Verify ICU location type `1025-6` qualifies encounter via location path | 1 |
| `EncLocPassED` | Location type Emergency Department (HSLOC 1108-0) | Verify ED location type `1108-0` qualifies encounter via location path | 1 |
| `EncLocPassStatusInProgress` | Location path with status 'in-progress' | Verify location path works with `in-progress` status (not just `finished`) | 1 |

---

### 7. Encounters with Patient Hospital Locations - Fail Tests (3 test cases)

Tests negative scenarios for the location-based path.

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `EncLocFailNonQualLoc` | Location NOT in valueset fails | Verify encounter with location type `1160-1` (Outpatient Clinic) does NOT qualify via location path | 0 |
| `EncLocFailNoLocation` | Encounter without location fails location path | Verify encounter with no location element does not qualify via location path (only via type/class if applicable) | 0 |
| `EncLocFailStatusCancelled` | Location path with invalid status fails | Verify location path correctly rejects `cancelled` status encounters | 0 |

---

### 8. Both Paths - Union Tests (2 test cases)

Tests the union of both qualification paths: `"Qualifying Encounters During Measurement Period" union "Encounters with Patient Hospital Locations"`

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `BothPathsPassTypeAndLoc` | Encounter qualifies via BOTH type and location paths | Verify encounter with qualifying type AND qualifying location is counted once (not duplicated in union) | 1 |
| `BothPathsPassMultiEnc` | Multiple encounters - one via each path | Verify multiple distinct encounters (one qualifying via type, one via location) are both counted | 2 |

---

### 9. Supplemental Data Element (SDE) Tests (16 test cases)

Tests each SDE definition to ensure the return tuple fields are populated and covered. Each SDE test includes a qualifying encounter plus the specific SDE resource.

| Test Case Name | Description | Goal | Expected IPP |
|----------------|-------------|------|--------------|
| `SDEPassCondition` | SDE Condition linked to IP encounter | Test `"SDE Condition"` - ConditionProblemsHealthConcerns with prevalenceInterval overlapping IP encounter period | 1 |
| `SDEPassCoverage` | SDE Coverage overlapping IP encounter | Test `"SDE Coverage"` - Coverage resource with period overlapping IP encounter period | 1 |
| `SDEPassDevice` | SDE Device | Test `"SDE Device"` - Device resource exists when IP exists (covers extension, type, patient, etc.) | 1 |
| `SDEPassObsLab` | SDE Observation Lab Category | Test `"SDE Observation Lab Category"` - LaboratoryResultObservation with effective time overlapping IP period | 1 |
| `SDEPassObsVitals` | SDE Observation Vital Signs Category | Test `"SDE Observation Vital Signs Category"` - ObservationClinicalResult with vital-signs category | 1 |
| `SDEPassMedAdmin` | SDE Medication Administration | Test `"SDE Medication Administration"` - MedicationAdministration with effective time overlapping IP period | 1 |
| `SDEPassMedRequest` | SDE Medication Request | Test `"SDE Medication Request"` - MedicationRequest with authoredOn during IP period | 1 |
| `SDEPassMedRef` | SDE Medication with Reference | Test `"SDE Medication"` - MedicationRequest with medication as Reference to separate Medication resource | 1 |
| `SDEPassProcedure` | SDE Procedure | Test `"SDE Procedure"` - Procedure with performed time overlapping IP period | 1 |
| `SDEPassDRLab` | SDE DiagnosticReport Lab | Test `"SDE DiagnosticReport Lab"` - DiagnosticReportLab with effective time overlapping IP period | 1 |
| `SDEPassDRNote` | SDE DiagnosticReport Note (Radiology, Pathology, Cardiology) | Test `"SDE DiagnosticReport Note"` - DiagnosticReportNote with Radiology/Pathology/Cardiology category | 1 |
| `SDEPassDROthers` | SDE DiagnosticReport Others (non-RAD/PATH/CARD) | Test `"SDE DiagnosticReport Others"` - DiagnosticReport NOT in Radiology/Pathology/Cardiology categories | 1 |
| `SDEPassServiceReq` | SDE Service Request | Test `"SDE Service Request"` - ServiceRequest with authoredOn during IP period | 1 |
| `SDEPassLocation` | SDE Location | Test `"SDE Location"` - Location resource from IP encounter location references | 1 |
| `SDEPassEncounter` | SDE Encounter - non-IP encounter overlapping IP | Test `"SDE Encounter"` - Non-IP encounter that overlaps IP encounter period (captured in SDE but not in IP) | 1 |
| `SDEPassComprehensive` | Comprehensive test with ALL SDEs populated | Test ALL SDEs together - includes every type of SDE resource to maximize CQL coverage | 1 |

---

## CQL Definitions Tested

### Core Encounter Logic

| CQL Definition | Test Cases |
|----------------|------------|
| `"Qualifying Encounters During Measurement Period"` | QualEncTypePass*, QualEncClassPass*, QualEncStatusPass*, QualEncPeriodPass*, QualEncFail* |
| `"Encounters with Patient Hospital Locations"` | EncLocPass*, EncLocFail* |
| `"Initial Population"` | All test cases (union of above) |
| `"Encounters with NHSN Inpatient Class"` | QualEncClassPassNHSNClass* |

### SDE Definitions

| CQL Definition | Test Cases |
|----------------|------------|
| `"SDE Condition"` | SDEPassCondition, SDEPassComprehensive |
| `"SDE Coverage"` | SDEPassCoverage, SDEPassComprehensive |
| `"SDE Device"` | SDEPassDevice, SDEPassComprehensive |
| `"SDE DiagnosticReport Lab"` | SDEPassDRLab, SDEPassComprehensive |
| `"SDE DiagnosticReport Note"` | SDEPassDRNote, SDEPassComprehensive |
| `"SDE DiagnosticReport Others"` | SDEPassDROthers, SDEPassComprehensive |
| `"SDE Encounter"` | SDEPassEncounter, SDEPassComprehensive |
| `"SDE IP Encounters"` | All Pass test cases |
| `"SDE Location"` | SDEPassLocation, EncLocPass*, SDEPassComprehensive |
| `"SDE Medication"` | SDEPassMedRef, SDEPassComprehensive |
| `"SDE Medication Administration"` | SDEPassMedAdmin, SDEPassComprehensive |
| `"SDE Medication Request"` | SDEPassMedRequest, SDEPassMedRef, SDEPassComprehensive |
| `"SDE Minimal Patient"` | All test cases |
| `"SDE Observation Lab Category"` | SDEPassObsLab, SDEPassComprehensive |
| `"SDE Observation Vital Signs Category"` | SDEPassObsVitals, SDEPassComprehensive |
| `"SDE Procedure"` | SDEPassProcedure, SDEPassComprehensive |
| `"SDE Service Request"` | SDEPassServiceReq, SDEPassComprehensive |

---

## Measurement Period

All test cases use the measurement period:
- **Start**: `2022-01-01T00:00:00.000Z`
- **End**: `2022-01-31T23:59:59.000Z`

Test case encounters and resources are timed relative to this period to test overlap scenarios.

---

## Key Valuesets Referenced

| Valueset Name | OID | Used In |
|---------------|-----|---------|
| Encounter Inpatient | 2.16.840.1.113883.3.666.5.307 | QualEncTypePassEncInpatient |
| Emergency Department Visit | 2.16.840.1.113883.3.117.1.7.1.292 | QualEncTypePassEDVisit |
| Observation Services | 2.16.840.1.113762.1.4.1111.143 | QualEncTypePassObsServices |
| NHSN Inpatient Encounter Class Codes | 2.16.840.1.113762.1.4.1046.274 | QualEncClassPassNHSNClass* |
| Inpatient, Emergency, and Observation Locations | 2.16.840.1.113762.1.4.1046.265 | EncLocPass*, EncLocFail* |

---

## HSLOC Codes Used (Location Types)

| Code | Display | Used In |
|------|---------|---------|
| 1025-6 | Trauma Critical Care | EncLocPassICU, SDEPassLocation |
| 1108-0 | Emergency Department | EncLocPassED |
| 1028-0 | Medical Cardiac Critical Care | EncLocPassValidLoc |
| 1160-1 | Outpatient Clinic (NON-qualifying) | EncLocFailNonQualLoc |

---

## Notes on Coverage Limitations

Some CQL fields cannot achieve 100% coverage due to QICore constraints:

1. **`MedicationRequest.doNotPerform`** - QICore constraint `dom-7` requires this field to be `false` if present. Since MADiE only counts truthy values as "covered", this field cannot be covered.

2. **`ServiceRequest.doNotPerform`** - Same constraint as MedicationRequest.

These limitations mean maximum achievable coverage is approximately 99%.
