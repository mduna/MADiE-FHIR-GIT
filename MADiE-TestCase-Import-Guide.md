# MADiE FHIR Test Case Import Guide

This guide documents the structure and format required to generate test case files that can be imported into MADiE (Measure Authoring Development Integrated Environment).

## Overview

MADiE accepts test cases in a specific ZIP file format. Each test case is a FHIR Bundle containing patient data and related clinical resources used to validate measure logic.

## ZIP File Structure

The ZIP file must have the following structure:

```
test-cases.zip
├── .madie                          # Metadata file (required)
├── README.txt                      # Optional mapping file
├── {patient-uuid-1}/
│   └── MeasureName-Version-Title.json
├── {patient-uuid-2}/
│   └── MeasureName-Version-Title.json
└── ...
```

### Important Notes:
- Files must be at the **root level** of the ZIP (not inside a parent folder)
- Each test case folder is named with a UUID that matches the Patient resource ID
- Use **Unix line endings (LF)** for all files, not Windows (CRLF)

## .madie Metadata File

The `.madie` file is a JSON array containing metadata for each test case:

```json
[
  {
    "testCaseId": "24-character-hex-string",
    "patientId": "uuid-matching-folder-name",
    "title": "TestCaseTitle",
    "series": "",
    "description": "Description of what this test case validates"
  }
]
```

### Field Descriptions:

| Field | Description | Format |
|-------|-------------|--------|
| `testCaseId` | Unique identifier for the test case | 24 hex characters (MongoDB ObjectId style) |
| `patientId` | UUID matching the folder name and Patient.id | Standard UUID format |
| `title` | Test case name displayed in MADiE | String (no spaces recommended) |
| `series` | Test case grouping (can be empty) | String or empty `""` |
| `description` | Explanation of what the test case validates | String |

## Test Case JSON File

Each test case is a FHIR R4 Bundle with `type: "transaction"`.

### File Naming Convention

```
{MeasureName}-v{Version}-{Title}.json
```

Example: `ACHMeasureMing-v0.0.000-QualEncTypePassEncInpatient.json`

### Bundle Structure

```json
{
  "resourceType": "Bundle",
  "id": "unique-bundle-id",
  "type": "transaction",
  "entry": [
    {
      "fullUrl": "https://madie.cms.gov/Patient/{patient-uuid}",
      "resource": { /* Patient resource */ },
      "request": {
        "method": "PUT",
        "url": "Patient/{patient-uuid}"
      }
    },
    {
      "fullUrl": "https://madie.cms.gov/Encounter/{encounter-uuid}",
      "resource": { /* Encounter resource */ },
      "request": {
        "method": "PUT",
        "url": "Encounter/{encounter-uuid}"
      }
    }
    // ... additional resources
  ]
}
```

### Required Elements for Each Entry

1. **fullUrl**: `https://madie.cms.gov/{ResourceType}/{id}`
2. **resource**: The FHIR resource with appropriate QICore profile
3. **request**: Transaction request with `method: "PUT"` and `url: "{ResourceType}/{id}"`

## Patient Resource Requirements

The Patient resource must include:

```json
{
  "resourceType": "Patient",
  "id": "{uuid-matching-folder-name}",
  "meta": {
    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-patient"]
  },
  "extension": [
    {
      "url": "http://hl7.org/fhir/us/core/StructureDefinition/us-core-race",
      "extension": [
        {
          "url": "ombCategory",
          "valueCoding": {
            "system": "urn:oid:2.16.840.1.113883.6.238",
            "code": "2028-9",
            "display": "Asian"
          }
        },
        {"url": "text", "valueString": "Asian"}
      ]
    },
    {
      "url": "http://hl7.org/fhir/us/core/StructureDefinition/us-core-ethnicity",
      "extension": [
        {
          "url": "ombCategory",
          "valueCoding": {
            "system": "urn:oid:2.16.840.1.113883.6.238",
            "code": "2186-5",
            "display": "Not Hispanic or Latino"
          }
        },
        {"url": "text", "valueString": "Not Hispanic or Latino"}
      ]
    }
  ],
  "identifier": [
    {
      "type": {
        "coding": [{"system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "MR"}]
      },
      "system": "https://madie.cms.gov/",
      "value": "{patient-uuid}"
    }
  ],
  "name": [{"family": "SeriesName", "given": ["TestTitle"]}],
  "gender": "male",
  "birthDate": "1980-01-01"
}
```

