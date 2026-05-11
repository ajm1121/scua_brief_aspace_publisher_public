"""
Inventory Sync Processor Module

This module handles inventory synchronization between ArchivesSpace and Alma.
It provides tools for linking, updating, and managing inventory records.
"""

import sys
import os
import subprocess
import time
from pathlib import Path

# Add the inventory_sync directory to the path
current_dir = Path(__file__).parent.parent
inventory_sync_dir = current_dir / "inventory_sync"
sys.path.insert(0, str(inventory_sync_dir))

try:
    import functions as inventory_functions
    import config as inventory_config
except ImportError as e:
    print(f"Warning: Could not import inventory sync modules: {e}")
    inventory_functions = None
    inventory_config = None


def check_inventory_sync_available():
    """Check if inventory sync tools are available"""
    return inventory_functions is not None and inventory_config is not None


def validate_alma_config():
    """Validate that Alma configuration is available"""
    if not check_inventory_sync_available():
        return False, "Inventory sync modules not available"
    
    try:
        # Check if Alma configuration is present
        missing = inventory_config.config.validate_alma_only()
        if missing:
            return False, f"Missing Alma configuration: {', '.join(missing)}"
        return True, "Alma configuration is valid"
    except Exception as e:
        return False, f"Error validating Alma configuration: {str(e)}"


def run_inventory_tool(tool_number, resource_id=None):
    """Run a specific inventory sync tool"""
    if not check_inventory_sync_available():
        print("[ERROR] Inventory sync tools are not available")
        return False
    
    # Validate Alma configuration
    is_valid, message = validate_alma_config()
    if not is_valid:
        print(f"[ERROR] {message}")
        return False
    
    try:
        # Map tool numbers to script paths
        tool_scripts = {
            1: "01_alma_items_ids_into_aspace/ids_to_aspace.py",
            2: "02_create_update_aspace_not_in_alma/bound_create_update.py", 
            3: "03_delete_alma_not_in_aspace/remove_alma_items_02.py",
            4: "03_delete_alma_not_in_aspace/remove_alma_items_01.py",
            5: "02_create_update_aspace_not_in_alma/first_bound.py",
            6: "04_holdings_events/holding_note.py"
        }
        
        if tool_number not in tool_scripts:
            print(f"[ERROR] Invalid tool number: {tool_number}")
            return False
        
        script_path = inventory_sync_dir / tool_scripts[tool_number]
        
        if not script_path.exists():
            print(f"[ERROR] Tool script not found: {script_path}")
            return False
        
        print(f"[TOOL] Running inventory sync tool {tool_number}...")
        
        # Change to the inventory_sync directory and run the script
        original_cwd = os.getcwd()
        try:
            os.chdir(inventory_sync_dir)
            # Pass resource_id as command line argument if provided
            # Tool 5 (boundwith) requires manual top container ID entry
            cmd = [sys.executable, tool_scripts[tool_number]]
            if resource_id and tool_number != 5:
                cmd.append(str(resource_id))
            # Provide automatic confirmation input for tools that require it
            input_text = "y\n"  # Auto-confirm for most tools
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300, input=input_text)
            
            if result.returncode == 0:
                print("[OK] Tool completed successfully")
                if result.stdout:
                    print("Output:", result.stdout)
                return True
            else:
                print("[ERROR] Tool failed")
                if result.stderr:
                    print("Error:", result.stderr)
                if result.stdout:
                    print("Output:", result.stdout)
                return False
                
        finally:
            os.chdir(original_cwd)
            
    except subprocess.TimeoutExpired:
        print("[ERROR] Tool timed out after 5 minutes")
        return False
    except Exception as e:
        print(f"[ERROR] Error running tool: {str(e)}")
        return False


