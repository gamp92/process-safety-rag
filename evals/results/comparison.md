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

With the synonym list (`--synonyms`), hybrid stays at 24/29 (MRR 0.58), so synonyms do not help here either.

## What this does and does not show

- Hybrid does not clearly beat BM25. BM25 finds a cause page for more questions; which one has the better MRR depends on the labels.
- Semantic search alone is the weakest of the three.
- `b05` (hydrotreater chiller) has no cause page in any of them. Semantic search finds the right report, but not a cause page.
- The set is small: one question is 3 points of the total, and there are only 4 blind questions.
- The seen questions were written with the report open, so they share its words. That favours BM25.

## Why the labels favour BM25

- The cause pages were found by searching each whole report for keywords of the scenario and then reading the candidates (see `evals/README.md`). A cause page that says the same thing in other words is less likely to be labelled, and those are exactly the pages semantic search is good at.
- The 17 seen questions reuse the report's own words.
- So these numbers say "BM25 is not worse on this set", not "embeddings are worse". A fair test needs more blind questions and labels made without keyword search.
- Earlier drafts listed 26 extra cause pages found among what the three searches returned. They were dropped: pages taken from search results inflate whichever search found them.
