from agent.state import AgentState
from prompts import render_prompt


def run(state: AgentState) -> AgentState:
    print("❗ Fixing Coverage")

    if state["verbose"]:
        print("\n=== FIX COVERAGE NEW TESTS ===")

    return {
        **state,
        "prompt": render_prompt(
            "fix_coverage.txt",
            java_code=state["java_code"],
            tests=state["tests_code"],
            methods=", ".join(state["uncovered_methods"])
        )
    }
