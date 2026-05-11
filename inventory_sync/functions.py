import requests
import json
import config
import csv
import os
from datetime import datetime
from xml.etree import ElementTree as ET

def aspace_login():
    """Log into ArchivesSpace and return session token"""
    try:
        # Check if we already have a session from the main application
        # Look in multiple possible locations for the session file
        possible_session_files = [
            './login_materials/current_sess.txt',
            '../login_materials/current_sess.txt',
            '../../login_materials/current_sess.txt'
        ]
        
        session_token = None
        for session_file in possible_session_files:
            if os.path.exists(session_file):
                with open(session_file, 'r') as f:
                    session_token = f.read().strip()
                if session_token:
                    break
        
        if session_token:
            # Save session token for use in inventory sync tools
            with open('./current_session.txt', 'w') as f:
                f.write(session_token)
            return (1, 'Using existing session from main application')
        
        # Fallback to original login if no existing session
        # Validate configuration
        if not config.config.is_configured():
            missing = config.config.validate()
            return (0, f"Configuration incomplete. Missing: {', '.join(missing)}")
        
        url = f"{config.aspacebaseurl}/users/{config.aspaceusername}/login?password={config.aspacepassword}"
        payload = ""
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, headers=headers, data=payload, timeout=30)
        
        # Check for HTTP errors
        if response.status_code >= 400:
            return (0, f"HTTP {response.status_code}: {response.text}")
        
        try:
            data = response.json()
            if 'session' in data:
                # Save session token for use in other tools
                with open('./current_session.txt', 'w') as f:
                    f.write(data["session"])
                return (1, 'Authentication successful')
            else:
                return (0, "Invalid response format - no session token")
        except json.JSONDecodeError:
            return (0, "Invalid JSON response from server")
            
    except requests.exceptions.Timeout:
        return (0, "Connection timeout - check your network connection")
    except requests.exceptions.ConnectionError:
        return (0, "Connection error - check your ArchivesSpace URL and network connectivity")
    except Exception as e:
        return (0, f"Unexpected error: {str(e)}")

