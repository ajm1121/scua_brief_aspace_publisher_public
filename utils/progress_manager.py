"""
Progress Manager

This module handles saving and restoring progress when processing ArchivesSpace records.
This allows users to recover their work if the session expires or the process is interrupted.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional


PROGRESS_DIR = './progress_backups'
PROGRESS_FILE_PREFIX = 'record_progress_'


def ensure_progress_dir():
    """Ensure the progress backup directory exists"""
    os.makedirs(PROGRESS_DIR, exist_ok=True)


def save_progress(resource_id: str, record: Dict[str, Any], step_name: str = None) -> str:
    """
    Save the current state of the record being processed.
    
    Args:
        resource_id: The resource ID being processed
        record: The record dictionary with all edits
        step_name: Optional name of the current processing step
    
    Returns:
        str: Path to the saved progress file
    """
    ensure_progress_dir()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{PROGRESS_FILE_PREFIX}{resource_id}_{timestamp}.json"
    filepath = os.path.join(PROGRESS_DIR, filename)
    
    progress_data = {
        'resource_id': resource_id,
        'record': record,
        'step_name': step_name,
        'timestamp': timestamp,
        'saved_at': datetime.now().isoformat()
    }
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2, ensure_ascii=False)
        
        # Also save as the "latest" backup for this resource
        latest_filepath = os.path.join(PROGRESS_DIR, f"{PROGRESS_FILE_PREFIX}{resource_id}_latest.json")
        with open(latest_filepath, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    except Exception as e:
        # Silently fail - don't interrupt workflow if progress saving fails
        # Progress saving is a convenience feature, not critical
        return None


def find_latest_progress(resource_id: str) -> Optional[str]:
    """
    Find the latest progress file for a given resource ID.
    
    Args:
        resource_id: The resource ID to find progress for
    
    Returns:
        str or None: Path to the latest progress file, or None if not found
    """
    ensure_progress_dir()
    
    latest_filepath = os.path.join(PROGRESS_DIR, f"{PROGRESS_FILE_PREFIX}{resource_id}_latest.json")
    
    if os.path.exists(latest_filepath):
        return latest_filepath
    
    # Fallback: search for any progress file for this resource
    if not os.path.exists(PROGRESS_DIR):
        return None
    
    latest_file = None
    latest_time = None
    
    for filename in os.listdir(PROGRESS_DIR):
        if filename.startswith(f"{PROGRESS_FILE_PREFIX}{resource_id}_") and filename.endswith('.json'):
            filepath = os.path.join(PROGRESS_DIR, filename)
            try:
                mtime = os.path.getmtime(filepath)
                if latest_time is None or mtime > latest_time:
                    latest_time = mtime
                    latest_file = filepath
            except Exception:
                continue
    
    return latest_file


def load_progress(resource_id: str) -> Optional[Dict[str, Any]]:
    """
    Load the latest progress for a given resource ID.
    
    Args:
        resource_id: The resource ID to load progress for
    
    Returns:
        dict or None: Progress data containing 'record', 'step_name', 'timestamp', etc., or None if not found
    """
    progress_file = find_latest_progress(resource_id)
    
    if not progress_file:
        return None
    
    try:
        with open(progress_file, 'r', encoding='utf-8') as f:
            progress_data = json.load(f)
        return progress_data
    except Exception as e:
        print(f"⚠️  Warning: Could not load progress: {str(e)}")
        return None


def clear_progress(resource_id: str):
    """
    Clear all progress files for a given resource ID.
    
    Args:
        resource_id: The resource ID to clear progress for
    """
    ensure_progress_dir()
    
    if not os.path.exists(PROGRESS_DIR):
        return
    
    files_removed = 0
    for filename in os.listdir(PROGRESS_DIR):
        if filename.startswith(f"{PROGRESS_FILE_PREFIX}{resource_id}_"):
            try:
                filepath = os.path.join(PROGRESS_DIR, filename)
                os.remove(filepath)
                files_removed += 1
            except Exception:
                pass
    
    return files_removed

