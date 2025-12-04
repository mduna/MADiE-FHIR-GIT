#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ACHMeasureMing Test Case Generator

Generates comprehensive FHIR test cases covering all CQL expressions and SDEs.
Each test case is designed to test ONE specific CQL definition path.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
import uuid
import os
import zipfile
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Measurement Period
MP_START = "2022-01-01T00:00:00.000Z"
MP_END = "2022-01-31T23:59:59.000Z"

# =============================================================================
# CODE DEFINITIONS
# =============================================================================

CODES = {
    # "Encounter Inpatient" valueset (2.16.840.1.113883.3.666.5.307) - SNOMED procedure codes
    "encounter_inpatient": [
        {"system": "http://snomed.info/sct", "code": "32485007", "display": "Hospital admission (procedure)"}
    ],
    # "Emergency Department Visit" valueset (2.16.840.1.113883.3.117.1.7.1.292)
    "emergency_department": [
        {"system": "http://snomed.info/sct", "code": "4525004", "display": "Emergency department patient visit (procedure)"}
    ],
    # "Observation Services" valueset (2.16.840.1.113762.1.4.1111.143)
    "observation_services": [
        {"system": "http://snomed.info/sct", "code": "448951000124107", "display": "Observation services (procedure)"}
    ],
    # Non-qualifying encounter type - NOT in any of the qualifying valuesets
    "non_qualifying_encounter": [
        {"system": "http://snomed.info/sct", "code": "281036007", "display": "Follow-up consultation (procedure)"}
    ],
    # "Inpatient, Emergency, and Observation Locations" valueset (2.16.840.1.113762.1.4.1046.265)
    # Uses HSLOC codes (CDC Healthcare Service Location codes)
    "location_types": [
        {"system": "https://www.cdc.gov/nhsn/cdaportal/terminology/codesystem/hsloc.html", "code": "1025-6", "display": "Trauma Critical Care"},
        {"system": "https://www.cdc.gov/nhsn/cdaportal/terminology/codesystem/hsloc.html", "code": "1108-0", "display": "Emergency Department"},
        {"system": "https://www.cdc.gov/nhsn/cdaportal/terminology/codesystem/hsloc.html", "code": "1028-0", "display": "Medical Cardiac Critical Care"}
    ],
    # Non-qualifying location type - NOT in "Inpatient, Emergency, and Observation Locations"
    "non_qualifying_location": [
        {"system": "https://www.cdc.gov/nhsn/cdaportal/terminology/codesystem/hsloc.html", "code": "1160-1", "display": "Outpatient Clinic"}
    ],
    "condition_codes": [
        {"system": "http://snomed.info/sct", "code": "44054006", "display": "Diabetes mellitus type 2 (disorder)"},
        {"system": "http://snomed.info/sct", "code": "59621000", "display": "Essential hypertension (disorder)"}
    ],
    "lab_obs_codes": [
        {"system": "http://loinc.org", "code": "2339-0", "display": "Glucose [Mass/volume] in Blood"},
        {"system": "http://loinc.org", "code": "2345-7", "display": "Glucose [Mass/volume] in Serum or Plasma"}
    ],
    "vital_signs_codes": [
        {"system": "http://loinc.org", "code": "8867-4", "display": "Heart rate"},
        {"system": "http://loinc.org", "code": "8480-6", "display": "Systolic blood pressure"}
    ],
    "medication_codes": [
        {"system": "http://www.nlm.nih.gov/research/umls/rxnorm", "code": "860975", "display": "insulin human, isophane 70 UNT/ML / insulin human, regular 30 UNT/ML Injectable Suspension"}
    ],
    "procedure_codes": [
        {"system": "http://snomed.info/sct", "code": "80146002", "display": "Appendectomy (procedure)"}
    ],
    "diagnostic_report_codes": [
        {"system": "http://loinc.org", "code": "58410-2", "display": "CBC panel - Blood by Automated count"}
    ],
    "service_request_codes": [
        {"system": "http://loinc.org", "code": "24323-8", "display": "Comprehensive metabolic 2000 panel - Serum or Plasma"}
    ]
}


# =============================================================================
# FHIR BUNDLE GENERATOR CLASS
# =============================================================================

