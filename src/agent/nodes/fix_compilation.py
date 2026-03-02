from agent.state import AgentState
from prompts import render_prompt


def run(state: AgentState) -> AgentState:
    print("🩼 Fixing gradle compilation")

    if state["verbose"]:
        print("\n=== FIX GRADLE OUTPUT ===")
        print(state["gradle_output"])

    return {
        **state,
        "prompt": render_prompt(
            "fix_compilation.txt",
            java_code=state["java_code"],
            tests=state["tests_code"],
            errors=state["what_went_wrong"]
        )
    }
