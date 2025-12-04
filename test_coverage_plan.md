# ACHMeasureMing Test Coverage Plan

## CQL Expressions Requiring Test Coverage

### Initial Population Expressions (must have positive cases)
1. **"Qualifying Encounters During Measurement Period"** (line 85-93)
   - Test with: Encounter Inpatient
   - Test with: Emergency Department Visit
   - Test with: Observation Services
   - Test with: NHSN Inpatient Encounter Class Codes
   - Test with: class ~ "emergency" (EMER)
   - Test with: class ~ "observation encounter" (OBSENC)
   - Test status variations: in-progress, finished, triaged, onleave, entered-in-error
   - Test period overlaps: starts in MP, ends in MP, spans MP

2. **"Encounters with Patient Hospital Locations"** (line 98-105)
   - Test with: Encounter with location from "Inpatient, Emergency, and Observation Locations"
   - Test: Location period overlaps encounter period
   - Test status variations

3. **"Initial Population"** (line 107-109)
   - Union of above two - covered by tests above

### SDE Expressions (all must return data)

4. **"SDE Condition"** (line 155-179)
   - Requires: Condition with encounter-diagnosis category
   - Requires: Encounter reference matches IP encounter
   - Returns: Condition tuple with specified fields

5. **"SDE Coverage"** (line 186-209)
   - Requires: Coverage with period overlapping IP period
   - Returns: Coverage tuple

6. **"SDE Device"** (line 214-230)
   - Requires: Device resource exists with IP
   - Returns: Device tuple

7. **"SDE DiagnosticReport Lab"** (line 235-240)
   - Requires: DiagnosticReportLab with effective overlapping IP period
   - Returns: DiagnosticReport

8. **"SDE DiagnosticReport Note"** (line 242-272)
   - Requires: DiagnosticReportNote with category (Radiology OR Pathology OR Cardiology)
   - Requires: Effective overlapping IP period
   - Returns: DiagnosticReport tuple

9. **"SDE DiagnosticReport Others"** (line 274-305)
   - Requires: DiagnosticReport NOT in Radiology/Pathology/Cardiology categories
   - Requires: Effective overlapping IP period
   - Returns: DiagnosticReport tuple

10. **"SDE Encounter"** (line 310-337)
    - Requires: Encounter NOT in IP (CheckIP returns false)
    - Requires: Period overlaps IP period
    - Returns: Encounter tuple

11. **"SDE IP Encounters"** (line 339-362)
    - Requires: IP encounter exists
    - Returns: IP Encounter tuple

12. **"SDE Location"** (line 367-391)
    - Requires: Locations from IP encounters
    - Returns: Location tuple

13. **"SDE Medication Administration"** (line 396-421)
    - Requires: MedicationAdministration with effective overlapping IP period
    - Returns: MedicationAdministration tuple

14. **"SDE Medication Request"** (line 423-450)
    - Requires: MedicationRequest with authoredOn during IP period
    - Returns: MedicationRequest tuple

15. **"SDE Medication"** (line 452-472)
    - Requires: Medication referenced by MedRequest or MedAdmin
    - Returns: Medication tuple

16. **"SDE Observation Lab Category"** (line 478-508)
    - Requires: Observation with category ~ "laboratory"
    - Requires: Effective overlapping IP period
    - Returns: Observation tuple

17. **"SDE Observation Vital Signs Category"** (line 510-540)
    - Requires: Observation with category ~ "vital-signs"
    - Requires: Effective overlapping IP period
    - Returns: Observation tuple

18. **"SDE Procedure"** (line 546-567)
    - Requires: Procedure with performed overlapping IP period
    - Returns: Procedure tuple

19. **"SDE Service Request"** (line 572-608)
    - Requires: ServiceRequest with authoredOn during IP period
    - Returns: ServiceRequest tuple

20. **"SDE Minimal Patient"** (line 613-636)
    - Requires: Patient exists with IP
    - Returns: Patient tuple

21. **"SDE Specimen"** (line 645-646)
    - Returns empty set - SKIP

## Test Case Strategy

### Minimum Test Cases Needed:

1. **IPPPass_InpatientEncounter** - Encounter Inpatient type
2. **IPPPass_EDVisit** - Emergency Department Visit type
3. **IPPPass_ObservationServices** - Observation Services type
4. **IPPPass_NHSNClass** - NHSN Inpatient Encounter Class
5. **IPPPass_EmergencyClass** - Class = EMER
6. **IPPPass_ObservationClass** - Class = OBSENC
7. **IPPPass_WithLocation** - Encounter with hospital location
8. **IPPPass_StatusInProgress** - Status = in-progress
9. **IPPPass_StatusFinished** - Status = finished
10. **IPPPass_StatusTriaged** - Status = triaged
11. **IPPPass_PeriodStartsInMP** - Period starts in MP
12. **IPPPass_PeriodEndsInMP** - Period ends in MP
13. **SDEPass_AllResources** - Comprehensive test with ALL SDE resources returning data

### Comprehensive SDE Test (Test Case #13):
Must include ALL of the following resources:
- Patient (always required)
- Encounter (IP - Inpatient)
- Location (referenced by Encounter)
- Condition (with encounter-diagnosis category, linked to IP)
- Coverage (period overlaps IP)
- Device
- DiagnosticReport (Lab category)
- DiagnosticReport (Radiology category)
- DiagnosticReport (Other category)
- Encounter (non-IP, overlapping period)
- MedicationAdministration (effective during IP)
- MedicationRequest (authoredOn during IP)
- Medication (referenced by above)
- Observation (laboratory category)
- Observation (vital-signs category)
- Procedure (performed during IP)
- ServiceRequest (authoredOn during IP)

### Negative Test Cases:

14. **IPPFail_OutpatientEncounter** - Wrong encounter type
15. **IPPFail_StatusCancelled** - Wrong status
16. **IPPFail_BeforeMP** - Period before measurement period
17. **IPPFail_AfterMP** - Period after measurement period
18. **IPPFail_WrongLocationType** - Location not in value set

## Value Sets Required

1. `2.16.840.1.113762.1.4.1046.265` - Inpatient, Emergency, and Observation Locations
2. `2.16.840.1.113883.3.117.1.7.1.292` - Emergency Department Visit
3. `2.16.840.1.113883.3.666.5.307` - Encounter Inpatient
4. `2.16.840.1.113762.1.4.1111.143` - Observation Services
5. `2.16.840.1.113762.1.4.1046.274` - NHSN Inpatient Encounter Class Codes

## Measurement Period
Default: 2022-01-01T00:00:00.0 to 2022-01-31T23:59:59.0 (January 2022)
