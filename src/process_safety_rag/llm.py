from functools import cache

import anthropic

MODEL = "claude-haiku-5-5"


@cache
def get_client() -> anthropic.Anthropic:
    """One shared client per process; it reads ANTHROPIC_API_KEY from the environment."""
    return anthropic.Anthropic()


def ask(question: str) -> str:
    response = get_client().messages.create(
        model=MODEL, max_tokens=100, messages=[{"role": "user", "content": question}]
    )
    # Thinking is on by default for this model, so content[0] may be a thinking block.
    return "".join(block.text for block in response.content if block.type == "text")
