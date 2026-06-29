#!/usr/bin/env python3
"""
Excel Q&A Bulk Import Script for V-GPT

This script reads Q&A data from an Excel file and imports it into both the SQLite database 
and ChromaDB with proper validation, duplicate detection, and embedding generation.

Usage:
    python import_qa_from_excel.py path/to/qa_data.xlsx

Excel Format (Columns A-E):
    A: Question (required)
    B: Answer (required)
    C: Department (required, must match valid departments)
    D: Designation (required, must match valid designations)
    E: Tags (optional, comma-separated values)
"""

import sys
import os
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import json

# Add backend directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import pandas as pd
except ImportError:
    print("Error: pandas is required. Install with: pip install pandas openpyxl")
    sys.exit(1)

from models import Database
from embeddings import EmbeddingManager
from config import DATABASE_PATH

# Valid values for validation
DEPARTMENTS = [
    'ALL',
    'CSE AI & Robotics (BRS)',
    'CSE Core (BCE)',
    'Electronics (BEE)',
    'CSE AI & ML (BAI)',
    'Cybersecurity (BYB)',
    'Cyber Physical Systems (BPS)'
]

DESIGNATIONS = [
    'Dean',
    'Associate Dean',
    'Assistant Dean',
    'Head of Department (HOD)',
    'Professor',
    'Associate Professor',
    'Assistant Professor',
    'Controller of Examinations',
    'Academic Coordinator',
    'Placement Officer',
    'Training Officer',
    'Librarian',
    'Technical Officer',
    'Administrative Officer',
    'Hostel Warden',
    'Accountant',
    'Finance Officer'
]

# Mapping for common variations in Excel data
DEPARTMENT_MAPPING = {
    'CSE': 'CSE Core (BCE)',
    'ECE': 'Electronics (BEE)',
    'Mechanical': 'ALL',  # Map to ALL since not in our list
    'Civil': 'ALL',       # Map to ALL since not in our list
    'AI & ML': 'CSE AI & ML (BAI)',
    'AI & Robotics': 'CSE AI & Robotics (BRS)',
    'Electronics': 'Electronics (BEE)',
    'CSE AI & Robotics': 'CSE AI & Robotics (BRS)',
    'CSE AI & ML': 'CSE AI & ML (BAI)',
    'CSE Core': 'CSE Core (BCE)'
}

DESIGNATION_MAPPING = {
    'Proctor': 'Administrative Officer',  # Map Proctor to closest match
    'HOD': 'Head of Department (HOD)'
}

