#!/usr/bin/env python3
"""
Test script for event creation functionality

This script tests the ArchivesSpace event creation functionality
without running the full external publishing workflow.
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.aspace_client import aspace_login
from core.event_creator import EventCreator


def test_event_creation():
    """Test the event creation functionality"""
    print("Testing ArchivesSpace Event Creation")
    print("=" * 40)
    
    # Login to ArchivesSpace
    print("Logging into ArchivesSpace...")
    login_result = aspace_login()
    if login_result[0] == 0:
        print(f"❌ Login failed: {login_result[1]}")
        return False
    
    print("✅ Login successful")
    
    # Get a resource ID to test with
    resource_id = input("\nEnter a resource ID to test event creation with: ").strip()
    if not resource_id:
        print("❌ No resource ID provided")
        return False
    
    # Create event creator
    event_creator = EventCreator()
    
    print(f"\nTesting event creation for resource {resource_id}...")
    
    # Test Archives West event creation
    print("\n1. Testing Archives West event creation...")
    try:
        result = event_creator.create_archives_west_event(resource_id)
        if result:
            print("✅ Archives West event created successfully")
        else:
            print("❌ Archives West event creation failed")
    except Exception as e:
        print(f"❌ Error creating Archives West event: {str(e)}")
    
    # Test MARC event creation
    print("\n2. Testing MARC event creation...")
    try:
        result = event_creator.create_marc_event(resource_id)
        if result:
            print("✅ MARC event created successfully")
        else:
            print("❌ MARC event creation failed")
    except Exception as e:
        print(f"❌ Error creating MARC event: {str(e)}")
    
    print("\nEvent creation test completed!")
    return True


if __name__ == "__main__":
    try:
        test_event_creation()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")





