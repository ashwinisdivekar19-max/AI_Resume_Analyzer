# resume_parser.py
import PyPDF2
import re
import spacy

nlp = spacy.load("en_core_web_sm")

SKILL_KEYWORDS = [
    "python", "java", "c", "c++", "sql", "html", "css", "javascript",
    "machine learning", "deep learning", "nlp", "ai", "data analysis",
    "excel", "power bi", "tensorflow", "pytorch", "react", "django", "node", "aws"
]

def extract_text_from_pdf(pdf_file):
    # pdf_file is a file-like object from streamlit uploader
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_email(text):
    email = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return email[0] if email else None

def extract_phone(text):
    # common international / local phone patterns
    phone = re.findall(r"\+?\d[\d\s\-()]{7,}\d", text)
    if phone:
        clean = re.sub(r"[^\d+]", "", phone[0])
        return clean
    return None

def extract_name(text):
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    # fallback: first non-empty line
    for line in text.splitlines():
        if line.strip():
            tokens = line.strip().split()
            if 1 < len(tokens) <= 4:
                return line.strip()
            break
    return None

def extract_skills(text):
    found = set()
    lower = text.lower()
    for kw in SKILL_KEYWORDS:
        if kw in lower:
            found.add(kw)
    return sorted(found)

def extract_info(pdf_file):
    text = extract_text_from_pdf(pdf_file)
    return {
        "name": extract_name(text) or "Not found",
        "email": extract_email(text) or "Not found",
        "phone": extract_phone(text) or "Not found",
        "skills": extract_skills(text),
        "raw_text": text
    }
