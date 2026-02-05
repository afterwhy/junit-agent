from typing import TypedDict, List, Optional


class AgentState(TypedDict):
    java_code: str
    class_name: str
    package: str

    prompt: str
    tests_code: Optional[str]

    gradle_ok: bool
    gradle_output: Optional[str]

    uncovered_methods: List[str]
