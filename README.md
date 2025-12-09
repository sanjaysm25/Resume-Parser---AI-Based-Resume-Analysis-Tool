# Resume Parser - AI-Based Resume Analysis Tool

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An intelligent resume parser that extracts structured information from resumes using Machine Learning and Natural Language Processing. This tool helps companies quickly identify potential job applicants and prioritize their applications based on job relevance.

**Features:**
- 🎯 **Smart Parsing**: Extracts name, email, phone, skills, experience, and education
- 📊 **AI-Powered Ranking**: Ranks resumes based on job description relevance
- 🖥️ **Easy-to-Use GUI**: Tkinter-based graphical interface
- 📄 **Multi-Format Support**: Works with PDF, DOCX, and image files
- 🔍 **Keyword Extraction**: Automatically extracts keywords from job descriptions

## Features

- **Multi-format Support**: Parse resumes from PDF, DOCX, and image files (PNG, JPG, etc.)
- **Information Extraction**: Automatically extracts:
  - Name, Email, Phone Number
  - Skills and Technical Expertise
  - Work Experience
  - Education Details
- **AI-Powered Ranking**: Ranks resumes based on relevance to job keywords using TF-IDF and cosine similarity
- **Keyword Matching**: Scans resumes for job-specific keywords and calculates relevance scores
- **Structured Output**: Returns parsed data in JSON format for easy integration

## Technologies Used

- **Python**: Core programming language
- **Natural Language Processing (NLP)**: spaCy for text analysis and entity recognition
- **Machine Learning**: scikit-learn for TF-IDF vectorization and similarity calculation
- **Image Recognition**: Tesseract OCR for extracting text from image-based resumes
- **Text Processing**: pdfplumber, python-docx for document parsing

## Installation

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for image processing)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Install spaCy Language Model

```bash
python -m spacy download en_core_web_sm
```

### Step 3: Install Tesseract OCR

**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install and add to PATH

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## Usage

### GUI Application (Recommended)

The easiest way to use the Resume Parser is through the Tkinter GUI:

```bash
python resume_parser_gui.py
```

**Features:**
- Upload or paste job description
- Upload multiple resume files (PDF, DOCX, images)
- Automatic keyword extraction from job description
- Parse and rank resumes based on job relevance
- View detailed results in the interface

**Steps:**
1. Launch the GUI: `python resume_parser_gui.py`
2. Enter or upload job description in the left panel
3. Click "Extract Keywords" to see extracted keywords
4. Upload resume files using "Upload Resume(s)" button
5. Click "Parse & Rank Resumes" to analyze
6. View ranked results in the results panel

### Basic Usage: Parse a Single Resume

```python
from resume_parser import ResumeParser

parser = ResumeParser()
parsed_data = parser.parse_resume("resumes/sample_resume.pdf")

print(parsed_data)
```

### Advanced Usage: Rank Multiple Resumes

```python
from resume_parser import ResumeParser

parser = ResumeParser()

# Define job keywords
job_keywords = [
    'python', 'django', 'flask', 'sql',
    'machine learning', 'docker', 'aws'
]

# List of resume files
resume_files = [
    "resumes/resume1.pdf",
    "resumes/resume2.docx",
    "resumes/resume3.pdf"
]

# Rank resumes by relevance
ranked_resumes = parser.rank_resumes(resume_files, job_keywords)

# Display results
for rank, (resume_data, score) in enumerate(ranked_resumes, 1):
    print(f"Rank {rank}: {resume_data.get('name')} - Score: {score:.2%}")
```

### Run Example Scripts

```bash
# Run main parser
python resume_parser.py

# Run example usage
python example_usage.py
```

## Project Structure

```
resume-parser/
│
├── resume_parser.py      # Main parser class
├── example_usage.py      # Example usage scripts
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── resumes/             # Folder for resume files (create this)
    ├── resume1.pdf
    ├── resume2.docx
    └── ...
```

## How It Works

1. **Text Extraction**: 
   - PDFs: Uses pdfplumber to extract text
   - DOCX: Uses python-docx to extract text
   - Images: Uses Tesseract OCR to extract text

2. **Information Extraction**:
   - Uses regex patterns for email and phone extraction
   - Uses spaCy NLP for name, skills, experience, and education extraction
   - Identifies technical skills from predefined keyword lists

3. **Ranking Algorithm**:
   - Converts resume text and job keywords to TF-IDF vectors
   - Calculates cosine similarity between vectors
   - Ranks resumes from highest to lowest relevance

## Example Output

```json
{
  "name": "John Doe",
  "email": "john.doe@email.com",
  "phone": "+1-234-567-8900",
  "skills": ["Python", "Django", "SQL", "Docker", "AWS"],
  "experience": [
    {
      "company": "Tech Corp",
      "position": "Senior Developer",
      "duration": null
    }
  ],
  "education": [
    {
      "degree": "Bachelor of Science",
      "institution": "University Name"
    }
  ]
}
```

## Customization

### Adding Custom Skills

Edit the `skill_keywords` list in `resume_parser.py`:

```python
self.skill_keywords = [
    'python', 'java', 'your-custom-skill',
    # ... add more skills
]
```

### Custom Job Keywords

Define job-specific keywords for different positions:

```python
# Python Developer
python_keywords = ['python', 'django', 'flask', 'sql']

# Data Scientist
data_science_keywords = ['python', 'machine learning', 'tensorflow', 'pandas']

# Use with rank_resumes()
ranked = parser.rank_resumes(resume_files, python_keywords)
```

## Limitations

- OCR accuracy depends on image quality
- Complex resume formats may require manual review
- Name extraction may not always be accurate
- Experience and education extraction works best with structured resumes

## Future Enhancements

- Support for more file formats
- Improved NLP models for better extraction
- Web interface for easy use
- Integration with ATS (Applicant Tracking Systems)
- Resume comparison and duplicate detection
- Export to CSV/Excel format

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Project Structure

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed project organization.

## Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Note**: This tool is designed to assist in resume screening but should be used as a supplement to, not a replacement for, human review of applications.

