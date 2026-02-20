import argparse
from pathlib import Path

from agent.graph import build_agent
from agent.state import AgentState
from infra.fs import extract_package
from infra.gradle import GradleBuildOutcome
from prompts import render_prompt
# noinspection PyUnusedImports
from settings import SETTINGS

def parse_args():
    p = argparse.ArgumentParser("JUnit Agent")
    p.add_argument("--project-root", required=True)
    p.add_argument("--java-file", required=True)
    return p.parse_args()


def main():
    global SETTINGS

    args = parse_args()
    SETTINGS["root_dir"] = Path(args.project_root).resolve()

    java_file = Path(args.java_file).resolve()
    java_code = java_file.read_text(encoding="utf-8")

    print(f"Running junit agent on file {java_file} with following settings: {SETTINGS}")

    state: AgentState = {
        "java_code": java_code,
        "class_name": java_file.stem,
        "package": extract_package(java_code),

        "prompt": render_prompt("initial.txt", java_code=java_code),
        "tests_code": None,

        "gradle_outcome": GradleBuildOutcome.SUCCESS,
        "gradle_output": None,
        "gradle_errors": None,

        "uncovered_methods": []
    }

    agent = build_agent()
    agent.invoke(state)

    print("✅ Agent finished")

if __name__ == "__main__":
    main()
