from typing import TypedDict, List, Optional
from infra.gradle import GradleBuildOutcome


class AgentState(TypedDict):
    java_code: str
    class_name: str
    package: str

    prompt: str
    tests_code: Optional[str]

    gradle_outcome: GradleBuildOutcome
    gradle_output: Optional[str]
    gradle_errors: Optional[str]

    uncovered_methods: List[str]
