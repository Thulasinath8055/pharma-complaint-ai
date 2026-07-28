"""
LLM configuration using Groq via LangChain.
Groq provides fast inference for open-source models.
"""

from langchain_groq import ChatGroq
from app.core.config import settings


STRUCTURED_MODEL = "llama-3.3-70b-versatile"
CHAT_MODEL = "llama-3.1-8b-instant"


def get_llm(temperature: float = 0.1) -> ChatGroq:
    """
    Returns a configured ChatGroq instance.
    
    WHY temperature=0.1? 
    - 0.0 = deterministic, always picks the highest probability token
    - 1.0 = very creative/random
    - 0.1 = nearly deterministic but allows slight variation for natural language
    - For extraction tasks, we want consistency. For chat, we might use 0.7.
    
    WHY gemma2-9b-it?
    - Fast inference on Groq (low latency)
    - Good instruction following for structured output
    - Cost-effective for a demo project
    """
    if not settings.groq_api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Get one free at https://console.groq.com/keys"
        )
    
    return ChatGroq(
        model=STRUCTURED_MODEL,
        api_key=settings.groq_api_key,
        temperature=temperature,
        max_tokens=4096,
        # streaming=True  # Enable if you want SSE streaming to frontend
    )


def get_llm_for_chat(temperature: float = 0.7) -> ChatGroq:
    """
    Returns an LLM tuned for conversational responses.
    Higher temperature = more natural, varied responses.
    """
    return ChatGroq(
        model=CHAT_MODEL,
        api_key=settings.groq_api_key,
        temperature=temperature,
        max_tokens=4096,
    )
