import urllib.request
import urllib.parse
import json

# Test data
ingest_data = {
    "documents": [
        {
            "text": "This is a sample document about the Mini RAG application. It is a local AI system that allows you to ask questions about your documents using natural language.",
            "metadata": {"source": "sample.txt"}
        }
    ]
}

# Convert to JSON
ingest_json = json.dumps(ingest_data).encode('utf-8')

# Create request for ingest
ingest_req = urllib.request.Request(
    'http://127.0.0.1:8000/ingest',
    data=ingest_json,
    headers={'Content-Type': 'application/json'}
)

try:
    # Send ingest request
    with urllib.request.urlopen(ingest_req) as response:
        result = response.read().decode('utf-8')
        print("Ingest response:", result)
except Exception as e:
    print("Error ingesting document:", e)

# Test the query endpoint
query_data = {
    "question": "What is the Mini RAG application?",
    "k": 3
}

query_json = json.dumps(query_data).encode('utf-8')

query_req = urllib.request.Request(
    'http://127.0.0.1:8000/query',
    data=query_json,
    headers={'Content-Type': 'application/json'}
)

try:
    # Send query request
    with urllib.request.urlopen(query_req) as response:
        result = response.read().decode('utf-8')
        print("Query response:", result)
except Exception as e:
    print("Error querying:", e)

# Test the health endpoint
try:
    with urllib.request.urlopen('http://127.0.0.1:8000/health') as response:
        result = response.read().decode('utf-8')
        print("Health response:", result)
except Exception as e:
    print("Error checking health:", e)