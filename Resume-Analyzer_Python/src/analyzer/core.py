"""
Core resume analysis functionality.
"""

import json
import os
from typing import Dict, List, Tuple, Optional
import re
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .utils import TextProcessor, SkillMatcher


class ResumeAnalyzer:
    """
    Main class for analyzing resumes against job descriptions.
    """
    
    def __init__(self, skills_file: Optional[str] = None):
        """
        Initialize the ResumeAnalyzer.
        
        Args:
            skills_file: Path to skills JSON file. If None, uses default.
        """
        if skills_file is None:
            skills_file = Path(__file__).parent / "skills.json"
        
        self.skills_data = self._load_skills(skills_file)
        self.text_processor = TextProcessor()
        self.skill_matcher = SkillMatcher(self.skills_data)
        
        # Initialize TF-IDF vectorizer for semantic similarity
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=5000
        )
    
    def _load_skills(self, skills_file: str) -> Dict:
        """Load skills data from JSON file."""
        try:
            with open(skills_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Return default skills structure if file doesn't exist
            return {
                "technical_skills": [],
                "soft_skills": [],
                "programming_languages": [],
                "frameworks": [],
                "tools": [],
                "certifications": []
            }
    
    def extract_text_from_pdf(self, pdf_file) -> str:
        """
        Extract text from PDF file using multiple methods with fallbacks.
        
        Args:
            pdf_file: PDF file object or path
            
        Returns:
            Extracted text string
        """
        text = ""
        
        # Method 1: Try PyPDF2 for direct text extraction (faster)
        try:
            import PyPDF2
            if hasattr(pdf_file, 'read'):
                # Reset file pointer if it's a file object
                pdf_file.seek(0)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
            else:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text.strip():
                    text += page_text + "\n"
            
            if text.strip():
                return self.text_processor.clean_text(text)
                
        except ImportError:
            print("PyPDF2 not available, trying alternative method...")
        except Exception as e:
            print(f"PyPDF2 extraction failed: {e}, trying alternative method...")
        
        # Method 2: Use pdf2image + OCR as fallback
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_file)
            
            for i, image in enumerate(images):
                try:
                    # Use OCR to extract text from image
                    page_text = pytesseract.image_to_string(image, config='--psm 6')
                    if page_text.strip():
                        text += page_text + "\n"
                except Exception as e:
                    print(f"OCR error on page {i+1}: {e}")
                    continue
            
            if text.strip():
                return self.text_processor.clean_text(text)
                
        except Exception as e:
            print(f"pdf2image + OCR extraction failed: {e}")
        
        # Method 3: Try alternative PDF libraries
        try:
            import fitz  # PyMuPDF
            if hasattr(pdf_file, 'read'):
                pdf_file.seek(0)
                doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
            else:
                doc = fitz.open(pdf_file)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                page_text = page.get_text()
                if page_text.strip():
                    text += page_text + "\n"
            
            doc.close()
            if text.strip():
                return self.text_processor.clean_text(text)
                
        except ImportError:
            print("PyMuPDF not available")
        except Exception as e:
            print(f"PyMuPDF extraction failed: {e}")
        
        # If all methods fail
        if not text.strip():
            raise Exception(
                "No text could be extracted from PDF. Please ensure:\n"
                "1. The PDF is not password protected\n"
                "2. The PDF contains selectable text (not just images)\n"
                "3. Required dependencies are installed (poppler-utils, tesseract)\n"
                "4. Try converting the PDF to a text file instead"
            )
        
        return self.text_processor.clean_text(text)
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from various file formats.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text string
        """
        file_path_obj = Path(file_path)
        suffix = file_path_obj.suffix.lower()
        
        if suffix == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif suffix == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return self.text_processor.clean_text(f.read())
        else:
            raise ValueError(f"Unsupported file format: {suffix}")
    
    def analyze_resume(self, resume_text: str, job_description: str) -> Dict:
        """
        Analyze a resume against a job description.
        
        Args:
            resume_text: Resume content as text
            job_description: Job description text
            
        Returns:
            Dictionary containing analysis results
        """
        # Clean and process texts
        clean_resume = self.text_processor.clean_text(resume_text)
        clean_jd = self.text_processor.clean_text(job_description)
        
        # Extract skills from both texts
        resume_skills = self.skill_matcher.extract_skills(clean_resume)
        jd_skills = self.skill_matcher.extract_skills(clean_jd)
        
        # Calculate skill match
        matched_skills, missing_skills = self._calculate_skill_match(
            resume_skills, jd_skills
        )
        
        # Calculate semantic similarity
        semantic_score = self._calculate_semantic_similarity(clean_resume, clean_jd)
        
        # Calculate overall score
        skill_score = len(matched_skills) / len(jd_skills) if jd_skills else 0
        overall_score = (skill_score * 0.7 + semantic_score * 0.3) * 100
        
        # Generate summary
        summary = self._generate_summary(
            overall_score, matched_skills, missing_skills, semantic_score
        )
        
        return {
            'score': round(overall_score, 2),
            'skill_score': round(skill_score * 100, 2),
            'semantic_score': round(semantic_score * 100, 2),
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'resume_skills': resume_skills,
            'jd_skills': jd_skills,
            'summary': summary
        }
    
    def _calculate_skill_match(self, resume_skills: List[str], jd_skills: List[str]) -> Tuple[List[str], List[str]]:
        """Calculate which skills match and which are missing."""
        matched = []
        missing = []
        
        for skill in jd_skills:
            # Find the actual resume skill that matches
            matching_resume_skill = None
            for res_skill in resume_skills:
                if self.skill_matcher.is_similar_skill(skill, res_skill):
                    matching_resume_skill = res_skill
                    break
            
            if matching_resume_skill:
                # Include both the JD skill and the matched resume skill
                matched.append(f"{skill} (found as: {matching_resume_skill})")
            else:
                missing.append(skill)
        
        return matched, missing
    
    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts using TF-IDF."""
        try:
            # Fit and transform texts
            tfidf_matrix = self.vectorizer.fit_transform([text1, text2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return float(similarity)
            
        except Exception:
            return 0.0
    
    def _generate_summary(
        self, 
        score: float, 
        matched_skills: List[str], 
        missing_skills: List[str],
        semantic_score: float
    ) -> str:
        """Generate a summary of the analysis results."""
        if score >= 80:
            rating = "Excellent"
            recommendation = "This candidate is highly qualified for the position."
        elif score >= 60:
            rating = "Good"
            recommendation = "This candidate is well-suited for the position with some gaps."
        elif score >= 40:
            rating = "Fair"
            recommendation = "This candidate has some relevant skills but may need additional training."
        else:
            rating = "Poor"
            recommendation = "This candidate may not be suitable for the position."
        
        summary = f"Overall Score: {score:.1f}/100 ({rating})\n"
        summary += f"Skill Match: {len(matched_skills)}/{len(matched_skills) + len(missing_skills)} required skills\n"
        summary += f"Semantic Similarity: {semantic_score:.1f}/100\n"
        summary += f"\nRecommendation: {recommendation}\n"
        
        if matched_skills:
            summary += f"\nMatched Skills: {', '.join(matched_skills[:10])}"
            if len(matched_skills) > 10:
                summary += f" (and {len(matched_skills) - 10} more)"
        
        if missing_skills:
            summary += f"\nMissing Skills: {', '.join(missing_skills[:5])}"
            if len(missing_skills) > 5:
                summary += f" (and {len(missing_skills) - 5} more)"
        
        return summary