def run_inventory_sequence(resource_id=None):
    """Run tools 1, 2, and 6 in sequence with delay between 1 and 2"""
    print("\n" + "="*60)
    print("RUNNING INVENTORY SYNC SEQUENCE")
    print("="*60)
    print("This will run the following tools in sequence:")
    print("  1. Add Alma IDs to ArchivesSpace top containers")
    print("  2. Update Alma item descriptions based on ArchivesSpace")
    print("  6. Update holding notes based on ArchivesSpace publish status")
    print("="*60)
    
    tools_to_run = [1, 2, 6]
    tool_names = {
        1: "Add Alma IDs to ArchivesSpace top containers",
        2: "Update Alma item descriptions based on ArchivesSpace",
        6: "Update holding notes based on ArchivesSpace publish status"
    }
    
    for i, tool_number in enumerate(tools_to_run, 1):
        print(f"\n[{i}/{len(tools_to_run)}] Running tool {tool_number}: {tool_names[tool_number]}")
        success = run_inventory_tool(tool_number, resource_id)
        
        if not success:
            print(f"\n✗ [ERROR] Tool {tool_number} failed!")
            print(f"   Sequence stopped. Please check the error above.")
            return False
        
        # Add delay between tool 1 and 2 (to allow ArchivesSpace to catch up)
        if tool_number == 1:
            print("\n[INFO] Waiting 5 seconds for ArchivesSpace to catch up...")
            time.sleep(5)
    
    print("\n" + "="*60)
    print("✓ SEQUENCE COMPLETED SUCCESSFULLY")
    print("="*60)
    return True


def display_inventory_menu():
    """Display the inventory sync tools menu"""
    print("\n" + "="*60)
    print("INVENTORY SYNC TOOLS")
    print("="*60)
    print("Choose an inventory sync tool to run:")
    print("1. Add Alma IDs to ArchivesSpace top containers")
    print("2. Update Alma item descriptions based on ArchivesSpace")
    print("3. Delete Alma items without linked ArchivesSpace containers")
    print("4. Flag Alma items for deletion (report only)")
    print("5. Create boundwith item and suppressed bib record")
    print("6. Update holding notes based on ArchivesSpace publish status")
    print("7. Skip inventory sync")
    print("8. Run sequence: Tools 1, 2, and 6 (with delay)")
    print("="*60)


