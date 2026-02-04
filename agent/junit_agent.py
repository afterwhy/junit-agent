import xml.etree.ElementTree as ET
import argparse
import subprocess
import requests
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:14b"

def parse_args():
    parser = argparse.ArgumentParser(description="JUnit Test Agent")

    parser.add_argument(
        "--project-root",
        required=True,
        help="Path to Gradle project root"
    )

    parser.add_argument(
        "--java-file",
        required=True,
        help="Path to Java source file"
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action='store_true',
        help="Extended output"
    )

    return parser.parse_args()


def load_java_source(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def build_prompt(java_code: str) -> str:
    return f"""
You are a senior Java developer.

Task:
Write high-quality JUnit 5 tests for the given class.

Rules:
- Use JUnit 5
- Use Mockito where appropriate
- Cover edge cases
- Follow best practices
- Output ONLY valid Java code
- No explanations, no markdown

Java class:
{java_code}
"""

def strip_markdown(code: str) -> str:
    lines = code.strip().splitlines()

    # Убираем ```java или ```
    if lines and lines[0].startswith("```"):
        lines = lines[1:]

    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]

    return "\n".join(lines).strip()


def build_gradle_fix_prompt(
    java_code: str,
    broken_tests: str,
    gradle_errors: str
) -> str:
    return f"""
The generated JUnit tests failed during Gradle build.

Gradle errors:
{gradle_errors}

Fix the tests so that:
- They compile
- They pass `gradle test`

Rules:
- Use JUnit 5
- Use Mockito only if needed
- Valid Java code only
- No markdown
- No explanations
- only fixed code of full file

Original Java class:
{java_code}

Broken tests:
{broken_tests}
"""

def build_coverage_fix_prompt(
    java_code: str,
    existing_tests: str,
    uncovered_methods: list[str]
) -> str:
    methods = ", ".join(uncovered_methods)

    return f"""
The existing tests pass, but coverage is insufficient.

Uncovered methods:
{methods}

Extend the tests to cover these methods.

Rules:
- JUnit 5
- Valid Java only
- No markdown
- Do not remove existing tests
- Add new test cases where needed
- Only code of full file



Java class:
{java_code}

Existing tests:
{existing_tests}
"""


def extract_package(java_code: str) -> str:
    for line in java_code.splitlines():
        line = line.strip()
        if line.startswith("package "):
            return line.replace("package", "").replace(";", "").strip()
    return ""

def test_path_for(
    project_root: Path,
    package: str,
    class_name: str
) -> Path:
    package_path = package.replace(".", "/") if package else ""
    test_root = project_root / "src/test/java" / package_path
    test_root.mkdir(parents=True, exist_ok=True)
    return test_root / f"{class_name}Test.java"

def run_gradle_tests_with_coverage(project_root: Path, print_output: bool) -> tuple[bool, str]:
    result = subprocess.run(
        [f"{project_root}/gradlew.bat", "test", "jacocoTestReport"],
        cwd=project_root,
        capture_output=True,
        text=True
    )

    output = result.stdout + "\n" + result.stderr
    if print_output:
        print(output)
    success = result.returncode == 0

    return success, output

def extract_uncovered_methods(project_root: Path, class_name: str) -> list[str]:
    report = project_root / "build/reports/jacoco/test/jacocoTestReport.xml"
    if not report.exists():
        return []

    tree = ET.parse(report)
    root = tree.getroot()

    uncovered = []

    for package in root.findall(".//package"):
        for clazz in package.findall("class"):
            if not clazz.attrib["name"].endswith(class_name):
                continue

            for method in clazz.findall("method"):
                counters = method.findall("counter")
                for c in counters:
                    if c.attrib["type"] == "INSTRUCTION":
                        missed = int(c.attrib["missed"])
                        if missed > 0:
                            uncovered.append(method.attrib["name"])

    return list(set(uncovered))


def extract_gradle_errors(gradle_output: str) -> str:
    lines = gradle_output.splitlines()
    error_lines = []

    for line in lines:
        if (
            "error:" in line
            or "FAILED" in line
            or "Exception" in line
            or "Compilation failed" in line
        ):
            error_lines.append(line)

    # fallback — если ничего не нашли
    if not error_lines:
        return gradle_output[-4000:]

    return "\n".join(error_lines[:50])



def call_ollama(prompt: str) -> str:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()
    return response.json()["response"]


def write_tests(java_file: Path, tests_code: str):
    test_name = java_file.stem + "Test.java"
    output_path = java_file.parent / test_name
    output_path.write_text(tests_code, encoding="utf-8")
    return output_path

def main():
    args = parse_args()

    project_root = Path(args.project_root).resolve()
    java_file = Path(args.java_file).resolve()
    verbose = args.verbose

    if not project_root.exists():
        raise RuntimeError("Project root does not exist")

    if not java_file.exists():
        raise RuntimeError("Java file does not exist")

    print(f"📦 Project: {project_root}")
    print(f"📄 Source: {java_file}")

    java_code = load_java_source(java_file)
    class_name = java_file.stem
    package = extract_package(java_code)

    print(f"📁 Package: {package or '(default)'}")

    test_file = test_path_for(
        project_root,
        package,
        class_name
    )

    prompt = build_prompt(java_code)

    for attempt in range(1, 4):
        print(f"\n🤖 Attempt {attempt}")

        raw_output = call_ollama(prompt)
        tests_code = strip_markdown(raw_output)

        test_file.write_text(tests_code, encoding="utf-8")
        print(f"💾 Written: {test_file}")

        success, gradle_output = run_gradle_tests_with_coverage(project_root, verbose)

        if not success:
            gradle_errors = extract_gradle_errors(gradle_output)
            print("❌ gradle failed, retrying...")

            prompt = build_gradle_fix_prompt(
                    java_code,
                    tests_code,
                    gradle_errors
            )

        else:
            uncovered = extract_uncovered_methods(project_root, class_name)
            
            if not uncovered:
                print("✅ Coverage is sufficient")
                return
            
            print("📊 Uncovered methods:", uncovered)
            
            prompt = build_coverage_fix_prompt(
                java_code,
                tests_code,
                uncovered
            )


    print("🔥 Failed after retries")

if __name__ == "__main__":
    main()

