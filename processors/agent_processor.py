"""
Agent Processor Module

This module handles the review and updating of agent records in ArchivesSpace resources.
Agents represent people, organizations, and families associated with collections.

This module supports two modes:
1. Standard mode: Reviews existing agents only (default)
2. Annif mode: Uses Annif to suggest agents based on record content

Switch between modes using the AGENT_PROCESSOR_MODE environment variable:
- Set to 'annif' to use the Annif-based approach
- Leave unset or set to 'standard' to use the standard approach
"""

import os
from core.aspace_client import objRec
from processors.annif_client import (
    check_annif_available,
    suggest_agents,
    get_max_suggestions_agents
)


def get_authorized_name(agent_record):
    """Get the authorized name from an agent record"""
    names = agent_record.get("names", [])
    for name in names:
        if name.get("authorized", False):
            return name
    return None


def format_agent_display(agent_record):
    """Format an agent record for display"""
    if not agent_record:
        return "No agent information"
    
    authorized_name = get_authorized_name(agent_record)
    if not authorized_name:
        return "No authorized name found"
    
    agent_type = agent_record.get("jsonmodel_type", "")
    publish_status = "Published" if agent_record.get("publish", False) else "Not Published"
    sort_name = authorized_name.get("sort_name", "")
    source = authorized_name.get("source", "")
    rules = authorized_name.get("rules", "")
    authority_id = authorized_name.get("authority_id", "")
    
    parts = []
    parts.append(f"Type: {agent_type}")
    parts.append(f"Publish Status: {publish_status}")
    parts.append(f"Sort Name: {sort_name}")
    if source:
        parts.append(f"Source: {source}")
    if rules:
        parts.append(f"Rules: {rules}")
    if authority_id:
        parts.append(f"Authority ID: {authority_id}")
    
    return " | ".join(parts)


def _get_agent_processor_mode():
    """Get the agent processor mode from environment variable"""
    mode = os.getenv('AGENT_PROCESSOR_MODE', 'standard').lower()
    # Support both 'annif' and legacy 'mllm' for backward compatibility
    if mode in ['annif', 'mllm']:
        return 'annif'
    return 'standard' if mode == 'standard' else 'standard'


def _normalize_uri_for_comparison(uri):
    """
    Normalize a URI for comparison by extracting the path portion.
    
    ArchivesSpace refs are like: /agents/corporate_entities/1224
    Annif URIs are like: https://findingaids.example.edu/agents/corporate_entities/1224
    
    This function extracts the path portion from both formats for comparison.
    """
    if not uri:
        return ""
    
    # If it's already a path (starts with /), return as-is
    if uri.startswith('/'):
        return uri
    
    # If it's a full URL, extract the path portion
    # Handle both http:// and https://
    if '://' in uri:
        # Find the path after the domain
        parts = uri.split('://', 1)
        if len(parts) == 2:
            path_part = parts[1].split('/', 1)
            if len(path_part) == 2:
                return '/' + path_part[1]
            # If no path after domain, return empty
            return ""
    
    # If it doesn't match expected formats, return as-is
    return uri


