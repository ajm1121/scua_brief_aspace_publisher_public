"""
Formatting utilities for ArchivesSpace Resource Publisher

This module contains functions for formatting and transforming data.
"""

from utils.validators import validate_year_format


def parse_date_expression(expression):
    """Parse a date expression to extract begin and end years"""
    if not expression:
        return None, None
    
    # Remove common date separators and clean up
    cleaned = expression.replace('-', ' ').replace('/', ' ').replace('to', ' ').strip()
    parts = cleaned.split()
    
    if len(parts) >= 2:
        # Try to extract two years
        begin_year = parts[0].strip()
        end_year = parts[-1].strip()
        
        # Validate years
        if validate_year_format(begin_year) and validate_year_format(end_year):
            return begin_year, end_year
        elif validate_year_format(begin_year):
            return begin_year, None
        elif validate_year_format(end_year):
            return None, end_year
    
    elif len(parts) == 1:
        # Single year
        year = parts[0].strip()
        if validate_year_format(year):
            return year, year
    
    return None, None


def format_title_for_finding_aid(title):
    """Format title for finding aid (add 'Guide to the' prefix)"""
    if not title:
        return ""
    return f"Guide to the {title}"


def format_preferred_citation(title, call_number):
    """Format preferred citation from title and call number"""
    if not title or not call_number:
        return ""
    return f"{title}, {call_number}, Special Collections and University Archives, University of Oregon Libraries, Eugene, Oregon."


def format_container_summary(extent_type, number, portion=None):
    """Format container summary from extent information"""
    if not extent_type or not number:
        return ""
    
    summary = f"{number} {extent_type}"
    if portion:
        summary += f" ({portion})"
    
    return summary


def format_date_display(date_obj):
    """Format a date object for display"""
    if not date_obj:
        return "No date information"
    
    expression = date_obj.get("expression", "")
    begin = date_obj.get("begin", "")
    end = date_obj.get("end", "")
    date_type = date_obj.get("date_type", "")
    label = date_obj.get("label", "")
    
    parts = []
    if expression:
        parts.append(f"Expression: {expression}")
    if begin:
        parts.append(f"Begin: {begin}")
    if end:
        parts.append(f"End: {end}")
    if date_type:
        parts.append(f"Type: {date_type}")
    if label:
        parts.append(f"Label: {label}")
    
    return " | ".join(parts) if parts else "No date information"


def _extract_note_text(note_obj):
    """Extract representative text content from an ArchivesSpace note object."""
    if not note_obj:
        return ""
    # Singlepart note: content may be string or list
    if "content" in note_obj and note_obj.get("jsonmodel_type") == "note_singlepart":
        content = note_obj.get("content", [])
        if isinstance(content, list) and content:
            first = content[0]
            return first.get("content", "") if isinstance(first, dict) else str(first)
        if isinstance(content, str):
            return content
        return ""
    # Multipart note: use first note_text subnote content
    subnotes = note_obj.get("subnotes", [])
    for sub in subnotes:
        if sub.get("jsonmodel_type") == "note_text":
            return sub.get("content", "") or ""
    # Fallback: try content directly
    content = note_obj.get("content", [])
    if isinstance(content, list) and content:
        first = content[0]
        return first.get("content", "") if isinstance(first, dict) else str(first)
    if isinstance(content, str):
        return content
    return ""


def format_note_display(note_obj):
    """Format a note object for display"""
    if not note_obj:
        return "No note information"
    
    note_type = note_obj.get("type", note_obj.get("jsonmodel_type", ""))
    publish_status = "Published" if note_obj.get("publish", False) else "Unpublished"
    content_text = _extract_note_text(note_obj)
    
    return f"Type: {note_type} | Status: {publish_status} | Content: {content_text}"


def format_extent_display(extent_obj):
    """Format an extent object for display"""
    if not extent_obj:
        return "No extent information"
    
    number = extent_obj.get("number", "")
    extent_type = extent_obj.get("extent_type", "")
    container_summary = extent_obj.get("container_summary", "")
    portion = extent_obj.get("portion", "")
    
    parts = []
    if number:
        parts.append(f"Number: {number}")
    if extent_type:
        parts.append(f"Type: {extent_type}")
    if container_summary:
        parts.append(f"Container Summary: {container_summary}")
    if portion:
        parts.append(f"Portion: {portion}")
    
    return " | ".join(parts) if parts else "No extent information"


def extract_note_text(note_obj):
    """Public helper to extract note text (non-truncated)."""
    return _extract_note_text(note_obj)
