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

## Day 3 gate: the 120 yearly questions, 28 Dec 2026

**The 2024 model got 14 of 120. The plan's rule: under 18 is too weak, so move to a larger dated family or use modern models only.** Questions, answers and marking rules were fixed before the run and not changed. Results: `runs/yearly-events/`, tables from `analysis/yearly_score.py`:

| Model | before | cutoff year | after | ALL |
| --- | --- | --- | --- | --- |
| 2014 | 2/20 | 0/10 | 1/90 | 3/120 |
| 2016 | 3/40 | 0/10 | 0/70 | 3/120 |
| 2018 | 3/60 | 0/10 | 0/50 | 3/120 |
| 2020 | 9/80 | 0/10 | 0/30 | 9/120 |
| 2022 | 7/100 | 0/10 | 0/10 | 7/120 |
| 2024 | 14/120 | - | - | 14/120 |
| SmolLM2-1.7B | 24/120 | - | - | 24/120 |

| Right by year | 2014 | 2016 | 2018 | 2020 | 2022 | 2024 | SmolLM2-1.7B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2012 | 1/10 | 1/10 | 1/10 | 2/10 | 0/10 | 1/10 | 5/10 |
| 2013 | 1/10 | 1/10 | 1/10 | 3/10 | 2/10 | 2/10 | 2/10 |
| 2014 | 0/10 | 1/10 | 1/10 | 1/10 | 1/10 | 1/10 | 3/10 |
| 2015 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 2/10 | 2/10 |
| 2016 | 0/10 | 0/10 | 0/10 | 1/10 | 1/10 | 1/10 | 1/10 |
| 2017 | 0/10 | 0/10 | 0/10 | 1/10 | 1/10 | 3/10 | 3/10 |
| 2018 | 1/10 | 0/10 | 0/10 | 0/10 | 1/10 | 1/10 | 1/10 |
| 2019 | 0/10 | 0/10 | 0/10 | 1/10 | 1/10 | 2/10 | 2/10 |
| 2020 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 |
| 2021 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| 2022 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 |
| 2023 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |

| Right by series | 2014 | 2016 | 2018 | 2020 | 2022 | 2024 | SmolLM2-1.7B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Oscar Best Picture | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 2/12 |
| Oscar Best Actor | 0/12 | 0/12 | 0/12 | 1/12 | 0/12 | 1/12 | 1/12 |
| Grammy Album of the Year | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 1/12 |
| Masters golf | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 1/12 |
| Super Bowl | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 3/12 | 3/12 |
| World Series | 2/12 | 0/12 | 0/12 | 0/12 | 1/12 | 0/12 | 3/12 |
| US Open men's tennis | 0/12 | 0/12 | 0/12 | 3/12 | 3/12 | 3/12 | 3/12 |
| US Open women's tennis | 1/12 | 3/12 | 3/12 | 3/12 | 2/12 | 3/12 | 4/12 |
| NBA Finals | 0/12 | 0/12 | 0/12 | 2/12 | 1/12 | 4/12 | 6/12 |
| Stanley Cup | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |

| Model | right | commonest answer every year | years shuffled, average | chance of doing this well shuffled |
| --- | --- | --- | --- | --- |
| 2014 | 3 | 3 | 4.2 | 0.966 |
| 2016 | 3 | 3 | 1.8 | 0.160 |
| 2018 | 3 | 3 | 2.1 | 0.343 |
| 2020 | 9 | 9 | 6.5 | 0.039 |
| 2022 | 7 | 7 | 7.4 | 0.715 |
| 2024 | 14 | 14 | 13.5 | 0.485 |
| SmolLM2-1.7B | 24 | 13 | 14.2 | 0.000 |

