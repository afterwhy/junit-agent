from langgraph.graph import StateGraph, END

from agent.nodes.node import PromptBuilderNode, GenerateTestNode
from agent.state import AgentState
from agent.nodes import (
    run_tests,
    reason_test_failures,
    judge_quality,
    reason_compilation_errors,
)
from infra.gradle import GradleBuildOutcome

def fix_compilation_node(state: AgentState) -> AgentState: return PromptBuilderNode("fix_compilation", "🚧 Fixing gradle compilation").run(state)
def fix_quality_node(state: AgentState) -> AgentState: return PromptBuilderNode("fix_quality", "🚧 Fixing tests quality").run(state)
def fix_failed_tests_node(state: AgentState) -> AgentState: return PromptBuilderNode("fix_failed_tests", "🚧 Fixing failing tests").run(state)
def fix_coverage_node(state: AgentState) -> AgentState: return PromptBuilderNode("fix_coverage", "🚧 Fixing coverage").run(state)

def generate_tests_node(state: AgentState) -> AgentState: return GenerateTestNode("generating_tests", "⚒️ Generating tests").run(state)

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
    g.add_node("generate", generate_tests_node)
    g.add_node("run", run_tests.run)
    g.add_node("reason_compilation_errors", reason_compilation_errors.run)
    g.add_node("fix_compilation", fix_compilation_node)
    g.add_node("reason_test_failures", reason_test_failures.run)
    g.add_node("fix_failed_tests", fix_failed_tests_node)
    g.add_node("fix_coverage", fix_coverage_node)
    g.add_node("judge_quality", judge_quality.run)
    g.add_node("fix_quality", fix_quality_node)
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
