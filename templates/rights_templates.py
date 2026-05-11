"""
Rights statement templates for ArchivesSpace Resource Publisher

This module contains templates and functions for creating rights statements.
"""

# Digitization Permission options
DIGITIZATION_OPTIONS = [
    "Approved by SCUA for digitization.",
    "Not approved by SCUA for digitization."
]

# Oregon Digital Permission options
OREGON_DIGITAL_OPTIONS = [
    "Unpublished material approved by SCUA for publication to Oregon Digital. Published material requires copyright review.",
    "Check with the Curator of Manuscripts before publishing to Oregon Digital.",
    "Check with the University Archivist before publishing to Oregon Digital.",
    "Check with the Pictorial Curator before publishing to Oregon Digital.",
    "Do not publish to Oregon Digital."
]


def select_digitization_permission():
    """Allow user to select digitization permission option"""
    print("\nDigitization Permission Options:")
    for i, option in enumerate(DIGITIZATION_OPTIONS, 1):
        print(f"{i}. {option}")
    
    while True:
        try:
            choice = int(input("Select digitization permission (1-2): "))
            if 1 <= choice <= len(DIGITIZATION_OPTIONS):
                return DIGITIZATION_OPTIONS[choice - 1]
            else:
                print("Invalid choice. Please select 1 or 2.")
        except ValueError:
            print("Please enter a valid number.")


def select_oregon_digital_permission():
    """Allow user to select Oregon Digital permission option"""
    print("\nOregon Digital Permission Options:")
    for i, option in enumerate(OREGON_DIGITAL_OPTIONS, 1):
        print(f"{i}. {option}")
    
    while True:
        try:
            choice = int(input("Select Oregon Digital permission (1-5): "))
            if 1 <= choice <= len(OREGON_DIGITAL_OPTIONS):
                return OREGON_DIGITAL_OPTIONS[choice - 1]
            else:
                print("Invalid choice. Please select 1-5.")
        except ValueError:
            print("Please enter a valid number.")


def create_default_rights_statements():
    """Create default rights statements with user-selected options"""
    rights_statements = []
    
    # Get user selections
    digitization_note = select_digitization_permission()
    oregon_digital_note = select_oregon_digital_permission()
    
    # Digitization permission rights statement
    digitization_rights = {
        "lock_version": 0,
        "identifier": "02c2be9e01390df7e326ed7116dd1240",
        "start_date": "2025-03-03",
        "rights_type": "other",
        "other_rights_basis": "policy",
        "jsonmodel_type": "rights_statement",
        "external_documents": [],
        "acts": [],
        "linked_agents": [],
        "notes": [
            {
                "jsonmodel_type": "note_rights_statement",
                "persistent_id": "4949a40b90ff123fb2e091fd7fcac971",
                "label": "Digitization Permission Note",
                "type": "additional_information",
                "content": [
                    digitization_note
                ],
                "publish": False
            }
        ]
    }
    rights_statements.append(digitization_rights)
    
    # Oregon Digital permission rights statement
    oregon_digital_rights = {
        "lock_version": 0,
        "identifier": "8b3f812b625d15b8a29a1ec2618473cc",
        "start_date": "2025-03-03",
        "rights_type": "other",
        "other_rights_basis": "policy",
        "jsonmodel_type": "rights_statement",
        "external_documents": [],
        "acts": [],
        "linked_agents": [],
        "notes": [
            {
                "jsonmodel_type": "note_rights_statement",
                "persistent_id": "e0f73f64a361fa215c764ae27d44d38e",
                "label": "Oregon Digital Permission Note",
                "type": "additional_information",
                "content": [
                    oregon_digital_note
                ],
                "publish": False
            }
        ]
    }
    rights_statements.append(oregon_digital_rights)
    
    return rights_statements


