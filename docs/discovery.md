# Discovery: Pre-HAZOP Incident Brief

_One page. Week 1, December 2026. Built from public sources only: no user interviews yet, so every claim about users below is a hypothesis to test._

## The problem, in one sentence

Before a hazard review, the team must look for past incidents that could repeat in their unit, and twenty-plus years of the best public evidence sits in long PDF reports that nobody has time to read.

## Why it matters: the requirement is written into US law

| Source | What it requires |
|---|---|
| OSHA Process Safety Management, [29 CFR 1910.119(e)(3)(ii)](https://www.govinfo.gov/content/pkg/CFR-2002-title29-vol5/html/CFR-2002-title29-vol5-sec1910-119.htm) | The process hazard analysis (PHA) must address "the identification of any previous incident which had a likely potential for catastrophic consequences in the workplace". |
| OSHA PSM, [1910.119(e)(6)](https://www.law.cornell.edu/cfr/text/29/1910.119) | The PHA is updated and revalidated at least every five years, so this is recurring work, not a one-off. |
| EPA Risk Management Program, [40 CFR 68.67(c)(2)](https://www.law.cornell.edu/cfr/text/40/68.67) | Same wording for facilities under the EPA rule: "the identification of any previous incident which had a likely potential for catastrophic consequences". |

The rule says *identify* previous incidents. It does not say where to look. In practice (inference, not verified with users) teams rely on their own site history and the memory of the people in the room.

## Evidence that missing past incidents costs lives

The CSB has documented cases where the warning was already on record:

- **BP Texas City, 2005 (15 deaths).** The CSB's [preliminary findings](https://www.csb.gov/csb-issues-preliminary-findings-in-bp-texas-city-refinery-accident-investigators-present-data-in-public-meeting/) report four earlier serious releases of flammable material from the same blowdown drum and stack, and abnormal startups of the same tower that "were not investigated by BP".
- **BP Amoco Polymers, Augusta, 2001.** The [CSB report](https://www.csb.gov/assets/1/20/bp_investigation_report.pdf) notes a 1993 overfill of the same polymer catch tank, and that the 1999 hazard review still did not identify how the tank could overfill; incidents "tended to be treated as isolated events" (section 4.4 and executive summary).

## The data

- The [US Chemical Safety Board](https://www.csb.gov/investigations/completed-investigations/?Type=2) lists 134 completed investigations (counted 14 Dec 2026). Each final report has a timeline, causes, failed safeguards and recommendations.
- **We use 50 of them** ([`data/reports.csv`](../data/reports.csv)). Left out: about 20 entries with no full report (only a short safety bulletin or a general study), and investigations outside the process industries (a university lab, a propane leak in a shop, a hydroelectric tunnel). 50 is enough to test the whole chain in week 1, and it downloads and processes in minutes. Adding reports means adding rows to the CSV; week 2's evals will show whether more coverage is worth it.
- The reports are US federal government work, published free. This project is not affiliated with the CSB and links every citation back to the original PDF.

## User and job (hypotheses, to validate by interview in project 2)

- **Who:** the PHA/HAZOP facilitator or process safety engineer preparing a review, and the team in the room.
- **Job to be done:** "Before Tuesday's HAZOP of the hydrotreater, show me the public incidents that look like this unit or this change, why they happened, and which safeguards failed, with the page so I can check it."
- **Today's workaround (assumed):** memory, site incident database, an occasional web search. Nothing covers the CSB corpus by equipment or scenario.

## What we build (scope for 3 weeks)

**Input:** a short description of a unit, piece of equipment or change (for example "adding a bypass around the level control valve on the raffinate splitter").
**Output:** a one-page brief: similar CSB incidents, causes and failed safeguards, and questions for the HAZOP team. Every statement cites a CSB report and page.

**Not in scope:** replacing the PHA, judging risk, company-internal incident data, regulatory advice.

## How we will know it works

| Metric | Target (week 2) |
|---|---|
| Relevant incident in the top 12 retrieved passages (recall@12) on a golden set of ~30 descriptions | measured, then improved |
| Statements in the brief supported by the cited passage (faithfulness) | ≥ 90% |
| Brief says "no relevant evidence" when there is none | 100% on out-of-scope descriptions |
| Cost and time per brief | reported per query |

## Risks

- **Wrong or invented lesson** → only cite passages sent to the model (API citations); refuse without evidence; human checks every cited page.
- **Old reports, changed practice** → show the report date with every incident.
- **Keyword search misses synonyms** ("knockout pot" vs "blowdown drum") → baseline first, then measure embeddings in week 2.
