#!/usr/bin/env python3
"""
Test script for note processing function

This script tests the actual note processing function to see if bioghist is displayed.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main_new import check_and_update_notes


def test_note_processing():
    """Test the note processing function"""
    print("Testing note processing function")
    print("=" * 40)
    
    # Load the sample record
    try:
        with open('complete_sample2.json', 'r') as f:
            record = json.load(f)
    except Exception as e:
        print(f"Error loading complete_sample2.json: {e}")
        return
    
    print("Original notes count:", len(record.get("notes", [])))
    print("Original note types:", [n.get('type') for n in record.get("notes", [])])
    
    print("\n" + "="*50)
    print("SIMULATING NOTE PROCESSING (will auto-respond 'y' to all prompts)")
    print("="*50)
    
    # Mock input to automatically respond 'y' to all prompts
    import builtins
    original_input = builtins.input
    
    def mock_input(prompt):
        print(f"PROMPT: {prompt}")
        response = "y"  # Auto-respond with 'y'
        print(f"AUTO-RESPONSE: {response}")
        return response
    
    builtins.input = mock_input
    
    try:
        # Call the actual note processing function
        updated_record = check_and_update_notes(record)
        
        print("\n" + "="*50)
        print("NOTE PROCESSING COMPLETE")
        print("="*50)
        
        print("Updated notes count:", len(updated_record.get("notes", [])))
        print("Updated note types:", [n.get('type') for n in updated_record.get("notes", [])])
        
        # Check if bioghist is still present
        bioghist_present = any(n.get('type') == 'bioghist' for n in updated_record.get("notes", []))
        print(f"Bioghist note still present: {bioghist_present}")
        
    finally:
        # Restore original input function
        builtins.input = original_input


if __name__ == "__main__":
    try:
        test_note_processing()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
