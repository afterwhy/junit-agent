from agent.state import AgentState
from infra.gradle import extract_gradle_errors
from prompts import render_prompt


def run(state: AgentState) -> AgentState:
    print("\n=== FIX GRADLE OUTPUT ===")
    print(state["gradle_output"])

    return {
        **state,
        "prompt": render_prompt(
            "fix_gradle.txt",
            java_code=state["java_code"],
            tests=state["tests_code"],
            errors=state["gradle_errors"]
        )
    }
