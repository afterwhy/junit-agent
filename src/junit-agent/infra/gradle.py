import subprocess
from pathlib import Path


def run_gradle_tests(project_root: Path, verbose: bool):
    print(f"project root: {project_root}, verbose: {verbose}")
    result = subprocess.run(
        [str(project_root / "gradlew.bat"), "test", "jacocoTestReport"],
        cwd=project_root,
        capture_output=True,
        text=True
    )

    output = result.stdout + "\n" + result.stderr
    if verbose:
        print(output)

    return result.returncode == 0, output


def extract_gradle_errors(output: str) -> str:
    lines = [
        l for l in output.splitlines()
        if "error:" in l or "FAILED" in l or "Exception" in l
    ]
    return "\n".join(lines[:40]) if lines else output[-4000:]
