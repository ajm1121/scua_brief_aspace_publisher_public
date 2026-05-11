#!/usr/bin/env python3
"""
Test script for EAD location fix

This script tests the EAD location handling when there's a placeholder value.
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.ead_processor import get_next_ark, create_ark_url


def test_ead_location_detection():
    """Test the EAD location placeholder detection"""
    print("Testing EAD Location Placeholder Detection")
    print("=" * 50)
    
    # Test placeholder detection
    placeholder_url = "http://archiveswest.orbiscascade.org/findaid/ark:/80444/xv[fill in ARK here]"
    complete_url = "http://archiveswest.orbiscascade.org/findaid/ark:/80444/xv340627"
    
    print(f"\n1. Testing placeholder detection...")
    print(f"Placeholder URL: {placeholder_url}")
    print(f"Contains placeholder: {'[fill in ARK here]' in placeholder_url}")
    
    print(f"\n2. Testing complete URL...")
    print(f"Complete URL: {complete_url}")
    print(f"Contains placeholder: {'[fill in ARK here]' in complete_url}")
    
    # Test ARK functionality
    print(f"\n3. Testing ARK retrieval...")
    if os.path.exists('data/arks.csv'):
        ark_value = get_next_ark()
        if ark_value:
            print(f"Retrieved ARK: {ark_value}")
            ark_url = create_ark_url(ark_value)
            print(f"Generated URL: {ark_url}")
        else:
            print("No ARK available or error retrieving ARK")
    else:
        print("data/arks.csv file not found")
    
    print("\n✅ EAD location detection test completed!")


if __name__ == "__main__":
    try:
        test_ead_location_detection()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
