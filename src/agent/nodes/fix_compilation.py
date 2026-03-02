from agent.state import AgentState
from prompts import render_prompt
from infra.fs import strip_markdown
from llm.ollama import call_llm


def run(state: AgentState) -> AgentState:
    print("🩼 Fixing gradle compilation")

    prompt = render_prompt(
        "fix_compilation.txt",
        java_code=state["java_code"],
        tests=state["tests_code"],
        errors=state["what_went_wrong"],
        report=state["quality_report"],
    )

    raw = call_llm(prompt)

    new_tests = strip_markdown(raw)

    return {
        **state,
        "tests_code": new_tests,
    }
