from llm.ollama import call_llm
from infra.fs import strip_markdown
from agent.state import AgentState


def run(state: AgentState) -> AgentState:
    print("⚒️ Generating tests")

    raw = call_llm(state["prompt"])

    if state["verbose"]:
        print("\n=== RAW LLM RESPONSE  ===")
        print(raw)

    tests_code = strip_markdown(raw)

    if state["verbose"]:
        print("\n=== INITIAL GENERATED TESTS ===")
        print(tests_code)

    return {
        **state,
        "tests_code": tests_code
    }
