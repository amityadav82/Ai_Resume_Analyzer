"""
Resume Analyzer Package

A comprehensive package for analyzing resumes against job descriptions.
"""

from .core import ResumeAnalyzer
from .utils import TextProcessor, SkillMatcher

__version__ = "1.0.0"
__all__ = ["ResumeAnalyzer", "TextProcessor", "SkillMatcher"]
