from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import generate, run_tests, fix_gradle, fix_coverage


def build_agent():
    g = StateGraph(AgentState)

    g.add_node("generate", generate.run)
    g.add_node("run", run_tests.run)
    g.add_node("fix_gradle", fix_gradle.run)
    g.add_node("fix_coverage", fix_coverage.run)

    g.set_entry_point("generate")
    g.add_edge("generate", "run")

    def route(state: AgentState):
        if not state["gradle_ok"]:
            return "fix_gradle"
        if state["uncovered_methods"]:
            return "fix_coverage"
        return END

    g.add_conditional_edges(
        "run",
        route,
        {
            "fix_gradle": "fix_gradle",
            "fix_coverage": "fix_coverage",
            END: END
        }
    )

    g.add_edge("fix_gradle", "generate")
    g.add_edge("fix_coverage", "generate")

    return g.compile()
