"""
Instance Processor Module

This module handles the review and updating of instance records in ArchivesSpace resources.
Instances represent physical containers and their relationships to resources.
"""

from core.aspace_client import objRec

# Valid instance types
VALID_INSTANCE_TYPES = [
    "mixed_materials",
    "graphic_materials", 
    "moving_images",
    "audio",
    "accession",
    "digital_object",
    "books"
]


def select_instance_type():
    """Allow user to select from valid instance types"""
    print("\nValid Instance Types:")
    for i, instance_type in enumerate(VALID_INSTANCE_TYPES, 1):
        print(f"{i}. {instance_type}")
    
    while True:
        try:
            choice = int(input("Select instance type (1-7): "))
            if 1 <= choice <= len(VALID_INSTANCE_TYPES):
                return VALID_INSTANCE_TYPES[choice - 1]
            else:
                print("Invalid choice. Please select 1-7.")
        except ValueError:
            print("Please enter a valid number.")


def format_top_container_display(top_container_record):
    """Format a top container record for display"""
    if not top_container_record:
        return "No top container information"
    
    container_type = top_container_record.get("type", "")
    indicator = top_container_record.get("indicator", "")
    barcode = top_container_record.get("barcode", "")
    
    parts = []
    parts.append(f"Type: {container_type}")
    parts.append(f"Indicator: {indicator}")
    if barcode:
        parts.append(f"Barcode: {barcode}")
    
    return " | ".join(parts)


def format_instance_display(instance_obj, top_container_record):
    """Format an instance object for display"""
    if not instance_obj:
        return "No instance information"
    
    instance_type = instance_obj.get("instance_type", "")
    is_representative = instance_obj.get("is_representative", False)
    
    parts = []
    parts.append(f"Instance Type: {instance_type}")
    parts.append(f"Is Representative: {is_representative}")
    
    # Add top container information
    if top_container_record:
        parts.append(f"Top Container: {format_top_container_display(top_container_record)}")
    
    # Add sub_container information if present
    sub_container = instance_obj.get("sub_container", {})
    if sub_container:
        type_2 = sub_container.get("type_2", "")
        indicator_2 = sub_container.get("indicator_2", "")
        type_3 = sub_container.get("type_3", "")
        indicator_3 = sub_container.get("indicator_3", "")
        
        if type_2 and indicator_2:
            parts.append(f"Type 2: {type_2} {indicator_2}")
        if type_3 and indicator_3:
            parts.append(f"Type 3: {type_3} {indicator_3}")
    
    return " | ".join(parts)


