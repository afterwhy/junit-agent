from agent.state import AgentState

from llm.ollama import call_llm
from prompts import render_prompt

def run(state: AgentState) -> AgentState:
    print("🧠 Figure out test falures")

    if not state.get("tests_code"):
        return {
            **state,
            "quality_report": "No tests generated"
        }

    prompt = render_prompt(
        "reason_test_failures.txt",
        java_code=state["java_code"],
        tests_code=state["tests_code"],
        what_went_wrong=state["what_went_wrong"],
    )

    raw = call_llm(prompt)

    return {
        **state,
        "quality_report": raw
    }
