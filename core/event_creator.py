"""
Event Creator for ArchivesSpace Resource Publisher

This module handles creation of ArchivesSpace event records after external publishing operations.
"""

import json
import os
from datetime import datetime
from core.aspace_client import objRec, objPost


def _annif_event_attribution_url():
    """URL embedded in Annif-related event outcome notes (override via .env)."""
    return (os.getenv("ANNIF_EVENT_ATTRIBUTION_URL") or "https://github.com/natlibfi/annif").strip()


class EventCreator:
    """Handles creation of ArchivesSpace event records"""
    
    def __init__(self):
        """Initialize the event creator"""
        self.today_date = datetime.today().strftime('%Y-%m-%d')
        self.event_template = self._load_event_template()
        self.scripted_revision_template = self._load_scripted_revision_template()
        self.ai_subjects_agents_template = self._load_ai_subjects_agents_template()
    
    def _load_event_template(self):
        """Load the event template from JSON file"""
        try:
            script_dir = os.path.dirname(os.path.dirname(__file__))
            json_path = os.path.join(script_dir, 'event.json')
            with open(json_path, 'r') as template_file:
                return json.load(template_file)
        except Exception as e:
            print(f"Warning: Could not load event template: {str(e)}")
            return None
    
    def _load_scripted_revision_template(self):
        """Load the scripted revision event template from JSON file"""
        try:
            script_dir = os.path.dirname(os.path.dirname(__file__))
            json_path = os.path.join(script_dir, 'samples', 'scripted_revision_event_sample.json')
            with open(json_path, 'r') as template_file:
                return json.load(template_file)
        except Exception as e:
            print(f"Warning: Could not load scripted revision event template: {str(e)}")
            return None
    
    def _load_ai_subjects_agents_template(self):
        """Load the AI Subjects Agents event template from JSON file"""
        try:
            script_dir = os.path.dirname(os.path.dirname(__file__))
            json_path = os.path.join(script_dir, 'samples', 'ai_subj_event_sample.json')
            with open(json_path, 'r') as template_file:
                return json.load(template_file)
        except Exception as e:
            print(f"Warning: Could not load AI subjects agents event template: {str(e)}")
            return None
    
    def create_event(self, resource_id, event_type, agent_role="cataloger"):
        """Create an ArchivesSpace event record"""
        if not self.event_template:
            print("Error: Event template not available")
            return False
        
        try:
            # Get the resource record to get its URI
            resource_record = objRec(f'/repositories/2/resources/{resource_id}', None)
            if not resource_record:
                print(f"Error: Could not retrieve resource {resource_id}")
                return False
            
            resource_uri = resource_record.get('uri')
            if not resource_uri:
                print(f"Error: Resource {resource_id} has no URI")
                return False
            
            # Create event data from template
            event_data = self.event_template.copy()
            event_data['event_type'] = event_type
            event_data['linked_agents'][0]['role'] = agent_role
            event_data['linked_records'][0]['ref'] = resource_uri
            event_data['date']['begin'] = self.today_date
            
            # Create the event in ArchivesSpace
            result = objPost('/repositories/2/events', event_data, None)
            
            if result:
                print(f"✓ Created {event_type} event for resource {resource_id}")
                return True
            else:
                print(f"✗ Failed to create {event_type} event for resource {resource_id}")
                return False
                
        except Exception as e:
            print(f"Error creating event: {str(e)}")
            return False
    
    def check_existing_events(self, resource_id, event_type):
        """Check if an event of the specified type already exists for the resource"""
        try:
            # Get the resource record to get its URI
            resource_record = objRec(f'/repositories/2/resources/{resource_id}', None)
            if not resource_record:
                return False
            
            resource_uri = resource_record.get('uri')
            if not resource_uri:
                return False
            
            # Search for existing events linked to this resource
            # Note: This is a simplified check - in a full implementation,
            # you might want to search the events endpoint directly
            linked_events = resource_record.get('linked_events', [])
            
            for event_ref in linked_events:
                try:
                    event_record = objRec(event_ref['ref'], None)
                    if event_record and event_record.get('event_type') == event_type:
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            print(f"Error checking existing events: {str(e)}")
            return False
    
    def create_archives_west_event(self, resource_id, is_new=None):
        """Create an Archives West event (EAD published/revised)"""
        # If is_new is not specified, check for existing events
        if is_new is None:
            has_published = self.check_existing_events(resource_id, "EAD published")
            has_revised = self.check_existing_events(resource_id, "EAD revised")
            is_new = not (has_published or has_revised)
        
        event_type = "EAD published" if is_new else "EAD revised"
        agent_role = "uploaded_by"
        return self.create_event(resource_id, event_type, agent_role)
    
    def _resource_has_number_in_string1(self, resource_id):
        """Return True if the resource has a number in user_defined.string_1 (indicates prior MARC export)."""
        try:
            resource_record = objRec(f'/repositories/2/resources/{resource_id}', None)
            if not resource_record:
                return False
            user_defined = resource_record.get("user_defined") or {}
            string_1 = (user_defined.get("string_1") or "").strip()
            return len(string_1) > 0 and any(c.isdigit() for c in string_1)
        except Exception:
            return False

    def create_marc_event(self, resource_id, is_new=None):
        """Create a MARC event (MARC published/revised)"""
        # If is_new is not specified, determine from user_defined.string_1 first, then existing events
        if is_new is None:
            if self._resource_has_number_in_string1(resource_id):
                is_new = False  # Has OCLC/number in string_1 → revision
            else:
                has_published = self.check_existing_events(resource_id, "MARC published")
                has_revised = self.check_existing_events(resource_id, "MARC revised")
                is_new = not (has_published or has_revised)
        
        event_type = "MARC published" if is_new else "MARC revised"
        agent_role = "cataloger"
        return self.create_event(resource_id, event_type, agent_role)
    
    def create_scripted_revision_event(self, resource_id, outcome_note):
        """Create a Scripted Revision event record"""
        if not self.scripted_revision_template:
            print("Error: Scripted revision event template not available")
            return False
        
        # Truncate outcome_note to 500 characters if needed
        if len(outcome_note) > 500:
            outcome_note = outcome_note[:497] + "..."
        
        try:
            # Get the resource record to get its URI
            resource_record = objRec(f'/repositories/2/resources/{resource_id}', None)
            if not resource_record:
                print(f"Error: Could not retrieve resource {resource_id}")
                return False
            
            resource_uri = resource_record.get('uri')
            if not resource_uri:
                print(f"Error: Resource {resource_id} has no URI")
                return False
            
            # Create event data from template
            event_data = self.scripted_revision_template.copy()
            # Remove fields that shouldn't be in the POST request
            fields_to_remove = ['lock_version', 'created_by', 'last_modified_by', 
                              'create_time', 'system_mtime', 'user_mtime', 'uri']
            for field in fields_to_remove:
                event_data.pop(field, None)
            
            # Update fields
            event_data['outcome_note'] = outcome_note
            event_data['linked_records'][0]['ref'] = resource_uri
            event_data['date']['begin'] = self.today_date
            # Remove metadata fields from date object
            date_fields_to_remove = ['lock_version', 'created_by', 'last_modified_by',
                                    'create_time', 'system_mtime', 'user_mtime']
            for field in date_fields_to_remove:
                event_data['date'].pop(field, None)
            
            # Create the event in ArchivesSpace
            result = objPost('/repositories/2/events', event_data, None)
            
            if result:
                print(f"✓ Created Scripted Revision event for resource {resource_id}")
                return True
            else:
                print(f"✗ Failed to create Scripted Revision event for resource {resource_id}")
                return False
                
        except Exception as e:
            print(f"Error creating scripted revision event: {str(e)}")
            return False
    
    def create_ai_subjects_agents_event(self, resource_id, added_uris):
        """Create an AI Subjects Agents event record for Annif-added subjects/agents"""
        if not self.ai_subjects_agents_template:
            print("Error: AI subjects agents event template not available")
            return False
        
        if not added_uris:
            # No subjects/agents were added via Annif, so no event needed
            return True
        
        try:
            # Get the resource record to get its URI
            resource_record = objRec(f'/repositories/2/resources/{resource_id}', None)
            if not resource_record:
                print(f"Error: Could not retrieve resource {resource_id}")
                return False
            
            resource_uri = resource_record.get('uri')
            if not resource_uri:
                print(f"Error: Resource {resource_id} has no URI")
                return False
            
            # Format outcome_note with added URIs
            uris_str = ", ".join(added_uris)
            _attr = _annif_event_attribution_url()
            _prefix = (
                f"The following subjects and or agents were linked to this record using Annif ({_attr}): "
            )
            outcome_note = f"{_prefix}{uris_str}"
            
            # Truncate if needed (though it should fit)
            if len(outcome_note) > 500:
                # Truncate URIs list if needed
                max_uris_length = 500 - len(_prefix)
                if max_uris_length > 0:
                    # Try to fit as many URIs as possible
                    truncated_uris = []
                    current_length = 0
                    for uri in added_uris:
                        uri_with_comma = uri + ", "
                        if current_length + len(uri_with_comma) <= max_uris_length:
                            truncated_uris.append(uri)
                            current_length += len(uri_with_comma)
                        else:
                            break
                    if truncated_uris:
                        uris_str = ", ".join(truncated_uris) + f" (and {len(added_uris) - len(truncated_uris)} more)"
                    else:
                        uris_str = f"{len(added_uris)} subjects/agents"
                    outcome_note = f"{_prefix}{uris_str}"
                else:
                    outcome_note = outcome_note[:497] + "..."
            
            # Create event data from template
            event_data = self.ai_subjects_agents_template.copy()
            # Remove fields that shouldn't be in the POST request
            fields_to_remove = ['lock_version', 'created_by', 'last_modified_by', 
                              'create_time', 'system_mtime', 'user_mtime', 'uri']
            for field in fields_to_remove:
                event_data.pop(field, None)
            
            # Update fields
            event_data['outcome_note'] = outcome_note
            event_data['linked_records'][0]['ref'] = resource_uri
            event_data['date']['begin'] = self.today_date
            # Remove metadata fields from date object
            date_fields_to_remove = ['lock_version', 'created_by', 'last_modified_by',
                                    'create_time', 'system_mtime', 'user_mtime']
            for field in date_fields_to_remove:
                event_data['date'].pop(field, None)
            
            # Create the event in ArchivesSpace
            result = objPost('/repositories/2/events', event_data, None)
            
            if result:
                print(f"✓ Created AI Subjects Agents event for resource {resource_id}")
                return True
            else:
                print(f"✗ Failed to create AI Subjects Agents event for resource {resource_id}")
                return False
                
        except Exception as e:
            print(f"Error creating AI subjects agents event: {str(e)}")
            return False


def create_archives_west_event(resource_id, is_new=None):
    """Convenience function to create Archives West event"""
    creator = EventCreator()
    return creator.create_archives_west_event(resource_id, is_new)


def create_marc_event(resource_id, is_new=None):
    """Convenience function to create MARC event"""
    creator = EventCreator()
    return creator.create_marc_event(resource_id, is_new)