def check_and_update_instances(record, login):
    """Interactive instances checking and updating"""
    instances = record.get("instances", [])
    
    print("\n" + "-"*50)
    print("INSTANCES REVIEW")
    print("-"*50)
    
    if not instances:
        print("No instances found in this record.")
        return record
    
    print(f"Found {len(instances)} instance(s) in this record:")
    
    for i, instance_obj in enumerate(instances, 1):
        print(f"\n--- Instance {i} ---")
        
        # Get top container information
        top_container_record = None
        sub_container = instance_obj.get("sub_container", {})
        if sub_container:
            top_container_ref = sub_container.get("top_container", {}).get("ref")
            if top_container_ref:
                try:
                    top_container_record = objRec(top_container_ref, login)
                except Exception as e:
                    print(f"Error retrieving top container record: {str(e)}")
        
        print(format_instance_display(instance_obj, top_container_record))
        
        while True:
            response = input(f"\nIs instance {i} correct? (y/n/e for edit): ").lower().strip()
            
            if response in ['y', 'yes']:
                print(f"✓ Instance {i} confirmed as correct")
                break
            elif response in ['n', 'no']:
                confirm_delete = input(f"Are you sure you want to remove instance {i}? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    del instances[i-1]
                    print(f"✓ Removed instance {i}")
                    break
                else:
                    print("Deletion cancelled.")
                    break
            elif response in ['e', 'edit']:
                # Edit this instance
                print("\nEditing instance...")
                
                # Edit instance type
                current_instance_type = instance_obj.get('instance_type', '')
                print(f"Current instance type: {current_instance_type}")
                
                # Check if current type is valid
                if current_instance_type in VALID_INSTANCE_TYPES:
                    print("Current instance type is valid.")
                    change_type = input("Do you want to change the instance type? (y/n): ").lower().strip()
                    if change_type in ['y', 'yes']:
                        new_instance_type = select_instance_type()
                        instance_obj["instance_type"] = new_instance_type
                        print(f"✓ Updated instance type to: {new_instance_type}")
                else:
                    print("⚠️  Current instance type is not in the valid list.")
                    print("Please select a valid instance type:")
                    new_instance_type = select_instance_type()
                    instance_obj["instance_type"] = new_instance_type
                    print(f"✓ Updated instance type to: {new_instance_type}")
                
                # Edit is_representative
                current_representative = instance_obj.get('is_representative', False)
                print(f"Current is representative: {current_representative}")
                new_representative = input("Is representative (y/n, or press Enter to keep current): ").lower().strip()
                if new_representative in ['y', 'yes']:
                    instance_obj["is_representative"] = True
                elif new_representative in ['n', 'no']:
                    instance_obj["is_representative"] = False
                
                # Edit top container information
                if top_container_record:
                    print("\nEditing top container information...")
                    
                    # Container type
                    current_type = top_container_record.get('type', '')
                    print(f"Current container type: {current_type}")
                    new_type = input("New container type (or press Enter to keep current): ").strip()
                    if new_type:
                        top_container_record["type"] = new_type
                    
                    # Container indicator
                    current_indicator = top_container_record.get('indicator', '')
                    print(f"Current container indicator: {current_indicator}")
                    new_indicator = input("New container indicator (or press Enter to keep current): ").strip()
                    if new_indicator:
                        top_container_record["indicator"] = new_indicator
                    
                    # Barcode
                    current_barcode = top_container_record.get('barcode', '')
                    print(f"Current barcode: {current_barcode}")
                    new_barcode = input("New barcode (or press Enter to keep current): ").strip()
                    if new_barcode:
                        top_container_record["barcode"] = new_barcode
                    
                    # Save the updated top container
                    try:
                        from core.aspace_client import objPost
                        top_container_ref = sub_container.get("top_container", {}).get("ref")
                        if top_container_ref:
                            result = objPost(top_container_ref, top_container_record, login)
                            if result:
                                print("✓ Top container updated in ArchivesSpace")
                            else:
                                print("⚠️  Warning: Could not save top container changes to ArchivesSpace")
                    except Exception as e:
                        print(f"⚠️  Warning: Error saving top container: {str(e)}")
                
                # Edit sub_container information
                if sub_container:
                    print("\nEditing sub_container information...")
                    
                    # Type 2 and Indicator 2
                    current_type_2 = sub_container.get('type_2', '')
                    current_indicator_2 = sub_container.get('indicator_2', '')
                    print(f"Current Type 2: {current_type_2}, Indicator 2: {current_indicator_2}")
                    
                    new_type_2 = input("New Type 2 (or press Enter to keep current): ").strip()
                    if new_type_2:
                        sub_container["type_2"] = new_type_2
                    
                    new_indicator_2 = input("New Indicator 2 (or press Enter to keep current): ").strip()
                    if new_indicator_2:
                        sub_container["indicator_2"] = new_indicator_2
                    
                    # Type 3 and Indicator 3
                    current_type_3 = sub_container.get('type_3', '')
                    current_indicator_3 = sub_container.get('indicator_3', '')
                    print(f"Current Type 3: {current_type_3}, Indicator 3: {current_indicator_3}")
                    
                    new_type_3 = input("New Type 3 (or press Enter to keep current): ").strip()
                    if new_type_3:
                        sub_container["type_3"] = new_type_3
                    
                    new_indicator_3 = input("New Indicator 3 (or press Enter to keep current): ").strip()
                    if new_indicator_3:
                        sub_container["indicator_3"] = new_indicator_3
                
                print("✓ Instance updated")
                break
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record








