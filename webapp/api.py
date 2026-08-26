import os
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import RAGAgent
from rag import load_knowledge_base
from config import (
    GEMINI_API_KEY,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAGWebAPI")

app = FastAPI(
    title="RAG AI Agent",
    version="1.0.0",
    description="Gemini-powered Retrieval-Augmented Generation AI Agent",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


_agent = None
_kb = None


def get_agent():
    global _agent

    api_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    if _agent is None:
        _agent = RAGAgent(
            api_key=api_key,
            model_name=DEFAULT_MODEL,
            temperature=DEFAULT_TEMPERATURE,
        )

    return _agent


def get_kb():
    global _kb

    if _kb is None:
        _kb = load_knowledge_base()

    return _kb


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "RAG AI Agent",
        "knowledge_base_loaded": bool(get_kb()),
        "knowledge_base_characters": len(get_kb()),
        "gemini_configured": bool(
            GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        ),
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        return ChatResponse(answer="Please enter a question.")

    if len(message) > 4000:
        return ChatResponse(
            answer="Your question is too long. Please keep it under 4000 characters."
        )

    try:
        agent = get_agent()
        kb = get_kb()

        result = agent.query_stream(
            question=message,
            kb_context=kb,
        )

        # RAGAgent returns a stream/generator.
        answer_parts = []

        for chunk in result:
            if chunk:
                answer_parts.append(str(chunk))

        answer = "".join(answer_parts).strip()

        if not answer:
            answer = "I couldn't generate a response."

        return ChatResponse(answer=answer)

    except Exception:
        logger.exception("Chat request failed.")
        return ChatResponse(
            answer="I couldn't process that request. Please check the Gemini API configuration and try again."
        )

from fastapi.responses import FileResponse


@app.get("/")
def frontend():
    return FileResponse("webapp/static/index.html")