def create_rights_statements_with_options(digitization_option=None, oregon_digital_option=None):
    """Create rights statements with specific options (non-interactive)"""
    rights_statements = []
    
    # Use provided options or defaults
    if digitization_option is None:
        digitization_note = DIGITIZATION_OPTIONS[0]  # Default to first option
    else:
        digitization_note = digitization_option
    
    if oregon_digital_option is None:
        oregon_digital_note = OREGON_DIGITAL_OPTIONS[0]  # Default to first option
    else:
        oregon_digital_note = oregon_digital_option
    
    # Digitization permission rights statement
    digitization_rights = {
        "lock_version": 0,
        "identifier": "02c2be9e01390df7e326ed7116dd1240",
        "start_date": "2025-03-03",
        "rights_type": "other",
        "other_rights_basis": "policy",
        "jsonmodel_type": "rights_statement",
        "external_documents": [],
        "acts": [],
        "linked_agents": [],
        "notes": [
            {
                "jsonmodel_type": "note_rights_statement",
                "persistent_id": "4949a40b90ff123fb2e091fd7fcac971",
                "label": "Digitization Permission Note",
                "type": "additional_information",
                "content": [
                    digitization_note
                ],
                "publish": False
            }
        ]
    }
    rights_statements.append(digitization_rights)
    
    # Oregon Digital permission rights statement
    oregon_digital_rights = {
        "lock_version": 0,
        "identifier": "8b3f812b625d15b8a29a1ec2618473cc",
        "start_date": "2025-03-03",
        "rights_type": "other",
        "other_rights_basis": "policy",
        "jsonmodel_type": "rights_statement",
        "external_documents": [],
        "acts": [],
        "linked_agents": [],
        "notes": [
            {
                "jsonmodel_type": "note_rights_statement",
                "persistent_id": "e0f73f64a361fa215c764ae27d44d38e",
                "label": "Oregon Digital Permission Note",
                "type": "additional_information",
                "content": [
                    oregon_digital_note
                ],
                "publish": False
            }
        ]
    }
    rights_statements.append(oregon_digital_rights)
    
    return rights_statements


def create_custom_rights_statement():
    """Create a custom rights statement"""
    print("\nCreating custom rights statement...")
    
    rights_type = input("Enter rights type (e.g., 'other', 'copyright', 'license'): ").strip()
    if not rights_type:
        print("Rights type is required.")
        return None
    
    basis = input("Enter rights basis (e.g., 'policy', 'statute', 'donor'): ").strip()
    if not basis:
        print("Rights basis is required.")
        return None
    
    start_date = input("Enter start date (YYYY-MM-DD): ").strip()
    if not start_date:
        print("Start date is required.")
        return None
    
    note_content = input("Enter rights note content: ").strip()
    
    rights_statement = {
        "lock_version": 0,
        "identifier": "",  # Will be generated by ArchivesSpace
        "start_date": start_date,
        "rights_type": rights_type,
        "other_rights_basis": basis,
        "jsonmodel_type": "rights_statement",
        "external_documents": [],
        "acts": [],
        "linked_agents": [],
        "notes": []
    }
    
    if note_content:
        rights_statement["notes"] = [
            {
                "jsonmodel_type": "note_rights_statement",
                "persistent_id": "",  # Will be generated by ArchivesSpace
                "label": "Custom Rights Note",
                "type": "additional_information",
                "content": [note_content],
                "publish": False
            }
        ]
    
    return rights_statement


def edit_rights_statement(rights):
    """Edit an existing rights statement"""
    print("\nEditing rights statement...")
    
    current_type = rights.get('rights_type', '')
    current_basis = rights.get('other_rights_basis', '')
    current_date = rights.get('start_date', '')
    
    print(f"Current type: {current_type}")
    new_type = input("New type (or press Enter to keep current): ").strip()
    if new_type:
        rights["rights_type"] = new_type
    
    print(f"Current basis: {current_basis}")
    new_basis = input("New basis (or press Enter to keep current): ").strip()
    if new_basis:
        rights["other_rights_basis"] = new_basis
    
    print(f"Current start date: {current_date}")
    new_date = input("New start date (YYYY-MM-DD, or press Enter to keep current): ").strip()
    if new_date:
        rights["start_date"] = new_date
    
    print("✓ Rights statement updated")


def display_rights_statement(rights, index):
    """Display a rights statement for review"""
    print(f"\n--- Rights Statement {index + 1} ---")
    print(f"Type: {rights.get('rights_type', 'No type')}")
    print(f"Basis: {rights.get('other_rights_basis', 'No basis')}")
    print(f"Start Date: {rights.get('start_date', 'No date')}")
    
    notes = rights.get('notes', [])
    if notes:
        print("Notes:")
        for note in notes:
            content = note.get('content', [])
            if isinstance(content, list) and content:
                print(f"  - {content[0]}")
            elif isinstance(content, str):
                print(f"  - {content}")


def get_rights_statements(record):
    """Get rights statements from a record"""
    return record.get("rights_statements", [])


def add_rights_statement(record, rights_statement):
    """Add a rights statement to a record"""
    if "rights_statements" not in record:
        record["rights_statements"] = []
    record["rights_statements"].append(rights_statement)


def remove_rights_statement(record, index):
    """Remove a rights statement from a record by index"""
    rights_statements = record.get("rights_statements", [])
    if 0 <= index < len(rights_statements):
        removed = rights_statements.pop(index)
        print(f"✓ Removed rights statement: {removed.get('rights_type', 'Unknown type')}")
        return True
    return False










