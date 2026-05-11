"""
Status Processor Module

This module handles the review and updating of finding aid status in ArchivesSpace resources.
Finding aid status indicates the completeness and current state of archival descriptions.
"""


def check_and_update_finding_aid_status(record):
    """Interactive finding aid status checking and updating"""
    print("\n" + "-"*50)
    print("FINDING AID STATUS REVIEW")
    print("-"*50)
    
    current_status = record.get("finding_aid_status", "")
    print(f"Current finding aid status: {current_status}")
    
    print("\nAvailable status options:")
    print("1. Preliminary description")
    print("2. Complete description")
    print("3. New materials received")
    
    while True:
        choice = input("\nSelect status (1-3) or press Enter to keep current: ").strip()
        if not choice:
            print("✓ Keeping current finding aid status")
            break
        elif choice == "1":
            record["finding_aid_status"] = "Preliminary description"
            print("✓ Set finding aid status to: Preliminary description")
            break
        elif choice == "2":
            record["finding_aid_status"] = "Complete description"
            print("✓ Set finding aid status to: Complete description")
            break
        elif choice == "3":
            record["finding_aid_status"] = "New materials received"
            print("✓ Set finding aid status to: New materials received")
            break
        else:
            print("Please enter 1, 2, 3, or press Enter to keep current.")
    
    return record




























