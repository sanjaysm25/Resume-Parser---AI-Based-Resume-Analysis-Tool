"""
Resume Parser - AI-based resume extraction and analysis tool
Extracts structured information from resumes and ranks them based on job relevance
"""

import re
import os
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import pdfplumber
from docx import Document
from PIL import Image
import pytesseract
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd


class ResumeParser:
    """Main class for parsing resumes and extracting information"""
    
    def __init__(self):
        """Initialize the resume parser with NLP model"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model 'en_core_web_sm' not found.")
            print("Please install it using: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Common patterns for extraction
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        self.url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        
        # Common skill keywords - expanded list
        self.skill_keywords = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'rust', 'ruby', 'php', 'r', 'swift', 'kotlin',
            # Web Technologies
            'html', 'css', 'react', 'angular', 'vue', 'node.js', 'nodejs', 'express', 'django', 'flask', 'fastapi', 'spring', 'spring boot',
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite', 'cassandra',
            # AI/ML
            'machine learning', 'deep learning', 'ml', 'ai', 'artificial intelligence', 'nlp', 'natural language processing',
            'computer vision', 'neural networks', 'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'scikit learn',
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s', 'jenkins', 'ci/cd', 'terraform',
            # Tools & Others
            'git', 'github', 'gitlab', 'linux', 'unix', 'agile', 'scrum', 'jira', 'confluence',
            'project management', 'data analysis', 'statistics', 'pandas', 'numpy', 'matplotlib',
            'rest api', 'graphql', 'microservices', 'api', 'json', 'xml'
        ]
        
        # Words to exclude from skills (common non-skill words)
        self.exclude_words = {
            'the', 'and', 'or', 'for', 'with', 'from', 'this', 'that', 'have', 'has', 'had',
            'was', 'were', 'been', 'being', 'are', 'is', 'am', 'be', 'to', 'of', 'in', 'on',
            'at', 'by', 'as', 'an', 'a', 'it', 'its', 'they', 'them', 'their', 'there',
            'these', 'those', 'which', 'who', 'what', 'when', 'where', 'why', 'how',
            'can', 'could', 'should', 'would', 'may', 'might', 'must', 'will', 'shall',
            'experience', 'work', 'job', 'position', 'role', 'company', 'years', 'year',
            'month', 'months', 'present', 'past', 'current', 'previous', 'junior', 'senior',
            'level', 'degree', 'education', 'university', 'college', 'school', 'cgpa', 'gpa',
            'percentage', 'skills', 'technical', 'projects', 'project', 'developed', 'development',
            'bengaluru', 'bangalore', 'karnataka', 'india', 'mangalore', 'moodbidri',
            'institute', 'engineering', 'technology', 'cbse', 'pu', 'college', 'school',
            'secondary', 'senior', 'address', 'linkedin', 'github', 'portfolio', 'email',
            'mobile', 'number', 'phone', 'contact'
        }
        
        # Location and institution indicators to exclude
        self.location_indicators = [
            'bengaluru', 'bangalore', 'mumbai', 'delhi', 'hyderabad', 'chennai', 'pune',
            'kolkata', 'ahmedabad', 'karnataka', 'maharashtra', 'tamil nadu', 'gujarat',
            'west bengal', 'india', 'street', 'road', 'avenue', 'lane', 'main', 'address'
        ]
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, docx_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(docx_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error extracting text from DOCX: {e}")
            return ""
    
    def extract_text_from_image(self, image_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return ""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from various file formats"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            return self.extract_text_from_image(file_path)
        else:
            print(f"Unsupported file format: {file_ext}")
            return ""
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text"""
        emails = re.findall(self.email_pattern, text)
        return emails[0] if emails else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        phones = re.findall(self.phone_pattern, text)
        return phones[0] if phones else None
    
    def extract_name(self, text: str) -> Optional[str]:
        """Extract name from resume (usually first line or after keywords)"""
        lines = text.split('\n')
        # Try to find name in first few lines
        for i, line in enumerate(lines[:10]):
            line = line.strip()
            if len(line) > 0 and len(line) < 50:
                # Check if it looks like a name (not email, phone, or URL)
                if not re.search(self.email_pattern, line) and \
                   not re.search(self.phone_pattern, line) and \
                   not re.search(self.url_pattern, line):
                    # Use NLP to check if it's likely a person's name
                    if self.nlp:
                        doc = self.nlp(line)
                        if any(ent.label_ == "PERSON" for ent in doc.ents):
                            return line
                    # Fallback: return first substantial line
                    if i < 3 and len(line.split()) <= 4:
                        return line
        return None
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume with improved accuracy - works with any resume format"""
        text_lower = text.lower()
        found_skills = []
        
        # Look for skills section explicitly
        skills_section = ""
        lines = text.split('\n')
        in_skills_section = False
        skills_start_idx = -1
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            # Check if this line indicates skills section
            if any(keyword in line_lower for keyword in ['skills', 'technical skills', 'technologies', 'tools', 'languages', 'competencies']):
                in_skills_section = True
                skills_start_idx = i
                # Get next 15-25 lines as they likely contain skills
                for j in range(i+1, min(i+30, len(lines))):
                    next_line = lines[j].strip()
                    # Stop if we hit another major section (but allow some flexibility)
                    if next_line and len(next_line) > 3:
                        if any(keyword in next_line.lower() for keyword in ['experience', 'employment', 'work history', 
                                                                             'education', 'academic', 'qualification',
                                                                             'projects', 'project', 'certifications', 
                                                                             'awards', 'objective', 'summary']):
                            # Check if it's actually a section header (short line, all caps, or followed by colon)
                            if (len(next_line) < 30 and 
                                (next_line.isupper() or ':' in next_line or 
                                 any(word in next_line.lower() for word in ['experience', 'education', 'projects']))):
                                break
                    if next_line:
                        skills_section += next_line + " "
                break
        
        # If no explicit skills section, look for common skill patterns in full text
        search_text = skills_section.lower() if skills_section else text_lower
        
        # Extract skills from colon-separated format (e.g., "Languages: Python, JavaScript")
        # Process both skills_section and full text to catch all formats
        text_to_parse = skills_section if skills_section else text
        for line in text_to_parse.split('\n'):
            line = line.strip()
            if ':' in line:
                # Extract everything after the colon
                parts = line.split(':', 1)
                if len(parts) == 2:
                    skills_part = parts[1].strip()
                    # Split by comma and process each item
                    items = [item.strip() for item in skills_part.split(',')]
                    for item in items:
                        item_clean = item.strip()
                        # Remove parentheses and extra info
                        item_clean = re.sub(r'\([^)]*\)', '', item_clean).strip()
                        if len(item_clean) > 1 and len(item_clean) < 50:
                            item_lower = item_clean.lower()
                            # Check against known skills
                            for skill in self.skill_keywords:
                                skill_lower = skill.lower()
                                # Match if skill is in item or item is in skill (for abbreviations)
                                if (skill_lower in item_lower or item_lower in skill_lower or 
                                    item_lower == skill_lower):
                                    if ' ' in skill:
                                        skill_formatted = skill.title()
                                    elif skill_lower in ['ai', 'ml', 'nlp', 'api', 'rest', 'json', 'xml', 'html', 'css', 'sql']:
                                        skill_formatted = skill.upper()
                                    else:
                                        skill_formatted = skill.capitalize()
                                    if skill_formatted not in found_skills:
                                        found_skills.append(skill_formatted)
                                    break
                            # Also check if item itself is a known skill (for exact matches)
                            if item_lower in [s.lower() for s in self.skill_keywords]:
                                if item_clean not in found_skills and item_lower not in [s.lower() for s in found_skills]:
                                    found_skills.append(item_clean)
        
        # Check for common skill keywords (case-insensitive) with word boundaries
        for skill in self.skill_keywords:
            skill_lower = skill.lower()
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, search_text, re.IGNORECASE):
                # Format skill name properly
                if ' ' in skill:
                    skill_formatted = skill.title()
                elif skill_lower in ['ai', 'ml', 'nlp', 'api', 'rest', 'json', 'xml', 'html', 'css', 'sql']:
                    skill_formatted = skill.upper()
                else:
                    skill_formatted = skill.capitalize()
                
                if skill_formatted not in found_skills:
                    found_skills.append(skill_formatted)
        
        # Extract additional technical terms from skills section if available
        if skills_section and self.nlp:
            doc = self.nlp(skills_section)
            for token in doc:
                token_lower = token.text.lower().strip()
                token_text = token.text.strip()
                
                # Skip if already found, too short, or in exclude list
                if (token_lower in [s.lower() for s in found_skills] or 
                    len(token_text) < 2 or 
                    token_lower in self.exclude_words or
                    token_lower in self.location_indicators or
                    token.is_stop or
                    token.is_punct or
                    token.is_digit or
                    token.is_space):
                    continue
                
                # Additional check: skip if it's a location or institution name
                if any(loc in token_lower for loc in self.location_indicators):
                    continue
                
                # Skip common non-technical words
                if token_lower in ['engineering', 'technology', 'institute', 'university', 'college', 
                                   'school', 'secondary', 'senior', 'junior', 'level', 'years', 'year',
                                   'cgpa', 'gpa', 'percentage', 'address', 'email', 'phone', 'mobile']:
                    continue
                
                # Look for technical terms - be more selective
                # Only add if it's a proper noun (likely a technology) or a known tech term
                if token.pos_ == 'PROPN' and len(token_text) > 2:
                    # Check if it looks like a technology (has uppercase, or is a known tech term)
                    if (token_text.isupper() or 
                        (token_text[0].isupper() and len(token_text) > 2) or
                        token_lower in ['mern', 'rest', 'api', 'json', 'xml', 'html5', 'css3', 'aws', 'gcp', 'azure']):
                        if token_text not in found_skills:
                            found_skills.append(token_text)
        
        # Remove duplicates, filter out obvious non-skills, and sort
        filtered_skills = []
        for skill in found_skills:
            skill_lower = skill.lower()
            # Final filtering - exclude obvious non-skills
            if (len(skill) > 2 and 
                skill_lower not in self.exclude_words and
                skill_lower not in self.location_indicators and
                not any(word in skill_lower for word in ['institute', 'university', 'college', 'school', 'secondary', 'senior'])):
                filtered_skills.append(skill)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_skills = []
        for skill in filtered_skills:
            skill_lower = skill.lower()
            if skill_lower not in seen:
                seen.add(skill_lower)
                unique_skills.append(skill)
        
        unique_skills.sort(key=lambda x: x.lower())
        return unique_skills
    
    def extract_experience(self, text: str) -> List[Dict]:
        """Extract work experience from resume with improved parsing"""
        experience = []
        lines = text.split('\n')
        
        # Look for experience section
        exp_keywords = ['experience', 'employment', 'work history', 'career', 'professional experience', 'work']
        in_exp_section = False
        exp_lines = []
        section_start = -1
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            # Check if this line indicates experience section
            if any(keyword in line_lower for keyword in exp_keywords) and len(line_lower) < 30:
                in_exp_section = True
                section_start = i
                continue
            
            # Collect lines in experience section (stop at next major section)
            if in_exp_section:
                line_stripped = line.strip()
                if not line_stripped:
                    continue
                # Stop if we hit another major section
                if any(keyword in line_lower for keyword in ['education', 'projects', 'skills', 'certifications', 'awards']):
                    break
                exp_lines.append(line_stripped)
        
        # Parse experience entries
        if exp_lines:
            current_exp = {}
            for line in exp_lines:
                line_clean = line.strip()
                if not line_clean:
                    if current_exp:
                        experience.append(current_exp)
                        current_exp = {}
                    continue
                
                # Look for company names (often in caps or with |)
                if '|' in line_clean:
                    parts = line_clean.split('|')
                    if len(parts) >= 2:
                        company = parts[0].strip()
                        position = parts[1].strip()
                        current_exp = {
                            'company': company,
                            'position': position,
                            'duration': None
                        }
                        continue
                
                # Look for patterns like "Company Name | Position" or "Position at Company"
                if ' at ' in line_clean.lower():
                    parts = line_clean.split(' at ', 1)
                    if len(parts) == 2:
                        current_exp = {
                            'company': parts[1].strip(),
                            'position': parts[0].strip(),
                            'duration': None
                        }
                        continue
                
                # Check if line contains company name (using NLP)
                if self.nlp:
                    doc = self.nlp(line_clean)
                    orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
                    if orgs and not current_exp.get('company'):
                        current_exp['company'] = orgs[0]
                        # Try to find position in same line
                        if len(line_clean.split()) < 10:  # Short line likely has position
                            words = [w for w in line_clean.split() if w.lower() not in ['at', 'the', 'a', 'an']]
                            if words:
                                current_exp['position'] = ' '.join(words[:3])
                
                # Look for date patterns (duration)
                date_pattern = r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4}\s*[-–—]\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|[present|current])'
                if re.search(date_pattern, line_clean, re.IGNORECASE):
                    current_exp['duration'] = line_clean
                    continue
            
            # Add last experience if exists
            if current_exp:
                experience.append(current_exp)
        
        return experience
    
    def extract_education(self, text: str) -> List[Dict]:
        """Extract education information from resume with improved parsing"""
        education = []
        lines = text.split('\n')
        
        # Look for education section
        edu_keywords = ['education', 'academic', 'qualification', 'qualifications']
        in_edu_section = False
        edu_lines = []
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            # Check if this line indicates education section
            if any(keyword in line_lower for keyword in edu_keywords) and len(line_lower) < 30:
                in_edu_section = True
                continue
            
            # Collect lines in education section
            if in_edu_section:
                line_stripped = line.strip()
                if not line_stripped:
                    # Empty line might indicate end, but continue to get more
                    continue
                # Stop if we hit another major section
                if any(keyword in line_lower for keyword in ['experience', 'projects', 'skills', 'certifications', 'awards', 'objective']):
                    break
                edu_lines.append(line_stripped)
        
        # Parse education entries - more robust parsing
        if edu_lines:
            seen_degrees = set()
            current_degree = None
            current_institution = None
            
            for line in edu_lines:
                line_clean = line.strip()
                if not line_clean or len(line_clean) < 3:
                    # Empty line might separate entries
                    if current_degree or current_institution:
                        edu_key = (current_degree or '').lower() + '|' + (current_institution or '').lower()
                        if edu_key not in seen_degrees and edu_key != '|':
                            seen_degrees.add(edu_key)
                            education.append({
                                'degree': current_degree,
                                'institution': current_institution
                            })
                        current_degree = None
                        current_institution = None
                    continue
                
                # Skip lines that are clearly not education (dates, percentages, CGPA, etc.)
                if (re.search(r'\d{4}\s*[-–—]\s*\d{4}', line_clean) and 
                    ('cgpa' in line_clean.lower() or 'gpa' in line_clean.lower() or 
                     'percentage' in line_clean.lower() or '%' in line_clean)):
                    continue
                
                # Skip lines that are just locations
                if any(loc in line_clean.lower() for loc in self.location_indicators) and len(line_clean.split()) < 5:
                    continue
                
                # Look for degree patterns
                degree_patterns = [
                    (r'\b(b\.?e\.?|bachelor|b\.?s\.?|b\.?a\.?|b\.?tech)\b', 'Bachelor'),
                    (r'\b(m\.?e\.?|master|m\.?s\.?|m\.?a\.?|m\.?tech|m\.?sc)\b', 'Master'),
                    (r'\b(ph\.?d\.?|doctorate|doctoral)\b', 'PhD'),
                    (r'\b(diploma)\b', 'Diploma'),
                    (r'\b(certificate)\b', 'Certificate')
                ]
                
                degree_match = None
                
                for pattern, deg_type in degree_patterns:
                    match = re.search(pattern, line_clean, re.IGNORECASE)
                    if match:
                        # Extract full degree name
                        words = line_clean.split()
                        degree_words = []
                        for i, word in enumerate(words):
                            if re.search(pattern, word, re.IGNORECASE):
                                # Get degree name (current word + next 2-4 words)
                                degree_words = words[i:min(i+6, len(words))]
                                break
                        if degree_words:
                            # Clean up degree name
                            degree_text = ' '.join(degree_words)
                            # Remove location info (usually after dash or comma)
                            degree_text = re.sub(r'\s*[-–—].*$', '', degree_text)
                            degree_text = re.sub(r'\s*[,].*$', '', degree_text)
                            degree_text = re.sub(r'\s*\(.*?\)', '', degree_text)
                            degree_match = degree_text.strip()
                            if len(degree_match) > 3:
                                current_degree = degree_match
                            break
                
                # Look for institution names
                institution = None
                
                # Check if line contains institution keywords
                if any(word in line_clean.lower() for word in ['institute', 'university', 'college', 'school']):
                    if self.nlp:
                        doc = self.nlp(line_clean)
                        # Get organizations
                        orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
                        if orgs:
                            # Filter out short ones and location-like names
                            valid_orgs = [org for org in orgs if len(org) > 5]
                            if valid_orgs:
                                institution = max(valid_orgs, key=len)
                    
                    # If no NLP result, extract manually
                    if not institution:
                        # Look for patterns like "Institution Name, Location"
                        parts = re.split(r'[,–—]', line_clean)
                        for part in parts:
                            part = part.strip()
                            # Check if it looks like an institution
                            if any(word in part.lower() for word in ['institute', 'university', 'college', 'school']):
                                if len(part) > 8:  # Reasonable length
                                    institution = part
                                    break
                
                if institution and len(institution) > 5:
                    current_institution = institution
            
            # Add last entry if exists
            if current_degree or current_institution:
                edu_key = (current_degree or '').lower() + '|' + (current_institution or '').lower()
                if edu_key not in seen_degrees and edu_key != '|':
                    education.append({
                        'degree': current_degree,
                        'institution': current_institution
                    })
        
        return education
    
    def parse_resume(self, file_path: str) -> Dict:
        """Parse a resume file and extract all information"""
        print(f"Parsing resume: {file_path}")
        text = self.extract_text(file_path)
        
        if not text:
            return {
                'file_path': file_path,
                'error': 'Could not extract text from file'
            }
        
        parsed_data = {
            'file_path': file_path,
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'skills': self.extract_skills(text),
            'experience': self.extract_experience(text),
            'education': self.extract_education(text),
            'raw_text': text  # Store full text for better matching
        }
        
        return parsed_data
    
    def calculate_relevance_score(self, resume_data: Dict, job_keywords: List[str]) -> float:
        """Calculate relevance score based on job keywords - works with any JD and resume"""
        if not job_keywords:
            return 0.0
        
        # Get full resume text
        resume_text = resume_data.get('raw_text', '').lower()
        
        # Get extracted skills (these are highly relevant)
        skills_list = [s.lower() for s in resume_data.get('skills', [])]
        skills_text = " ".join(skills_list)
        
        # Get experience and education text
        exp_text = " ".join([
            str(exp.get('company', '')) + " " + str(exp.get('position', ''))
            for exp in resume_data.get('experience', [])
        ]).lower()
        
        edu_text = " ".join([
            str(edu.get('degree', '')) + " " + str(edu.get('institution', ''))
            for edu in resume_data.get('education', [])
        ]).lower()
        
        # Combine all text with weights (skills weighted highest)
        combined_text = f"{resume_text} {skills_text} {skills_text} {exp_text} {edu_text}"
        
        # Normalize job keywords
        job_keywords_lower = [k.lower().strip() for k in job_keywords if k.strip()]
        if not job_keywords_lower:
            return 0.0
        
        job_text = " ".join(job_keywords_lower)
        
        # Method 1: Direct keyword matching with weights
        matches = 0
        skill_matches = 0
        total_keywords = len(job_keywords_lower)
        
        for keyword in job_keywords_lower:
            keyword_clean = keyword.strip()
            if not keyword_clean:
                continue
                
            # Use word boundaries for exact matches
            pattern = r'\b' + re.escape(keyword_clean) + r'\b'
            
            # Check in skills (higher weight)
            skill_count = len(re.findall(pattern, skills_text, re.IGNORECASE))
            if skill_count > 0:
                skill_matches += 1
                matches += 2  # Skills match counts double
            
            # Check in full text
            text_count = len(re.findall(pattern, resume_text, re.IGNORECASE))
            if text_count > 0:
                matches += 1
        
        # Calculate base keyword score
        keyword_score = matches / (total_keywords * 3) if total_keywords > 0 else 0
        
        # Method 2: TF-IDF with cosine similarity
        try:
            vectorizer = TfidfVectorizer(max_features=1000, ngram_range=(1, 2), stop_words='english')
            tfidf_matrix = vectorizer.fit_transform([combined_text, job_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        except:
            similarity = 0.0
        
        # Method 3: Skills overlap score (highly important)
        resume_skills_set = set(skills_list)
        job_skills_in_resume = [kw for kw in job_keywords_lower if kw in resume_skills_set or any(kw in skill for skill in skills_list)]
        skills_overlap = len(job_skills_in_resume) / total_keywords if total_keywords > 0 else 0
        
        # Combine scores with weights:
        # - 40% keyword matching (direct matches)
        # - 30% TF-IDF similarity (semantic similarity)
        # - 30% skills overlap (how many required skills are present)
        final_score = (keyword_score * 0.4) + (similarity * 0.3) + (skills_overlap * 0.3)
        
        # Normalize and ensure reasonable range (0-1)
        final_score = min(1.0, max(0.0, final_score))
        
        # Scale up if there are good matches (makes scores more visible)
        if final_score > 0.1:
            final_score = min(1.0, final_score * 1.2)  # Boost scores slightly
        
        return final_score
    
    def extract_keywords_from_job_description(self, job_description: str) -> List[str]:
        """Extract relevant keywords from job description - works with any JD format"""
        keywords = []
        job_lower = job_description.lower()
        
        # Check for common skill keywords in job description (use word boundaries)
        for skill in self.skill_keywords:
            skill_lower = skill.lower()
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, job_lower, re.IGNORECASE):
                if skill not in keywords:
                    keywords.append(skill)
        
        # Extract from Requirements/Qualifications section specifically (most important)
        requirements_section = ""
        lines = job_description.split('\n')
        in_requirements = False
        
        for line in lines:
            line_lower = line.lower().strip()
            # Look for requirements section headers
            if any(phrase in line_lower for phrase in ['requirement', 'qualification', 'must have', 
                                                        'required', 'skills required', 'technical skills',
                                                        'preferred', 'nice to have', 'desired']):
                in_requirements = True
                continue
            if in_requirements:
                if line.strip():
                    requirements_section += line + " "
                else:
                    # Empty line might end requirements, but continue a bit more
                    if requirements_section and len(requirements_section) > 100:
                        break
        
        # Check requirements section for additional keywords (weighted higher)
        if requirements_section:
            req_lower = requirements_section.lower()
            for skill in self.skill_keywords:
                skill_lower = skill.lower()
                pattern = r'\b' + re.escape(skill_lower) + r'\b'
                if re.search(pattern, req_lower, re.IGNORECASE) and skill not in keywords:
                    keywords.append(skill)
        
        # Extract from Responsibilities section too
        responsibilities_section = ""
        in_responsibilities = False
        for line in lines:
            line_lower = line.lower().strip()
            if 'responsibilit' in line_lower or 'duties' in line_lower:
                in_responsibilities = True
                continue
            if in_responsibilities:
                if line.strip():
                    responsibilities_section += line + " "
                else:
                    if responsibilities_section and len(responsibilities_section) > 100:
                        break
        
        if responsibilities_section:
            resp_lower = responsibilities_section.lower()
            for skill in self.skill_keywords:
                skill_lower = skill.lower()
                pattern = r'\b' + re.escape(skill_lower) + r'\b'
                if re.search(pattern, resp_lower, re.IGNORECASE) and skill not in keywords:
                    keywords.append(skill)
        
        # Extract technical terms using NLP (more selective)
        if self.nlp:
            # Process full JD but focus on requirements/responsibilities
            text_to_process = requirements_section if requirements_section else job_description
            doc = self.nlp(text_to_process)
            
            for token in doc:
                token_lower = token.text.lower().strip()
                token_text = token.text.strip()
                
                # Skip if already found, too short, or in exclude list
                if (token_lower in [k.lower() for k in keywords] or 
                    len(token_text) < 2 or 
                    token_lower in self.exclude_words or
                    token.is_stop or
                    token.is_punct or
                    token.is_digit or
                    token.is_space):
                    continue
                
                # Look for technical terms
                if token.pos_ in ['NOUN', 'PROPN']:
                    # Check if it looks like a technology
                    if (token_text[0].isupper() and len(token_text) > 2) or \
                       token_lower in ['api', 'rest', 'graphql', 'json', 'xml', 'html5', 'css3', 'mern', 
                                      'aws', 'azure', 'gcp', 'docker', 'kubernetes']:
                        if token_text not in keywords:
                            keywords.append(token_text)
        
        # Extract common phrases (multi-word skills)
        common_phrases = [
            'rest api', 'restful api', 'microservices', 'ci/cd', 'continuous integration',
            'agile methodology', 'scrum master', 'project management', 'team lead',
            'full stack', 'frontend', 'backend', 'devops', 'cloud computing',
            'machine learning', 'deep learning', 'natural language processing', 'computer vision',
            'neural networks', 'data science', 'data analysis', 'software development',
            'web development', 'mobile development', 'database design', 'system design'
        ]
        
        for phrase in common_phrases:
            if phrase in job_lower and phrase not in [k.lower() for k in keywords]:
                keywords.append(phrase)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_keywords = []
        for kw in keywords:
            kw_lower = kw.lower()
            if kw_lower not in seen:
                seen.add(kw_lower)
                unique_keywords.append(kw)
        
        return unique_keywords
    
    def rank_resumes(self, resume_files: List[str], job_keywords: List[str]) -> List[Tuple[Dict, float]]:
        """Parse multiple resumes and rank them by relevance"""
        parsed_resumes = []
        
        for file_path in resume_files:
            resume_data = self.parse_resume(file_path)
            if 'error' not in resume_data:
                score = self.calculate_relevance_score(resume_data, job_keywords)
                parsed_resumes.append((resume_data, score))
        
        # Sort by relevance score (descending)
        parsed_resumes.sort(key=lambda x: x[1], reverse=True)
        
        return parsed_resumes


def main():
    """Example usage of the Resume Parser"""
    parser = ResumeParser()
    
    # Example: Parse a single resume
    print("=" * 50)
    print("Resume Parser - AI-based Resume Analysis")
    print("=" * 50)
    
    # Example job keywords for a Python Developer position
    job_keywords = [
        'python', 'django', 'flask', 'sql', 'rest api',
        'machine learning', 'git', 'agile', 'docker'
    ]
    
    print(f"\nJob Keywords: {', '.join(job_keywords)}")
    print("\nTo use this parser:")
    print("1. Place resume files (PDF, DOCX, or images) in the 'resumes' folder")
    print("2. Update the file paths in the code")
    print("3. Run the parser to extract information and rank resumes")
    
    # Example usage (uncomment when you have resume files):
    """
    resume_files = [
        'resumes/resume1.pdf',
        'resumes/resume2.docx',
    ]
    
    ranked_resumes = parser.rank_resumes(resume_files, job_keywords)
    
    print("\n" + "=" * 50)
    print("Ranked Resumes:")
    print("=" * 50)
    
    for i, (resume_data, score) in enumerate(ranked_resumes, 1):
        print(f"\nRank {i} (Relevance Score: {score:.2%})")
        print(f"Name: {resume_data.get('name', 'N/A')}")
        print(f"Email: {resume_data.get('email', 'N/A')}")
        print(f"Phone: {resume_data.get('phone', 'N/A')}")
        print(f"Skills: {', '.join(resume_data.get('skills', [])[:10])}")
        print("-" * 50)
    """


if __name__ == "__main__":
    main()

