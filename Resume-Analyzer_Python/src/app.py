"""
FastAPI application for resume analysis.
Provides REST API endpoints for analyzing resumes against job descriptions.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn
import logging

from analyzer.core import ResumeAnalyzer

app = FastAPI(
    title="Resume Analyzer API",
    description="API for analyzing resumes against job descriptions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize analyzer
analyzer = ResumeAnalyzer()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnalysisRequest(BaseModel):
    job_description: str
    resume_text: Optional[str] = None
    
    class Config:
        # Allow extra fields and handle string conversion
        extra = "forbid"


class AnalysisResponse(BaseModel):
    score: float
    matched_skills: list
    missing_skills: list
    analysis_summary: str


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Resume Analyzer API is running"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    job_description: str = Form(...),
    resume_file: UploadFile = File(...)
):
    """
    Analyze a resume against a job description.
    
    Args:
        job_description: The job description text
        resume_file: Optional resume file (PDF, DOC, TXT)
    
    Returns:
        Analysis results including score and matched skills
    """
    try:
        # Validate inputs
        if not job_description or not job_description.strip():
            raise HTTPException(
                status_code=422, 
                detail="Job description is required and cannot be empty"
            )
        
        # Validate file type and name
        if not resume_file.filename:
            raise HTTPException(
                status_code=422, 
                detail="Invalid file: filename is missing"
            )
        
        # Extract text from uploaded file
        resume_text = ""
        file_extension = resume_file.filename.lower().split('.')[-1]
        
        print(f"Processing file: {resume_file.filename}, extension: {file_extension}")
        
        if file_extension == 'pdf':
            try:
                resume_text = analyzer.extract_text_from_pdf(resume_file.file)
                print(f"PDF text extracted, length: {len(resume_text)}")
            except Exception as e:
                print(f"PDF processing error: {e}")
                raise HTTPException(
                    status_code=422,
                    detail=f"PDF processing failed: {str(e)}. Please try uploading a TXT file instead."
                )
        elif file_extension == 'txt':
            try:
                resume_text = resume_file.file.read().decode('utf-8')
                print(f"TXT text extracted, length: {len(resume_text)}")
            except Exception as e:
                print(f"TXT processing error: {e}")
                raise HTTPException(
                    status_code=422,
                    detail=f"Text file processing failed: {str(e)}"
                )
        else:
            raise HTTPException(
                status_code=422, 
                detail=f"Unsupported file format: {file_extension}. Please upload PDF or TXT files."
            )
        
        if not resume_text or not resume_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No text could be extracted from the uploaded file. Please ensure the file is not empty or corrupted."
            )
        
        # Analyze resume against job description
        print("Starting analysis...")
        result = analyzer.analyze_resume(resume_text, job_description)
        print(f"Analysis completed, score: {result['score']}")
        
        return AnalysisResponse(
            score=result['score'],
            matched_skills=result['matched_skills'],
            missing_skills=result['missing_skills'],
            analysis_summary=result['summary']
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/analyze-text", response_model=AnalysisResponse)
async def analyze_resume_text(request: AnalysisRequest):
    """
    Analyze resume text against a job description.
    
    Args:
        request: Contains job_description and resume_text
    
    Returns:
        Analysis results including score and matched skills
    """
    try:
        if not request.resume_text:
            raise HTTPException(status_code=400, detail="Resume text is required")
        
        # Analyze resume against job description
        result = analyzer.analyze_resume(request.resume_text, request.job_description)
        
        return AnalysisResponse(
            score=result['score'],
            matched_skills=result['matched_skills'],
            missing_skills=result['missing_skills'],
            analysis_summary=result['summary']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
