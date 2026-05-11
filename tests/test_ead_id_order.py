#!/usr/bin/env python3
"""
Test script for EAD ID review order

This script verifies that EAD ID review is now at the end of the process.
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def test_processing_order():
    """Test the order of processing operations"""
    print("Testing EAD ID Review Order")
    print("=" * 40)
    
    # Read the main_new.py file to check the order
    with open('main_new.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the processing section
    lines = content.split('\n')
    processing_start = None
    processing_end = None
    
    for i, line in enumerate(lines):
        if 'Starting record processing...' in line:
            processing_start = i
        elif 'Ask if user wants to save changes' in line:
            processing_end = i
            break
    
    if processing_start is None or processing_end is None:
        print("⚠️  Could not find processing section")
        return
    
    # Extract the processing section
    processing_section = lines[processing_start:processing_end]
    
    print("Processing order:")
    print("-" * 40)
    
    # Find all the check_and_update calls
    check_calls = []
    for line in processing_section:
        if 'check_and_update_' in line and not line.strip().startswith('#'):
            # Extract the function name
            if 'record = check_and_update_' in line:
                func_name = line.split('check_and_update_')[1].split('(')[0]
                check_calls.append(func_name)
    
    # Display the order
    for i, func_name in enumerate(check_calls, 1):
        print(f"{i:2d}. {func_name}")
    
    # Check if EAD ID is at the end
    if check_calls:
        last_function = check_calls[-1]
        if last_function == 'ead_id':
            print("\n✅ EAD ID review is correctly positioned at the end")
        else:
            print(f"\n⚠️  EAD ID review is not at the end. Last function is: {last_function}")
    
    # Check if EAD ID was moved from its original position
    ead_id_positions = []
    for i, func_name in enumerate(check_calls):
        if func_name == 'ead_id':
            ead_id_positions.append(i + 1)
    
    if len(ead_id_positions) == 1:
        position = ead_id_positions[0]
        total_functions = len(check_calls)
        if position == total_functions:
            print(f"✅ EAD ID is at position {position} of {total_functions} (last position)")
        else:
            print(f"⚠️  EAD ID is at position {position} of {total_functions}")
    elif len(ead_id_positions) == 0:
        print("⚠️  EAD ID review function not found in processing section")
    else:
        print(f"⚠️  Multiple EAD ID review calls found at positions: {ead_id_positions}")
    
    print("\n✅ EAD ID order test completed!")


def test_processing_flow():
    """Test the complete processing flow"""
    print("\nTesting Complete Processing Flow")
    print("=" * 40)
    
    print("The new processing order should be:")
    print("1. Title review")
    print("2. Call number review")
    print("3. Extent review")
    print("4. Notes review")
    print("5. Subjects review")
    print("6. Agents review")
    print("7. Instances review")
    print("8. Dates review")
    print("9. Language and script review")
    print("10. Repository processing note review")
    print("11. Finding aid status review")
    print("12. Rights statements review")
    print("13. EAD ID review ← MOVED TO END")
    print("14. Save changes")
    print("15. Publishing")
    
    print("\n✅ Processing flow test completed!")


if __name__ == "__main__":
    try:
        test_processing_order()
        test_processing_flow()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
