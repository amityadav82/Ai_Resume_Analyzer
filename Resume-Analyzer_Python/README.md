# Resume Analyzer Python

A Python application for analyzing resumes and job descriptions using FastAPI and OCR capabilities.

## Features

- Extract text from PDF resumes using OCR
- Analyze resume content against job descriptions
- Score candidate fit based on skills and experience
- RESTful API for integration
- CLI for batch processing
- Docker support

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### API Server
```bash
python src/app.py
```

### CLI Batch Processing
```bash
python src/cli.py --resume path/to/resume.pdf --job-description path/to/jd.txt
```

### Docker
```bash
docker build -t resume-analyzer .
docker run -p 8000:8000 resume-analyzer
```

## API Endpoints

- `POST /analyze` - Analyze a resume against a job description

## Project Structure

- `src/app.py` - FastAPI application
- `src/cli.py` - Command-line interface
- `src/analyzer/` - Core analysis modules
- `examples/` - Sample files for testing
