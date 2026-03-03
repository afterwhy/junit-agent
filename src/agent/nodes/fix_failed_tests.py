from agent.state import AgentState
from prompts import render_prompt


def run(state: AgentState) -> AgentState:
    print("🩼 Fixing failing tests")

    return {
        **state,
        "prompt": render_prompt(
            "fix_failed_tests.txt",
            **state
        )
    }
