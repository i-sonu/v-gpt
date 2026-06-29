import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Optional
import numpy as np
from config import CHROMA_DIR, CHROMA_COLLECTION_NAME, EMBEDDING_MODEL

class EmbeddingManager:
    """Manages embeddings and vector search with ChromaDB"""
    
    def __init__(self):
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(CHROMA_COLLECTION_NAME)
        except:
            self.collection = self.client.create_collection(
                name=CHROMA_COLLECTION_NAME,
                metadata={"description": "Q&A embeddings for V-GPT"}
            )
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def add_qa_embedding(self, qa_id: int, question: str, department: str = None):
        """Add Q&A embedding to ChromaDB"""
        embedding = self.generate_embedding(question)
        
        metadata = {
            'qa_id': qa_id,
            'department': department or 'general'
        }
        
        self.collection.add(
            embeddings=[embedding],
            documents=[question],
            metadatas=[metadata],
            ids=[f'qa_{qa_id}']
        )
    
    def update_qa_embedding(self, qa_id: int, question: str, department: str = None):
        """Update Q&A embedding in ChromaDB"""
        try:
            # Delete old embedding
            self.collection.delete(ids=[f'qa_{qa_id}'])
        except:
            pass
        
        # Add new embedding
        self.add_qa_embedding(qa_id, question, department)
    
    def delete_qa_embedding(self, qa_id: int):
        """Delete Q&A embedding from ChromaDB"""
        try:
            self.collection.delete(ids=[f'qa_{qa_id}'])
        except:
            pass
    
    def search_similar(self, query: str, department: str = None, 
                      top_k: int = 5) -> List[Tuple[int, float]]:
        """Search for similar questions"""
        query_embedding = self.generate_embedding(query)
        
        # Build where clause for department filter
        where_clause = None
        if department:
            # Include both user's department AND 'ALL' department
            where_clause = {
                "$or": [
                    {"department": department},
                    {"department": "ALL"}
                ]
            }
        
        # Query ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause
        )
        
        # Extract QA IDs and distances (convert distance to similarity)
        matches = []
        if results['ids'] and results['ids'][0]:
            for i, qa_id_str in enumerate(results['ids'][0]):
                qa_id = int(qa_id_str.split('_')[1])
                distance = results['distances'][0][i]
                # Convert L2 distance to cosine similarity (approximate)
                # ChromaDB uses L2 distance by default
                similarity = 1 / (1 + distance)
                matches.append((qa_id, similarity))
        
        return matches
    
    def check_duplicate(self, question: str, threshold: float = 0.90) -> Optional[int]:
        """Check if question is duplicate of existing Q&A"""
        matches = self.search_similar(question, top_k=1)
        
        if matches and matches[0][1] >= threshold:
            return matches[0][0]  # Return QA ID
        
        return None
    
    def get_embedding_count(self) -> int:
        """Get total number of embeddings"""
        return self.collection.count()
    
    def rebuild_embeddings(self, qa_pairs: List[dict]):
        """Rebuild all embeddings from scratch"""
        # Clear existing collection
        try:
            self.client.delete_collection(CHROMA_COLLECTION_NAME)
        except:
            pass
        
        # Create new collection
        self.collection = self.client.create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"description": "Q&A embeddings for V-GPT"}
        )
        
        # Add all embeddings
        for qa in qa_pairs:
            self.add_qa_embedding(qa['id'], qa['question'], qa['department'])

# Singleton instance
embedding_manager = EmbeddingManager()

