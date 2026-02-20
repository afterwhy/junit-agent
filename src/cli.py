import argparse
from argparse import Namespace
from pathlib import Path

from agent.graph import build_agent
from agent.state import AgentState
from infra.fs import extract_package, find_project_root
from infra.gradle import GradleBuildOutcome
from prompts import render_prompt


def parse_args():
    p = argparse.ArgumentParser("JUnit Agent")
    p.add_argument("--project-root", required=False)
    p.add_argument("--java-file", required=True)
    return p.parse_args()


def main():
    global SETTINGS

    args = parse_args()

    java_file = Path(args.java_file).resolve()
    root_dir = get_root_dir(args, java_file)
    java_code = java_file.read_text(encoding="utf-8")

    print(f"Running junit agent on file {java_file}. Project root: {root_dir}")

    state: AgentState = {
        "root_dir": root_dir,  # Path('.').resolve(),
        "java_code": java_code,
        "class_name": java_file.stem,
        "package": extract_package(java_code),

        "prompt": render_prompt("initial.txt", java_code=java_code),
        "tests_code": None,

        "gradle_outcome": GradleBuildOutcome.SUCCESS,
        "gradle_output": None,
        "what_went_wrong": None,

        "uncovered_methods": [],

        "quality_ok": False,

        "verbose": False
    }

    agent = build_agent()
    agent.invoke(state)

    print("✅ Agent finished")


def get_root_dir(args: Namespace, class_file: Path) -> Path:
    if args.project_root:
        return Path(args.project_root).resolve()

    root = find_project_root(class_file)

    return root if root is not None else Path(".").resolve()


if __name__ == "__main__":
    main()
