#!/usr/bin/env python3
"""
Test script for ARK functionality

This script tests the ARK retrieval and URL creation functionality
without running the full EAD processing workflow.
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.ead_processor import get_next_ark, create_ark_url


def test_ark_functionality():
    """Test the ARK functionality"""
    print("Testing ARK Functionality")
    print("=" * 40)
    
    # Check if data/arks.csv exists
    if not os.path.exists('data/arks.csv'):
        print("❌ data/arks.csv file not found")
        return False
    
    print("✓ data/arks.csv file found")
    
    # Test getting the first ARK
    print("\n1. Testing ARK retrieval...")
    ark_value = get_next_ark()
    
    if ark_value:
        print(f"✓ Retrieved ARK: {ark_value}")
        
        # Test creating ARK URL
        print("\n2. Testing ARK URL creation...")
        ark_url = create_ark_url(ark_value)
        
        if ark_url:
            print(f"✓ Created ARK URL: {ark_url}")
            
            # Verify the URL format
            expected_base = "http://archiveswest.orbiscascade.org/findaid/ark:/"
            if ark_url.startswith(expected_base):
                print("✓ ARK URL format is correct")
            else:
                print(f"❌ ARK URL format is incorrect. Expected to start with: {expected_base}")
                return False
        else:
            print("❌ Failed to create ARK URL")
            return False
    else:
        print("❌ Failed to retrieve ARK")
        return False
    
    print("\n✅ All ARK functionality tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_ark_functionality()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