## MeasureReport Resource (Required for Expected Values)

The MeasureReport resource is **required** to set expected population values for test cases. Without it, MADiE will import the test case but won't set expected values.

```json
{
  "resourceType": "MeasureReport",
  "id": "{uuid}",
  "meta": {
    "profile": ["http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/test-case-cqfm"]
  },
  "contained": [
    {
      "resourceType": "Parameters",
      "id": "{uuid}-parameters",
      "parameter": [
        {"name": "subject", "valueString": "{patient-uuid}"}
      ]
    }
  ],
  "extension": [
    {
      "url": "http://hl7.org/fhir/StructureDefinition/cqf-inputParameters",
      "valueReference": {"reference": "#{uuid}-parameters"}
    },
    {
      "url": "http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/cqfm-testCaseDescription",
      "valueMarkdown": "Description of what this test case validates"
    }
  ],
  "modifierExtension": [
    {
      "url": "http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/cqfm-isTestCase",
      "valueBoolean": true
    }
  ],
  "status": "complete",
  "type": "individual",
  "measure": "https://madie.cms.gov/Measure/{MeasureName}",
  "period": {"start": "2022-01-01", "end": "2022-01-31"},
  "group": [
    {
      "id": "Group_1",
      "population": [
        {
          "id": "InitialPopulation_1",
          "code": {
            "coding": [
              {
                "system": "http://terminology.hl7.org/CodeSystem/measure-population",
                "code": "initial-population",
                "display": "Initial Population"
              }
            ]
          },
          "count": 1  // Expected count: 1 for pass, 0 for fail
        }
      ],
      "measureScore": {"value": 0.0}
    }
  ],
  "evaluatedResource": [
    {"reference": "Patient/{patient-uuid}"},
    {"reference": "Encounter/{encounter-uuid}"}
    // ... all resources in the test case
  ]
}
```

### Expected Population Values

| Test Case Type | Expected IPP Count |
|---------------|-------------------|
| Pass test cases | `1` |
| Fail test cases | `0` |

## Common Resource Profiles (QICore 6.0.0)

| Resource Type | Profile URL |
|--------------|-------------|
| Patient | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-patient` |
| Encounter | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-encounter` |
| Condition | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-condition-encounter-diagnosis` |
| Coverage | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-coverage` |
| Observation (Lab) | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-observation-lab` |
| Observation (Vitals) | `http://hl7.org/fhir/StructureDefinition/vitalsigns` |
| MedicationRequest | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationrequest` |
| MedicationAdministration | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationadministration` |
| Procedure | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-procedure` |
| DiagnosticReport (Lab) | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-diagnosticreport-lab` |
| DiagnosticReport (Note) | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-diagnosticreport-note` |
| ServiceRequest | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-servicerequest` |
| Location | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-location` |
| Device | `http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-device` |

## Python Generator Script

The `generate_test_cases.py` script automates test case generation:

### Usage

```bash
python generate_test_cases.py
```

### Output
- Creates `{MeasureName}-v{Version}-FHIR-TestCases/` directory
- Generates individual test case folders with JSON files
- Creates `.madie` metadata file
- Creates `README.txt` mapping file
- Produces ready-to-import ZIP file

### Key Functions

```python
# Generate unique IDs
patient_id = str(uuid.uuid4())           # Folder name and Patient.id
test_case_id = uuid.uuid4().hex[:24]     # MongoDB-style ObjectId

