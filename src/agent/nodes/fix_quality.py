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
    if state["verbose"]:
        print("\n=== RAW LLM RESPONSE  ===")
        print(raw)

    new_tests = strip_markdown(raw)
    if state["verbose"]:
        print("\n=== FIX QUALITY GENERATED TESTS ===")
        print(new_tests)

    return {
        **state,
        "tests_code": new_tests,
    }
