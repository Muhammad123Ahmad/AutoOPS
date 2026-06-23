"""
Auto-Ops Central Configuration
Loads environment variables and provides project-wide settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ─── Project Paths ───────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_DATA_DIR = DATA_DIR / "sample_data"
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", str(DATA_DIR / "chroma_db"))

# ─── Groq API Configuration ─────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# ─── Embedding Configuration ────────────────────────────────────
# Using sentence-transformers locally (free, no API cost)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ─── ChromaDB Configuration ─────────────────────────────────────
CHROMA_COLLECTION_NAME = "error_knowledge_base"
SIMILARITY_TOP_K = 3  # Number of similar errors to retrieve

# ─── LLM Parameters ─────────────────────────────────────────────
LLM_TEMPERATURE = 0.3  # Lower = more deterministic
LLM_MAX_TOKENS = 2048

# ─── Logging ─────────────────────────────────────────────────────
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ─── Validation ──────────────────────────────────────────────────
def validate_config():
    """Validate that all required configuration is present."""
    errors = []
    if not GROQ_API_KEY:
        errors.append("GROQ_API_KEY is not set in .env file")
    if errors:
        raise EnvironmentError(
            "Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
        )