def objRec(x, sess):
    """Retrieve an ASpace object where x is an ASpace uri"""
    try:
        url = config.aspacebaseurl + x
        headers = {
            'X-ArchivesSpace-Session': sess,
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': '*/*'
        }
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return json.loads(response.text)
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except json.JSONDecodeError:
        raise Exception("Invalid JSON response")
    except Exception as e:
        raise Exception(f"Error retrieving ASpace object: {str(e)}")

def objPost(x, y, sess):
    """Update an ASpace object where x is an ASpace uri and y is the json object body to be passed"""
    try:
        url = config.aspacebaseurl + x
        payload = json.dumps(y)
        headers = {
            'X-ArchivesSpace-Session': sess,
            'Content-Type': 'application/json'
        }
        response = requests.post(url, headers=headers, data=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return json.loads(response.text)
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except json.JSONDecodeError:
        raise Exception("Invalid JSON response")
    except Exception as e:
        raise Exception(f"Error updating ASpace object: {str(e)}")


def _alma_url(path, query_suffix=''):
    """Build Alma API URL with exactly one slash between base and path (avoids 404 SERVICE_NOT_FOUND)."""
    base = config.almabaseurl.rstrip('/')
    path = path.lstrip('/')
    return f"{base}/{path}?apikey={config.almaapikey}{query_suffix}"


def almaRec(x, y):
    """API call to get objects from Alma where x is path variables and y is query variables"""
    try:
        url = _alma_url(x, y)
        headers = {
            'Accept': 'application/json'
        }
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return json.loads(response.text)
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except json.JSONDecodeError:
        raise Exception("Invalid JSON response")
    except Exception as e:
        raise Exception(f"Error retrieving Alma object: {str(e)}")

def almaRecXml(x, y):
    """API call to get xml version of an Alma object"""
    try:
        url = _alma_url(x, y)
        headers = {
            'Accept': 'application/xml'
        }
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        try:
            return ET.fromstring(response.content)
        except ET.ParseError as e:
            raise Exception(f"Error parsing XML: {e}")
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except Exception as e:
        raise Exception(f"Error retrieving Alma XML object: {str(e)}")

def almaPut(x, y):
    """Update an Alma Object where x is the path variable and y is the body to update"""
    try:
        url = _alma_url(x)
        payload = json.dumps(y)
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        response = requests.put(url, headers=headers, data=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return json.loads(response.text)
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except json.JSONDecodeError:
        raise Exception("Invalid JSON response")
    except Exception as e:
        raise Exception(f"Error updating Alma object: {str(e)}")

def almaPutXml(x, y):
    """Update an Alma XML object where x is the path variable and y is the body to update"""
    try:
        url = _alma_url(x)
        payload = y
        headers = {
            'Accept': 'application/xml',
            'Content-Type': 'application/xml; charset=UTF-8'
        }
        response = requests.put(url, headers=headers, data=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return response.text
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except Exception as e:
        raise Exception(f"Error updating Alma XML object: {str(e)}")
    
def almaPost(x, y):
    """Create an Alma json Object where x is the path variable and y is the body to update"""
    try:
        url = _alma_url(x)
        payload = json.dumps(y)
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        response = requests.post(url, headers=headers, data=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return json.loads(response.text)
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except json.JSONDecodeError:
        raise Exception("Invalid JSON response")
    except Exception as e:
        raise Exception(f"Error creating Alma object: {str(e)}")

def almaPostXml(x, y):
    """Create an Alma XML object where x is the path variable and y is the body to update"""
    try:
        url = _alma_url(x)
        payload = y
        headers = {
            'Accept': 'application/xml',
            'Content-Type': 'application/xml'
        }
        response = requests.post(url, headers=headers, data=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        return response.text
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except Exception as e:
        raise Exception(f"Error creating Alma XML object: {str(e)}")

def almaDelete(x):
    """Delete an Alma Object where x is the path"""
    try:
        url = _alma_url(x, "&holdings=delete")
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        response = requests.delete(url, headers=headers, timeout=30)
        
        if response.status_code == 204:
            return True  # Successful deletion
        else:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
    except requests.exceptions.Timeout:
        raise Exception("Request timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Connection error")
    except Exception as e:
        raise Exception(f"Error deleting Alma object: {str(e)}")
        
def validate_session(sess):
    """Validate that the ArchivesSpace session is still active"""
    try:
        # Try to access a simple endpoint to test the session
        test_response = objRec('/repositories/2/resources/1', sess)
        return True
    except Exception as e:
        if "401" in str(e) or "403" in str(e) or "unauthorized" in str(e).lower():
            return False
        # For other errors, we'll assume the session might still be valid
        return True

def get_resource_id(prompt):
    """Ask for resource id input with validation"""
    while True:
        try:
            resource_id = int(input(str(prompt)))
            return resource_id
        except ValueError:
            print("Invalid input. Please enter a valid number.")



#Error logging function
def log_error_to_csv(error_type, message, filepath="error_log.csv"):
    """
    Logs an error message to a CSV file.
    :param error_type: A short string describing the type of error.
    :param message: Detailed error message.
    :param filepath: Path to the CSV log file. Defaults to "error_log.csv".
    """
    with open(filepath, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([datetime.now(), error_type, message])

#Find a file (for troubleshooting getting the session)
#def find_file(start_path, filename):
    # Use glob.glob to search for the file in the directory and its subdirectories
    # The pattern '**' matches any files and, when used with recursive=True,
    # will search all subdirectories as well.
 #   for file_path in glob.glob(start_path + '/**/' + filename, recursive=True):
 #       return file_path  # Return the first match
    

def find_file(start_path, filename):
    # Walk through the directory and its subdirectories
    for dirpath, dirnames, filenames in os.walk(start_path):
        if filename in filenames:
            return os.path.join(dirpath, filename)  # Return the full path of the found file
    return None  # Return None if the file is not found

#Search for an element
def element_exists(xml_root, search_string):
    for elem in xml_root.iter():
        if elem.text and search_string in elem.text:
            print(f"Element with '{search_string}' found.")
            return True
    return False

def append_new_xml_element(xml_root, new_xml_string):
    """Append a new XML element to the specified XML root."""
    try:
        # Create the new element from the string (no need for a dummy root if well-formed)
        new_element = ET.fromstring(new_xml_string)
        # Find the <record> tag within the XML root
        record_tag = xml_root.find('.//record')       
        # If the <record> tag is found, append the new element to it
        if record_tag is not None:
            record_tag.append(new_element)
            print("New element appended to <record> tag.")
            return True
        else:
            print("No <record> tag found. Unable to append new element.")
            return False
    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")
        return False

#Function to extract the a field that only occurs once from xml
def extract_id_value(xml_string, search_string):
    try:
        # Parse the XML string
        root = ET.fromstring(xml_string)
        
        # Find the 'holding_id' element
        id_element = root.find(search_string)
        if id_element is not None:
            # Retrieve the text content of the 'holding_id' element
            idValue = id_element.text
            print(f"Holding ID: {idValue}")
            return idValue
        else:
            print(f"No {search_string} element found")
            return None
    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")
        return None

#Function to confirm the resource is correct for tool 01
def confirm_resource_id_01(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will add or edit Alma item and holding ids for all top containers attached to the input resource record. This cannot be undone. Before beginning, please confirm that the resource to update is:{nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the resource is correct for tool 02
def confirm_resource_id_02(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will overwrite Alma item records based on ArchivesSpace inventory for the resource record supplied. This cannot be undone. Before beginning, please confirm that the resource to update is: {nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the resource is correct for tool 03
def confirm_resource_id_03(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will delete all Alma item records that are attached to the bib record in Alma but not attached to the input resource record. This cannot be undone. Before beginning, please confirm that the resource to update is:{nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the top container is correct for boundwith creation tool
def confirm_resource_id_04(x, sess):
    try:
        resCheck = objRec(f'/repositories/2/top_containers/{x}', sess)
        resType = resCheck['type']
        resId = resCheck['indicator']
        nl = "\n"
        while True:
            confirmation = input(f"This script will create a suppressed bibliographic record, holding, and item record based on the supplied top container.  Confirm that you really want to do that based on this top container:{nl}      {resType} {resId}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resType, resId, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resType, resId, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving top container {x}: {e}")
        print("This could be due to:")
        print("  - Invalid top container ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the resource is correct for tool 03
def confirm_resource_id_05(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will create a report of all Alma item records that are attached to the bib record in Alma but not attached to the input resource record that could be deleted so the inventory matches between Alma and ArchivesSpace. Before beginning, please confirm that the resource to update is:{nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the top container is correct for holding tool
def confirm_resource_id_06(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will add or edit the 866 in the Alma holdings note for the resource based on the publish status of the record. This cannot be undone. Before beginning, please confirm that the resource to update is:{nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False

#Function to confirm the resource is correct
def confirm_resource_id_07(resource_id, sess):
    try:
        resCheck = objRec(f'/repositories/2/resources/{resource_id}', sess)
        resTitle = resCheck['title']
        resId = resCheck['id_0']
        nl = "\n"
        while True:
            confirmation = input(f"This script will create event records for the resource provided. This cannot be undone. Before beginning, please confirm that the resource to update is:{nl}      {resId} {resTitle}{nl}(Y/N): ").strip().lower()
            if confirmation == 'y':
                return resId, resTitle, True
            elif confirmation == 'n':
                print("Thank you, goodbye.")
                return resId, resTitle, False        
            else:
                print("Invalid input. Please enter 'Y' for yes or 'N' for no.")
    except Exception as e:
        print(f"\n[ERROR] Error retrieving resource {resource_id}: {e}")
        print("This could be due to:")
        print("  - Invalid resource ID")
        print("  - ArchivesSpace authentication issues")
        print("  - Network connectivity problems")
        print("  - ArchivesSpace server being unavailable")
        print("\nPlease check your configuration and try again.")
        return None, None, False