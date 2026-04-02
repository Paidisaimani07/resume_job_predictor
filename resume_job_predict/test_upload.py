#!/usr/bin/env python3
"""Test script to verify file upload works correctly"""

import requests
import os

# Test the upload endpoint with test_resume.txt
def test_upload():
    print("\n" + "="*60)
    print("Testing Resume Upload Endpoint")
    print("="*60 + "\n")
    
    # Path to test resume
    test_file = "test_resume.txt"
    
    if not os.path.exists(test_file):
        print(f"❌ Error: {test_file} not found")
        return False
    
    print(f"Testing with: {test_file}")
    print(f"File size: {os.path.getsize(test_file)} bytes\n")
    
    # Prepare the file upload
    try:
        with open(test_file, 'rb') as f:
            files = {'resume': f}
            print("Sending POST request to http://localhost:5000/api/upload-resume")
            print("-" * 60)
            
            response = requests.post(
                'http://localhost:5000/api/upload-resume',
                files=files,
                timeout=30
            )
            
            print(f"Response Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            print(f"Response Body:\n{response.json()}")
            print("-" * 60 + "\n")
            
            if response.status_code == 200:
                print("✅ Upload test PASSED")
                return True
            else:
                print(f"❌ Upload test FAILED: {response.json().get('error', 'Unknown error')}")
                return False
                
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to server")
        print("   Make sure Flask app is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == '__main__':
    # Make sure server is running
    print("Make sure the Flask app is running!")
    print("Open another terminal and run: python app.py\n")
    
    input("Press Enter to start the test...")
    test_upload()
