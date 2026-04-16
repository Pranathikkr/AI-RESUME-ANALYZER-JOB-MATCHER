"""
backend.py — Core logic for AI Resume Analyzer V2 (Semantic Upgrade)
Handles PyPDF2 extraction, ATS checking, and Gemini API LLM integration.
"""

import json
import PyPDF2
import google.generativeai as genai
from google.generativeai.types import generation_types

# ─── PDF EXTRACTION & ATS CHECKER ────────────────────────────────────────────────

def extract_text(file) -> str:
    """
    Extract text from a PDF file.
    Raises an error if the PDF is password protected or corrupted.
    Returns: The extracted text as a string.
    """
    try:
        reader = PyPDF2.PdfReader(file)
    except PyPDF2.errors.FileNotDecryptedError:
        raise ValueError("This PDF is password-protected. Please upload an unprotected file.")
    except Exception:
        raise ValueError("Could not read this PDF. The file may be corrupted.")

    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text

    if not text.strip():
        raise ValueError("No text could be extracted. This may be a scanned/image-based PDF.")

    return text


def check_ats_compatibility(file) -> list[str]:
    """
    Check the structural physics of the PDF to ensure ATS systems can read it.
    Returns: A list of ATS warnings. Empty list means the file is structurally sound.
    """
    warnings = []
    
    # Needs to be reset to start since extract_text moved the file pointer
    file.seek(0)
    try:
        reader = PyPDF2.PdfReader(file)
        
        # Check 1: Length
        if len(reader.pages) > 3:
            warnings.append("⚠️ Your resume is over 3 pages. Many ATS systems penalize extremely long resumes.")
            
        # Check 2: Try to extract a specific page. If text differs wildly in length from bytes, it might be heavily formatted.
        text_length = 0
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_length += len(text)
                
        if text_length < 200:
            warnings.append("⚠️ We detected very little text in your PDF. If your resume uses heavy graphics, columns, or Canva templates, an ATS will fail to parse it.")
            
    except Exception:
        warnings.append("⚠️ Structural error detecting ATS compatibility.")
        
    return warnings


# ─── GEMINI AI INTEGRATION ───────────────────────────────────────────────────────

def get_gemini_prompt(resume_text: str, job_desc: str) -> str:
    """
    Returns the highly-engineered system prompt for Gemini.
    Forces JSON output.
    """
    return f"""
You are an Expert Technical Recruiter and Career Coach. 
Your task is to analyze the following Applicant Resume against the target Job Description.

You must respond ONLY with a valid, parsable JSON object. Do not include markdown codeblocks (```json ...) around the output. Just raw JSON.

Understand semantic meaning. If the resume says "Architected a CNN", that counts as "Deep Learning".

Output JSON exactly in this structure:
{{
  "match_score": 85, 
  "summary": "1-2 sentences summarizing the overall fit.",
  "matched_hard_skills": ["python", "machine learning", "aws"],
  "missing_hard_skills": ["kubernetes", "ci/cd"],
  "matched_soft_skills": ["leadership", "agile"],
  "missing_soft_skills": ["client communication"],
  "bullet_improvements": [
    {{
      "original": "Did database management",
      "rewritten": "Architected and optimized SQL databases, reducing query retrieval times by 15%.",
      "reasoning": "Added metrics and specific technical implementation details."
    }}
  ],
  "learning_roadmap": [
    "Week 1: Focus on mastering CI/CD pipelines since it's the biggest missing hard skill.",
    "Week 2: Build a microservices-based API to demonstrate cloud native architecture."
  ],
  "competitor_analysis": "To stand out against other applicants, you need to highlight your cloud infrastructure experience more natively."
}}

Here is the data:
--- APPLICANT RESUME ---
{resume_text}

--- TARGET JOB DESCRIPTION ---
{job_desc}
"""

def analyze_with_gemini(resume_text: str, job_desc: str, api_key: str) -> dict:
    """
    Calls the Google Gemini API to analyze the resume via LLM.
    Returns a parsed JSON dictionary.
    """
    if not api_key:
        raise ValueError("Google Gemini API Key is missing.")

    # Configure the API key securely
    genai.configure(api_key=api_key)
    
    # We use Gemini 2.5 Flash as it is extremely fast and very smart for JSON generation
    model = genai.GenerativeModel(
        'gemini-2.5-flash',
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            temperature=0.2 # low temp for deterministic JSON
        )
    )

    prompt = get_gemini_prompt(resume_text, job_desc)
    
    try:
        response = model.generate_content(prompt)
        
        # Clean the response text (LLMs often wrap JSON in markdown block ticks despite prompts)
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        # Parse the JSON returned by Gemini
        parsed_json = json.loads(raw_text.strip())
        return parsed_json
    except Exception as e:
        raise Exception(f"Gemini API Error: Failed to generate or parse AI analysis. Details: {str(e)}")
