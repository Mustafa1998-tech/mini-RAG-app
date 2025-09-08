import os
import json
import re
from pathlib import Path
from collections import Counter
from typing import List, Dict, Any

class SimpleRetriever:
    def __init__(self, persist_dir: str = "./vector_store"):
        """Initialize the simple retriever."""
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.documents = []
        self._load_index()
    
    def _load_index(self):
        """Load existing documents if available."""
        docs_path = self.persist_dir / "documents.json"
        if docs_path.exists():
            with open(docs_path, 'r', encoding='utf-8') as f:
                self.documents = json.load(f)
            print(f"Loaded {len(self.documents)} documents from existing index.")
    
    def _save_index(self):
        """Save the current documents to disk."""
        with open(self.persist_dir / "documents.json", 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)
    
    def _simple_tokenize(self, text: str) -> List[str]:
        """Simple tokenization function."""
        # Convert to lowercase and split on whitespace and punctuation
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens
    
    def _calculate_similarity(self, query_tokens: List[str], doc_tokens: List[str]) -> float:
        """Calculate simple similarity based on token overlap."""
        query_set = set(query_tokens)
        doc_set = set(doc_tokens)
        
        if not query_set or not doc_set:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(query_set.intersection(doc_set))
        union = len(query_set.union(doc_set))
        
        return intersection / union if union > 0 else 0.0
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to the simple retriever."""
        if not documents:
            return
            
        # Add documents
        self.documents.extend(documents)
        
        # Save the updated documents
        self._save_index()
        print(f"Added {len(documents)} documents. Total: {len(self.documents)}")
    
    def search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """Search for similar documents to the query."""
        if not self.documents:
            return []
        
        # Tokenize the query
        query_tokens = self._simple_tokenize(query)
        
        # Calculate similarity scores for all documents
        scores = []
        for i, doc in enumerate(self.documents):
            doc_tokens = self._simple_tokenize(doc['text'])
            similarity = self._calculate_similarity(query_tokens, doc_tokens)
            scores.append((i, similarity))
        
        # Sort by similarity score (descending)
        scores.sort(key=lambda x: x[1], reverse=True)
        
        # Get the top k documents
        results = []
        for i, score in scores[:k]:
            if score > 0:  # Only include documents with some similarity
                doc = self.documents[i].copy()
                doc['score'] = score
                results.append(doc)
        
        return results

# Singleton instance
retriever = SimpleRetriever()