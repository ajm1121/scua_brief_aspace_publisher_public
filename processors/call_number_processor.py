"""
Call Number Processor Module

This module handles the review and updating of call number fields in ArchivesSpace resources.
Call numbers are used to identify and locate archival collections.
"""


def check_and_update_call_number(record):
    """Interactive call number checking and updating"""
    print("\n" + "-"*50)
    print("CALL NUMBER REVIEW")
    print("-"*50)
    
    # Check all id_* fields
    id_fields = [key for key in record.keys() if key.startswith('id_')]
    
    if not id_fields:
        print("No call number fields found.")
        return record
    
    for field in id_fields:
        current_value = record.get(field, "")
        print(f"\n{field}: {current_value}")
        
        while True:
            response = input(f"Is {field} correct? (y/n/e for edit): ").lower().strip()
            
            if response in ['y', 'yes']:
                print(f"✓ {field} confirmed as correct")
                break
            elif response in ['n', 'no']:
                # Confirm deletion
                confirm_delete = input(f"Are you sure you want to delete {field}? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    record[field] = ""
                    print(f"✓ Cleared {field}")
                    break
                else:
                    print("Deletion cancelled.")
                    break
            elif response in ['e', 'edit']:
                new_value = input(f"Enter new value for {field}: ").strip()
                record[field] = new_value
                print(f"✓ Updated {field} to: {new_value}")
                break
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record




























