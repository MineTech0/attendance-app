#!/usr/bin/env python3
"""
Test script for Attendance App API
Demonstrates how to use the API endpoints
"""

import requests
import json
import base64
import sys
from datetime import datetime

# Configure the base URL for your API
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        return False

def test_create_attendance_list():
    """Test creating attendance list"""
    print("\nTesting attendance list creation...")
    
    # Use predefined participants for testing
    participants = ["Matti Meikäläinen", "Liisa Liisamäki", "Pekka Pekkanen"]
    
    test_data = {
        "course_name": "Test Course API",
        "start_date": "2025-01-06",
        "end_date": "2025-02-10", 
        "participants": participants
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/attendance", json=test_data)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                # Save the PDF
                pdf_content = base64.b64decode(data['pdf_base64'])
                filename = f"test_{data['filename']}"
                with open(filename, 'wb') as f:
                    f.write(pdf_content)
                print(f"✅ PDF created successfully: {filename}")
                print(f"   Participants: {data['participant_count']}")
                print(f"   Course dates: {len(data['course_dates'])} dates")
                return True
            else:
                print(f"❌ Creation failed: {data}")
                return False
        else:
            print(f"❌ API error: {response.status_code} - {response.json()}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        return False

def test_create_attendance_file():
    """Test creating attendance list as file download"""
    print("\nTesting attendance list file download...")
    
    # Use predefined participants for testing
    participants = ["Matti Meikäläinen", "Liisa Liisamäki", "Pekka Pekkanen"]
    
    test_data = {
        "course_name": "Test Course File API",
        "start_date": "2025-01-06", 
        "end_date": "2025-02-10",
        "participants": participants
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/attendance/file", json=test_data)
        if response.status_code == 200 and response.headers.get('content-type') == 'application/pdf':
            filename = "test_file_download.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✅ PDF file downloaded successfully: {filename}")
            return True
        else:
            print(f"❌ File download failed: {response.status_code}")
            if response.headers.get('content-type') == 'application/json':
                print(f"   Error: {response.json()}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        return False

def test_csv_upload():
    """Test CSV upload functionality"""
    print("\nTesting CSV upload...")
    
    # Create a simple CSV content
    csv_content = "name\nAnna Anneli\nBertil Bertilsson\nCecilia Cecilianti"
    csv_base64 = base64.b64encode(csv_content.encode('utf-8')).decode('utf-8')
    
    test_data = {
        "course_name": "CSV Test Course",
        "start_date": "2025-01-06",
        "end_date": "2025-01-27",
        "csv_data": csv_base64
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/attendance", json=test_data)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                filename = f"csv_test_{data['filename']}"
                pdf_content = base64.b64decode(data['pdf_base64'])
                with open(filename, 'wb') as f:
                    f.write(pdf_content)
                print(f"✅ CSV upload test successful: {filename}")
                print(f"   Participants from CSV: {data['participant_count']}")
                return True
            else:
                print(f"❌ CSV test failed: {data}")
                return False
        else:
            print(f"❌ CSV API error: {response.status_code} - {response.json()}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        return False

def main():
    """Run all tests"""
    print("Attendance App API Test Suite")
    print("=" * 40)
    
    # Test health check first
    if not test_health_check():
        print("\n❌ Cannot connect to the API. Make sure the app is running on port 5000.")
        sys.exit(1)
    
    # Test attendance list creation
    success1 = test_create_attendance_list()
    
    # Test file download
    success2 = test_create_attendance_file()
    
    # Test CSV upload
    success3 = test_csv_upload()
    
    print("\n" + "=" * 40)
    print("Test Results:")
    print("✅ Health Check: Passed")
    print(f"{'✅' if success1 else '❌'} Attendance List (JSON): {'Passed' if success1 else 'Failed'}")
    print(f"{'✅' if success2 else '❌'} Attendance File Download: {'Passed' if success2 else 'Failed'}")
    print(f"{'✅' if success3 else '❌'} CSV Upload: {'Passed' if success3 else 'Failed'}")
    
    if all([success1, success2, success3]):
        print("\n🎉 All API tests passed!")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()
