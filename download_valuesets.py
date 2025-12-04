#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download value sets from VSAC for ACHMeasureMing test case generation
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import requests
import json
import os
from typing import Dict, List

# VSAC API Key - load from environment variable
VSAC_API_KEY = os.environ.get("VSAC_API_KEY")

if not VSAC_API_KEY:
    print("ERROR: VSAC_API_KEY environment variable is not set.")
    print("Please set it using: set VSAC_API_KEY=your-api-key")
    sys.exit(1)

# Value sets needed
VALUE_SETS = {
    "inpatient_emergency_observation_locations": "2.16.840.1.113762.1.4.1046.265",
    "emergency_department_visit": "2.16.840.1.113883.3.117.1.7.1.292",
    "encounter_inpatient": "2.16.840.1.113883.3.666.5.307",
    "observation_services": "2.16.840.1.113762.1.4.1111.143",
    "nhsn_inpatient_encounter_class": "2.16.840.1.113762.1.4.1046.274"
}

def download_valueset(oid: str, api_key: str) -> Dict:
    """Download a value set from VSAC FHIR API"""

    # VSAC FHIR API endpoint
    url = f"https://cts.nlm.nih.gov/fhir/ValueSet/{oid}/$expand"

    headers = {
        "Accept": "application/fhir+json",
        "Authorization": f"Basic {api_key}"
    }

    print(f"Downloading value set {oid}...")

    try:
        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            print(f"  [OK] Successfully downloaded {oid}")
            return response.json()
        else:
            print(f"  [FAIL] Failed to download {oid}: {response.status_code}")
            print(f"    Response: {response.text[:200]}")
            return None

    except Exception as e:
        print(f"  [ERROR] Error downloading {oid}: {str(e)}")
        return None

def extract_codes(valueset_json: Dict) -> List[Dict]:
    """Extract codes from a ValueSet expansion"""

    if not valueset_json:
        return []

    codes = []

    try:
        if "expansion" in valueset_json and "contains" in valueset_json["expansion"]:
            for concept in valueset_json["expansion"]["contains"]:
                codes.append({
                    "system": concept.get("system"),
                    "code": concept.get("code"),
                    "display": concept.get("display")
                })

        print(f"  Extracted {len(codes)} codes")
        return codes

    except Exception as e:
        print(f"  Error extracting codes: {str(e)}")
        return []

def main():
    """Main function to download all value sets"""

    print("=" * 60)
    print("VSAC Value Set Downloader")
    print("=" * 60)
    print()

    # Create output directory
    os.makedirs("valuesets", exist_ok=True)

    all_codes = {}

    for name, oid in VALUE_SETS.items():
        print(f"\n[{name}]")
        print(f"OID: {oid}")

        # Download value set
        valueset_json = download_valueset(oid, VSAC_API_KEY)

        if valueset_json:
            # Save raw JSON
            output_file = f"valuesets/{name}.json"
            with open(output_file, 'w') as f:
                json.dump(valueset_json, f, indent=2)
            print(f"  Saved to: {output_file}")

            # Extract codes
            codes = extract_codes(valueset_json)
            all_codes[name] = codes

            # Save extracted codes
            codes_file = f"valuesets/{name}_codes.json"
            with open(codes_file, 'w') as f:
                json.dump(codes, f, indent=2)
            print(f"  Codes saved to: {codes_file}")

    # Save summary
    summary = {
        "total_valuesets": len(VALUE_SETS),
        "downloaded": len(all_codes),
        "valuesets": {
            name: {
                "oid": VALUE_SETS[name],
                "code_count": len(codes),
                "sample_codes": codes[:3] if codes else []
            }
            for name, codes in all_codes.items()
        }
    }

    with open("valuesets/summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 60)
    print("Download Summary")
    print("=" * 60)
    print(f"Total value sets: {summary['total_valuesets']}")
    print(f"Successfully downloaded: {summary['downloaded']}")
    print()

    for name, info in summary['valuesets'].items():
        print(f"{name}: {info['code_count']} codes")

    print("\nAll files saved to ./valuesets/")

if __name__ == "__main__":
    main()
