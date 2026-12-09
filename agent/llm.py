"""Picks the chat model based on settings in your .env file.

Supported providers (both have free tiers):
  - gemini : Google AI Studio key  -> GOOGLE_API_KEY
  - groq   : Groq Cloud key        -> GROQ_API_KEY
"""
import os

from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0.3):
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            temperature=temperature,
        )

    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=temperature,
        )

    raise ValueError(f"Unknown LLM_PROVIDER '{provider}'. Use 'gemini' or 'groq'.")
