#!/usr/bin/env python3
"""
Debug script for bioghist note issue

This script tests the bioghist note structure and validation.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.validators import validate_note_structure
from utils.formatters import format_note_display, extract_note_text


def debug_bioghist_note():
    """Debug the bioghist note structure"""
    print("Debugging bioghist note structure")
    print("=" * 40)
    
    # Load the sample record
    try:
        with open('complete_sample2.json', 'r') as f:
            record = json.load(f)
    except Exception as e:
        print(f"Error loading complete_sample2.json: {e}")
        return
    
    notes = record.get("notes", [])
    print(f"Total notes found: {len(notes)}")
    
    # Find and examine the bioghist note
    bioghist_note = None
    for i, note in enumerate(notes):
        note_type = note.get('type')
        print(f"Note {i+1}: type = {note_type}")
        
        if note_type == 'bioghist':
            bioghist_note = note
            print(f"Found bioghist note at index {i}")
            break
    
    if bioghist_note:
        print(f"\nBioghist note structure:")
        print(json.dumps(bioghist_note, indent=2))
        
        print(f"\nNote display:")
        print(format_note_display(bioghist_note))
        
        print(f"\nNote text extraction:")
        print(extract_note_text(bioghist_note))
        
        print(f"\nValidation:")
        is_valid, message = validate_note_structure(bioghist_note)
        print(f"Valid: {is_valid}")
        print(f"Message: {message}")
        
    else:
        print("No bioghist note found!")
    
    # Test all notes
    print(f"\nTesting all notes:")
    for i, note in enumerate(notes):
        note_type = note.get('type')
        is_valid, message = validate_note_structure(note)
        print(f"Note {i+1} ({note_type}): Valid={is_valid}, Message={message}")


if __name__ == "__main__":
    try:
        debug_bioghist_note()
    except KeyboardInterrupt:
        print("\n\nDebug cancelled by user.")
    except Exception as e:
        print(f"\nDebug failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
