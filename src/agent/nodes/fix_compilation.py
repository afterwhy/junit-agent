from agent.nodes.node import LlmCallNode

class FixCompilationNode(LlmCallNode):
    # noinspection PyTypeChecker
    def __init__(self) -> None:
        super().__init__(
            "fix_compilation",
            "🩼 Fixing gradle compilation",
            lambda r, s: {**s, "tests_code": r}
        )