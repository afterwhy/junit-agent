from agent.state import AgentState
from infra.gradle import run_gradle_tests
from infra.coverage import extract_uncovered_methods
from infra.fs import test_path_for


def run(state: AgentState) -> AgentState:
    print("🏃‍♂️ Running tests")

    root_dir = state["root_dir"]

    test_file = test_path_for(
        root_dir,
        state["package"],
        state["class_name"]
    )

    test_file.write_text(state["tests_code"], encoding="utf-8")

    gradle_result = run_gradle_tests(root_dir, state["package"], state["class_name"], state["verbose"])

    if state["verbose"]:
        print("\n=== RUN TESTS OUTPUT ===")
        print(gradle_result.full_output)

    uncovered = extract_uncovered_methods(root_dir, state["class_name"]) if gradle_result.outcome == 0 else []

    return {
        **state,
        "gradle_outcome": gradle_result.outcome,
        "gradle_output": gradle_result.full_output,
        "what_went_wrong": gradle_result.what_went_wrong,
        "uncovered_methods": uncovered
    }
