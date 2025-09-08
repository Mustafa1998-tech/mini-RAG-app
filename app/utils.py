aimport os
from pathlib import Path
from typing import List, Dict, Any, Optional
from tqdm import tqdm
import json

def load_documents_from_directory(directory: str) -> List[Dict[str, Any]]:
    """
    Load all text and markdown files from a directory recursively.
    
    Args:
        directory: Path to the directory containing documents
        
    Returns:
        List of dictionaries containing 'text' and 'metadata' for each document
    """
    directory = Path(directory)
    if not directory.exists() or not directory.is_dir():
        raise ValueError(f"Directory not found: {directory}")
    
    documents = []
    
    # Supported file extensions
    extensions = {'.txt', '.md', '.markdown'}
    
    # Walk through the directory
    for ext in extensions:
        for file_path in tqdm(
            directory.rglob(f"*{ext}"), 
            desc=f"Loading {ext} files",
            unit=" files"
        ):
            try:
                # Read file content
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read().strip()
                
                if content:  # Only add non-empty files
                    documents.append({
                        'text': content,
                        'metadata': {
                            'source': str(file_path.relative_to(directory)),
                            'file_name': file_path.name,
                            'file_type': ext[1:],
                            'file_size': os.path.getsize(file_path)
                        }
                    })
            except Exception as e:
                print(f"Error loading {file_path}: {str(e)}")
    
    return documents

def chunk_documents(
    documents: List[Dict[str, Any]], 
    chunk_size: int = 1000, 
    chunk_overlap: int = 200
) -> List[Dict[str, Any]]:
    """
    Split documents into overlapping chunks.
    
    Args:
        documents: List of documents with 'text' and 'metadata' keys
        chunk_size: Maximum size of each chunk in characters
        chunk_overlap: Number of characters to overlap between chunks
        
    Returns:
        List of chunked documents
    """
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap should be smaller than chunk_size")
    
    chunked_docs = []
    
    for doc in tqdm(documents, desc="Chunking documents"):
        text = doc['text']
        metadata = doc.get('metadata', {})
        
        # Skip empty documents
        if not text.strip():
            continue
        
        # Split text into chunks
        start = 0
        text_length = len(text)
        
        while start < text_length:
            # Calculate end position
            end = min(start + chunk_size, text_length)
            
            # Try to split at a sentence boundary
            if end < text_length:
                # Look for the nearest sentence end within 20% of chunk size
                lookahead = min(int(chunk_size * 0.2), 100)
                for i in range(end, max(start, end - lookahead), -1):
                    if i < len(text) and text[i] in ('.', '!', '?', '\n'):
                        end = i + 1
                        break
            
            # Extract chunk
            chunk = text[start:end].strip()
            
            if chunk:  # Only add non-empty chunks
                # Create chunk metadata
                chunk_meta = metadata.copy()
                chunk_meta.update({
                    'chunk_start': start,
                    'chunk_end': end,
                    'chunk_size': end - start
                })
                
                chunked_docs.append({
                    'text': chunk,
                    'metadata': chunk_meta
                })
            
            # Move start position, accounting for overlap
            start = end - min(chunk_overlap, end - start)
    
    return chunked_docs

def save_documents_to_json(documents: List[Dict[str, Any]], file_path: str):
    """Save documents to a JSON file."""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)

def load_documents_from_json(file_path: str) -> List[Dict[str, Any]]:
    """Load documents from a JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)