class QAImporter:
    """Handles Q&A import from Excel files"""
    
    def __init__(self):
        self.db = Database()
        self.embedding_manager = EmbeddingManager()
        self.imported_count = 0
        self.skipped_count = 0
        self.error_count = 0
        self.skipped_reasons = {}
        
    def get_first_admin_user(self) -> Optional[int]:
        """Get the first admin user ID from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE role = "admin" ORDER BY id LIMIT 1')
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    def check_duplicate_question(self, question: str) -> bool:
        """Check if question already exists in database (case-insensitive)"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM qa_pairs WHERE LOWER(question) = LOWER(?) AND active = 1', (question,))
        row = cursor.fetchone()
        conn.close()
        return row is not None
    
    def validate_row(self, row: Dict, row_num: int) -> Tuple[bool, str]:
        """Validate a single row of data"""
        # Check required fields
        if pd.isna(row.get('Question')) or not str(row['Question']).strip():
            return False, "Missing or empty question"
        
        if pd.isna(row.get('Answer')) or not str(row['Answer']).strip():
            return False, "Missing or empty answer"
        
        if pd.isna(row.get('Department')) or not str(row['Department']).strip():
            return False, "Missing or empty department"
        
        if pd.isna(row.get('Designation')) or not str(row['Designation']).strip():
            return False, "Missing or empty designation"
        
        # Validate department - handle comma-separated values and mappings
        department = str(row['Department']).strip()
        if ',' in department:
            # Take the first valid department from the list
            dept_options = [d.strip() for d in department.split(',')]
            valid_dept = None
            for dept in dept_options:
                # Check direct match first
                if dept in DEPARTMENTS:
                    valid_dept = dept
                    break
                # Check mapping
                elif dept in DEPARTMENT_MAPPING:
                    valid_dept = DEPARTMENT_MAPPING[dept]
                    break
            if not valid_dept:
                return False, f"Invalid department: {department}. Must be one of {DEPARTMENTS}"
            department = valid_dept
        else:
            # Check direct match first
            if department in DEPARTMENTS:
                pass  # department is already correct
            # Check mapping
            elif department in DEPARTMENT_MAPPING:
                department = DEPARTMENT_MAPPING[department]
            else:
                return False, f"Invalid department: {department}. Must be one of {DEPARTMENTS}"
        
        # Validate designation - handle comma-separated values and mappings
        designation = str(row['Designation']).strip()
        if ',' in designation:
            # Take the first valid designation from the list
            desig_options = [d.strip() for d in designation.split(',')]
            valid_desig = None
            for desig in desig_options:
                # Check direct match first
                if desig in DESIGNATIONS:
                    valid_desig = desig
                    break
                # Check mapping
                elif desig in DESIGNATION_MAPPING:
                    valid_desig = DESIGNATION_MAPPING[desig]
                    break
            if not valid_desig:
                return False, f"Invalid designation: {designation}. Must be one of {DESIGNATIONS}"
            designation = valid_desig
        else:
            # Check direct match first
            if designation in DESIGNATIONS:
                pass  # designation is already correct
            # Check mapping
            elif designation in DESIGNATION_MAPPING:
                designation = DESIGNATION_MAPPING[designation]
            else:
                return False, f"Invalid designation: {designation}. Must be one of {DESIGNATIONS}"
        
        return True, ""
    
    def process_tags(self, tags_str: str) -> List[str]:
        """Process tags string into list"""
        if pd.isna(tags_str) or not str(tags_str).strip():
            return []
        
        tags = [tag.strip() for tag in str(tags_str).split(',')]
        return [tag for tag in tags if tag]  # Remove empty tags
    
    def import_qa_pair(self, row: Dict, admin_user_id: int) -> bool:
        """Import a single Q&A pair"""
        try:
            question = str(row['Question']).strip()
            answer = str(row['Answer']).strip()
            
            # Process department and designation (handle comma-separated values and mappings)
            department = str(row['Department']).strip()
            if ',' in department:
                dept_options = [d.strip() for d in department.split(',')]
                # Find first valid department (direct match or mapped)
                for dept in dept_options:
                    if dept in DEPARTMENTS:
                        department = dept
                        break
                    elif dept in DEPARTMENT_MAPPING:
                        department = DEPARTMENT_MAPPING[dept]
                        break
                else:
                    department = dept_options[0]  # fallback
            else:
                # Check mapping for single department
                if department in DEPARTMENT_MAPPING:
                    department = DEPARTMENT_MAPPING[department]
            
            designation = str(row['Designation']).strip()
            if ',' in designation:
                desig_options = [d.strip() for d in designation.split(',')]
                # Find first valid designation (direct match or mapped)
                for desig in desig_options:
                    if desig in DESIGNATIONS:
                        designation = desig
                        break
                    elif desig in DESIGNATION_MAPPING:
                        designation = DESIGNATION_MAPPING[desig]
                        break
                else:
                    designation = desig_options[0]  # fallback
            else:
                # Check mapping for single designation
                if designation in DESIGNATION_MAPPING:
                    designation = DESIGNATION_MAPPING[designation]
            
            tags = self.process_tags(row.get('Tags', ''))
            
            # Check for duplicates
            if self.check_duplicate_question(question):
                return False, "duplicate"
            
            # Create Q&A pair in database
            qa_id = self.db.create_qa_pair(
                question=question,
                answer=answer,
                department=department,
                designation=designation,
                tags=tags,
                created_by=admin_user_id
            )
            
            # Generate and store embedding
            self.embedding_manager.add_qa_embedding(qa_id, question, department)
            
            return True, "success"
            
        except Exception as e:
            return False, f"error: {str(e)}"
    
    def import_from_excel(self, excel_path: str) -> None:
        """Main import function"""
        print(f"Starting import from: {excel_path}")
        
        # Check if file exists
        if not os.path.exists(excel_path):
            print(f"Error: File not found: {excel_path}")
            return
        
        # Get admin user
        admin_user_id = self.get_first_admin_user()
        if not admin_user_id:
            print("Error: No admin user found in database")
            return
        
        print(f"Using admin user ID: {admin_user_id}")
        
        try:
            # Read Excel file - handle case where first row contains data instead of headers
            df = pd.read_excel(excel_path, engine='openpyxl', header=None)
            
            # Check if first row looks like data (contains a question) rather than headers
            if len(df) > 0 and '?' in str(df.iloc[0, 0]):
                # First row is data, not headers
                df.columns = ['Question', 'Answer', 'Department', 'Designation', 'Tags']
                print(f"Detected data format: First row contains Q&A data")
            else:
                # First row contains headers
                print(f"Detected data format: First row contains headers")
            
            print(f"Found {len(df)} rows to process")
            
            # Process each row
            for index, row in df.iterrows():
                # Adjust row number based on whether first row is data or header
                if '?' in str(df.iloc[0, 0]):
                    row_num = index + 1  # First row is data
                else:
                    row_num = index + 2  # First row is header
                
                # Validate row
                is_valid, error_msg = self.validate_row(row, row_num)
                if not is_valid:
                    self.error_count += 1
                    self.skipped_reasons[f"Row {row_num}"] = error_msg
                    print(f"[{row_num}/{len(df)}] [ERROR] Skipped (validation): {error_msg}")
                    continue
                
                # Import Q&A pair
                success, result = self.import_qa_pair(row, admin_user_id)
                
                if success and result == "success":
                    self.imported_count += 1
                    question = str(row['Question']).strip()
                    print(f"[{row_num}/{len(df)}] [OK] Imported: \"{question[:50]}{'...' if len(question) > 50 else ''}\"")
                else:
                    self.skipped_count += 1
                    if result == "duplicate":
                        self.skipped_reasons[f"Row {row_num}"] = "duplicate question"
                        print(f"[{row_num}/{len(df)}] [SKIP] Skipped (duplicate): \"{str(row['Question']).strip()[:50]}{'...' if len(str(row['Question']).strip()) > 50 else ''}\"")
                    else:
                        self.skipped_reasons[f"Row {row_num}"] = result
                        print(f"[{row_num}/{len(df)}] [ERROR] Skipped ({result}): \"{str(row['Question']).strip()[:50]}{'...' if len(str(row['Question']).strip()) > 50 else ''}\"")
            
            # Print summary
            print(f"\nImport complete: {self.imported_count} imported, {self.skipped_count} skipped, {self.error_count} errors")
            
            if self.skipped_reasons:
                print("\nSkipped rows details:")
                for row_info, reason in self.skipped_reasons.items():
                    print(f"  {row_info}: {reason}")
                    
        except Exception as e:
            print(f"Error reading Excel file: {str(e)}")
            return

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Import Q&A pairs from Excel file')
    parser.add_argument('excel_file', help='Path to Excel file containing Q&A data')
    parser.add_argument('--dry-run', action='store_true', help='Validate file without importing')
    
    args = parser.parse_args()
    
    # Validate file extension
    if not args.excel_file.lower().endswith(('.xlsx', '.xls')):
        print("Error: File must be an Excel file (.xlsx or .xls)")
        return
    
    # Check if database exists
    if not DATABASE_PATH.exists():
        print(f"Error: Database not found at {DATABASE_PATH}")
        print("Please ensure the V-GPT backend is properly set up")
        return
    
    # Create importer and run
    importer = QAImporter()
    
    if args.dry_run:
        print("Dry run mode - validation only")
        # TODO: Implement dry run validation
        print("Dry run not yet implemented")
    else:
        importer.import_from_excel(args.excel_file)

if __name__ == "__main__":
    main()
