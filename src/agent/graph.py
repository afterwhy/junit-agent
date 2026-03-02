from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import (
    generate,
    run_tests,
    fix_failed_tests,
    fix_compilation,
    fix_coverage,
    judge_quality,
    fix_quality,
)
from infra.gradle import GradleBuildOutcome


def build_agent():
    g = StateGraph(AgentState)

    # todo: add attempts threshold

    # --- nodes ---
    g.add_node("generate", generate.run)
    g.add_node("run", run_tests.run)
    g.add_node("fix_compilation", fix_compilation.run)
    g.add_node("fix_failed_tests", fix_failed_tests.run)
    g.add_node("fix_coverage", fix_coverage.run)
    g.add_node("judge_quality", judge_quality.run)
    g.add_node("fix_quality", fix_quality.run)

    # success node (inline)
    def success_node(state: AgentState):
        # print("✅ Tests generated and passed quality gate")
        # print(f"```java\n{state['tests_code']}\n```")

        return state

    g.add_node("success", success_node)

    # --- entry ---
    g.set_entry_point("generate")

    # --- main flow ---
    g.add_edge("generate", "run")

    # --- router after run_tests ---
    def run_router(state: AgentState):
        if state["gradle_outcome"] in (GradleBuildOutcome.FAILURE_UNKNOWN, GradleBuildOutcome.FAILURE_COMPILATION):
            return END
        elif state["gradle_outcome"]  == GradleBuildOutcome.FAILURE_TEST_COMPILATION:
            return "fix_compilation"
        elif state["gradle_outcome"] == GradleBuildOutcome.FAILURE_TESTS:
            return "fix_failed_tests"

        if state["uncovered_methods"]:
            return "fix_coverage"

        return "judge_quality"

    g.add_conditional_edges(
        "run",
        run_router,
        {
            "fix_compilation": "fix_compilation",
            "fix_failed_tests": "fix_failed_tests",
            "fix_coverage": "fix_coverage",
            "judge_quality": "judge_quality",
        },
    )

    # --- loops back to generation ---
    # todo: don't start over with generate node - we loose all the work
    g.add_edge("fix_compilation", "generate")
    g.add_edge("fix_failed_tests", "generate")
    g.add_edge("fix_coverage", "generate")

    # --- quality router ---
    def quality_router(state: AgentState):
        return "ok" if state.get("quality_ok") else "bad"

    g.add_conditional_edges(
        "judge_quality",
        quality_router,
        {
            "ok": "success",
            "bad": "fix_quality",
            "failure": "fix_quality",
        },
    )

    # после fix_quality пробуем снова прогнать тесты
    g.add_edge("fix_quality", "run")

    # success → END
    g.add_edge("success", END)

    return g.compile()
