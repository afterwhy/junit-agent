import subprocess
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path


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
    if output.find("BUILD SUCCESSFUL in") >= 0:
        return GradleBuildOutcome.SUCCESS
    elif output.find("BUILD FAILED in") >= 0:
        if output.find("Task :compileJava FAILED") >= 0:
            return GradleBuildOutcome.FAILURE_COMPILATION
        elif output.find("Task :compileTestJava FAILED") >= 0:
            return GradleBuildOutcome.FAILURE_TEST_COMPILATION
        elif output.find("There were failing tests. See the report at:") >= 0:
            return GradleBuildOutcome.FAILURE_TESTS

    return GradleBuildOutcome.FAILURE_UNKNOWN


def run_gradle_tests(project_root: Path, package: str, classname: str, verbose: bool) -> GradleBuildResult:
    full_classname = f"{package}.{classname}"
    result = subprocess.run(
        [
            str("gradlew.bat"),
            "--no-problems-report",
            "--console",
            "plain",
            "test",
            "--tests",
            f"{full_classname}Test",
            "--daemon",
            "--warning-mode",
            "none"
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        shell=True,
    )

    output: str = result.stdout + "\n" + result.stderr
    outcome = determine_gradle_build_outcome(output)

    what_went_wrong = determine_what_went_wrong(project_root, package, classname, outcome, output)

    # print(f"errors: {what_went_wrong}")
    return GradleBuildResult(
        return_code=result.returncode,
        outcome=outcome,
        full_output=output,
        what_went_wrong=what_went_wrong,
    )


def determine_what_went_wrong(project_root: Path, package: str, classname: str, outcome: GradleBuildOutcome,
                              output: str) -> str:
    if outcome in (GradleBuildOutcome.SUCCESS, GradleBuildOutcome.FAILURE_UNKNOWN):
        # print("== NO ISSUES ==")
        return ""
    elif outcome in (GradleBuildOutcome.FAILURE_COMPILATION, GradleBuildOutcome.FAILURE_TEST_COMPILATION):
        # print("== COMPILATION ERRORS ==")
        return extract_gradle_errors(output)
    elif outcome == GradleBuildOutcome.FAILURE_TESTS:
        # print("== FAILED TESTS ==")
        return extract_test_problems(project_root, package, classname)
    raise ValueError(f"Unknown outcome: {outcome}")


def extract_test_problems(project_root: Path, package: str, classname: str):
    # report = project_root / "build/reports/tests/test/index.html"
    report = project_root / f"build/reports/tests/test/classes/{package}.{classname}Test.html"
    if not report.exists():
        raise FileNotFoundError(f"Test report not found: {report}")
    return report.read_text()


def extract_gradle_errors(output: str) -> str:
    start_marker = "* What went wrong:"
    end_marker = "* Try:"

    start_pos = output.find(start_marker)
    if start_pos == -1:
        return output

    start_pos += len(start_marker)
    end_pos = output.find(end_marker, start_pos)

    if end_pos == -1:
        return output[:start_pos]

    return output[start_pos + 1:end_pos].rstrip()
