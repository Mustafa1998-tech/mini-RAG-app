from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os

# Use our simple retriever instead of the complex one
from .simple_retriever import retriever

app = FastAPI(
    title="Mini RAG API",
    description="A local RAG (Retrieval-Augmented Generation) API using simple text processing",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str
    k: int = 4

class DocumentRequest(BaseModel):
    text: str
    metadata: Optional[dict] = {}

class DocumentListRequest(BaseModel):
    documents: List[DocumentRequest]

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Mini RAG App</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        textarea, input, button {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
        }
        button {
            background-color: #4CAF50;
            color: white;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #45a049;
        }
        .result {
            background-color: #e9f7ef;
            padding: 15px;
            border-radius: 5px;
            margin-top: 20px;
            white-space: pre-wrap;
        }
        .sources {
            background-color: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Mini RAG Application</h1>
        
        <h2>Add Document</h2>
        <textarea id="documentText" placeholder="Enter document text here..." rows="5"></textarea>
        <input type="text" id="documentSource" placeholder="Document source (optional)">
        <button onclick="addDocument()">Add Document</button>
        
        <h2>Ask a Question</h2>
        <input type="text" id="question" placeholder="Enter your question here...">
        <button onclick="askQuestion()">Ask Question</button>
        
        <div id="result"></div>
    </div>

    <script>
        async function addDocument() {
            const text = document.getElementById('documentText').value;
            const source = document.getElementById('documentSource').value;
            
            if (!text.trim()) {
                alert('Please enter document text');
                return;
            }
            
            const response = await fetch('/ingest', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    documents: [{
                        text: text,
                        metadata: { source: source || 'user_input' }
                    }]
                })
            });
            
            const result = await response.json();
            document.getElementById('result').innerHTML = 
                '<div class="result"><strong>Document Added:</strong><br>' + 
                'Total documents: ' + result.total_documents + '</div>';
            
            // Clear input
            document.getElementById('documentText').value = '';
            document.getElementById('documentSource').value = '';
        }
        
        async function askQuestion() {
            const question = document.getElementById('question').value;
            
            if (!question.trim()) {
                alert('Please enter a question');
                return;
            }
            
            const response = await fetch('/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    question: question,
                    k: 3
                })
            });
            
            const result = await response.json();
            
            let sourcesHtml = '';
            if (result.sources && result.sources.length > 0) {
                sourcesHtml = '<div class="sources"><strong>Sources:</strong><ul>';
                result.sources.forEach(source => {
                    sourcesHtml += '<li>' + (source.metadata.source || 'Unknown') + 
                                   ' (Score: ' + source.score.toFixed(4) + ')</li>';
                });
                sourcesHtml += '</ul></div>';
            }
            
            document.getElementById('result').innerHTML = 
                '<div class="result"><strong>Answer:</strong><br>' + 
                result.answer + sourcesHtml + '</div>';
        }
        
        // Allow Enter key to submit question
        document.getElementById('question').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                askQuestion();
            }
        });
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_TEMPLATE

@app.post("/query")
async def query(request: QueryRequest):
    """
    Query the RAG system with a question.
    """
    # Retrieve relevant documents
    results = retriever.search(request.question, k=request.k)
    
    if not results:
        return {
            "answer": "I don't have enough information to answer that question.",
            "sources": []
        }
    
    # For this simple version, we'll just return the most relevant document
    # In a real implementation, we would use a language model to generate a response
    most_relevant = results[0]
    answer = f"Based on the document content, here's what I found:\n\n{most_relevant['text'][:500]}..."
    
    # Prepare sources
    sources = [
        {
            "text": doc['text'],
            "metadata": doc.get('metadata', {}),
            "score": doc.get('score', 0.0)
        }
        for doc in results
    ]
    
    return {
        "answer": answer,
        "sources": sources
    }

@app.post("/ingest")
async def ingest_documents(request: DocumentListRequest):
    """
    Ingest documents into the vector store.
    """
    if not request.documents:
        raise HTTPException(status_code=400, detail="No documents provided")
    
    # Prepare documents for the retriever
    documents = [
        {
            "text": doc.text,
            "metadata": doc.metadata or {}
        }
        for doc in request.documents
    ]
    
    # Add documents to the retriever
    retriever.add_documents(documents)
    
    return {
        "status": "success",
        "ingested_documents": len(documents),
        "total_documents": len(retriever.documents)
    }

@app.get("/health")
async def health_check():
    """Check the health of the API and models."""
    return {
        "status": "healthy",
        "document_count": len(retriever.documents),
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)