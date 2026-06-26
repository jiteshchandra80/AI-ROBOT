import os
import logging
import pdfplumber
import docx

logger = logging.getLogger(__name__)

def parse_document(file_path):
    """
    Detects file extension and extracts text from resume documents.
    Supports PDF and DOCX files.
    """
    if not os.path.exists(file_path):
        logger.error(f"File not found at path: {file_path}")
        return ""
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        return _extract_pdf_text(file_path)
    elif ext == '.docx':
        return _extract_docx_text(file_path)
    else:
        logger.error(f"Unsupported file format: {ext}")
        return ""

def _extract_pdf_text(file_path):
    """Extracts raw text from PDF files using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_index, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error parsing PDF file {file_path}: {e}")
        return ""

def _extract_docx_text(file_path):
    """Extracts raw text from DOCX files using python-docx."""
    try:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            if para.text:
                full_text.append(para.text)
        # Check tables in document for data
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        full_text.append(cell.text)
        return "\n".join(full_text).strip()
    except Exception as e:
        logger.error(f"Error parsing DOCX file {file_path}: {e}")
        return ""
