# CQL Review Against QICore v6.0.0 Authoring Patterns

This document reviews `ACHMeasureMing-0.0.000.cql` against the official CQL Authoring Patterns for QICore v6.0.0.

**Reference**: https://github.com/cqframework/CQL-Formatting-and-Usage-Wiki/wiki/Authoring-Patterns-QICore-v6.0.0

---

## Summary

| Category | Status | Notes |
|----------|--------|-------|
| Library Setup | ✅ Good | Correct QICore 6.0.0 usage |
| Encounter Logic | ✅ Good | Proper class matching patterns |
| Condition Profiles | ✅ Good | Correctly uses both profiles |
| Observation Profiles | ⚠️ Review | Missing status filters |
| Medication Logic | ⚠️ Review | doNotPerform is profile-fixed |
| Procedure Logic | ⚠️ Review | Missing status filter |
| DiagnosticReport | ⚠️ Review | Missing status filter |
| ServiceRequest | ⚠️ Review | doNotPerform and intent filters |
| Device Logic | ⚠️ Review | Missing status filter |

---

## Detailed Review

### 1. Library and Includes ✅ GOOD

```cql
using QICore version '6.0.0'
include QICoreCommon version '4.0.000' called QICoreCommon
include CQMCommon version '4.1.000' called CQMCommon
```

**Assessment**: Correct setup for QICore 6.0.0. Using QICoreCommon for fluent functions is best practice.

---

### 2. Encounter Logic ✅ GOOD

**Your Code (Lines 72-90)**:
```cql
define "Encounters with NHSN Inpatient Class":
  [Encounter] Enc
    where Enc.class ~ QICoreCommon."inpatient encounter"
      or Enc.class ~ QICoreCommon."inpatient acute"
      or Enc.class ~ QICoreCommon."inpatient non-acute"
      or Enc.class ~ QICoreCommon."short stay"
```

**Best Practice Pattern**:
```cql
[Encounter: class ~ QICoreCommon."virtual"]
```

**Assessment**: ✅ Correctly uses `~` (equivalence) operator for class matching with QICoreCommon codes. This is the recommended pattern.

**Status Filter**:
```cql
where QualifyingEncounters.status in {
  'in-progress', 'finished', 'triaged', 'onleave', 'entered-in-error'
}
```

**Assessment**: ✅ Good status filtering. The guide recommends `where Encounter.status = 'finished'` for completed encounters. Your broader status list is appropriate for an ACH measure that captures in-progress encounters.

---

### 3. Condition Profiles ✅ GOOD

**Your Code (Lines 115-116, 149-150)**:
```cql
define "Conditions":
  [ConditionEncounterDiagnosis]

define "SDE Condition":
  [ConditionProblemsHealthConcerns] Diagnosis
```

**Best Practice Pattern (Key Change in v6.0.0)**:
> QICore STU 6 now uses two distinct profiles:
> - **ConditionProblemsHealthConcerns**: Problem list items and health concerns
> - **ConditionEncounterDiagnosis**: Encounter-associated diagnoses

**Assessment**: ✅ Correctly uses both profiles for appropriate purposes.

**Suggestion**: Consider adding verification status filter per best practice:

```cql
// Current
[ConditionProblemsHealthConcerns] Diagnosis
  where exists(...)

// Recommended addition
[ConditionProblemsHealthConcerns] Diagnosis
  where (Diagnosis.verificationStatus is null
    or Diagnosis.verificationStatus !~ QICoreCommon."refuted"
    and Diagnosis.verificationStatus !~ QICoreCommon."entered-in-error")
    and exists(...)
```

---

### 4. Observation Profiles ⚠️ NEEDS STATUS FILTER

**Your Code (Lines 128-131, 469-497)**:
```cql
define "Observations":
  [SimpleObservation]
    union [LaboratoryResultObservation]
    union [ObservationClinicalResult]

define "SDE Observation Lab Category":
  [LaboratoryResultObservation] Obs
    where exists(...)
```

**Best Practice Pattern**:
```cql
["LaboratoryResultObservation"] O
  where O.status in { 'final', 'amended', 'corrected' }
```

**Assessment**: ⚠️ Missing status filter. The guide recommends filtering observations by status.

**Recommended Fix**:
```cql
define "SDE Observation Lab Category":
  [LaboratoryResultObservation] Obs
    where Obs.status in { 'final', 'amended', 'corrected' }
      and exists(
        "Initial Population" IP
          where "Normalize Interval"(Obs.effective) overlaps IP.period
      )
```

