"""
MLLM Subject Analysis Helper Module

This module provides helper functions for integrating Multimodal Large Language Models
(MLLMs) into the subject analysis workflow. This is an experimental feature.

To use this module, you'll need to:
1. Install the required MLLM library/API client
2. Configure API keys/credentials in your .env file
3. Implement the analyze_subjects_with_mllm function with your specific MLLM service
"""

import os
from typing import List, Dict, Any, Optional


def extract_record_context(record: Dict[str, Any]) -> str:
    """
    Extract relevant context from an ArchivesSpace record for MLLM analysis.
    
    Args:
        record: The ArchivesSpace resource record
        
    Returns:
        A formatted string containing relevant context for subject analysis
    """
    title = record.get("title", "")
    finding_aid_title = record.get("finding_aid_title", "")
    level = record.get("level", "")
    
    # Get dates for context
    dates_info = []
    for date_obj in record.get("dates", []):
        expression = date_obj.get("expression", "")
        begin = date_obj.get("begin", "")
        end = date_obj.get("end", "")
        label = date_obj.get("label", "")
        
        # Format date information
        if expression:
            date_str = expression
        elif begin and end:
            date_str = f"{begin}-{end}"
        elif begin:
            date_str = begin
        elif end:
            date_str = end
        else:
            continue  # Skip dates with no information
        
        # Add label context if available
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
            # Abstract notes are typically singlepart
            content = note.get("content", [])
            if isinstance(content, list):
                notes_content.extend([str(c) for c in content if c])
            elif isinstance(content, str):
                notes_content.append(content)
        elif note.get("jsonmodel_type") == "note_multipart":
            # Bioghist and scopecontent notes are typically multipart
            for subnote in note.get("subnotes", []):
                subnote_content = subnote.get("content", "")
                if subnote_content:
                    notes_content.append(str(subnote_content))
    
    # Combine context
    context_parts = []
    if title:
        context_parts.append(f"Title: {title}")
    if finding_aid_title:
        context_parts.append(f"Finding Aid Title: {finding_aid_title}")
    if level:
        context_parts.append(f"Level: {level}")
    if dates_info:
        context_parts.append(f"Dates: {', '.join(dates_info)}")
    
    if notes_content:
        context_parts.append("\nNotes:")
        # Include all notes without truncation
        for note_text in notes_content:
            context_parts.append(f"  - {note_text}")
    
    return "\n".join(context_parts)


def format_mllm_prompt(context: str, existing_subjects: Optional[List[Dict]] = None) -> str:
    """
    Format a prompt for the MLLM to analyze subjects.
    
    Args:
        context: The extracted record context
        existing_subjects: List of existing subject references (optional)
        
    Returns:
        A formatted prompt string for the MLLM
    """
    prompt = """Analyze the following archival collection record and suggest appropriate Library of Congress Subject Headings (LCSH) or other controlled vocabulary terms that would be suitable for cataloging this collection.

Record Context:
{context}
""".format(context=context)
    
    if existing_subjects:
        prompt += "\nExisting Subjects:\n"
        for i, subject_ref in enumerate(existing_subjects, 1):
            prompt += f"  {i}. {subject_ref.get('ref', 'Unknown')}\n"
        prompt += "\nPlease suggest additional subjects that would complement the existing ones.\n"
    else:
        prompt += "\nNo existing subjects found. Please suggest appropriate subjects for this collection.\n"
    
    prompt += """
Please provide your suggestions in the following format:
- Subject term (source: LCSH/LCNAF/etc.)
- Brief justification for why this subject is appropriate

Focus on:
1. Topical subjects (what the collection is about)
2. Geographic subjects (where the collection relates to)
3. Temporal subjects (when the collection relates to)
4. Form/genre subjects (what type of materials)
"""
    
    return prompt


def analyze_subjects_with_mllm(context: str, record: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Analyze a record using an MLLM and return subject suggestions.
    
    This is a placeholder function that you should implement with your specific
    MLLM service (e.g., OpenAI GPT-4 Vision, Claude, Gemini, etc.).
    
    Args:
        context: The extracted record context
        record: The full ArchivesSpace resource record
        
    Returns:
        A list of suggested subjects, each as a dict with:
        - 'term': The subject term
        - 'source': The controlled vocabulary source (e.g., 'LCSH', 'LCNAF')
        - 'justification': Why this subject is appropriate
        - 'confidence': Confidence score (0.0-1.0) if available
        
    Example return:
        [
            {
                'term': 'Oregon--History',
                'source': 'LCSH',
                'justification': 'Collection contains materials related to Oregon history',
                'confidence': 0.95
            },
            ...
        ]
    """
    # TODO: Implement your MLLM integration here
    # Example structure for different MLLM services:
    
    # For OpenAI GPT-4 Vision or similar:
    # import openai
    # response = openai.ChatCompletion.create(
    #     model="gpt-4-vision-preview",
    #     messages=[{"role": "user", "content": format_mllm_prompt(context)}]
    # )
    # return parse_mllm_response(response)
    
    # For Anthropic Claude:
    # import anthropic
    # client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    # response = client.messages.create(
    #     model="claude-3-opus-20240229",
    #     messages=[{"role": "user", "content": format_mllm_prompt(context)}]
    # )
    # return parse_mllm_response(response)
    
    # For Google Gemini:
    # import google.generativeai as genai
    # genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    # model = genai.GenerativeModel('gemini-pro-vision')
    # response = model.generate_content(format_mllm_prompt(context))
    # return parse_mllm_response(response)
    
    raise NotImplementedError(
        "MLLM integration not yet implemented. "
        "Please implement analyze_subjects_with_mllm() with your chosen MLLM service."
    )


def parse_mllm_response(response: Any) -> List[Dict[str, Any]]:
    """
    Parse the response from an MLLM into structured subject suggestions.
    
    This function should be customized based on your MLLM's response format.
    
    Args:
        response: The raw response from the MLLM API
        
    Returns:
        A list of subject suggestion dictionaries
    """
    # TODO: Implement parsing logic for your specific MLLM response format
    # This will vary depending on which MLLM service you're using
    
    raise NotImplementedError(
        "MLLM response parsing not yet implemented. "
        "Please implement parse_mllm_response() for your chosen MLLM service."
    )


def match_subject_to_archivesspace(
    suggested_term: str,
    login: Any,
    subject_dictionary: Optional[List[Dict]] = None
) -> Optional[Dict[str, str]]:
    """
    Match a suggested subject term to an existing ArchivesSpace subject.
    
    This function attempts to find an existing subject in ArchivesSpace that matches
    the suggested term, or provides information for creating a new subject.
    
    Args:
        suggested_term: The subject term suggested by the MLLM
        login: ArchivesSpace login session
        subject_dictionary: Optional pre-loaded subject dictionary
        
    Returns:
        A dict with 'ref' key pointing to the matched subject URI, or None if no match
    """
    # TODO: Implement subject matching logic
    # Options:
    # 1. Search ArchivesSpace subjects API
    # 2. Match against subject_dictionary.csv
    # 3. Fuzzy matching against existing subjects
    
    # Example structure:
    # from core.aspace_client import objRec
    # search_results = objRec(f"/repositories/2/subjects?q={suggested_term}", login)
    # if search_results and search_results.get('results'):
    #     return {'ref': search_results['results'][0]['uri']}
    # return None
    
    raise NotImplementedError(
        "Subject matching not yet implemented. "
        "Please implement match_subject_to_archivesspace() to match MLLM suggestions to ArchivesSpace subjects."
    )

