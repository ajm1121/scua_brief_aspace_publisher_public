"""
Extent Processor Module

This module handles the review and updating of extent records in ArchivesSpace resources.
Extents describe the physical size and quantity of archival materials.
"""

from utils.formatters import format_extent_display


def create_new_extent():
    """Create a new extent object"""
    print("\nCreating new extent...")
    
    number = input("Enter extent number: ").strip()
    if not number:
        print("Extent number is required.")
        return None
    
    extent_type = input("Enter extent type (e.g., 'linear feet', 'boxes'): ").strip()
    if not extent_type:
        extent_type = "linear feet"  # Default
    
    container_summary = input("Enter container summary (optional): ").strip()
    portion = input("Enter portion (optional): ").strip()
    
    # Create new extent object
    new_extent = {
        "lock_version": 0,
        "number": number,
        "extent_type": extent_type,
        "jsonmodel_type": "extent"
    }
    
    if container_summary:
        new_extent["container_summary"] = container_summary
    if portion:
        new_extent["portion"] = portion
    
    return new_extent


def check_and_update_extent(record):
    """Interactive extent checking and updating"""
    extents = record.get("extents", [])
    
    print("\n" + "-"*50)
    print("EXTENT REVIEW")
    print("-"*50)
    
    if not extents:
        print("No extents found in this record.")
        add_extent = input("Would you like to add an extent? (y/n): ").lower().strip()
        if add_extent in ['y', 'yes']:
            new_extent = create_new_extent()
            if new_extent:
                record["extents"] = [new_extent]
                print("✓ Extent added to record")
        return record
    
    print(f"Found {len(extents)} extent(s) in this record:")
    
    for i, extent_obj in enumerate(extents, 1):
        print(f"\n--- Extent {i} ---")
        print(format_extent_display(extent_obj))
        
        while True:
            response = input(f"\nIs extent {i} correct? (y/n/e for edit): ").lower().strip()
            
            if response in ['y', 'yes']:
                print(f"✓ Extent {i} confirmed as correct")
                break
            elif response in ['n', 'no']:
                # Confirm deletion
                confirm_delete = input(f"Are you sure you want to delete extent {i}? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    del extents[i-1]
                    print(f"✓ Removed extent {i}")
                    break
                else:
                    print("Deletion cancelled.")
                    break
            elif response in ['e', 'edit']:
                # Edit this extent
                print("\nEditing extent...")
                
                current_number = extent_obj.get('number', '')
                current_type = extent_obj.get('extent_type', '')
                current_summary = extent_obj.get('container_summary', '')
                current_portion = extent_obj.get('portion', '')
                
                print(f"Current number: {current_number}")
                new_number = input("New number (or press Enter to keep current): ").strip()
                if new_number:
                    extent_obj["number"] = new_number
                
                print(f"Current type: {current_type}")
                new_type = input("New type (or press Enter to keep current): ").strip()
                if new_type:
                    extent_obj["extent_type"] = new_type
                
                print(f"Current container summary: {current_summary}")
                new_summary = input("New container summary (or press Enter to keep current): ").strip()
                if new_summary:
                    extent_obj["container_summary"] = new_summary
                
                print(f"Current portion: {current_portion}")
                new_portion = input("New portion (or press Enter to keep current): ").strip()
                if new_portion:
                    extent_obj["portion"] = new_portion
                
                print("✓ Extent updated")
                break
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record




























