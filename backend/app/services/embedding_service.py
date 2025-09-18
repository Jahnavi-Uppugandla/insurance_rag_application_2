from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List
import logging
import os

# Global model instance to persist across requests
_model_instance = None
_model_loaded = False

class EmbeddingService:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """Initialize embedding service with sentence transformer model"""
        self.model_name = model_name
        self.dimension = 384  # Default dimension for all-MiniLM-L6-v2
        
    def load_model(self):
        """Load the sentence transformer model (cached globally)"""
        global _model_instance, _model_loaded
        
        if _model_loaded and _model_instance is not None:
            logging.info("Using cached embedding model")
            return _model_instance
            
        try:
            logging.info(f"Loading embedding model: {self.model_name} (this may take a moment on first load)")
            _model_instance = SentenceTransformer(self.model_name)
            _model_loaded = True
            logging.info(f"Successfully loaded embedding model: {self.model_name}")
            return _model_instance
        except Exception as e:
            logging.error(f"Failed to load embedding model: {str(e)}")
            raise
    
    def encode_text(self, text: str) -> np.ndarray:
        """Encode single text into embedding vector"""
        model = self.load_model()
        
        try:
            embedding = model.encode(text, convert_to_tensor=False)
            return embedding
        except Exception as e:
            logging.error(f"Failed to encode text: {str(e)}")
            raise
    
    def encode_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Encode multiple texts into embedding vectors"""
        model = self.load_model()
        
        try:
            embeddings = model.encode(texts, convert_to_tensor=False, batch_size=32)
            return embeddings
        except Exception as e:
            logging.error(f"Failed to encode batch: {str(e)}")
            raise
    
    def similarity_search(self, query_embedding: np.ndarray, 
                         document_embeddings: List[np.ndarray], 
                         top_k: int = 5) -> List[int]:
        """Find most similar document embeddings to query"""
        similarities = []
        
        for i, doc_embedding in enumerate(document_embeddings):
            # Calculate cosine similarity
            similarity = np.dot(query_embedding, doc_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
            )
            similarities.append((similarity, i))
        
        # Sort by similarity (descending) and return top_k indices
        similarities.sort(reverse=True)
        return [idx for _, idx in similarities[:top_k]]

# Initialize a global instance to be reused
_embedding_service_instance = None

def get_embedding_service():
    """Get a singleton embedding service instance"""
    global _embedding_service_instance
    if _embedding_service_instance is None:
        _embedding_service_instance = EmbeddingService()
    return _embedding_service_instance

