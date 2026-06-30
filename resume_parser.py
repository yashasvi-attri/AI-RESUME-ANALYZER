"""
resume_parser.py
----------------
Functions to extract plain text from uploaded resume files (PDF and DOCX).
"""

import os

from docx import Document
from PyPDF2 import PdfReader


def extract_text_from_pdf(filepath):
    """
    Read a PDF file and return all text content as a single string.

    Args:
        filepath (str): Path to the PDF file on disk.

    Returns:
        str: Extracted text from every page, joined with spaces.
    """
    text_parts = []

    with open(filepath, "rb") as pdf_file:
        reader = PdfReader(pdf_file)

        # Loop through each page and collect its text
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return " ".join(text_parts)


def extract_text_from_docx(filepath):
    """
    Read a DOCX (Word) file and return all paragraph text.

    Args:
        filepath (str): Path to the DOCX file on disk.

    Returns:
        str: Extracted text from all paragraphs, joined with spaces.
    """
    document = Document(filepath)
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    return " ".join(paragraphs)


def extract_text(filepath):
    """
    Detect file type by extension and call the correct extractor.

    Args:
        filepath (str): Path to the resume file.

    Returns:
        str: Extracted resume text.

    Raises:
        ValueError: If the file format is not supported.
    """
    _, extension = os.path.splitext(filepath)
    extension = extension.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(filepath)
    if extension == ".docx":
        return extract_text_from_docx(filepath)

    raise ValueError(f"Unsupported file format: {extension}. Use PDF or DOCX.")
