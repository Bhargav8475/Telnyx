#!/usr/bin/env python3
"""
Excel-based SMS Sender using Telnyx API
"""

import os
import time
import pandas as pd
import telnyx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ExcelSMSSender:
    def __init__(self, api_key: str, from_number: str):
        self.api_key = api_key
        self.from_number = from_number
        telnyx.api_key = api_key
        self.success_count = 0
        self.failure_count = 0
    
    def validate_phone_number(self, phone_number: str) -> bool:
        if pd.isna(phone_number) or not phone_number:
            return False
        cleaned = ''.join(c for c in str(phone_number) if c.isdigit() or c == '+')
        return cleaned.startswith('+') and len(cleaned) >= 11
    
    def send_single_sms(self, to_number: str, message: str) -> bool:
        try:
            response = telnyx.Message.create(
                from_=self.from_number,
                to=to_number,
                text=message
            )
            print(f" Sent to {to_number}")
            return True
        except Exception as e:
            print(f"❌ Failed to send to {to_number}: {str(e)}")
            return False
    
    def read_excel_data(self, excel_file: str, phone_column: str = 'Mobile Phone (US and Canada)', name_column: str = 'Full Name') -> list:
        data = []
        try:
            # Read Excel file
            df = pd.read_excel(excel_file)
            
            # Check if required columns exist
            if phone_column not in df.columns:
                print(f"Column '{phone_column}' not found. Available columns: {list(df.columns)}")
                return []
            
            if name_column not in df.columns:
                print(f"Column '{name_column}' not found. Available columns: {list(df.columns)}")
                return []
            
            # Process each row
            for index, row in df.iterrows():
                phone = row[phone_column]
                full_name = row[name_column]
                
                # Skip if phone number is empty or invalid
                if pd.isna(phone) or not phone:
                    continue
                
                # Clean phone number - remove all non-digit characters except +
                phone_str = str(phone).strip()
                # Remove spaces, dashes, parentheses, and other non-digit characters except +
                phone_str = ''.join(c for c in phone_str if c.isdigit() or c == '+')
                if not phone_str.startswith('+'):
                    phone_str = '+' + phone_str
                
                # Get full name, handle NaN values
                if pd.isna(full_name):
                    full_name = "there"
                else:
                    full_name = str(full_name).strip()
                
                data.append({
                    'phone': phone_str,
                    'full_name': full_name,
                    'row_index': index + 2  # Excel row number (1-indexed, plus header)
                })
                
        except Exception as e:
            print(f"Error reading Excel file: {str(e)}")
            return []
        
        return data
    
    def send_bulk_sms_from_excel(self, excel_file: str, phone_column: str = 'Mobile Phone (US and Canada)', 
                                name_column: str = 'Full Name', delay: float = 0.5):
        data = self.read_excel_data(excel_file, phone_column, name_column)
        
        if not data:
            print("No valid phone numbers found in Excel file")
            return
        
        print(f"Found {len(data)} valid phone numbers in Excel file")
        print(f"From: {self.from_number}")
        print("-" * 50)
        
        self.success_count = 0
        self.failure_count = 0
        
        for i, record in enumerate(data, 1):
            phone_number = record['phone']
            full_name = record['full_name']
            row_index = record['row_index']
            
            # Create personalized message
            message = f"Hi {full_name}, good evening, this message is for testing purposes, DO NOT REPLY, Ashok kumar CBL Solutions."
            
            if not self.validate_phone_number(phone_number):
                print(f"❌ Invalid format (Row {row_index}): {phone_number}")
                self.failure_count += 1
                continue
            
            print(f"Row {row_index}: Sending to {phone_number} (Name: {full_name})")
            print(f"Message: {message}")
            
            if self.send_single_sms(phone_number, message):
                self.success_count += 1
            else:
                self.failure_count += 1
            
            if i < len(data):
                time.sleep(delay)
        
        print("-" * 50)
        print(f"Results: {self.success_count} successful, {self.failure_count} failed")

def main():
    # Configuration
    api_key = "KEY0188C5FC7BBEFE0289135891ACE9AD5F_bRStJrolmhGfQ7S9ruWtS9"
    from_number = "+14698122284"
    
    # Excel file configuration
    excel_file = 'FindContactByemail-Mastersheet.xlsx'
    phone_column = 'Mobile Phone (US and Canada)'
    name_column = 'Full Name'
    
    # Initialize sender
    sender = ExcelSMSSender(api_key, from_number)
    
    if not os.path.exists(excel_file):
        print(f"Excel file '{excel_file}' not found.")
        return
    
    # Preview data
    data = sender.read_excel_data(excel_file, phone_column, name_column)
    if data:
        print(f"\nFound {len(data)} valid records")
        print("First 3 records:")
        for i, record in enumerate(data[:3]):
            print(f"  {i+1}. {record['full_name']} - {record['phone']}")
    
    # Send messages automatically
    print(f"\nSending personalized messages to {len(data)} recipients...")
    sender.send_bulk_sms_from_excel(excel_file, phone_column, name_column)

if __name__ == "__main__":
    main() 