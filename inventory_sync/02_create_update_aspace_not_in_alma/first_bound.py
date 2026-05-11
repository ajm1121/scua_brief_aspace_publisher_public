import requests
import json
import os
import sys
import time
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
from functions import confirm_resource_id_04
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

#Current date for control field
current_date = datetime.now().strftime("%y%m%d")

#Get the top container for the boundwith
# Get top container ID from user input (manual entry required)
top_id = get_resource_id("\nNote: THIS TOOL SHOULD ONLY BE USED WHEN A BOUNDWITH TOP CONTAINER DOES NOT YET EXIST IN ALMA.  This tool will create a boundwith record in Alma along with holdings and item record based on a top container in ASpace that you supply. ANY AND ALL resources attached to that container will be updated.\nAt present, the item record creation portion fails, and you will have to do that manually in Alma.\nInput the top container id you would like to create a boundwith for:")
topRec = objRec(f'/repositories/2/top_containers/{top_id}', c)
#print (topRec)
confirm_id, confirm_title, confirm = confirm_resource_id_04(top_id, c)
if confirm:
    #Check that it does not exist in Alma (by barcode)
    aspaceBarc = topRec['barcode']
    almaItem = almaRec('items', f'&item_barcode={aspaceBarc}')
    
    #Create the records if the item does not exist in Alma
    if almaItem is None:
        print("\n400 from Alma API means the barcode does not currently exist in Alma")
        print("The tool will now create the suppressed Bib record\n")
    #First create the suppressed bib record
        script_dir = os.path.dirname(__file__)
        xml_bibfile_path = os.path.join(script_dir, 'alma_bound_bib.xml')

        tree = ET.parse(xml_bibfile_path)
        root = tree.getroot()

        title_element = root.find('title')
        title_element.text = f"Multiple archival collections in a shared container with barcode {aspaceBarc}"

        record = root.find('.//record')

        controlfield_008 = root.find(".//controlfield[@tag='008']")
        original_value = controlfield_008.text
        new_value = current_date + original_value[6:]  # Append the rest of the original content after the date
        controlfield_008.text = new_value
        print(f"Updated controlfield 008: {controlfield_008.text}")

        datafield245 = record.find('.//datafield[@tag="245"]')
        sub245a = datafield245.find('.//subfield[@code="a"]')
        sub245a.text = f"Multiple archival collections in a shared container with barcode {aspaceBarc}"

        for resource in topRec['collection']:
            resRec = objRec(resource['ref'], c)
            resTitle = f"{resRec['id_0']} {resRec['title']}"
            resMms = resRec['user_defined']['string_2']

            datafield774 = ET.Element('datafield', attrib={'ind1': '1', 'ind2': ' ', 'tag': '774'})
            subfield_t = ET.SubElement(datafield774, 'subfield', attrib={'code': 't'})
            subfield_t.text = resTitle
            subfield_w = ET.SubElement(datafield774, 'subfield', attrib={'code': 'w'})
            subfield_w.text = resMms

            record.append(datafield774)
            #print("Appended 774 datafield:", ET.tostring(datafield774, encoding='unicode'))

            #Update the bib record for each resource by adding the 962 boundwith field if it is not already there
            almaRecBib = almaRecXml(f'bibs/{resMms}', '')
            root2 = almaRecBib
            bound_962_string = '<datafield ind1=" " ind2=" " tag="962"><subfield code="a">BoundWithRecord</subfield><subfield code="9">local</subfield></datafield>'

            # Check if the 962 element exists and append if not found
            if not element_exists(root2, 'BoundWithRecord'):
                if append_new_xml_element(root2, bound_962_string):
                    updated_xml2 = ET.tostring(root2, encoding='UTF-8', method='xml')

                    # Make the API PUT call to updated the resource bibwith updated XML for 962
                    print("Attempting to update xml for resource bib.")
                    response = almaPutXml(f'bibs/{resMms}', updated_xml2)
                    if response:
                        print("BoundWithRecord 962 update successful!")
                    else:
                        print("Failed to update 962 via API.")
                else:
                    print("Failed to append new 962 element.")
            else:
                print("962 already exists in resource bib.")

        # Print the entire XML for debugging
        xml_string = ET.tostring(root, encoding='UTF-8', method='xml')
        #print(xml_string)
        
        #This part will create the bib record.  Commented out for testing purposes.
        bibPost = almaPostXml('bibs', xml_string)
        #Get the mms from the new bib
        boundMms = extract_id_value(bibPost, 'mms_id')
        
        #This is just a test mms for creating the next sections
        #boundMms = 99901050467201852

    #Next, create the Alma holdings record
        script_dir2 = os.path.dirname(__file__)
        xml_holdfile_path = os.path.join(script_dir2, 'alma_bound_hold.xml')
        tree2 = ET.parse(xml_holdfile_path)
        root2 = tree2.getroot()

        recordHold = root2.find('.//record')

        #Edit the Holding 008
        controlfield_008Hold = root2.find(".//controlfield[@tag='008']")
        original_value2 = controlfield_008Hold.text
        new_value2 = current_date + original_value2[6:]  # Append the rest of the original content after the date
        controlfield_008Hold.text = new_value2
        #print(f"Updated controlfield 008: {controlfield_008Hold.text}")       

        #Edit the call number in the 852
        datafield852 = recordHold.find('.//datafield[@tag="852"]')
        sub852h = datafield852.find('.//subfield[@code="h"]')
        sub852h.text = f"[{aspaceBarc}]"
        
        xml_stringH = ET.tostring(root2, encoding='UTF-8', method='xml')
        #xml_stringH = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + xml_stringH
        print(xml_stringH)
        print("\nUse the Holding ID to locate the holding in Alma and create the item record.")
        
        #This section creates the holding record.  Commented out for testing.
        holdPost = almaPostXml(f'bibs/{boundMms}/holdings', xml_stringH)
        #print(holdPost)
        holdId = extract_id_value(holdPost, "holding_id")
        
        #Test holding id for creation of the next part.
        #holdId = 22457857410001852

    #Create the item record [CURRENTLY COMMENTED BECAUSE IT FAILS]
        '''script_dir3 = os.path.dirname(__file__)  # Gets the directory where the alma item json_body is located
        json_path = os.path.join(script_dir3, 'alma_body.json')
        with open(json_path, 'r') as template_file:
            #Delaying creation of the item record to try to deal with an error.
            time.sleep(30)
            data = json.load(template_file)
            data['link'] = f'https://api-na.hosted.exlibrisgroup.com/almaws/v1/bibs/{boundMms}'
            data['holding_data']['link'] = f'https://api-na.hosted.exlibrisgroup.com/almaws/v1/bibs/{boundMms}/holdings/{holdId}'
            data['holding_data']['holding_id'] = holdId
            data['item_data']['barcode'] = topRec['barcode']
            if 'Unarranged' in topRec['type'] or 'Restricted' in topRec['type']:
                data['item_data']['policy']['value'] = 'Unarranged'
                data['item_data']['policy']['desc'] = 'Unarranged'
            else:
                data['item_data']['policy']['value'] = ''
                data['item_data']['policy']['desc'] = '' 
            data['item_data']['arrival_date'] = current_date
            aspType = topRec['type']
            aspInd = topRec['indicator']
            data['item_data']['description'] = f'{aspType} {aspInd}'
            print(data)

            #Create the new Alma item
            newAlmaItem = almaPost(f'bibs/{boundMms}/holdings/{holdId}/items', data)
            print(newAlmaItem)
            if newAlmaItem is None:
                print("An error occurred with the API call to create the item record.")
            else:
                #Update the top container record with the new ils item id and holding id
                ilsId = newAlmaItem['item_data']['pid']
                topRec["ils_item_id"] = ilsId
                topRec["ils_holding_id"] = holdId
                newTop = objPost(topRec['uri'], topRec, c)'''

    #Event record?
    else:
        print ("Item already exists in Alma.")                                                             