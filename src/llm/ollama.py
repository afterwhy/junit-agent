import requests
from config import OLLAMA_URL, MODEL, OLLAMA_TIMEOUT
import time

def call_llm(prompt: str, verbose: bool) -> str:
    if verbose:
        print(f"\n=== PROMPT ===\n{prompt}")

    start = time.time()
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
    print(f"⏱️ LLM call ({time.time() - start}s)")
    response.raise_for_status()
    resp = response.json()["response"]

    if verbose:
        print(f"\n=== RESPONSE ===\n{resp}")

    return resp
