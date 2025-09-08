import pytest
import tempfile
from pathlib import Path

@pytest.fixture(scope="session")
def temp_dir():
    """Create a temporary directory for testing that persists for the test session."""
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
