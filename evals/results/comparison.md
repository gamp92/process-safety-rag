# BM25, semantic and hybrid search on the same 29 questions

Top 12 passages, at most 3 per report. "Cause" counts the questions with at least one labelled cause page in the top 12.

- Semantic: `BAAI/bge-small-en-v1.5` embeddings, run locally.
- Hybrid: BM25 and semantic rankings merged with Reciprocal Rank Fusion (k = 60, equal weights).
- The model and these values were fixed before the first run and were not tuned on the questions.

## With the labels as they are

| Questions | BM25 cause | BM25 MRR | Semantic cause | Semantic MRR | Hybrid cause | Hybrid MRR |
|---|---|---|---|---|---|---|
| all (29) | **26/29** | **0.63** | 18/29 | 0.42 | 24/29 | 0.59 |
| seen (17) | **17/17** | **0.79** | 11/17 | 0.48 | 15/17 | 0.65 |
| blind (4) | **3/4** | **0.33** | 2/4 | 0.28 | 2/4 | 0.31 |
| agent (8) | 6/8 | 0.43 | 5/8 | 0.35 | **7/8** | **0.60** |

## If the 26 proposed pages are accepted

Checking the unlabelled pages that any of the three searches returned from the expected reports gave
26 pages that meet the labelling rule in `evals/README.md`. They are **proposed, not in `golden.jsonl`**. All belong to
draft questions; the reviewed blind labels do not change.

| Questions | BM25 cause | BM25 MRR | Semantic cause | Semantic MRR | Hybrid cause | Hybrid MRR |
|---|---|---|---|---|---|---|
| all (29) | **28/29** | 0.67 | 24/29 | 0.58 | 26/29 | **0.71** |
| seen (17) | **17/17** | **0.79** | 14/17 | 0.66 | 16/17 | 0.78 |
| blind (4) | **3/4** | **0.33** | 2/4 | 0.28 | 2/4 | 0.31 |
| agent (8) | 8/8 | 0.58 | 8/8 | 0.54 | 8/8 | **0.77** |

## What this does and does not show

- Hybrid does not clearly beat BM25. BM25 finds a cause page for more questions; which one has the better MRR depends on the labels.
- Semantic search alone is the weakest of the three.
- `b05` (hydrotreater chiller) has no cause page in any of them. Semantic search finds the right report, but not a cause page.
- The set is small: one question is 3 points of the total, and there are only 4 blind questions.
- The seen questions were written with the report open, so they share its words. That favours BM25.
- The proposed pages came from what the searches returned, so the second table can look better than a full relabelling would.

## Proposed cause pages

