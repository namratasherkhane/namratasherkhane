from typing import List, Dict
from .instructions import build_system_prompt, platform_style_guides


def build_messages(platform: str, request: str, contexts: List[str]) -> List[Dict[str, str]]:
    system = build_system_prompt()
    style_guides = "\n".join(platform_style_guides())
    context_block = "\n---\n".join(contexts) if contexts else "(no additional context)"

    user_prompt = f"""
    Platform: {platform}
    Request: {request}
    Style guides:\n{style_guides}
    Context:\n{context_block}

    Produce: a draft post plus 2 variants. Include a one-line rationale up top and a 3-bullet checklist for compliance.
    """.strip()

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user_prompt},
    ]
