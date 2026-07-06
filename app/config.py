import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "llama3")
USE_LOCAL_EMBEDDINGS = os.getenv("USE_LOCAL_EMBEDDINGS", "true").lower() == "true"
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "7860"))

def get_llm():
    """Returns the configured LangChain LLM.

    Priority:
    - If OPENAI_API_KEY is set, use centralized OpenAI service configuration.
    - Otherwise, fall back to Ollama.

    Note: This function must not hardcode secrets.
    """
    if OPENAI_API_KEY:
        # Keep LangChain object for CrewAI/LangGraph compatibility.
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=OPENAI_MODEL_NAME,
            openai_api_key=OPENAI_API_KEY,
            temperature=0.2,
        )

    from langchain_community.chat_models import ChatOllama
    return ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL_NAME,
        temperature=0.2,
    )


def get_crewai_llm():
    """
    Returns a native CrewAI LLM instance to satisfy CrewAI's model schema validation.
    """
    from crewai import LLM
    if OPENAI_API_KEY:
        return LLM(
            model=OPENAI_MODEL_NAME,
            api_key=OPENAI_API_KEY,
            temperature=0.2
        )
    else:
        return LLM(
            model=f"ollama/{OLLAMA_MODEL_NAME}",
            base_url=OLLAMA_BASE_URL,
            temperature=0.2
        )

def get_embeddings():
    """
    Returns the embedding model. Supports local sentence-transformers or OpenAI.
    """
    if USE_LOCAL_EMBEDDINGS:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        # Uses a lightweight, fast, local embedding model
        return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    else:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            openai_api_key=OPENAI_API_KEY,
            model="text-embedding-3-small"
        )

