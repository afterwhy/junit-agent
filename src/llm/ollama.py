import requests
from config import OLLAMA_URL, MODEL, OLLAMA_TIMEOUT


def call_llm(prompt: str) -> str:
    print("\n=== PROMPT ===")
    print(prompt)

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.4,
                "top_p": 0.9
            }
        },
        timeout=OLLAMA_TIMEOUT
    )
    response.raise_for_status()
    resp = response.json()["response"]

    print("\n=== RESPONSE ===")
    print(resp)

    return resp