def check_and_update_inventory_sync(resource_id, login):
    """Interactive inventory sync checking and updating"""
    print("\n" + "-"*50)
    print("INVENTORY SYNC")
    print("-"*50)
    
    # Check if inventory sync is available
    if not check_inventory_sync_available():
        print("[WARNING] Inventory sync tools are not available")
        print("   Make sure the inventory_sync directory and files are present")
        return False
    
    # Validate Alma configuration
    is_valid, message = validate_alma_config()
    if not is_valid:
        print(f"[WARNING] {message}")
        print("   Please configure Alma API settings in the .env file")
        return False
    
    # Check if user_defined_string_2 is populated (indicates MARC export to Alma)
    try:
        from core.aspace_client import objRec
        
        # First check with the provided resource_id
        record = objRec(f"/repositories/2/resources/{resource_id}", login)
        user_defined_string_2 = record.get("user_defined", {}).get("string_2", "")
        
        if not user_defined_string_2:
            print("\n[WARNING] user_defined_string_2 is not populated")
            print("   This indicates that the MARC record has never been exported to Alma.")
            print("   You need to set up holdings and export from OCLC Connexion:")
            print("   1. Open OCLC Connexion")
            print("   2. Search for the MARC record by OCLC number or title")
            print("   3. Add holdings to the record (if not already present)")
            print("   4. Export the record to Alma through Connexion")
            print("   5. Wait for the record to appear in Alma (may take a few minutes)")
            print("\n   Once the MARC record is exported to Alma, you need to:")
            print("   6. Set up local holdings in Alma")
            print("   7. Add inventory items in Alma")
            print("   8. Create corresponding top container in ArchivesSpace")
            print("   9. Then return to run inventory sync.")
            
            # Prompt for resource ID again after user completes the steps
            while True:
                print("\n" + "-"*50)
                new_resource_id = input("After completing the steps above, enter the resource ID again to verify user_defined_string_2 is populated: ").strip()
                
                if not new_resource_id:
                    print("Resource ID cannot be empty. Please try again.")
                    continue
                
                try:
                    # Retrieve the record again with the new resource ID
                    record = objRec(f"/repositories/2/resources/{new_resource_id}", login)
                    user_defined_string_2 = record.get("user_defined", {}).get("string_2", "")
                    
                    if not user_defined_string_2:
                        print("\n[WARNING] user_defined_string_2 is still not populated")
                        retry = input("Would you like to try again with a different resource ID? (y/n): ").lower().strip()
                        if retry not in ['y', 'yes']:
                            print("Exiting inventory sync. Please complete the setup steps and try again later.")
                            return False
                    else:
                        # Success! user_defined_string_2 is now populated
                        print(f"\n[OK] user_defined_string_2 is populated: {user_defined_string_2}")
                        print("   MARC record has been exported to Alma - inventory sync can proceed")
                        # Update resource_id to the new one for subsequent operations
                        resource_id = new_resource_id
                        break
                        
                except Exception as e:
                    print(f"[ERROR] Could not retrieve resource record: {str(e)}")
                    retry = input("Would you like to try again with a different resource ID? (y/n): ").lower().strip()
                    if retry not in ['y', 'yes']:
                        print("Exiting inventory sync.")
                        return False
        else:
            print(f"[OK] user_defined_string_2 is populated: {user_defined_string_2}")
            print("   MARC record has been exported to Alma - inventory sync can proceed")
    
    except Exception as e:
        print(f"[WARNING] Could not check user_defined_string_2: {str(e)}")
        print("   Proceeding with inventory sync (manual verification recommended)")
    
    print("[OK] Inventory sync tools are available and configured")
    
    # Ask if user wants to run inventory sync
    while True:
        run_sync = input("\nWould you like to run inventory sync tools? (y/n): ").lower().strip()
        if run_sync in ['y', 'yes']:
            break
        elif run_sync in ['n', 'no']:
            print("✓ Skipping inventory sync")
            return False
        else:
            print("Please enter 'y' for yes or 'n' for no.")
    
    # Display menu and get user choice
    while True:
        display_inventory_menu()
        choice = input("Enter your choice (1-8): ").strip()
        
        if choice == '7':
            print("✓ Skipping inventory sync")
            return False
        elif choice == '8':
            # Run the sequence: tools 1, 2, and 6
            success = run_inventory_sequence(resource_id)
            
            if success:
                # Ask if user wants to run another tool
                while True:
                    another = input("\nWould you like to run another inventory sync tool? (y/n): ").lower().strip()
                    if another in ['y', 'yes']:
                        break  # Continue to menu
                    elif another in ['n', 'no']:
                        return True  # Done with inventory sync
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
            else:
                # Sequence failed - alert user and ask if they want to try another tool
                print("\n⚠️  [ALERT] The sequence failed. One or more tools encountered an error.")
                while True:
                    retry = input("\nWould you like to try another inventory sync tool? (y/n): ").lower().strip()
                    if retry in ['y', 'yes']:
                        break  # Continue to menu
                    elif retry in ['n', 'no']:
                        return False  # Exit after failure
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
        elif choice in ['1', '2', '3', '4', '5', '6']:
            tool_number = int(choice)
            success = run_inventory_tool(tool_number, resource_id)
            
            if success:
                # Ask if user wants to run another tool
                while True:
                    another = input("\nWould you like to run another inventory sync tool? (y/n): ").lower().strip()
                    if another in ['y', 'yes']:
                        break  # Continue to menu
                    elif another in ['n', 'no']:
                        return True  # Done with inventory sync
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
            else:
                # Ask if user wants to try another tool after failure
                while True:
                    retry = input("\nWould you like to try another inventory sync tool? (y/n): ").lower().strip()
                    if retry in ['y', 'yes']:
                        break  # Continue to menu
                    elif retry in ['n', 'no']:
                        return False  # Exit after failure
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
        else:
            print("Invalid choice. Please enter a number between 1 and 8.")
    
    return True
