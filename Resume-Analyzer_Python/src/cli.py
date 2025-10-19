"""
Command-line interface for batch resume analysis.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from analyzer.core import ResumeAnalyzer


def analyze_single_file(
    analyzer: ResumeAnalyzer,
    resume_path: str,
    job_description_path: str,
    output_path: Optional[str] = None
) -> dict:
    """Analyze a single resume file against a job description."""
    
    # Read job description
    with open(job_description_path, 'r', encoding='utf-8') as f:
        job_description = f.read()
    
    # Extract text from resume
    resume_path_obj = Path(resume_path)
    if resume_path_obj.suffix.lower() == '.pdf':
        with open(resume_path, 'rb') as f:
            resume_text = analyzer.extract_text_from_pdf(f)
    elif resume_path_obj.suffix.lower() == '.txt':
        with open(resume_path, 'r', encoding='utf-8') as f:
            resume_text = f.read()
    else:
        raise ValueError(f"Unsupported file format: {resume_path_obj.suffix}")
    
    # Analyze
    result = analyzer.analyze_resume(resume_text, job_description)
    
    # Add metadata
    result['resume_file'] = resume_path
    result['job_description_file'] = job_description_path
    
    return result


def analyze_batch(
    resume_dir: str,
    job_description_path: str,
    output_path: Optional[str] = None,
    file_extensions: List[str] = None
) -> List[dict]:
    """Analyze multiple resume files against a job description."""
    
    if file_extensions is None:
        file_extensions = ['.pdf', '.txt']
    
    analyzer = ResumeAnalyzer()
    resume_dir_obj = Path(resume_dir)
    results = []
    
    # Find all resume files
    resume_files = []
    for ext in file_extensions:
        resume_files.extend(resume_dir_obj.glob(f"*{ext}"))
    
    print(f"Found {len(resume_files)} resume files to analyze...")
    
    for resume_file in resume_files:
        try:
            print(f"Analyzing: {resume_file.name}")
            result = analyze_single_file(
                analyzer, 
                str(resume_file), 
                job_description_path
            )
            results.append(result)
            
        except Exception as e:
            print(f"Error analyzing {resume_file.name}: {e}")
            results.append({
                'resume_file': str(resume_file),
                'job_description_file': job_description_path,
                'error': str(e)
            })
    
    return results


def save_results(results: List[dict], output_path: str):
    """Save analysis results to JSON file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Resume Analyzer CLI - Analyze resumes against job descriptions"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Single file analysis
    single_parser = subparsers.add_parser('single', help='Analyze a single resume')
    single_parser.add_argument(
        '--resume', '-r',
        required=True,
        help='Path to resume file (PDF or TXT)'
    )
    single_parser.add_argument(
        '--job-description', '-jd',
        required=True,
        help='Path to job description file'
    )
    single_parser.add_argument(
        '--output', '-o',
        help='Output file path (JSON format)'
    )
    
    # Batch analysis
    batch_parser = subparsers.add_parser('batch', help='Analyze multiple resumes')
    batch_parser.add_argument(
        '--resume-dir', '-d',
        required=True,
        help='Directory containing resume files'
    )
    batch_parser.add_argument(
        '--job-description', '-jd',
        required=True,
        help='Path to job description file'
    )
    batch_parser.add_argument(
        '--output', '-o',
        required=True,
        help='Output file path (JSON format)'
    )
    batch_parser.add_argument(
        '--extensions',
        nargs='+',
        default=['.pdf', '.txt'],
        help='File extensions to process (default: .pdf .txt)'
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'single':
            analyzer = ResumeAnalyzer()
            result = analyze_single_file(
                analyzer, 
                args.resume, 
                args.job_description,
                args.output
            )
            
            print("\n=== ANALYSIS RESULT ===")
            print(f"Score: {result['score']:.2f}")
            print(f"Matched Skills: {', '.join(result['matched_skills'])}")
            print(f"Missing Skills: {', '.join(result['missing_skills'])}")
            print(f"Summary: {result['summary']}")
            
            if args.output:
                save_results([result], args.output)
                print(f"\nResults saved to: {args.output}")
        
        elif args.command == 'batch':
            results = analyze_batch(
                args.resume_dir,
                args.job_description,
                args.output,
                args.extensions
            )
            
            # Print summary
            successful = [r for r in results if 'error' not in r]
            failed = [r for r in results if 'error' in r]
            
            print(f"\n=== BATCH ANALYSIS SUMMARY ===")
            print(f"Total files: {len(results)}")
            print(f"Successful: {len(successful)}")
            print(f"Failed: {len(failed)}")
            
            if successful:
                avg_score = sum(r['score'] for r in successful) / len(successful)
                print(f"Average score: {avg_score:.2f}")
            
            save_results(results, args.output)
            print(f"Results saved to: {args.output}")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
