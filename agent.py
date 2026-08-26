from typing import Generator

from google import genai
from google.genai import types

from config import DEFAULT_MODEL, DEFAULT_TEMPERATURE
from logger import get_logger
from prompts import SYSTEM_INSTRUCTION, build_rag_prompt

logger = get_logger("GeminiAgent")


class RAGAgent:
    """
    Production-ready Gemini RAG Agent.
    """

    def __init__(
        self,
        api_key: str,
        model_name: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> None:

        if not api_key or not api_key.strip():
            raise ValueError("Gemini API key is required.")

        self.api_key = api_key.strip()
        self.model_name = model_name
        self.temperature = temperature

        try:
            self.client = genai.Client(api_key=self.api_key)
            logger.info("Gemini client initialized.")
        except Exception:
            logger.exception("Failed to initialize Gemini client.")
            raise

    def query_stream(
        self,
        question: str,
        kb_context: str,
    ) -> Generator[str, None, None]:

        prompt = build_rag_prompt(kb_context, question)

        try:
            response = self.client.models.generate_content_stream(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=self.temperature,
                    system_instruction=SYSTEM_INSTRUCTION,
                ),
            )

            for chunk in response:
                text = getattr(chunk, "text", None)
                if text:
                    yield text

        except Exception:
            logger.exception("Gemini streaming request failed.")
            raise

    def update_config(
        self,
        model_name: str,
        temperature: float,
    ) -> None:
        """
        Update runtime model configuration.
        """

        self.model_name = model_name
        self.temperature = temperature
        logger.info(
            "Agent configuration updated | model=%s | temperature=%.2f",
            model_name,
            temperature,
        )
