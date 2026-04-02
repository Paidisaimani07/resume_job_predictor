#!/usr/bin/env python3
"""Test the complete upload -> analyze flow"""

import requests
import time
import sys
import io

# Fix UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:5000"

# Test file path
TEST_RESUME_PATH = "test_resume.txt"

print("\n" + "="*60)
print("TESTING RESUME UPLOAD AND ANALYZE FLOW")
print("="*60 + "\n")

# Step 1: Upload resume
print("STEP 1: Uploading resume...")
print("-" * 60)

try:
    with open(TEST_RESUME_PATH, 'rb') as f:
        files = {'resume': (TEST_RESUME_PATH, f, 'text/plain')}
        response = requests.post(f"{BASE_URL}/api/upload-resume", files=files)
    
    upload_result = response.json()
    print(f"Status Code: {response.status_code}")
    
    if response.status_code != 200:
        print(f"ERROR: {upload_result}")
        print(f"\nUpload failed!")
        exit(1)
    
    print(f"\nSUCCESS! Upload completed and found {len(upload_result.get('jobs', []))} job matches")
    
except Exception as e:
    print(f"ERROR uploading: {e}")
    exit(1)

# Wait a moment
time.sleep(2)

# Step 2: Call analyze endpoint
print("\n\nSTEP 2: Calling analyze endpoint...")
print("-" * 60)

try:
    response = requests.get(f"{BASE_URL}/api/analyze-resume")
    analyze_result = response.json()
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code != 200:
        print(f"ERROR: {analyze_result}")
        print(f"\nAnalyze endpoint failed with status {response.status_code}")
        exit(1)
    
    # Check what we got back
    if analyze_result.get('success'):
        analytics = analyze_result.get('analytics', {})
        print(f"\nSUCCESS! Got analytics!")
        print(f"  - Skills: {len(analytics.get('skills', []))} found")
        print(f"  - Technical Skills: {len(analytics.get('technical_skills', {}))} found")
        print(f"  - Education: {len(analytics.get('education', []))} entries")
        print(f"  - Job Matches: {analytics.get('total_jobs', 0)}")
        print(f"  - Average Match: {analytics.get('avg_match', 0)}%")
        print(f"  - Years of Experience: {analytics.get('years_of_experience', 0)}")
        
        # Check if charts were generated
        charts_generated = []
        for key in ['resume_summary', 'experience_timeline', 'technical_skills_chart', 
                    'soft_skills_chart', 'skills_breakdown', 'skills_pie', 'match_chart', 
                    'salary_chart', 'education_chart']:
            if analytics.get(key):
                charts_generated.append(key)
        
        print(f"  - Charts Generated: {len(charts_generated)}")
        
        if len(charts_generated) > 0:
            print(f"\nSUCCESS! {len(charts_generated)} Charts Successfully Generated!")
            print("\n" + "="*60)
            print("SUCCESS: ENTIRE FLOW WORKING!")
            print("="*60)
        else:
            print("\nWARNING: No charts were generated")
    else:
        print(f"ERROR: Response didn't have success flag")
        print(f"Response: {analyze_result}")
        
except Exception as e:
    print(f"ERROR in analyze call: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
