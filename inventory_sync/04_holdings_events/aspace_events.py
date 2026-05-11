import os
import sys
import json
from io import StringIO
from datetime import datetime

# Get today's date in YYYY-MM-DD format
today_date = datetime.today().strftime('%Y-%m-%d')

#gets the config file from the parent directory 
current = os.path.dirname(os.path.realpath(__file__))
parent = os.path.dirname(current)
sys.path.append(parent)

from config import pathway
from functions import get_resource_id
from functions import confirm_resource_id_07
from functions import objRec
from functions import objPost
from functions import find_file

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

confirm_id, confirm_title, confirm = confirm_resource_id_07(resource_id, c)
if confirm:  
    resRec = objRec(f'/repositories/2/resources/{resource_id}', c)
    while True:  # This starts an infinite loop
        print("Select the event you wish to add:")
        print("1. MARC Created")
        print("2. MARC Revised")
        print("3. EAD Published")
        print("4. EAD Revised")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ")
    #Create a menu asking which event to add that can be run multiple times until all the desired events are added
        if choice == '1':
            script_dir = os.path.dirname(__file__)
            json_path = os.path.join(script_dir, 'event.json')
            with open(json_path, 'r') as template_file:
                data = json.load(template_file)
                data['event_type'] = 'MARC published'
                data['linked_agents'][0]['role'] = 'cataloger'
                data['linked_records'][0]['ref'] = resRec['uri']
                data['date']['begin'] = today_date

            #Create the event
            aspEvent = objPost('/repositories/2/events', data, c)
            print(aspEvent)
            print(data)
            print("MARC Created event added.")
        
        elif choice == '2':
            script_dir = os.path.dirname(__file__)
            json_path = os.path.join(script_dir, 'event.json')
            with open(json_path, 'r') as template_file:
                data = json.load(template_file)
                data['event_type'] = 'MARC revised'
                data['linked_agents'][0]['role'] = 'cataloger'
                data['linked_records'][0]['ref'] = resRec['uri']
                data['date']['begin'] = today_date
            #Create the event
            aspEvent = objPost('/repositories/2/events', data, c)
            print(aspEvent)
            print("MARC Revised event added.")
        elif choice == '3':
            script_dir = os.path.dirname(__file__)
            json_path = os.path.join(script_dir, 'event.json')
            with open(json_path, 'r') as template_file:
                data = json.load(template_file)
                data['event_type'] = 'EAD published'
                data['linked_agents'][0]['role'] = 'uploaded_by'
                data['linked_records'][0]['ref'] = resRec['uri']
                data['date']['begin'] = today_date
            #Create the event
            aspEvent = objPost('/repositories/2/events', data, c)
            print(aspEvent)
            print("EAD Published event added.")  # Add your logic for this action
        elif choice == '4':
            script_dir = os.path.dirname(__file__)
            json_path = os.path.join(script_dir, 'event.json')
            with open(json_path, 'r') as template_file:
                data = json.load(template_file)
                data['event_type'] = 'EAD revised'
                data['linked_agents'][0]['role'] = 'uploaded_by'
                data['linked_records'][0]['ref'] = resRec['uri']
                data['date']['begin'] = today_date
            #Create the event
            aspEvent = objPost('/repositories/2/events', data, c)
            print(aspEvent)
            print("EAD Revised event added.")  # Add your logic for this action
        elif choice == '5':
            print("Returning to the main menu.")
            break  # Exit the loop and return to the main menu
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")
