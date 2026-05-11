"""
Date processor for ArchivesSpace Resource Publisher

This module handles processing and updating of date-related fields.
"""

from utils.formatters import parse_date_expression, format_date_display
from utils.validators import validate_year_format


def update_date_fields(date_obj, new_expression=None, new_begin=None, new_end=None):
    """Update date object fields"""
    if new_expression is not None:
        date_obj["expression"] = new_expression
    if new_begin is not None:
        date_obj["begin"] = new_begin
    if new_end is not None:
        date_obj["end"] = new_end


def create_new_date():
    """Create a new date object"""
    print("\nCreating new date...")
    
    expression = input("Enter date expression (e.g., '1924-1950'): ").strip()
    if not expression:
        print("Date expression is required.")
        return None
    
    # Date type selection
    print("\nSelect date type:")
    print("1. single")
    print("2. inclusive")
    print("3. bulk")
    print("4. other")
    
    while True:
        choice = input("Enter choice (1-4): ").strip()
        if choice == "1":
            date_type = "single"
            break
        elif choice == "2":
            date_type = "inclusive"
            break
        elif choice == "3":
            date_type = "bulk"
            break
        elif choice == "4":
            date_type = "other"
            break
        else:
            print("Please enter 1, 2, 3, or 4.")
    
    # Date label selection
    print("\nSelect date label:")
    print("1. creation")
    print("2. accumulation")
    print("3. other")
    
    while True:
        choice = input("Enter choice (1-3): ").strip()
        if choice == "1":
            label = "creation"
            break
        elif choice == "2":
            label = "accumulation"
            break
        elif choice == "3":
            label = "other"
            break
        else:
            print("Please enter 1, 2, or 3.")
    
    # Create new date object
    new_date = {
        "lock_version": 0,
        "expression": expression,
        "date_type": date_type,
        "label": label,
        "jsonmodel_type": "date"
    }
    
    # Try to parse controlled dates from expression
    begin, end = parse_date_expression(expression)
    if begin:
        new_date["begin"] = begin
    if end:
        new_date["end"] = end
    
    return new_date


def edit_date_object(date_obj):
    """Edit an existing date object"""
    print("\nEditing date...")
    
    current_expression = date_obj.get('expression', '')
    current_begin = date_obj.get('begin', '')
    current_end = date_obj.get('end', '')
    current_type = date_obj.get('date_type', '')
    current_label = date_obj.get('label', '')
    
    print(f"Current expression: {current_expression}")
    new_expression = input("New expression (or press Enter to keep current): ").strip()
    if new_expression:
        date_obj["expression"] = new_expression
        # Try to update controlled dates based on new expression
        begin, end = parse_date_expression(new_expression)
        if begin:
            date_obj["begin"] = begin
        if end:
            date_obj["end"] = end
    
    print(f"Current begin date: {current_begin}")
    new_begin = input("New begin date (YYYY, or press Enter to keep current): ").strip()
    if new_begin and validate_year_format(new_begin):
        date_obj["begin"] = new_begin
    
    print(f"Current end date: {current_end}")
    new_end = input("New end date (YYYY, or press Enter to keep current): ").strip()
    if new_end and validate_year_format(new_end):
        date_obj["end"] = new_end
    
    print(f"Current type: {current_type}")
    print("\nSelect new date type (or press Enter to keep current):")
    print("1. single")
    print("2. inclusive")
    print("3. bulk")
    print("4. other")
    
    choice = input("Enter choice (1-4, or press Enter to keep current): ").strip()
    if choice == "1":
        date_obj["date_type"] = "single"
    elif choice == "2":
        date_obj["date_type"] = "inclusive"
    elif choice == "3":
        date_obj["date_type"] = "bulk"
    elif choice == "4":
        date_obj["date_type"] = "other"
    elif choice == "":
        print("Keeping current type.")
    else:
        print("Invalid choice. Keeping current type.")
    
    print(f"Current label: {current_label}")
    print("\nSelect new date label (or press Enter to keep current):")
    print("1. creation")
    print("2. accumulation")
    print("3. other")
    
    choice = input("Enter choice (1-3, or press Enter to keep current): ").strip()
    if choice == "1":
        date_obj["label"] = "creation"
    elif choice == "2":
        date_obj["label"] = "accumulation"
    elif choice == "3":
        date_obj["label"] = "other"
    elif choice == "":
        print("Keeping current label.")
    else:
        print("Invalid choice. Keeping current label.")
    
    print("✓ Date updated")


