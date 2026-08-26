from pathlib import Path

from config import KNOWLEDGE_BASE_FILE, MAX_KB_CHARS
from logger import get_logger

logger = get_logger("RAG")


def load_knowledge_base(file_path: str = KNOWLEDGE_BASE_FILE) -> str:
    """
    Load the local knowledge base safely.
    """

    kb_file = Path(file_path)

    if not kb_file.exists():
        logger.warning("Knowledge base not found: %s", kb_file)
        return ""

    try:
        content = kb_file.read_text(encoding="utf-8").strip()

        if not content:
            logger.warning("Knowledge base is empty.")
            return ""

        if len(content) > MAX_KB_CHARS:
            logger.warning(
                "Knowledge base truncated (%d -> %d characters).",
                len(content),
                MAX_KB_CHARS,
            )
            content = content[:MAX_KB_CHARS]

        logger.info("Knowledge base loaded successfully (%d chars).", len(content))

        return content

    except Exception:
        logger.exception("Failed to load knowledge base.")
        return ""
