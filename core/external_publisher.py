"""
External Publisher Module

This module handles authentication and publishing to external services:
- Archives West consortial repository
- MARC record generation and publishing
"""

import os
import requests
from urllib.parse import urljoin


_insecure_ssl_warned = False


def _as_pub_verify_ssl():
    """
    SSL verification for AS_PUB_* requests (see AS_PUB_VERIFY_SSL in env.example).
    Returns True, False, or a path to a CA bundle file.
    """
    raw = (os.getenv("AS_PUB_VERIFY_SSL") or "true").strip()
    if not raw:
        return True
    lower = raw.lower()
    if lower in ("false", "0", "no", "off"):
        return False
    if lower in ("true", "1", "yes", "on"):
        return True
    if os.path.isfile(raw):
        return raw
    return True


class ExternalPublisher:
    """Handles external publishing services for Archives West and MARC records"""
    
    def __init__(self):
        """Initialize with URLs from environment variables"""
        self.auth_url = os.getenv('AS_PUB_AUTH_URL')
        self.archives_west_url = os.getenv('AS_PUB_ARCHIVES_WEST_URL')
        self.marc_url = os.getenv('AS_PUB_MARC_URL')
        self.session = requests.Session()
        verify = _as_pub_verify_ssl()
        self.session.verify = verify
        if verify is False:
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            global _insecure_ssl_warned
            if not _insecure_ssl_warned:
                _insecure_ssl_warned = True
                print("⚠️  AS_PUB_VERIFY_SSL=false: HTTPS certificate verification is disabled for external publishing.")
        self.authenticated = False
    
    def authenticate(self, username, password):
        """Authenticate with the external publishing service"""
        if not self.auth_url:
            print("⚠️  Authentication URL not configured in environment variables")
            return False
        
        try:
            print(f"Authenticating with external publishing service...")
            print(f"URL: {self.auth_url}")
            
            # Enable debug mode if environment variable is set
            debug_mode = os.getenv('DEBUG_EXTERNAL_PUBLISHING', 'false').lower() == 'true'
            
            # Get the login page first to establish session and extract form details
            response = self.session.get(self.auth_url)
            if response.status_code != 200:
                print(f"✗ Failed to access authentication page: {response.status_code}")
                return False
            
            if debug_mode:
                print(f"Login page content preview: {response.text[:500]}...")
            
            # Try to extract form action URL from the page
            import re
            form_action_match = re.search(r'<form[^>]*action=["\']([^"\']*)["\']', response.text, re.IGNORECASE)
            if form_action_match:
                form_action = form_action_match.group(1)
                if form_action.startswith('/'):
                    # Relative URL, construct full URL
                    from urllib.parse import urlparse
                    parsed_url = urlparse(self.auth_url)
                    submit_url = f"{parsed_url.scheme}://{parsed_url.netloc}{form_action}"
                else:
                    submit_url = form_action
                if debug_mode:
                    print(f"Found form action URL: {submit_url}")
            else:
                submit_url = self.auth_url
                if debug_mode:
                    print(f"No form action found, using original URL: {submit_url}")
            
            # Based on the actual login form HTML, use the correct field names
            login_data = {
                'name': username,
                'password': password
            }
            
            # Attempt authentication with the correct form fields
            if debug_mode:
                print(f"Using login data: {list(login_data.keys())}")
                print(f"Submitting to: {submit_url}")
            
            try:
                # Try multipart/form-data first (form declares enctype multipart/form-data)
                multipart_fields = {k: (None, v) for k, v in login_data.items()}
                headers_multipart = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                auth_response = self.session.post(submit_url, files=multipart_fields, headers=headers_multipart, allow_redirects=True)
                
                if debug_mode:
                    print("Tried multipart/form-data")
                    print(f"Response status: {auth_response.status_code}")
                    print(f"Response URL: {auth_response.url}")
                    print(f"Response headers: {dict(auth_response.headers)}")
                    print(f"Response text preview: {auth_response.text[:500]}...")
                
                # If multipart fails with 400/405, fall back to x-www-form-urlencoded
                if auth_response.status_code in [400, 405]:
                    if debug_mode:
                        print("Falling back to application/x-www-form-urlencoded")
                    headers_form = {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    auth_response = self.session.post(submit_url, data=login_data, headers=headers_form, allow_redirects=True)
                    if debug_mode:
                        print(f"Form-url-encoded response status: {auth_response.status_code}")
                        print(f"Response URL: {auth_response.url}")
                        print(f"Response headers: {dict(auth_response.headers)}")
                        print(f"Response text preview: {auth_response.text[:500]}...")
                
                # Check if authentication was successful
                if auth_response.status_code == 200:
                    # Look for indicators of successful authentication
                    if ('you have logged in' in auth_response.text.lower() or
                        'as_session' in str(auth_response.headers.get('set-cookie', '')) or
                        ('login' not in auth_response.url.lower() and 
                         'error' not in auth_response.text.lower() and
                         'invalid' not in auth_response.text.lower())):
                        self.authenticated = True
                        print("✓ Successfully authenticated with external publishing service")
                        return True
            except Exception as e:
                if debug_mode:
                    print(f"Authentication error: {str(e)}")
                print(f"✗ Authentication error: {str(e)}")
                return False
            
            print("✗ Authentication failed - please check credentials and URL")
            print("Note: External publishing service may require different credentials than main ArchivesSpace")
            return False
                
        except Exception as e:
            print(f"✗ Authentication error: {str(e)}")
            return False
    
    def publish_to_archives_west(self, resource_id):
        """Publish a resource to Archives West"""
        if not self.authenticated:
            print("⚠️  Not authenticated with external publishing service")
            return False
        
        if not self.archives_west_url:
            print("⚠️  Archives West URL not configured in environment variables")
            return False
        
        try:
            print(f"Publishing resource {resource_id} to Archives West...")
            
            # Try different URL constructions and methods
            url_variations = [
                f"{self.archives_west_url}{resource_id}",
                f"{self.archives_west_url}{resource_id}/",
                f"{self.archives_west_url}?resource_id={resource_id}",
                f"{self.archives_west_url}?id={resource_id}"
            ]
            
            for url in url_variations:
                try:
                    # Try GET first (common for publishing triggers)
                    response = self.session.get(url)
                    if response.status_code == 200:
                        print("✓ Successfully published to Archives West (GET)")
                        return True
                    
                    # Try POST if GET fails
                    response = self.session.post(url)
                    if response.status_code == 200:
                        print("✓ Successfully published to Archives West (POST)")
                        return True
                        
                except Exception as e:
                    continue
            
            # If all variations fail, show the last error
            print(f"✗ Failed to publish to Archives West: {response.status_code}")
            if response.text:
                print(f"Response: {response.text[:200]}...")
            return False
                
        except Exception as e:
            print(f"✗ Error publishing to Archives West: {str(e)}")
            return False
    
    def publish_marc_record(self, resource_id):
        """Create or update MARC record"""
        if not self.authenticated:
            print("⚠️  Not authenticated with external publishing service")
            return False
        
        if not self.marc_url:
            print("⚠️  MARC URL not configured in environment variables")
            return False
        
        try:
            print(f"Creating/updating MARC record for resource {resource_id}...")
            
            # Try different URL constructions and methods
            url_variations = [
                f"{self.marc_url}{resource_id}",
                f"{self.marc_url}{resource_id}/",
                f"{self.marc_url}?resource_id={resource_id}",
                f"{self.marc_url}?id={resource_id}"
            ]
            
            for url in url_variations:
                try:
                    # Try GET first (common for publishing triggers)
                    response = self.session.get(url)
                    if response.status_code == 200:
                        print("✓ Successfully created/updated MARC record (GET)")
                        return True
                    
                    # Try POST if GET fails
                    response = self.session.post(url)
                    if response.status_code == 200:
                        print("✓ Successfully created/updated MARC record (POST)")
                        return True
                        
                except Exception as e:
                    continue
            
            # If all variations fail, show the last error
            print(f"✗ Failed to create/update MARC record: {response.status_code}")
            if response.text:
                print(f"Response: {response.text[:200]}...")
            return False
                
        except Exception as e:
            print(f"✗ Error creating/updating MARC record: {str(e)}")
            return False
    
    def close_session(self):
        """Close the session"""
        if self.session:
            self.session.close()
            self.authenticated = False
