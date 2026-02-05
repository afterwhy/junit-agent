from agent.state import AgentState
from infra.gradle import run_gradle_tests
from infra.coverage import extract_uncovered_methods
from infra.fs import test_path_for
from settings import SETTINGS 


def run(state: AgentState) -> AgentState:
    root_dir = SETTINGS["root_dir"]
    test_file = test_path_for(
        root_dir,
        state["package"],
        state["class_name"]
    )

    test_file.write_text(state["tests_code"], encoding="utf-8")

    ok, output = run_gradle_tests(root_dir, SETTINGS["verbose"])
    uncovered = extract_uncovered_methods(root_dir, state["class_name"]) if ok else []

    return {
        **state,
        "gradle_ok": ok,
        "gradle_output": output,
        "uncovered_methods": uncovered
    }
