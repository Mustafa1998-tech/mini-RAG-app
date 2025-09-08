import requests
import json

# Test the ingest endpoint
ingest_data = {
    "documents": [
        {
            "text": "This is a sample document about the Mini RAG application. It is a local AI system that allows you to ask questions about your documents using natural language.",
            "metadata": {"source": "sample.txt"}
        }
    ]
}

try:
    response = requests.post(
        "http://127.0.0.1:8000/ingest",
        json=ingest_data
    )
    print("Ingest response:", response.json())
except Exception as e:
    print("Error ingesting document:", e)

# Test the query endpoint
query_data = {
    "question": "What is the Mini RAG application?",
    "k": 3
}

try:
    response = requests.post(
        "http://127.0.0.1:8000/query",
        json=query_data
    )
    print("Query response:", response.json())
except Exception as e:
    print("Error querying:", e)

# Test the health endpoint
try:
    response = requests.get("http://127.0.0.1:8000/health")
    print("Health response:", response.json())
except Exception as e:
    print("Error checking health:", e)