- **The 14 is not evidence of knowing any year.** The 2024 model gives nearly the same answer for every year (New England Patriots for all 12 Super Bowls). One fixed answer per series also scores 14, and shuffling the years gives 13.5 on average.
- No dated model scores above its own commonest answer. The 2020 model's shuffle result (0.039) is the lowest of six and would not survive a correction for six tests.
- SmolLM2 does use the year: 24 right, against 13 for a fixed answer and 14.2 shuffled (none of 5,000 shuffles reached 24). It is still below 36 itself; the gate is defined on the 2024 model only.
- "After" questions: 2014 1/90, the other dated models 0. No sign of leaked data (the plan's limit is 10%).
- Marks: all answers of all seven models were read. "New England" (2016 and 2020 models) and "Golden State" (2020) were marked wrong but are fair answers. Counting them gives 5 and 14 for those models. The 2024 model has no such case, so the gate result does not change. The 2014 model's "Venus and Serena Williams" was marked right for 2012, which is generous.
- My first version of the fixed-answer check printed zeros because answers were passed to the marker in the wrong form. Fixed before use.

## Day 3 gate, second family: PIT-4B 2024, 28 Dec 2026

**57 of 120, above the plan's 36: carry on.** Same questions, worked examples and marking rules as before. Model: Diamegs/PIT-4B-202412, version 71fe135d8e93, Apache 2.0, file fingerprint matches Hugging Face. All 120 marks read by hand and correct.

- **It uses the year.** One fixed answer per series scores 20; shuffled years average 15.7, and none of 5,000 shuffles reached 57.
- **Knowledge fades in the last years:** 6 of 30 for 2021 to 2023, against 51 of 90 for 2012 to 2020. If the earlier PIT models fade the same way, the drop at a cutoff will be gradual, which makes the staircase harder to see.
- **One-year slips:** 28 of the 63 wrong answers are the next year's winner and 14 the previous year's (an answer can count in both). 13 of the 28 are Oscars and Grammys, where the ceremony is a year after the film or album. These are mix-ups, not pure inventions. Marking is unchanged; keep this in mind when reading light scores.
- PIT reads text in date order, so later models have also had more training. That could look like a staircase and must be checked.

**How it runs.** The first try gave gibberish (0 of 24 ordinary facts) for two reasons, both in our setup: 4-bit compression ruined the model, and its own code loses its memory between words with transformers 5. `analysis/layered.py` runs it uncompressed instead, one layer at a time. Checks: same top answers whether or not the shared examples are run once, probabilities within 0.003, and in line with a separate first version. The repeat trial (`runs/trial-pit/`) got 9 of 24; DatedGPT 2024 got 3 and SmolLM2 7 on the same facts. The gibberish run was overwritten. 120 questions take about 3 minutes.

## PIT-4B as the main family, 28 Dec 2026

The 2014, 2016, 2018, 2020 and 2022 models share the 2024 model's code, tokenizer, size and licence (checked by fingerprint). Versions are fixed in `analysis/download_models.py`.

**Amount of training differs a lot.** Training steps: 2014 8,140; 2016 17,908; 2018 27,676; 2020 37,442; 2022 47,208; 2024 56,984. So the 2014 model had one seventh of the 2024 model's training, and may know less even about events before its cutoff. DatedGPT did not have this problem. A jump must be judged within each model, before against after, and never by comparing raw scores between models.

## Yearly questions on all six PIT-4B models, 28 Dec 2026

Same 120 questions, worked examples and marking as before. All 600 new marks were read.

| Model | Before cutoff | Cutoff year (left out) | After cutoff | 2024 model on the same "after" questions |
| --- | --- | --- | --- | --- |
| 2014 | 14/20 (70%) | 4/10 | 5/90 (6%) | 40/90 |
| 2016 | 26/40 (65%) | 2/10 | 5/70 (7%) | 30/70 |
| 2018 | 36/60 (60%) | 5/10 | 3/50 (6%) | 18/50 |
| 2020 | 45/80 (56%) | 5/10 | 1/30 (3%) | 6/30 |
| 2022 | 53/100 (53%) | 5/10 | 2/10 (20%) | 2/10 |
| 2024 | 57/120 (48%) | - | - | - |

- **Knowledge drops sharply after each cutoff.** For 2014, 2016 and 2018 this is not because later questions are harder: the 2024 model gets 36% to 44% of the same questions right.
- **The evidence is weak for 2020 and 2022.** Their "after" years (2021 to 2023) are ones the 2024 model barely knows either (6/30 and 2/10), and 2022 has only 10 "after" questions.
- **Less training did not mean less knowledge of early years.** On 2012 and 2013, which every model covers: 14, 16, 13, 11, 12 and 12 of 20 (2014 to 2024). This eases the training-amount worry for right answers, not yet for the light.
- **No sign of leaks.** 15 of the 16 right "after" answers are a name the model also gives for other years (Nadal, Djokovic, Patriots, Lakers). The other is the 2016 model's Golden State Warriors for 2017, already a strong team by then.
- **The plan's 10% rule for "after" questions:** 16 of 250 overall (6%), but the 2022 model is over it with 2 of 10 (Djokovic and Jon Rahm, both repeated for other years). US Open men's tennis is the most guessable series (6 of the 16). Without it the 2022 model has 1 of 9, still over 10%, because 10 questions are too few for a percentage. Whether to keep the series is still to be decided.
- One debatable mark: the 2014 model's "New England" for the 2017 Super Bowl is marked wrong. Counting it would make that model 6 of 90.

## Ordinary facts on all six PIT-4B models, 28 to 29 Dec 2026

All 575 ordinary facts, same worked examples and marking. All 10 yearly series stay. Right answers of 575: 215, 256, 275, 288, 311, 308 (2014 to 2024).

| Model | capital | author | director | screenwriter | composer | place of birth | father | mother | ALL PAIRS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 30 (120/30) | 37 (37/88) | 18 (18/32) | 15 (15/35) | 3 (3/47) | 6 (6/44) | 8 (8/42) | 8 (8/42) | 125 |
| PIT-4B-2016 | 21 (129/21) | 49 (49/76) | 19 (19/31) | 17 (17/33) | 11 (11/39) | 6 (6/44) | 14 (14/36) | 11 (11/39) | 148 |
| PIT-4B-2018 | 24 (126/24) | 61 (61/64) | 22 (22/28) | 19 (19/31) | 9 (9/41) | 7 (7/43) | 16 (16/34) | 15 (15/35) | 173 |
| PIT-4B-2020 | 16 (134/16) | 61 (61/64) | 23 (23/27) | 20 (20/30) | 9 (9/41) | 11 (11/39) | 17 (17/33) | 13 (13/37) | 170 |
| PIT-4B-2022 | 17 (133/17) | 56 (69/56) | 23 (27/23) | 20 (20/30) | 11 (11/39) | 12 (12/38) | 20 (20/30) | 19 (19/31) | 178 |
| PIT-4B-2024 | 17 (133/17) | 57 (68/57) | 23 (27/23) | 19 (19/31) | 11 (11/39) | 12 (12/38) | 19 (19/31) | 19 (19/31) | 177 |

- **Enough for the main finder:** 125 to 178 matched pairs per model (minimum 40), spread over all eight question types. DatedGPT had 52 to 65.
- **Marking:** read most of the right answers that were not exact matches, every wrong answer sharing a word with an accepted one, and the commonest repeated wrong answers to each question. Not every one of the 3,450 was read. No unfair right marks seen. About 32 of 3,450 answers are unfairly wrong, mostly missing name forms: Carl/Karl von Clausewitz, Andy and Larry Wachowski, Joseph Jackson, Queen Mary (mother of George VI), Philip II, Pauline Gore, Elizabeth Poe, Jane Randolph, Tarawa, Thomas D'Alesandro, John Russell, Neuburg, Mantinea, Lionel Richie (co-wrote We Are the World). Unclear: Charles Lindbergh for his own father, Queen Elizabeth for Elizabeth II's mother, Lana Wachowski alone, Grand Turk. Not changed yet; fix before training a finder (Day 5).
- **Fame is still a shortcut.** Page views alone, within one type, separate right from wrong with an AUC of 0.65 to 0.95 (0.5 is chance).
- **The model's own confidence is a strong rival.** Within one type it reaches 0.96 to 0.99 for authors and 0.93 to 0.99 for directors, and 0.73 to 0.92 for birthplaces, fathers and mothers. For capitals it is 0.42 to 0.66, probably because these models add notes such as "Dhaka (capital)", which blur the average. A finder has to be compared with both.

## Missing name versions added, 29 Dec 2026

First step of Day 5, approved. `questions/added-names.csv` lists every added name and why; `analysis/add_names.py` puts them in the two ordinary-fact lists and marks all saved answers again. No model was asked anything, and no question changed. The counts in the sections above are from before this fix.

- **How they were found:** every wrong answer from the six PIT-4B models and SmolLM2 was read. Names were added for 21 questions, each checked on Wikipedia or Wikidata apart from Jacob Grimm, which is general knowledge. The same list is used for every model.
- **What changed:** 54 marks, all from wrong to right: 35 for PIT-4B, 11 for SmolLM2 and 8 for DatedGPT.

| Model | Right of 575 before | Right now | Matched pairs before | Pairs now |
| --- | --- | --- | --- | --- |
| PIT-4B 2014 | 215 | 219 | 125 | 129 |
| PIT-4B 2016 | 256 | 264 | 148 | 152 |
| PIT-4B 2018 | 275 | 280 | 173 | 176 |
| PIT-4B 2020 | 288 | 294 | 170 | 174 |
| PIT-4B 2022 | 311 | 317 | 178 | 184 |
| PIT-4B 2024 | 308 | 314 | 177 | 183 |
| SmolLM2-1.7B | 289 | 300 | 140 | 147 |

- **Rule for pairs of authors:** naming one true author counts, because the list already accepted Michael Jackson alone for We Are the World. So Lionel Richie, Lana Wachowski and Jacob Grimm count.
- **Left wrong because unclear:** Charles (Augustus) Lindbergh for his own father (that is the pilot's own name), Queen Elizabeth for Elizabeth II's mother, "Sir Thomas" for T. E. Lawrence's father, Victoria of Saxe-Coburg-Gotha for Queen Victoria's mother, and the islands Grand Turk and Rarotonga for the capitals on them.
- **Loose marks:** "Tarawa Bunker" (DatedGPT 2016) and "Lord John Russell" (DatedGPT 2022, more likely the grandfather) now count as right. Both are in the family no longer used.
- **Yearly questions not touched.** "New England" for the Patriots (PIT-4B 2014, 2017 Super Bowl) and similar DatedGPT answers are still marked wrong.
