# The 400 ordinary facts (Day 1, 25 Dec 2026)

File: `questions/ordinary-facts.csv`, built by `analysis/pick_ordinary_facts.py`. Source: PopQA (14,267 questions, version 098765c79ea1, authors' code repository is MIT licensed; the dataset page states no licence of its own). Used to train the main finder. No model has been asked any of these.

**Mix:** 50 each of capital, author, director, screenwriter, composer, place of birth, father, mother. 245 come from the 150 most viewed subjects of each type and 155 from the rest, so models should get some right and some wrong. The finder needs at least 40 of each; Day 2 will show whether it has them.

**A fact is kept only if**
- its subject dates from before 2012 (latest is 2011), and Wikidata shows no change from 2012 on;
- Wikidata, checked on 25 Dec 2026, still gives exactly that one answer;
- the name is clear, the answer is not inside the question, and it shares no answer with the yearly questions.

**Left out:** genre, occupation, religion, colour, country, sport, producer and "capital of" questions (vague, changeable, easily guessed or often several answers). 17 PopQA rows were removed by hand after reading the picks; reasons are in the script.

**Limits**
- "year" is when the subject began (birth, release, founding), used as the date the fact became true.
- Well-known subjects are more likely to be answered right, so right and wrong facts also differ in fame. The comparison finder (familiarity) is there to expose this.
- Some subjects appear twice (for example Elizabeth II's father and mother). Keep both on the same side when splitting for the layer choice.
- Accepted answers include very short other names from PopQA; the Day 2 hand check of 50 marks should watch for false matches.
- Wikidata changes over time, so rerunning the script later may pick slightly different facts. The saved file is the one we use.

## 175 easier facts, added 28 Dec 2026

File: `questions/ordinary-facts-extra.csv`, built by `analysis/pick_ordinary_facts.py --extra`. The next best-known 100 capitals and 75 books after the first 400, by page views and the same rules, not by what any model answered. All were read; four were swapped (North Macedonia, Commonwealth of Independent States, Hacker News, Corpus Inscriptionum Latinarum). The first 400 are unchanged.

Many of the new capitals are countries, which models may nearly all know. That adds "knew it" examples, but the number of balanced pairs is limited by the smaller side, so it must be counted after the models answer.
