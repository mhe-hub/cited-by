# Cited By

A higher-or-lower game about researchers. Each card shows a researcher's topic tags and five most-cited papers; you guess whether the next one has more or fewer citations (or a higher or lower h-index).

- `index.html` – the whole game (no build step).
- `famous.json` – daily challenge and Easy / Medium / Hard decks (with Wikimedia Commons portraits): people on Wikidata with an ORCID, ranked by how many Wikipedia languages cover them (≥25, 10–24, 6–9), matched to OpenAlex.
- `pool.json` – Expert deck snapshot: random OpenAlex researchers with ORCID. On a normal website Expert mode pulls live from OpenAlex instead and uses this only as a fallback.
- `scripts/` – the scripts that rebuild both files. `.github/workflows/refresh.yml` reruns them every Monday.

Data: [OpenAlex](https://openalex.org) (CC0) and [Wikidata](https://www.wikidata.org) (CC0).
- `inst/` – institution decks: `I94624287.json` (University of Twente, current affiliation, 1,000+ citations) and `htsr.json` (the HTSR department staff list, matched to OpenAlex by `scripts/htsr.py`). On the hosted site any other institution can be searched live.
- `inst/topics.json` – topic names, subfields and keywords used by the topic search (built by `scripts/topics.py`, which also adds each researcher's top 10 topics to every deck).

## Daily leaderboard

Scores for the daily go to a free Supabase project (URL and publishable key in `index.html`, `const LB`). The table and functions are in `scripts/leaderboard.sql`. Leave `LB.url` empty to turn the board off.
