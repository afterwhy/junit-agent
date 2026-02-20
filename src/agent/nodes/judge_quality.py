from agent.state import AgentState
import json

from llm.ollama import call_llm
from prompts import render_prompt


def parse_quality_response(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass

    # fallback: найти JSON внутри текста
    import re

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass

    # worst case fallback
    return {
        "quality_ok": False,
        "score": 0,
        "issues": ["Failed to parse LLM response"],
        "suggestions": []
    }


def run(state: AgentState) -> AgentState:
    print("🧠 Judging tests quality")

    if not state.get("tests_code"):
        return {
            **state,
            "quality_ok": False,
            "quality_report": "No tests generated"
        }

    prompt = render_prompt(
        "judge_quality.txt",
        java_code=state["java_code"],
        tests_code=state["tests_code"]
    )

    raw = call_llm(prompt)
    if state["verbose"]:
        print("\n=== QUALITY RAW RESPONSE ===")
        print(raw)

    parsed = parse_quality_response(raw)
    if state["verbose"]:
        print("\n=== QUALITY PARSED ===")
        print(parsed)

    return {
        **state,
        "quality_ok": parsed["quality_ok"],
        "quality_report": raw
    }