class FHIRBundleGenerator:
    """Generates FHIR Bundles for test cases"""

    def __init__(self, test_case_name: str, patient_id: str = None):
        self.test_case_name = test_case_name
        self.patient_id = patient_id or str(uuid.uuid4())
        self.bundle = {
            "resourceType": "Bundle",
            "id": str(uuid.uuid4()).replace("-", "")[:24],
            "type": "transaction",
            "entry": []
        }

    def add_patient(self) -> str:
        """Add Patient resource"""
        patient = {
            "fullUrl": f"https://madie.cms.gov/Patient/{self.patient_id}",
            "resource": {
                "resourceType": "Patient",
                "id": self.patient_id,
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
                                    "display": "Asian",
                                    "userSelected": True
                                }
                            },
                            {
                                "url": "text",
                                "valueString": "Asian"
                            }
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
                                    "display": "Not Hispanic or Latino",
                                    "userSelected": True
                                }
                            },
                            {
                                "url": "text",
                                "valueString": "Not Hispanic or Latino"
                            }
                        ]
                    }
                ],
                "identifier": [
                    {
                        "type": {
                            "coding": [
                                {
                                    "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                                    "code": "MR"
                                }
                            ]
                        },
                        "system": "https://madie.cms.gov/",
                        "value": self.patient_id
                    }
                ],
                "active": True,
                "name": [
                    {
                        "use": "official",
                        "family": "TestPatient",
                        "given": [self.test_case_name]
                    }
                ],
                "telecom": [
                    {
                        "system": "phone",
                        "value": "555-123-4567",
                        "use": "home"
                    },
                    {
                        "system": "email",
                        "value": "patient@example.com",
                        "use": "home"
                    }
                ],
                "gender": "male",
                "birthDate": "1980-01-01",
                "deceasedDateTime": "2099-12-31",
                "address": [
                    {
                        "use": "home",
                        "type": "physical",
                        "line": ["123 Main Street"],
                        "city": "Boston",
                        "state": "MA",
                        "postalCode": "02101",
                        "country": "USA"
                    }
                ],
                "maritalStatus": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/v3-MaritalStatus",
                        "code": "M",
                        "display": "Married"
                    }]
                },
                "multipleBirthInteger": 2,
                "contact": [
                    {
                        "relationship": [{
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0131",
                                "code": "N",
                                "display": "Next-of-Kin"
                            }]
                        }],
                        "name": {
                            "family": "Contact",
                            "given": ["Emergency"]
                        },
                        "telecom": [{
                            "system": "phone",
                            "value": "555-987-6543",
                            "use": "home"
                        }]
                    }
                ],
                "communication": [
                    {
                        "language": {
                            "coding": [{
                                "system": "urn:ietf:bcp:47",
                                "code": "en",
                                "display": "English"
                            }]
                        },
                        "preferred": True
                    }
                ],
                "photo": [
                    {
                        "contentType": "image/png",
                        "data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
                    }
                ],
                "generalPractitioner": [{"reference": "Practitioner/gp-001"}],
                "managingOrganization": {"reference": "Organization/managing-org-001"},
                "link": [
                    {
                        "other": {"reference": "Patient/related-patient-001"},
                        "type": "seealso"
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Patient/{self.patient_id}"
            }
        }
        self.bundle["entry"].append(patient)
        return self.patient_id

    def add_encounter(self, start: str, end: str,
                     status: str = "finished",
                     class_code: str = "AMB",
                     class_display: str = None,
                     type_coding: list = None,
                     location_id: str = None) -> str:
        """Add Encounter resource with all SDE fields populated"""
        encounter_id = str(uuid.uuid4())

        # Default type coding if none specified (required by QICore 6.0.0)
        if type_coding is None:
            type_coding = CODES["non_qualifying_encounter"]

        # Map class codes to proper display values
        class_display_map = {
            "IMP": "inpatient encounter",
            "ACUTE": "inpatient acute",
            "NONAC": "inpatient non-acute",
            "SS": "short stay",
            "EMER": "emergency",
            "OBSENC": "observation encounter",
            "AMB": "ambulatory"
        }
        if class_display is None:
            class_display = class_display_map.get(class_code, "ambulatory")

        encounter = {
            "fullUrl": f"https://madie.cms.gov/Encounter/{encounter_id}",
            "resource": {
                "resourceType": "Encounter",
                "id": encounter_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-encounter"]
                },
                "identifier": [
                    {
                        "system": "https://madie.cms.gov/encounter-id",
                        "value": encounter_id
                    }
                ],
                "status": status,
                "statusHistory": [
                    {
                        "status": "arrived",
                        "period": {
                            "start": start,
                            "end": start
                        }
                    }
                ],
                "class": {
                    "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                    "code": class_code,
                    "display": class_display
                },
                "classHistory": [
                    {
                        "class": {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                            "code": class_code,
                            "display": class_display
                        },
                        "period": {
                            "start": start,
                            "end": end
                        }
                    }
                ],
                "type": [
                    {
                        "coding": type_coding
                    }
                ],
                "serviceType": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "394802001",
                            "display": "General medicine"
                        }
                    ]
                },
                "priority": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ActPriority",
                            "code": "R",
                            "display": "routine"
                        }
                    ]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "period": {
                    "start": start,
                    "end": end
                },
                "length": {
                    "value": 5,
                    "unit": "days",
                    "system": "http://unitsofmeasure.org",
                    "code": "d"
                },
                "reasonCode": [
                    {
                        "coding": [
                            {
                                "system": "http://snomed.info/sct",
                                "code": "44054006",
                                "display": "Diabetes mellitus type 2"
                            }
                        ]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{encounter_id[:8]}"}],
                "diagnosis": [
                    {
                        "condition": {"reference": f"Condition/diag-{encounter_id[:8]}"},
                        "use": {
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/diagnosis-role",
                                "code": "AD",
                                "display": "Admission diagnosis"
                            }]
                        },
                        "rank": 1
                    }
                ],
                "account": [{"reference": f"Account/acct-{encounter_id[:8]}"}],
                "hospitalization": {
                    "dischargeDisposition": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/discharge-disposition",
                                "code": "home",
                                "display": "Home"
                            }
                        ]
                    }
                },
                "partOf": {"reference": f"Encounter/parent-{encounter_id[:8]}"},
                "location": [
                    {
                        "location": {
                            "reference": f"Location/{location_id if location_id else 'default-loc-' + encounter_id[:8]}"
                        },
                        "status": "active",
                        "physicalType": {
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/location-physical-type",
                                "code": "ro",
                                "display": "Room"
                            }]
                        },
                        "period": {
                            "start": start,
                            "end": end
                        }
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Encounter/{encounter_id}"
            }
        }

        self.bundle["entry"].append(encounter)
        return encounter_id

    def add_location(self, location_type: Dict = None) -> str:
        """Add Location resource with all SDE fields populated"""
        location_id = str(uuid.uuid4())

        if not location_type:
            location_type = CODES["location_types"][0]

        location = {
            "fullUrl": f"https://madie.cms.gov/Location/{location_id}",
            "resource": {
                "resourceType": "Location",
                "id": location_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-location"]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/location-boundary-geojson",
                        "valueAttachment": {
                            "contentType": "application/geo+json"
                        }
                    }
                ],
                "status": "active",
                "operationalStatus": {
                    "system": "http://terminology.hl7.org/CodeSystem/v2-0116",
                    "code": "O",
                    "display": "Occupied"
                },
                "name": location_type["display"],
                "alias": ["Main Unit", "Primary Care Unit"],
                "description": "Hospital location for patient care",
                "mode": "instance",
                "type": [
                    {
                        "coding": [location_type]
                    }
                ],
                "telecom": [
                    {
                        "system": "phone",
                        "value": "555-123-4567",
                        "use": "work"
                    }
                ],
                "address": {
                    "use": "work",
                    "type": "physical",
                    "line": ["123 Hospital Drive"],
                    "city": "Boston",
                    "state": "MA",
                    "postalCode": "02101",
                    "country": "USA"
                },
                "physicalType": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/location-physical-type",
                            "code": "ro",
                            "display": "Room"
                        }
                    ]
                },
                "position": {
                    "longitude": -71.0589,
                    "latitude": 42.3601
                },
                "managingOrganization": {
                    "reference": "Organization/hospital-org-123"
                },
                "partOf": {
                    "reference": "Location/parent-location-001"
                },
                "hoursOfOperation": [
                    {
                        "daysOfWeek": ["mon", "tue", "wed", "thu", "fri"],
                        "allDay": True
                    }
                ],
                "availabilityExceptions": "Closed on holidays",
                "endpoint": [{"reference": "Endpoint/location-endpoint-001"}]
            },
            "request": {
                "method": "PUT",
                "url": f"Location/{location_id}"
            }
        }

        self.bundle["entry"].append(location)
        return location_id

    def add_condition(self, encounter_id: str, code: Dict = None) -> str:
        """Add Condition resource using ConditionProblemsHealthConcerns profile
        (like NHSNHypoglycemia SDE Condition) with all SDE fields populated"""
        condition_id = str(uuid.uuid4())

        if not code:
            code = CODES["condition_codes"][0]

        condition = {
            "fullUrl": f"https://madie.cms.gov/Condition/{condition_id}",
            "resource": {
                "resourceType": "Condition",
                "id": condition_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-condition-problems-health-concerns"]
                },
                "clinicalStatus": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                            "code": "active"
                        }
                    ]
                },
                "verificationStatus": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                            "code": "confirmed"
                        }
                    ]
                },
                "category": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/condition-category",
                                "code": "problem-list-item",
                                "display": "Problem List Item"
                            }
                        ]
                    }
                ],
                "severity": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "24484000",
                            "display": "Severe"
                        }
                    ]
                },
                "code": {
                    "coding": [code]
                },
                "bodySite": [
                    {
                        "coding": [
                            {
                                "system": "http://snomed.info/sct",
                                "code": "38266002",
                                "display": "Entire body as a whole"
                            }
                        ]
                    }
                ],
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "onsetDateTime": "2022-01-05T10:00:00.000Z",
                "stage": [
                    {
                        "summary": {
                            "coding": [
                                {
                                    "system": "http://snomed.info/sct",
                                    "code": "786005",
                                    "display": "Clinical stage I"
                                }
                            ]
                        }
                    }
                ],
                "evidence": [
                    {
                        "code": [
                            {
                                "coding": [
                                    {
                                        "system": "http://snomed.info/sct",
                                        "code": "169876006",
                                        "display": "Blood test evidence"
                                    }
                                ]
                            }
                        ]
                    }
                ],
                "note": [
                    {
                        "text": "Patient condition documented during encounter"
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Condition/{condition_id}"
            }
        }

        self.bundle["entry"].append(condition)
        return condition_id

    def add_coverage(self, start: str, end: str) -> str:
        """Add Coverage resource with all SDE fields populated"""
        coverage_id = str(uuid.uuid4())

        coverage = {
            "fullUrl": f"https://madie.cms.gov/Coverage/{coverage_id}",
            "resource": {
                "resourceType": "Coverage",
                "id": coverage_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-coverage"]
                },
                "status": "active",
                "type": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                            "code": "HIP",
                            "display": "health insurance plan policy"
                        }
                    ]
                },
                "policyHolder": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "subscriber": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "subscriberId": "MBR-12345",
                "beneficiary": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "dependent": "01",
                "relationship": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/subscriber-relationship",
                            "code": "self",
                            "display": "Self"
                        }
                    ]
                },
                "period": {
                    "start": start,
                    "end": end
                },
                "payor": [
                    {
                        "reference": "Organization/payor-org-123"
                    }
                ],
                "class": [
                    {
                        "type": {
                            "coding": [
                                {
                                    "system": "http://terminology.hl7.org/CodeSystem/coverage-class",
                                    "code": "plan",
                                    "display": "Plan"
                                }
                            ]
                        },
                        "value": "PLAN-001",
                        "name": "Premium Health Plan"
                    }
                ],
                "order": 1,
                "network": "Preferred Provider Network",
                "subrogation": True,
                "contract": [
                    {
                        "reference": "Contract/contract-123"
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Coverage/{coverage_id}"
            }
        }

        self.bundle["entry"].append(coverage)
        return coverage_id

    def add_observation(self, encounter_id: str, category: str = "laboratory",
                       code: Dict = None, value: float = 100, unit: str = "mg/dL",
                       effective_datetime: str = None) -> str:
        """Add Observation resource with all SDE fields populated"""
        observation_id = str(uuid.uuid4())
        specimen_id = str(uuid.uuid4())
        derived_obs_id = str(uuid.uuid4())

        if not code:
            code = CODES["lab_obs_codes"][0] if category == "laboratory" else CODES["vital_signs_codes"][0]

        if not effective_datetime:
            effective_datetime = "2022-01-06T10:00:00.000Z"

        # Select appropriate profile based on category
        # QICore 6.0.0 profiles for CQL retrieves:
        # - [LaboratoryResultObservation] -> qicore-observation-lab
        # - [ObservationClinicalResult] -> qicore-observation-clinical-result (for vital-signs)
        # - [SimpleObservation] -> qicore-simple-observation
        if category == "laboratory":
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-observation-lab"
        elif category == "vital-signs":
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-observation-clinical-result"
        else:
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-simple-observation"

        # Add Specimen resource for the observation
        specimen = {
            "fullUrl": f"https://madie.cms.gov/Specimen/{specimen_id}",
            "resource": {
                "resourceType": "Specimen",
                "id": specimen_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/core/StructureDefinition/us-core-specimen"]
                },
                "type": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "119297000",
                        "display": "Blood specimen"
                    }]
                },
                "subject": {"reference": f"Patient/{self.patient_id}"},
                "receivedTime": effective_datetime,
                "collection": {
                    "collectedDateTime": effective_datetime
                }
            },
            "request": {"method": "PUT", "url": f"Specimen/{specimen_id}"}
        }
        self.bundle["entry"].append(specimen)

        observation = {
            "fullUrl": f"https://madie.cms.gov/Observation/{observation_id}",
            "resource": {
                "resourceType": "Observation",
                "id": observation_id,
                "meta": {
                    "profile": [profile]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/observation-bodyPosition",
                        "valueCodeableConcept": {
                            "coding": [{
                                "system": "http://snomed.info/sct",
                                "code": "33586001",
                                "display": "Sitting position"
                            }]
                        }
                    }
                ],
                "partOf": [{"reference": f"Procedure/proc-{observation_id[:8]}"}],
                "status": "final",
                "category": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                                "code": category,
                                "display": category.replace("-", " ").title()
                            }
                        ]
                    }
                ],
                "code": {
                    "coding": [code]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "effectiveDateTime": effective_datetime,
                "issued": effective_datetime,
                "valueQuantity": {
                    "value": value,
                    "unit": unit,
                    "system": "http://unitsofmeasure.org",
                    "code": unit
                },
                "interpretation": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                            "code": "N",
                            "display": "Normal"
                        }]
                    }
                ],
                "bodySite": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "368209003",
                        "display": "Right upper arm structure"
                    }]
                },
                "method": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "129300006",
                        "display": "Measurement - action"
                    }]
                },
                "specimen": {"reference": f"Specimen/{specimen_id}"},
                "referenceRange": [
                    {
                        "low": {
                            "value": 70,
                            "unit": unit,
                            "system": "http://unitsofmeasure.org",
                            "code": unit
                        },
                        "high": {
                            "value": 140,
                            "unit": unit,
                            "system": "http://unitsofmeasure.org",
                            "code": unit
                        },
                        "type": {
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/referencerange-meaning",
                                "code": "normal",
                                "display": "Normal Range"
                            }]
                        }
                    }
                ],
                "hasMember": [{"reference": f"Observation/member-{observation_id[:8]}"}],
                "derivedFrom": [{"reference": f"Observation/derived-{observation_id[:8]}"}],
                "component": [
                    {
                        "code": {
                            "coding": [{
                                "system": "http://loinc.org",
                                "code": "8480-6",
                                "display": "Systolic blood pressure"
                            }]
                        },
                        "valueQuantity": {
                            "value": 120,
                            "unit": "mmHg",
                            "system": "http://unitsofmeasure.org",
                            "code": "mm[Hg]"
                        }
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Observation/{observation_id}"
            }
        }

        self.bundle["entry"].append(observation)
        return observation_id

    def add_observation_data_absent(self, encounter_id: str, category: str = "laboratory",
                                    code: Dict = None, effective_datetime: str = None) -> str:
        """Add Observation resource with dataAbsentReason (no value)"""
        observation_id = str(uuid.uuid4())

        if not code:
            code = CODES["lab_obs_codes"][0] if category == "laboratory" else CODES["vital_signs_codes"][0]

        if not effective_datetime:
            effective_datetime = "2022-01-06T10:00:00.000Z"

        if category == "laboratory":
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-observation-lab"
        elif category == "vital-signs":
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-observation-clinical-result"
        else:
            profile = "http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-simple-observation"

        observation = {
            "fullUrl": f"https://madie.cms.gov/Observation/{observation_id}",
            "resource": {
                "resourceType": "Observation",
                "id": observation_id,
                "meta": {"profile": [profile]},
                "status": "final",
                "category": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": category,
                            "display": category.replace("-", " ").title()
                        }]
                    }
                ],
                "code": {"coding": [code]},
                "subject": {"reference": f"Patient/{self.patient_id}"},
                "encounter": {"reference": f"Encounter/{encounter_id}"},
                "effectiveDateTime": effective_datetime,
                "dataAbsentReason": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/data-absent-reason",
                        "code": "not-performed",
                        "display": "Not Performed"
                    }]
                }
            },
            "request": {"method": "PUT", "url": f"Observation/{observation_id}"}
        }

        self.bundle["entry"].append(observation)
        return observation_id

    def add_medication_administration(self, encounter_id: str,
                                     effective_start: str, effective_end: str) -> str:
        """Add MedicationAdministration resource with all SDE fields populated"""
        med_admin_id = str(uuid.uuid4())
        practitioner_id = str(uuid.uuid4())
        device_id = str(uuid.uuid4())

        # Add Practitioner for performer
        practitioner = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{practitioner_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": practitioner_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Nurse", "given": ["Admin"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{practitioner_id}"}
        }
        self.bundle["entry"].append(practitioner)

        # Add Device for administration
        device = {
            "fullUrl": f"https://madie.cms.gov/Device/{device_id}",
            "resource": {
                "resourceType": "Device",
                "id": device_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-device"]
                },
                "type": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "468063009",
                        "display": "Infusion pump"
                    }]
                },
                "patient": {"reference": f"Patient/{self.patient_id}"}
            },
            "request": {"method": "PUT", "url": f"Device/{device_id}"}
        }
        self.bundle["entry"].append(device)

        medication_admin = {
            "fullUrl": f"https://madie.cms.gov/MedicationAdministration/{med_admin_id}",
            "resource": {
                "resourceType": "MedicationAdministration",
                "id": med_admin_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationadministration"]
                },
                "instantiates": ["http://example.org/fhir/PlanDefinition/insulin-protocol"],
                "partOf": [{"reference": f"Procedure/proc-{med_admin_id[:8]}"}],
                "status": "completed",
                "statusReason": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "373066001",
                            "display": "Yes"
                        }]
                    }
                ],
                "category": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/medication-admin-category",
                        "code": "inpatient",
                        "display": "Inpatient"
                    }]
                },
                "medicationCodeableConcept": {
                    "coding": [CODES["medication_codes"][0]]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "context": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "supportingInformation": [{"reference": f"Observation/obs-{med_admin_id[:8]}"}],
                "effectivePeriod": {
                    "start": effective_start,
                    "end": effective_end
                },
                "performer": [
                    {
                        "actor": {"reference": f"Practitioner/{practitioner_id}"},
                        "function": {
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/med-admin-perform-function",
                                "code": "performer",
                                "display": "Performer"
                            }]
                        }
                    }
                ],
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "44054006",
                            "display": "Diabetes mellitus type 2"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{med_admin_id[:8]}"}],
                "request": {"reference": f"MedicationRequest/req-{med_admin_id[:8]}"},
                "device": [{"reference": f"Device/{device_id}"}],
                "note": [
                    {
                        "authorString": "Nurse Admin",
                        "time": effective_start,
                        "text": "Patient tolerated medication well"
                    }
                ],
                "dosage": {
                    "text": "10 units subcutaneously",
                    "site": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "368209003",
                            "display": "Right upper arm structure"
                        }]
                    },
                    "route": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "34206005",
                            "display": "Subcutaneous route"
                        }]
                    },
                    "method": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "422145002",
                            "display": "Inject"
                        }]
                    },
                    "dose": {
                        "value": 10,
                        "unit": "U",
                        "system": "http://unitsofmeasure.org",
                        "code": "U"
                    },
                    "rateQuantity": {
                        "value": 1,
                        "unit": "mL/hour",
                        "system": "http://unitsofmeasure.org",
                        "code": "mL/h"
                    }
                }
            },
            "request": {
                "method": "PUT",
                "url": f"MedicationAdministration/{med_admin_id}"
            }
        }

        self.bundle["entry"].append(medication_admin)
        return med_admin_id

    def add_medication_request(self, encounter_id: str, authored_on: str) -> str:
        """Add MedicationRequest resource with all SDE fields populated"""
        med_request_id = str(uuid.uuid4())
        practitioner_id = str(uuid.uuid4())
        recorder_id = str(uuid.uuid4())

        # Add Practitioner resource (requester)
        practitioner = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{practitioner_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": practitioner_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [
                    {
                        "system": "http://hl7.org/fhir/sid/us-npi",
                        "value": "1234567893"
                    }
                ],
                "name": [
                    {
                        "family": "Smith",
                        "given": ["John"]
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Practitioner/{practitioner_id}"
            }
        }
        self.bundle["entry"].append(practitioner)

        # Add Practitioner resource (recorder)
        recorder = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{recorder_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": recorder_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Recorder", "given": ["Jane"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{recorder_id}"}
        }
        self.bundle["entry"].append(recorder)

        medication_request = {
            "fullUrl": f"https://madie.cms.gov/MedicationRequest/{med_request_id}",
            "resource": {
                "resourceType": "MedicationRequest",
                "id": med_request_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationrequest"]
                },
                "status": "active",
                "statusReason": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "373066001",
                        "display": "Yes"
                    }]
                },
                "intent": "order",
                "category": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/medicationrequest-category",
                            "code": "inpatient",
                            "display": "Inpatient"
                        }]
                    }
                ],
                "priority": "routine",
                "reportedReference": {"reference": f"Practitioner/{practitioner_id}"},
                "medicationCodeableConcept": {
                    "coding": [CODES["medication_codes"][0]]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "authoredOn": authored_on,
                "requester": {
                    "reference": f"Practitioner/{practitioner_id}"
                },
                "recorder": {"reference": f"Practitioner/{recorder_id}"},
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "44054006",
                            "display": "Diabetes mellitus type 2"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{med_request_id[:8]}"}],
                "instantiatesCanonical": ["http://example.org/fhir/PlanDefinition/insulin-protocol"],
                "instantiatesUri": ["http://example.org/protocols/insulin"],
                "courseOfTherapyType": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/medicationrequest-course-of-therapy",
                        "code": "continuous",
                        "display": "Continuous long term therapy"
                    }]
                },
                "dosageInstruction": [
                    {
                        "sequence": 1,
                        "text": "10 units subcutaneously before breakfast",
                        "timing": {
                            "repeat": {
                                "frequency": 1,
                                "period": 1,
                                "periodUnit": "d",
                                "when": ["ACM"]
                            }
                        },
                        "route": {
                            "coding": [{
                                "system": "http://snomed.info/sct",
                                "code": "34206005",
                                "display": "Subcutaneous route"
                            }]
                        },
                        "doseAndRate": [
                            {
                                "type": {
                                    "coding": [{
                                        "system": "http://terminology.hl7.org/CodeSystem/dose-rate-type",
                                        "code": "ordered",
                                        "display": "Ordered"
                                    }]
                                },
                                "doseQuantity": {
                                    "value": 10,
                                    "unit": "U",
                                    "system": "http://unitsofmeasure.org",
                                    "code": "U"
                                }
                            }
                        ]
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"MedicationRequest/{med_request_id}"
            }
        }

        self.bundle["entry"].append(medication_request)
        return med_request_id

    def add_procedure(self, encounter_id: str, performed_start: str, performed_end: str) -> str:
        """Add Procedure resource with all SDE fields populated"""
        procedure_id = str(uuid.uuid4())
        location_id = str(uuid.uuid4())

        # Add Location for procedure
        location = {
            "fullUrl": f"https://madie.cms.gov/Location/{location_id}",
            "resource": {
                "resourceType": "Location",
                "id": location_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-location"]
                },
                "status": "active",
                "name": "Operating Room 1",
                "type": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-RoleCode", "code": "OR", "display": "Operating Room"}]}]
            },
            "request": {"method": "PUT", "url": f"Location/{location_id}"}
        }
        self.bundle["entry"].append(location)

        procedure = {
            "fullUrl": f"https://madie.cms.gov/Procedure/{procedure_id}",
            "resource": {
                "resourceType": "Procedure",
                "id": procedure_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-procedure"]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/procedure-approachBodyStructure",
                        "valueReference": {"display": "Laparoscopic approach"}
                    }
                ],
                "basedOn": [{"reference": f"ServiceRequest/sr-{procedure_id[:8]}"}],
                "partOf": [{"reference": f"Procedure/parent-{procedure_id[:8]}"}],
                "status": "completed",
                "category": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "387713003",
                        "display": "Surgical procedure"
                    }]
                },
                "code": {
                    "coding": [CODES["procedure_codes"][0]]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "performedPeriod": {
                    "start": performed_start,
                    "end": performed_end
                },
                "location": {"reference": f"Location/{location_id}"},
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "74400008",
                            "display": "Appendicitis"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{procedure_id[:8]}"}],
                "bodySite": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "66754008",
                            "display": "Appendix structure"
                        }]
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"Procedure/{procedure_id}"
            }
        }

        self.bundle["entry"].append(procedure)
        return procedure_id

    def add_diagnostic_report(self, encounter_id: str, effective_datetime: str = None) -> str:
        """Add DiagnosticReport Lab resource"""
        report_id = str(uuid.uuid4())

        if not effective_datetime:
            effective_datetime = "2022-01-06T10:00:00.000Z"

        diagnostic_report = {
            "fullUrl": f"https://madie.cms.gov/DiagnosticReport/{report_id}",
            "resource": {
                "resourceType": "DiagnosticReport",
                "id": report_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-diagnosticreport-lab"]
                },
                "status": "final",
                "category": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0074",
                                "code": "LAB",
                                "display": "Laboratory"
                            }
                        ]
                    }
                ],
                "code": {
                    "coding": [CODES["diagnostic_report_codes"][0]]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "effectiveDateTime": effective_datetime,
                "issued": effective_datetime
            },
            "request": {
                "method": "PUT",
                "url": f"DiagnosticReport/{report_id}"
            }
        }

        self.bundle["entry"].append(diagnostic_report)
        return report_id

    def add_diagnostic_report_note(self, encounter_id: str, category: str = "RAD",
                                   effective_datetime: str = None) -> str:
        """Add DiagnosticReport Note resource with all SDE fields populated"""
        report_id = str(uuid.uuid4())

        if not effective_datetime:
            effective_datetime = "2022-01-06T10:00:00.000Z"

        category_coding = []
        if category == "RAD":
            category_coding = [{"system": "http://loinc.org", "code": "LP29684-5", "display": "Radiology"}]
        elif category == "PATH":
            category_coding = [{"system": "http://loinc.org", "code": "LP7839-6", "display": "Pathology"}]
        elif category == "CARD":
            category_coding = [{"system": "http://loinc.org", "code": "LP29708-2", "display": "Cardiology"}]

        diagnostic_report = {
            "fullUrl": f"https://madie.cms.gov/DiagnosticReport/{report_id}",
            "resource": {
                "resourceType": "DiagnosticReport",
                "id": report_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-diagnosticreport-note"]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/diagnosticReport-locationPerformed",
                        "valueReference": {"display": "Radiology Department"}
                    }
                ],
                "basedOn": [{"reference": f"ServiceRequest/sr-{report_id[:8]}"}],
                "status": "final",
                "category": [
                    {
                        "coding": category_coding
                    }
                ],
                "code": {
                    "coding": [{"system": "http://loinc.org", "code": "18748-4", "display": "Diagnostic imaging study"}]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "effectiveDateTime": effective_datetime,
                "issued": effective_datetime,
                "specimen": [{"reference": f"Specimen/spec-{report_id[:8]}"}],
                "result": [{"reference": f"Observation/obs-{report_id[:8]}"}],
                "conclusion": "No acute abnormality identified.",
                "conclusionCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "17621005",
                            "display": "Normal"
                        }]
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"DiagnosticReport/{report_id}"
            }
        }

        self.bundle["entry"].append(diagnostic_report)
        return report_id

    def add_diagnostic_report_others(self, encounter_id: str, effective_datetime: str = None) -> str:
        """Add DiagnosticReport Others resource (non-RAD/PATH/CARD category) with all SDE fields"""
        report_id = str(uuid.uuid4())

        if not effective_datetime:
            effective_datetime = "2022-01-06T10:00:00.000Z"

        # Use a category that's NOT Radiology, Pathology, or Cardiology
        diagnostic_report = {
            "fullUrl": f"https://madie.cms.gov/DiagnosticReport/{report_id}",
            "resource": {
                "resourceType": "DiagnosticReport",
                "id": report_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-diagnosticreport-note"]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/diagnosticReport-locationPerformed",
                        "valueReference": {"display": "General Medicine Department"}
                    }
                ],
                "basedOn": [{"reference": f"ServiceRequest/sr-{report_id[:8]}"}],
                "status": "final",
                "category": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/v2-0074",
                            "code": "OTH",
                            "display": "Other"
                        }]
                    }
                ],
                "code": {
                    "coding": [{"system": "http://loinc.org", "code": "11488-4", "display": "Consult note"}]
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "effectiveDateTime": effective_datetime,
                "issued": effective_datetime,
                "specimen": [{"reference": f"Specimen/spec-{report_id[:8]}"}],
                "result": [{"reference": f"Observation/obs-{report_id[:8]}"}],
                "conclusion": "General consultation completed.",
                "conclusionCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "17621005",
                            "display": "Normal"
                        }]
                    }
                ]
            },
            "request": {
                "method": "PUT",
                "url": f"DiagnosticReport/{report_id}"
            }
        }

        self.bundle["entry"].append(diagnostic_report)
        return report_id

    def add_service_request(self, encounter_id: str, authored_on: str) -> str:
        """Add ServiceRequest resource with all SDE fields populated"""
        service_request_id = str(uuid.uuid4())
        requester_id = str(uuid.uuid4())
        performer_id = str(uuid.uuid4())

        # Add requester Practitioner
        requester = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{requester_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": requester_id,
                "meta": {"profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]},
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Requester", "given": ["Dr"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{requester_id}"}
        }
        self.bundle["entry"].append(requester)

        # Add performer Practitioner
        performer = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{performer_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": performer_id,
                "meta": {"profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]},
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Performer", "given": ["Lab"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{performer_id}"}
        }
        self.bundle["entry"].append(performer)

        service_request = {
            "fullUrl": f"https://madie.cms.gov/ServiceRequest/{service_request_id}",
            "resource": {
                "resourceType": "ServiceRequest",
                "id": service_request_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-servicerequest"]
                },
                "instantiatesCanonical": ["http://example.org/fhir/PlanDefinition/lab-protocol"],
                "instantiatesUri": ["http://example.org/protocols/lab"],
                "basedOn": [{"reference": f"CarePlan/cp-{service_request_id[:8]}"}],
                "replaces": [{"reference": f"ServiceRequest/sr-old-{service_request_id[:8]}"}],
                "requisition": {
                    "system": "http://example.org/requisition",
                    "value": f"REQ-{service_request_id[:8]}"
                },
                "status": "active",
                "intent": "order",
                "category": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "108252007",
                            "display": "Laboratory procedure"
                        }]
                    }
                ],
                "priority": "routine",
                "code": {
                    "coding": [CODES["service_request_codes"][0]]
                },
                "orderDetail": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "373066001",
                            "display": "Yes"
                        }]
                    }
                ],
                "quantityQuantity": {
                    "value": 1,
                    "unit": "test",
                    "system": "http://unitsofmeasure.org",
                    "code": "{test}"
                },
                "subject": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "encounter": {
                    "reference": f"Encounter/{encounter_id}"
                },
                "occurrenceDateTime": authored_on,
                "asNeededBoolean": True,
                "authoredOn": authored_on,
                "requester": {"reference": f"Practitioner/{requester_id}"},
                "performerType": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "61246008",
                        "display": "Laboratory medicine specialist"
                    }]
                },
                "performer": [{"reference": f"Practitioner/{performer_id}"}],
                "locationCode": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/v3-RoleCode",
                            "code": "HOSP",
                            "display": "Hospital"
                        }]
                    }
                ],
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "44054006",
                            "display": "Diabetes mellitus type 2"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{service_request_id[:8]}"}],
                "insurance": [{"reference": f"Coverage/cov-{service_request_id[:8]}"}],
                "bodySite": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "368209003",
                            "display": "Right upper arm structure"
                        }]
                    }
                ],
                "note": [
                    {
                        "authorString": "Dr Requester",
                        "time": authored_on,
                        "text": "Please perform fasting lab test"
                    }
                ],
                "patientInstruction": "Fast for 8 hours before the test"
            },
            "request": {
                "method": "PUT",
                "url": f"ServiceRequest/{service_request_id}"
            }
        }

        self.bundle["entry"].append(service_request)
        return service_request_id

    def add_device(self) -> str:
        """Add Device resource with all SDE fields populated"""
        device_id = str(uuid.uuid4())

        device = {
            "fullUrl": f"https://madie.cms.gov/Device/{device_id}",
            "resource": {
                "resourceType": "Device",
                "id": device_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-device"]
                },
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/device-note",
                        "valueAnnotation": {
                            "text": "Device in good working condition"
                        }
                    }
                ],
                "status": "active",
                "expirationDate": "2025-12-31",
                "lotNumber": "LOT-2022-001",
                "serialNumber": "SN-12345678",
                "modelNumber": "MODEL-V2000",
                "partNumber": "PART-001",
                "type": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "706172005",
                            "display": "Ventilator"
                        }
                    ]
                },
                "patient": {
                    "reference": f"Patient/{self.patient_id}"
                },
                "parent": {
                    "reference": "Device/parent-device-001"
                }
            },
            "request": {
                "method": "PUT",
                "url": f"Device/{device_id}"
            }
        }

        self.bundle["entry"].append(device)
        return device_id

    def add_medication(self) -> str:
        """Add Medication resource with all SDE fields populated"""
        medication_id = str(uuid.uuid4())

        medication = {
            "fullUrl": f"https://madie.cms.gov/Medication/{medication_id}",
            "resource": {
                "resourceType": "Medication",
                "id": medication_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medication"]
                },
                "code": {
                    "coding": [CODES["medication_codes"][0]]
                },
                "status": "active",
                "manufacturer": {
                    "reference": "Organization/pharma-org-123"
                },
                "form": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "385055001",
                            "display": "Tablet"
                        }
                    ]
                },
                "amount": {
                    "numerator": {
                        "value": 500,
                        "unit": "mg",
                        "system": "http://unitsofmeasure.org",
                        "code": "mg"
                    },
                    "denominator": {
                        "value": 1,
                        "unit": "{tbl}",
                        "system": "http://unitsofmeasure.org",
                        "code": "{tbl}"
                    }
                },
                "ingredient": [
                    {
                        "itemCodeableConcept": {
                            "coding": [
                                {
                                    "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                                    "code": "6809",
                                    "display": "Metformin"
                                }
                            ]
                        },
                        "isActive": True,
                        "strength": {
                            "numerator": {
                                "value": 500,
                                "unit": "mg",
                                "system": "http://unitsofmeasure.org",
                                "code": "mg"
                            },
                            "denominator": {
                                "value": 1,
                                "unit": "{tbl}",
                                "system": "http://unitsofmeasure.org",
                                "code": "{tbl}"
                            }
                        }
                    }
                ],
                "batch": {
                    "lotNumber": "MED-LOT-2022-001",
                    "expirationDate": "2025-12-31"
                }
            },
            "request": {
                "method": "PUT",
                "url": f"Medication/{medication_id}"
            }
        }

        self.bundle["entry"].append(medication)
        return medication_id

    def add_medication_request_with_reference(self, encounter_id: str, authored_on: str,
                                               medication_id: str) -> str:
        """Add MedicationRequest with reference to Medication - all SDE fields populated"""
        med_request_id = str(uuid.uuid4())
        practitioner_id = str(uuid.uuid4())
        recorder_id = str(uuid.uuid4())

        practitioner = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{practitioner_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": practitioner_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Smith", "given": ["John"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{practitioner_id}"}
        }
        self.bundle["entry"].append(practitioner)

        recorder = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{recorder_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": recorder_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Recorder", "given": ["Jane"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{recorder_id}"}
        }
        self.bundle["entry"].append(recorder)

        medication_request = {
            "fullUrl": f"https://madie.cms.gov/MedicationRequest/{med_request_id}",
            "resource": {
                "resourceType": "MedicationRequest",
                "id": med_request_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationrequest"]
                },
                "status": "active",
                "statusReason": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "373066001",
                        "display": "Yes"
                    }]
                },
                "intent": "order",
                "category": [
                    {
                        "coding": [{
                            "system": "http://terminology.hl7.org/CodeSystem/medicationrequest-category",
                            "code": "inpatient",
                            "display": "Inpatient"
                        }]
                    }
                ],
                "priority": "routine",
                "reportedReference": {"reference": f"Practitioner/{practitioner_id}"},
                "medicationReference": {"reference": f"Medication/{medication_id}"},
                "subject": {"reference": f"Patient/{self.patient_id}"},
                "encounter": {"reference": f"Encounter/{encounter_id}"},
                "authoredOn": authored_on,
                "requester": {"reference": f"Practitioner/{practitioner_id}"},
                "recorder": {"reference": f"Practitioner/{recorder_id}"},
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "44054006",
                            "display": "Diabetes mellitus type 2"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{med_request_id[:8]}"}],
                "instantiatesCanonical": ["http://example.org/fhir/PlanDefinition/insulin-protocol"],
                "instantiatesUri": ["http://example.org/protocols/insulin"],
                "courseOfTherapyType": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/medicationrequest-course-of-therapy",
                        "code": "continuous",
                        "display": "Continuous long term therapy"
                    }]
                },
                "dosageInstruction": [
                    {
                        "sequence": 1,
                        "text": "10 units subcutaneously before breakfast",
                        "timing": {
                            "repeat": {
                                "frequency": 1,
                                "period": 1,
                                "periodUnit": "d",
                                "when": ["ACM"]
                            }
                        },
                        "route": {
                            "coding": [{
                                "system": "http://snomed.info/sct",
                                "code": "34206005",
                                "display": "Subcutaneous route"
                            }]
                        },
                        "doseAndRate": [
                            {
                                "type": {
                                    "coding": [{
                                        "system": "http://terminology.hl7.org/CodeSystem/dose-rate-type",
                                        "code": "ordered",
                                        "display": "Ordered"
                                    }]
                                },
                                "doseQuantity": {
                                    "value": 10,
                                    "unit": "U",
                                    "system": "http://unitsofmeasure.org",
                                    "code": "U"
                                }
                            }
                        ]
                    }
                ]
            },
            "request": {"method": "PUT", "url": f"MedicationRequest/{med_request_id}"}
        }

        self.bundle["entry"].append(medication_request)
        return med_request_id

    def add_medication_administration_with_reference(self, encounter_id: str,
                                                      effective_start: str, effective_end: str,
                                                      medication_id: str) -> str:
        """Add MedicationAdministration with reference to Medication - all SDE fields populated"""
        med_admin_id = str(uuid.uuid4())
        practitioner_id = str(uuid.uuid4())
        device_id = str(uuid.uuid4())

        # Add Practitioner for performer
        practitioner = {
            "fullUrl": f"https://madie.cms.gov/Practitioner/{practitioner_id}",
            "resource": {
                "resourceType": "Practitioner",
                "id": practitioner_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-practitioner"]
                },
                "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567893"}],
                "name": [{"family": "Nurse", "given": ["Admin"]}]
            },
            "request": {"method": "PUT", "url": f"Practitioner/{practitioner_id}"}
        }
        self.bundle["entry"].append(practitioner)

        # Add Device for administration
        device = {
            "fullUrl": f"https://madie.cms.gov/Device/{device_id}",
            "resource": {
                "resourceType": "Device",
                "id": device_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-device"]
                },
                "type": {
                    "coding": [{
                        "system": "http://snomed.info/sct",
                        "code": "468063009",
                        "display": "Infusion pump"
                    }]
                },
                "patient": {"reference": f"Patient/{self.patient_id}"}
            },
            "request": {"method": "PUT", "url": f"Device/{device_id}"}
        }
        self.bundle["entry"].append(device)

        medication_admin = {
            "fullUrl": f"https://madie.cms.gov/MedicationAdministration/{med_admin_id}",
            "resource": {
                "resourceType": "MedicationAdministration",
                "id": med_admin_id,
                "meta": {
                    "profile": ["http://hl7.org/fhir/us/qicore/StructureDefinition/qicore-medicationadministration"]
                },
                "instantiates": ["http://example.org/fhir/PlanDefinition/insulin-protocol"],
                "partOf": [{"reference": f"Procedure/proc-{med_admin_id[:8]}"}],
                "status": "completed",
                "statusReason": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "373066001",
                            "display": "Yes"
                        }]
                    }
                ],
                "category": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/medication-admin-category",
                        "code": "inpatient",
                        "display": "Inpatient"
                    }]
                },
                "medicationReference": {"reference": f"Medication/{medication_id}"},
                "subject": {"reference": f"Patient/{self.patient_id}"},
                "context": {"reference": f"Encounter/{encounter_id}"},
                "supportingInformation": [{"reference": f"Observation/obs-{med_admin_id[:8]}"}],
                "effectivePeriod": {"start": effective_start, "end": effective_end},
                "performer": [
                    {
                        "actor": {"reference": f"Practitioner/{practitioner_id}"},
                        "function": {
                            "coding": [{
                                "system": "http://terminology.hl7.org/CodeSystem/med-admin-perform-function",
                                "code": "performer",
                                "display": "Performer"
                            }]
                        }
                    }
                ],
                "reasonCode": [
                    {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "44054006",
                            "display": "Diabetes mellitus type 2"
                        }]
                    }
                ],
                "reasonReference": [{"reference": f"Condition/cond-{med_admin_id[:8]}"}],
                "request": {"reference": f"MedicationRequest/req-{med_admin_id[:8]}"},
                "device": [{"reference": f"Device/{device_id}"}],
                "note": [
                    {
                        "authorString": "Nurse Admin",
                        "time": effective_start,
                        "text": "Patient tolerated medication well"
                    }
                ],
                "dosage": {
                    "text": "10 units subcutaneously",
                    "site": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "368209003",
                            "display": "Right upper arm structure"
                        }]
                    },
                    "route": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "34206005",
                            "display": "Subcutaneous route"
                        }]
                    },
                    "method": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "422145002",
                            "display": "Inject"
                        }]
                    },
                    "dose": {
                        "value": 10,
                        "unit": "U",
                        "system": "http://unitsofmeasure.org",
                        "code": "U"
                    },
                    "rateQuantity": {
                        "value": 1,
                        "unit": "mL/hour",
                        "system": "http://unitsofmeasure.org",
                        "code": "mL/h"
                    }
                }
            },
            "request": {"method": "PUT", "url": f"MedicationAdministration/{med_admin_id}"}
        }

        self.bundle["entry"].append(medication_admin)
        return med_admin_id

    def add_measure_report(self, description: str, expected_ipp: int = 1) -> str:
        """Add MeasureReport resource required for MADiE test case import"""
        measure_report_id = str(uuid.uuid4())
        parameters_id = str(uuid.uuid4()) + "-parameters"

        # Collect all resource references for evaluatedResource
        evaluated_resources = []
        for entry in self.bundle["entry"]:
            resource = entry["resource"]
            resource_type = resource["resourceType"]
            resource_id = resource["id"]
            evaluated_resources.append({
                "reference": f"{resource_type}/{resource_id}"
            })

        measure_report = {
            "fullUrl": f"https://madie.cms.gov/MeasureReport/{measure_report_id}",
            "resource": {
                "resourceType": "MeasureReport",
                "id": measure_report_id,
                "meta": {
                    "profile": [
                        "http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/test-case-cqfm"
                    ]
                },
                "contained": [
                    {
                        "resourceType": "Parameters",
                        "id": parameters_id,
                        "parameter": [
                            {
                                "name": "subject",
                                "valueString": self.patient_id
                            }
                        ]
                    }
                ],
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/cqf-inputParameters",
                        "valueReference": {
                            "reference": f"#{parameters_id}"
                        }
                    },
                    {
                        "url": "http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/cqfm-testCaseDescription",
                        "valueMarkdown": description
                    }
                ],
                "modifierExtension": [
                    {
                        "url": "http://hl7.org/fhir/us/cqfmeasures/StructureDefinition/cqfm-isTestCase",
                        "valueBoolean": True
                    }
                ],
                "status": "complete",
                "type": "individual",
                "measure": "https://madie.cms.gov/Measure/ACHMeasureMing",
                "period": {
                    "start": "2022-01-01",
                    "end": "2022-01-31"
                },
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
                                "count": expected_ipp
                            }
                        ],
                        "measureScore": {
                            "value": 0.0
                        }
                    }
                ],
                "evaluatedResource": evaluated_resources
            },
            "request": {
                "method": "PUT",
                "url": f"MeasureReport/{measure_report_id}"
            }
        }

        self.bundle["entry"].append(measure_report)
        return measure_report_id

    def get_bundle(self) -> Dict:
        return self.bundle

    def save(self, output_path: str):
        # Use Unix line endings (LF) to match MADiE expected format
        with open(output_path, 'w', newline='\n') as f:
            json.dump(self.bundle, f, indent=2)
        print(f"  Saved: {output_path}")


