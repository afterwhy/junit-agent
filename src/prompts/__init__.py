from dataclasses import asdict
from pathlib import Path
from typing import Any

from agent.state import AgentState

PROMPTS_DIR = Path(__file__).parent

PRERENDER_PLACEHOLDERS = [
    "common_rules",
    "context",
]

def render_prompt_raw(name: str, **kwargs) -> str:
    template: str = read_template_file(name)
    template = apply_prerender_placeholders(template)

    for k, v in kwargs.items():
        template = render_placeholder(template, k, v)

    return template

def render_prompt(name: str, state: AgentState) -> str:
    template: str = read_template_file(name)
    template = apply_prerender_placeholders(template)

    args = asdict(state)
    for k, v in args.items():
        template = render_placeholder(template, k, v)

    return template


def apply_prerender_placeholders(template: str) -> str:
    common_templates: dict[str, str] = {k: read_template_file(f"placeholders/{k}.txt") for k in PRERENDER_PLACEHOLDERS}
    for k, v in common_templates.items():
        template = render_placeholder(template, k, v)
    return template


def render_placeholder(template: str, key: str, value: str) -> Any:
    return template.replace(f"{{{{ {key} }}}}", str(value))


def read_template_file(filename: str) -> str:
    return (PROMPTS_DIR / filename).read_text(encoding="utf-8")
