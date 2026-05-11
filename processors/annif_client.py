"""
Annif REST API Client

This module provides functions to interact with the Annif Docker container
running on localhost:5000. It handles both subject and agent analysis using
the Local Annif projects.

Prerequisites:
- Docker must be running
- Annif container must be started (see your Annif / Docker setup documentation)
- Annif web service must be running (via docker-compose or manually)

Project IDs must match your Annif projects.cfg (see env.example for full list), including:
- Subjects (unified): scua-subjects-{tfidf,mllm,omikuji,ensemble}, tfidf-notes, omikuji-notes,
  scua-subjects-ensemble-notes
- Split mode genre/form & topical: scua-{genre-form,topical}-subjects-* variants and *-ensemble-notes
- Agents: scua-agents-{tfidf,mllm,omikuji,ensemble}, tfidf-notes, omikuji-notes,
  scua-agents-ensemble-notes

Defaults: scua-subjects-mllm and scua-agents-mllm via ANNIF_SUBJECT_PROJECT and ANNIF_AGENT_PROJECT.
"""

import requests
import os
from typing import List, Dict, Any, Optional


# Default configuration
DEFAULT_ANNIF_URL = "http://localhost:5000"
DEFAULT_SCUA_PROJECT = "scua-subjects-mllm"  # For subject analysis
DEFAULT_SCUA_AGENTS_PROJECT = "scua-agents-mllm"  # For agent analysis
DEFAULT_LIMIT = 10


def get_annif_base_url() -> str:
    """
    Get the Annif base URL from environment variables.

    Supports ANNIF_BASE_URL (preferred). Falls back to DEFAULT_ANNIF_URL.
    """
    return os.getenv("ANNIF_BASE_URL", DEFAULT_ANNIF_URL).strip() or DEFAULT_ANNIF_URL


# Get project names from environment variables, with fallback to defaults
def get_subject_project() -> str:
    """Get the Annif project ID for subject analysis from environment or default."""
    return os.getenv('ANNIF_SUBJECT_PROJECT', DEFAULT_SCUA_PROJECT)

def get_subject_mode() -> str:
    """Get the subject processing mode: 'unified' or 'split'."""
    return os.getenv('ANNIF_SUBJECT_MODE', 'unified').lower()

def get_genre_form_subject_project() -> str:
    """Get the Annif project ID for genre/form subject analysis from environment or default."""
    return os.getenv('ANNIF_GENRE_FORM_SUBJECT_PROJECT', 'scua-genre-form-subjects-mllm')

def get_topical_subject_project() -> str:
    """Get the Annif project ID for topical subject analysis from environment or default."""
    return os.getenv('ANNIF_TOPICAL_SUBJECT_PROJECT', 'scua-topical-subjects-mllm')

def get_agent_project() -> str:
    """Get the Annif project ID for agent analysis from environment or default."""
    return os.getenv('ANNIF_AGENT_PROJECT', DEFAULT_SCUA_AGENTS_PROJECT)

def get_max_suggestions_unified() -> int:
    """Get the maximum number of suggestions for unified subject mode from environment or default."""
    return int(os.getenv('ANNIF_MAX_SUGGESTIONS_UNIFIED', '25'))

def get_max_suggestions_genre_form() -> int:
    """Get the maximum number of suggestions for genre/form subjects from environment or default."""
    return int(os.getenv('ANNIF_MAX_SUGGESTIONS_GENRE_FORM', '25'))

def get_max_suggestions_topical() -> int:
    """Get the maximum number of suggestions for topical subjects from environment or default."""
    return int(os.getenv('ANNIF_MAX_SUGGESTIONS_TOPICAL', '30'))

def get_max_suggestions_agents() -> int:
    """Get the maximum number of suggestions for agents from environment or default."""
    return int(os.getenv('ANNIF_MAX_SUGGESTIONS_AGENTS', '15'))


