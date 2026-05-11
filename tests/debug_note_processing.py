#!/usr/bin/env python3
"""
Debug script for note processing flow

This script traces through the exact note processing logic to find the issue.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from templates.note_templates import check_required_notes, suggest_fill_empty_note
from utils.formatters import format_note_display


def debug_note_processing():
    """Debug the note processing flow"""
    print("Debugging note processing flow")
    print("=" * 40)
    
    # Load the sample record
    try:
        with open('complete_sample2.json', 'r') as f:
            record = json.load(f)
    except Exception as e:
        print(f"Error loading complete_sample2.json: {e}")
        return
    
    print("1. Checking required notes...")
    missing_notes = check_required_notes(record)
    print(f"Missing notes: {missing_notes}")
    
    print("\n2. Checking existing note types...")
    notes = record.get("notes", [])
    existing_types = [n.get('type') for n in notes]
    print(f"Existing note types: {existing_types}")
    
    print("\n3. Checking for bioghist...")
    if 'bioghist' not in existing_types:
        print("bioghist not found in existing types")
    else:
        print("bioghist found in existing types")
    
    print("\n4. Simulating note review loop...")
    if notes:
        print(f"Found {len(notes)} existing note(s):")
        
        for i, note in enumerate(notes, 1):
            print(f"\n--- Note {i} ---")
            note_type = note.get('type')
            print(f"Note type: {note_type}")
            print(f"Note display: {format_note_display(note)}")
            
            # Check if this is the bioghist note
            if note_type == 'bioghist':
                print("*** THIS IS THE BIOGHIST NOTE ***")
            
            # Test suggest_fill_empty_note
            print("Testing suggest_fill_empty_note...")
            try:
                result = suggest_fill_empty_note(note)
                print(f"suggest_fill_empty_note result: {result}")
            except Exception as e:
                print(f"Error in suggest_fill_empty_note: {e}")
    else:
        print("No notes found!")


if __name__ == "__main__":
    try:
        debug_note_processing()
    except KeyboardInterrupt:
        print("\n\nDebug cancelled by user.")
    except Exception as e:
        print(f"\nDebug failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
