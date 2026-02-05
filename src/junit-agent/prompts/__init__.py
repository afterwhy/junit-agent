from pathlib import Path

PROMPTS_DIR = Path(__file__).parent


def render_prompt(name: str, **kwargs) -> str:
    template = (PROMPTS_DIR / name).read_text(encoding="utf-8")
    for k, v in kwargs.items():
        template = template.replace(f"{{{{ {k} }}}}", v)
    return template
