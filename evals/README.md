# Golden set

`golden.jsonl` holds the questions `psr eval` scores retrieval against. One JSON object per line:

```json
{"id": "s01", "written": "seen", "description": "...",
 "expected": [{"report_id": "bp-texas-city", "pages": [17, 21, ...], "cause_pages": [23, 24, ...]}],
 "labels": "draft"}
```

- `written`: `seen` (written with the report open), `blind` (written from memory by the author, without the report)
  or `agent` (written by an AI agent that saw only the equipment name; it may know public accidents from training).
- `pages` and `cause_pages` are PDF page numbers (the viewer's page, not the number printed on the page).
- `labels`: `draft` until a process engineer has checked them, then `reviewed`.

## Labelling rule

Decided on 23 Dec 2026. Apply it to the **whole report**, never to what the retriever returned:
labelling from retrieved pages only would inflate the score.

**Relevant page** (`pages`): a page that describes the equipment, operation or event in the
description. In practice: every page that matches the question's scenario keywords (listed in
`labels.md`), minus the table of contents, acronym list and recommendation listings, plus every
cause page.

**Cause page** (`cause_pages`): a page that says why this incident happened, for an aspect the
description names. Two kinds count:

1. The physical mechanism (sulfidation thinning, liquid thermal expansion, HTHA, pitting corrosion…).
2. An organisational decision or gap that the report names as a cause or a contributing factor
   (a rejected inspection, a missed MOC, a PHA that did not identify the hazard…).

Not a cause page: general background or definitions, industry literature and other incidents,
recommendations, lessons learned, post-incident changes, and pages that only describe consequences.

Every cause page and a short quote that justifies it are in `labels.md`.

## Questions with no match

`no_match.jsonl` holds questions for which none of the 50 reports describes a similar incident.
They are not scored by `psr eval`; they are kept to test later that the brief says it found nothing
instead of forcing a weak match.