# Save with Unix line endings
with open(filepath, 'w', newline='\n') as f:
    json.dump(bundle, f, indent=2)

# Create ZIP with files at root level
with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(test_cases_dir):
        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, test_cases_dir)
            zipf.write(file_path, rel_path)
```

## Common Issues and Solutions

### Issue: "Unable to find any valid test case json"

**Possible Causes:**
1. **Wrong ZIP structure** - Files inside parent folder instead of at root
2. **Invalid .madie format** - Must be JSON array, not object
3. **Wrong line endings** - Must use Unix LF, not Windows CRLF
4. **Patient ID mismatch** - Folder UUID must match Patient.id

**Solution:** Ensure ZIP structure has files at root:
```
✓ uuid/file.json
✗ FolderName/uuid/file.json
```

### Issue: Resources fail validation

**Solution:** Ensure all resources:
- Have appropriate QICore profile in `meta.profile`
- Include all required fields for the profile
- Use valid code systems and valuesets

## Example: Complete Test Case

```json
{
  "resourceType": "Bundle",
  "id": "abc123def456789012345678",
  "type": "transaction",
  "entry": [
    {
      "fullUrl": "https://madie.cms.gov/Patient/a82b8d27-6672-4086-968f-9c6d0e4abde5",
      "resource": {
        "resourceType": "Patient",
        "id": "a82b8d27-6672-4086-968f-9c6d0e4abde5",
        "meta": {
          "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-patient"]
        },
        "extension": [
          {
            "url": "http://hl7.org/fhir/us/core/StructureDefinition/us-core-race",
            "extension": [
              {"url": "ombCategory", "valueCoding": {"system": "urn:oid:2.16.840.1.113883.6.238", "code": "2028-9", "display": "Asian"}},
              {"url": "text", "valueString": "Asian"}
            ]
          },
          {
            "url": "http://hl7.org/fhir/us/core/StructureDefinition/us-core-ethnicity",
            "extension": [
              {"url": "ombCategory", "valueCoding": {"system": "urn:oid:2.16.840.1.113883.6.238", "code": "2186-5", "display": "Not Hispanic or Latino"}},
              {"url": "text", "valueString": "Not Hispanic or Latino"}
            ]
          }
        ],
        "identifier": [{"type": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "MR"}]}, "system": "https://madie.cms.gov/", "value": "a82b8d27-6672-4086-968f-9c6d0e4abde5"}],
        "name": [{"family": "TestSeries", "given": ["TestTitle"]}],
        "gender": "male",
        "birthDate": "1980-01-01"
      },
      "request": {"method": "PUT", "url": "Patient/a82b8d27-6672-4086-968f-9c6d0e4abde5"}
    },
    {
      "fullUrl": "https://madie.cms.gov/Encounter/8e908233-8f53-4814-8182-e9a3a6acb2d0",
      "resource": {
        "resourceType": "Encounter",
        "id": "8e908233-8f53-4814-8182-e9a3a6acb2d0",
        "meta": {
          "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-encounter"]
        },
        "status": "finished",
        "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "IMP", "display": "inpatient encounter"},
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "32485007", "display": "Hospital admission (procedure)"}]}],
        "subject": {"reference": "Patient/a82b8d27-6672-4086-968f-9c6d0e4abde5"},
        "period": {"start": "2022-01-05T08:00:00.000Z", "end": "2022-01-10T12:00:00.000Z"}
      },
      "request": {"method": "PUT", "url": "Encounter/8e908233-8f53-4814-8182-e9a3a6acb2d0"}
    }
  ]
}
```

## References

- [QICore Implementation Guide](http://hl7.org/fhir/us/qicore/)
- [US Core Implementation Guide](http://hl7.org/fhir/us/core/)
- [FHIR R4 Specification](https://hl7.org/fhir/R4/)
- [MADiE Documentation](https://www.emeasuretool.cms.gov/madie-mvp/)