def _check_and_update_agents_standard(record, login):
    """Standard agents checking and updating (original implementation)"""
    linked_agents = record.get("linked_agents", [])
    
    print("\n" + "-"*50)
    print("AGENTS REVIEW")
    print("-"*50)
    
    if not linked_agents:
        print("No agents found in this record.")
        return record
    
    print(f"Found {len(linked_agents)} agent(s) in this record:")
    
    for i, agent_link in enumerate(linked_agents, 1):
        print(f"\n--- Agent {i} ---")
        print(f"Role: {agent_link.get('role', 'No role')}")
        print(f"Is Primary: {agent_link.get('is_primary', False)}")
        
        try:
            # Retrieve the full agent record
            agent_record = objRec(agent_link["ref"], login)
            print(format_agent_display(agent_record))
            
            # First ask if they want to keep the agent
            while True:
                response = input(f"\nKeep agent {i}? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    print(f"✓ Agent {i} confirmed as correct")
                    
                    # Check if agent is unpublished and offer to publish
                    if not agent_record.get("publish", False):
                        publish_agent = input("Agent is not published. Publish this agent? (y/n): ").lower().strip()
                        if publish_agent in ['y', 'yes']:
                            try:
                                # Update the agent to published
                                agent_record["publish"] = True
                                
                                # Remove fields that shouldn't be updated
                                fields_to_remove = ['uri', 'created_by', 'last_modified_by', 'create_time', 'system_mtime', 'user_mtime']
                                for field in fields_to_remove:
                                    agent_record.pop(field, None)
                                
                                # Save the updated agent
                                url = f"https://archives.example.edu/api{agent_link['ref']}"
                                
                                # Get current session (with validation)
                                from core.aspace_client import get_current_session_token
                                cur_session = get_current_session_token()
                                if not cur_session:
                                    print("✗ Cannot update agent: Session expired and re-authentication failed")
                                    break
                                
                                headers = {
                                    'X-ArchivesSpace-Session': cur_session,
                                    'Content-Type': 'application/json'
                                }
                                
                                import requests
                                response = requests.post(url, headers=headers, json=agent_record)
                                
                                if response.status_code == 200:
                                    print("✓ Agent published successfully")
                                else:
                                    print(f"✗ Failed to publish agent: {response.status_code} - {response.text}")
                                    
                            except Exception as e:
                                print(f"✗ Error publishing agent: {str(e)}")
                    
                    break
                elif response in ['n', 'no']:
                    confirm_delete = input(f"Are you sure you want to remove agent {i}? (y/n): ").lower().strip()
                    if confirm_delete in ['y', 'yes']:
                        del linked_agents[i-1]
                        print(f"✓ Removed agent {i}")
                        break
                    else:
                        print("Deletion cancelled.")
                        break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
                    
        except Exception as e:
            print(f"Error retrieving agent record: {str(e)}")
            print("Agent reference: " + agent_link.get("ref", "No ref found"))
            
            while True:
                response = input(f"\nKeep agent {i}? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    print(f"✓ Agent {i} kept (despite retrieval error)")
                    break
                elif response in ['n', 'no']:
                    confirm_delete = input(f"Are you sure you want to remove agent {i}? (y/n): ").lower().strip()
                    if confirm_delete in ['y', 'yes']:
                        del linked_agents[i-1]
                        print(f"✓ Removed agent {i}")
                        break
                    else:
                        print("Deletion cancelled.")
                        break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
    
    return record


def _extract_record_context_for_agents(record):
    """
    Extract relevant context from record for agent analysis.
    Uses the same context extraction as subject analysis.
    """
    title = record.get("title", "")
    finding_aid_title = record.get("finding_aid_title", "")
    
    # Get dates for context
    dates_info = []
    for date_obj in record.get("dates", []):
        expression = date_obj.get("expression", "")
        begin = date_obj.get("begin", "")
        end = date_obj.get("end", "")
        label = date_obj.get("label", "")
        
        if expression:
            date_str = expression
        elif begin and end:
            date_str = f"{begin}-{end}"
        elif begin:
            date_str = begin
        elif end:
            date_str = end
        else:
            continue
        
        if label:
            date_str = f"{date_str} ({label})"
        
        dates_info.append(date_str)
    
    # Get notes content for context - only abstract, bioghist, and scopecontent
    allowed_note_types = ['abstract', 'bioghist', 'scopecontent']
    notes_content = []
    for note in record.get("notes", []):
        note_type = note.get("type", "")
        if note_type not in allowed_note_types:
            continue
        
        if note.get("jsonmodel_type") == "note_singlepart":
            content = note.get("content", [])
            if isinstance(content, list):
                notes_content.extend([str(c) for c in content if c])
            elif isinstance(content, str):
                notes_content.append(content)
        elif note.get("jsonmodel_type") == "note_multipart":
            for subnote in note.get("subnotes", []):
                subnote_content = subnote.get("content", "")
                if subnote_content:
                    notes_content.append(str(subnote_content))
    
    # Combine context
    analysis_text_parts = []
    if title:
        analysis_text_parts.append(title)
    if finding_aid_title and finding_aid_title != title:
        analysis_text_parts.append(finding_aid_title)
    if dates_info:
        dates_text = "Dates: " + ", ".join(dates_info)
        analysis_text_parts.append(dates_text)
    if notes_content:
        for note_text in notes_content:
            analysis_text_parts.append(note_text)
    
    return " ".join(analysis_text_parts)


def _check_and_update_agents_mllm(record, login):
    """
    MLLM-based agents checking and updating (experimental)
    
    This function uses Annif (running in Docker) to analyze the record
    and suggest appropriate agents using the SCUA Agents MLLM project.
    
    Returns:
        tuple: (updated_record, annif_added_uris) where annif_added_uris is a list of URIs added via Annif
    """
    linked_agents = record.get("linked_agents", [])
    annif_added_uris = []  # Track agents added via Annif
    
    print("\n" + "-"*50)
    print("AGENTS REVIEW (Annif Mode)")
    print("-"*50)
    
    # Check if Annif service is available
    if not check_annif_available():
        print("⚠️  Annif service is not available.")
        print("Please ensure:")
        print("  1. Docker is running")
        print("  2. Annif container is started")
        print("  3. Annif web service is running (annif run --host 0.0.0.0)")
        print("\nFalling back to standard mode...")
        return _check_and_update_agents_standard(record, login)
    
    # Review existing agents first
    if linked_agents:
        print(f"Found {len(linked_agents)} existing agent(s) in this record:")
        
        for i, agent_link in enumerate(linked_agents, 1):
            print(f"\n--- Agent {i} ---")
            print(f"Role: {agent_link.get('role', 'No role')}")
            print(f"Is Primary: {agent_link.get('is_primary', False)}")
            
            try:
                agent_record = objRec(agent_link["ref"], login)
                print(format_agent_display(agent_record))
                
                while True:
                    response = input(f"\nKeep agent {i}? (y/n): ").lower().strip()
                    if response in ['y', 'yes']:
                        print(f"✓ Agent {i} confirmed as correct")
                        
                        # Check if agent is unpublished and offer to publish
                        if not agent_record.get("publish", False):
                            publish_agent = input("Agent is not published. Publish this agent? (y/n): ").lower().strip()
                            if publish_agent in ['y', 'yes']:
                                try:
                                    agent_record["publish"] = True
                                    fields_to_remove = ['uri', 'created_by', 'last_modified_by', 'create_time', 'system_mtime', 'user_mtime']
                                    for field in fields_to_remove:
                                        agent_record.pop(field, None)
                                    
                                    url = f"https://archives.example.edu/api{agent_link['ref']}"
                                    from core.aspace_client import get_current_session_token
                                    cur_session = get_current_session_token()
                                    if not cur_session:
                                        print("✗ Cannot update agent: Session expired and re-authentication failed")
                                        break
                                    
                                    headers = {
                                        'X-ArchivesSpace-Session': cur_session,
                                        'Content-Type': 'application/json'
                                    }
                                    
                                    import requests
                                    response = requests.post(url, headers=headers, json=agent_record)
                                    
                                    if response.status_code == 200:
                                        print("✓ Agent published successfully")
                                    else:
                                        print(f"✗ Failed to publish agent: {response.status_code} - {response.text}")
                                except Exception as e:
                                    print(f"✗ Error publishing agent: {str(e)}")
                        break
                    elif response in ['n', 'no']:
                        confirm_delete = input(f"Are you sure you want to remove agent {i}? (y/n): ").lower().strip()
                        if confirm_delete in ['y', 'yes']:
                            del linked_agents[i-1]
                            print(f"✓ Removed agent {i}")
                            break
                        else:
                            print("Deletion cancelled.")
                            break
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
            except Exception as e:
                print(f"Error retrieving agent record: {str(e)}")
                print("Agent reference: " + agent_link.get("ref", "No ref found"))
                
                while True:
                    response = input(f"\nKeep agent {i}? (y/n): ").lower().strip()
                    if response in ['y', 'yes']:
                        print(f"✓ Agent {i} kept (despite retrieval error)")
                        break
                    elif response in ['n', 'no']:
                        confirm_delete = input(f"Are you sure you want to remove agent {i}? (y/n): ").lower().strip()
                        if confirm_delete in ['y', 'yes']:
                            del linked_agents[i-1]
                            print(f"✓ Removed agent {i}")
                            break
                        else:
                            print("Deletion cancelled.")
                            break
                    else:
                        print("Please enter 'y' for yes or 'n' for no.")
    
    # Offer MLLM-based agent analysis
    print("\n" + "-"*50)
    print("ANNIF MLLM AGENT ANALYSIS")
    print("-"*50)
    
    use_mllm = input("Would you like to get agent suggestions from Annif? (y/n): ").lower().strip()
    
    if use_mllm in ['y', 'yes']:
        print("\n" + "="*50)
        print("ANALYZING WITH ANNIF MLLM")
        print("="*50)
        
        # Extract context for analysis
        analysis_text = _extract_record_context_for_agents(record)
        
        if not analysis_text.strip():
            print("⚠️  No text content found in record for analysis.")
            print("Falling back to standard mode...")
            return _check_and_update_agents_standard(record, login)
        
        print(f"\nAnalyzing record context...")
        print(f"Total text length: {len(analysis_text)} characters")
        
        try:
            # Call Annif API
            print("\nCalling Annif API...")
            suggestions = suggest_agents(analysis_text, limit=get_max_suggestions_agents())
            
            if not suggestions:
                print("⚠️  No agent suggestions returned from Annif.")
                return record
            
            # Filter out suggestions that are already linked to the resource
            # Normalize existing refs for comparison
            existing_agent_refs = {
                _normalize_uri_for_comparison(agent_link.get("ref", ""))
                for agent_link in linked_agents
            }
            
            # Filter suggestions by comparing normalized URIs
            filtered_suggestions = [
                suggestion for suggestion in suggestions
                if _normalize_uri_for_comparison(suggestion.get('uri', '')) not in existing_agent_refs
            ]
            
            if not filtered_suggestions:
                print("✓ All Annif suggestions are already linked to this resource.")
                print("No new agents to add.")
                return record, []
            
            # Show how many were filtered out
            filtered_count = len(suggestions) - len(filtered_suggestions)
            if filtered_count > 0:
                print(f"ℹ️  Filtered out {filtered_count} suggestion(s) already linked to this resource.")
            
            print(f"\n✓ Received {len(filtered_suggestions)} new agent suggestion(s) from Annif:")
            print("\n" + "-"*50)
            
            # Display filtered suggestions
            for i, suggestion in enumerate(filtered_suggestions, 1):
                label = suggestion.get('label', 'Unknown')
                score = suggestion.get('score', 0.0)
                uri = suggestion.get('uri', '')
                print(f"{i:2d}. {label} (confidence: {score:.2%})")
                if uri:
                    print(f"     URI: {uri}")
            
            print("-"*50)
            
            # Let user select which suggestions to add
            print("\nSelect suggestions to add to the record:")
            print("Enter numbers separated by commas (e.g., 1,3,5) or press Enter to skip:")
            print("Note: You'll need to specify the role for each agent after selection.")
            
            while True:
                selection = input("Selection: ").strip()
                if not selection:
                    print("No suggestions selected.")
                    break
                
                try:
                    numbers = [int(x.strip()) for x in selection.split(',')]
                    
                    invalid_numbers = [n for n in numbers if n < 1 or n > len(filtered_suggestions)]
                    if invalid_numbers:
                        print(f"⚠️  Invalid numbers: {invalid_numbers}. Please enter numbers between 1 and {len(filtered_suggestions)}.")
                        continue
                    
                    # Get selected suggestions
                    selected_agents = []
                    for num in numbers:
                        suggestion = filtered_suggestions[num - 1]
                        uri = suggestion.get('uri', '')
                        if uri:
                            # Ask for role
                            print(f"\nFor agent: {suggestion.get('label', 'Unknown')}")
                            print("Available roles: creator, source, subject")
                            role = input("Enter role (default: creator): ").strip().lower()
                            if not role:
                                role = "creator"
                            
                            selected_agents.append({
                                "ref": uri,
                                "role": role
                            })
                            # Track Annif-added URI
                            annif_added_uris.append(uri)
                            print(f"✓ Selected: {suggestion.get('label', 'Unknown')} as {role}")
                    
                    if selected_agents:
                        if "linked_agents" not in record:
                            record["linked_agents"] = []
                        record["linked_agents"].extend(selected_agents)
                        print(f"\n✓ Added {len(selected_agents)} agent(s) to the record")
                    break
                    
                except ValueError:
                    print("⚠️  Invalid input. Please enter numbers separated by commas (e.g., 1,3,5).")
                except Exception as e:
                    print(f"⚠️  Error processing selection: {str(e)}")
                    break
        
        except Exception as e:
            print(f"\n✗ Error calling Annif API: {str(e)}")
            print("Falling back to standard mode...")
            return _check_and_update_agents_standard(record, login), []
    
    return record, annif_added_uris


def check_and_update_agents(record, login):
    """
    Main entry point for agents checking and updating.
    
    Routes to the appropriate implementation based on AGENT_PROCESSOR_MODE
    environment variable:
    - 'standard' (default): Uses standard review approach
    - 'annif': Uses Annif-based analysis
    
    Returns:
        tuple: (updated_record, annif_added_uris) where annif_added_uris is a list of URIs added via Annif
               (empty list if standard mode or no Annif additions)
    """
    mode = _get_agent_processor_mode()
    
    if mode == 'annif':
        return _check_and_update_agents_mllm(record, login)
    else:
        return _check_and_update_agents_standard(record, login), []




























