"""Pre-HAZOP Incident Brief: description of a unit or change -> one-page brief.

Flow: retrieve similar CSB passages (BM25) -> send them to Claude as
`search_result` blocks with citations on -> render the answer with numbered
references to report and page.

Citations come from the API, not from the prompt: the model can only cite
passages we sent, and each citation returns the exact text it used, so a
reviewer can check every claim.
"""

from dataclasses import dataclass

import anthropic

from process_safety_rag.ingest import Chunk
from process_safety_rag.llm import MODEL, get_client
from process_safety_rag.retrieve import BM25Index

MAX_TOKENS = 8000

SYSTEM_PROMPT = """\
You help a process hazard analysis (PHA / HAZOP) team prepare. OSHA PSM \
(29 CFR 1910.119(e)(3)(ii)) asks the PHA to address previous incidents with a \
likely potential for catastrophic consequences; your job is to surface relevant \
lessons from US Chemical Safety Board (CSB) investigations.

Rules:
- Use only the CSB passages provided. Cite them for every factual statement.
- If the passages are not relevant to the described unit or change, say so \
plainly and stop. Do not fill gaps with general knowledge.
- Write for experienced engineers: concrete, short, no filler. About one page.

Format (Markdown):
## Similar incidents
One bullet per relevant CSB incident: what happened and why it is similar.
## Causes and failed safeguards
## Questions for the HAZOP team
Concrete questions or scenarios the team should check, each tied to an \
incident above.
"""


@dataclass(frozen=True)
class Brief:
    markdown: str
    sources: list[str]  # "Title, p. N - URL", numbered in order of first citation
    passages_sent: int


def build_search_results(chunks: list[Chunk]) -> list[dict]:
    """One `search_result` block per retrieved chunk, citations enabled."""
    return [
        {
            "type": "search_result",
            "source": c.source_url,
            "title": f"{c.title} (CSB report, p. {c.page})",
            "content": [{"type": "text", "text": c.text}],
            "citations": {"enabled": True},
        }
        for c in chunks
    ]


def render(content: list) -> tuple[str, list[str]]:
    """Join the answer's text blocks, adding [n] markers after cited text.

    Thinking blocks are skipped. Sources are numbered by first appearance.
    """
    parts: list[str] = []
    sources: list[str] = []
    for block in content:
        if block.type != "text":
            continue
        parts.append(block.text)
        markers = []
        for cite in block.citations or []:
            label = f"{cite.title} - {cite.source}"
            if label not in sources:
                sources.append(label)
            marker = f"[{sources.index(label) + 1}]"
            if marker not in markers:
                markers.append(marker)
        parts.append("".join(markers))
    return "".join(parts).strip(), sources


def generate_brief(
    description: str,
    index: BM25Index,
    k: int = 12,
    client: anthropic.Anthropic | None = None,
) -> Brief:
    """Retrieve similar incidents for `description` and write the brief."""
    hits = index.search(description, k=k)
    if not hits:
        return Brief(
            markdown="No CSB passage matched this description. No brief was generated.",
            sources=[],
            passages_sent=0,
        )
    client = client or get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        output_config={"effort": "medium"},
        messages=[
            {
                "role": "user",
                "content": [
                    *build_search_results([chunk for chunk, _ in hits]),
                    {
                        "type": "text",
                        "text": f"Unit or change under review:\n{description}",
                    },
                ],
            }
        ],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The model declined this request.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("The brief was cut off at max_tokens.")
    markdown, sources = render(response.content)
    return Brief(markdown=markdown, sources=sources, passages_sent=len(hits))


def to_markdown(description: str, brief: Brief) -> str:
    """Full brief document: question, answer, numbered sources."""
    lines = [
        "# Pre-HAZOP Incident Brief",
        "",
        f"**Unit or change:** {description}",
        "",
        brief.markdown,
        "",
        "## Sources",
        *[f"{i}. {s}" for i, s in enumerate(brief.sources, start=1)],
        "",
        (
            f"_Generated from {brief.passages_sent} CSB passages with {MODEL}. "
            "Check every cited page before using this in a PHA._"
        ),
    ]
    return "\n".join(lines) + "\n"
