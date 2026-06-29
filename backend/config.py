import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / 'data'
SQLITE_DIR = DATA_DIR / 'sqlite'
CHROMA_DIR = DATA_DIR / 'chroma'
LOGS_DIR = DATA_DIR / 'logs'

# Create directories if they don't exist
for directory in [DATA_DIR, SQLITE_DIR, CHROMA_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Database configuration
DATABASE_PATH = SQLITE_DIR / 'vgpt.db'

# ChromaDB configuration
CHROMA_COLLECTION_NAME = 'qa_embeddings'

# Embedding model
EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'

# Similarity thresholds
SIMILARITY_THRESHOLD = 0.80
DUPLICATE_THRESHOLD = 0.90

# Ollama configuration (optional)
OLLAMA_ENABLED = True
OLLAMA_MODEL = 'mistral'
OLLAMA_URL = 'http://localhost:11434'

# Flask configuration
SECRET_KEY = 'your-secret-key-change-in-production'
DEBUG = True

# Performance targets
RESPONSE_TIME_TARGET = 2.0  # seconds

