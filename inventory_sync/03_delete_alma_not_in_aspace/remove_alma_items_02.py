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
from functions import confirm_resource_id_03
from functions import objRec
from functions import almaRec
from functions import almaDelete
from functions import log_error_to_csv
from functions import find_file

# Initialize lists to keep track of PIDs
items_to_delete = []
items_to_keep = []

# Error logging and reporting set up
error_log_path = os.path.join(current, 'error_log.csv')
summary_report_path = os.path.join(current, 'summary_report.csv')  # Path for the summary report file

kept_items = 0
deletions = 0
errors = {"alma_api_400_status": 0, "no_ils_item_id_in_top_container": 0, "collection_id_not_matched": 0}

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
resRec = objRec(f'/repositories/2/resources/{resource_id}', c)
confirm_id, confirm_title, confirm = confirm_resource_id_03(resource_id, c)
if confirm:
    print(f"Resource ID {resource_id} confirmed. Proceeding to the next step...")
    almaMMS = resRec['user_defined']['string_2']
    almaHold = almaRec(f'bibs/{almaMMS}/holdings','')
    if almaHold is None:
        log_error_to_csv('Alma API Error', f'An error occurred with the API call. {resRec["uri"]}', error_log_path)
        print("An error occurred with the API call. Logged the error message.")
        errors["alma_api_400_status"] += 1
    else:
        if len(almaHold['holding']) == 1:
            #print('1 holding, get items')
            offset = 0
            total_records = None
            limit = 100

            # Continue fetching records in batches until all are processed
            while total_records is None or offset < total_records:
                almaItems = almaRec(f'bibs/{almaMMS}/holdings/{almaHold["holding"][0]["holding_id"]}/items', f'&limit={limit}&offset={offset}')
                
                if total_records is None:
                    # Initialize total_records on the first iteration
                    total_records = almaItems['total_record_count']
                
                print(f"{almaItems['total_record_count']} item records total in Alma")
                for itemRec in almaItems['item']:
                    pid = itemRec["item_data"]["pid"]
                    call_number = itemRec["holding_data"]["permanent_call_number"]
                    title = itemRec["bib_data"]["title"].replace('"', '""')  # Escaping double quotes for CSV
                    description = itemRec["item_data"]["description"].replace('"', '""')  # Same here
                    barcode = itemRec["item_data"]["barcode"]
                        
                    item_str = f'"{pid}","{call_number}","{title}","{description}","{barcode}"'

                    aspSearch = objRec(f'/repositories/2/top_containers/search?type[]=top_containers&q={pid}', c)

                    if aspSearch['response']['numFound'] == 0:
                        items_to_delete.append(item_str)
                        
                        itemDel = almaDelete(f'bibs/{almaMMS}/holdings/{almaHold["holding"][0]["holding_id"]}/items/{itemRec["item_data"]["pid"]}')
                        if itemDel:  # Check if deletion was successful
                            deletions += 1
                        else:
                            print("Deletion was not successful.")
                    else:
                        items_to_keep.append(item_str)
                        kept_items += 1
    
                # Adjust offset for the next batch of records
                offset += limit
        else:
            print('multiple holdings, handle manually')
            log_error_to_csv("MMS ID returns a record with multiple holdings.  Investigate further", almaMMS, error_log_path)
            print('MMS returned multiple holdings. Error logged.') 
            errors["multiple_holdings"] += 1

print(f"\nSummary Report:\n- Kept Items: {kept_items}\n- Deletions: {deletions}\n")
print("Error Report:")
for error_type, count in errors.items():
    print(f"- {error_type.replace('_', ' ').title()} Errors: {count}")
print("")
    
with open(summary_report_path, 'w', newline='', encoding='utf-8') as report_file:
    # Write headers
    report_file.write('"Action","PID","Call Number","Title","Description","Barcode"\n')
    
        # Write the kept items
    for item in items_to_delete:
        report_file.write(f'"Delete",{item}\n')

    for item in items_to_keep:
        report_file.write(f'"Keep",{item}\n')

print(f"Summary report written to {summary_report_path}\n")