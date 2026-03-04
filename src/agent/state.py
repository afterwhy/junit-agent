from pathlib import Path
from typing import TypedDict, List, Optional
from infra.gradle import GradleBuildOutcome


class AgentState(TypedDict):
    root_dir: Path

    java_code: str
    class_name: str
    package: str

    prompt: str
    tests_code: Optional[str]

    gradle_outcome: GradleBuildOutcome
    gradle_output: Optional[str]
    what_went_wrong: Optional[str]

    uncovered_methods: List[str]

    quality_ok: bool
    quality_report: str

    suggestions: str

    verbose: bool
