#!/usr/bin/env python3
"""
Test script for note summary functionality

This script tests the new comprehensive note summary display.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main_new import display_note_summary


def test_note_summary():
    """Test the note summary display with sample data"""
    print("Testing Note Summary Display")
    print("=" * 40)
    
    # Create a sample record with various note types
    sample_record = {
        "notes": [
            {
                "jsonmodel_type": "note_singlepart",
                "type": "abstract",
                "content": ["This is a sample abstract note that describes the collection in detail. It provides an overview of the materials and their significance."],
                "publish": True
            },
            {
                "jsonmodel_type": "note_multipart",
                "type": "accessrestrict",
                "publish": True,
                "subnotes": [
                    {
                        "jsonmodel_type": "note_text",
                        "content": "Access to this collection is restricted due to privacy concerns."
                    },
                    {
                        "jsonmodel_type": "note_text", 
                        "content": "Contact the archivist for more information about access procedures."
                    }
                ]
            },
            {
                "jsonmodel_type": "note_singlepart",
                "type": "prefercite",
                "content": ["Preferred Citation: [Collection Name], [Repository Name], [Repository Location]"],
                "publish": False
            },
            {
                "jsonmodel_type": "note_multipart",
                "type": "bioghist",
                "publish": True,
                "subnotes": [
                    {
                        "jsonmodel_type": "note_text",
                        "content": "John Doe was born in 1920 and became a prominent figure in the community."
                    },
                    {
                        "jsonmodel_type": "note_text",
                        "content": "He served as mayor from 1950-1960 and was known for his progressive policies."
                    }
                ]
            }
        ]
    }
    
    # Test the summary display
    display_note_summary(sample_record)
    
    print("\n✅ Note summary test completed!")


def test_empty_notes():
    """Test summary with no notes"""
    print("\nTesting Empty Notes Summary")
    print("=" * 40)
    
    empty_record = {"notes": []}
    display_note_summary(empty_record)
    
    print("\n✅ Empty notes test completed!")


def test_malformed_notes():
    """Test summary with malformed notes"""
    print("\nTesting Malformed Notes Summary")
    print("=" * 40)
    
    malformed_record = {
        "notes": [
            {
                "type": "abstract",
                "content": "This note is missing jsonmodel_type"
            },
            {
                "jsonmodel_type": "note_singlepart",
                "type": "unknown_type",
                "content": ["This note has an unknown type"]
            },
            {
                "jsonmodel_type": "note_singlepart",
                "type": "scopecontent",
                "content": []  # Empty content
            }
        ]
    }
    
    display_note_summary(malformed_record)
    
    print("\n✅ Malformed notes test completed!")


if __name__ == "__main__":
    try:
        test_note_summary()
        test_empty_notes()
        test_malformed_notes()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
