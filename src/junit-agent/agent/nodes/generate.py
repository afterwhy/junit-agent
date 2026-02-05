from llm.ollama import call_llm
from infra.fs import strip_markdown
from agent.state import AgentState


def run(state: AgentState) -> AgentState:
    raw = call_llm(state["prompt"])
    return {
        **state,
        "tests_code": strip_markdown(raw)
    }
