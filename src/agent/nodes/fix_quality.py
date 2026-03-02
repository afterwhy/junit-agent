from agent.state import AgentState

from infra.fs import strip_markdown
from llm.ollama import call_llm
from prompts import render_prompt


def run(state: AgentState) -> AgentState:
    print("⚒️ Fixing tests quality")

    prompt = render_prompt(
        "fix_quality.txt",
        issues=state.get("quality_report", ""),
        suggestions="",
        tests_code=state["tests_code"],
        java_code=state["java_code"],
    )

    raw = call_llm(prompt)

    new_tests = strip_markdown(raw)

    return {
        **state,
        "tests_code": new_tests,
    }