**Same applies to**:
- `"SDE Observation Vital Signs Category"` (Line 500)
- `"Observations"` definition (Line 128)

---

### 5. Medication Request ⚠️ REVIEW doNotPerform

**Your Code (Lines 408-436)**:
```cql
define "SDE Medication Request":
  [MedicationRequest] MedRequests
    where exists(...)
    return {
      ...
      doNotPerform: MedRequests.doNotPerform,
      ...
    }
```

**Best Practice Pattern**:
> "The `doNotPerform` element is fixed to false in MedicationRequest, so no testing needed."

**Assessment**:
- ⚠️ Including `doNotPerform` in return tuple is fine for SDE purposes, but know it will always be `false` per profile constraint
- ⚠️ Consider adding status and intent filters per best practice:

**Recommended Addition**:
```cql
define "SDE Medication Request":
  [MedicationRequest] MedRequests
    where MedRequests.status in { 'active', 'completed' }
      and MedRequests.intent = 'order'
      and exists(
        "Initial Population" IP
          where MedRequests.authoredOn during IP.period
      )
```

---

### 6. Medication Administration ⚠️ NEEDS STATUS FILTER

**Your Code (Lines 379-406)**:
```cql
define "SDE Medication Administration":
  [MedicationAdministration] MedAdministrations
    where exists(...)
```

**Best Practice Pattern**:
```cql
["MedicationAdministration"] VTEMedication
  where VTEMedication.status = 'completed'
```

**Recommended Fix**:
```cql
define "SDE Medication Administration":
  [MedicationAdministration] MedAdministrations
    where MedAdministrations.status = 'completed'
      and exists(...)
```

---

### 7. Procedure ⚠️ NEEDS STATUS FILTER

**Your Code (Lines 538-560)**:
```cql
define "SDE Procedure":
  [Procedure] Procedures
    where exists(...)
```

**Best Practice Pattern**:
```cql
["Procedure"] DeviceApplied
  where DeviceApplied.status = 'completed'
```

**Recommended Fix**:
```cql
define "SDE Procedure":
  [Procedure] Procedures
    where Procedures.status = 'completed'
      and exists(...)
```

---

### 8. ServiceRequest ⚠️ REVIEW doNotPerform AND FILTERS

**Your Code (Lines 564-601)**:
```cql
define "SDE Service Request":
  [ServiceRequest] ServiceRequests
    where exists(...)
    return {
      ...
      doNotPerform: ServiceRequests.doNotPerform,
      ...
    }
```

**Best Practice Pattern**:
```cql
["ServiceRequest"] DeviceOrdered
  where DeviceOrdered.status in { 'active', 'completed', 'on-hold' }
    and not exists (["TaskRejected"] TaskReject
      where TaskReject.focus.references(DeviceOrdered))
```

**Assessment**:
- ⚠️ `doNotPerform` should always be `false` per QICore constraint (same as MedicationRequest)
- ⚠️ Missing status and intent filters

**Recommended Fix**:
```cql
define "SDE Service Request":
  [ServiceRequest] ServiceRequests
    where ServiceRequests.status in { 'active', 'completed', 'on-hold' }
      and ServiceRequests.intent in { 'order', 'original-order', 'reflex-order', 'filler-order', 'instance-order' }
      and exists(...)
```

---

### 9. DiagnosticReport ⚠️ NEEDS STATUS FILTER

**Your Code (Lines 222-258)**:
```cql
define "SDE DiagnosticReport Lab":
  "DiagnosticReport Lab" dr
    where exists(...)

define "SDE DiagnosticReport Note":
  "DiagnosticReport Note" dr
    where (exists(dr.category Category where Category ~ "Radiology")...)
```

**Best Practice Pattern**:
```cql
["DiagnosticReportNote"] DR
  where DR.status in ('final', 'amended', 'corrected', 'appended')
```

**Recommended Fix**:
```cql
define "SDE DiagnosticReport Lab":
  "DiagnosticReport Lab" dr
    where dr.status in { 'final', 'amended', 'corrected', 'appended' }
      and exists(...)

define "SDE DiagnosticReport Note":
  "DiagnosticReport Note" dr
    where dr.status in { 'final', 'amended', 'corrected', 'appended' }
      and (exists(dr.category Category where Category ~ "Radiology")...)
```

