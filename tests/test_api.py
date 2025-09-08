import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.simple_retriever import SimpleRetriever
import tempfile
from pathlib import Path

@pytest.fixture
def client(temp_dir):
    """Create a test client with a temporary retriever instance."""
    # Override the retriever with a test instance
    app.state.retriever = SimpleRetriever(persist_dir=temp_dir)
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def sample_documents():
    """Sample documents for testing."""
    return [
        {"text": "The quick brown fox jumps over the lazy dog.", "metadata": {"source": "test"}},
        {"text": "Python is a popular programming language.", "metadata": {"source": "test"}},
        {"text": "Machine learning is a subset of artificial intelligence.", "metadata": {"source": "test"}}
    ]

def test_root_endpoint(client):
    """Test the root endpoint returns HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Mini RAG Application" in response.text

def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"
    assert "document_count" in data
    assert isinstance(data["document_count"], int)

def test_query_endpoint(client, sample_documents):
    """Test the query endpoint."""
    # First, add some test documents
    client.post("/ingest", json={"documents": sample_documents})
    
    # Test a query
    response = client.post("/query", json={"question": "What is Python?"})
    
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert len(data["sources"]) > 0
    assert "Python" in data["answer"]

def test_ingest_endpoint(client):
    """Test the document ingestion endpoint."""
    test_doc = {
        "documents": [
            {
                "text": "This is a test document.",
                "metadata": {"source": "test"}
            }
        ]
    }
    
    response = client.post("/ingest", json=test_doc)
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "success"
    assert "ingested_documents" in data
    assert isinstance(data["ingested_documents"], int)
    assert data["ingested_documents"] > 0

def test_query_with_no_documents(client):
    """Test querying when no documents are in the index."""
    response = client.post("/query", json={"question": "test"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert isinstance(data["sources"], list)

def test_ingest_empty_documents(client):
    """Test ingesting empty documents list."""
    response = client.post("/ingest", json={"documents": []})
    # Expecting 400 Bad Request when no documents are provided
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "No documents provided" in data["detail"]

def test_invalid_query_request(client):
    """Test the query endpoint with invalid input."""
    # Missing required field 'question'
    response = client.post("/query", json={})
    assert response.status_code == 422  # Validation error

def test_invalid_ingest_request(client):
    """Test the ingest endpoint with invalid input."""
    # Missing required field 'documents'
    response = client.post("/ingest", json={})
    assert response.status_code == 422  # Validation error
