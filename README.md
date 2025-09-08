# Mini RAG Application

A lightweight Retrieval-Augmented Generation (RAG) application that allows you to ask questions about your documents using natural language. Built with FastAPI and designed for local development.

## 🌟 Features

- **Simple & Lightweight** - Minimal dependencies, easy to set up and run
- **FastAPI Backend** - Built with FastAPI for high performance
- **Document Support** - Works with .txt, .md, and .markdown files
- **REST API** - Fully documented API endpoints
- **Test Coverage** - Comprehensive test suite included

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/mini-rag-app.git
   cd mini-rag-app
   ```

2. **Create and activate a virtual environment**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🏃‍♂️ Running the Application

1. **Start the FastAPI server**
   ```bash
   uvicorn app.main:app --reload
   ```

2. **Access the application**
   - Web Interface: http://127.0.0.1:8000
   - API Documentation: http://127.0.0.1:8000/docs
   - Alternative Docs: http://127.0.0.1:8000/redoc

## 📚 API Endpoints

### Ingest Documents
- `POST /ingest` - Add documents to the knowledge base
  ```json
  {
    "documents": [
      {
        "text": "Your document text here",
        "metadata": {"source": "example.txt"}
      }
    ]
  }
  ```

### Query Documents
- `POST /query` - Query the knowledge base
  ```json
  {
    "question": "Your question here",
    "k": 4
  }
  ```

### Health Check
- `GET /health` - Check API status

## 🧪 Running Tests

Run the test suite with:
```bash
pytest tests/ -v
```

Or use the test runner script:
```bash
python run_tests.py
```
jupyter notebook notebook/ingest_and_build.ipynb
# Run all cells in the notebook

# 5. Start the FastAPI server
uvicorn app.main:app --reload
```

## 📚 Usage

### 1. Add Documents
Place your text or markdown files in the `docs/` directory and run the ingestion notebook:

```bash
jupyter notebook notebook/ingest_and_build.ipynb
```

### 2. Query the API

#### Using cURL:
```bash
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is this document about?"}'
```

#### Using Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"question": "What is this document about?"}
)
print(response.json())
```

## 🛠️ API Endpoints

- `POST /query` - Ask a question about your documents
  ```json
  {
      "question": "Your question here",
      "k": 4  // Optional: number of results to return
  }
  ```

- `POST /ingest` - Add new documents (advanced)
- `GET /health` - Check API status
- `GET /` - API documentation

## 🔧 Technical Details

### Models Used
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
- **Language Model**: `ggml-gpt4all-j-v1.3-groovy`

### Project Structure
```
mini-rag-app/
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment variables
├── docs/                  # Your documents go here
├── notebook/              # Jupyter notebook for document processing
│   └── ingest_and_build.ipynb
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI application
│   ├── retriever.py       # Document retrieval with FAISS
│   └── utils.py           # Helper functions
├── Dockerfile             # For containerization
└── docker-compose.yml     # For easy Docker deployment
```

## 📦 Deployment

### Production Deployment
For production, consider using:
- Gunicorn with multiple workers
- Nginx as a reverse proxy
- Process manager like PM2 or systemd

### Environment Variables
Copy `.env.example` to `.env` and adjust as needed:
```
# Model configuration
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHAT_MODEL=ggml-gpt4all-j-v1.3-groovy

# Server configuration
HOST=0.0.0.0
PORT=8000
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgements

- [sentence-transformers](https://github.com/UKPLab/sentence-transformers) for the embedding model
- [FAISS](https://github.com/facebookresearch/faiss) for efficient similarity search
- [GPT4All](https://gpt4all.io/) for the local language model
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