def check_and_update_dates(record):
    """Interactive date checking and updating"""
    dates = record.get("dates", [])
    
    if not dates:
        print("\n" + "-"*50)
        print("DATES REVIEW")
        print("-"*50)
        print("No dates found in this record.")
        add_date = input("Would you like to add a date? (y/n): ").lower().strip()
        if add_date in ['y', 'yes']:
            new_date = create_new_date()
            if new_date:
                record["dates"] = [new_date]
                print("✓ Date added to record")
        return record
    
    print("\n" + "-"*50)
    print("DATES REVIEW")
    print("-"*50)
    print(f"Found {len(dates)} date(s) in this record:")
    
    for i, date_obj in enumerate(dates, 1):
        print(f"\n--- Date {i} ---")
        print(format_date_display(date_obj))
        
        # Check if controlled dates are missing
        expression = date_obj.get('expression', '')
        begin = date_obj.get('begin', '')
        end = date_obj.get('end', '')
        
        needs_controlled_dates = False
        if expression and (not begin or not end):
            needs_controlled_dates = True
            print("⚠️  This date has an expression but is missing controlled begin/end dates")
        
        while True:
            response = input(f"\nIs date {i} correct? (y/n/e for edit): ").lower().strip()
            
            if response in ['y', 'yes']:
                # Check if we need to add controlled dates
                if needs_controlled_dates:
                    print(f"Adding controlled dates for expression: {expression}")
                    parsed_begin, parsed_end = parse_date_expression(expression)
                    if parsed_begin:
                        date_obj["begin"] = parsed_begin
                        print(f"✓ Added begin date: {parsed_begin}")
                    if parsed_end:
                        date_obj["end"] = parsed_end
                        print(f"✓ Added end date: {parsed_end}")
                    if not parsed_begin and not parsed_end:
                        print("⚠️  Could not automatically parse controlled dates from expression")
                        manual_begin = input("Enter begin date (YYYY): ").strip()
                        if validate_year_format(manual_begin):
                            date_obj["begin"] = manual_begin
                            print(f"✓ Added begin date: {manual_begin}")
                        manual_end = input("Enter end date (YYYY): ").strip()
                        if validate_year_format(manual_end):
                            date_obj["end"] = manual_end
                            print(f"✓ Added end date: {manual_end}")
                break
                
            elif response in ['n', 'no']:
                # Confirm deletion
                confirm_delete = input(f"Are you sure you want to delete date {i}? (y/n): ").lower().strip()
                if confirm_delete in ['y', 'yes']:
                    del dates[i-1]
                    print(f"✓ Removed date {i}")
                    
                    # Offer to create a new date
                    create_new = input("Would you like to create a new date? (y/n): ").lower().strip()
                    if create_new in ['y', 'yes']:
                        new_date = create_new_date()
                        if new_date:
                            record["dates"].append(new_date)
                            print("✓ Added new date")
                    break
                else:
                    print("Deletion cancelled.")
                    break
                
            elif response in ['e', 'edit']:
                # Edit this date
                edit_date_object(date_obj)
                break
                
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record


def get_dates_info(record):
    """Get date information from a record"""
    dates = record.get("dates", [])
    return [format_date_display(date_obj) for date_obj in dates]


def validate_date_object(date_obj):
    """Validate a date object"""
    errors = []
    
    expression = date_obj.get('expression', '')
    begin = date_obj.get('begin', '')
    end = date_obj.get('end', '')
    date_type = date_obj.get('date_type', '')
    label = date_obj.get('label', '')
    
    if not expression:
        errors.append("Date expression is required")
    
    if begin and not validate_year_format(begin):
        errors.append("Begin date must be in YYYY format")
    
    if end and not validate_year_format(end):
        errors.append("End date must be in YYYY format")
    
    if begin and end and int(begin) > int(end):
        errors.append("Begin date cannot be after end date")
    
    valid_types = ['single', 'inclusive', 'bulk', 'other']
    if date_type and date_type not in valid_types:
        errors.append(f"Date type must be one of: {', '.join(valid_types)}")
    
    valid_labels = ['creation', 'accumulation', 'other']
    if label and label not in valid_labels:
        errors.append(f"Date label must be one of: {', '.join(valid_labels)}")
    
    return len(errors) == 0, errors


def suggest_date_improvements(date_obj):
    """Suggest improvements for a date object"""
    suggestions = []
    
    expression = date_obj.get('expression', '')
    begin = date_obj.get('begin', '')
    end = date_obj.get('end', '')
    
    if expression and not begin and not end:
        suggestions.append("Consider adding controlled begin/end dates")
    
    if begin and end and int(begin) == int(end):
        suggestions.append("Consider using 'single' date type for same begin/end dates")
    
    if expression and len(expression) > 100:
        suggestions.append("Date expression is very long - consider shortening")
    
    return suggestions



