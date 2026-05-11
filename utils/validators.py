"""
Validation utilities for ArchivesSpace Resource Publisher

This module contains validation functions for various data types and formats.
"""


def validate_year_format(year_str):
    """Validate that a year string is in YYYY format"""
    if not year_str:
        return False
    if len(year_str) != 4 or not year_str.isdigit():
        return False
    year = int(year_str)
    return 1000 <= year <= 9999


def validate_date_expression(expression):
    """Validate a date expression format"""
    if not expression:
        return False
    
    # Basic validation - should contain at least one year
    import re
    year_pattern = r'\b(1[0-9]{3}|20[0-9]{2})\b'
    years = re.findall(year_pattern, expression)
    return len(years) > 0


def validate_finding_aid_status(status):
    """Validate finding aid status against controlled values"""
    valid_statuses = [
        "Preliminary description",
        "Complete description", 
        "New materials received"
    ]
    return status in valid_statuses


def validate_language_code(code):
    """Validate ISO 639-1 language code"""
    if not code:
        return False
    # Basic validation - should be 2-3 characters
    return len(code) in [2, 3] and code.isalpha()


def validate_script_code(code):
    """Validate ISO 15924 script code"""
    if not code:
        return False
    # Basic validation - should be 4 characters
    return len(code) == 4 and code.isalpha()


def validate_extent_number(number):
    """Validate extent number"""
    if not number:
        return False
    try:
        num = float(number)
        return num > 0
    except (ValueError, TypeError):
        return False


def validate_container_summary(summary):
    """Validate container summary format"""
    if not summary:
        return True  # Empty is valid
    # Basic validation - should not be too long
    return len(summary) <= 500


def validate_note_structure(note):
    """Validate that a note has the proper structure for ArchivesSpace"""
    if not isinstance(note, dict):
        return False, "Note must be a dictionary"
    
    note_type = note.get('type')
    if not note_type:
        return False, "Note must have a type"
    
    # Check for invalid note types
    valid_note_types = [
        'abstract', 'accessrestrict', 'accruals', 'acqinfo', 'altformavail', 'appraisal', 
        'arrangement', 'bioghist', 'custodhist', 'dimensions', 'fileplan', 
        'legalstatus', 'odd', 'originalsloc', 'otherfindaid', 'phystech', 
        'prefercite', 'processinfo', 'relatedmaterial', 'scopecontent', 
        'separatedmaterial', 'userestrict'
    ]
    
    if note_type not in valid_note_types:
        return False, f"Invalid note type '{note_type}'. Must be one of: {', '.join(valid_note_types)}"
    
    # Check for missing jsonmodel_type
    jsonmodel_type = note.get('jsonmodel_type')
    if not jsonmodel_type:
        return False, f"Note of type '{note_type}' is missing jsonmodel_type field"
    
    # Check if it's a multipart note
    if jsonmodel_type == 'note_multipart':
        subnotes = note.get('subnotes', [])
        if not subnotes:
            return False, f"Multipart note of type '{note_type}' must have subnotes"
        
        # Check that subnotes have content
        has_content = False
        for subnote in subnotes:
            if subnote.get('content'):
                has_content = True
                break
        
        if not has_content:
            return False, f"Note of type '{note_type}' must have content"
    
    # Check if it's a singlepart note
    elif jsonmodel_type == 'note_singlepart':
        content = note.get('content')
        if not content:
            return False, f"Singlepart note of type '{note_type}' must have content"
    
    return True, "Valid note structure"








