import os
import tempfile
import pytest
from pathlib import Path
from app.simple_retriever import SimpleRetriever

@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)

@pytest.fixture
def sample_documents():
    """Sample documents for testing."""
    return [
        {"text": "The quick brown fox jumps over the lazy dog.", "source": "test"},
        {"text": "Python is a popular programming language.", "source": "test"},
        {"text": "Machine learning is a subset of artificial intelligence.", "source": "test"}
    ]

def test_initialization(temp_dir):
    """Test that the retriever initializes correctly."""
    retriever = SimpleRetriever(persist_dir=temp_dir)
    assert len(retriever.documents) == 0
    assert retriever.persist_dir == temp_dir

def test_add_documents(temp_dir, sample_documents):
    """Test adding documents to the retriever."""
    retriever = SimpleRetriever(persist_dir=temp_dir)
    retriever.add_documents(sample_documents)
    
    assert len(retriever.documents) == 3
    assert retriever.documents[0]["text"] == sample_documents[0]["text"]
    
    # Test persistence
    new_retriever = SimpleRetriever(persist_dir=temp_dir)
    assert len(new_retriever.documents) == 3

def test_search(temp_dir, sample_documents):
    """Test the search functionality."""
    retriever = SimpleRetriever(persist_dir=temp_dir)
    retriever.add_documents(sample_documents)
    
    # Test exact match
    results = retriever.search("Python programming")
    assert len(results) > 0
    assert "Python" in results[0]["text"]
    
    # Test partial match
    results = retriever.search("artificial")
    assert len(results) > 0
    assert "artificial intelligence" in results[0]["text"].lower()
    
    # Test no match
    results = retriever.search("nonexistent term")
    assert len(results) == 0

def test_tokenization(temp_dir):
    """Test the tokenization function."""
    retriever = SimpleRetriever(persist_dir=temp_dir)
    tokens = retriever._simple_tokenize("Hello, world! This is a test.")
    assert tokens == ["hello", "world", "this", "is", "a", "test"]

def test_similarity_calculation(temp_dir):
    """Test the similarity calculation."""
    retriever = SimpleRetriever(persist_dir=temp_dir)
    query = ["hello", "world"]
    doc1 = ["hello", "world", "test"]
    doc2 = ["goodbye", "world"]
    doc3 = ["no", "match"]
    
    # Test exact match - Jaccard similarity for query and doc1
    # Intersection: {'hello', 'world'} (2 items)
    # Union: {'hello', 'world', 'test'} (3 items)
    # Jaccard similarity = 2/3
    sim1 = retriever._calculate_similarity(query, doc1)
    assert abs(sim1 - 0.6666) < 0.0001  # 2/3 similarity
        
    # Test partial match - Jaccard similarity for query and doc2
    # Intersection: {'world'} (1 item)
    # Union: {'hello', 'world', 'goodbye'} (3 items)
    # Jaccard similarity = 1/3
    sim2 = retriever._calculate_similarity(query, doc2)
    assert abs(sim2 - 0.3333) < 0.0001  # 1/3 similarity
    
    # Test no match
    sim3 = retriever._calculate_similarity(query, doc3)
    assert sim3 == 0.0
