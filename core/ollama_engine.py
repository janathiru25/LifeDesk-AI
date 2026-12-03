
import ollama

from config import OLLAMA_HOST, OLLAMA_MODEL


# =====================================================
# LIFEDESK AI - OLLAMA ENGINE
# Connects Python with the local Ollama AI model
# =====================================================

client = ollama.Client(host=OLLAMA_HOST)


def check_ollama_connection():
    """Check whether the Ollama service is running."""

    try:
        client.list()
        return True, "Ollama connection successful!"

    except Exception as error:
        return False, f"Could not connect to Ollama: {error}"


def check_model():
    """Check whether the configured AI model is installed."""

    try:
        models = client.list()

        installed_models = [
            model.model for model in models.models
        ]

        if OLLAMA_MODEL in installed_models:
            return True, f"{OLLAMA_MODEL} is ready!"

        return False, (
            f"{OLLAMA_MODEL} is not installed. "
            "Run: ollama pull " + OLLAMA_MODEL
        )

    except Exception as error:
        return False, f"Model check failed: {error}"


def generate_response(prompt, system_prompt=None):
    """Generate an AI response using the local Qwen model."""

    try:
        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = client.chat(
            model=OLLAMA_MODEL,
            messages=messages
        )

        return response.message.content

    except Exception as error:
        return f"AI Error: {error}"


def chat_with_history(messages):
    """Generate a response using the conversation history."""

    try:
        response = client.chat(
            model=OLLAMA_MODEL,
            messages=messages
        )

        return response.message.content

    except Exception as error:
        return f"AI Error: {error}"
