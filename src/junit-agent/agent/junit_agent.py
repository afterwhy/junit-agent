import argparse
import subprocess
import requests
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TypedDict, List, Optional

from langgraph.graph import StateGraph, END


# ==========================
# CONFIG
# ==========================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:14b"


# ==========================
# STATE
# ==========================

class AgentState(TypedDict):
    java_code: str
    class_name: str
    package: str

    prompt: str
    tests_code: Optional[str]

    gradle_ok: bool
    gradle_output: Optional[str]

    uncovered_methods: List[str]


# ==========================
# CLI
# ==========================

def parse_args():
    parser = argparse.ArgumentParser("JUnit LangGraph Agent")

    parser.add_argument("--project-root", required=True)
    parser.add_argument("--java-file", required=True)
    parser.add_argument("-v", "--verbose", action="store_true")

    return parser.parse_args()


# ==========================
# UTILS
# ==========================

def call_ollama(prompt: str) -> str:
    r = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )
    r.raise_for_status()
    return r.json()["response"]


def strip_markdown(code: str) -> str:
    lines = code.strip().splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip()


def extract_package(java_code: str) -> str:
    for line in java_code.splitlines():
        if line.strip().startswith("package "):
            return line.replace("package", "").replace(";", "").strip()
    return ""


def test_path_for(project_root: Path, package: str, class_name: str) -> Path:
    pkg_path = package.replace(".", "/") if package else ""
    root = project_root / "src/test/java" / pkg_path
    root.mkdir(parents=True, exist_ok=True)
    return root / f"{class_name}Test.java"


def run_gradle_tests(project_root: Path, verbose: bool) -> tuple[bool, str]:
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


def extract_uncovered_methods(project_root: Path, class_name: str) -> List[str]:
    report = project_root / "build/reports/jacoco/test/jacocoTestReport.xml"
    if not report.exists():
        return []

    tree = ET.parse(report)
    root = tree.getroot()
    uncovered = []

    for pkg in root.findall(".//package"):
        for cls in pkg.findall("class"):
            if not cls.attrib["name"].endswith(class_name):
                continue
            for m in cls.findall("method"):
                for c in m.findall("counter"):
                    if c.attrib["type"] == "INSTRUCTION" and int(c.attrib["missed"]) > 0:
                        uncovered.append(m.attrib["name"])

    return list(set(uncovered))


# ==========================
# PROMPTS
# ==========================

def build_initial_prompt(java_code: str) -> str:
    return f"""
You are a senior Java developer.

Write high-quality JUnit 5 tests.

Rules:
- JUnit 5
- @DisplayName on each test
- Mockito only if needed
- Cover edge cases
- ONLY valid Java code
- NO markdown
- NO explanations
- Full file with code only

Java class:
{java_code}
"""


def build_gradle_fix_prompt(java_code: str, tests: str, errors: str) -> str:
    return f"""
The tests failed to compile or run.

Gradle errors:
{errors}

Fix the tests.

Rules:
- JUnit 5
- @DisplayName on each test
- Valid Java only
- NO markdown
- NO explanations
- Full file with code only

Java class:
{java_code}

Broken tests:
{tests}
"""


def build_coverage_fix_prompt(java_code: str, tests: str, methods: List[str]) -> str:
    return f"""
Tests pass but coverage is insufficient.

Uncovered methods:
{", ".join(methods)}

Extend tests to cover them.

Rules:
- JUnit 5
- @DisplayName on each test
- Valid Java only
- NO markdown
- NO explanations
- Do NOT remove existing tests
- Full file with code only

Java class:
{java_code}

Existing tests:
{tests}
"""


# ==========================
# GRAPH NODES
# ==========================

def generate_tests(state: AgentState) -> AgentState:
    raw = call_ollama(state["prompt"])
    return {
        **state,
        "tests_code": strip_markdown(raw)
    }


def run_tests(state: AgentState) -> AgentState:
    test_file.write_text(state["tests_code"], encoding="utf-8")

    ok, output = run_gradle_tests(PROJECT_ROOT, VERBOSE)
    uncovered = extract_uncovered_methods(PROJECT_ROOT, state["class_name"]) if ok else []

    return {
        **state,
        "gradle_ok": ok,
        "gradle_output": output,
        "uncovered_methods": uncovered
    }


def fix_gradle(state: AgentState) -> AgentState:
    return {
        **state,
        "prompt": build_gradle_fix_prompt(
            state["java_code"],
            state["tests_code"],
            extract_gradle_errors(state["gradle_output"])
        )
    }


def fix_coverage(state: AgentState) -> AgentState:
    return {
        **state,
        "prompt": build_coverage_fix_prompt(
            state["java_code"],
            state["tests_code"],
            state["uncovered_methods"]
        )
    }


# ==========================
# ROUTING
# ==========================

def route(state: AgentState):
    if not state["gradle_ok"]:
        return "fix_gradle"
    if state["uncovered_methods"]:
        return "fix_coverage"
    return END


# ==========================
# MAIN
# ==========================

if __name__ == "__main__":
    args = parse_args()

    PROJECT_ROOT = Path(args.project_root).resolve()
    JAVA_FILE = Path(args.java_file).resolve()
    VERBOSE = args.verbose

    java_code = JAVA_FILE.read_text(encoding="utf-8")
    class_name = JAVA_FILE.stem
    package = extract_package(java_code)

    test_file = test_path_for(PROJECT_ROOT, package, class_name)

    initial_state: AgentState = {
        "java_code": java_code,
        "class_name": class_name,
        "package": package,

        "prompt": build_initial_prompt(java_code),
        "tests_code": None,

        "gradle_ok": False,
        "gradle_output": None,
        "uncovered_methods": []
    }

    graph = StateGraph(AgentState)

    graph.add_node("generate", generate_tests)
    graph.add_node("run", run_tests)
    graph.add_node("fix_gradle", fix_gradle)
    graph.add_node("fix_coverage", fix_coverage)

    graph.set_entry_point("generate")
    graph.add_edge("generate", "run")

    graph.add_conditional_edges(
        "run",
        route,
        {
            "fix_gradle": "fix_gradle",
            "fix_coverage": "fix_coverage",
            END: END
        }
    )

    graph.add_edge("fix_gradle", "generate")
    graph.add_edge("fix_coverage", "generate")

    agent = graph.compile()

    agent.invoke(initial_state)

    print("✅ Agent finished")

