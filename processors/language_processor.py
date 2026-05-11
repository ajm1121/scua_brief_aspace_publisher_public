"""
Language Processor Module

This module handles the review and updating of language and script information in ArchivesSpace resources.
This includes finding aid language, script, and language materials.
"""


def check_and_update_language_script(record):
    """Interactive language and script checking and updating"""
    print("\n" + "-"*50)
    print("LANGUAGE AND SCRIPT REVIEW")
    print("-"*50)
    
    # Check finding aid language
    current_lang = record.get("finding_aid_language", "")
    print(f"Finding aid language: {current_lang}")
    
    if not current_lang:
        use_default = input("Use default language (eng)? (y/n): ").lower().strip()
        if use_default in ['y', 'yes']:
            record["finding_aid_language"] = "eng"
            print("✓ Set finding aid language to: eng")
        else:
            new_lang = input("Enter finding aid language code: ").strip()
            if new_lang:
                record["finding_aid_language"] = new_lang
                print(f"✓ Set finding aid language to: {new_lang}")
    
    # Check finding aid script
    current_script = record.get("finding_aid_script", "")
    print(f"Finding aid script: {current_script}")
    
    if not current_script:
        use_default = input("Use default script (Latn)? (y/n): ").lower().strip()
        if use_default in ['y', 'yes']:
            record["finding_aid_script"] = "Latn"
            print("✓ Set finding aid script to: Latn")
        else:
            new_script = input("Enter finding aid script code: ").strip()
            if new_script:
                record["finding_aid_script"] = new_script
                print(f"✓ Set finding aid script to: {new_script}")
    
    # Check finding aid description rules
    current_rules = record.get("finding_aid_description_rules", "")
    print(f"Finding aid description rules: {current_rules}")
    
    if current_rules != "dacs":
        record["finding_aid_description_rules"] = "dacs"
        print("✓ Set finding aid description rules to: dacs")
    
    # Check language materials
    lang_materials = record.get("lang_materials", [])
    if not lang_materials:
        use_default = input("Add default language material (English)? (y/n): ").lower().strip()
        if use_default in ['y', 'yes']:
            record["lang_materials"] = [
                {
                    "lock_version": 0,
                    "language_and_script": {
                        "lock_version": 0,
                        "language": "eng",
                        "script": "Latn",
                        "jsonmodel_type": "language_and_script"
                    },
                    "jsonmodel_type": "lang_material"
                }
            ]
            print("✓ Added default language material (English)")
    
    return record




























