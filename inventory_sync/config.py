#!/usr/bin/env python3
"""
SCUA Inventory Sync Configuration

Loads configuration from the project .env file only (same as the rest of the toolkit).
Uses AS_BASE_URL, AS_USERNAME, AS_PASSWORD for ArchivesSpace and ALMA_BASE_URL,
ALMA_API_KEY for Alma. No separate config file is required.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root (parent of inventory_sync)
_project_root = Path(__file__).resolve().parent.parent
load_dotenv(_project_root / '.env')


class Config:
    """Configuration class for SCUA Inventory Sync (reads from .env)"""

    def __init__(self):
        self.aspace_username = os.getenv('AS_USERNAME', '').strip()
        self.aspace_password = os.getenv('AS_PASSWORD', '')
        self.aspace_base_url = os.getenv('AS_BASE_URL', '').rstrip('/').strip()
        self.alma_base_url = os.getenv('ALMA_BASE_URL', '').rstrip('/').strip()
        self.alma_api_key = os.getenv('ALMA_API_KEY', '').strip()
        # Optional: directory path for scripts that need to resolve project root
        self.pathway = os.getenv('SCUA_PATHWAY', str(_project_root)).strip()

    def validate(self):
        """Validate that all required configuration is present (ArchivesSpace + Alma)"""
        missing = []
        if not self.aspace_base_url:
            missing.append('AS_BASE_URL')
        if not self.aspace_username:
            missing.append('AS_USERNAME')
        if not self.aspace_password:
            missing.append('AS_PASSWORD')
        if not self.alma_base_url:
            missing.append('ALMA_BASE_URL')
        if not self.alma_api_key:
            missing.append('ALMA_API_KEY')
        return missing

    def validate_alma_only(self):
        """Validate only Alma configuration (for callers that use existing ArchivesSpace session)"""
        missing = []
        if not self.alma_base_url:
            missing.append('ALMA_BASE_URL')
        if not self.alma_api_key:
            missing.append('ALMA_API_KEY')
        return missing

    def is_configured(self):
        """Check if configuration is complete (Alma required for inventory sync)"""
        return len(self.validate_alma_only()) == 0


# Global config instance
config = Config()

# Backward compatibility: expose same names as before (lowercase for existing imports)
aspaceusername = config.aspace_username
aspacepassword = config.aspace_password
aspacebaseurl = config.aspace_base_url
almabaseurl = config.alma_base_url
almaapikey = config.alma_api_key
pathway = config.pathway
