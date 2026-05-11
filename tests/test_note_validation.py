#!/usr/bin/env python3
"""
Test script for note validation functionality

This script tests the note validation and cleanup functionality
to prevent ArchivesSpace save errors.
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.validators import validate_note_structure
from templates.note_templates import clean_malformed_notes


def test_note_validation():
    """Test the note validation functionality"""
    print("Testing Note Validation")
    print("=" * 40)
    
    # Test valid multipart note
    print("\n1. Testing valid multipart note...")
    valid_multipart = {
        "jsonmodel_type": "note_multipart",
        "type": "abstract",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": "This is a test abstract note.",
                "publish": True
            }
        ],
        "publish": True
    }
    
    is_valid, message = validate_note_structure(valid_multipart)
    if is_valid:
        print("✓ Valid multipart note passed validation")
    else:
        print(f"❌ Valid multipart note failed: {message}")
        return False
    
    # Test valid singlepart note
    print("\n2. Testing valid singlepart note...")
    valid_singlepart = {
        "jsonmodel_type": "note_singlepart",
        "type": "physdesc",
        "content": ["1 container"],
        "publish": True
    }
    
    is_valid, message = validate_note_structure(valid_singlepart)
    if is_valid:
        print("✓ Valid singlepart note passed validation")
    else:
        print(f"❌ Valid singlepart note failed: {message}")
        return False
    
    # Test malformed note (missing content)
    print("\n3. Testing malformed note (missing content)...")
    malformed_note = {
        "jsonmodel_type": "note_multipart",
        "type": "abstract",
        "subnotes": [],
        "publish": True
    }
    
    is_valid, message = validate_note_structure(malformed_note)
    if not is_valid:
        print(f"✓ Malformed note correctly identified: {message}")
    else:
        print("❌ Malformed note should have failed validation")
        return False
    
    # Test malformed note (missing type)
    print("\n4. Testing malformed note (missing type)...")
    malformed_note2 = {
        "jsonmodel_type": "note_multipart",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": "This note has no type.",
                "publish": True
            }
        ],
        "publish": True
    }
    
    is_valid, message = validate_note_structure(malformed_note2)
    if not is_valid:
        print(f"✓ Malformed note correctly identified: {message}")
    else:
        print("❌ Malformed note should have failed validation")
        return False
    
    # Test abstract note fixing
    print("\n5. Testing abstract note fixing...")
    abstract_note = {
        "persistent_id": "test123",
        "type": "abstract",
        "content": ["This is an abstract note that needs to be converted."],
        "publish": True
    }
    
    test_record_with_abstract = {
        "title": "Test Record with Abstract",
        "notes": [abstract_note]
    }
    
    print(f"Original note type: {test_record_with_abstract['notes'][0]['type']}")
    fixed_record = clean_malformed_notes(test_record_with_abstract)
    print(f"Fixed note type: {fixed_record['notes'][0]['type']}")
    print(f"Fixed note jsonmodel_type: {fixed_record['notes'][0].get('jsonmodel_type', 'missing')}")
    
    if (fixed_record['notes'][0]['type'] == 'abstract' and 
        fixed_record['notes'][0].get('jsonmodel_type') == 'note_singlepart'):
        print("✓ Abstract note was successfully fixed with proper structure")
    else:
        print("❌ Abstract note was not fixed properly")
        return False
    
    # Test cleanup function
    print("\n6. Testing note cleanup function...")
    test_record = {
        "title": "Test Record",
        "notes": [
            valid_multipart,  # Valid note
            malformed_note,   # Malformed note
            valid_singlepart, # Valid note
            malformed_note2   # Malformed note
        ]
    }
    
    print(f"Original notes count: {len(test_record['notes'])}")
    cleaned_record = clean_malformed_notes(test_record)
    print(f"Cleaned notes count: {len(cleaned_record['notes'])}")
    
    if len(cleaned_record['notes']) == 2:
        print("✓ Note cleanup function worked correctly")
    else:
        print(f"❌ Note cleanup function failed. Expected 2 notes, got {len(cleaned_record['notes'])}")
        return False
    
    print("\n✅ All note validation tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_note_validation()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
