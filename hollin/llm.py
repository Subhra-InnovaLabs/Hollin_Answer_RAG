
"""LLM setup module: llm is created once, and every call goes through ask()."""

import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

# Load environment variables from the .env file
load_dotenv()

# Select Gemini as the provider
PROVIDER = os.environ.get("HOLLIN_PROVIDER", "gemini")

# Available models
MODELS = {
    "groq": "groq:openai/gpt-oss-20b",
    "gemini": "google_genai:gemini-3.5-flash-lite",
    "ollama": "ollama:llama3.2:3b"
}

# API key environment variable for each provider
KEY = {
    "groq": "GROQ_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "ollama": None
}[PROVIDER]

# Validate API key
if KEY and not os.environ.get(KEY):
    raise ValueError(
        f"{KEY} not found. Please check your .env file."
    )

# Create the LLM instance once
llm = init_chat_model(
    MODELS[PROVIDER],
    temperature=0,
    max_retries=6
)


def ask(model, messages):
    """Returns (reply, None), or (None, reason) after two failures."""

    for attempt in range(2):
        try:
            return model.invoke(messages), None
        except Exception as err:
            last = err

    return None, f"provider_error: {type(last).__name__}"
