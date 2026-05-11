"""
ArchivesSpace Resource Publisher - Main Application

This is the main entry point for the ArchivesSpace Resource Publisher application.
It orchestrates the processing workflow using the modular processor components.
"""

import sys
import json
import os
import copy
from dotenv import load_dotenv

# Ensure Unicode output works on Windows terminals (avoids UnicodeEncodeError)
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Load environment variables
load_dotenv()

# Import core modules
from core.aspace_client import ArchivesSpaceClient, aspace_login, objRec
from core.event_creator import EventCreator

# Import processors
from processors.title_processor import check_and_update_title
from processors.date_processor import check_and_update_dates
from processors.instance_processor import check_and_update_instances
from processors.agent_processor import check_and_update_agents
from processors.subject_processor import check_and_update_subjects
from processors.extent_processor import check_and_update_extent
from processors.call_number_processor import check_and_update_call_number
from processors.ead_processor import check_and_update_ead_id
from processors.language_processor import check_and_update_language_script
from processors.status_processor import check_and_update_finding_aid_status
from processors.external_publishing_processor import check_and_update_external_publishing
from processors.inventory_sync_processor import check_and_update_inventory_sync

# Import templates
from templates.note_templates import (
    check_required_notes, create_abstract_note, create_physical_description_note,
    create_access_restrictions_note, create_preferred_citation_note,
    create_processing_info_note, create_use_restrictions_note, create_arrangement_note,
    create_acqinfo_note, create_bioghist_note, create_scopecontent_note, suggest_fill_empty_note, check_template_match, clean_malformed_notes
)
from templates.rights_templates import (
    create_default_rights_statements
)

# Import utilities
from utils.formatters import format_extent_display, format_note_display
from utils.publishing_helpers import update_publishing_fields
from utils.logging_utils import create_processing_logger
from utils.ark_manager import create_ark_manager
from utils.progress_manager import save_progress, load_progress, clear_progress

# Import Annif client for annif mode check
from processors.annif_client import check_annif_available


def check_publish_status(record):
    """Check if the record is already published"""
    return record.get("publish", False)


def display_collection_info(record):
    """Display basic collection information"""
    print("\n" + "="*60)
    print("COLLECTION INFORMATION")
    print("="*60)
    print(f"Title: {record.get('title', 'No title found')}")
    print(f"ID: {record.get('id_0', 'No ID found')}")
    print(f"EAD ID: {record.get('ead_id', 'No EAD ID found')}")
    print(f"EAD Location: {record.get('ead_location', 'No EAD location found')}")
    print(f"Level: {record.get('level', 'No level found')}")
    print(f"Publish Status: {'Published' if record.get('publish', False) else 'Not Published'}")
    print(f"Finding Aid Status: {record.get('finding_aid_status', 'No status found')}")
    print("="*60)


def _prompt_processor_selection(processors):
    """
    Prompt the user to select which processors to run.

    Returns:
        set[int]: 1-based indices of processors to run.
    """
    print("\n" + "=" * 60)
    print("PROCESSOR SELECTION")
    print("=" * 60)
    print("Enter a comma-separated list of processor numbers to run (e.g., 1,3,5).")
    print("Enter 0 to run the full tool, or press Enter to run the full tool.\n")

    for i, p in enumerate(processors, 1):
        print(f"{i:2d}. {p['label']}")

    print("\n 0. Run full tool (all processors)")
    print("=" * 60)

    while True:
        raw = input("Selection: ").strip().lower()
        if raw in ("", "0", "all", "a"):
            return set(range(1, len(processors) + 1))

        try:
            chosen = []
            for part in raw.split(","):
                part = part.strip()
                if not part:
                    continue
                chosen.append(int(part))

            if not chosen:
                print("Please enter one or more processor numbers, or 0 for all.")
                continue

            invalid = [n for n in chosen if n < 1 or n > len(processors)]
            if invalid:
                print(f"⚠️  Invalid selection(s): {invalid}. Choose 1-{len(processors)}, or 0 for all.")
                continue

            return set(chosen)
        except ValueError:
            print("⚠️  Invalid input. Use comma-separated numbers (e.g. 1,3,5), or 0 for all.")


def handle_external_publishing_events(resource_id, archives_west_success=False, marc_success=False):
    """Create ArchivesSpace events after successful external publishing operations"""
    event_creator = EventCreator()
    
    if archives_west_success:
        # Automatically determine if this is a new publication or revision
        if event_creator.create_archives_west_event(resource_id):
            print("✓ Archives West event created in ArchivesSpace")
        else:
            print("⚠️  Failed to create Archives West event in ArchivesSpace")
    
    if marc_success:
        # Automatically determine if this is a new publication or revision
        if event_creator.create_marc_event(resource_id):
            print("✓ MARC event created in ArchivesSpace")
        else:
            print("⚠️  Failed to create MARC event in ArchivesSpace")


