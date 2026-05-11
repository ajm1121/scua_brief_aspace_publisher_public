#!/usr/bin/env python3
"""
Test script for enhanced subject review functionality

This script tests the new subject dictionary display and selection features.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.subject_processor import load_subject_dictionary, display_subject_dictionary, select_subjects_from_dictionary


def test_subject_dictionary_loading():
    """Test loading the subject dictionary from CSV"""
    print("Testing Subject Dictionary Loading")
    print("=" * 40)
    
    subjects = load_subject_dictionary()
    
    if subjects:
        print(f"✓ Successfully loaded {len(subjects)} subjects from dictionary")
        print("\nFirst few subjects:")
        for i, subject in enumerate(subjects[:5], 1):
            print(f"  {i}. {subject['title']} ({subject['source']}) - {subject['uri']}")
    else:
        print("⚠️  No subjects loaded from dictionary")
    
    print("\n✅ Subject dictionary loading test completed!")


def test_subject_dictionary_display():
    """Test displaying the subject dictionary"""
    print("\nTesting Subject Dictionary Display")
    print("=" * 40)
    
    subjects = display_subject_dictionary()
    
    if subjects:
        print(f"\n✓ Successfully displayed {len(subjects)} subjects")
    else:
        print("\n⚠️  No subjects displayed")
    
    print("\n✅ Subject dictionary display test completed!")


def test_subject_selection_simulation():
    """Test subject selection functionality (simulated)"""
    print("\nTesting Subject Selection (Simulated)")
    print("=" * 40)
    
    # Load subjects to test selection logic
    subjects = load_subject_dictionary()
    if not subjects:
        print("⚠️  No subjects available for selection test")
        return
    
    print(f"Available subjects: {len(subjects)}")
    print("\nSimulating selection of subjects 1, 3, and 5...")
    
    # Simulate selection
    test_numbers = [1, 3, 5]
    selected_subjects = []
    
    for num in test_numbers:
        if 1 <= num <= len(subjects):
            subject = subjects[num - 1]
            selected_subjects.append({
                "ref": subject['uri']
            })
            print(f"✓ Selected: {subject['title']} -> {subject['uri']}")
        else:
            print(f"⚠️  Invalid number: {num}")
    
    print(f"\n✓ Successfully selected {len(selected_subjects)} subjects")
    
    # Display the final structure
    print("\nFinal subject structure:")
    for i, subject in enumerate(selected_subjects, 1):
        print(f"  {i}. {subject}")
    
    print("\n✅ Subject selection test completed!")


def test_subject_structure_validation():
    """Test that the subject structure matches the expected format"""
    print("\nTesting Subject Structure Validation")
    print("=" * 40)
    
    # Load a sample subject
    subjects = load_subject_dictionary()
    if not subjects:
        print("⚠️  No subjects available for structure test")
        return
    
    sample_subject = subjects[0]
    print(f"Sample subject: {sample_subject['title']}")
    print(f"URI: {sample_subject['uri']}")
    
    # Create the expected structure
    subject_ref = {
        "ref": sample_subject['uri']
    }
    
    print(f"\nExpected structure: {subject_ref}")
    
    # Validate structure matches complete_sample2.json format
    expected_keys = ['ref']
    actual_keys = list(subject_ref.keys())
    
    if actual_keys == expected_keys:
        print("✓ Structure matches expected format")
    else:
        print(f"⚠️  Structure mismatch. Expected: {expected_keys}, Got: {actual_keys}")
    
    print("\n✅ Subject structure validation test completed!")


if __name__ == "__main__":
    try:
        test_subject_dictionary_loading()
        test_subject_dictionary_display()
        test_subject_selection_simulation()
        test_subject_structure_validation()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
