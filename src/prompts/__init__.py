from pathlib import Path

PROMPTS_DIR = Path(__file__).parent

PRERENDER_PLACEHOLDES = [
    "common_rules"
]


def render_prompt(name: str, **kwargs) -> str:
    template: str = read_template_file(name)
    template = apply_prerender_placeholders(template)

    for k, v in kwargs.items():
        template = template.replace(f"{{{{ {k} }}}}", v)

    # print("\n=== PROMPT ===")
    # print(template)

    # todo log prompt
    return template


def apply_prerender_placeholders(template: str) -> str:
    common_templates: dict[str, str] = {k: read_template_file("placeholders/" + k + ".txt") for k in
                                        PRERENDER_PLACEHOLDES}
    for k, v in common_templates.items():
        template = template.replace(f"{{{{ {k} }}}}", v)
    return template


def read_template_file(filename: str) -> str:
    return (PROMPTS_DIR / filename).read_text(encoding="utf-8")
