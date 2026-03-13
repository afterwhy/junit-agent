import json

from agent.nodes.node import ReasoningNode
from agent.state import AgentState

from dataclasses import dataclass, replace


def parse_quality_response(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass

    # fallback: найти JSON внутри текста
    import re

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass

    # worst case fallback
    return {
        "quality_ok": False,
        "score": 0,
        "issues": ["Failed to parse LLM response"],
        "suggestions": []
    }


def enrich_state(raw_report: str, state: AgentState) -> AgentState:
    parsed = parse_quality_response(raw_report)

    return replace(
        state,
        quality_ok=parsed["quality_ok"],
        quality_report=raw_report
    )


class JudgeQualityNode(ReasoningNode):

    # todo: add initial state check here and everywhere
    # if not state.tests_code:
    #     return {
    #         **state,
    #         "quality_ok": False,
    #         "quality_report": "No tests generated"
    #     }

    def __init__(self, name: str, log_entry: str) -> None:
        super().__init__(name, log_entry, enrich=enrich_state)
