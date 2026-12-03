
from pathlib import Path

# =====================================================
# LIFEDESK AI - CENTRAL CONFIGURATION
# =====================================================

APP_NAME = "LifeDesk AI"
APP_TAGLINE = "Your Personal AI Problem-Solving Assistant"

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# =====================================================
# OLLAMA CONFIGURATION
# =====================================================

OLLAMA_HOST = "http://localhost:11434"

# Existing local chat model
OLLAMA_MODEL = "qwen3:0.6b"

# Embedding model for document search
EMBEDDING_MODEL = "nomic-embed-text"

# =====================================================
# PROJECT DIRECTORIES
# =====================================================

UPLOAD_DIR = BASE_DIR / "uploaded_documents"
VECTOR_DB_DIR = BASE_DIR / "vector_store"
ASSETS_DIR = BASE_DIR / "assets"

# Create folders automatically if missing
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# DOCUMENT PROCESSING SETTINGS
# =====================================================

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Number of document chunks to retrieve
RETRIEVAL_K = 4

# Supported document format
SUPPORTED_EXTENSIONS = [".pdf"]

# =====================================================
# DATABASE CONFIGURATION
# =====================================================

DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "lifedesk.db"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# STREAMLIT CONFIGURATION
# =====================================================

PAGE_TITLE = "LifeDesk AI"
PAGE_ICON = "🧠"
LAYOUT = "wide"
