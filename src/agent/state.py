from dataclasses import dataclass, field
from pathlib import Path

from infra.gradle import GradleBuildOutcome


@dataclass(frozen=True, slots=True)
class AgentState:
    root_dir: Path

    java_code: str
    related_classes: str
    class_name: str
    package: str

    prompt: str
    tests_code: str | None = None

    gradle_outcome: GradleBuildOutcome | None = None

    uncovered_methods: list[str] = field(default_factory=list)
    suggestions: str | None = None
    gradle_output: str | None = None
    what_went_wrong: str | None = None
    quality_ok: bool = False
    quality_report: str | None = None
    llm_raw_response: str | None = None

    verbose: bool = False