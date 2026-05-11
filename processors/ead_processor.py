"""
EAD ID processor for ArchivesSpace Resource Publisher

This module handles processing and updating of EAD ID and EAD location fields.
"""

import csv
import os


def get_next_ark():
    """Get the next available ARK from arks.csv and remove it from the file"""
    csv_path = 'data/arks.csv'
    
    if not os.path.exists(csv_path):
        print("⚠️  Warning: arks.csv file not found")
        return None
    
    try:
        # Read all ARKs from the CSV file
        with open(csv_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            rows = list(reader)
        
        if len(rows) < 2:  # Need at least header + one ARK
            print("⚠️  Warning: No ARKs available in arks.csv")
            return None
        
        # Get the first ARK (skip header row)
        ark_value = rows[1][0].strip()
        
        if not ark_value:
            print("⚠️  Warning: No valid ARK found in arks.csv")
            return None
        
        # Remove the used ARK from the list
        remaining_rows = [rows[0]] + rows[2:]  # Keep header, remove used ARK
        
        # Write the remaining ARKs back to the file
        with open(csv_path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerows(remaining_rows)
        
        print(f"✓ Retrieved ARK: {ark_value}")
        print(f"✓ Remaining ARKs in file: {len(remaining_rows) - 1}")  # Subtract header
        return ark_value
        
    except Exception as e:
        print(f"⚠️  Error reading arks.csv: {str(e)}")
        return None


def create_ark_url(ark_value):
    """Create a valid ARK URL from an ARK value"""
    if not ark_value:
        return None
    
    base_url = "http://archiveswest.orbiscascade.org/findaid/ark:/"
    return f"{base_url}{ark_value}"


def check_and_update_ead_id(record):
    """Interactive EAD ID checking and updating"""
    print("\n" + "-"*50)
    print("EAD ID REVIEW")
    print("-"*50)
    
    # Check EAD ID field
    ead_id = record.get('ead_id', '')
    ead_location = record.get('ead_location', '')
    
    print(f"Current EAD ID: {ead_id}")
    print(f"Current EAD Location: {ead_location}")
    
    if not ead_id and not ead_location:
        print("No EAD ID or location found.")
        add_ead = input("Would you like to add an EAD ID? (y/n): ").lower().strip()
        if add_ead in ['y', 'yes']:
            new_ead_id = input("Enter EAD ID (e.g., 'ORU_A302.xml'): ").strip()
            if new_ead_id:
                # Validate the new EAD ID
                is_valid, message = validate_ead_id(new_ead_id)
                if is_valid:
                    record["ead_id"] = new_ead_id
                    print(f"✓ Added EAD ID: {new_ead_id}")
                else:
                    print(f"⚠️  Invalid EAD ID: {message}")
                    use_anyway = input("Use this EAD ID anyway? (y/n): ").lower().strip()
                    if use_anyway in ['y', 'yes']:
                        record["ead_id"] = new_ead_id
                        print(f"✓ Added EAD ID: {new_ead_id}")
                
                # Optionally add EAD location
                add_location = input("Would you like to add an EAD location URL? (y/n): ").lower().strip()
                if add_location in ['y', 'yes']:
                    print("\nEAD Location Options:")
                    print("1. Add ARK URL from arks.csv")
                    print("2. Enter custom EAD location URL")
                    
                    while True:
                        choice = input("Select option (1/2): ").strip()
                        if choice == '1':
                            # Get next ARK and create URL
                            ark_value = get_next_ark()
                            if ark_value:
                                new_ark_url = create_ark_url(ark_value)
                                record["ead_location"] = new_ark_url
                                print(f"✓ Added EAD location: {new_ark_url}")
                            else:
                                print("⚠️  Could not retrieve ARK from arks.csv")
                            break
                        elif choice == '2':
                            new_location = input("Enter EAD location URL: ").strip()
                            if new_location:
                                # Validate the new EAD location
                                is_valid, message = validate_ead_location(new_location)
                                if is_valid:
                                    record["ead_location"] = new_location
                                    print(f"✓ Added EAD location: {new_location}")
                                else:
                                    print(f"⚠️  Invalid EAD location: {message}")
                                    use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                    if use_anyway in ['y', 'yes']:
                                        record["ead_location"] = new_location
                                        print(f"✓ Added EAD location: {new_location}")
                            break
                        else:
                            print("Please enter 1 or 2")
        return record
    
    # Validate current EAD ID if present
    if ead_id:
        is_valid, message = validate_ead_id(ead_id)
        if not is_valid:
            print(f"⚠️  Warning: {message}")
    
    # Validate current EAD location if present
    if ead_location:
        is_valid, message = validate_ead_location(ead_location)
        if not is_valid:
            print(f"⚠️  Warning: {message}")
    
    while True:
        response = input("\nIs the EAD ID correct? (y/n/e for edit): ").lower().strip()
        
        if response in ['y', 'yes']:
            print("✓ EAD ID confirmed as correct")
            
            # Always ask about EAD location verification, even if EAD ID is correct
            print(f"\nCurrent EAD Location: {ead_location if ead_location else '(blank)'}")
            
            if not ead_location or not ead_location.strip() or "[fill in ARK here]" in ead_location:
                # EAD location is blank or incomplete - suggest using ARK
                print("⚠️  EAD location is blank or incomplete")
                
                # Suggest ARK from arks.csv
                suggested_ark = get_next_ark()
                if suggested_ark:
                    suggested_url = create_ark_url(suggested_ark)
                    print(f"\n💡 Suggested ARK URL: {suggested_url}")
                    use_suggested = input("Would you like to use this ARK URL? (y/n): ").lower().strip()
                    if use_suggested in ['y', 'yes']:
                        record["ead_location"] = suggested_url
                        print(f"✓ Added EAD location: {suggested_url}")
                    else:
                        # Return the ARK since it wasn't used
                        # We need to add it back to the file (put it at the top)
                        try:
                            csv_path = 'data/arks.csv'
                            if os.path.exists(csv_path):
                                with open(csv_path, 'r', newline='', encoding='utf-8') as file:
                                    reader = csv.reader(file)
                                    rows = list(reader)
                                # Put the ARK back at the top (after header, before remaining ARKs)
                                if len(rows) > 0:
                                    # Header exists, add ARK as first data row
                                    new_rows = [rows[0]] + [[suggested_ark]]
                                    if len(rows) > 1:
                                        new_rows.extend(rows[1:])
                                    with open(csv_path, 'w', newline='', encoding='utf-8') as file:
                                        writer = csv.writer(file)
                                        writer.writerows(new_rows)
                        except Exception:
                            pass  # Silently fail if we can't return the ARK
                        
                        # Offer other options
                        print("\nEAD Location Options:")
                        print("1. Use a different ARK URL from arks.csv")
                        print("2. Enter custom EAD location URL")
                        print("3. Skip (leave blank)")
                        
                        while True:
                            choice = input("Select option (1/2/3): ").strip()
                            if choice == '1':
                                ark_value = get_next_ark()
                                if ark_value:
                                    new_ark_url = create_ark_url(ark_value)
                                    record["ead_location"] = new_ark_url
                                    print(f"✓ Added EAD location: {new_ark_url}")
                                else:
                                    print("⚠️  Could not retrieve ARK from arks.csv")
                                break
                            elif choice == '2':
                                new_location = input("Enter EAD location URL: ").strip()
                                if new_location:
                                    is_valid, message = validate_ead_location(new_location)
                                    if is_valid:
                                        record["ead_location"] = new_location
                                        print(f"✓ Added EAD location: {new_location}")
                                    else:
                                        print(f"⚠️  Invalid EAD location: {message}")
                                        use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                        if use_anyway in ['y', 'yes']:
                                            record["ead_location"] = new_location
                                            print(f"✓ Added EAD location: {new_location}")
                                break
                            elif choice == '3':
                                print("✓ Skipped EAD location (left blank)")
                                break
                            else:
                                print("Please enter 1, 2, or 3")
                else:
                    # No ARK available, offer custom URL
                    print("⚠️  Could not retrieve ARK from arks.csv")
                    add_location = input("Would you like to enter a custom EAD location URL? (y/n): ").lower().strip()
                    if add_location in ['y', 'yes']:
                        new_location = input("Enter EAD location URL: ").strip()
                        if new_location:
                            is_valid, message = validate_ead_location(new_location)
                            if is_valid:
                                record["ead_location"] = new_location
                                print(f"✓ Added EAD location: {new_location}")
                            else:
                                print(f"⚠️  Invalid EAD location: {message}")
                                use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                if use_anyway in ['y', 'yes']:
                                    record["ead_location"] = new_location
                                    print(f"✓ Added EAD location: {new_location}")
            else:
                # EAD location exists and looks complete - verify it
                keep_location = input("Is the EAD location correct? (y/n/e for edit): ").lower().strip()
                if keep_location in ['n', 'no']:
                    # Offer to replace with ARK or custom
                    print("\nEAD Location Options:")
                    print("1. Replace with ARK URL from arks.csv")
                    print("2. Enter custom EAD location URL")
                    
                    while True:
                        choice = input("Select option (1/2): ").strip()
                        if choice == '1':
                            ark_value = get_next_ark()
                            if ark_value:
                                new_ark_url = create_ark_url(ark_value)
                                record["ead_location"] = new_ark_url
                                print(f"✓ Updated EAD location to: {new_ark_url}")
                            else:
                                print("⚠️  Could not retrieve ARK from arks.csv")
                            break
                        elif choice == '2':
                            new_location = input("Enter EAD location URL: ").strip()
                            if new_location:
                                is_valid, message = validate_ead_location(new_location)
                                if is_valid:
                                    record["ead_location"] = new_location
                                    print(f"✓ Updated EAD location to: {new_location}")
                                else:
                                    print(f"⚠️  Invalid EAD location: {message}")
                                    use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                    if use_anyway in ['y', 'yes']:
                                        record["ead_location"] = new_location
                                        print(f"✓ Updated EAD location to: {new_location}")
                            break
                        else:
                            print("Please enter 1 or 2")
                elif keep_location in ['e', 'edit']:
                    # Edit the EAD location
                    new_location = input(f"Enter new EAD location URL (current: {ead_location}): ").strip()
                    if new_location:
                        is_valid, message = validate_ead_location(new_location)
                        if is_valid:
                            record["ead_location"] = new_location
                            print(f"✓ Updated EAD location to: {new_location}")
                        else:
                            print(f"⚠️  Invalid EAD location: {message}")
                            use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                            if use_anyway in ['y', 'yes']:
                                record["ead_location"] = new_location
                                print(f"✓ Updated EAD location to: {new_location}")
                else:
                    print("✓ EAD location confirmed as correct")
            break
        elif response in ['n', 'no']:
            # Confirm deletion
            confirm_delete = input("Are you sure you want to remove the EAD ID and location? (y/n): ").lower().strip()
            if confirm_delete in ['y', 'yes']:
                if 'ead_id' in record:
                    del record['ead_id']
                if 'ead_location' in record:
                    del record['ead_location']
                print("✓ Removed EAD ID and location")
                break
            else:
                print("Deletion cancelled.")
                break
        elif response in ['e', 'edit']:
            # Edit EAD ID
            current_ead_id = record.get('ead_id', '')
            print(f"Current EAD ID: {current_ead_id}")
            new_ead_id = input("Enter new EAD ID (or press Enter to keep current): ").strip()
            if new_ead_id:
                # Validate the new EAD ID
                is_valid, message = validate_ead_id(new_ead_id)
                if is_valid:
                    record["ead_id"] = new_ead_id
                    print(f"✓ Updated EAD ID to: {new_ead_id}")
                else:
                    print(f"⚠️  Invalid EAD ID: {message}")
                    use_anyway = input("Use this EAD ID anyway? (y/n): ").lower().strip()
                    if use_anyway in ['y', 'yes']:
                        record["ead_id"] = new_ead_id
                        print(f"✓ Updated EAD ID to: {new_ead_id}")
            
            # Edit EAD location
            current_ead_location = record.get('ead_location', '')
            print(f"Current EAD location: {current_ead_location}")
            
            if current_ead_location:
                print("\nEAD Location Options:")
                print("1. Keep current EAD location")
                print("2. Replace with new ARK URL from arks.csv")
                print("3. Enter custom EAD location URL")
                
                while True:
                    choice = input("Select option (1/2/3): ").strip()
                    if choice == '1':
                        print("✓ Keeping current EAD location")
                        break
                    elif choice == '2':
                        # Get next ARK and create URL
                        ark_value = get_next_ark()
                        if ark_value:
                            new_ark_url = create_ark_url(ark_value)
                            record["ead_location"] = new_ark_url
                            print(f"✓ Updated EAD location to: {new_ark_url}")
                        else:
                            print("⚠️  Could not retrieve ARK from arks.csv")
                        break
                    elif choice == '3':
                        new_ead_location = input("Enter new EAD location URL: ").strip()
                        if new_ead_location:
                            # Validate the new EAD location
                            is_valid, message = validate_ead_location(new_ead_location)
                            if is_valid:
                                record["ead_location"] = new_ead_location
                                print(f"✓ Updated EAD location to: {new_ead_location}")
                            else:
                                print(f"⚠️  Invalid EAD location: {message}")
                                use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                if use_anyway in ['y', 'yes']:
                                    record["ead_location"] = new_ead_location
                                    print(f"✓ Updated EAD location to: {new_ead_location}")
                        break
                    else:
                        print("Please enter 1, 2, or 3")
            else:
                # No current EAD location, offer to add one
                print("\nEAD Location Options:")
                print("1. Add ARK URL from arks.csv")
                print("2. Enter custom EAD location URL")
                print("3. Skip (no EAD location)")
                
                while True:
                    choice = input("Select option (1/2/3): ").strip()
                    if choice == '1':
                        # Get next ARK and create URL
                        ark_value = get_next_ark()
                        if ark_value:
                            new_ark_url = create_ark_url(ark_value)
                            record["ead_location"] = new_ark_url
                            print(f"✓ Added EAD location: {new_ark_url}")
                        else:
                            print("⚠️  Could not retrieve ARK from arks.csv")
                        break
                    elif choice == '2':
                        new_ead_location = input("Enter EAD location URL: ").strip()
                        if new_ead_location:
                            # Validate the new EAD location
                            is_valid, message = validate_ead_location(new_ead_location)
                            if is_valid:
                                record["ead_location"] = new_ead_location
                                print(f"✓ Added EAD location: {new_ead_location}")
                            else:
                                print(f"⚠️  Invalid EAD location: {message}")
                                use_anyway = input("Use this EAD location anyway? (y/n): ").lower().strip()
                                if use_anyway in ['y', 'yes']:
                                    record["ead_location"] = new_ead_location
                                    print(f"✓ Added EAD location: {new_ead_location}")
                        break
                    elif choice == '3':
                        print("✓ Skipped EAD location")
                        break
                    else:
                        print("Please enter 1, 2, or 3")
            break
        else:
            print("Please enter 'y' for yes, 'n' for no, or 'e' for edit.")
    
    return record


def get_ead_info(record):
    """Get EAD information from a record"""
    ead_id = record.get('ead_id', '')
    ead_location = record.get('ead_location', '')
    return {
        'ead_id': ead_id,
        'ead_location': ead_location
    }


def validate_ead_id(ead_id):
    """Validate EAD ID format"""
    if not ead_id:
        return True, "EAD ID is optional"
    
    # Basic validation - should end with .xml
    if not ead_id.endswith('.xml'):
        return False, "EAD ID should end with .xml"
    
    # Check for invalid characters
    invalid_chars = ['<', '>', ':', '"', '|', '?', '*']
    for char in invalid_chars:
        if char in ead_id:
            return False, f"EAD ID contains invalid character: {char}"
    
    return True, "EAD ID format is valid"


def validate_ead_location(ead_location):
    """Validate EAD location URL format"""
    if not ead_location:
        return True, "EAD location is optional"
    
    # Basic URL validation
    if not ead_location.startswith(('http://', 'https://')):
        return False, "EAD location should be a valid URL starting with http:// or https://"
    
    return True, "EAD location format is valid"


def suggest_ead_improvements(record):
    """Suggest improvements for EAD fields"""
    suggestions = []
    
    ead_id = record.get('ead_id', '')
    ead_location = record.get('ead_location', '')
    
    if ead_id and not ead_location:
        suggestions.append("Consider adding an EAD location URL")
    
    if ead_location and not ead_id:
        suggestions.append("Consider adding an EAD ID")
    
    if ead_id and len(ead_id) > 100:
        suggestions.append("EAD ID is very long - consider shortening")
    
    if ead_location and len(ead_location) > 500:
        suggestions.append("EAD location URL is very long - consider shortening")
    
    return suggestions
