from llm.ollama import call_llm
from infra.fs import strip_markdown
from agent.state import AgentState


def run(state: AgentState) -> AgentState:
    raw = call_llm(state["prompt"])
    print("\n=== RAW LLM RESPONSE  ===")
    print(raw)

    tests_code = strip_markdown(raw)

    print("\n=== INITIAL GENERATED TESTS ===")
    print(tests_code[:1000])

    return {
        **state,
        "tests_code": tests_code 
    }
