"""
Utility functions for text processing and skill matching.
"""

import re
import json
from typing import List, Dict, Set, Tuple
from difflib import SequenceMatcher


class TextProcessor:
    """Class for processing and cleaning text."""
    
    def __init__(self):
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'before', 'after', 'above', 'below', 'between', 'among', 'under', 'over'
        }
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep alphanumeric, spaces, and common punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\-\(\)]', ' ', text)
        
        # Remove extra spaces
        text = text.strip()
        
        return text
    
    def extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text."""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def extract_words(self, text: str) -> List[str]:
        """Extract words from text, removing stop words."""
        words = re.findall(r'\b\w+\b', text.lower())
        return [word for word in words if word not in self.stop_words and len(word) > 2]
    
    def extract_n_grams(self, text: str, n: int = 2) -> List[str]:
        """Extract n-grams from text."""
        words = self.extract_words(text)
        n_grams = []
        
        for i in range(len(words) - n + 1):
            n_gram = ' '.join(words[i:i + n])
            n_grams.append(n_gram)
        
        return n_grams


class SkillMatcher:
    """Class for matching and extracting skills from text."""
    
    def __init__(self, skills_data: Dict):
        """
        Initialize SkillMatcher with skills data.
        
        Args:
            skills_data: Dictionary containing skill categories and lists
        """
        self.skills_data = skills_data
        self.all_skills = self._flatten_skills()
        self.skill_patterns = self._create_skill_patterns()
    
    def _flatten_skills(self) -> Set[str]:
        """Flatten all skills into a single set."""
        all_skills = set()
        
        for category, skills in self.skills_data.items():
            if isinstance(skills, list):
                all_skills.update(skills)
            elif isinstance(skills, dict):
                for subcategory, subskills in skills.items():
                    if isinstance(subskills, list):
                        all_skills.update(subskills)
        
        return all_skills
    
    def _create_skill_patterns(self) -> Dict[str, str]:
        """Create regex patterns for skill matching."""
        patterns = {}
        
        for skill in self.all_skills:
            # Create flexible pattern that handles variations
            escaped_skill = re.escape(skill.lower())
            # Allow for word boundaries and optional characters
            pattern = r'\b' + escaped_skill.replace(r'\ ', r'[\s\-]*') + r'\b'
            patterns[skill.lower()] = pattern
        
        return patterns
    
    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from text.
        
        Args:
            text: Text to extract skills from
            
        Returns:
            List of found skills
        """
        found_skills = set()
        text_lower = text.lower()
        
        # Direct skill matching
        for skill, pattern in self.skill_patterns.items():
            if re.search(pattern, text_lower, re.IGNORECASE):
                found_skills.add(skill)
        
        # Additional pattern-based extraction
        found_skills.update(self._extract_technical_terms(text_lower))
        found_skills.update(self._extract_certifications(text_lower))
        found_skills.update(self._extract_experience_years(text_lower))
        
        return list(found_skills)
    
    def _extract_technical_terms(self, text: str) -> Set[str]:
        """Extract technical terms and technologies."""
        technical_terms = set()
        
        # Programming languages (expanded)
        lang_pattern = r'\b(python|java|javascript|typescript|go|rust|c\+\+|c#|php|ruby|swift|kotlin|scala|r|matlab|sql|html|css|bash|shell|powershell|perl|haskell|clojure|erlang|elixir|dart|assembly|c|objective-c)\b'
        technical_terms.update(re.findall(lang_pattern, text))
        
        # Frameworks and libraries (expanded)
        framework_pattern = r'\b(react|angular|vue|django|flask|spring|express|node\.?js|tensorflow|pytorch|pandas|numpy|scikit-learn|fastapi|rails|laravel|symfony|asp\.net|keras|matplotlib|seaborn|plotly|bootstrap|tailwind|sass|less|webpack|babel|gulp|grunt|jquery|ember|backbone|meteor|next\.js|nuxt\.js|svelte|gatsby|d3\.js|three\.js|electron|react native|flutter|xamarin|ionic|cordova|phonegap)\b'
        technical_terms.update(re.findall(framework_pattern, text))
        
        # Tools and platforms (expanded)
        tool_pattern = r'\b(docker|kubernetes|aws|azure|gcp|jenkins|git|github|gitlab|jira|confluence|slack|figma|photoshop|illustrator|heroku|digital ocean|linode|postman|insomnia|swagger|microsoft teams|trello|asana|notion|sketch|adobe xd|invision|zeplin|framer|principle|monday\.com|basecamp|clickup|airtable|terraform|ansible|chef|puppet|vagrant|virtualbox|vmware)\b'
        technical_terms.update(re.findall(tool_pattern, text))
        
        # Databases (expanded)
        db_pattern = r'\b(mysql|postgresql|mongodb|redis|elasticsearch|cassandra|neo4j|oracle|sql server|sqlite|mariadb|dynamodb|couchdb|firebase|supabase|planetscale|cockroachdb|influxdb|timescaledb|clickhouse|snowflake|bigquery|redshift|hadoop|spark|kafka|rabbitmq|apache airflow)\b'
        technical_terms.update(re.findall(db_pattern, text))
        
        # Extract skills from context (e.g., "experienced with Python", "knowledge of React")
        context_patterns = [
            r'(?:experienced|experience|skilled|knowledge|proficient|expertise|familiarity|working|worked|used|using|developed|developed with|built|built with|created|created with|implemented|implemented with|designed|designed with|managed|managed with|administered|administered with|configured|configured with|deployed|deployed with|maintained|maintained with|optimized|optimized with|integrated|integrated with|migrated|migrated with|troubleshoot|troubleshooting|debug|debugging|testing|tested|automated|automation|monitoring|monitored|analyzing|analysis|modeling|modeled|machine learning|data science|artificial intelligence|deep learning|natural language processing|computer vision|statistics|data analysis|data visualization|database design|system design|software architecture|cloud computing|devops|microservices|api development|web development|mobile development|full stack development|backend development|frontend development|ui/ux design|cybersecurity|network security|information security|blockchain|cryptocurrency|fintech|agile|scrum|test driven development|continuous integration|continuous deployment)\s+(?:with|in|using|of|on|for|at|by|through|via|alongside|combined with|along with|together with)\s+([a-zA-Z0-9\s\.\-\+\(\)]+?)(?:\s|,|\.|;|$|and|or)',
            r'(?:experience|skilled|knowledge|proficient|expertise|familiarity|working|worked|used|using|developed|built|created|implemented|designed|managed|administered|configured|deployed|maintained|optimized|integrated|migrated|troubleshoot|debug|testing|automated|monitoring|analyzing|modeling)\s+in\s+([a-zA-Z0-9\s\.\-\+\(\)]+?)(?:\s|,|\.|;|$|and|or)',
            r'(?:strong|excellent|good|solid|deep|extensive|comprehensive|advanced|intermediate|beginner|basic|fundamental)\s+(?:experience|knowledge|understanding|skills|proficiency|expertise|familiarity|background|background in|background with|experience with|experience in|knowledge of|knowledge in|understanding of|understanding in|skills in|skills with|proficiency in|proficiency with|expertise in|expertise with|familiarity with|familiarity in)\s+(?:with|in|of|on|for|at|by|through|via|alongside|combined with|along with|together with)\s+([a-zA-Z0-9\s\.\-\+\(\)]+?)(?:\s|,|\.|;|$|and|or)'
        ]
        
        for pattern in context_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    skill = match[0].strip().lower()
                else:
                    skill = match.strip().lower()
                
                # Clean up the skill name
                skill = re.sub(r'[^\w\s\.\-\+]', '', skill)
                skill = re.sub(r'\s+', ' ', skill).strip()
                
                if len(skill) > 2 and len(skill) < 50:  # Reasonable skill name length
                    technical_terms.add(skill)
        
        return technical_terms
    
    def _extract_certifications(self, text: str) -> Set[str]:
        """Extract certification names."""
        certifications = set()
        
        cert_patterns = [
            r'\b(aws certified|azure certified|google certified|pmp|cissp|cisa|cism|comptia|microsoft certified)\b',
            r'\b(certified\s+\w+|\w+\s+certification)\b'
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text)
            certifications.update(matches)
        
        return certifications
    
    def _extract_experience_years(self, text: str) -> Set[str]:
        """Extract experience-related terms."""
        experience_terms = set()
        
        exp_pattern = r'\b(\d+\+?\s*years?\s+(of\s+)?(experience|exp))\b'
        matches = re.findall(exp_pattern, text)
        for match in matches:
            experience_terms.add(' '.join(match).strip())
        
        return experience_terms
    
    def is_similar_skill(self, skill1: str, skill2: str, threshold: float = 0.8) -> bool:
        """
        Check if two skills are similar using string similarity.
        
        Args:
            skill1: First skill
            skill2: Second skill
            threshold: Similarity threshold (0-1)
            
        Returns:
            True if skills are similar
        """
        # Direct match
        if skill1.lower() == skill2.lower():
            return True
        
        # Similarity check
        similarity = SequenceMatcher(None, skill1.lower(), skill2.lower()).ratio()
        
        # Check for substring match
        if skill1.lower() in skill2.lower() or skill2.lower() in skill1.lower():
            return True
        
        return similarity >= threshold
    
    def get_skill_category(self, skill: str) -> str:
        """Get the category of a skill."""
        skill_lower = skill.lower()
        
        for category, skills in self.skills_data.items():
            if isinstance(skills, list):
                if any(self.is_similar_skill(skill, cat_skill) for cat_skill in skills):
                    return category
            elif isinstance(skills, dict):
                for subcategory, subskills in skills.items():
                    if isinstance(subskills, list):
                        if any(self.is_similar_skill(skill, subskill) for subskill in subskills):
                            return f"{category}_{subcategory}"
        
        return "other"


# Simple function for backward compatibility
def clean_text(text: str) -> str:
    """Simple text cleaning function."""
    return re.sub(r'\s+', ' ', text).strip()