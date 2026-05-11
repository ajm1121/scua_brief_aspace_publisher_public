#!/usr/bin/env python3
"""
Test script for instance editing functionality

This script tests the enhanced instance editing capabilities.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.instance_processor import format_instance_display, format_top_container_display


def test_instance_display():
    """Test the instance display formatting"""
    print("Testing Instance Display Formatting")
    print("=" * 40)
    
    # Create a sample top container record
    top_container = {
        "type": "Unarranged Box",
        "indicator": "multiple collection box [CB St82] 1",
        "barcode": "35025041811767"
    }
    
    # Create a sample instance record
    instance = {
        "instance_type": "mixed_materials",
        "is_representative": False,
        "sub_container": {
            "type_2": "Folder",
            "indicator_2": "1",
            "type_3": "Item",
            "indicator_3": "1",
            "top_container": {
                "ref": "/repositories/2/top_containers/123"
            }
        }
    }
    
    print("Top Container Display:")
    print(format_top_container_display(top_container))
    
    print("\nInstance Display:")
    print(format_instance_display(instance, top_container))
    
    print("\n✅ Instance display formatting test completed!")


def test_edit_options():
    """Test the edit options available"""
    print("\nTesting Edit Options")
    print("=" * 40)
    
    print("Available edit options for instances:")
    print("1. Instance Type (e.g., mixed_materials, text, etc.)")
    print("2. Is Representative (True/False)")
    print("3. Top Container Type (e.g., Unarranged Box, etc.)")
    print("4. Top Container Indicator (e.g., multiple collection box [CB St82] 1)")
    print("5. Top Container Barcode (e.g., 35025041811767)")
    print("6. Sub Container Type 2 (e.g., Folder)")
    print("7. Sub Container Indicator 2 (e.g., 1)")
    print("8. Sub Container Type 3 (e.g., Item)")
    print("9. Sub Container Indicator 3 (e.g., 1)")
    
    print("\n✅ Edit options test completed!")


if __name__ == "__main__":
    try:
        test_instance_display()
        test_edit_options()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
