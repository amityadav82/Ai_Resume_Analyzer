#!/usr/bin/env python3

import requests
import json
import os
import time

def test_api_with_multiple_resumes():
    """Test the API with multiple resume files"""
    
    base_url = "http://localhost:8000"
    
    print("🌐 Testing Resume Analyzer API with Multiple Resumes")
    print("=" * 60)
    
    # First, check if server is running
    try:
        response = requests.get(f"{base_url}/")
        print("✅ Server is running!")
        print(f"Response: {response.json()}")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start it first:")
        print("   python src/app.py")
        return
    
    # Load job description
    try:
        with open('examples/sample_jd.txt', 'r', encoding='utf-8') as f:
            job_description = f.read()
        print(f"✅ Job description loaded ({len(job_description)} characters)")
    except FileNotFoundError:
        print("❌ Job description file not found")
        return
    
    # List of resume files to test
    resume_files = [
        'examples/sample_resume.txt',
        'examples/resume1.txt',
        'examples/resume2.txt', 
        'examples/resume3.txt'
    ]
    
    results = []
    
    for resume_file in resume_files:
        if os.path.exists(resume_file):
            print(f"\n📄 Testing: {os.path.basename(resume_file)}")
            print("-" * 40)
            
            try:
                # Read resume content
                with open(resume_file, 'r', encoding='utf-8') as f:
                    resume_content = f.read()
                
                # Prepare request data
                data = {
                    "job_description": job_description,
                    "resume_text": resume_content
                }
                
                # Make API request
                response = requests.post(
                    f"{base_url}/analyze-text",
                    json=data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    print(f"✅ Status: {response.status_code}")
                    print(f"📊 Score: {result['score']}/100")
                    print(f"🎯 Matched Skills: {len(result['matched_skills'])}")
                    print(f"❌ Missing Skills: {len(result['missing_skills'])}")
                    
                    if result['matched_skills']:
                        print(f"✓ Top Matches: {', '.join(result['matched_skills'][:3])}")
                    
                    if result['missing_skills']:
                        print(f"✗ Missing: {', '.join(result['missing_skills'][:3])}")
                    
                    results.append({
                        'file': resume_file,
                        'score': result['score'],
                        'matched_skills': result['matched_skills'],
                        'missing_skills': result['missing_skills']
                    })
                    
                else:
                    print(f"❌ Error: {response.status_code}")
                    print(f"Response: {response.text}")
                    
            except Exception as e:
                print(f"❌ Exception: {e}")
        else:
            print(f"⚠️ File not found: {resume_file}")
    
    # Summary
    if results:
        print("\n" + "=" * 60)
        print("📊 API TESTING SUMMARY")
        print("=" * 60)
        
        scores = [r['score'] for r in results]
        avg_score = sum(scores) / len(scores)
        best_candidate = max(results, key=lambda x: x['score'])
        
        print(f"📈 Total Tests: {len(results)}")
        print(f"📊 Average Score: {avg_score:.1f}/100")
        print(f"🏆 Best Match: {os.path.basename(best_candidate['file'])} ({best_candidate['score']}/100)")
        
        print(f"\n📋 SCORE RANKING:")
        sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)
        for i, result in enumerate(sorted_results, 1):
            print(f"{i}. {os.path.basename(result['file'])}: {result['score']}/100")

def upload_file_test():
    """Test file upload functionality"""
    
    base_url = "http://localhost:8000"
    
    print(f"\n📁 Testing File Upload Functionality")
    print("=" * 40)
    
    # Test with a resume file
    resume_file = 'examples/sample_resume.txt'
    
    if os.path.exists(resume_file):
        try:
            # Load job description
            with open('examples/sample_jd.txt', 'r', encoding='utf-8') as f:
                job_description = f.read()
            
            # Prepare file upload
            with open(resume_file, 'rb') as f:
                files = {'resume_file': (os.path.basename(resume_file), f, 'text/plain')}
                data = {'job_description': job_description}
                
                response = requests.post(
                    f"{base_url}/analyze",
                    files=files,
                    data=data
                )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ File upload successful!")
                print(f"📊 Score: {result['score']}/100")
                print(f"🎯 Matched Skills: {len(result['matched_skills'])}")
            else:
                print(f"❌ Upload failed: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Upload exception: {e}")
    else:
        print(f"⚠️ Resume file not found: {resume_file}")

if __name__ == "__main__":
    test_api_with_multiple_resumes()
    upload_file_test()
