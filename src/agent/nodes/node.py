import time
from collections.abc import Callable

from agent.state import AgentState
from infra.fs import strip_markdown
from llm.ollama import call_llm
from prompts import render_prompt


class Node:
    def __init__(self, name: str, log_entry: str):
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
    def __init__(self, name: str, log_entry: str, enrich: Callable[[str, AgentState], AgentState], cleanup: Callable[[str], str] = strip_markdown) -> None:
        super().__init__(name, log_entry)
        self.cleanup = cleanup
        self.enrich = enrich

    def execute(self, state: AgentState) -> AgentState:
        prompt = render_prompt(f"{self.name}.txt", **state)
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