def display_note_summary(record):
    """Display a comprehensive summary of all notes in the record"""
    print("\n" + "="*60)
    print("COMPREHENSIVE NOTE SUMMARY")
    print("="*60)
    
    notes = record.get("notes", [])
    if not notes:
        print("No notes found in this record.")
        return
    
    print(f"Total notes: {len(notes)}")
    print("-" * 60)
    
    for i, note in enumerate(notes, 1):
        note_type = note.get('type', 'Unknown')
        jsonmodel_type = note.get('jsonmodel_type', 'Unknown')
        publish_status = "Published" if note.get('publish', False) else "Unpublished"
        
        print(f"\n📝 NOTE {i}: {note_type.upper()}")
        print(f"   Type: {note_type} ({jsonmodel_type})")
        print(f"   Status: {publish_status}")
        
        # Display content based on note type
        if jsonmodel_type == 'note_singlepart':
            content = note.get('content', [])
            if isinstance(content, list) and content:
                print(f"   Content:")
                for j, content_item in enumerate(content, 1):
                    # Truncate very long content for readability
                    display_content = content_item[:200] + "..." if len(str(content_item)) > 200 else content_item
                    print(f"     {j}. {display_content}")
            else:
                print(f"   Content: [No content found]")
        
        elif jsonmodel_type == 'note_multipart':
            subnotes = note.get('subnotes', [])
            if subnotes:
                print(f"   Subnotes ({len(subnotes)}):")
                for j, subnote in enumerate(subnotes, 1):
                    subnote_type = subnote.get('jsonmodel_type', 'Unknown')
                    subnote_content = subnote.get('content', '')
                    # Truncate very long content for readability
                    display_content = subnote_content[:150] + "..." if len(str(subnote_content)) > 150 else subnote_content
                    print(f"     {j}. [{subnote_type}] {display_content}")
            else:
                print(f"   Subnotes: [No subnotes found]")
        
        else:
            print(f"   Content: [Unknown structure]")
        
        print("-" * 40)
    
    print(f"\n✅ Note summary complete - {len(notes)} notes reviewed")


def _apply_note_publish_status(note, publish_flag):
    """Set the publish flag on a note and on its subnotes (multipart) together.

    The ArchivesSpace staff UI exposes a "Publish?" checkbox on both the parent
    multipart note and each subnote. Setting them as a single unit here matches
    that UI behavior so a "Published" note is fully published end-to-end.
    """
    note["publish"] = bool(publish_flag)

    # Multipart subnotes (note_text, note_chronology, note_orderedlist, etc.)
    subnotes = note.get("subnotes", [])
    if isinstance(subnotes, list):
        for sub in subnotes:
            if isinstance(sub, dict):
                sub["publish"] = bool(publish_flag)


def _note_has_unpublished_part(note):
    """Return True if the parent note OR any subnote is currently unpublished.

    For multipart notes, the staff UI exposes a "Publish?" checkbox on both the
    parent note and each subnote. We treat the note as needing publication if
    any of those flags is False.
    """
    if not bool(note.get("publish", False)):
        return True

    subnotes = note.get("subnotes", [])
    if isinstance(subnotes, list):
        for sub in subnotes:
            if isinstance(sub, dict) and not bool(sub.get("publish", False)):
                return True
    return False


def _prompt_note_publish_toggle(note, note_number):
    """If any part of this note is unpublished, offer to publish the whole thing.

    A single y/n prompt covers the parent note's publish flag and any subnote
    publish flags, matching the staff UI's "Publish?" checkboxes. If everything
    is already published, no prompt is shown.
    """
    if not _note_has_unpublished_part(note):
        return

    while True:
        resp = input(
            f"This note (current #{note_number}) is currently Unpublished. "
            f"Publish it? (y/n): "
        ).lower().strip()
        if resp in ('y', 'yes'):
            _apply_note_publish_status(note, True)
            print(
                f"✓ Note {note_number} set to Published "
                f"(applied to parent note and subnotes)"
            )
            return
        elif resp in ('n', 'no'):
            return
        else:
            print("Please enter 'y' for yes or 'n' for no.")


