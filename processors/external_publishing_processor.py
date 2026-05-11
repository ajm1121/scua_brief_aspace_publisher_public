"""
External Publishing Processor Module

This module handles the workflow for publishing to external services:
- Archives West consortial repository
- MARC record generation and publishing
"""

import os
from core.external_publisher import ExternalPublisher
from core.event_creator import create_archives_west_event, create_marc_event


def check_external_publishing_config():
    """Check if external publishing is properly configured"""
    required_vars = [
        'AS_PUB_AUTH_URL',
        'AS_PUB_ARCHIVES_WEST_URL', 
        'AS_PUB_MARC_URL'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("⚠️  External publishing not fully configured.")
        print(f"Missing environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file configuration.")
        return False
    
    return True


def authenticate_external_publisher():
    """Authenticate with external publishing service using environment variables"""
    if not check_external_publishing_config():
        return None
    
    # Get credentials from environment variables
    username = os.getenv('AS_USERNAME')
    password = os.getenv('AS_PASSWORD')
    
    if not username or not password:
        print("⚠️  ArchivesSpace credentials not found in environment variables")
        return None
    
    publisher = ExternalPublisher()
    if publisher.authenticate(username, password):
        return publisher
    else:
        publisher.close_session()
        return None


def offer_external_publishing(publisher, resource_id):
    """Offer external publishing options to the user"""
    if not publisher:
        print("\n⚠️  External publishing not available - skipping external publishing options")
        return False, False
    
    print("\n" + "-"*50)
    print("EXTERNAL PUBLISHING OPTIONS")
    print("-"*50)
    
    archives_west_success = False
    marc_success = False
    
    # Offer Archives West publishing
    archives_west_response = input("Would you like to publish to Archives West? (y/n): ").lower().strip()
    if archives_west_response in ['y', 'yes']:
        if publisher.publish_to_archives_west(resource_id):
            print("✓ Archives West publishing completed successfully")
            archives_west_success = True
        else:
            print("✗ Archives West publishing failed")
    
    # Offer MARC record publishing
    marc_response = input("Would you like to create/update the MARC record? (y/n): ").lower().strip()
    if marc_response in ['y', 'yes']:
        if publisher.publish_marc_record(resource_id):
            print("✓ MARC record creation/update completed successfully")
            marc_success = True
        else:
            print("✗ MARC record creation/update failed")
    
    # Close the session
    publisher.close_session()
    print("✓ External publishing session closed")
    
    return archives_west_success, marc_success


def check_and_update_external_publishing(resource_id):
    """Main function for external publishing workflow"""
    print("\n" + "-"*50)
    print("EXTERNAL PUBLISHING REVIEW")
    print("-"*50)
    
    # Check if external publishing is configured
    if not check_external_publishing_config():
        print("External publishing is not configured. Skipping external publishing options.")
        return False, False
    
    # Ask user if they want to use external publishing services
    use_external = input("Would you like to use external publishing services (Archives West/MARC)? (y/n): ").lower().strip()
    if use_external not in ['y', 'yes']:
        print("External publishing skipped.")
        return False, False
    
    # Authenticate with external service
    print("\nAuthenticating with external publishing service...")
    publisher = authenticate_external_publisher()
    
    if publisher:
        archives_west_success, marc_success = offer_external_publishing(publisher, resource_id)
        return archives_west_success, marc_success
    else:
        print("✗ Failed to authenticate with external publishing service")
        print("External publishing will be skipped.")
        return False, False
