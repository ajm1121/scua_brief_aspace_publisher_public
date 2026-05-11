"""
Title processor for ArchivesSpace Resource Publisher

This module handles processing and updating of title-related fields.
"""

from utils.formatters import format_title_for_finding_aid


def update_title_fields(record, new_title, filing_title):
    """Update all title-related fields. Caller must supply both title and filing title."""
    record["title"] = new_title

    if new_title:
        record["finding_aid_title"] = format_title_for_finding_aid(new_title)

    record["finding_aid_filing_title"] = filing_title

    print(f"✓ Updated title to: {new_title}")
    print(f"✓ Updated finding_aid_title to: {record['finding_aid_title']}")
    print(f"✓ Updated finding_aid_filing_title to: {filing_title}")


def check_and_update_title(record):
    """Interactive title checking and updating"""
    current_title = record.get("title", "")
    finding_aid_title = record.get("finding_aid_title", "")
    finding_aid_filing_title = record.get("finding_aid_filing_title", "")
    
    print("\n" + "-"*50)
    print("TITLE REVIEW")
    print("-"*50)
    print(f"Current title: {current_title}")
    print(f"Finding aid title: {finding_aid_title}")
    print(f"Finding aid filing title: {finding_aid_filing_title}")
    
    while True:
        response = input("\nIs the title correct? (y/n): ").lower().strip()
        
        if response in ['y', 'yes']:
            print("✓ Title confirmed as correct")
            return record
        elif response in ['n', 'no']:
            new_title = input("Enter the correct title: ").strip()
            if not new_title:
                print("Title cannot be empty. Please try again.")
                continue
            new_filing_title = input("Enter the correct filing title: ").strip()
            if not new_filing_title:
                print("Filing title cannot be empty. Please try again.")
                continue
            update_title_fields(record, new_title, new_filing_title)
            return record
        else:
            print("Please enter 'y' for yes or 'n' for no.")


def get_title_info(record):
    """Get title information from a record"""
    return {
        "title": record.get("title", ""),
        "finding_aid_title": record.get("finding_aid_title", ""),
        "finding_aid_filing_title": record.get("finding_aid_filing_title", "")
    }


def validate_title(title):
    """Validate a title"""
    if not title or not title.strip():
        return False, "Title cannot be empty"
    
    if len(title.strip()) < 3:
        return False, "Title is too short"
    
    return True, "Title is valid"


def suggest_title_improvements(title):
    """Suggest improvements for a title"""
    suggestions = []
    
    if not title:
        suggestions.append("Title is missing")
        return suggestions
    
    # Check for common issues
    if title.startswith("The ") and len(title) > 10:
        suggestions.append("Consider removing 'The' from the beginning")
    
    if title.endswith("."):
        suggestions.append("Consider removing trailing period")
    
    if len(title) > 200:
        suggestions.append("Title is very long - consider shortening")
    
    if title.isupper():
        suggestions.append("Consider using title case instead of all caps")
    
    return suggestions