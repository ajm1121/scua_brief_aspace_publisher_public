"""
Note templates for ArchivesSpace Resource Publisher

This module contains templates and functions for creating various types of notes.
"""

from utils.formatters import format_preferred_citation
from utils.formatters import extract_note_text
from utils.validators import validate_note_structure


def create_access_restrictions_note():
    """Create access restrictions note with template"""
    print("\nAccess Restrictions Note:")
    print("Template: Collection is open to the public. Collection must be used in Special Collections and University Archives Reading Room. Collection or parts of collection may be stored offsite. Please contact Special Collections and University Archives in advance of your visit to allow for transportation time.")
    
    use_template = input("Use template? (y/n): ").lower().strip()
    if use_template in ['y', 'yes']:
        content = "Collection is open to the public. Collection must be used in Special Collections and University Archives Reading Room. Collection or parts of collection may be stored offsite. Please contact Special Collections and University Archives in advance of your visit to allow for transportation time."
    else:
        content = input("Enter custom access restrictions content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_multipart",
            "type": "accessrestrict",
            "rights_restriction": {
                "local_access_restriction_type": []
            },
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_preferred_citation_note(record=None):
    """Create preferred citation note with template"""
    # Suggest title from record
    suggested_title = ""
    if record and record.get("title"):
        suggested_title = record["title"]
    
    if suggested_title:
        print(f"Suggested collection title: {suggested_title}")
        use_suggestion = input("Use suggested collection title? (y/n): ").lower().strip()
        if use_suggestion in ['y', 'yes']:
            title = suggested_title
        else:
            title = input("Enter collection title for citation: ").strip()
    else:
        title = input("Enter collection title for citation: ").strip()
    
    # Suggest call number from record
    suggested_call_number = ""
    if record and record.get("id_0"):
        suggested_call_number = record["id_0"]
    
    if suggested_call_number:
        print(f"Suggested call number: {suggested_call_number}")
        use_suggestion = input("Use suggested call number? (y/n): ").lower().strip()
        if use_suggestion in ['y', 'yes']:
            call_number = suggested_call_number
        else:
            call_number = input("Enter call number for citation: ").strip()
    else:
        call_number = input("Enter call number for citation: ").strip()
    
    if title and call_number:
        content = format_preferred_citation(title, call_number)
        
        return {
            "jsonmodel_type": "note_multipart",
            "type": "prefercite",
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_processing_info_note():
    """Create processing info note with template"""
    print("\nProcessing Info Note:")
    print("Template: Collection processed by staff.\n\nThis finding aid may be updated periodically to account for new acquisitions to the collection and/or revisions in arrangement and description.")
    
    use_template = input("Use template? (y/n): ").lower().strip()
    if use_template in ['y', 'yes']:
        content = "Collection processed by staff.\n\nThis finding aid may be updated periodically to account for new acquisitions to the collection and/or revisions in arrangement and description."
    else:
        content = input("Enter custom processing info content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_multipart",
            "type": "processinfo",
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_use_restrictions_note():
    """Create use restrictions note with template"""
    print("\nUse Restrictions Note:")
    print("Template: Property rights reside with Special Collections and University Archives, University of Oregon Libraries. Copyright resides with the creators of the documents or their heirs. All requests for permission to publish collection materials must be submitted to Special Collections and University Archives. The reader must also obtain permission of the copyright holder.")
    
    use_template = input("Use template? (y/n): ").lower().strip()
    if use_template in ['y', 'yes']:
        content = "Property rights reside with Special Collections and University Archives, University of Oregon Libraries. Copyright resides with the creators of the documents or their heirs. All requests for permission to publish collection materials must be submitted to Special Collections and University Archives. The reader must also obtain permission of the copyright holder."
    else:
        content = input("Enter custom use restrictions content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_multipart",
            "type": "userestrict",
            "rights_restriction": {
                "local_access_restriction_type": []
            },
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_abstract_note():
    """Create abstract note"""
    print("\nAbstract Note:")
    content = input("Enter abstract content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_singlepart",
            "type": "abstract",
            "content": [content],
            "publish": True
        }
    return None


def create_physical_description_note(container_summary=None):
    """Create physical description note"""
    print("\nPhysical Description Note:")
    
    if container_summary:
        print(f"Suggested container summary: {container_summary}")
        use_suggestion = input("Use suggested container summary? (y/n): ").lower().strip()
        if use_suggestion in ['y', 'yes']:
            content = container_summary
        else:
            content = input("Enter physical description content: ").strip()
    else:
        content = input("Enter physical description content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_multipart",
            "type": "physdesc",
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_arrangement_note():
    """Create arrangement note with template"""
    print("\nArrangement Note:")
    print("Template: Collection minimally arranged and original order maintained.")
    
    use_template = input("Use template? (y/n): ").lower().strip()
    if use_template in ['y', 'yes']:
        content = "Collection minimally arranged and original order maintained."
    else:
        content = input("Enter custom arrangement content: ").strip()
    
    if content:
        return {
            "jsonmodel_type": "note_multipart",
            "type": "arrangement",
            "subnotes": [
                {
                    "jsonmodel_type": "note_text",
                    "content": content,
                    "publish": True
                }
            ],
            "publish": True
        }
    return None


def create_acqinfo_note():
    """Create acquisition information note with default suggestion"""
    print("\nImmediate Source of Acquisition Note:")
    print("Default suggestion: Unknown")
    
    use_default = input("Use default 'Unknown'? (y/n): ").lower().strip()
    if use_default in ['y', 'yes']:
        content = "Unknown"
    else:
        content = input("Enter custom acquisition information: ").strip()
        if not content:
            content = "Unknown"  # Fallback to default if empty
    
    return {
        "jsonmodel_type": "note_multipart",
        "type": "acqinfo",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": content,
                "publish": True
            }
        ],
        "publish": True
    }


def check_required_notes(record):
    """Check if all required notes are present"""
    notes = record.get("notes", [])
    note_types = [note.get('type') for note in notes]
    
    required_notes = ['abstract', 'accessrestrict', 'prefercite', 'processinfo', 'userestrict', 'arrangement', 'acqinfo']
    missing_notes = [note_type for note_type in required_notes if note_type not in note_types]
    
    if missing_notes:
        print(f"\n⚠️  Missing required notes: {', '.join(missing_notes)}")
        return missing_notes
    
    return []


def get_note_by_type(record, note_type):
    """Get a note from the record by type"""
    notes = record.get("notes", [])
    for note in notes:
        if note.get("type") == note_type:
            return note
    return None


def create_bioghist_note():
    """Create a biographical/historical (bioghist) note."""
    print("\nBiographical/Historical Note:")
    content = input("Enter biographical/historical content: ").strip()
    if not content:
        return None
    return {
        "jsonmodel_type": "note_multipart",
        "type": "bioghist",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": content,
                "publish": True
            }
        ],
        "publish": True
    }


def create_scopecontent_note():
    """Create a scope and content (scopecontent) note with optional template."""
    print("\nScope and Content Note:")
    default_text = "Scope and content information forthcoming."
    print(f"Template: {default_text}")
    use_template = input("Use template? (y/n): ").lower().strip()
    content = default_text if use_template in ['y','yes'] else input("Enter scope and content: ").strip()
    if not content:
        return None
    return {
        "jsonmodel_type": "note_multipart",
        "type": "scopecontent",
        "subnotes": [
            {
                "jsonmodel_type": "note_text",
                "content": content,
                "publish": True
            }
        ],
        "publish": True
    }


def check_template_match(note):
    """Check if a note matches the standard template and provide appropriate messaging"""
    note_type = note.get('type')
    if note_type not in ['accessrestrict', 'userestrict']:
        return False
    
    templates = {
        'accessrestrict': "Collection is open to the public. Collection must be used in Special Collections and University Archives Reading Room. Collection or parts of collection may be stored offsite. Please contact Special Collections and University Archives in advance of your visit to allow for transportation time.",
        'userestrict': "Property rights reside with Special Collections and University Archives, University of Oregon Libraries. Copyright resides with the creators of the documents or their heirs. All requests for permission to publish collection materials must be submitted to Special Collections and University Archives. The reader must also obtain permission of the copyright holder."
    }
    
    current_content = extract_note_text(note).strip()
    template_content = templates[note_type].strip()
    
    if current_content == template_content:
        print(f"✓ {note_type.upper()} note matches the standard template")
        return True
    
    return False


def fix_abstract_notes(record):
    """Fix abstract notes by ensuring they have proper structure"""
    notes = record.get("notes", [])
    fixed_count = 0
    
    for i, note in enumerate(notes):
        if note.get('type') == 'abstract':
            print(f"⚠️  Fixing abstract note at index {i}")
            
            # Add missing jsonmodel_type if it's missing
            if not note.get('jsonmodel_type'):
                note['jsonmodel_type'] = 'note_singlepart'
                print(f"  - Added missing jsonmodel_type: note_singlepart")
            
            # Ensure it's a singlepart note (abstract notes must be singlepart)
            if note.get('jsonmodel_type') != 'note_singlepart':
                print(f"  - Converting from {note.get('jsonmodel_type')} to note_singlepart")
                note['jsonmodel_type'] = 'note_singlepart'
                
                # If it was multipart, extract content from subnotes
                if 'subnotes' in note:
                    subnotes = note.get('subnotes', [])
                    if subnotes and len(subnotes) > 0:
                        # Take the first subnote's content
                        first_subnote = subnotes[0]
                        if isinstance(first_subnote.get('content'), str):
                            note['content'] = [first_subnote['content']]
                        else:
                            note['content'] = first_subnote.get('content', [])
                    # Remove the subnotes field
                    note.pop('subnotes', None)
            
            # Ensure content is in the right format (array for singlepart)
            if 'content' in note:
                content = note['content']
                if isinstance(content, str):
                    note['content'] = [content]
                elif not isinstance(content, list):
                    note['content'] = [str(content)]
            
            fixed_count += 1
    
    if fixed_count > 0:
        print(f"✓ Fixed {fixed_count} abstract note(s)")
    
    return record


def clean_malformed_notes(record):
    """Clean up malformed notes that could cause ArchivesSpace save errors"""
    # First fix abstract notes
    record = fix_abstract_notes(record)
    
    notes = record.get("notes", [])
    cleaned_notes = []
    removed_count = 0
    
    for i, note in enumerate(notes):
        is_valid, message = validate_note_structure(note)
        if is_valid:
            cleaned_notes.append(note)
        else:
            print(f"⚠️  Removing malformed note at index {i}: {message}")
            removed_count += 1
    
    if removed_count > 0:
        print(f"✓ Removed {removed_count} malformed note(s)")
        record["notes"] = cleaned_notes
    
    return record


def suggest_template_overwrite(note):
    """For accessrestrict and userestrict notes, always offer template overwrite option."""
    note_type = note.get('type')
    if note_type not in ['accessrestrict', 'userestrict']:
        return False
    
    # First check if the note already matches the template
    if check_template_match(note):
        return False  # Don't offer overwrite if it already matches
    
    templates = {
        'accessrestrict': "Collection is open to the public. Collection must be used in Special Collections and University Archives Reading Room. Collection or parts of collection may be stored offsite. Please contact Special Collections and University Archives in advance of your visit to allow for transportation time.",
        'userestrict': "Property rights reside with Special Collections and University Archives, University of Oregon Libraries. Copyright resides with the creators of the documents or their heirs. All requests for permission to publish collection materials must be submitted to Special Collections and University Archives. The reader must also obtain permission of the copyright holder."
    }
    
    print(f"\n{note_type.upper()} note template available:")
    print(f"Template: {templates[note_type]}")
    overwrite = input("Overwrite existing note with template? (y/n): ").lower().strip()
    
    if overwrite in ['y', 'yes']:
        # Update the note with template content
        note['jsonmodel_type'] = 'note_multipart'
        note['subnotes'] = [
            {
                'jsonmodel_type': 'note_text',
                'content': templates[note_type],
                'publish': True
            }
        ]
        note.pop('content', None)  # Remove old content if present
        note['publish'] = True
        print("✓ Note overwritten with template")
        return True
    
    return False


def suggest_fill_empty_note(note):
    """If a note has empty content, offer to populate with a sensible default."""
    note_type = note.get('type')
    current = extract_note_text(note).strip()
    
    # For accessrestrict and userestrict, always offer template overwrite
    if note_type in ['accessrestrict', 'userestrict']:
        return suggest_template_overwrite(note)
    
    # For other note types, only offer defaults if content is empty
    if current:
        return False
    
    defaults = {
        'prefercite': "[Identification of item], [Title], [Call number], Special Collections & University Archives, University of Oregon Libraries, Eugene, Oregon.",
        'processinfo': "Collection processed by staff.\n\nThis finding aid may be updated periodically to account for new acquisitions to the collection and/or revisions in arrangement and description.",
        'arrangement': "Collection minimally arranged and original order maintained.",
        'physdesc': "1 container"
    }
    
    if note_type in defaults:
        print(f"Note '{note_type}' appears empty.")
        use_default = input("Populate with default template? (y/n): ").lower().strip()
        if use_default in ['y','yes']:
            # Ensure note is multipart or singlepart appropriately
            if note.get('jsonmodel_type') == 'note_multipart' or note_type in ['prefercite','processinfo','arrangement','bioghist']:
                note['jsonmodel_type'] = 'note_multipart'
                note['subnotes'] = [
                    {
                        'jsonmodel_type': 'note_text',
                        'content': defaults[note_type],
                        'publish': True
                    }
                ]
                note.pop('content', None)
            else:
                note['jsonmodel_type'] = 'note_singlepart'
                note['content'] = [defaults[note_type]]
            note['publish'] = True
            print("✓ Populated note with default template")
            return True
    
    return False
