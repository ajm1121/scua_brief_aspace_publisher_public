#!/usr/bin/env python3
"""
Debug script for subject processor

This script tests the subject processor to see why the enhancement isn't showing up.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.subject_processor import check_and_update_subjects, load_subject_dictionary, display_subject_dictionary


def test_subject_processor():
    """Test the subject processor with a sample record"""
    print("Testing Subject Processor")
    print("=" * 40)
    
    # Create a sample record with subjects (like complete_sample2.json)
    sample_record = {
        "subjects": [
            {"ref": "/subjects/746"},
            {"ref": "/subjects/3730"},
            {"ref": "/subjects/23407"}
        ]
    }
    
    print("Sample record:")
    print(json.dumps(sample_record, indent=2))
    
    print("\nTesting load_subject_dictionary():")
    subjects = load_subject_dictionary()
    print(f"Loaded {len(subjects)} subjects from dictionary")
    
    print("\nTesting display_subject_dictionary():")
    display_subject_dictionary()
    
    print("\nTesting check_and_update_subjects() with mock login:")
    # Create a mock login object
    mock_login = {"base_url": "http://example.com"}
    
    # Test the function (this will fail on the objRec call, but we can see if it gets to the dictionary part)
    try:
        result = check_and_update_subjects(sample_record, mock_login)
        print("Function completed successfully")
    except Exception as e:
        print(f"Function failed with error: {str(e)}")
        print("This is expected since we don't have a real ArchivesSpace connection")


if __name__ == "__main__":
    try:
        test_subject_processor()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
