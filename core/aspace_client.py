"""
ArchivesSpace API Client

This module handles all interactions with the ArchivesSpace API including
authentication, resource retrieval, and updates. Credentials are read from
environment variables (AS_BASE_URL, AS_USERNAME, AS_PASSWORD), typically
set via the project .env file.
"""

import os
import json
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load .env from project root so credentials are available when this module is used standalone
_project_root = Path(__file__).resolve().parent.parent
load_dotenv(_project_root / '.env')


def _aspace_base_url():
    return os.getenv('AS_BASE_URL', '').rstrip('/')


def _aspace_username():
    return os.getenv('AS_USERNAME', '')


def _aspace_password():
    return os.getenv('AS_PASSWORD', '')


class ArchivesSpaceClient:
    """Client for interacting with the ArchivesSpace API"""
    
    def __init__(self, base_url=None, username=None, password=None):
        """Initialize the client with connection details (defaults from .env)"""
        self.base_url = (base_url or _aspace_base_url()).rstrip('/') if (base_url or _aspace_base_url()) else ''
        self.username = username or _aspace_username()
        self.password = password or _aspace_password()
        self.session_token = None
    
    def login(self):
        """Authenticate with ArchivesSpace and get session token"""
        url = f"{self.base_url}/users/{self.username}/login?password={self.password}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            response = requests.post(url, headers=headers, data="")
            
            if response.status_code >= 300:
                return (0, f"Authentication failed: {response.text}")
            
            data = response.json()
            self.session_token = data["session"]
            
            # Save session token to file for compatibility
            session_file = './login_materials/current_sess.txt'
            os.makedirs(os.path.dirname(session_file), exist_ok=True)
            with open(session_file, 'w') as f:
                f.write(self.session_token)
            
            return (1, 'Authentication successful')
            
        except Exception as e:
            return (0, f"Login error: {str(e)}")
    
    def get_object(self, uri):
        """Retrieve an object from ArchivesSpace by URI"""
        if not self.session_token:
            return None
        
        url = f"{self.base_url}{uri}"
        headers = {'X-ArchivesSpace-Session': self.session_token}
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"API request failed: {response.status_code} - {response.text}")
        except Exception as e:
            raise Exception(f"Error retrieving object: {str(e)}")
    
    def update_object(self, uri, data):
        """Update an object in ArchivesSpace"""
        if not self.session_token:
            return False
        
        url = f"{self.base_url}{uri}"
        headers = {
            'X-ArchivesSpace-Session': self.session_token,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                return True
            else:
                raise Exception(f"Update failed: {response.status_code} - {response.text}")
        except Exception as e:
            raise Exception(f"Error updating object: {str(e)}")
    
    def create_object(self, uri, data):
        """Create a new object in ArchivesSpace"""
        if not self.session_token:
            return None
        
        url = f"{self.base_url}{uri}"
        headers = {
            'X-ArchivesSpace-Session': self.session_token,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"Creation failed: {response.status_code} - {response.text}")
        except Exception as e:
            raise Exception(f"Error creating object: {str(e)}")
    
    def search_top_containers(self, barcode_id):
        """Search for top containers by barcode"""
        if not self.session_token:
            return (0, "Not authenticated")
        
        url = f"{self.base_url}/repositories/2/top_containers/search?q={barcode_id}"
        headers = {'X-ArchivesSpace-Session': self.session_token}
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code >= 300:
                return (0, response.text)
            
            return (1, response.json())
        except Exception as e:
            return (0, f"Search error: {str(e)}")


# Legacy functions for backward compatibility
def aspace_login():
    """Legacy login function for backward compatibility"""
    client = ArchivesSpaceClient()
    return client.login()


def objRec(uri, session_info):
    """Legacy object retrieval function for backward compatibility"""
    # Check session validity before making API call
    is_valid, error = validate_session()
    if not is_valid:
        # Try to re-authenticate
        success, reauth_error = ensure_valid_session()
        if not success:
            raise Exception(f"Session expired and re-authentication failed: {reauth_error}")
    
    client = ArchivesSpaceClient()
    # Try to read session from file
    try:
        with open('./login_materials/current_sess.txt', 'r') as f:
            client.session_token = f.read().strip()
    except FileNotFoundError:
        pass
    
    return client.get_object(uri)


def objPost(uri, data, session_info):
    """Legacy object creation function for backward compatibility"""
    client = ArchivesSpaceClient()
    # Try to read session from file
    try:
        with open('./login_materials/current_sess.txt', 'r') as f:
            client.session_token = f.read().strip()
    except FileNotFoundError:
        pass
    
    return client.create_object(uri, data)


def get_top_container(barcode_id):
    """Legacy top container search function for backward compatibility"""
    client = ArchivesSpaceClient()
    # Try to read session from file
    try:
        with open('./login_materials/current_sess.txt', 'r') as f:
            client.session_token = f.read().strip()
    except FileNotFoundError:
        pass
    
    return client.search_top_containers(barcode_id)


def validate_session(session_token=None, base_url=None):
    """
    Validate that the ArchivesSpace session is still active.
    
    Args:
        session_token: Optional session token. If not provided, reads from file.
        base_url: Optional base URL. If not provided, uses AS_BASE_URL from env.
    
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if session_token is None:
        try:
            with open('./login_materials/current_sess.txt', 'r') as f:
                session_token = f.read().strip()
        except FileNotFoundError:
            return (False, "No session file found")
    
    if not session_token:
        return (False, "Empty session token")
    
    if base_url is None:
        base_url = _aspace_base_url()
    
    # Try to access a simple endpoint to test the session
    try:
        url = f"{base_url}/repositories/2"
        headers = {'X-ArchivesSpace-Session': session_token}
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            return (True, None)
        elif response.status_code in [401, 403]:
            return (False, "Session expired or unauthorized")
        else:
            # For other errors, we'll assume the session might still be valid
            # but log the issue
            return (True, f"Unexpected status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        # Network errors don't necessarily mean session is invalid
        return (False, f"Network error: {str(e)}")
    except Exception as e:
        return (False, f"Error validating session: {str(e)}")


def ensure_valid_session():
    """
    Ensure we have a valid session. If session is invalid, attempt to re-authenticate.
    
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    is_valid, error = validate_session()
    
    if is_valid:
        return (True, None)
    
    # Session is invalid, try to re-authenticate
    print(f"\n⚠️  ArchivesSpace session expired: {error}")
    print("Attempting to re-authenticate...")
    
    login_result = aspace_login()
    if login_result[0] == 1:
        print("✓ Successfully re-authenticated")
        return (True, None)
    else:
        return (False, f"Re-authentication failed: {login_result[1]}")


def get_current_session_token():
    """
    Get the current session token from file, ensuring it's valid.
    If invalid, attempts to re-authenticate.
    
    Returns:
        str or None: Session token, or None if unable to get valid session
    """
    success, error = ensure_valid_session()
    if not success:
        return None
    
    try:
        with open('./login_materials/current_sess.txt', 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        return None



