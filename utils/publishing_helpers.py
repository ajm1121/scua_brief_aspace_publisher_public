"""
Publishing Helper Functions

This module contains utility functions for updating fields during the publishing process.
"""

from datetime import datetime


def update_finding_aid_author(finding_aid_author):
    """
    Update the finding_aid_author field according to the specified rules:
    - If blank: "Finding aid prepared by staff"
    - If not blank: append ", updated by staff" unless already present
    """
    if not finding_aid_author or finding_aid_author.strip() == "":
        return "Finding aid prepared by staff"
    
    # Check if "updated by staff" is already present
    if ", updated by staff" in finding_aid_author:
        return finding_aid_author
    
    # Append ", updated by staff"
    return f"{finding_aid_author}, updated by staff"


def update_finding_aid_date(finding_aid_date):
    """
    Update the finding_aid_date field according to the specified rules:
    - If blank: current year
    - If not blank and current year not present: append "; current_year"
    """
    current_year = str(datetime.now().year)
    
    if not finding_aid_date or finding_aid_date.strip() == "":
        return current_year
    
    # Check if current year is already present
    if current_year in finding_aid_date:
        return finding_aid_date
    
    # Append current year with semicolon separator
    return f"{finding_aid_date}; {current_year}"


def update_publishing_fields(record):
    """
    Update finding_aid_author and finding_aid_date fields for publishing.
    
    Args:
        record (dict): The ArchivesSpace resource record
        
    Returns:
        dict: Updated record with publishing fields modified
    """
    # Update finding_aid_author
    if "finding_aid_author" in record:
        record["finding_aid_author"] = update_finding_aid_author(record["finding_aid_author"])
    else:
        record["finding_aid_author"] = "Finding aid prepared by staff"
    
    # Update finding_aid_date
    if "finding_aid_date" in record:
        record["finding_aid_date"] = update_finding_aid_date(record["finding_aid_date"])
    else:
        record["finding_aid_date"] = str(datetime.now().year)
    
    return record