---

### 10. Device ⚠️ NEEDS STATUS FILTER

**Your Code (Lines 202-218)**:
```cql
define "SDE Device":
  [Device] Devices
    where exists("Initial Population")
```

**Best Practice Pattern**:
```cql
["Device"] CPAPInUse
  where CPAPInUse.status = 'active'
```

**Recommended Fix**:
```cql
define "SDE Device":
  [Device] Devices
    where Devices.status = 'active'
      and exists("Initial Population")
```

---

### 11. Location Resolution ✅ GOOD

**Your Code (Lines 100, 134-142)**:
```cql
EncounterLocation.location.getLocation().type in "Inpatient, Emergency, and Observation Locations"
```

**Assessment**: ✅ Correctly uses `getLocation()` fluent function from CQMCommon to resolve Location references.

---

### 12. Interval Normalization ✅ GOOD

**Your Code (Lines 648-656)**:
```cql
define function "Normalize Interval"(choice Choice<DateTime, Interval<DateTime>>):
  case
    when choice is DateTime then
      Interval[choice as DateTime, choice as DateTime]
    when choice is Interval<DateTime> then
      choice as Interval<DateTime>
    else
      null as Interval<DateTime>
  end
```

**Assessment**: ✅ Good pattern for handling choice types. Consider using `CQMCommon` library functions if available.

---

## Recommended Changes Summary

### High Priority (Affects Data Quality)

1. **Add status filters to all clinical resources**:

| Resource | Add Filter |
|----------|------------|
| LaboratoryResultObservation | `status in { 'final', 'amended', 'corrected' }` |
| ObservationClinicalResult | `status in { 'final', 'amended', 'corrected' }` |
| MedicationAdministration | `status = 'completed'` |
| Procedure | `status = 'completed'` |
| DiagnosticReportLab | `status in { 'final', 'amended', 'corrected', 'appended' }` |
| DiagnosticReportNote | `status in { 'final', 'amended', 'corrected', 'appended' }` |
| Device | `status = 'active'` |
| MedicationRequest | `status in { 'active', 'completed' }` and `intent = 'order'` |
| ServiceRequest | `status in { 'active', 'completed', 'on-hold' }` |

### Medium Priority (Best Practice)

2. **Add verification status filter to Conditions**:
```cql
where Diagnosis.verificationStatus is null
  or (Diagnosis.verificationStatus !~ QICoreCommon."refuted"
    and Diagnosis.verificationStatus !~ QICoreCommon."entered-in-error")
```

### Low Priority (Documentation)

3. **Remove doNotPerform from SDE return tuples** (optional):
   - Since it's always `false`, it doesn't provide meaningful data
   - However, keeping it for completeness in SDE is acceptable

---

## Code Patterns Comparison

### Pattern 1: Value Set Retrieve with Status Filter

**Best Practice**:
```cql
[Encounter: "Office Visit"] OfficeVisit
  where OfficeVisit.status = 'finished'
    and OfficeVisit.period during "Measurement Period"
```

**Your Code**: ✅ Follows this pattern for encounters

---

### Pattern 2: Class-Based Retrieve with Equivalence

**Best Practice**:
```cql
[Encounter: class ~ QICoreCommon."virtual"]
```

**Your Code**: ✅ Correctly uses this pattern

---

### Pattern 3: Condition with prevalenceInterval()

**Best Practice**:
```cql
where Diabetes.prevalenceInterval() starts during "Measurement Period"
```

**Your Code**: ✅ Uses `prevalenceInterval() overlaps day of IP.period`

---

### Pattern 4: Category Matching with Exists

**Best Practice**:
```cql
exists(Obs.category Category where Category ~ "vital-signs")
```

**Your Code**: ✅ Correctly uses this pattern in "SDE Observation Vital Signs Category"

---

## Conclusion

Your CQL is well-structured and follows most QICore v6.0.0 patterns correctly. The main improvement needed is **adding status filters** to clinical resources to ensure only valid/final data is captured. This is important because:

1. **Data Quality**: Excludes preliminary, cancelled, or entered-in-error records
2. **Measure Intent**: Typically quality measures only count completed/final clinical activities
3. **Best Practice Alignment**: Matches the official authoring patterns

For an ACH (Acute Care Hospital) measure capturing SDEs for reporting, you may intentionally want broader status inclusion. If so, document this decision and consider which statuses are clinically appropriate for each resource type.
