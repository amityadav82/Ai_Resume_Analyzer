#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.getcwd())

from src.analyzer.core import ResumeAnalyzer

def analyze_multiple_resumes():
    print("🚀 Starting Batch Resume Analysis")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = ResumeAnalyzer()
    
    # Load job description
    with open('examples/sample_jd.txt', 'r', encoding='utf-8') as f:
        job_description = f.read()
    
    # List of resume files
    resume_files = [
        'examples/sample_resume.txt',
        'examples/resume1.txt', 
        'examples/resume2.txt',
        'examples/resume3.txt'
    ]
    
    results = []
    
    for resume_file in resume_files:
        if os.path.exists(resume_file):
            print(f"\n📄 Analyzing: {resume_file}")
            print("-" * 30)
            
            try:
                # Extract text from resume
                with open(resume_file, 'r', encoding='utf-8') as f:
                    resume_text = f.read()
                
                # Analyze resume
                result = analyzer.analyze_resume(resume_text, job_description)
                
                # Display results
                print(f"✅ Score: {result['score']}/100")
                print(f"🎯 Matched Skills: {len(result['matched_skills'])}")
                print(f"❌ Missing Skills: {len(result['missing_skills'])}")
                print(f"📊 Skill Score: {result['skill_score']}/100")
                print(f"🧠 Semantic Score: {result['semantic_score']}/100")
                
                if result['matched_skills']:
                    print(f"✓ Matched: {', '.join(result['matched_skills'][:5])}")
                    if len(result['matched_skills']) > 5:
                        print(f"  ... and {len(result['matched_skills']) - 5} more")
                
                if result['missing_skills']:
                    print(f"✗ Missing: {', '.join(result['missing_skills'][:3])}")
                    if len(result['missing_skills']) > 3:
                        print(f"  ... and {len(result['missing_skills']) - 3} more")
                
                results.append({
                    'file': resume_file,
                    'score': result['score'],
                    'matched_skills': result['matched_skills'],
                    'missing_skills': result['missing_skills'],
                    'summary': result['summary']
                })
                
            except Exception as e:
                print(f"❌ Error analyzing {resume_file}: {e}")
                results.append({
                    'file': resume_file,
                    'error': str(e)
                })
        else:
            print(f"⚠️ File not found: {resume_file}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 BATCH ANALYSIS SUMMARY")
    print("=" * 50)
    
    successful = [r for r in results if 'error' not in r]
    if successful:
        scores = [r['score'] for r in successful]
        avg_score = sum(scores) / len(scores)
        best_candidate = max(successful, key=lambda x: x['score'])
        
        print(f"📈 Total Resumes Analyzed: {len(results)}")
        print(f"✅ Successful: {len(successful)}")
        print(f"❌ Failed: {len(results) - len(successful)}")
        print(f"📊 Average Score: {avg_score:.1f}/100")
        print(f"🏆 Best Candidate: {best_candidate['file']} ({best_candidate['score']}/100)")
        
        print(f"\n📋 SCORE RANKING:")
        sorted_results = sorted(successful, key=lambda x: x['score'], reverse=True)
        for i, result in enumerate(sorted_results, 1):
            print(f"{i}. {os.path.basename(result['file'])}: {result['score']}/100")
    
    return results

if __name__ == "__main__":
    analyze_multiple_resumes()
