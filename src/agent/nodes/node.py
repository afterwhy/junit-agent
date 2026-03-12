import time
from collections.abc import Callable

from agent.state import AgentState
from infra.fs import strip_markdown
from llm.ollama import call_llm
from prompts import render_prompt


def get_prompt_from_state(state: AgentState) -> str:
    return state["prompt"]


def add_report_to_state(raw_report: str, state: AgentState) -> str:
    # noinspection PyTypeChecker
    return {
        **state,
        "quality_report": raw_report
    }


def render_prompt_to_state(node_name: str, state: AgentState) -> AgentState:
    # noinspection PyTypeChecker
    return {
        **state,
        "prompt": render_prompt(f"{node_name}.txt", **state),
    }


class Node:
    def __init__(self, name: str, log_entry: str, ) -> None:
        self.name = name
        self.log_entry = log_entry

    def run(self, state: AgentState) -> AgentState:
        print(self.log_entry)

        start = time.time()
        result = self.execute(state)
        # print(f"time: {time.time() - start} s")
        return result

    def execute(self, state: AgentState) -> AgentState:
        pass


class LlmCallNode(Node):
    def __init__(self, name: str, log_entry: str,
                 enrich: Callable[[str, AgentState], AgentState],
                 prompt_supplier: Callable[[AgentState], str] = get_prompt_from_state,
                 cleanup: Callable[[str], str] = strip_markdown) -> None:
        super().__init__(name, log_entry)
        self.cleanup = cleanup
        self.enrich = enrich
        self.supply_prompt = prompt_supplier

    def execute(self, state: AgentState) -> AgentState:
        prompt = self.supply_prompt(state)
        # print(f"\n============ LLM PROMPT ==============\n{prompt}")
        response = call_llm(prompt)
        # print(f"\n============ LLM RESPONSE ==============\n{response}")
        normalized_response = self.cleanup(response)
        enriched_state = self.enrich(normalized_response, state)

        # noinspection PyTypeChecker
        return {
            **enriched_state,
            "llm_raw_response": response,
        }


class PromptBuilderNode(Node):
    def __init__(self, name: str, log_entry: str) -> None:
        super().__init__(name, log_entry)

    def execute(self, state: AgentState) -> AgentState:
        # noinspection PyTypeChecker
        return render_prompt_to_state(self.name, state)


class GenerateTestNode(LlmCallNode):
    def __init__(self, name: str, log_entry: str) -> None:
        # noinspection PyTypeChecker
        super().__init__(name, log_entry, enrich=lambda r, s: {**s, "tests_code": r})


class ReasoningNode(LlmCallNode):
    def __init__(self, name: str, log_entry: str,
                 enrich: Callable[[str, AgentState], AgentState] = add_report_to_state,
                 cleanup: Callable[[str], str] = lambda x: x) -> None:
        super().__init__(name, log_entry, enrich=enrich, cleanup=cleanup)

    def execute(self, state: AgentState) -> AgentState:
        return super().execute(render_prompt_to_state(self.name, state))
