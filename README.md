# Cited By

A higher-or-lower game about researchers. Each card shows a researcher's topic tags and five most-cited papers; you guess whether the next one has more or fewer citations (or a higher or lower h-index).

- `index.html` – the whole game (no build step).
- `famous.json` – daily challenge and Easy / Medium / Hard decks (with Wikimedia Commons portraits): people on Wikidata with an ORCID, ranked by how many Wikipedia languages cover them (≥25, 10–24, 6–9), matched to OpenAlex.
- `pool.json` – Expert deck snapshot: random OpenAlex researchers with ORCID. On a normal website Expert mode pulls live from OpenAlex instead and uses this only as a fallback.
- `scripts/` – the scripts that rebuild both files. `.github/workflows/refresh.yml` reruns them every Monday.

Data: [OpenAlex](https://openalex.org) (CC0) and [Wikidata](https://www.wikidata.org) (CC0).
