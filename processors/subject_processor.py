"""
Subject Processor Module

This module handles the review and updating of subject records in ArchivesSpace resources.
Subjects represent topics, names, and geographic locations associated with collections.

This module supports two modes:
1. Dictionary-based: Uses a CSV dictionary of predefined subjects (default)
2. Annif-based: Uses Annif to analyze records and suggest subjects

Switch between modes using the SUBJECT_PROCESSOR_MODE environment variable:
- Set to 'annif' to use the Annif-based approach
- Set to 'dictionary' or leave unset to use the dictionary-based approach
"""

import csv
import os
import sys
from difflib import SequenceMatcher
from core.aspace_client import objRec
from processors.annif_client import (
    check_annif_available,
    suggest_subjects,
    get_project_info,
    get_subject_mode,
    get_genre_form_subject_project,
    get_topical_subject_project,
    get_max_suggestions_unified,
    get_max_suggestions_genre_form,
    get_max_suggestions_topical
)


def load_subject_dictionary():
    """Load the subject dictionary from CSV file"""
    csv_path = 'samples/subject_dictionary.csv'
    if not os.path.exists(csv_path):
        print("⚠️  Warning: subject_dictionary.csv file not found")
        return []
    
    try:
        subjects = []
        with open(csv_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get('title') and row.get('uri'):  # Skip empty rows
                    subjects.append({
                        'title': row['title'],
                        'source': row.get('source', ''),
                        'first_term_type': row.get('first_term_type', ''),
                        'uri': row['uri'],
                        'audit_info': row.get('audit_info', '')
                    })
        return subjects
    except Exception as e:
        print(f"⚠️  Error reading subject_dictionary.csv: {str(e)}")
        return []


def display_subject_dictionary():
    """Display the subject dictionary in a numbered list"""
    subjects = load_subject_dictionary()
    if not subjects:
        print("No subjects available in dictionary.")
        return []
    
    print("\n" + "="*80)
    print("AVAILABLE SUBJECTS")
    print("="*80)
    
    for i, subject in enumerate(subjects, 1):
        title = subject['title']
        source = subject['source']
        term_type = subject['first_term_type']
        uri = subject['uri']
        
        # Format the display line
        display_line = f"{i:2d}. {title}"
        if source:
            display_line += f" ({source})"
        if term_type:
            display_line += f" [{term_type}]"
        
        print(display_line)
    
    print("="*80)
    print(f"Total subjects available: {len(subjects)}")
    return subjects


def select_subjects_from_dictionary():
    """Allow user to select subjects from the dictionary by number"""
    subjects = display_subject_dictionary()
    if not subjects:
        return []
    
    print("\nSelect subjects to add to the record:")
    print("Enter numbers separated by commas (e.g., 1,3,5) or press Enter to skip:")
    
    while True:
        selection = input("Selection: ").strip()
        if not selection:
            print("No subjects selected.")
            return []
        
        try:
            # Parse the comma-separated numbers
            numbers = [int(x.strip()) for x in selection.split(',')]
            
            # Validate numbers
            invalid_numbers = [n for n in numbers if n < 1 or n > len(subjects)]
            if invalid_numbers:
                print(f"⚠️  Invalid numbers: {invalid_numbers}. Please enter numbers between 1 and {len(subjects)}.")
                continue
            
            # Get selected subjects
            selected_subjects = []
            for num in numbers:
                subject = subjects[num - 1]  # Convert to 0-based index
                selected_subjects.append({
                    "ref": subject['uri']
                })
                print(f"✓ Selected: {subject['title']}")
            
            return selected_subjects
            
        except ValueError:
            print("⚠️  Invalid input. Please enter numbers separated by commas (e.g., 1,3,5).")
        except Exception as e:
            print(f"⚠️  Error processing selection: {str(e)}")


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


def _get_processor_mode():
    """Get the subject processor mode from environment variable"""
    mode = os.getenv('SUBJECT_PROCESSOR_MODE', 'dictionary').lower()
    # Support both 'annif' and legacy 'mllm' for backward compatibility
    if mode in ['annif', 'mllm']:
        return 'annif'
    return 'dictionary' if mode == 'dictionary' else 'dictionary'


def _normalize_uri_for_comparison(uri):
    """
    Normalize a URI for comparison by extracting the path portion.
    
    ArchivesSpace refs are like: /subjects/746
    Annif URIs are like: https://findingaids.example.edu/subjects/746
    
    This function extracts the path portion from both formats for comparison.
    """
    if not uri:
        return ""
    
    # If it's already a path (starts with /), return as-is
    if uri.startswith('/'):
        return uri
    
    # If it's a full URL, extract the path portion
    # Handle both http:// and https://
    if '://' in uri:
        # Find the path after the domain
        parts = uri.split('://', 1)
        if len(parts) == 2:
            path_part = parts[1].split('/', 1)
            if len(path_part) == 2:
                return '/' + path_part[1]
            # If no path after domain, return empty
            return ""
    
    # If it doesn't match expected formats, return as-is
    return uri


def _normalize_label_for_comparison(label):
    """
    Normalize a label for comparison by lowercasing and stripping whitespace.
    """
    if not label:
        return ""
    return label.lower().strip()


def _are_labels_similar(label1, label2, similarity_threshold=0.85):
    """
    Check if two labels are very similar using sequence matching.
    
    Args:
        label1: First label to compare
        label2: Second label to compare
        similarity_threshold: Minimum similarity ratio (0.0-1.0) to consider similar (default: 0.85)
    
    Returns:
        True if labels are similar enough to be considered duplicates
    """
    if not label1 or not label2:
        return False
    
    norm1 = _normalize_label_for_comparison(label1)
    norm2 = _normalize_label_for_comparison(label2)
    
    # Exact match after normalization
    if norm1 == norm2:
        return True
    
    # Check if one contains the other (for cases like "History" vs "History -- United States")
    if norm1 in norm2 or norm2 in norm1:
        # Only consider it similar if the shorter one is at least 60% of the longer one
        shorter = min(len(norm1), len(norm2))
        longer = max(len(norm1), len(norm2))
        if shorter / longer >= 0.6:
            return True
    
    # Use sequence matcher for fuzzy similarity
    similarity = SequenceMatcher(None, norm1, norm2).ratio()
    return similarity >= similarity_threshold


def _deduplicate_suggestions(suggestions, similarity_threshold=0.85):
    """
    Remove duplicate and very similar suggestions, keeping the one with highest confidence.
    
    Args:
        suggestions: List of suggestion dictionaries with 'label', 'uri', and 'score' keys
        similarity_threshold: Minimum similarity ratio to consider duplicates (default: 0.85)
    
    Returns:
        Deduplicated list of suggestions, sorted by confidence score (highest first)
    """
    if not suggestions:
        return []
    
    # First, remove exact URI duplicates (keep highest score)
    uri_map = {}
    for suggestion in suggestions:
        uri = suggestion.get('uri', '')
        if uri:
            normalized_uri = _normalize_uri_for_comparison(uri)
            if normalized_uri not in uri_map:
                uri_map[normalized_uri] = suggestion
            else:
                # Keep the one with higher score
                if suggestion.get('score', 0.0) > uri_map[normalized_uri].get('score', 0.0):
                    uri_map[normalized_uri] = suggestion
    
    # Convert back to list
    unique_by_uri = list(uri_map.values())
    
    # Now remove similar labels (keep highest score)
    deduplicated = []
    seen_labels = []
    
    # Sort by score (highest first) so we keep the best matches
    sorted_suggestions = sorted(unique_by_uri, key=lambda x: x.get('score', 0.0), reverse=True)
    
    for suggestion in sorted_suggestions:
        label = suggestion.get('label', '')
        if not label:
            continue
        
        # Check if this label is similar to any we've already seen
        is_duplicate = False
        for seen_label in seen_labels:
            if _are_labels_similar(label, seen_label, similarity_threshold):
                is_duplicate = True
                break
        
        if not is_duplicate:
            deduplicated.append(suggestion)
            seen_labels.append(label)
    
    return deduplicated


def _check_and_update_subjects_dictionary(record, login):
    """Dictionary-based subjects checking and updating (original implementation)"""
    subjects = record.get("subjects", [])
    
    print("\n" + "-"*50)
    print("SUBJECTS REVIEW (Dictionary Mode)")
    print("-"*50)
    
    if not subjects:
        print("No subjects found in this record.")
        # Still offer to add subjects from dictionary even if none exist
        print("\n" + "-"*50)
        print("ADD SUBJECTS FROM DICTIONARY")
        print("-"*50)
        
        add_subjects = input("Would you like to add subjects from the dictionary? (y/n): ").lower().strip()
        if add_subjects in ['y', 'yes']:
            selected_subjects = select_subjects_from_dictionary()
            if selected_subjects:
                # Add selected subjects to the record
                if "subjects" not in record:
                    record["subjects"] = []
                record["subjects"].extend(selected_subjects)
                print(f"✓ Added {len(selected_subjects)} subject(s) to the record")
            else:
                print("No subjects were added.")
        else:
            print("No subjects added from dictionary.")
        
        return record
    
    print(f"Found {len(subjects)} subject(s) in this record:")
    
    for i, subject_ref in enumerate(subjects, 1):
        print(f"\n--- Subject {i} ---")
        
        try:
            # Retrieve the full subject record
            subject_record = objRec(subject_ref["ref"], login)
            print(format_subject_display(subject_record))
            
            while True:
                response = input(f"\nKeep subject {i}? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    print(f"✓ Subject {i} confirmed as correct")
                    break
                elif response in ['n', 'no']:
                    confirm_delete = input(f"Are you sure you want to remove subject {i}? (y/n): ").lower().strip()
                    if confirm_delete in ['y', 'yes']:
                        del subjects[i-1]
                        print(f"✓ Removed subject {i}")
                        break
                    else:
                        print("Deletion cancelled.")
                        break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
                    
        except Exception as e:
            print(f"Error retrieving subject record: {str(e)}")
            print("Subject reference: " + subject_ref.get("ref", "No ref found"))
            
            while True:
                response = input(f"\nKeep subject {i}? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    print(f"✓ Subject {i} kept (despite retrieval error)")
                    break
                elif response in ['n', 'no']:
                    confirm_delete = input(f"Are you sure you want to remove subject {i}? (y/n): ").lower().strip()
                    if confirm_delete in ['y', 'yes']:
                        del subjects[i-1]
                        print(f"✓ Removed subject {i}")
                        break
                    else:
                        print("Deletion cancelled.")
                        break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
    
    # After reviewing existing subjects, offer to add new ones from dictionary
    print("\n" + "-"*50)
    print("ADD SUBJECTS FROM DICTIONARY")
    print("-"*50)
    
    add_subjects = input("Would you like to add subjects from the dictionary? (y/n): ").lower().strip()
    if add_subjects in ['y', 'yes']:
        selected_subjects = select_subjects_from_dictionary()
        if selected_subjects:
            # Add selected subjects to the record
            if "subjects" not in record:
                record["subjects"] = []
            record["subjects"].extend(selected_subjects)
            print(f"✓ Added {len(selected_subjects)} subject(s) to the record")
        else:
            print("No subjects were added.")
    else:
        print("No subjects added from dictionary.")
    
    return record


def _check_and_update_subjects_mllm(record, login):
    """
    MLLM-based subjects checking and updating (experimental)
    
    This function uses Annif (running in Docker) to analyze the record
    and suggest appropriate subjects using the SCUA MLLM project.
    
    Returns:
        tuple: (updated_record, annif_added_uris) where annif_added_uris is a list of URIs added via Annif
    """
    subjects = record.get("subjects", [])
    annif_added_uris = []  # Track subjects added via Annif
    
    print("\n" + "-"*50)
    print("SUBJECTS REVIEW (Annif Mode)")
    print("-"*50)
    
    # Check if Annif service is available
    if not check_annif_available():
        print("⚠️  Annif service is not available.")
        print("Please ensure:")
        print("  1. Docker is running")
        print("  2. Annif container is started")
        print("  3. Annif web service is running (annif run --host 0.0.0.0)")
        print("\nFalling back to dictionary mode...")
        return _check_and_update_subjects_dictionary(record, login)
    
    # Review existing subjects first
    if subjects:
        print(f"Found {len(subjects)} existing subject(s) in this record:")
        
        for i, subject_ref in enumerate(subjects, 1):
            print(f"\n--- Subject {i} ---")
            
            try:
                # Retrieve the full subject record
                subject_record = objRec(subject_ref["ref"], login)
                print(format_subject_display(subject_record))
                
                while True:
                    response = input(f"\nKeep subject {i}? (y/n): ").lower().strip()
                    if response in ['y', 'yes']:
                        print(f"✓ Subject {i} confirmed as correct")
                        break
                    elif response in ['n', 'no']:
                        confirm_delete = input(f"Are you sure you want to remove subject {i}? (y/n): ").lower().strip()
                        if confirm_delete in ['y', 'yes']:
                            del subjects[i-1]
                            print(f"✓ Removed subject {i}")
                            break
                        else:
                            print("Deletion cancelled.")
                            break
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
                        
            except Exception as e:
                print(f"Error retrieving subject record: {str(e)}")
                print("Subject reference: " + subject_ref.get("ref", "No ref found"))
                
                while True:
                    response = input(f"\nKeep subject {i}? (y/n): ").lower().strip()
                    if response in ['y', 'yes']:
                        print(f"✓ Subject {i} kept (despite retrieval error)")
                        break
                    elif response in ['n', 'no']:
                        confirm_delete = input(f"Are you sure you want to remove subject {i}? (y/n): ").lower().strip()
                        if confirm_delete in ['y', 'yes']:
                            del subjects[i-1]
                            print(f"✓ Removed subject {i}")
                            break
                        else:
                            print("Deletion cancelled.")
                            break
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
    
    # Offer MLLM-based subject analysis
    print("\n" + "-"*50)
    print("ANNIF MLLM SUBJECT ANALYSIS")
    print("-"*50)
    
    use_mllm = input("Would you like to get subject suggestions from Annif? (y/n): ").lower().strip()
    
    if use_mllm in ['y', 'yes']:
        print("\n" + "="*50)
        print("ANALYZING WITH ANNIF MLLM")
        print("="*50)
        
        # Extract relevant information from the record for analysis
        title = record.get("title", "")
        finding_aid_title = record.get("finding_aid_title", "")
        
        # Get dates for context
        dates_info = []
        for date_obj in record.get("dates", []):
            expression = date_obj.get("expression", "")
            begin = date_obj.get("begin", "")
            end = date_obj.get("end", "")
            label = date_obj.get("label", "")
            
            # Format date information
            if expression:
                date_str = expression
            elif begin and end:
                date_str = f"{begin}-{end}"
            elif begin:
                date_str = begin
            elif end:
                date_str = end
            else:
                continue  # Skip dates with no information
            
            # Add label context if available
            if label:
                date_str = f"{date_str} ({label})"
            
            dates_info.append(date_str)
        
        # Get notes content for context - only abstract, bioghist, and scopecontent
        # Note: This includes any notes that were added/updated during the notes review step
        # (which runs before subjects in the main workflow)
        allowed_note_types = ['abstract', 'bioghist', 'scopecontent']
        notes_content = []
        for note in record.get("notes", []):
            note_type = note.get("type", "")
            if note_type not in allowed_note_types:
                continue
            
            if note.get("jsonmodel_type") == "note_singlepart":
                # Abstract notes are typically singlepart
                content = note.get("content", [])
                if isinstance(content, list):
                    notes_content.extend([str(c) for c in content if c])
                elif isinstance(content, str):
                    notes_content.append(content)
            elif note.get("jsonmodel_type") == "note_multipart":
                # Bioghist and scopecontent notes are typically multipart
                for subnote in note.get("subnotes", []):
                    subnote_content = subnote.get("content", "")
                    if subnote_content:
                        notes_content.append(str(subnote_content))
        
        # Combine context for Annif analysis
        # Annif works best with plain text, so we'll combine title, dates, and notes
        analysis_text_parts = []
        if title:
            analysis_text_parts.append(title)
        if finding_aid_title and finding_aid_title != title:
            analysis_text_parts.append(finding_aid_title)
        if dates_info:
            # Add dates as a formatted string
            dates_text = "Dates: " + ", ".join(dates_info)
            analysis_text_parts.append(dates_text)
        if notes_content:
            # Include all notes without truncation
            for note_text in notes_content:
                analysis_text_parts.append(note_text)
        
        analysis_text = " ".join(analysis_text_parts)
        
        if not analysis_text.strip():
            print("⚠️  No text content found in record for analysis.")
            print("Falling back to dictionary mode...")
            return _check_and_update_subjects_dictionary(record, login)
        
        print(f"\nAnalyzing record context...")
        print(f"Title: {title}")
        if dates_info:
            print(f"Dates: {', '.join(dates_info)}")
        if notes_content:
            print(f"Found {len(notes_content)} note section(s) for context (abstract, bioghist, scopecontent only)")
        print(f"Total text length: {len(analysis_text)} characters")
        
        try:
            # Check if we're using split mode (genre/form + topical) or unified mode
            subject_mode = get_subject_mode()
            
            if subject_mode == 'split':
                # Split mode: Get suggestions from both genre/form and topical projects
                print("\nCalling Annif API (Split Mode)...")
                print("Getting suggestions from genre/form and topical subject projects...")
                
                genre_form_project = get_genre_form_subject_project()
                topical_project = get_topical_subject_project()
                
                # Get genre/form suggestions
                # Request more to account for deduplication
                genre_form_suggestions = []
                try:
                    genre_form_suggestions = suggest_subjects(analysis_text, project_id=genre_form_project, limit=get_max_suggestions_genre_form())
                    print(f"✓ Received {len(genre_form_suggestions)} genre/form suggestion(s)")
                except Exception as e:
                    print(f"⚠️  Error getting genre/form suggestions: {str(e)}")
                
                # Get topical suggestions
                # Request more to account for deduplication (topical subjects tend to have more duplicates)
                topical_suggestions = []
                try:
                    topical_suggestions = suggest_subjects(analysis_text, project_id=topical_project, limit=get_max_suggestions_topical())
                    print(f"✓ Received {len(topical_suggestions)} topical suggestion(s)")
                except Exception as e:
                    print(f"⚠️  Error getting topical suggestions: {str(e)}")
                
                if not genre_form_suggestions and not topical_suggestions:
                    print("⚠️  No subject suggestions returned from Annif.")
                    print("Falling back to dictionary mode...")
                    return _check_and_update_subjects_dictionary(record, login)
                
                # Filter out suggestions that are already linked to the resource
                existing_subject_refs = {
                    _normalize_uri_for_comparison(subject_ref.get("ref", ""))
                    for subject_ref in subjects
                }
                
                # Filter both sets (remove already linked)
                filtered_genre_form = [
                    suggestion for suggestion in genre_form_suggestions
                    if _normalize_uri_for_comparison(suggestion.get('uri', '')) not in existing_subject_refs
                ]
                filtered_topical = [
                    suggestion for suggestion in topical_suggestions
                    if _normalize_uri_for_comparison(suggestion.get('uri', '')) not in existing_subject_refs
                ]
                
                # Deduplicate suggestions (especially important for topical subjects)
                if len(filtered_topical) > 0:
                    original_topical_count = len(filtered_topical)
                    filtered_topical = _deduplicate_suggestions(filtered_topical, similarity_threshold=0.85)
                    if len(filtered_topical) < original_topical_count:
                        dedup_count = original_topical_count - len(filtered_topical)
                        print(f"ℹ️  Removed {dedup_count} duplicate/similar topical suggestion(s)")
                
                if len(filtered_genre_form) > 0:
                    original_genre_form_count = len(filtered_genre_form)
                    filtered_genre_form = _deduplicate_suggestions(filtered_genre_form, similarity_threshold=0.85)
                    if len(filtered_genre_form) < original_genre_form_count:
                        dedup_count = original_genre_form_count - len(filtered_genre_form)
                        print(f"ℹ️  Removed {dedup_count} duplicate/similar genre/form suggestion(s)")
                
                if not filtered_genre_form and not filtered_topical:
                    print("✓ All Annif suggestions are already linked to this resource.")
                    print("No new subjects to add.")
                    return record, []
                
                # Display genre/form suggestions
                selected_subjects = []
                
                if filtered_genre_form:
                    genre_form_filtered_count = len(genre_form_suggestions) - len(filtered_genre_form)
                    if genre_form_filtered_count > 0:
                        print(f"ℹ️  Filtered out {genre_form_filtered_count} genre/form suggestion(s) already linked.")
                    
                    print(f"\n{'='*50}")
                    print(f"GENRE/FORM SUBJECT SUGGESTIONS ({len(filtered_genre_form)} new)")
                    print("="*50)
                    
                    for i, suggestion in enumerate(filtered_genre_form, 1):
                        label = suggestion.get('label', 'Unknown')
                        score = suggestion.get('score', 0.0)
                        uri = suggestion.get('uri', '')
                        print(f"{i:2d}. {label} (confidence: {score:.2%})")
                        if uri:
                            print(f"     URI: {uri}")
                    
                    print("-"*50)
                    print("\nSelect genre/form suggestions to add:")
                    print("Enter numbers separated by commas (e.g., 1,3,5) or press Enter to skip:")
                    sys.stdout.flush()
                    while True:
                        try:
                            selection = input("Genre/form selection: ").strip()
                        except EOFError:
                            print("\n⚠️  End of input; skipping genre/form selection.")
                            break
                        if not selection:
                            break
                        try:
                            numbers = [int(x.strip()) for x in selection.split(',')]
                            invalid_numbers = [n for n in numbers if n < 1 or n > len(filtered_genre_form)]
                            if invalid_numbers:
                                print(f"⚠️  Invalid numbers: {invalid_numbers}. Enter numbers between 1 and {len(filtered_genre_form)}, or Enter to skip.")
                                continue
                            for num in numbers:
                                suggestion = filtered_genre_form[num - 1]
                                uri = suggestion.get('uri', '')
                                if uri:
                                    selected_subjects.append({"ref": uri})
                                    annif_added_uris.append(uri)
                                    print(f"✓ Selected: {suggestion.get('label', 'Unknown')}")
                            break
                        except ValueError:
                            print("⚠️  Invalid input. Use comma-separated numbers (e.g. 1,3) or Enter to skip.")
                
                # Display topical suggestions
                if filtered_topical:
                    topical_filtered_count = len(topical_suggestions) - len(filtered_topical)
                    if topical_filtered_count > 0:
                        print(f"ℹ️  Filtered out {topical_filtered_count} topical suggestion(s) already linked.")
                    
                    print(f"\n{'='*50}")
                    print(f"TOPICAL SUBJECT SUGGESTIONS ({len(filtered_topical)} new)")
                    print("="*50)
                    
                    for i, suggestion in enumerate(filtered_topical, 1):
                        label = suggestion.get('label', 'Unknown')
                        score = suggestion.get('score', 0.0)
                        uri = suggestion.get('uri', '')
                        print(f"{i:2d}. {label} (confidence: {score:.2%})")
                        if uri:
                            print(f"     URI: {uri}")
                    
                    print("-"*50)
                    print("\n--- Topical subjects (next step) ---")
                    print("Select topical suggestions to add:")
                    print("Enter numbers separated by commas (e.g., 1,3,5) or press Enter to skip:")
                    sys.stdout.flush()
                    while True:
                        try:
                            selection = input("Topical selection: ").strip()
                        except EOFError:
                            print("\n⚠️  End of input; skipping topical selection.")
                            break
                        if not selection:
                            break
                        try:
                            numbers = [int(x.strip()) for x in selection.split(',')]
                            invalid_numbers = [n for n in numbers if n < 1 or n > len(filtered_topical)]
                            if invalid_numbers:
                                print(f"⚠️  Invalid numbers: {invalid_numbers}. Enter numbers between 1 and {len(filtered_topical)}, or Enter to skip.")
                                continue
                            for num in numbers:
                                suggestion = filtered_topical[num - 1]
                                uri = suggestion.get('uri', '')
                                if uri:
                                    selected_subjects.append({"ref": uri})
                                    annif_added_uris.append(uri)
                                    print(f"✓ Selected: {suggestion.get('label', 'Unknown')}")
                            break
                        except ValueError:
                            print("⚠️  Invalid input. Use comma-separated numbers (e.g. 1,3) or Enter to skip.")
                
                # Add all selected subjects
                if selected_subjects:
                    if "subjects" not in record:
                        record["subjects"] = []
                    record["subjects"].extend(selected_subjects)
                    print(f"\n✓ Added {len(selected_subjects)} subject(s) to the record")
                else:
                    print("\nNo suggestions selected.")
                
            else:
                # Unified mode: Use single project (original behavior)
                print("\nCalling Annif API...")
                # Request more suggestions to account for deduplication
                suggestions = suggest_subjects(analysis_text, limit=get_max_suggestions_unified())
                
                if not suggestions:
                    print("⚠️  No subject suggestions returned from Annif.")
                    print("Falling back to dictionary mode...")
                    return _check_and_update_subjects_dictionary(record, login)
                
                # Filter out suggestions that are already linked to the resource
                existing_subject_refs = {
                    _normalize_uri_for_comparison(subject_ref.get("ref", ""))
                    for subject_ref in subjects
                }
                
                filtered_suggestions = [
                    suggestion for suggestion in suggestions
                    if _normalize_uri_for_comparison(suggestion.get('uri', '')) not in existing_subject_refs
                ]
                
                # Deduplicate suggestions
                if len(filtered_suggestions) > 0:
                    original_count = len(filtered_suggestions)
                    filtered_suggestions = _deduplicate_suggestions(filtered_suggestions, similarity_threshold=0.85)
                    if len(filtered_suggestions) < original_count:
                        dedup_count = original_count - len(filtered_suggestions)
                        print(f"ℹ️  Removed {dedup_count} duplicate/similar suggestion(s)")
                
                if not filtered_suggestions:
                    print("✓ All Annif suggestions are already linked to this resource.")
                    print("No new subjects to add.")
                    return record, []
                
                filtered_count = len(suggestions) - len(filtered_suggestions)
                if filtered_count > 0:
                    print(f"ℹ️  Filtered out {filtered_count} suggestion(s) already linked to this resource.")
                
                print(f"\n✓ Received {len(filtered_suggestions)} new subject suggestion(s) from Annif:")
                print("\n" + "-"*50)
                
                for i, suggestion in enumerate(filtered_suggestions, 1):
                    label = suggestion.get('label', 'Unknown')
                    score = suggestion.get('score', 0.0)
                    uri = suggestion.get('uri', '')
                    print(f"{i:2d}. {label} (confidence: {score:.2%})")
                    if uri:
                        print(f"     URI: {uri}")
                
                print("-"*50)
                
                print("\nSelect suggestions to add to the record:")
                print("Enter numbers separated by commas (e.g., 1,3,5) or press Enter to skip:")
                
                while True:
                    selection = input("Selection: ").strip()
                    if not selection:
                        print("No suggestions selected.")
                        break
                    
                    try:
                        numbers = [int(x.strip()) for x in selection.split(',')]
                        invalid_numbers = [n for n in numbers if n < 1 or n > len(filtered_suggestions)]
                        if invalid_numbers:
                            print(f"⚠️  Invalid numbers: {invalid_numbers}. Please enter numbers between 1 and {len(filtered_suggestions)}.")
                            continue
                        
                        selected_subjects = []
                        for num in numbers:
                            suggestion = filtered_suggestions[num - 1]
                            uri = suggestion.get('uri', '')
                            if uri:
                                selected_subjects.append({"ref": uri})
                                # Track Annif-added URI (convert full URI to ref format)
                                annif_added_uris.append(uri)
                                print(f"✓ Selected: {suggestion.get('label', 'Unknown')}")
                        
                        if selected_subjects:
                            if "subjects" not in record:
                                record["subjects"] = []
                            record["subjects"].extend(selected_subjects)
                            print(f"\n✓ Added {len(selected_subjects)} subject(s) to the record")
                        break
                        
                    except ValueError:
                        print("⚠️  Invalid input. Please enter numbers separated by commas (e.g., 1,3,5).")
                    except Exception as e:
                        print(f"⚠️  Error processing selection: {str(e)}")
                        break
        
        except Exception as e:
            print(f"\n✗ Error calling Annif API: {str(e)}")
            print("Falling back to dictionary mode...")
            return _check_and_update_subjects_dictionary(record, login), []
    
    # After MLLM analysis, also offer dictionary mode as fallback
    print("\n" + "-"*50)
    print("ADD SUBJECTS FROM DICTIONARY")
    print("-"*50)
    
    add_from_dict = input("Would you like to also add subjects from the dictionary? (y/n): ").lower().strip()
    if add_from_dict in ['y', 'yes']:
        selected_subjects = select_subjects_from_dictionary()
        if selected_subjects:
            if "subjects" not in record:
                record["subjects"] = []
            record["subjects"].extend(selected_subjects)
            print(f"✓ Added {len(selected_subjects)} subject(s) from dictionary")
    
    return record, annif_added_uris


def check_and_update_subjects(record, login):
    """
    Main entry point for subjects checking and updating.
    
    Routes to the appropriate implementation based on SUBJECT_PROCESSOR_MODE
    environment variable:
    - 'dictionary' (default): Uses CSV dictionary-based approach
    - 'annif': Uses Annif-based analysis
    
    Returns:
        tuple: (updated_record, annif_added_uris) where annif_added_uris is a list of URIs added via Annif
               (empty list if dictionary mode or no Annif additions)
    """
    mode = _get_processor_mode()
    
    if mode == 'annif':
        return _check_and_update_subjects_mllm(record, login)
    else:
        return _check_and_update_subjects_dictionary(record, login), []