def check_annif_available(base_url: Optional[str] = None) -> bool:
    """
    Check if the Annif service is available and running.
    
    Args:
        base_url: Base URL of the Annif service (default: ANNIF_BASE_URL or http://localhost:5000)
        
    Returns:
        True if service is available, False otherwise
    """
    if not base_url:
        base_url = get_annif_base_url()
    try:
        response = requests.get(f"{base_url}/v1/", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def get_annif_projects(base_url: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get list of available Annif projects.
    
    Args:
        base_url: Base URL of the Annif service
        
    Returns:
        List of project dictionaries
    """
    if not base_url:
        base_url = get_annif_base_url()
    try:
        response = requests.get(f"{base_url}/v1/projects", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get Annif projects: {str(e)}")


def suggest_subjects(
    text: str,
    project_id: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
    base_url: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Get subject suggestions from Annif for a given text.
    
    Args:
        text: The text to analyze for subject suggestions
        project_id: The Annif project ID (default: from ANNIF_SUBJECT_PROJECT env var or 'scua-subjects-mllm')
                    Available options: scua-subjects-mllm, scua-subjects-tfidf, 
                    scua-subjects-omikuji, scua-subjects-ensemble
        limit: Maximum number of suggestions to return (default: 10)
        base_url: Base URL of the Annif service
        
    Returns:
        List of subject suggestions, each containing:
        - 'uri': Subject URI
        - 'label': Subject label
        - 'score': Confidence score (0.0-1.0)
        
    Raises:
        Exception: If the service is unavailable or returns an error
    """
    if project_id is None:
        project_id = get_subject_project()
    if not base_url:
        base_url = get_annif_base_url()
    return _suggest_from_annif(text, project_id, limit, base_url)


def suggest_agents(
    text: str,
    project_id: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
    base_url: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Get agent suggestions from Annif for a given text.
    
    Args:
        text: The text to analyze for agent suggestions
        project_id: The Annif project ID (default: from ANNIF_AGENT_PROJECT env var or 'scua-agents-mllm')
                    Available options: scua-agents-mllm, scua-agents-tfidf,
                    scua-agents-omikuji, scua-agents-ensemble
        limit: Maximum number of suggestions to return (default: 10)
        base_url: Base URL of the Annif service
        
    Returns:
        List of agent suggestions, each containing:
        - 'uri': Agent URI
        - 'label': Agent label
        - 'score': Confidence score (0.0-1.0)
        
    Raises:
        Exception: If the service is unavailable or returns an error
    """
    if project_id is None:
        project_id = get_agent_project()
    if not base_url:
        base_url = get_annif_base_url()
    return _suggest_from_annif(text, project_id, limit, base_url)


def _suggest_from_annif(
    text: str,
    project_id: str,
    limit: int,
    base_url: str
) -> List[Dict[str, Any]]:
    """
    Internal helper function to get suggestions from Annif for a given text.
    
    Args:
        text: The text to analyze
        project_id: The Annif project ID
        limit: Maximum number of suggestions to return
        base_url: Base URL of the Annif service
        
    Returns:
        List of suggestions, each containing:
        - 'uri': URI
        - 'label': Label
        - 'score': Confidence score (0.0-1.0)
        
    Raises:
        Exception: If the service is unavailable or returns an error
    """
    if not text or not text.strip():
        return []
    
    # Check if service is available
    if not check_annif_available(base_url):
        raise Exception(
            f"Annif service is not available at {base_url}. "
            "Please ensure Docker is running and the Annif container is started. "
            "See your Annif deployment docs (for example the NatLibFi Annif image README or your institution's Docker setup)."
        )
    
    # Make the API request
    url = f"{base_url}/v1/projects/{project_id}/suggest"
    data = {
        'text': text,
        'limit': limit
    }
    
    try:
        response = requests.post(url, data=data, timeout=30)
        response.raise_for_status()
        return response.json().get('results', [])
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get suggestions from Annif project {project_id}: {str(e)}")


def suggest_subjects_batch(
    texts: List[str],
    project_id: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
    base_url: Optional[str] = None
) -> List[List[Dict[str, Any]]]:
    """
    Get subject suggestions for multiple texts in a batch.
    
    Args:
        texts: List of texts to analyze (max 32)
        project_id: The Annif project ID (default: from ANNIF_SUBJECT_PROJECT env var)
        limit: Maximum number of suggestions per text
        base_url: Base URL of the Annif service
        
    Returns:
        List of suggestion lists, one per input text
    """
    if project_id is None:
        project_id = get_subject_project()
    if not base_url:
        base_url = get_annif_base_url()
    if len(texts) > 32:
        raise ValueError("Batch requests are limited to 32 texts")
    
    if not check_annif_available(base_url):
        raise Exception(
            f"Annif service is not available at {base_url}. "
            "Please ensure Docker is running and the Annif container is started."
        )
    
    url = f"{base_url}/v1/projects/{project_id}/suggest-batch"
    data = {
        'documents': texts,
        'limit': limit
    }
    
    try:
        response = requests.post(url, json=data, timeout=60)
        response.raise_for_status()
        return response.json().get('results', [])
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get batch subject suggestions from Annif: {str(e)}")


def get_project_info(
    project_id: Optional[str] = None,
    base_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get information about a specific Annif project.
    
    Args:
        project_id: The Annif project ID (default: from ANNIF_SUBJECT_PROJECT env var)
        base_url: Base URL of the Annif service
        
    Returns:
        Project information dictionary
    """
    if project_id is None:
        project_id = get_subject_project()
    if not base_url:
        base_url = get_annif_base_url()
    if not check_annif_available(base_url):
        raise Exception(
            f"Annif service is not available at {base_url}. "
            "Please ensure Docker is running and the Annif container is started."
        )
    
    url = f"{base_url}/v1/projects/{project_id}"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get project info from Annif: {str(e)}")

