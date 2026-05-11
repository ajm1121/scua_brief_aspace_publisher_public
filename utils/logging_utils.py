"""
Logging utilities for ArchivesSpace Resource Publisher

This module provides CSV logging functionality to track processing activities.
"""

import csv
import os
from datetime import datetime
from typing import Dict, Any, Optional


class ProcessingLogger:
    """Handles CSV logging of processing activities"""
    
    def __init__(self, log_file: str = "processing_log.csv"):
        """Initialize the logger with a CSV file path"""
        self.log_file = log_file
        self.ensure_log_file_exists()
    
    def ensure_log_file_exists(self):
        """Create the log file with headers if it doesn't exist"""
        if not os.path.exists(self.log_file):
            headers = [
                'date',
                'uri', 
                'title',
                'id_0',
                'extent_number',
                'extent_type',
                'abstract_content',
                'oclc_number'
            ]
            
            with open(self.log_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
    
    def extract_extent_info(self, record: Dict[str, Any]) -> tuple[Optional[str], Optional[str]]:
        """Extract extent number and type from the record"""
        extents = record.get("extents", [])
        if extents:
            extent = extents[0]  # Get first extent
            extent_number = extent.get("number", "")
            extent_type = extent.get("extent_type", "")
            return extent_number, extent_type
        return None, None
    
    def extract_abstract_content(self, record: Dict[str, Any]) -> Optional[str]:
        """Extract abstract content from notes"""
        notes = record.get("notes", [])
        for note in notes:
            if note.get("type") == "abstract":
                content = note.get("content", [])
                if isinstance(content, list) and content:
                    return content[0]
                elif isinstance(content, str):
                    return content
        return None
    
    def extract_oclc_number(self, record: Dict[str, Any]) -> Optional[str]:
        """Extract OCLC number from user_defined.string_1"""
        user_defined = record.get("user_defined", {})
        return user_defined.get("string_1", "")
    
    def log_processing(self, record: Dict[str, Any], processing_date: Optional[datetime] = None):
        """Log processing information to CSV"""
        if processing_date is None:
            processing_date = datetime.now()
        
        # Extract data from record
        uri = record.get("uri", "")
        id_0 = record.get("id_0", "")
        title = record.get("title", "")
        extent_number, extent_type = self.extract_extent_info(record)
        abstract_content = self.extract_abstract_content(record)
        oclc_number = self.extract_oclc_number(record)
        
        # Prepare row data
        row_data = [
            processing_date.strftime("%Y-%m-%d %H:%M:%S"),
            uri,
            title,
            id_0,
            extent_number or "",
            extent_type or "",
            abstract_content or "",
            oclc_number or ""
        ]
        
        # Write to CSV
        try:
            with open(self.log_file, 'a', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(row_data)
            
            print(f"✓ Processing logged to {self.log_file}")
            return True
            
        except Exception as e:
            print(f"⚠️  Error logging to CSV: {str(e)}")
            return False
    
    def get_log_summary(self) -> Dict[str, Any]:
        """Get a summary of the log file"""
        if not os.path.exists(self.log_file):
            return {"total_records": 0, "file_exists": False}
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                records = list(reader)
            
            return {
                "total_records": len(records),
                "file_exists": True,
                "latest_date": max([r.get('date', '') for r in records]) if records else None
            }
        except Exception as e:
            return {"total_records": 0, "file_exists": True, "error": str(e)}


def create_processing_logger(log_file: str = "processing_log.csv") -> ProcessingLogger:
    """Factory function to create a processing logger"""
    return ProcessingLogger(log_file)
