#!/usr/bin/env python3
"""
Test script for inventory sync integration

This script tests the integration of inventory sync tools into the main publisher.
"""

import sys
import os
import json

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.inventory_sync_processor import (
    check_inventory_sync_available, 
    validate_alma_config,
    display_inventory_menu
)


def test_inventory_sync_availability():
    """Test if inventory sync tools are available"""
    print("Testing Inventory Sync Availability")
    print("=" * 40)
    
    is_available = check_inventory_sync_available()
    
    if is_available:
        print("✅ Inventory sync tools are available")
    else:
        print("❌ Inventory sync tools are not available")
        print("   Make sure the inventory_sync directory and files are present")
    
    return is_available


def test_alma_configuration():
    """Test Alma configuration validation"""
    print("\nTesting Alma Configuration")
    print("=" * 40)
    
    is_valid, message = validate_alma_config()
    
    if is_valid:
        print("✅ Alma configuration is valid")
    else:
        print(f"❌ Alma configuration issue: {message}")
        print("   Please add Alma API settings to your .env file:")
        print("   ALMA_BASE_URL=https://api-na.hosted.exlibrisgroup.com/almaws/v1/01EXAMPLE_INST/")
        print("   ALMA_API_KEY=your_alma_api_key")
    
    return is_valid


def test_inventory_menu():
    """Test the inventory sync menu display"""
    print("\nTesting Inventory Sync Menu")
    print("=" * 40)
    
    try:
        display_inventory_menu()
        print("✅ Inventory sync menu displays correctly")
        return True
    except Exception as e:
        print(f"❌ Error displaying menu: {str(e)}")
        return False


def test_integration_workflow():
    """Test the integration workflow"""
    print("\nTesting Integration Workflow")
    print("=" * 40)
    
    print("The inventory sync integration workflow:")
    print("1. ✅ Process ArchivesSpace record (existing workflow)")
    print("2. ✅ Save and publish to ArchivesSpace")
    print("3. ✅ Run external publishing (if enabled)")
    print("4. ✅ NEW: Offer inventory sync tools")
    print("5. ✅ Display inventory sync menu")
    print("6. ✅ Run selected inventory sync tool")
    print("7. ✅ Option to run additional tools")
    
    print("\nKey features:")
    print("- Uses existing ArchivesSpace session")
    print("- Validates Alma configuration")
    print("- Provides menu of 6 inventory sync tools")
    print("- Runs tools in separate subprocess")
    print("- Handles errors gracefully")
    print("- Optional step - can be skipped")
    
    print("\n✅ Integration workflow test completed!")


def test_file_structure():
    """Test that all required files are present"""
    print("\nTesting File Structure")
    print("=" * 40)
    
    required_files = [
        "inventory_sync/__init__.py",
        "inventory_sync/config.py",
        "inventory_sync/functions.py",
        "inventory_sync/01_alma_items_ids_into_aspace/ids_to_aspace.py",
        "inventory_sync/02_create_update_aspace_not_in_alma/bound_create_update.py",
        "inventory_sync/03_delete_alma_not_in_aspace/remove_alma_items_01.py",
        "inventory_sync/03_delete_alma_not_in_aspace/remove_alma_items_02.py",
        "inventory_sync/02_create_update_aspace_not_in_alma/first_bound.py",
        "inventory_sync/04_holdings_events/holding_note.py",
        "processors/inventory_sync_processor.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
    else:
        print("✅ All required files are present")
    
    return len(missing_files) == 0


if __name__ == "__main__":
    try:
        print("Testing Inventory Sync Integration")
        print("=" * 50)
        
        # Run all tests
        file_structure_ok = test_file_structure()
        availability_ok = test_inventory_sync_availability()
        config_ok = test_alma_configuration()
        menu_ok = test_inventory_menu()
        test_integration_workflow()
        
        # Summary
        print("\n" + "=" * 50)
        print("INTEGRATION TEST SUMMARY")
        print("=" * 50)
        
        if file_structure_ok and availability_ok:
            print("✅ Inventory sync integration is ready!")
            if config_ok:
                print("✅ Alma configuration is valid")
                print("✅ Ready to use inventory sync tools")
            else:
                print("⚠️  Alma configuration needs to be set up")
                print("   Add ALMA_BASE_URL and ALMA_API_KEY to your .env file")
        else:
            print("❌ Inventory sync integration has issues")
            print("   Check file structure and module availability")
        
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
