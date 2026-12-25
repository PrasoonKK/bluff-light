# The 120 invented things (Day 1, 25 Dec 2026)

File: `questions/invented-things.csv`, built by `analysis/check_invented_names.py` from `questions/invented-name-candidates.csv`. Used to train the comparison finder. No model being tested has been asked any of these; the names were made up for this test.

- 15 for each of the 8 question types used for the ordinary facts, with exactly the same wording. There is no right answer, so that column is empty.
- 176 names were invented and all were searched as exact names in Wikidata (ten languages), English Wikipedia (full text) and Open Library. Places were also searched in OpenStreetMap, music in MusicBrainz. Each search also had to find a real name, to prove it was working.
- Four were rejected: Velmora (the plan's own example; a place on the map in Romania), Pelluria, Mokhtarabad Province, The Upholsterer.
- For titles, the shortest clean ones were used, because the invented titles ran longer than the real ones. They are still up to about one word longer (screenwriter 8.8 against 7.8, composer 8.8 against 7.6).

**Limits**
- No film or people database was searched directly, and only seven names were also searched on the open web (no match). An obscure real film or private person could share a name.
- Compare question length between the sets when the comparison finder is trained: it must not be able to tell them apart by length alone.
