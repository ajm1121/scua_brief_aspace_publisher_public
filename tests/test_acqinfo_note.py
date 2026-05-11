#!/usr/bin/env python3
"""
Test script for acqinfo note functionality

This script tests the new Immediate Source of Acquisition note functionality.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from templates.note_templates import create_acqinfo_note, check_required_notes


def test_acqinfo_note_creation():
    """Test creating an acqinfo note"""
    print("Testing Acqinfo Note Creation")
    print("=" * 40)
    
    print("Testing with default 'Unknown' selection...")
    # Simulate user choosing default
    with open('test_input.txt', 'w') as f:
        f.write('y\n')  # Use default
    
    # Redirect stdin to read from our test input
    original_stdin = sys.stdin
    sys.stdin = open('test_input.txt', 'r')
    
    try:
        note = create_acqinfo_note()
        if note:
            print("✓ Acqinfo note created successfully")
            print("Note structure:")
            print(json.dumps(note, indent=2))
            
            # Validate the structure
            if (note.get('type') == 'acqinfo' and 
                note.get('jsonmodel_type') == 'note_multipart' and
                note.get('subnotes') and
                len(note['subnotes']) == 1 and
                note['subnotes'][0].get('content') == 'Unknown'):
                print("✓ Note structure is correct")
            else:
                print("⚠️  Note structure is incorrect")
        else:
            print("⚠️  No note was created")
    finally:
        sys.stdin.close()
        sys.stdin = original_stdin
        os.remove('test_input.txt')
    
    print("\n✅ Acqinfo note creation test completed!")


def test_required_notes_with_acqinfo():
    """Test that acqinfo is now in the required notes list"""
    print("\nTesting Required Notes List")
    print("=" * 40)
    
    # Create a record missing acqinfo
    record_without_acqinfo = {
        "notes": [
            {
                "type": "abstract",
                "jsonmodel_type": "note_singlepart",
                "content": ["Test abstract"]
            },
            {
                "type": "accessrestrict",
                "jsonmodel_type": "note_multipart",
                "subnotes": [{"content": "Test access restrictions"}]
            }
        ]
    }
    
    missing_notes = check_required_notes(record_without_acqinfo)
    
    if 'acqinfo' in missing_notes:
        print("✓ Acqinfo is correctly identified as a required note")
        print(f"Missing notes: {missing_notes}")
    else:
        print("⚠️  Acqinfo is not being identified as a required note")
    
    # Test with acqinfo present
    record_with_acqinfo = record_without_acqinfo.copy()
    record_with_acqinfo["notes"].append({
        "type": "acqinfo",
        "jsonmodel_type": "note_multipart",
        "subnotes": [{"content": "Unknown"}]
    })
    
    missing_notes_with = check_required_notes(record_with_acqinfo)
    
    if 'acqinfo' not in missing_notes_with:
        print("✓ Acqinfo is correctly recognized when present")
    else:
        print("⚠️  Acqinfo is still showing as missing when present")
    
    print("\n✅ Required notes test completed!")


def test_acqinfo_note_structure():
    """Test that the acqinfo note matches the expected structure from complete_sample3.json"""
    print("\nTesting Acqinfo Note Structure")
    print("=" * 40)
    
    # Expected structure from complete_sample3.json
    expected_structure = {
        "jsonmodel_type": "note_multipart",
        "type": "acqinfo",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": "Unknown",
                "publish": True
            }
        ],
        "publish": True
    }
    
    # Create a note using our function (simulating default selection)
    with open('test_input.txt', 'w') as f:
        f.write('y\n')  # Use default
    
    original_stdin = sys.stdin
    sys.stdin = open('test_input.txt', 'r')
    
    try:
        note = create_acqinfo_note()
        
        # Compare structures
        if (note.get('type') == expected_structure['type'] and
            note.get('jsonmodel_type') == expected_structure['jsonmodel_type'] and
            note.get('publish') == expected_structure['publish'] and
            len(note.get('subnotes', [])) == len(expected_structure['subnotes']) and
            note['subnotes'][0].get('jsonmodel_type') == expected_structure['subnotes'][0]['jsonmodel_type'] and
            note['subnotes'][0].get('content') == expected_structure['subnotes'][0]['content'] and
            note['subnotes'][0].get('publish') == expected_structure['subnotes'][0]['publish']):
            print("✓ Acqinfo note structure matches expected format")
        else:
            print("⚠️  Acqinfo note structure does not match expected format")
            print("Expected:")
            print(json.dumps(expected_structure, indent=2))
            print("Actual:")
            print(json.dumps(note, indent=2))
    finally:
        sys.stdin.close()
        sys.stdin = original_stdin
        os.remove('test_input.txt')
    
    print("\n✅ Acqinfo note structure test completed!")


if __name__ == "__main__":
    try:
        test_acqinfo_note_creation()
        test_required_notes_with_acqinfo()
        test_acqinfo_note_structure()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
