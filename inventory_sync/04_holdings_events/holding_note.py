import os
import sys
from io import StringIO
from datetime import datetime
from xml.etree import ElementTree as ET

#gets the config file from the parent directory 
current = os.path.dirname(os.path.realpath(__file__))
parent = os.path.dirname(current)
sys.path.append(parent)

from config import pathway
from functions import get_resource_id
from functions import confirm_resource_id_06
from functions import objRec
from functions import almaRec
from functions import objPost
from functions import almaPut
from functions import almaPost
from functions import almaPutXml
from functions import almaPostXml
from functions import log_error_to_csv
from functions import find_file
from functions import extract_id_value
from functions import almaRecXml
from functions import element_exists
from functions import append_new_xml_element

# Error logging set up
error_log_path = os.path.join(current, 'error_log.csv')

#Get the current ASpace session (rebuilt to support multiple modes of distribution that were causing issues)
# Look for session file in multiple possible locations
possible_session_files = [
    './current_session.txt',
    '../current_session.txt',
    '../../current_session.txt',
    '../login_materials/current_sess.txt',
    '../../login_materials/current_sess.txt',
    f'{pathway}/scua_inventory_sync/current_session.txt'
]

session_file_path = None
for session_file in possible_session_files:
    if os.path.exists(session_file):
        session_file_path = session_file
        break

if session_file_path:
    #print(f"Session file found: {session_file_path}")
    # Now you can open and read the file
    with open(session_file_path, 'r') as file:
        c = file.read()
        #print(c)  # Or do whatever you need with the content
else:
    print("Current session file not found.")
    print("Please make sure you have run the main application first to establish a session.")
    sys.exit(1)

#reporting set up
records_run = 0
update_attempts = 0
create_attempts = 0
successful_updates = 0
successful_creates = 0
errors = {"alma_api_400_status": 0, "boundwith_issues": 0, "collection_id_not_matched": 0}

# Get resource ID from command line argument or prompt user
if len(sys.argv) > 1:
    try:
        resource_id = int(sys.argv[1])
        print(f"Using resource ID from command line: {resource_id}")
    except ValueError:
        print("Invalid resource ID provided. Please provide a valid number.")
        sys.exit(1)
else:
    resource_id = get_resource_id("Note: This tool will update the 866 holding note in Alma based on the publish status of the record in ASpace. \nInput the resource id you would like to update: ")

confirm_id, confirm_title, confirm = confirm_resource_id_06(resource_id, c)
if confirm:   
    #Get some basic variables to be used throughout
    resRec = objRec(f'/repositories/2/resources/{resource_id}', c)
    aspMms = resRec['user_defined']['string_2']
    aspStatus = resRec['publish']
    # Extract the title and call number from resRec
    linkTitle = resRec['title']
    linkCall = resRec['id_0']

    print(f'Publish status for {linkCall} {linkTitle} is {aspStatus}')
    records_run += 1
    # Get the Alma xml holding for the mms
    almaHoldings = almaRec(f'bibs/{aspMms}/holdings', '')
    almaHoldId = almaHoldings['holding'][0]['holding_id']
    almaHoldXml = almaRecXml(f'bibs/{aspMms}/holdings/{almaHoldId}', '')

    xml_str = ET.tostring(almaHoldXml, encoding='unicode')
    #print(xml_str)

    # Find the parent node of the datafield elements, which is likely 'record'
    record = almaHoldXml.find('.//record')

    # If the record is found, proceed with removing and adding 866 notes
    if record is not None:
        # Find and remove existing 866 notes
        update_attempts += 1
        for datafield in record.findall(".//datafield[@tag='866']"):
            record.remove(datafield)

        # Create the new 866 note with the link to the online finding aid
        new_datafield = ET.Element('datafield', {'tag': '866', 'ind1': '4', 'ind2': '1'})
        new_subfield = ET.SubElement(new_datafield, 'subfield', {'code': 'z'})

        # Add the link or notice depending on aspStatus
        if aspStatus:
            link_text = f"<a href='https://findingaids.example.edu{resRec['uri']}' target='_blank'>CONNECT TO THE ONLINE FINDING AID FOR THIS COLLECTION.</a>"
        else:
            # Extract the title and call number from resRec
            linkTitle = resRec['title']
            linkCall = resRec['id_0']

            # Replace spaces with hyphens in both the title and call number
            linkTitle = linkTitle.replace(" ", "-").replace("'", "")
            linkCall = linkCall.replace(" ", "-")

            #Create the link
            link_text = f"UNARRANGED COLLECTION. UNAVAILABLE FOR USE. Inquiries regarding these materials should be submitted via the &lt;a href='https://library.example.edu/notice-interest-unprocessed-collections?title={linkTitle}&amp;callnumber={linkCall}' target='_blank'&gt;Notice of Interest in Unprocessed Collections form&lt;/a&gt;."

        new_subfield.text = link_text

        # Append the new datafield to the record element
        record.append(new_datafield)

        # Convert the modified XML back to string for confirmation
        updated_xml_str = ET.tostring(almaHoldXml, encoding='unicode')
        #print(updated_xml_str)
        updateAlmaHold = almaPutXml(f'bibs/{aspMms}/holdings/{almaHoldId}', updated_xml_str)
        # Check for success based on the almaPutXml function's response
        if updateAlmaHold is not None and 'error' not in updateAlmaHold.lower():
            # Assuming almaPutXml returns the response text on success
            successful_updates += 1  # Increment the successful updates counter
            print(f"Update successful for MMS ID {aspMms}, Holding ID {almaHoldId}")
        else:
            # Handle error or failure case
            print(f"Update failed for MMS ID {aspMms}, Holding ID {almaHoldId}")
    else:
        print("No 'record' element found in the XML")






print(f"\nSummary Report:\n- Holding Records Run: {records_run}\n- Update Attempts: {update_attempts}\n- Successful Updates: {successful_updates}\n")
print("Error Report:")
for error_type, count in errors.items():
    print(f"- {error_type.replace('_', ' ').title()} Errors: {count}")
print("")