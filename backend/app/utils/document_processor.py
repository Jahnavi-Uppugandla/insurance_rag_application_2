import PyPDF2
from docx import Document
import os
import re
from typing import List, Tuple

class DocumentProcessor:
    def __init__(self, max_chunk_size: int = 500, chunk_overlap: int = 50):
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
        return text
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
        return text
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:]', '', text)
        return text.strip()
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.max_chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.max_chunk_size]
            chunk = ' '.join(chunk_words)
            chunks.append(chunk)
            
            # Break if this is the last chunk
            if i + self.max_chunk_size >= len(words):
                break
        
        return chunks
    
    def process_document(self, file_path: str) -> Tuple[str, List[str]]:
        """Process document and return full text and chunks"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            raw_text = self.extract_text_from_pdf(file_path)
        elif file_ext == '.docx':
            raw_text = self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        clean_text = self.clean_text(raw_text)
        chunks = self.chunk_text(clean_text)
        
        return clean_text, chunks
