import os
from typing import List, Dict, Any, Optional
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from pathlib import Path
import json

class LocalRetriever:
    def __init__(self, persist_dir: str = "./vector_store"):
        """Initialize the retriever with local models."""
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize the sentence transformer model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.documents = []
        
        # Try to load existing index if available
        self._load_index()
    
    def _load_index(self):
        """Load existing index and documents if available."""
        index_path = self.persist_dir / "index.faiss"
        docs_path = self.persist_dir / "documents.json"
        
        if index_path.exists() and docs_path.exists():
            self.index = faiss.read_index(str(index_path))
            with open(docs_path, 'r', encoding='utf-8') as f:
                self.documents = json.load(f)
            print(f"Loaded {len(self.documents)} documents from existing index.")
    
    def _save_index(self):
        """Save the current index and documents to disk."""
        if self.index is not None:
            faiss.write_index(self.index, str(self.persist_dir / "index.faiss"))
            with open(self.persist_dir / "documents.json", 'w', encoding='utf-8') as f:
                json.dump(self.documents, f, ensure_ascii=False, indent=2)
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to the vector store."""
        if not documents:
            return
            
        # Extract texts and metadata
        texts = [doc['text'] for doc in documents]
        metadatas = [doc.get('metadata', {}) for doc in documents]
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
        
        # Create or update FAISS index
        if self.index is None:
            # Create new index
            dim = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dim)
            self.index.add(embeddings)
            # Store documents
            self.documents = [
                {"text": text, "metadata": meta}
                for text, meta in zip(texts, metadatas)
            ]
        else:
            # Update existing index
            self.index.add(embeddings)
            self.documents.extend([
                {"text": text, "metadata": meta}
                for text, meta in zip(texts, metadatas)
            ])
        
        # Save the updated index and documents
        self._save_index()
    
    def search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """Search for similar documents to the query."""
        if self.index is None or not self.documents:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding, k)
        
        # Get the top k documents
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['score'] = float(dist)
                results.append(doc)
        
        return results

# Singleton instance
retriever = LocalRetriever()
