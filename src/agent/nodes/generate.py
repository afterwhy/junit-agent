from llm.ollama import call_llm
from infra.fs import strip_markdown
from agent.state import AgentState


def run(state: AgentState) -> AgentState:
    print("⚒️ Generating tests")

    raw = call_llm(state["prompt"])

    tests_code = strip_markdown(raw)

    return {
        **state,
        "tests_code": tests_code
    }
