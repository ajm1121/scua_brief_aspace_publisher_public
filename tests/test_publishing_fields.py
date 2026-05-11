#!/usr/bin/env python3
"""
Test script for publishing field updates

This script tests the finding_aid_author and finding_aid_date field updates.
"""

import sys
import os
from datetime import datetime

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.publishing_helpers import update_finding_aid_author, update_finding_aid_date, update_publishing_fields


def test_finding_aid_author():
    """Test finding_aid_author field updates"""
    print("Testing Finding Aid Author Updates")
    print("=" * 40)
    
    test_cases = [
        # (input, expected_output, description)
        ("", "Finding aid prepared by staff", "Empty string"),
        (None, "Finding aid prepared by staff", "None value"),
        ("   ", "Finding aid prepared by staff", "Whitespace only"),
        ("Original author", "Original author, updated by staff", "Existing author"),
        ("Finding aid prepared by staff", "Finding aid prepared by staff, updated by staff", "Already has 'prepared by staff'"),
        ("Author, updated by staff", "Author, updated by staff", "Already has 'updated by staff'"),
        ("Finding aid prepared by University of Oregon Libraries, Archivists' Toolkit Project Team", 
         "Finding aid prepared by University of Oregon Libraries, Archivists' Toolkit Project Team, updated by staff",
         "Complex existing author")
    ]
    
    for i, (input_val, expected, description) in enumerate(test_cases, 1):
        result = update_finding_aid_author(input_val)
        status = "✅" if result == expected else "❌"
        print(f"{status} Test {i}: {description}")
        print(f"   Input:    '{input_val}'")
        print(f"   Expected: '{expected}'")
        print(f"   Got:      '{result}'")
        if result != expected:
            print(f"   ❌ MISMATCH!")
        print()
    
    print("✅ Finding aid author tests completed!")


def test_finding_aid_date():
    """Test finding_aid_date field updates"""
    print("\nTesting Finding Aid Date Updates")
    print("=" * 40)
    
    current_year = str(datetime.now().year)
    
    test_cases = [
        # (input, expected_output, description)
        ("", current_year, "Empty string"),
        (None, current_year, "None value"),
        ("   ", current_year, "Whitespace only"),
        ("2010", f"2010; {current_year}", "Single year"),
        ("c2010", f"c2010; {current_year}", "Circa year"),
        (f"{current_year}", f"{current_year}", "Current year only"),
        (f"2010; {current_year}", f"2010; {current_year}", "Already has current year"),
        ("c2010; 2020", f"c2010; 2020; {current_year}", "Multiple years without current"),
        ("c2010; 2020; 2021", f"c2010; 2020; 2021; {current_year}", "Multiple years without current"),
    ]
    
    for i, (input_val, expected, description) in enumerate(test_cases, 1):
        result = update_finding_aid_date(input_val)
        status = "✅" if result == expected else "❌"
        print(f"{status} Test {i}: {description}")
        print(f"   Input:    '{input_val}'")
        print(f"   Expected: '{expected}'")
        print(f"   Got:      '{result}'")
        if result != expected:
            print(f"   ❌ MISMATCH!")
        print()
    
    print("✅ Finding aid date tests completed!")


def test_complete_record_update():
    """Test updating a complete record"""
    print("\nTesting Complete Record Update")
    print("=" * 40)
    
    # Test record with existing fields
    test_record = {
        "title": "Test Collection",
        "finding_aid_author": "Finding aid prepared by University of Oregon Libraries, Archivists' Toolkit Project Team",
        "finding_aid_date": "c2010; 2020",
        "publish": False
    }
    
    print("Original record:")
    print(f"  finding_aid_author: '{test_record['finding_aid_author']}'")
    print(f"  finding_aid_date: '{test_record['finding_aid_date']}'")
    
    # Update the record
    updated_record = update_publishing_fields(test_record)
    
    print("\nUpdated record:")
    print(f"  finding_aid_author: '{updated_record['finding_aid_author']}'")
    print(f"  finding_aid_date: '{updated_record['finding_aid_date']}'")
    
    # Verify updates
    current_year = str(datetime.now().year)
    expected_author = "Finding aid prepared by University of Oregon Libraries, Archivists' Toolkit Project Team, updated by staff"
    expected_date = f"c2010; 2020; {current_year}"
    
    author_correct = updated_record['finding_aid_author'] == expected_author
    date_correct = updated_record['finding_aid_date'] == expected_date
    
    print(f"\n✅ Author update: {'PASS' if author_correct else 'FAIL'}")
    print(f"✅ Date update: {'PASS' if date_correct else 'FAIL'}")
    
    if author_correct and date_correct:
        print("✅ Complete record update test PASSED!")
    else:
        print("❌ Complete record update test FAILED!")
    
    print("\n✅ Complete record update tests completed!")


def test_record_without_fields():
    """Test updating a record without existing fields"""
    print("\nTesting Record Without Existing Fields")
    print("=" * 40)
    
    # Test record without finding aid fields
    test_record = {
        "title": "Test Collection",
        "publish": False
    }
    
    print("Original record (no finding aid fields):")
    print(f"  finding_aid_author: {test_record.get('finding_aid_author', 'NOT SET')}")
    print(f"  finding_aid_date: {test_record.get('finding_aid_date', 'NOT SET')}")
    
    # Update the record
    updated_record = update_publishing_fields(test_record)
    
    print("\nUpdated record:")
    print(f"  finding_aid_author: '{updated_record['finding_aid_author']}'")
    print(f"  finding_aid_date: '{updated_record['finding_aid_date']}'")
    
    # Verify updates
    current_year = str(datetime.now().year)
    expected_author = "Finding aid prepared by staff"
    expected_date = current_year
    
    author_correct = updated_record['finding_aid_author'] == expected_author
    date_correct = updated_record['finding_aid_date'] == expected_date
    
    print(f"\n✅ Author update: {'PASS' if author_correct else 'FAIL'}")
    print(f"✅ Date update: {'PASS' if date_correct else 'FAIL'}")
    
    if author_correct and date_correct:
        print("✅ Record without fields test PASSED!")
    else:
        print("❌ Record without fields test FAILED!")
    
    print("\n✅ Record without fields tests completed!")


if __name__ == "__main__":
    try:
        test_finding_aid_author()
        test_finding_aid_date()
        test_complete_record_update()
        test_record_without_fields()
        
        print("\n" + "="*50)
        print("ALL PUBLISHING FIELD TESTS COMPLETED!")
        print("="*50)
        
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
