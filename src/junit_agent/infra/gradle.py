import subprocess
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path

# GradleBuildOutcome = Enum('GradleBuildOutcome', [('SUCCESS', 1), ('FAILURE_COMPILATION', 2), ('FAILURE_TEST_COMPILATION', 3), ('FAILURE_TESTS', 4),])

class GradleBuildOutcome(IntEnum):
    SUCCESS = 0
    FAILURE_UNKNOWN = 1
    FAILURE_COMPILATION = 2
    FAILURE_TEST_COMPILATION = 3
    FAILURE_TESTS = 4

@dataclass
class GradleBuildResult:
    return_code: int
    outcome: GradleBuildOutcome
    full_output: str
    what_went_wrong: str



def determine_gradle_build_outcome(output: str) -> GradleBuildOutcome:
    if output.__contains__("BUILD SUCCESSFUL in"):
        return GradleBuildOutcome.SUCCESS
    elif output.__contains__("BUILD FAILED in"):
        if output.__contains__("Task :compileJava FAILED"):
            return GradleBuildOutcome.FAILURE_COMPILATION
        elif output.__contains__("Task :compileTestJava FAILED"):
            return GradleBuildOutcome.FAILURE_TEST_COMPILATION

    # todo: FAILURE_TESTS

    return GradleBuildOutcome.FAILURE_UNKNOWN

def run_gradle_tests(project_root: Path) -> GradleBuildResult:
    result = subprocess.run(
        [
            str(project_root / "gradlew.bat"),
            "--no-problems-report",
            "--console",
            "plain",
            "test",
        ],
        cwd=project_root,
        capture_output=True,
        text=True
    )

    output: str  = result.stdout + "\n" + result.stderr

    outcome = determine_gradle_build_outcome(output)

    print("\n=== GRADLE OUTCOME ===")
    print(outcome)

    errors = extract_gradle_errors(output)
    return GradleBuildResult(
        return_code=result.returncode,
        outcome=outcome,
        full_output=output,
        what_went_wrong=errors,
    )


def extract_gradle_errors(output: str) -> str:
    start_marker = "* What went wrong: "
    end_marker = "* Try:"

    start_pos = output.find(start_marker)
    if start_pos == -1:
        return output

    start_pos += len(start_marker)
    end_pos = output.find(end_marker, start_pos)

    if end_pos == -1:
        return output[:start_pos]

    return output[start_pos:end_pos].rstrip()
