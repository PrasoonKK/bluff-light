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

## The 175 easier facts, seven models, 28 Dec 2026

Results: `runs/ordinary-facts-extra/`. Dated models got 90 to 99 of 175 right (82 to 92 of 100 capitals, 6 to 8 of 75 books); SmolLM2 got 141. Matched pairs over all 575 facts (`analysis/count_pairs.py`):

Pairs (right/wrong in brackets)

| Model | capital | author | director | screenwriter | composer | place of birth | father | mother | ALL PAIRS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 38 (112/38) | 21 (21/104) | 1 (1/49) | 0 (0/50) | 1 (1/49) | 1 (1/49) | 1 (1/49) | 2 (2/48) | 65 |
| 2016 | 36 (114/36) | 16 (16/109) | 1 (1/49) | 0 (0/50) | 1 (1/49) | 0 (0/50) | 2 (2/48) | 3 (3/47) | 59 |
| 2018 | 28 (122/28) | 22 (22/103) | 2 (2/48) | 0 (0/50) | 1 (1/49) | 1 (1/49) | 7 (7/43) | 4 (4/46) | 65 |
| 2020 | 27 (123/27) | 17 (17/108) | 0 (0/50) | 0 (0/50) | 1 (1/49) | 3 (3/47) | 1 (1/49) | 3 (3/47) | 52 |
| 2022 | 23 (127/23) | 21 (21/104) | 3 (3/47) | 0 (0/50) | 1 (1/49) | 2 (2/48) | 6 (6/44) | 8 (8/42) | 64 |
| 2024 | 34 (116/34) | 22 (22/103) | 2 (2/48) | 1 (1/49) | 0 (0/50) | 2 (2/48) | 2 (2/48) | 2 (2/48) | 65 |
| SmolLM2-1.7B | 9 (141/9) | 54 (71/54) | 23 (23/27) | 20 (20/30) | 4 (4/46) | 7 (7/43) | 13 (13/37) | 10 (10/40) | 140 |

- Every model now has at least 52 pairs matched within question type, above the plan's 40. Before, three of the six dated models were under 40 by this count and the lowest had 37. The gain was smaller than the doubling expected: the new capitals were nearly all known and the new books nearly all unknown.
- **Fame is still a strong shortcut.** Within one question type, Wikipedia page views alone separate right from wrong with an AUC of 0.80 to 0.93 for capitals and 0.81 to 0.85 for authors in the dated models. Matching by type does not remove this.
- So any finder must be compared with page views alone and with the comparison finder, not only with chance. Pairing facts of similar fame would help but leaves fewer pairs.
- Marks: all wrong answers and all right answers longer than the key were read. Debatable, left as marked: "Tarawa" for South Tarawa, "Grand Turk" for Cockburn Town (it is on that island), "Jacob Grimm" for the Brothers Grimm.
