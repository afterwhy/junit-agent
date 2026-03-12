from langgraph.graph import StateGraph, END

from agent.nodes import (
    run_tests,
)
from agent.nodes.judge_quality import JudgeQualityNode
from agent.nodes.node import PromptBuilderNode, GenerateTestNode, ReasoningNode
from agent.state import AgentState
from infra.gradle import GradleBuildOutcome

judge_quality_node = JudgeQualityNode("judge_quality", "🧠 Judging tests quality")
reason_test_failures_node = ReasoningNode("reason_test_failures", "🧠 Figuring out test failures")
reason_compilation_errors_node = ReasoningNode("reason_compilation_errors", "🧠 Figuring out compilation errors")

fix_compilation_node = PromptBuilderNode("fix_compilation", "🚧 Fixing gradle compilation")
fix_quality_node = PromptBuilderNode("fix_quality", "🚧 Fixing tests quality")
fix_failed_tests_node = PromptBuilderNode("fix_failed_tests", "🚧 Fixing failing tests")
fix_coverage_node = PromptBuilderNode("fix_coverage", "🚧 Fixing coverage")

generate_tests_node = GenerateTestNode("generating_tests", "⚒️ Generating tests")

def success_node(state: AgentState):
    print("✅ Tests generated and passed quality gate")
    # print(f"```java\n{state['tests_code']}\n```")

    return state

def failure_node(state: AgentState):
    print("❌ Compilation or other unexpected failure")
    print(state["gradle_output"])

    return state

# noinspection PyTypeChecker
def build_agent():
    g = StateGraph(AgentState)

    # todo: add attempts threshold

    # --- nodes ---
    g.add_node("generate", generate_tests_node.run)
    g.add_node("run", run_tests.run)

    g.add_node("reason_compilation_errors", reason_compilation_errors_node.run)
    g.add_node("reason_test_failures", reason_test_failures_node.run)
    g.add_node("judge_quality", judge_quality_node.run)

    g.add_node("fix_compilation", fix_compilation_node.run)
    g.add_node("fix_failed_tests", fix_failed_tests_node.run)
    g.add_node("fix_coverage", fix_coverage_node.run)
    g.add_node("fix_quality", fix_quality_node.run)

    g.add_node("success", success_node)
    g.add_node("failure", failure_node)

    # --- entry ---
    g.set_entry_point("generate")

    # --- main flow ---
    g.add_edge("generate", "run")

    # --- router after run_tests ---
    def run_router(state: AgentState):
        if state["gradle_outcome"] in (GradleBuildOutcome.FAILURE_UNKNOWN, GradleBuildOutcome.FAILURE_COMPILATION):
            return "failure"
        elif state["gradle_outcome"] == GradleBuildOutcome.FAILURE_TEST_COMPILATION:
            return "reason_compilation_errors"
        elif state["gradle_outcome"] == GradleBuildOutcome.FAILURE_TESTS:
            return "reason_test_failures"

        if state["uncovered_methods"]:
            return "fix_coverage"

        return "judge_quality"

    g.add_conditional_edges(
        "run",
        run_router,
        {
            "fix_compilation": "fix_compilation",
            "fix_failed_tests": "fix_failed_tests",
            "reason_test_failures": "reason_test_failures",
            "fix_coverage": "fix_coverage",
            "judge_quality": "judge_quality",
            "reason_compilation_errors": "reason_compilation_errors",
            "failure": "failure",
        },
    )

    # --- loops back to generation ---
    g.add_edge("fix_compilation", "generate")
    g.add_edge("fix_quality", "generate")
    g.add_edge("fix_failed_tests", "generate")
    g.add_edge("fix_coverage", "generate")

    # --- quality router ---
    def quality_router(state: AgentState):
        return "ok" if state.get("quality_ok") else "bad"

    g.add_edge("reason_compilation_errors", "fix_compilation")
    g.add_edge("reason_test_failures", "fix_failed_tests")
    g.add_conditional_edges(
        "judge_quality",
        quality_router,
        {
            "ok": "success",
            "bad": "fix_quality",
            "failure": "fix_quality",
        },
    )

    # success → END
    g.add_edge("success", END)
    # failure → END
    g.add_edge("failure", END)

    return g.compile()
