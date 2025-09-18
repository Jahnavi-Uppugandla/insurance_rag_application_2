import os
from werkzeug.utils import secure_filename
from app import db
from app.models.document import Document, DocumentChunk
from app.utils.document_processor import DocumentProcessor
from app.services.embedding_service import get_embedding_service
import logging
import numpy as np
from sqlalchemy import text

class DocumentService:
    def __init__(self):
        self.processor = DocumentProcessor()
        self.embedding_service = get_embedding_service()  # Use singleton
        self.upload_folder = '/app/documents'
        self.allowed_extensions = {'pdf', 'docx'}
    
    def allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def save_uploaded_file(self, file, filename: str) -> str:
        """Save uploaded file to disk"""
        if not os.path.exists(self.upload_folder):
            os.makedirs(self.upload_folder)
        
        filename = secure_filename(filename)
        file_path = os.path.join(self.upload_folder, filename)
        file.save(file_path)
        return file_path
    
    def ingest_document(self, file, filename: str) -> Document:
        """Process and store document with embeddings"""
        try:
            # Save file
            file_path = self.save_uploaded_file(file, filename)
            file_size = os.path.getsize(file_path)
            file_ext = filename.rsplit('.', 1)[1].lower()
            
            # Create document record
            document = Document(
                filename=filename,
                file_path=file_path,
                file_type=file_ext,
                file_size=file_size
            )
            db.session.add(document)
            db.session.flush()  # Get document ID
            
            # Process document
            full_text, chunks = self.processor.process_document(file_path)
            logging.info(f"Processing {len(chunks)} chunks for document: {filename}")
            
            # Generate embeddings in batch (more efficient)
            embeddings = self.embedding_service.encode_batch(chunks)
            
            # Store chunks with embeddings in batch
            chunk_objects = []
            for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_text=chunk_text,
                    chunk_index=i,
                    embedding=embedding.tolist()  # Convert numpy array to list
                )                  
                chunk_objects.append(chunk) 
            
            db.session.add_all(chunk_objects)
            db.session.commit()
            logging.info(f"Successfully ingested document: {filename} with {len(chunks)} chunks")
            return document
            
        except Exception as e:
            db.session.rollback()
            logging.error(f"Failed to ingest document {filename}: {str(e)}")
            raise
    
    def search_documents_fallback(self, query: str, top_k: int = 3) -> list:
        """Optimized fallback search method"""
        try:
            query_embedding = self.embedding_service.encode_text(query)
            
            # Get chunks with their documents in one query
            chunks = db.session.query(DocumentChunk, Document).join(Document).limit(100).all()
            
            if not chunks:
                return []
            
            similarities = []
            for chunk_obj, doc_obj in chunks:
                chunk_embedding = chunk_obj.embedding
                if isinstance(chunk_embedding, str):
                    chunk_embedding = eval(chunk_embedding)
                
                similarity = np.dot(query_embedding, chunk_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding)
                )
                similarities.append((similarity, chunk_obj, doc_obj))
            
            # Sort by similarity and return top_k
            similarities.sort(reverse=True, key=lambda x: x[0])
            
            results = []
            for score, chunk, doc in similarities[:top_k]:
                results.append({
                    'chunk_id': chunk.id,
                    'chunk_text': chunk.chunk_text,
                    'chunk_index': chunk.chunk_index,
                    'filename': doc.filename,
                    'document_id': doc.id,
                    'similarity_score': float(score)
                })
            
            return results
            
        except Exception as e:
            logging.error(f"Search failed: {str(e)}")
            return []

    # Keep the optimized method as alias for now
    def search_documents_optimized(self, query: str, top_k: int = 3) -> list:
        return self.search_documents_fallback(query, top_k)
