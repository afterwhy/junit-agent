import argparse
from argparse import Namespace
from pathlib import Path

from agent.graph import build_agent
from agent.state import AgentState
from infra.context import collect_context
from infra.fs import extract_package, find_project_root
from prompts import render_prompt_raw


def parse_args():
    p = argparse.ArgumentParser("JUnit Agent")
    p.add_argument("--project-root", required=False)
    p.add_argument("--java-file", required=True)
    p.add_argument("-v", "--verbose", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()

    java_file = Path(args.java_file).resolve()
    root_dir = get_root_dir(args, java_file)
    java_code = java_file.read_text(encoding="utf-8")
    verbose = args.verbose

    print(f"Running junit agent on file {java_file}. Project root: {root_dir}")

    ctx = collect_context(root_dir, java_code)
    related_classes_str = "\n\n".join(ctx.related_classes)
    state: AgentState = AgentState(
        root_dir=root_dir, # Path('.').resolve()
        java_code=ctx.java_code,
        related_classes=related_classes_str,
        class_name=java_file.stem,
        package=extract_package(java_code),
        prompt=render_prompt_raw("initial.txt", java_code=java_code, related_classes=related_classes_str),
        verbose=verbose,
    )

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
