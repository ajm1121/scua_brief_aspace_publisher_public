"""
ARK URL management utilities for ArchivesSpace Resource Publisher

This module handles ARK URL assignment and rollback functionality.
"""

import csv
import os
from typing import Optional, List


class ARKManager:
    """Manages ARK URL assignment and rollback"""
    
    def __init__(self, ark_file: str = "data/arks.csv"):
        """Initialize the ARK manager with a CSV file path"""
        self.ark_file = ark_file
    
    def get_next_ark(self) -> Optional[str]:
        """Get the next available ARK ID from the CSV file"""
        if not os.path.exists(self.ark_file):
            print(f"⚠️  ARK file {self.ark_file} not found")
            return None
        
        try:
            with open(self.ark_file, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)
                
                if not rows:
                    print("⚠️  No ARK IDs available in file")
                    return None
                
                # Get the first ARK ID
                first_ark = rows[0].get('Ark ID', '').strip()
                if not first_ark:
                    print("⚠️  First ARK ID is empty")
                    return None
                
                return first_ark
                
        except Exception as e:
            print(f"⚠️  Error reading ARK file: {str(e)}")
            return None
    
    def remove_ark(self, ark_id: str) -> bool:
        """Remove an ARK ID from the CSV file (used when successfully assigned)"""
        if not os.path.exists(self.ark_file):
            return False
        
        try:
            with open(self.ark_file, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)
            
            # Filter out the ARK ID
            remaining_rows = [row for row in rows if row.get('Ark ID', '').strip() != ark_id.strip()]
            
            # Write back the remaining ARK IDs
            with open(self.ark_file, 'w', newline='', encoding='utf-8') as csvfile:
                if remaining_rows:
                    fieldnames = ['Ark ID']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(remaining_rows)
                else:
                    # If no rows left, just write the header
                    fieldnames = ['Ark ID']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
            
            return True
            
        except Exception as e:
            print(f"⚠️  Error removing ARK from file: {str(e)}")
            return False
    
    def return_ark(self, ark_id: str) -> bool:
        """Return an ARK ID to the top of the CSV file (used for rollback)"""
        if not ark_id or not ark_id.strip():
            return False
        
        try:
            # Read existing ARK IDs
            existing_arks = []
            if os.path.exists(self.ark_file):
                with open(self.ark_file, 'r', encoding='utf-8') as csvfile:
                    reader = csv.DictReader(csvfile)
                    existing_arks = [row.get('Ark ID', '').strip() for row in reader if row.get('Ark ID', '').strip()]
            
            # Add the returned ARK ID to the beginning
            all_arks = [ark_id.strip()] + existing_arks
            
            # Write back to file
            with open(self.ark_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['Ark ID']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for ark in all_arks:
                    writer.writerow({'Ark ID': ark})
            
            print(f"✓ ARK ID {ark_id} returned to {self.ark_file}")
            return True
            
        except Exception as e:
            print(f"⚠️  Error returning ARK to file: {str(e)}")
            return False
    
    def get_ark_count(self) -> int:
        """Get the number of available ARK IDs"""
        if not os.path.exists(self.ark_file):
            return 0
        
        try:
            with open(self.ark_file, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = [row for row in reader if row.get('Ark ID', '').strip()]
                return len(rows)
        except Exception as e:
            print(f"⚠️  Error counting ARK IDs: {str(e)}")
            return 0


def create_ark_manager(ark_file: str = "data/arks.csv") -> ARKManager:
    """Factory function to create an ARK manager"""
    return ARKManager(ark_file)


















