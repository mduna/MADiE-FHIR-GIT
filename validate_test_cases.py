#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate generated ACHMeasureMing test cases
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
import os
from collections import Counter

def validate_test_case(filepath):
    """Validate a single test case file"""
    errors = []
    warnings = []

    try:
        # Check JSON syntax
        with open(filepath, 'r') as f:
            data = json.load(f)

        # Check bundle structure
        if data.get("resourceType") != "Bundle":
            errors.append("Not a Bundle resource")
            return errors, warnings

        if data.get("type") != "transaction":
            errors.append("Bundle type is not 'transaction'")

        # Check entries
        entries = data.get("entry", [])
        if not entries:
            errors.append("Bundle has no entries")
            return errors, warnings

        # Count resources
        resource_types = Counter()
        patient_count = 0

        for entry in entries:
            resource = entry.get("resource", {})
            resource_type = resource.get("resourceType")
            resource_types[resource_type] += 1

            if resource_type == "Patient":
                patient_count += 1

                # Validate Patient structure
                if not resource.get("birthDate"):
                    warnings.append("Patient missing birthDate")
                if not resource.get("gender"):
                    warnings.append("Patient missing gender")

            # Check meta profiles
            meta = resource.get("meta", {})
            profiles = meta.get("profile", [])
            if not profiles and resource_type != "Organization":
                warnings.append(f"{resource_type} missing QI-Core profile")

        # Validate Patient count
        if patient_count == 0:
            errors.append("No Patient resource found")
        elif patient_count > 1:
            warnings.append(f"Multiple Patient resources ({patient_count})")

        return errors, warnings, resource_types

    except json.JSONDecodeError as e:
        return [f"Invalid JSON: {str(e)}"], [], Counter()
    except Exception as e:
        return [f"Error: {str(e)}"], [], Counter()


def main():
    """Validate all test cases"""

    print("=" * 60)
    print("ACHMeasureMing Test Case Validator")
    print("=" * 60)
    print()

    test_cases_dir = "ACHMeasureMing-v0.0.000-FHIR-TestCases"

    if not os.path.exists(test_cases_dir):
        print(f"[ERROR] Directory not found: {test_cases_dir}")
        return

    # Find all test case JSON files
    test_cases = []
    for root, dirs, files in os.walk(test_cases_dir):
        for file in files:
            if file.endswith(".json") and file != ".madie":
                filepath = os.path.join(root, file)
                test_cases.append(filepath)

    print(f"Found {len(test_cases)} test cases to validate\n")

    all_valid = True
    total_errors = 0
    total_warnings = 0
    resource_summary = Counter()

    for i, filepath in enumerate(test_cases, 1):
        filename = os.path.basename(filepath)
        print(f"[{i}/{len(test_cases)}] Validating: {filename}")

        errors, warnings, resource_types = validate_test_case(filepath)

        if errors:
            print(f"  [ERROR] {len(errors)} error(s)")
            for error in errors:
                print(f"    - {error}")
            all_valid = False
            total_errors += len(errors)

        if warnings:
            print(f"  [WARN] {len(warnings)} warning(s)")
            for warning in warnings:
                print(f"    - {warning}")
            total_warnings += len(warnings)

        if not errors and not warnings:
            print("  [OK] Valid")

        # Print resource summary for this test case
        if resource_types:
            print(f"  Resources: {dict(resource_types)}")
            resource_summary.update(resource_types)

        print()

    # Overall summary
    print("=" * 60)
    print("Validation Summary")
    print("=" * 60)
    print(f"Total test cases: {len(test_cases)}")
    print(f"Total errors: {total_errors}")
    print(f"Total warnings: {total_warnings}")
    print(f"All valid: {'YES' if all_valid else 'NO'}")
    print()
    print("Overall Resource Usage:")
    for resource_type, count in sorted(resource_summary.items()):
        print(f"  {resource_type}: {count}")

    if all_valid:
        print("\n[SUCCESS] All test cases are valid!")
    else:
        print("\n[FAILED] Some test cases have errors. Please review above.")


if __name__ == "__main__":
    main()
