import requests
from config import OLLAMA_URL, MODEL, OLLAMA_TIMEOUT


def call_llm(prompt: str) -> str:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=OLLAMA_TIMEOUT
    )
    response.raise_for_status()
    return response.json()["response"]
