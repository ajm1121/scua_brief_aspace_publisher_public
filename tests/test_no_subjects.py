#!/usr/bin/env python3
"""
Test script for subject processor with no existing subjects

This script tests the subject processor when a record has no existing subjects.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.subject_processor import check_and_update_subjects


def test_no_existing_subjects():
    """Test the subject processor with a record that has no subjects"""
    print("Testing Subject Processor with No Existing Subjects")
    print("=" * 60)
    
    # Create a sample record with NO subjects
    sample_record = {
        "title": "Test Collection",
        "notes": []
    }
    
    print("Sample record (no subjects):")
    print(json.dumps(sample_record, indent=2))
    
    print("\nTesting check_and_update_subjects() with mock login:")
    # Create a mock login object
    mock_login = {"base_url": "http://example.com"}
    
    # Test the function
    try:
        result = check_and_update_subjects(sample_record, mock_login)
        print("Function completed successfully")
        print(f"Final record has {len(result.get('subjects', []))} subjects")
    except Exception as e:
        print(f"Function failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        test_no_existing_subjects()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