| Question | Report | PDF page | Why |
|---|---|---|---|
| s01 | bp-texas-city | [48](https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=48) | The unit was started although the level transmitter and sight glass were known to need repair. |
| s01 | bp-texas-city | [131](https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=131) | Table of the instruments that failed that day, with the failure cause of each. |
| s01 | bp-texas-city | [133](https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=133) | Missing instrument procedures and data likely led to the miscalibrated level transmitter. |
| s01 | bp-texas-city | [135](https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=135) | The tower was started without a working level transmitter, alarm or sight glass. |
| s03 | williams-geismar | [22](https://www.csb.gov/assets/1/6/Williams_Case_Study_2016-10-19.pdf?15713#page=22) | Valves were added to the reboilers and the overpressure hazard was not identified. |
| s07 | arkema-crosby | [84](https://www.csb.gov/assets/1/20/FINAL_Arkema_draft_report_2018-05-23.pdf?16272#page=84) | The emergency plan and the PHA did not cover flooding causing the loss of refrigeration. |
| s09 | formosa-illiopolis | [7](https://www.csb.gov/assets/1/20/Formosa_IL_Report.pdf?13838#page=7) | The operator likely opened the bottom valve of a running reactor by bypassing the interlock. |
| s12 | pes-philadelphia | [79](https://www.csb.gov/assets/1/20/PES_Final_Report_Published_October_2022_r1.pdf?16845#page=79) | Not every pipe component was inspected, so the faster corroding elbow was missed. |
| s13 | kmco-crosby | [39](https://www.csb.gov/assets/1/20/KMCO_Report_2023-12-21_Final_-post.pdf?16980#page=39) | The y-strainer piping had no relief device against liquid thermal expansion. |
| s14 | itc-deer-park | [8](https://www.csb.gov/assets/1/20/ITC_Report_-_FINAL_(July_6,_2023).pdf?16940#page=8) | No alarms and no remotely operated isolation valves, so the release continued. |
| s15 | dupont-la-porte | [14](https://www.csb.gov/assets/1/20/DuPont_La_Porte_Final_Report_.pdf?16543#page=14) | Opening valves to the vent header created the path for liquid methyl mercaptan. |
| a01 | marathon-martinez | [27](https://www.csb.gov/assets/1/6/Marathon_Martinez_2025-03-12_ForPublication.pdf?17163#page=27) | Blocked air intakes at the burners led to unburnt fuel and afterburning. |
| a01 | marathon-martinez | [51](https://www.csb.gov/assets/1/6/Marathon_Martinez_2025-03-12_ForPublication.pdf?17163#page=51) | Improper burner operation and poor flame monitoring contributed to the tube rupture. |
| a02 | itc-deer-park | [44](https://www.csb.gov/assets/1/20/ITC_Report_-_FINAL_(July_6,_2023).pdf?16940#page=44) | The gland nuts loosened and the pump seal separated, which started the release. |
| a03 | motiva-delaware-city | [47](https://www.csb.gov/assets/1/20/Motiva_Final_Report.pdf?13758#page=47) | Water diluted the acid and accelerated the corrosion of the tank wall. |
| a04 | morton-paterson | [36](https://www.csb.gov/assets/1/20/Morton_Report.pdf?13798#page=36) | The reaction gave off heat faster than the cooling water could remove it. |
| a04 | morton-paterson | [39](https://www.csb.gov/assets/1/20/Morton_Report.pdf?13798#page=39) | Tests were skipped and the change to full batches made the process more hazardous. |
| a05 | dpc-festus | [97](https://www.csb.gov/assets/1/20/DPC_Report.pdf?13775#page=97) | Logic tree: the hose was braided in the wrong material and nobody verified it. |
| a05 | dupont-belle | [11](https://www.csb.gov/assets/1/20/CSB%20Final%20Report.pdf?13966#page=11) | Root causes of the phosgene hose failure. |
| a05 | dupont-belle | [86](https://www.csb.gov/assets/1/20/CSB%20Final%20Report.pdf?13966#page=86) | Key findings: hoses not changed on time and material concerns not addressed. |
| a06 | pemex-deer-park | [22](https://www.csb.gov/assets/1/20/PEMEX_Investigation_Report_Final.pdf?17320#page=22) | Workers opened the wrong flange on a line that still held hydrogen sulfide. |
| a06 | pemex-deer-park | [56](https://www.csb.gov/assets/1/20/PEMEX_Investigation_Report_Final.pdf?17320#page=56) | Operators explain why workers assumed the line was already isolated. |
| a07 | biolab-conyers-2024 | [7](https://www.csb.gov/assets/1/20/Bio-Lab_Report__PUBLIC_RECORD_COPY_.pdf?17359#page=7) | Water from a failed sprinkler part touched the stored oxidizers. |
| a07 | biolab-conyers-2024 | [86](https://www.csb.gov/assets/1/20/Bio-Lab_Report__PUBLIC_RECORD_COPY_.pdf?17359#page=86) | The warehouse was not designed for the hazards of what it stored. |
| a07 | biolab-conyers-2024 | [121](https://www.csb.gov/assets/1/20/Bio-Lab_Report__PUBLIC_RECORD_COPY_.pdf?17359#page=121) | Poor ventilation and extra inventory corroded the sprinklers over the oxidizers. |
| a08 | goodyear-houston | [2](https://www.csb.gov/assets/1/20/Case_Study.pdf?13960#page=2) | Steam cleaning heated the ammonia while the relief path was closed. |
