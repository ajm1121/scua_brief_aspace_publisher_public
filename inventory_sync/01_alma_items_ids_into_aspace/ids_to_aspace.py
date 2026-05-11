import os
import sys
from io import StringIO


#gets the config file from the parent directory 
current = os.path.dirname(os.path.realpath(__file__))
parent = os.path.dirname(current)
sys.path.append(parent)

# Now you can import the config module
from config import pathway
from functions import get_resource_id
from functions import confirm_resource_id_01
from functions import objRec
from functions import almaRec
from functions import objPost
from functions import log_error_to_csv
from functions import find_file
from functions import validate_session

# Error logging and reporting set up
error_log_path = os.path.join(current, 'error_log.csv')
update_attempts = 0
successful_updates = 0
errors = {"alma_api_failure_probably_no_matching_item_barcode": 0, "no_barcode_in_top_container": 0, "collection_id_not_matched": 0}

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

# Validate the session before proceeding
print("[LOCK] Validating ArchivesSpace session...")
if not validate_session(c):
    print("[ERROR] ArchivesSpace session is invalid or expired.")
    print("Please run the main interface again to re-authenticate.")
    sys.exit(1)
print("[OK] ArchivesSpace session is valid.")

#get the current session token 
# session_file_path = os.path.join(pathway, 'scua_aspace_alma_worldcat_tools', 'current_session.txt')
# with open(session_file_path, 'r') as s:
#     c = s.read()

# Get resource ID from command line argument or prompt user
if len(sys.argv) > 1:
    try:
        resource_id = int(sys.argv[1])
        print(f"Using resource ID from command line: {resource_id}")
    except ValueError:
        print("Invalid resource ID provided. Please provide a valid number.")
        sys.exit(1)
else:
    resource_id = get_resource_id("01_Alma IDs to ASpace- Input the resource id you would like to sync: ")

confirm_id, confirm_title, confirm = confirm_resource_id_01(resource_id, c)

# Check if confirmation failed due to API errors
if confirm_id is None or confirm_title is None:
    print("[ERROR] Cannot proceed due to API errors. Please check your configuration and try again.")
    sys.exit(1)

if confirm:
    print(f"Resource ID {resource_id} confirmed. Proceeding to the next step...")
    try:
        topSearch = objRec(f'/repositories/2/top_containers/search?type[]=resource&q=/repositories/2/{resource_id} {confirm_id} {confirm_title}', c)
        #print(topSearch)
        topSearchArray= topSearch['response']['docs']
        for doc in topSearchArray:
            update_attempts += 1
            print (f"{doc['uri']}  {doc['collection_identifier_stored_u_sstr']}")       
            #Confirm that the collection identifier is in the returned search result (also works for multiple collection boxes, which return an array of identifiers)
            if confirm_id in doc['collection_identifier_stored_u_sstr']:
                #print('resource id found for tc')
                try:
                    topRec = objRec(doc['uri'], c)
                    
                    if 'barcode' in topRec:
                        #print('barcode present')
                        aspaceBarc= topRec['barcode']
                        print(aspaceBarc)
                        #Search for that barcode in Alma
                        try:
                            almaItem = almaRec('items', f'&item_barcode={aspaceBarc}')
                            if almaItem is None:
                                log_error_to_csv('Alma API Error', f'An error occurred with the API call. {doc["uri"]}', error_log_path)
                                print("An error occurred with the API call. This probably means that the barcode did not return a match in Alma or the Alma API could not connect.")
                                errors["alma_api_failure_probably_no_matching_item_barcode"] += 1
                                if 'ils_item_id' in topRec:
                                    if 'ils_item_id' in topRec: 
                                        #print('remove ils_item_id')
                                        del topRec['ils_item_id']
                                    if 'ils_holding_id' in topRec:
                                        #print('remove_ils_holding_id')960
                                        del topRec['ils_holding_id']
                                    try:
                                        revTop = objPost(doc['uri'], topRec, c)
                                        print (revTop['uri'] + " " + revTop['status'] + " to remove ils and holding ids")
                                    except Exception as e:
                                        print(f"Error updating top container to remove IDs: {e}")
                                        log_error_to_csv('Update Error', f'Failed to remove IDs from {doc["uri"]}: {e}', error_log_path)
                                else:
                                    print ('No ils item id in top container.')
                            else:
                                #print(f"{almaItem['holding_data']['holding_id']} {almaItem['item_data']['pid']} {almaItem['item_data']['barcode']}")

                                #update or create an ils_item_id and ils_holding_id field based on Alma
                                topRec['ils_item_id'] = almaItem['item_data']['pid']
                                topRec['ils_holding_id'] = almaItem['holding_data']['holding_id']
                                #print(topRec)
                                try:
                                    topPost = objPost(doc['uri'], topRec, c)
                                    #print(topPost)
                                    # Upon a successful update (you'll need to define the success criteria, perhaps based on the response of objPost)
                                    successful_updates += 1
                                except Exception as e:
                                    print(f"Error updating top container with Alma IDs: {e}")
                                    log_error_to_csv('Update Error', f'Failed to update {doc["uri"]} with Alma IDs: {e}', error_log_path)
                        except Exception as e:
                            print(f"Error searching Alma for barcode {aspaceBarc}: {e}")
                            log_error_to_csv('Alma API Error', f'Error searching Alma for barcode {aspaceBarc}: {e}', error_log_path)
                            errors["alma_api_failure_probably_no_matching_item_barcode"] += 1
                    else:    
                        log_error_to_csv("No barcode field in top container record", doc['uri'], error_log_path)
                        print('No barcode field in top container record. Error logged.') 
                        errors["no_barcode_in_top_container"] += 1
                except Exception as e:
                    print(f"Error retrieving top container {doc['uri']}: {e}")
                    log_error_to_csv('ASpace API Error', f'Error retrieving top container {doc["uri"]}: {e}', error_log_path)
            else:
                log_error_to_csv("Matching resource ID not found for top container based on search", doc['uri'], error_log_path)
                print('Matching resource ID not found for top container based on search. Error logged.') 
                errors["collection_id_not_matched"] += 1
    except Exception as e:
        print(f"Error searching for top containers: {e}")
        log_error_to_csv('Search Error', f'Error searching for top containers for resource {resource_id}: {e}', error_log_path)
else:
    print("Operation cancelled by user.")
    sys.exit(0)
 
print(f"\nSummary Report:\n- Update Attempts: {update_attempts}\n- Successful Updates: {successful_updates}\n")
print("Error Report:")
for error_type, count in errors.items():
    print(f"- {error_type.replace('_', ' ').title()} Errors: {count}")
print("")