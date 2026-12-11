import anthropic

MODEL = "claude-haiku-5-5"


def ask(question: str) -> str:
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL, max_tokens=100, messages=[{"role": "user", "content": question}]
    )
    return response.content[0].text
