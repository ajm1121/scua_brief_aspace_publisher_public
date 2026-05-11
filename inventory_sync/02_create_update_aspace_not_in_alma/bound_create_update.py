import json
import os
import sys
from io import StringIO
from datetime import datetime
from xml.etree import ElementTree as ET

# Get the current date in the required format for Alma
current_date = datetime.now().strftime('%Y-%m-%dZ')

#gets the config file from the parent directory 
current = os.path.dirname(os.path.realpath(__file__))
parent = os.path.dirname(current)
sys.path.append(parent)

from config import pathway
from functions import get_resource_id
from functions import confirm_resource_id_02
from functions import objRec
from functions import almaRec
from functions import objPost
from functions import almaPut
from functions import almaPost
from functions import almaPutXml
from functions import log_error_to_csv
from functions import find_file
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

#Update item function
def almaItemUpdate(x, y, z):
    if x is None:
        log_error_to_csv('Alma API Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
        print("An error occurred with the API call. Logged the error message.")
        errors["alma_api_400_status"] += 1
        return y
    else:               
        x['item_data']['description'] = f'{aspType} {aspInd}'
        if 'Unarranged' in topRec['type'] or 'Restricted' in topRec['type']:
            #print('Unarranged policy')
            x['item_data']['policy']['value'] = 'Unarranged'
            x['item_data']['policy']['desc'] = 'Unarranged'
        else:
            #print('Default policy')
            x['item_data']['policy']['value'] = ''
            x['item_data']['policy']['desc'] = ''
        revAlmaItem = almaPut(f'bibs/{z}/holdings/{topRec["ils_holding_id"]}/items/{topRec["ils_item_id"]}', x)
        y += 1
    return y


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
    resource_id = get_resource_id("Input the resource id you would like to process: ")

confirm_id, confirm_title, confirm = confirm_resource_id_02(resource_id, c)
if confirm:   
    #Get some basic variables to be used throughout
    resRec = objRec(f'/repositories/2/resources/{resource_id}', c)
    aspMms = resRec['user_defined']['string_2']

    
    #Get an array of top containers attached to the resource
    topSearch = objRec(f'/repositories/2/top_containers/search?type[]=resource&q=/repositories/2/{resource_id} {confirm_id} {confirm_title}', c)
    topSearchArray= topSearch['response']['docs']
    
    #Loop through each top container in the returned array
    for doc in topSearchArray:
        records_run += 1
        topRec = objRec(doc['uri'], c)
        #Confirm that the collection identifier is in the returned search result (also works for multiple collection boxes, which return an array of identifiers)        
        #This section handles single collection containers:
        if confirm_id in doc['collection_identifier_stored_u_sstr'] and len(doc['collection_identifier_stored_u_sstr']) == 1:
            almaHoldings = almaRec(f'bibs/{aspMms}/holdings', '')
            almaHoldId = almaHoldings['holding'][0]['holding_id']
            aspType = topRec['type']
            aspInd = topRec['indicator']
            
            #Update existing Alma item records based on ASpace if the item record already exists            
            if 'ils_item_id' in topRec:              
                update_attempts +=1
                print(f"ils id found for {topRec['uri']}")
                #print(resRec['user_defined']['string_2'])                
                almaItem = almaRec(f'bibs/{aspMms}/holdings/{topRec["ils_holding_id"]}/items/{topRec["ils_item_id"]}','')
                if almaItem is None:
                    log_error_to_csv('Alma API Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                    print("An error occurred with the API call. Logged the error message.")
                    errors["alma_api_400_status"] += 1
                else:               
                    almaItem['item_data']['description'] = f'{aspType} {aspInd}'
                    if 'Unarranged' in topRec['type'] or 'Restricted' in topRec['type']:
                        #print('Unarranged policy')
                        almaItem['item_data']['policy']['value'] = 'Unarranged'
                        almaItem['item_data']['policy']['desc'] = 'Unarranged'
                    else:
                        #print('Default policy')
                        almaItem['item_data']['policy']['value'] = ''
                        almaItem['item_data']['policy']['desc'] = ''
                    revAlmaItem = almaPut(f'bibs/{aspMms}/holdings/{topRec["ils_holding_id"]}/items/{topRec["ils_item_id"]}', almaItem)
                    successful_updates += 1
                           
            #For single collection containers without item records, create a new item record based on ASpace top containers and updated the top container record with ils item and holding ids
            else:
                create_attempts +=1
                print(f"No ils item id found for {topRec['uri']}, creating Alma item record")
                #Open the item record body for edits
                script_dir = os.path.dirname(__file__)  # Gets the directory where the body template is located
                json_path = os.path.join(script_dir, 'alma_body.json')
                with open(json_path, 'r') as template_file:
                    data = json.load(template_file)
                    data['link'] = f'https://api-na.hosted.exlibrisgroup.com/almaws/v1/bibs/{aspMms}'
                    data['holding_data']['link'] = f'https://api-na.hosted.exlibrisgroup.com/almaws/v1/bibs/{aspMms}/holdings/{almaHoldId}'
                    data['holding_data']['holding_id'] = almaHoldId
                    data['item_data']['barcode'] = topRec['barcode']
                    if 'Unarranged' in topRec['type'] or 'Restricted' in topRec['type']:
                        data['item_data']['policy']['value'] = 'Unarranged'
                        data['item_data']['policy']['desc'] = 'Unarranged'
                    else:
                        data['item_data']['policy']['value'] = ''
                        data['item_data']['policy']['desc'] = '' 
                    data['item_data']['arrival_date'] = current_date
                    data['item_data']['description'] = f'{aspType} {aspInd}'
                    
                    #Create the new Alma item
                    newAlmaItem = almaPost(f'bibs/{aspMms}/holdings/{almaHoldId}/items', data)
                    if newAlmaItem is None:
                        log_error_to_csv('Alma API Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                        print("An error occurred with the API call to create the new item record. Logged the error message.")
                        errors["alma_api_400_status"] += 1
                    else:
                        #Update the top container record with the new ils item id and holding id
                        ilsId = newAlmaItem['item_data']['pid']
                        topRec["ils_item_id"] = ilsId
                        topRec["ils_holding_id"] = almaHoldId
                        newTop = objPost(doc['uri'], topRec, c)
                        successful_creates +=1

        #Script to handle a multi-collection top container with only one resource based on presence of string "[35025" in the top container indicator field (doc['indicator_u_icusort']) or any other boundwith scenario.  In both cases, the boundwith item and suppressed bib record must already exist in Alma.
        elif (confirm_id in doc['collection_identifier_stored_u_sstr'] and ((len(doc['collection_identifier_stored_u_sstr']) == 1 and '[350250' in doc['indicator_u_icusort']) or (len(doc['collection_identifier_stored_u_sstr']) > 1))):
           
            #Get the mms id for the suppressed boundwith
            aspBarc = topRec['barcode']
            almaItem = almaRec('items', f'&item_barcode={aspBarc}')
            boundMms = almaItem['bib_data']['mms_id']
            aspType = topRec['type']
            aspInd = topRec['indicator']
            if 'ils_item_id' in topRec:              
                update_attempts +=1
                
                #Update existing Alma item records based on ASpace (note that existence of the item in Alma is assumed in the boundwith scenario and special handling is required if the boundwith items does not yet exist.)
                print(f"ils id found for {topRec['uri']}")
                #print(resRec['user_defined']['string_2'])                
                successful_updates = almaItemUpdate(almaItem, successful_updates, boundMms)
                
                #Test existence of mms for record and update existing boundwith record based on ASpace if needed
                almaBoundBib = almaRecXml(f'bibs/{boundMms}', '')
                almaRecBib = almaRecXml(f'bibs/{aspMms}', '')
                #print(almaBoundBib)
                if almaBoundBib is not None:
                    #Now handle updates to the resource record bib
                    root2 = almaRecBib
                    # Define the XML strings for the 962 boundwith field
                    search_string2 = 'BoundWithRecord'
                    bound_962_string = '<datafield ind1=" " ind2=" " tag="962"><subfield code="a">BoundWithRecord</subfield><subfield code="9">local</subfield></datafield>'
                    # Check if the 962 element exists and append if not found
                    if not element_exists(root2, search_string2):
                        if append_new_xml_element(root2, bound_962_string):
                            updated_xml2 = ET.tostring(root2, encoding='UTF-8', method='xml')
                            #print (f"\n\n\n{updated_xml2}\n\n\n")
                            # Make the API PUT call to updated the resource bibwith updated XML for 962
                            print(f"Attempting to update xml for resource bib {aspMms}.")
                            response = almaPutXml(f'bibs/{aspMms}', updated_xml2)
                            #response = almaPut962(aspMms)

                            if response:
                                print("BoundWithRecord 962 update successful!")
                                #print(response)
                            else:
                                print("Failed to create 962 via API.")
                                print(response)
                                log_error_to_csv('Alma Boundwith Error appending 962', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                                errors["boundwith_issues"] += 1 
                        else:
                            print("Failed to append new 962 element.")
                            log_error_to_csv('Alma Boundwith Error appending 962', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                            errors["boundwith_issues"] += 1
                    else:
                        print("962 already exists in resource bib.")
                    
                    root = almaBoundBib
                    # Define what string you're looking for and the XML to append if it's not found
                    search_string = str(aspMms)
                    new_xml_string = f'<datafield ind1="1" ind2=" " tag="774"><subfield code="t">{confirm_id} {confirm_title}</subfield><subfield code="w">{aspMms}</subfield></datafield>'
                    if not element_exists(root, search_string):
                        if append_new_xml_element(root, new_xml_string):
                            updated_xml = ET.tostring(root, encoding='UTF-8', method='xml')
                            #print (f"\n\n\n{updated_xml}\n\n\n")
                            # Make the API PUT call with updated XML
                            print("Attempting to update xml for suppressed boundwith.")
                            response = almaPutXml(f'bibs/{boundMms}', updated_xml)
                            if response:
                                print("Suppressed boundwith update successful!")
                            else:
                                log_error_to_csv('Alma Boundwith Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                                print("Failed to update boundwith record via API.")
                                errors["boundwith_issues"] += 1                               
                        else:
                            log_error_to_csv('Alma Boundwith Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                            print("Failed to update boundwith record via API.")
                            errors["boundwith_issues"] += 1 
                    else:
                        updated_xml = ET.tostring(root, encoding='unicode')
                        print("No changes made to boundwith record.")
                    
                    
                else:
                    print("Error retrieving XML data for the boundwith.")
                    log_error_to_csv("Cannot retrieve XML for boundwith record from Alma", doc['uri'], error_log_path)
                    errors['boundwith issues'] += 1
                    
            else:
                log_error_to_csv("Boundwith item record not yet in alma, create the boundwith item first", doc['uri'], error_log_path)
                print("Boundwith item record not yet in alma, create the boundwith item first")
                errors['boundwith issues'] += 1
        
        #Error handling when resource ID not found
        else:
            log_error_to_csv("Matching resource ID not found for top container based on search", doc['uri'], error_log_path)
            print('Matching resource ID not found for top container based on search. Error logged.') 
            errors["collection_id_not_matched"] += 1

print(f"\nSummary Report:\n- Top Containers Run: {records_run}\n- Update Attempts: {update_attempts}\n- Successful Updates: {successful_updates}\n- Create Attempts: {create_attempts}\n- Successful Item Creations: {successful_creates}\n")
print("Error Report:")
for error_type, count in errors.items():
    print(f"- {error_type.replace('_', ' ').title()} Errors: {count}")
print("")