# =============================================================================
# TEST CASE GENERATORS - QUALIFYING ENCOUNTERS DURING MEASUREMENT PERIOD
# =============================================================================

def gen_QualEnc_EncounterInpatient_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: "Encounter Inpatient"]
    Expected: PASS - Encounter type in "Encounter Inpatient" valueset
    """
    gen = FHIRBundleGenerator("QualEnc_EncInpatient_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["encounter_inpatient"]  # Qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_EDVisit_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: "Emergency Department Visit"]
    Expected: PASS - Encounter type in "Emergency Department Visit" valueset
    """
    gen = FHIRBundleGenerator("QualEnc_EDVisit_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-15T10:00:00.000Z",
        end="2022-01-15T18:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["emergency_department"]  # Qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_ObsServices_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: "Observation Services"]
    Expected: PASS - Encounter type in "Observation Services" valueset
    """
    gen = FHIRBundleGenerator("QualEnc_ObsServices_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-20T08:00:00.000Z",
        end="2022-01-20T20:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["observation_services"]  # Qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_NHSNClass_IMP_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class in "NHSN Inpatient Encounter Class Codes"]
    Expected: PASS - Class code IMP in NHSN valueset
    """
    gen = FHIRBundleGenerator("QualEnc_NHSNClass_IMP_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",  # Qualifying class - in NHSN valueset
        type_coding=CODES["non_qualifying_encounter"]  # Non-qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_NHSNClass_ACUTE_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class in "NHSN Inpatient Encounter Class Codes"]
    Expected: PASS - Class code ACUTE in NHSN valueset
    """
    gen = FHIRBundleGenerator("QualEnc_NHSNClass_ACUTE_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="ACUTE",  # Qualifying class
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_NHSNClass_NONAC_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class in "NHSN Inpatient Encounter Class Codes"]
    Expected: PASS - Class code NONAC in NHSN valueset
    """
    gen = FHIRBundleGenerator("QualEnc_NHSNClass_NONAC_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="NONAC",  # Qualifying class
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_NHSNClass_SS_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class in "NHSN Inpatient Encounter Class Codes"]
    Expected: PASS - Class code SS (short stay) in NHSN valueset
    """
    gen = FHIRBundleGenerator("QualEnc_NHSNClass_SS_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-06T12:00:00.000Z",
        status="finished",
        class_code="SS",  # Qualifying class
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_ClassEmergency_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class ~ "emergency"]
    Expected: PASS - Class code EMER matches emergency
    """
    gen = FHIRBundleGenerator("QualEnc_ClassEmer_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-15T10:00:00.000Z",
        end="2022-01-15T18:00:00.000Z",
        status="finished",
        class_code="EMER",  # Qualifying class - matches ~"emergency"
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_ClassObsEnc_Pass():
    """
    Tests: Qualifying Encounters During Measurement Period
    Path: [Encounter: class ~ "observation encounter"]
    Expected: PASS - Class code OBSENC matches observation encounter
    """
    gen = FHIRBundleGenerator("QualEnc_ClassObs_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-20T08:00:00.000Z",
        end="2022-01-20T20:00:00.000Z",
        status="finished",
        class_code="OBSENC",  # Qualifying class - matches ~"observation encounter"
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# Status tests for Qualifying Encounters
# Note: Must use qualifying encounter TYPE since class IMP is NOT in NHSN valueset
def gen_QualEnc_Status_InProgress_Pass():
    """Tests status = 'in-progress' is valid"""
    gen = FHIRBundleGenerator("QualEnc_Status_InProgress_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-31T23:59:59.000Z",
        status="in-progress",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Status_Triaged_Pass():
    """Tests status = 'triaged' is valid"""
    gen = FHIRBundleGenerator("QualEnc_Status_Triaged_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-15T10:00:00.000Z",
        end="2022-01-15T18:00:00.000Z",
        status="triaged",
        class_code="EMER",
        type_coding=CODES["emergency_department"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Status_Onleave_Pass():
    """Tests status = 'onleave' is valid"""
    gen = FHIRBundleGenerator("QualEnc_Status_Onleave_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="onleave",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Status_EnteredInError_Pass():
    """Tests status = 'entered-in-error' is valid"""
    gen = FHIRBundleGenerator("QualEnc_Status_EIE_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="entered-in-error",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# Period overlap tests
# Note: Must use qualifying encounter TYPE since class IMP is NOT in NHSN valueset
def gen_QualEnc_Period_StartsInMP_Pass():
    """Tests encounter starting in MP, ending after"""
    gen = FHIRBundleGenerator("QualEnc_Period_StartsInMP_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-28T08:00:00.000Z",
        end="2022-02-05T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Period_EndsInMP_Pass():
    """Tests encounter starting before MP, ending in MP"""
    gen = FHIRBundleGenerator("QualEnc_Period_EndsInMP_Pass")
    gen.add_patient()
    gen.add_encounter(
        start="2021-12-28T08:00:00.000Z",
        end="2022-01-05T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must use qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# Fail tests for Qualifying Encounters
def gen_QualEnc_Status_Cancelled_Fail():
    """Tests status = 'cancelled' is NOT valid"""
    gen = FHIRBundleGenerator("QualEnc_Status_Cancelled_Fail")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="cancelled",  # Invalid status
        class_code="IMP",
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Period_BeforeMP_Fail():
    """Tests encounter entirely before MP fails"""
    gen = FHIRBundleGenerator("QualEnc_Period_BeforeMP_Fail")
    gen.add_patient()
    gen.add_encounter(
        start="2021-12-01T08:00:00.000Z",
        end="2021-12-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2021-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_Period_AfterMP_Fail():
    """Tests encounter entirely after MP fails"""
    gen = FHIRBundleGenerator("QualEnc_Period_AfterMP_Fail")
    gen.add_patient()
    gen.add_encounter(
        start="2022-02-05T08:00:00.000Z",
        end="2022-02-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["non_qualifying_encounter"]
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_QualEnc_NoQualifyingCriteria_Fail():
    """Tests encounter with no qualifying type or class fails via this path"""
    gen = FHIRBundleGenerator("QualEnc_NoQualCriteria_Fail")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["non_qualifying_encounter"]  # Non-qualifying type
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# =============================================================================
# TEST CASE GENERATORS - ENCOUNTERS WITH PATIENT HOSPITAL LOCATIONS
# =============================================================================

def gen_EncLoc_ValidLocation_Pass():
    """
    Tests: Encounters with Patient Hospital Locations
    Expected: PASS - Location type in valueset, overlapping period, valid status
    """
    gen = FHIRBundleGenerator("EncLoc_ValidLoc_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][2])  # Trauma Critical Care
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["non_qualifying_encounter"],  # Non-qualifying type
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_ICU_Pass():
    """Tests Location type = Trauma Critical Care (1025-6) - HSLOC code"""
    gen = FHIRBundleGenerator("EncLoc_ICU_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][0])  # Trauma Critical Care (1025-6)
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_ED_Pass():
    """Tests Location type = Emergency Department (1108-0) - HSLOC code"""
    gen = FHIRBundleGenerator("EncLoc_ED_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][1])  # Emergency Department (1108-0)
    enc_id = gen.add_encounter(
        start="2022-01-15T10:00:00.000Z",
        end="2022-01-15T18:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_Status_InProgress_Pass():
    """Tests location path with status = 'in-progress'"""
    gen = FHIRBundleGenerator("EncLoc_Status_InProgress_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][2])
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-31T23:59:59.000Z",
        status="in-progress",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_NonQualifyingLocation_Fail():
    """Tests location NOT in valueset fails"""
    gen = FHIRBundleGenerator("EncLoc_NonQualLoc_Fail")
    gen.add_patient()
    loc_id = gen.add_location(CODES["non_qualifying_location"][0])  # Outpatient Clinic
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_NoLocation_Fail():
    """Tests encounter without location fails location path"""
    gen = FHIRBundleGenerator("EncLoc_NoLocation_Fail")
    gen.add_patient()
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"]
        # No location_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_EncLoc_Status_Cancelled_Fail():
    """Tests location path with invalid status fails"""
    gen = FHIRBundleGenerator("EncLoc_Status_Cancelled_Fail")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][2])
    gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="cancelled",  # Invalid status
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# =============================================================================
# TEST CASE GENERATORS - BOTH PATHS (UNION TESTING)
# =============================================================================

def gen_BothPaths_QualifyingAndLocation_Pass():
    """
    Tests: Encounter qualifies via BOTH paths
    - Type in "Encounter Inpatient" AND
    - Location in "Inpatient, Emergency, and Observation Locations"
    """
    gen = FHIRBundleGenerator("BothPaths_TypeAndLoc_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][0])
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="ACUTE",  # Also qualifying via class
        type_coding=CODES["encounter_inpatient"],  # Qualifying type
        location_id=loc_id  # Qualifying location
    )
    gen.add_condition(enc_id)
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_BothPaths_MultipleEncounters_Pass():
    """
    Tests: Multiple encounters - one via each path
    """
    gen = FHIRBundleGenerator("BothPaths_MultiEnc_Pass")
    gen.add_patient()

    # Encounter 1: Via Qualifying Encounters (type-based)
    enc1_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-08T12:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["encounter_inpatient"]
    )

    # Encounter 2: Via Location path only
    loc_id = gen.add_location(CODES["location_types"][2])
    enc2_id = gen.add_encounter(
        start="2022-01-15T08:00:00.000Z",
        end="2022-01-20T12:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"],
        location_id=loc_id
    )

    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


# =============================================================================
# TEST CASE GENERATORS - SDE COVERAGE
# =============================================================================

def gen_SDE_Condition_Pass():
    """Tests SDE Condition - condition linked to IP encounter"""
    gen = FHIRBundleGenerator("SDE_Condition_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_condition(enc_id, CODES["condition_codes"][0])
    gen.add_condition(enc_id, CODES["condition_codes"][1])
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Coverage_Pass():
    """Tests SDE Coverage - coverage overlapping IP encounter"""
    gen = FHIRBundleGenerator("SDE_Coverage_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Device_Pass():
    """Tests SDE Device"""
    gen = FHIRBundleGenerator("SDE_Device_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_device()
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_ObservationLab_Pass():
    """Tests SDE Observation Lab Category"""
    gen = FHIRBundleGenerator("SDE_ObsLab_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_observation(enc_id, category="laboratory", value=95, effective_datetime="2022-01-06T10:00:00.000Z")
    # Add observation with dataAbsentReason (no value)
    gen.add_observation_data_absent(enc_id, category="laboratory", effective_datetime="2022-01-06T14:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_ObservationVitals_Pass():
    """Tests SDE Observation Vital Signs Category"""
    gen = FHIRBundleGenerator("SDE_ObsVitals_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_observation(enc_id, category="vital-signs", value=75, unit="/min", effective_datetime="2022-01-06T11:00:00.000Z")
    # Add observation with dataAbsentReason (no value)
    gen.add_observation_data_absent(enc_id, category="vital-signs", effective_datetime="2022-01-06T15:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_MedicationAdmin_Pass():
    """Tests SDE Medication Administration"""
    gen = FHIRBundleGenerator("SDE_MedAdmin_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_medication_administration(enc_id, "2022-01-06T12:00:00.000Z", "2022-01-06T12:30:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_MedicationRequest_Pass():
    """Tests SDE Medication Request"""
    gen = FHIRBundleGenerator("SDE_MedRequest_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_medication_request(enc_id, "2022-01-06T09:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_MedicationRef_Pass():
    """Tests SDE Medication with Reference"""
    gen = FHIRBundleGenerator("SDE_MedRef_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    med_id = gen.add_medication()
    gen.add_medication_request_with_reference(enc_id, "2022-01-06T09:00:00.000Z", med_id)
    gen.add_medication_administration_with_reference(enc_id, "2022-01-06T12:00:00.000Z", "2022-01-06T12:30:00.000Z", med_id)
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Procedure_Pass():
    """Tests SDE Procedure"""
    gen = FHIRBundleGenerator("SDE_Procedure_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_procedure(enc_id, "2022-01-07T14:00:00.000Z", "2022-01-07T16:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_DiagnosticReportLab_Pass():
    """Tests SDE DiagnosticReport Lab"""
    gen = FHIRBundleGenerator("SDE_DRLab_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_diagnostic_report(enc_id, effective_datetime="2022-01-06T10:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_DiagnosticReportNote_Pass():
    """Tests SDE DiagnosticReport Note (Radiology, Pathology, Cardiology)"""
    gen = FHIRBundleGenerator("SDE_DRNote_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_diagnostic_report_note(enc_id, category="RAD", effective_datetime="2022-01-07T10:00:00.000Z")
    gen.add_diagnostic_report_note(enc_id, category="PATH", effective_datetime="2022-01-08T10:00:00.000Z")
    gen.add_diagnostic_report_note(enc_id, category="CARD", effective_datetime="2022-01-09T10:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_DiagnosticReportOthers_Pass():
    """Tests SDE DiagnosticReport Others (non-RAD/PATH/CARD category)"""
    gen = FHIRBundleGenerator("SDE_DROthers_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_diagnostic_report_others(enc_id, effective_datetime="2022-01-07T10:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_ServiceRequest_Pass():
    """Tests SDE Service Request"""
    gen = FHIRBundleGenerator("SDE_ServiceReq_Pass")
    gen.add_patient()
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]  # Must be qualifying for IPP
    )
    gen.add_service_request(enc_id, "2022-01-06T08:00:00.000Z")
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Location_Pass():
    """Tests SDE Location"""
    gen = FHIRBundleGenerator("SDE_Location_Pass")
    gen.add_patient()
    loc_id = gen.add_location(CODES["location_types"][0])
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"],  # Must be qualifying for IPP
        location_id=loc_id
    )
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Encounter_Pass():
    """Tests SDE Encounter - non-IP encounter overlapping with IP encounter period"""
    gen = FHIRBundleGenerator("SDE_Encounter_Pass")
    gen.add_patient()

    # IP encounter (qualifies for Initial Population)
    ip_enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-10T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"]
    )

    # Non-IP encounter that overlaps with the IP encounter period
    # This should appear in SDE Encounter because it's NOT in IP but overlaps IP period
    non_ip_enc_id = gen.add_encounter(
        start="2022-01-06T09:00:00.000Z",  # Overlaps with IP encounter
        end="2022-01-06T11:00:00.000Z",
        status="finished",
        class_code="AMB",  # Non-qualifying class
        type_coding=CODES["non_qualifying_encounter"]  # Non-qualifying type
    )

    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    return gen


def gen_SDE_Comprehensive_Pass():
    """Comprehensive test with ALL SDEs populated"""
    gen = FHIRBundleGenerator("SDE_Comprehensive_Pass")
    gen.add_patient()

    loc_id = gen.add_location(CODES["location_types"][0])

    # IP encounter
    enc_id = gen.add_encounter(
        start="2022-01-05T08:00:00.000Z",
        end="2022-01-15T12:00:00.000Z",
        status="finished",
        class_code="IMP",
        type_coding=CODES["encounter_inpatient"],  # Must be qualifying for IPP
        location_id=loc_id
    )

    # Non-IP encounter overlapping IP (for SDE Encounter)
    non_ip_enc_id = gen.add_encounter(
        start="2022-01-06T09:00:00.000Z",
        end="2022-01-06T11:00:00.000Z",
        status="finished",
        class_code="AMB",
        type_coding=CODES["non_qualifying_encounter"]
    )

    gen.add_condition(enc_id, CODES["condition_codes"][0])
    gen.add_condition(enc_id, CODES["condition_codes"][1])
    gen.add_coverage("2022-01-01T00:00:00.000Z", "2022-12-31T23:59:59.000Z")
    gen.add_device()
    gen.add_observation(enc_id, category="laboratory", value=95, effective_datetime="2022-01-06T10:00:00.000Z")
    gen.add_observation(enc_id, category="vital-signs", value=75, unit="/min", effective_datetime="2022-01-06T11:00:00.000Z")

    # Add Medication resource with reference for SDE Medication coverage
    med_id = gen.add_medication()
    gen.add_medication_request_with_reference(enc_id, "2022-01-06T09:00:00.000Z", med_id)
    gen.add_medication_administration_with_reference(enc_id, "2022-01-06T12:00:00.000Z", "2022-01-06T12:30:00.000Z", med_id)

    gen.add_procedure(enc_id, "2022-01-07T14:00:00.000Z", "2022-01-07T16:00:00.000Z")
    gen.add_diagnostic_report(enc_id, effective_datetime="2022-01-06T10:00:00.000Z")
    gen.add_diagnostic_report_note(enc_id, category="RAD", effective_datetime="2022-01-07T10:00:00.000Z")
    gen.add_service_request(enc_id, "2022-01-06T08:00:00.000Z")

    return gen


# =============================================================================
# TEST CASE REGISTRY
# Format: (series, title, description, generator_func)
# =============================================================================

TEST_CASE_GENERATORS = [
    # Qualifying Encounters - Type-based paths
    ("QualEncTypePass", "EncInpatient", "Encounter type in 'Encounter Inpatient' valueset", gen_QualEnc_EncounterInpatient_Pass),
    ("QualEncTypePass", "EDVisit", "Encounter type in 'Emergency Department Visit' valueset", gen_QualEnc_EDVisit_Pass),
    ("QualEncTypePass", "ObsServices", "Encounter type in 'Observation Services' valueset", gen_QualEnc_ObsServices_Pass),

    # Qualifying Encounters - Class-based paths (NHSN valueset)
    ("QualEncClassPass", "NHSNClassIMP", "Class code IMP in NHSN Inpatient Encounter Class Codes", gen_QualEnc_NHSNClass_IMP_Pass),
    ("QualEncClassPass", "NHSNClassACUTE", "Class code ACUTE in NHSN Inpatient Encounter Class Codes", gen_QualEnc_NHSNClass_ACUTE_Pass),
    ("QualEncClassPass", "NHSNClassNONAC", "Class code NONAC in NHSN Inpatient Encounter Class Codes", gen_QualEnc_NHSNClass_NONAC_Pass),
    ("QualEncClassPass", "NHSNClassSS", "Class code SS (short stay) in NHSN Inpatient Encounter Class Codes", gen_QualEnc_NHSNClass_SS_Pass),

    # Qualifying Encounters - Class equivalence paths
    ("QualEncClassPass", "ClassEmer", "Class code EMER matches ~emergency", gen_QualEnc_ClassEmergency_Pass),
    ("QualEncClassPass", "ClassObs", "Class code OBSENC matches ~observation encounter", gen_QualEnc_ClassObsEnc_Pass),

    # Qualifying Encounters - Status tests
    ("QualEncStatusPass", "StatusInProgress", "Encounter status 'in-progress' is valid", gen_QualEnc_Status_InProgress_Pass),
    ("QualEncStatusPass", "StatusTriaged", "Encounter status 'triaged' is valid", gen_QualEnc_Status_Triaged_Pass),
    ("QualEncStatusPass", "StatusOnleave", "Encounter status 'onleave' is valid", gen_QualEnc_Status_Onleave_Pass),
    ("QualEncStatusPass", "StatusEIE", "Encounter status 'entered-in-error' is valid", gen_QualEnc_Status_EnteredInError_Pass),

    # Qualifying Encounters - Period overlap tests
    ("QualEncPeriodPass", "PeriodStartsInMP", "Encounter starts in MP, ends after MP", gen_QualEnc_Period_StartsInMP_Pass),
    ("QualEncPeriodPass", "PeriodEndsInMP", "Encounter starts before MP, ends in MP", gen_QualEnc_Period_EndsInMP_Pass),

    # Qualifying Encounters - Fail tests
    ("QualEncFail", "StatusCancelled", "Encounter status 'cancelled' is NOT valid", gen_QualEnc_Status_Cancelled_Fail),
    ("QualEncFail", "PeriodBeforeMP", "Encounter entirely before MP fails", gen_QualEnc_Period_BeforeMP_Fail),
    ("QualEncFail", "PeriodAfterMP", "Encounter entirely after MP fails", gen_QualEnc_Period_AfterMP_Fail),
    ("QualEncFail", "NoQualCriteria", "No qualifying type or class fails", gen_QualEnc_NoQualifyingCriteria_Fail),

    # Encounters with Patient Hospital Locations - Pass tests
    ("EncLocPass", "ValidLoc", "Location type in valueset (HSLOC), overlapping period, valid status", gen_EncLoc_ValidLocation_Pass),
    ("EncLocPass", "ICU", "Location type Trauma Critical Care (HSLOC 1025-6)", gen_EncLoc_ICU_Pass),
    ("EncLocPass", "ED", "Location type Emergency Department (HSLOC 1108-0)", gen_EncLoc_ED_Pass),
    ("EncLocPass", "StatusInProgress", "Location path with status 'in-progress'", gen_EncLoc_Status_InProgress_Pass),

    # Encounters with Patient Hospital Locations - Fail tests
    ("EncLocFail", "NonQualLoc", "Location NOT in valueset fails", gen_EncLoc_NonQualifyingLocation_Fail),
    ("EncLocFail", "NoLocation", "Encounter without location fails location path", gen_EncLoc_NoLocation_Fail),
    ("EncLocFail", "StatusCancelled", "Location path with invalid status fails", gen_EncLoc_Status_Cancelled_Fail),

    # Both Paths (Union testing)
    ("BothPathsPass", "TypeAndLoc", "Encounter qualifies via BOTH type and location paths", gen_BothPaths_QualifyingAndLocation_Pass),
    ("BothPathsPass", "MultiEnc", "Multiple encounters - one via each path", gen_BothPaths_MultipleEncounters_Pass),

    # SDE Tests
    ("SDEPass", "Condition", "SDE Condition linked to IP encounter", gen_SDE_Condition_Pass),
    ("SDEPass", "Coverage", "SDE Coverage overlapping IP encounter", gen_SDE_Coverage_Pass),
    ("SDEPass", "Device", "SDE Device", gen_SDE_Device_Pass),
    ("SDEPass", "ObsLab", "SDE Observation Lab Category", gen_SDE_ObservationLab_Pass),
    ("SDEPass", "ObsVitals", "SDE Observation Vital Signs Category", gen_SDE_ObservationVitals_Pass),
    ("SDEPass", "MedAdmin", "SDE Medication Administration", gen_SDE_MedicationAdmin_Pass),
    ("SDEPass", "MedRequest", "SDE Medication Request", gen_SDE_MedicationRequest_Pass),
    ("SDEPass", "MedRef", "SDE Medication with Reference", gen_SDE_MedicationRef_Pass),
    ("SDEPass", "Procedure", "SDE Procedure", gen_SDE_Procedure_Pass),
    ("SDEPass", "DRLab", "SDE DiagnosticReport Lab", gen_SDE_DiagnosticReportLab_Pass),
    ("SDEPass", "DRNote", "SDE DiagnosticReport Note (Radiology, Pathology, Cardiology)", gen_SDE_DiagnosticReportNote_Pass),
    ("SDEPass", "DROthers", "SDE DiagnosticReport Others (non-RAD/PATH/CARD)", gen_SDE_DiagnosticReportOthers_Pass),
    ("SDEPass", "ServiceReq", "SDE Service Request", gen_SDE_ServiceRequest_Pass),
    ("SDEPass", "Location", "SDE Location", gen_SDE_Location_Pass),
    ("SDEPass", "Encounter", "SDE Encounter - non-IP encounter overlapping IP", gen_SDE_Encounter_Pass),
    ("SDEPass", "Comprehensive", "Comprehensive test with ALL SDEs populated", gen_SDE_Comprehensive_Pass),
]


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def generate_test_case_id():
    """Generate a MongoDB-style ObjectId (24 hex characters)"""
    return uuid.uuid4().hex[:24]


def main():
    """Main function to generate all test cases"""

    print("=" * 70)
    print("ACHMeasureMing Comprehensive Test Case Generator")
    print("=" * 70)
    print(f"Measurement Period: {MP_START} to {MP_END}")
    print()

    # Create output directory (clean up old one first)
    test_cases_dir = "ACHMeasureMing-v0.0.000-FHIR-TestCases"
    zip_file = f"{test_cases_dir}.zip"

    # Remove old directory and zip if they exist
    import shutil
    if os.path.exists(test_cases_dir):
        print(f"Removing old directory: {test_cases_dir}")
        shutil.rmtree(test_cases_dir)
    if os.path.exists(zip_file):
        print(f"Removing old zip: {zip_file}")
        os.remove(zip_file)

    os.makedirs(test_cases_dir, exist_ok=True)

    madie_metadata = []  # Array format for .madie file

    # Generate each test case
    for i, (series, title, description, generator_func) in enumerate(TEST_CASE_GENERATORS, 1):
        print(f"[{i:2d}] Generating: {series}-{title}")

        # Create UUID for test case directory - this will also be the patient ID
        patient_id = str(uuid.uuid4())
        test_case_id = generate_test_case_id()

        # Create test case directory
        test_case_dir = os.path.join(test_cases_dir, patient_id)
        os.makedirs(test_case_dir, exist_ok=True)

        # Create generator with the patient_id matching the folder UUID
        gen = FHIRBundleGenerator(f"{series}_{title}", patient_id=patient_id)

        # Call the generator function logic - we need to modify generators to accept gen
        # For now, regenerate the bundle with correct patient_id
        temp_gen = generator_func()

        # Copy the bundle structure but update patient references
        gen.bundle = temp_gen.bundle

        # Update patient ID in all resources
        for entry in gen.bundle["entry"]:
            resource = entry["resource"]

            # Update Patient resource
            if resource["resourceType"] == "Patient":
                resource["id"] = patient_id
                entry["fullUrl"] = f"https://madie.cms.gov/Patient/{patient_id}"
                entry["request"]["url"] = f"Patient/{patient_id}"

                # Update identifier value
                if "identifier" in resource:
                    for identifier in resource["identifier"]:
                        identifier["value"] = patient_id

                # Update name to use series/title format
                if "name" in resource:
                    resource["name"] = [{"family": series, "given": [title]}]

            # Update references to patient
            elif "subject" in resource:
                resource["subject"]["reference"] = f"Patient/{patient_id}"

            if "beneficiary" in resource:
                resource["beneficiary"]["reference"] = f"Patient/{patient_id}"

            if "patient" in resource and isinstance(resource["patient"], dict):
                resource["patient"]["reference"] = f"Patient/{patient_id}"

        # Determine expected IPP count based on series name and special cases
        # "Fail" series should have count=0, "Pass" series should have count=1
        # Special case: MultiEnc has 2 qualifying encounters
        if "Fail" in series:
            expected_ipp = 0
        elif "MultiEnc" in title:
            expected_ipp = 2  # Multiple encounters test case
        else:
            expected_ipp = 1

        # Add MeasureReport with expected population values (required for MADiE import)
        gen.patient_id = patient_id  # Update patient_id for MeasureReport
        gen.add_measure_report(description, expected_ipp)

        # Filename format: MeasureName-Version-SeriesTitle.json (no hyphen between series and title)
        filename = f"ACHMeasureMing-v0.0.000-{series}{title}.json"
        filepath = os.path.join(test_case_dir, filename)

        # Save test case
        gen.save(filepath)

        # Add to .madie metadata array
        # Note: series is stored as empty string to match MADiE export format
        # The series info is encoded in the title for organization
        madie_metadata.append({
            "testCaseId": test_case_id,
            "patientId": patient_id,
            "title": f"{series}{title}",  # Combine series+title as the title
            "series": "",  # Empty string matches MADiE export format
            "description": description
        })

    # Generate README.txt
    readme_path = os.path.join(test_cases_dir, "README.txt")
    with open(readme_path, 'w', newline='\n') as f:
        f.write("The purpose of this file is to allow users to view the mapping of test case names to their test case UUIDs.\n")
        f.write("In order to find a specific test case file in the export, first locate the test case name in this document\n")
        f.write("and then use the associated UUID to find the name of the folder in the export.\n\n")
        for i, tc in enumerate(madie_metadata, 1):
            f.write(f"Case # {i} - {tc['patientId']} = {tc['series']}-{tc['title']}\n")

    print(f"\n  Created README: {readme_path}")

    # Generate .madie metadata file (array format matching NHSNHypoglycemia)
    madie_path = os.path.join(test_cases_dir, ".madie")
    with open(madie_path, 'w', newline='\n') as f:
        json.dump(madie_metadata, f)

    print(f"  Created .madie: {madie_path}")

    print("\n" + "=" * 70)
    print("Test Case Generation Summary")
    print("=" * 70)
    print(f"Total test cases generated: {len(madie_metadata)}")
    print(f"Output directory: {test_cases_dir}")

    # Group by series
    series_groups = {}
    for tc in madie_metadata:
        series = tc['series']
        if series not in series_groups:
            series_groups[series] = []
        series_groups[series].append(tc['title'])

    print("\nTest Cases by Series:")
    for series, titles in series_groups.items():
        print(f"\n  {series}:")
        for t in titles:
            print(f"    - {t}")

    # Create zip file with files at root level (not inside parent folder)
    # This matches MADiE's expected import format
    zip_filename = f"{test_cases_dir}.zip"
    print(f"\nCreating zip file: {zip_filename}")

    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(test_cases_dir):
            for file in files:
                file_path = os.path.join(root, file)
                # Get path relative to the test_cases_dir (not including test_cases_dir itself)
                # This puts files at root level in zip: uuid/file.json instead of FolderName/uuid/file.json
                rel_path = os.path.relpath(file_path, test_cases_dir)
                zipf.write(file_path, rel_path)
                print(f"  Added: {rel_path}")

    print(f"\n  Zip created: {zip_filename}")

    print("\n" + "=" * 70)
    print("Next steps:")
    print("1. Import the zip file into MADiE")
    print("2. Run measure execution")
    print("3. Verify each test case passes/fails as expected")
    print("=" * 70)


if __name__ == "__main__":
    main()
