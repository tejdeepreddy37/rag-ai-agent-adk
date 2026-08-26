import os

# =========================
# Application
# =========================
APP_NAME = "RAG AI Agent | Google Cloud Track 1"
APP_ICON = "🤖"
APP_LAYOUT = "wide"

# =========================
# Gemini
# =========================
DEFAULT_MODEL = "gemini-2.5-flash"

AVAILABLE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
]

DEFAULT_TEMPERATURE = 0.2

# =========================
# Chat
# =========================
MAX_HISTORY = 20
MAX_PROMPT_LENGTH = 4000

# Maximum KB characters sent to Gemini
MAX_KB_CHARS = 80000

# =========================
# Files
# =========================
KNOWLEDGE_BASE_FILE = "knowledge_base.txt"

# =========================
# Environment
# =========================
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# =========================
# Streamlit
# =========================
CACHE_TTL = 3600  # seconds

# =========================
# Logging
# =========================
LOG_LEVEL = "INFO"
LOG_NAME = "rag_ai_agent"

# =========================
# Cloud Run
# =========================
HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "8080"))