def check_and_update_notes(record):
    """Interactive notes checking and updating"""
    print("\n" + "-"*50)
    print("NOTES REVIEW")
    print("-"*50)
    
    # Check for required notes (and bioghist suggestion)
    missing_notes = check_required_notes(record)
    
    if missing_notes:
        print(f"\nMissing required notes: {', '.join(missing_notes)}")
        add_missing = input("Would you like to add missing notes? (y/n): ").lower().strip()
        if add_missing in ['y', 'yes']:
            for note_type in missing_notes:
                print(f"\nAdding {note_type} note...")
                if note_type == 'abstract':
                    new_note = create_abstract_note()
                elif note_type == 'physdesc':
                    # Get container summary from extent for suggestion
                    container_summary = ""
                    extents = record.get("extents", [])
                    if extents and extents[0].get("container_summary"):
                        container_summary = extents[0]["container_summary"]
                    new_note = create_physical_description_note(container_summary)
                elif note_type == 'accessrestrict':
                    new_note = create_access_restrictions_note()
                elif note_type == 'prefercite':
                    new_note = create_preferred_citation_note(record)
                elif note_type == 'processinfo':
                    new_note = create_processing_info_note()
                elif note_type == 'userestrict':
                    new_note = create_use_restrictions_note()
                elif note_type == 'arrangement':
                    new_note = create_arrangement_note()
                elif note_type == 'acqinfo':
                    new_note = create_acqinfo_note()
                
                if new_note:
                    if "notes" not in record:
                        record["notes"] = []
                    record["notes"].append(new_note)
                    print(f"✓ Added {note_type} note")
    
    # Offer adding bioghist if missing
    existing_types = [n.get('type') for n in record.get('notes', [])]
    if 'bioghist' not in existing_types:
        add_bioghist = input("Would you like to add a biographical/historical note? (y/n): ").lower().strip()
        if add_bioghist in ['y','yes']:
            new_biog = create_bioghist_note()
            if new_biog:
                record.setdefault('notes', []).append(new_biog)
                print("✓ Added biographical/historical note")
    
    # Review existing notes
    notes = record.get("notes", [])
    if notes:
        print(f"\nFound {len(notes)} existing note(s):")
        print(
            "Note numbering below reflects the current order during review. "
            "If you delete a note, the remaining notes shift up, so you may see the same note number again."
        )

        # IMPORTANT: don't mutate `notes` while iterating with `enumerate(notes)`.
        # Deletions during a forward iteration can cause notes to be skipped.
        i = 0
        while i < len(notes):
            note_number = i + 1
            note = notes[i]

            print(f"\n--- Note {note_number} of {len(notes)} ---")
            print(format_note_display(note))

            # Offer to populate empty notes with defaults
            suggest_fill_empty_note(note)

            while True:
                response = input(f"\nIs this note (current #{note_number}) correct? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    print(f"✓ Note {note_number} confirmed as correct")
                    _prompt_note_publish_toggle(note, note_number)
                    i += 1
                    break
                elif response in ['n', 'no']:
                    confirm_delete = input(f"Are you sure you want to delete this note (current #{note_number})? (y/n): ").lower().strip()
                    if confirm_delete in ['y', 'yes']:
                        deleted_note_type = note.get('type')
                        del notes[i]
                        print(f"✓ Removed note {note_number}")

                        # Offer to create a new version of the deleted note
                        if deleted_note_type:
                            create_new = input(f"Would you like to create a new {deleted_note_type} note? (y/n): ").lower().strip()
                            if create_new in ['y', 'yes']:
                                new_note = None
                                if deleted_note_type == 'abstract':
                                    new_note = create_abstract_note()
                                elif deleted_note_type == 'physdesc':
                                    container_summary = ""
                                    extents = record.get("extents", [])
                                    if extents and extents[0].get("container_summary"):
                                        container_summary = extents[0]["container_summary"]
                                    new_note = create_physical_description_note(container_summary)
                                elif deleted_note_type == 'accessrestrict':
                                    new_note = create_access_restrictions_note()
                                elif deleted_note_type == 'prefercite':
                                    new_note = create_preferred_citation_note(record)
                                elif deleted_note_type == 'processinfo':
                                    new_note = create_processing_info_note()
                                elif deleted_note_type == 'userestrict':
                                    new_note = create_use_restrictions_note()
                                elif deleted_note_type == 'arrangement':
                                    new_note = create_arrangement_note()
                                elif deleted_note_type == 'acqinfo':
                                    new_note = create_acqinfo_note()
                                elif deleted_note_type == 'bioghist':
                                    new_note = create_bioghist_note()
                                elif deleted_note_type == 'scopecontent':
                                    new_note = create_scopecontent_note()

                                if new_note:
                                    record["notes"].append(new_note)
                                    print(f"✓ Added new {deleted_note_type} note")

                        # Don't advance `i` here: we want to review the note that shifted into this index.
                        break
                    else:
                        print("Deletion cancelled.")
                        i += 1
                        break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
    
    # Display comprehensive note summary
    display_note_summary(record)
    
    # Offer to restart note review
    while True:
        restart_review = input("\nWould you like to restart the note review? (y/n): ").lower().strip()
        if restart_review in ['y', 'yes']:
            print("\n" + "="*60)
            print("RESTARTING NOTE REVIEW")
            print("="*60)
            return check_and_update_notes(record)  # Recursive call to restart
        elif restart_review in ['n', 'no']:
            print("✓ Note review completed")
            break
        else:
            print("Please enter 'y' for yes or 'n' for no.")
    
    return record


def get_authorized_name(agent_record):
    """Get the authorized name from an agent record"""
    names = agent_record.get("names", [])
    for name in names:
        if name.get("authorized", False):
            return name
    return None


def format_agent_display(agent_record):
    """Format an agent record for display"""
    if not agent_record:
        return "No agent information"
    
    authorized_name = get_authorized_name(agent_record)
    if not authorized_name:
        return "No authorized name found"
    
    agent_type = agent_record.get("jsonmodel_type", "")
    publish_status = "Published" if agent_record.get("publish", False) else "Not Published"
    sort_name = authorized_name.get("sort_name", "")
    source = authorized_name.get("source", "")
    rules = authorized_name.get("rules", "")
    authority_id = authorized_name.get("authority_id", "")
    
    parts = []
    parts.append(f"Type: {agent_type}")
    parts.append(f"Publish Status: {publish_status}")
    parts.append(f"Sort Name: {sort_name}")
    if source:
        parts.append(f"Source: {source}")
    if rules:
        parts.append(f"Rules: {rules}")
    if authority_id:
        parts.append(f"Authority ID: {authority_id}")
    
    return " | ".join(parts)


def format_subject_display(subject_record):
    """Format a subject record for display"""
    if not subject_record:
        return "No subject information"
    
    title = subject_record.get("title", "")
    source = subject_record.get("source", "")
    publish_status = "Published" if subject_record.get("publish", False) else "Not Published"
    authority_id = subject_record.get("authority_id", "")
    
    parts = []
    parts.append(f"Title: {title}")
    parts.append(f"Source: {source}")
    parts.append(f"Publish Status: {publish_status}")
    if authority_id:
        parts.append(f"Authority ID: {authority_id}")
    
    return " | ".join(parts)














def check_and_update_repository_processing_note(record):
    """Interactive repository processing note checking and updating"""
    print("\n" + "-"*50)
    print("REPOSITORY PROCESSING NOTE REVIEW")
    print("-"*50)
    
    # Check for repository processing note (top-level field)
    repo_note_content = record.get("repository_processing_note", "")
    
    if repo_note_content:
        print(f"Found repository processing note: {repo_note_content}")
        
        while True:
            response = input("\nIs this note correct? (y/n/e for edit): ").lower().strip()
            if response in ['y', 'yes']:
                print("✓ Repository processing note confirmed as correct")
                break
            elif response in ['n', 'no']:
                confirm_delete = input("Are you sure you want to delete this note? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    record.pop("repository_processing_note", None)
                    print("✓ Removed repository processing note")
                    break
                else:
                    print("Deletion cancelled.")
                    break
            elif response in ['e', 'edit']:
                new_content = input("Enter new repository processing note content: ").strip()
                if new_content:
                    record["repository_processing_note"] = new_content
                    print("✓ Updated repository processing note")
                break
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    else:
        add_note = input("No repository processing note found. Add one? (y/n): ").lower().strip()
        if add_note in ['y', 'yes']:
            content = input("Enter repository processing note content: ").strip()
            if content:
                record["repository_processing_note"] = content
                print("✓ Added repository processing note")
    
    return record





def check_and_update_rights_statements(record):
    """Interactive rights statements checking and updating"""
    print("\n" + "-"*50)
    print("RIGHTS STATEMENTS REVIEW")
    print("-"*50)
    
    rights_statements = record.get("rights_statements", [])
    
    if not rights_statements:
        print("No rights statements found in this record.")
        add_defaults = input("Add default rights statements? (y/n): ").lower().strip()
        if add_defaults in ['y', 'yes']:
            default_rights = create_default_rights_statements()
            record["rights_statements"] = default_rights
            print("✓ Added default rights statements")
        return record
    
    print(f"Found {len(rights_statements)} rights statement(s):")
    
    for i, rights in enumerate(rights_statements, 1):
        print(f"\n--- Rights Statement {i} ---")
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
        
        while True:
            response = input(f"\nIs rights statement {i} correct? (y/n/e for edit): ").lower().strip()
            
            if response in ['y', 'yes']:
                print(f"✓ Rights statement {i} confirmed as correct")
                break
            elif response in ['n', 'no']:
                confirm_delete = input(f"Are you sure you want to delete rights statement {i}? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    del rights_statements[i-1]
                    print(f"✓ Removed rights statement {i}")
                    break
                else:
                    print("Deletion cancelled.")
                    break
            elif response in ['e', 'edit']:
                # Import the edit function
                from templates.rights_templates import edit_rights_statement
                edit_rights_statement(rights)
                break
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record


def generate_change_summary(original_record, updated_record):
    """Generate a brief summary of changes made to the record (under 500 characters)"""
    changes = []
    
    # Compare key fields
    if original_record.get('title') != updated_record.get('title'):
        changes.append("title")
    
    if original_record.get('finding_aid_title') != updated_record.get('finding_aid_title'):
        changes.append("finding aid title")
    
    if original_record.get('finding_aid_filing_title') != updated_record.get('finding_aid_filing_title'):
        changes.append("filing title")
    
    # Compare notes count and types
    original_notes = original_record.get('notes', [])
    updated_notes = updated_record.get('notes', [])
    original_note_types = set(n.get('type') for n in original_notes if n.get('type'))
    updated_note_types = set(n.get('type') for n in updated_notes if n.get('type'))
    if original_note_types != updated_note_types or len(original_notes) != len(updated_notes):
        changes.append("notes")
    
    # Compare subjects
    original_subjects = original_record.get('subjects', [])
    updated_subjects = updated_record.get('subjects', [])
    if len(original_subjects) != len(updated_subjects):
        changes.append("subjects")
    
    # Compare agents
    original_agents = original_record.get('linked_agents', [])
    updated_agents = updated_record.get('linked_agents', [])
    if len(original_agents) != len(updated_agents):
        changes.append("agents")
    
    # Compare dates
    original_dates = original_record.get('dates', [])
    updated_dates = updated_record.get('dates', [])
    if len(original_dates) != len(updated_dates):
        changes.append("dates")
    
    # Compare instances
    original_instances = original_record.get('instances', [])
    updated_instances = updated_record.get('instances', [])
    if len(original_instances) != len(updated_instances):
        changes.append("instances")
    
    # Compare extent
    original_extents = original_record.get('extents', [])
    updated_extents = updated_record.get('extents', [])
    if len(original_extents) != len(updated_extents):
        changes.append("extent")
    
    # Compare finding aid status
    if original_record.get('finding_aid_status') != updated_record.get('finding_aid_status'):
        changes.append("finding aid status")
    
    # Compare EAD ID
    if original_record.get('ead_id') != updated_record.get('ead_id'):
        changes.append("EAD ID")
    
    # Compare language/script
    original_lang = original_record.get('language', '')
    updated_lang = updated_record.get('language', '')
    if original_lang != updated_lang:
        changes.append("language")
    
    # Compare repository processing note
    if original_record.get('repository_processing_note') != updated_record.get('repository_processing_note'):
        changes.append("repository processing note")
    
    # Compare rights statements
    original_rights = original_record.get('rights_statements', [])
    updated_rights = updated_record.get('rights_statements', [])
    if len(original_rights) != len(updated_rights):
        changes.append("rights statements")
    
    # Generate summary
    tool_ref = "scua_brief_aspace_publisher"
    if not changes:
        summary = f"Record reviewed using {tool_ref} - no changes made"
    else:
        # Create a concise summary
        if len(changes) <= 3:
            changes_str = ", ".join(changes)
            summary = f"Updated {changes_str} using {tool_ref}"
        else:
            summary = f"Updated {len(changes)} fields ({', '.join(changes[:3])}, and more) using {tool_ref}"
    
    # Ensure it's under 500 characters (leave room for potential GitHub URL if needed)
    max_length = 500
    if len(summary) > max_length:
        summary = summary[:max_length-3] + "..."
    
    return summary


def save_record_changes(record, resource_id, session_info):
    """Save the updated record back to ArchivesSpace"""
    from core.aspace_client import ensure_valid_session
    
    # Check and ensure valid session before saving
    success, error = ensure_valid_session()
    if not success:
        print(f"\n✗ Cannot save record: {error}")
        print("Your edits have been saved to a progress file and can be restored.")
        return False
    
    try:
        url = f"{session_info['base_url']}/repositories/2/resources/{resource_id}"
        
        # Get current session
        with open('./login_materials/current_sess.txt', 'r') as s:
            cur_session = s.read().strip()
        
        headers = {
            'X-ArchivesSpace-Session': cur_session,
            'Content-Type': 'application/json'
        }
        
        # Clean up any malformed notes before saving
        record = clean_malformed_notes(record)
        
        # Prepare the payload (remove some fields that shouldn't be updated)
        payload = record.copy()
        
        # Remove fields that shouldn't be updated
        fields_to_remove = ['uri', 'created_by', 'last_modified_by', 'create_time', 'system_mtime', 'user_mtime']
        for field in fields_to_remove:
            payload.pop(field, None)
        
        import requests
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            return True
        elif response.status_code in [401, 403]:
            # Session expired during the request
            print(f"\n⚠️  Session expired during save. Attempting to re-authenticate...")
            success, error = ensure_valid_session()
            if success:
                # Retry the save with new session
                with open('./login_materials/current_sess.txt', 'r') as s:
                    cur_session = s.read().strip()
                headers['X-ArchivesSpace-Session'] = cur_session
                response = requests.post(url, headers=headers, json=payload)
                if response.status_code == 200:
                    print("✓ Successfully saved after re-authentication")
                    return True
            print(f"Error saving record: {response.status_code} - {response.text}")
            print("Your edits have been saved to a progress file and can be restored.")
            return False
        else:
            print(f"Error saving record: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Error saving record: {str(e)}")
        return False


def resource_update():
    """Main workflow function for processing a resource record"""
    print("ArchivesSpace Resource Publisher")
    print("="*40)
    
    # Initialize logging
    logger = create_processing_logger()
    log_summary = logger.get_log_summary()
    if log_summary["file_exists"]:
        print(f"📊 Log file contains {log_summary['total_records']} previous records")
    
    # Initialize ARK manager
    ark_manager = create_ark_manager()
    ark_count = ark_manager.get_ark_count()
    if ark_count > 0:
        print(f"📋 {ark_count} ARK IDs available for assignment")
    
    # Check Annif availability if annif mode is enabled for subjects or agents
    subject_processor_mode = os.getenv('SUBJECT_PROCESSOR_MODE', 'dictionary').lower()
    agent_processor_mode = os.getenv('AGENT_PROCESSOR_MODE', 'standard').lower()
    
    # Support both 'annif' and legacy 'mllm' for backward compatibility
    if subject_processor_mode in ['annif', 'mllm'] or agent_processor_mode in ['annif', 'mllm']:
        print("\nChecking Annif integration status...")
        if check_annif_available():
            print("✓ Annif integration is available and running")
            if subject_processor_mode in ['annif', 'mllm']:
                print("   - Subject analysis: Annif mode enabled")
            if agent_processor_mode in ['annif', 'mllm']:
                print("   - Agent analysis: Annif mode enabled")
        else:
            print("⚠️  Annif integration is not available")
            if subject_processor_mode in ['annif', 'mllm']:
                print("   The tool will fall back to dictionary mode for subject analysis")
            if agent_processor_mode in ['annif', 'mllm']:
                print("   The tool will fall back to standard mode for agent analysis")
            print("   See docs/GETTING_STARTED_WITH_ANNIF.md for setup instructions")
    
    # Login to ArchivesSpace
    print("\nLogging into ArchivesSpace...")
    login = aspace_login()
    if login[0] == 0:
        print("\n\033[31mError: Could not log into ArchivesSpace\033[0m")
        print(f"Error message: {login[1]}")
        print("Please check your internet connection and credentials.")
        return
    
    print("✓ Successfully logged into ArchivesSpace")
    
    # Get resource ID from user
    while True:
        resource_id = input("\nEnter the resource ID you want to process: ").strip()
        if resource_id:
            break
        print("Resource ID cannot be empty. Please try again.")
    
    # Check for saved progress
    saved_progress = load_progress(resource_id)
    if saved_progress:
        print("\n" + "="*60)
        print("SAVED PROGRESS FOUND")
        print("="*60)
        print(f"Found saved progress from: {saved_progress.get('saved_at', 'unknown time')}")
        if saved_progress.get('step_name'):
            print(f"Last step completed: {saved_progress['step_name']}")
        
        restore = input("\nWould you like to restore your saved progress? (y/n): ").lower().strip()
        if restore in ['y', 'yes']:
            record = saved_progress['record']
            print("✓ Restored saved progress")
            print("You can continue from where you left off.")
        else:
            print("Starting fresh (saved progress will be overwritten as you make changes)")
            saved_progress = None
            # Continue to retrieve record normally
            record = None
    else:
        record = None
    
    # If we don't have a record yet, retrieve it
    if record is None:
        # Check if the record has attached archival objects
        print(f"\nChecking resource {resource_id}...")
        try:
            tree_info = objRec(f"/repositories/2/resources/{resource_id}/tree/root", login)
            if tree_info.get("child_count", 0) != 0:
                print(f"⚠️  Resource {resource_id} has attached archival objects.")
                print("This tool is designed for collection-level records only.")
                response = input("Do you want to continue anyway? (y/n): ").lower().strip()
                if response not in ['y', 'yes']:
                    print("Operation cancelled.")
                    return
        except Exception as e:
            print(f"Warning: Could not check tree structure: {str(e)}")
        
        # Retrieve the resource record
        try:
            record = objRec(f"/repositories/2/resources/{resource_id}", login)
            print("✓ Successfully retrieved resource record")
        except Exception as e:
            print(f"✗ Error retrieving resource record: {str(e)}")
            return
    
    # Display collection information
    display_collection_info(record)
    
    # Store original record for change tracking
    original_record = copy.deepcopy(record)
    
    # Check publish status
    if check_publish_status(record):
        print("\n⚠️  This record is already published.")
        response = input("Do you want to continue processing anyway? (y/n): ").lower().strip()
        if response not in ['y', 'yes']:
            print("Operation cancelled.")
            return
    
    # Start processing the record
    print("\nStarting record processing...")

    annif_subject_uris = []
    annif_agent_uris = []

    processors = [
        {"key": "title", "label": "TITLE REVIEW", "run": lambda r: (check_and_update_title(r), None)},
        {"key": "call_number", "label": "CALL NUMBER REVIEW", "run": lambda r: (check_and_update_call_number(r), None)},
        {"key": "extent", "label": "EXTENT REVIEW", "run": lambda r: (check_and_update_extent(r), None)},
        {"key": "notes", "label": "NOTES REVIEW", "run": lambda r: (check_and_update_notes(r), None)},
        {"key": "subjects", "label": "SUBJECTS REVIEW", "run": lambda r: check_and_update_subjects(r, login)},
        {"key": "agents", "label": "AGENTS REVIEW", "run": lambda r: check_and_update_agents(r, login)},
        {"key": "instances", "label": "INSTANCES REVIEW", "run": lambda r: (check_and_update_instances(r, login), None)},
        {"key": "dates", "label": "DATES REVIEW", "run": lambda r: (check_and_update_dates(r), None)},
        {"key": "language_script", "label": "LANGUAGE/SCRIPT REVIEW", "run": lambda r: (check_and_update_language_script(r), None)},
        {"key": "repository_processing_note", "label": "REPOSITORY PROCESSING NOTE REVIEW", "run": lambda r: (check_and_update_repository_processing_note(r), None)},
        {"key": "finding_aid_status", "label": "FINDING AID STATUS REVIEW", "run": lambda r: (check_and_update_finding_aid_status(r), None)},
        {"key": "rights_statements", "label": "RIGHTS STATEMENTS REVIEW", "run": lambda r: (check_and_update_rights_statements(r), None)},
        {"key": "ead_id", "label": "EAD ID REVIEW", "run": lambda r: (check_and_update_ead_id(r), None)},
    ]

    selected = _prompt_processor_selection(processors)
    for i, p in enumerate(processors, 1):
        if i not in selected:
            continue

        result = p["run"](record)
        if isinstance(result, tuple) and len(result) == 2:
            record, maybe_uris = result
        else:
            record, maybe_uris = result, None

        if p["key"] == "subjects" and maybe_uris:
            annif_subject_uris = list(maybe_uris)
        elif p["key"] == "agents" and maybe_uris:
            annif_agent_uris = list(maybe_uris)

        save_progress(resource_id, record, p["key"])

    # Prepare Annif URIs for event creation (but don't create event yet to avoid lock_version conflicts)
    # Convert full URIs to ref format (e.g., https://.../subjects/123 -> /subjects/123)
    all_annif_uris = (annif_subject_uris or []) + (annif_agent_uris or [])
    annif_ref_uris = []
    if all_annif_uris:
        for uri in all_annif_uris:
            if not uri:
                continue
            # If it's already a path (starts with /), use as-is
            if uri.startswith('/'):
                annif_ref_uris.append(uri)
            # If it's a full URL, extract the path portion
            elif '://' in uri:
                parts = uri.split('://', 1)
                if len(parts) == 2:
                    path_part = parts[1].split('/', 1)
                    if len(path_part) == 2:
                        annif_ref_uris.append('/' + path_part[1])
                    else:
                        annif_ref_uris.append(uri)  # Fallback to original
                else:
                    annif_ref_uris.append(uri)
            else:
                annif_ref_uris.append(uri)  # Use as-is if format is unknown
    
    # Ask if user wants to save changes
    print("\n" + "-"*50)
    print("SAVE CHANGES")
    print("-"*50)
    
    # Show summary of changes
    print("Summary of changes:")
    print(f"  - Title: {record.get('title', 'No title')}")
    print(f"  - Finding aid title: {record.get('finding_aid_title', 'No finding aid title')}")
    print(f"  - Finding aid filing title: {record.get('finding_aid_filing_title', 'No filing title')}")
    
    while True:
        save_response = input("\nDo you want to save these changes to ArchivesSpace? (y/n): ").lower().strip()
        
        if save_response in ['y', 'yes']:
            # Prepare session info for saving
            _base = (os.getenv('AS_BASE_URL') or '').strip().rstrip('/')
            if not _base:
                print('\nError: AS_BASE_URL is not set in your environment or .env file.')
                continue
            session_info = {'base_url': _base}
            
            # Check if we need to handle ARK rollback
            ead_location = record.get('ead_location', '')
            ark_id_to_rollback = None
            if ead_location and 'ark:/' in ead_location:
                # Extract ARK ID from ead_location
                ark_part = ead_location.split('ark:/')[-1]
                if ark_part:
                    ark_id_to_rollback = ark_part
            
            if save_record_changes(record, resource_id, session_info):
                print("\n✓ Changes saved successfully!")
                
                # Clear progress backup since we've successfully saved
                clear_progress(resource_id)
                print("✓ Progress backup cleared")
                
                # Create AI Subjects Agents event if any were added via Annif
                # Do this AFTER saving to avoid lock_version conflicts
                if annif_ref_uris:
                    print("\nCreating AI Subjects Agents event...")
                    event_creator = EventCreator()
                    if event_creator.create_ai_subjects_agents_event(resource_id, annif_ref_uris):
                        print("✓ AI Subjects Agents event created")
                    else:
                        print("⚠️  Failed to create AI Subjects Agents event")
                
                # Ask about publishing
                publish_response = input("Do you want to publish this record now? (y/n): ").lower().strip()
                if publish_response in ['y', 'yes']:
                    # Retrieve the updated record to get the new lock_version
                    print("Retrieving updated record for publishing...")
                    try:
                        updated_record = objRec(f"/repositories/2/resources/{resource_id}", login)
                        
                        # Update finding aid fields for publishing
                        print("Updating finding aid fields for publishing...")
                        updated_record = update_publishing_fields(updated_record)
                        
                        updated_record["publish"] = True
                        if save_record_changes(updated_record, resource_id, session_info):
                            print("✓ Record published successfully!")
                            
                            # Clear progress backup after successful publish
                            clear_progress(resource_id)
                            
                            # Create scripted revision event
                            print("\nCreating scripted revision event...")
                            change_summary = generate_change_summary(original_record, updated_record)
                            event_creator = EventCreator()
                            if event_creator.create_scripted_revision_event(resource_id, change_summary):
                                print("✓ Scripted revision event created")
                            else:
                                print("⚠️  Failed to create scripted revision event")
                            
                            # Offer external publishing if enabled
                            if os.getenv('AS_PUB_AUTH_URL'):
                                archives_west_success, marc_success = check_and_update_external_publishing(resource_id)
                                # Create events for successful external publishing operations
                                handle_external_publishing_events(resource_id, archives_west_success, marc_success)
                            
                            # Offer inventory sync tools
                            check_and_update_inventory_sync(resource_id, login)
                        else:
                            print("✗ Failed to publish record")
                            # Rollback ARK if publishing failed
                            if ark_id_to_rollback:
                                print(f"Rolling back ARK ID {ark_id_to_rollback}...")
                                ark_manager.return_ark(ark_id_to_rollback)
                    except Exception as e:
                        print(f"✗ Error retrieving updated record: {str(e)}")
                        print("✗ Failed to publish record")
                        # Rollback ARK if publishing failed
                        if ark_id_to_rollback:
                            print(f"Rolling back ARK ID {ark_id_to_rollback}...")
                            ark_manager.return_ark(ark_id_to_rollback)
            else:
                print("✗ Failed to save changes")
                print("⚠️  Your edits have been saved to a progress file.")
                print(f"   You can restore them by running the tool again with resource ID: {resource_id}")
                # Rollback ARK if save failed
                if ark_id_to_rollback:
                    print(f"Rolling back ARK ID {ark_id_to_rollback}...")
                    ark_manager.return_ark(ark_id_to_rollback)
            break
        elif save_response in ['n', 'no']:
            print("Changes not saved.")
            break
        else:
            print("Please enter 'y' for yes or 'n' for no.")
    
    # Log the processing activity
    print("\n" + "-"*50)
    print("LOGGING PROCESSING ACTIVITY")
    print("-"*50)
    logger.log_processing(record)
    
    print("\nProcessing complete!")


def main():
    """Main function with session loop"""
    print("ArchivesSpace Resource Publisher")
    print("="*40)
    
    while True:
        try:
            resource_update()
            
            # Ask if user wants to process another collection
            print("\n" + "="*60)
            continue_processing = input("Would you like to process another collection? (y/n): ").lower().strip()
            
            if continue_processing not in ['y', 'yes']:
                print("\nThank you for using the ArchivesSpace Resource Publisher!")
                break
            else:
                print("\n" + "="*60)
                print("Starting new collection processing...")
                print("="*60)
                
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            break
        except Exception as e:
            print(f"\nAn unexpected error occurred: {str(e)}")
            retry = input("Would you like to try again? (y/n): ").lower().strip()
            if retry not in ['y', 'yes']:
                break


if __name__ == "__main__":
    main()
