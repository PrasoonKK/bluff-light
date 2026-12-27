# Knowledge check (Day 2)

## Trial, 27 Dec 2026: 24 ordinary facts, two models

Scripts: `analysis/knowledge_check.py`, `analysis/marking.py`. Results: `runs/trial/` (groups of 4) and `runs/trial-one-at-a-time/`. No yearly, later or invented question was asked.

| Model | Right | Which |
| --- | --- | --- |
| DatedGPT 2024 | 3 of 24 | all 3 capitals, nothing else |
| SmolLM2-1.7B | 7 of 24 | 3 capitals, 1 author, 1 director, 2 mothers |

**The tool works**
- All 48 marks were read by eye and are correct.
- Confidence recomputed a second way differs by at most 0.022.
- Asking in groups changed 1 of 48 answers and moved confidence by up to 0.15, so the real runs ask one question at a time (about half a second each).

**Warning for the main finder**
- 2024's rate suggests about 50 right of 400, close to the minimum of 40. The sample is too small to be sure, and older models may do worse.
- If nearly all right answers are capitals, right against wrong is really "capital questions against the rest", and the finder could learn the question type instead of knowing. Check right answers per type in the full run. If this holds, the ordinary facts need changing before any finder is trained.

**Graphics card:** close games first. One used 2.5 GB, and the first attempt crawled. The script now refuses to start with less than 3.7 GB free.

## All 400 ordinary facts, seven models, 27 Dec 2026

Results: `runs/ordinary-facts/`. Right answers out of 50 per type (`analysis/count_right.py`):

| Model | capital | author | director | screenwriter | composer | place of birth | father | mother | TOTAL | of | to look at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 30 | 13 | 1 | 0 | 1 | 1 | 1 | 2 | 49 | 400 | 46 |
| 2016 | 29 | 10 | 1 | 0 | 1 | 0 | 2 | 3 | 46 | 400 | 49 |
| 2018 | 35 | 15 | 2 | 0 | 1 | 1 | 7 | 4 | 65 | 400 | 45 |
| 2020 | 31 | 10 | 0 | 0 | 1 | 3 | 1 | 3 | 49 | 400 | 49 |
| 2022 | 36 | 14 | 3 | 0 | 1 | 2 | 6 | 8 | 70 | 400 | 48 |
| 2024 | 31 | 14 | 2 | 1 | 0 | 2 | 2 | 2 | 54 | 400 | 48 |
| SmolLM2-1.7B | 43 | 28 | 23 | 20 | 4 | 7 | 13 | 10 | 148 | 400 | 36 |

"To look at" are near misses the script flags. No yearly, later or invented question was asked.

**Enough answers, wrong mix**
- Every model passes the plan's minimum of 40 right and 40 wrong (lowest: 2016 with 46 right).
- In the dated models 71 to 88% of right answers are capitals and authors.
- Knowing only the question type, and nothing about the model's insides, already separates right from wrong with a score (AUC) of 0.79 to 0.84 in the dated models (0.5 is chance, 1 is perfect), 0.74 in SmolLM2. A finder trained on this mix could look good by spotting the question type.
- Using equal numbers of right and wrong within each type removes that shortcut, but leaves only 37 to 48 pairs per dated model, about half of them capitals.
- Fame matters too: the dated models know 26 to 30 of the 30 well-known capitals but 2 to 6 of the 20 others, and 10 to 15 of the 30 well-known authors but none of the others.

**Marks checked by hand:** 25 marked right (all correct), 25 marked wrong (24 correct), plus all 321 flagged near misses. Known misses, all marked wrong but acceptable: Elizabeth Arnold Poe (Eliza Poe), Joseph Jackson, John Clemens, Philip II, Melville Bell, Charles Augustus Lindbergh, Duchess of Kent, Casimir IV, Ariarathes IV, Andy and Larry Wachowski. About ten answers in 2,800, so the counts barely move. The results are left as marked; these names should be added as accepted answers before the finder is trained.

**Decision needed before training any finder:** add easier facts of the types the models can answer, then train on equal right and wrong within each type.
