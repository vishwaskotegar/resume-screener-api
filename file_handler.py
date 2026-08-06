import pdfplumber
from typing import Optional
import re


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes"""
    try:
        import io
        pdf_file = io.BytesIO(file_bytes)
        text = ""
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract PDF: {str(e)}")


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from plain text file"""
    try:
        return file_bytes.decode("utf-8").strip()
    except Exception as e:
        raise ValueError(f"Failed to decode text file: {str(e)}")


def validate_resume_content(content: str) -> bool:
    """Basic validation that resume has actual content"""
    return len(content.strip()) > 100


def extract_contact_info(content: str) -> dict:
    """Extract email and phone from resume text (optional enhancement)"""
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    phone_pattern = r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
    
    emails = re.findall(email_pattern, content)
    phones = re.findall(phone_pattern, content)
    
    return {
        "emails": emails[:1],  # First email
        "phones": phones[:1]   # First phone
    }