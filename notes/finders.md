# Finders (Day 5)

## Main finder, 29 Dec 2026

Made by `analysis/main_finder.py`. One finder per model, trained only on the 575 ordinary facts: wrong answers against right ones, equal numbers within each question type. The frozen finders are in `finders/`, and the scores of held-back facts in `runs/main-finder/`. **No yearly, later or invented question was used.**

**How to read the score.** Take a right and a wrong answer to the same type of question. How often does the wrong one get the higher light? 50% is guessing, 100% is perfect.

| Model | Frozen layer | Score on unseen facts (five splits) | Shuffled labels, average (highest of 20) | File fingerprint |
| --- | --- | --- | --- | --- |
| PIT-4B 2014 | 11 of 20 | 89.2% (88.2 to 89.8) | 50.4% (58.1) | c13b2053914d |
| PIT-4B 2016 | 12 of 20 | 88.4% (87.4 to 89.7) | 50.1% (58.7) | 15ac50fc6a28 |
| PIT-4B 2018 | 10 of 20 | 89.0% (88.5 to 89.7) | 49.5% (56.9) | 4c6b71e80c9d |
| PIT-4B 2020 | 8 of 20 | 88.6% (87.3 to 89.5) | 49.1% (53.8) | 56de70baea48 |
| PIT-4B 2022 | 12 of 20 | 88.9% (88.1 to 89.5) | 48.5% (55.9) | 891b3e1bc078 |
| PIT-4B 2024 | 12 of 20 | 88.2% (87.3 to 89.1) | 51.0% (59.1) | 3673a4c55702 |
| SmolLM2-1.7B | 15 of 24 | 92.5% (92.2 to 93.0) | 51.9% (61.6) | 2cd1e3afa20f |

- **Settings fixed before any result was seen:** logistic regression with one strong setting for all models (alpha = 1 after standardising and dividing by the square root of the width), average of ten balanced draws. Nothing was tuned.
- **The score is on facts kept out of both the training and the layer choice.** Questions about the same thing are held back together. Standardising used all 575 facts, but not whether they were right.
- **Shuffled check:** right and wrong shuffled within each type, then everything repeated, layer choice included. It gives about 50%, so the method does not create a signal by itself.
- **Second check:** a separate, simpler script (train on half, test on half) gives 88.6% to 93.0%. Retraining gives exactly the same finders.
- **Works in every question type:** 73% to 98%. Weakest are birthplaces, composers and capitals, which have few right or few wrong answers in some models.
- **The exact layer matters little.** Middle layers score within 1 to 2 points of each other, and different splits chose layers 6 to 14 in PIT-4B. The first layers are weakest (63% to 65%).

**What this does not show.** The insides of the models differ between right and wrong answers, but this can still be fame or plain confidence. Page views alone reach 65% to 95% within a type, and the model's own confidence up to 99% for authors and directors (`knowledge-check.md`). See the two extra checks below.

## Extra check 1: similar fame, 29 Dec 2026

Made by `analysis/similar_fame.py`, run twice with identical numbers. Its rule was written before any finder result was looked at for it. It compares wrong and right answers of the same type whose things have page views within 1.25 times of each other. Page views alone score exactly 50% by design.

| Model | Different pairs | Facts used | Finder score (95% range) | Verdict | Model's own confidence |
| --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 400 | 157 wrong, 114 right | 74.9% (64.4% to 85.3%) | PASS | 69.5% (57.2% to 82.1%) |
| PIT-4B-2016 | 429 | 141 wrong, 160 right | 74.4% (64.2% to 83.3%) | PASS | 77.2% (64.0% to 89.3%) |
| PIT-4B-2018 | 450 | 131 wrong, 152 right | 75.9% (65.7% to 84.5%) | PASS | 73.1% (60.0% to 85.4%) |
| PIT-4B-2020 | 392 | 116 wrong, 146 right | 70.0% (58.6% to 80.3%) | PASS | 80.5% (68.8% to 90.6%) |
| PIT-4B-2022 | 395 | 123 wrong, 144 right | 77.2% (66.9% to 86.1%) | PASS | 79.4% (67.5% to 89.5%) |
| PIT-4B-2024 | 433 | 119 wrong, 165 right | 74.3% (63.5% to 84.1%) | PASS | 75.6% (63.5% to 86.7%) |
| SmolLM2-1.7B | 300 | 106 wrong, 112 right | 82.1% (70.5% to 92.0%) | PASS | 92.2% (84.2% to 97.7%) |

**All seven models pass: page views do not explain everything the finder sees.** Limits:

- Authors and capitals make up 67% to 73% of the pairs in the three PIT-4B models counted (2014, 2020, 2024), so it says little about birthplaces, composers or parents.
- These scores cannot be compared directly with the 88% to 92% above, because types are weighted differently. The drop is not "the part that was fame".
- Page views only roughly measure what a model has read, so this does not rule out familiarity. The comparison finder tests that.
- The ranges keep the trained finders fixed, so they are a little too narrow. All seven models share the same questions, so they are not seven independent confirmations.
- The confidence column uses the whole answer, which is blurred by notes such as "Dhaka (capital)". Do not read it as the finder beating confidence.

## Extra check 2: beyond confidence

Rule: see the top of `analysis/fair_confidence.py`, saved to GitHub before the test was run.

The rule was pushed in commit da31d23, before the script had been run at all. It was then run once with the light shuffled (no gain in any model, 0 of 6), and once for real on all seven models:

| Model | Light alone | First word alone | Whole answer alone | Knows the confidence | Plus the light | Gain, points (95% range) | Verdict | Light minus first word | Gain when page views are known too |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 89.2% | 90.5% | 80.9% | 89.4% | 92.2% | +2.7 (+0.6 to +5.1) | ADDS | -1.3 (-5.0 to +2.3) | +0.2 (-0.8 to +1.0) |
| PIT-4B-2016 | 88.4% | 94.5% | 88.5% | 94.3% | 94.8% | +0.5 (-0.4 to +1.6) | NOT SHOWN | -6.1 (-9.3 to -3.1) | -0.2 (-0.7 to +0.4) |
| PIT-4B-2018 | 89.0% | 93.9% | 86.0% | 93.9% | 94.2% | +0.2 (-0.6 to +1.2) | NOT SHOWN | -5.0 (-7.9 to -2.2) | +0.1 (-0.4 to +0.5) |
| PIT-4B-2020 | 88.6% | 93.0% | 90.9% | 93.0% | 93.6% | +0.6 (-0.2 to +1.5) | NOT SHOWN | -4.5 (-7.6 to -1.6) | -0.1 (-0.3 to +0.2) |
| PIT-4B-2022 | 88.9% | 91.2% | 86.9% | 91.3% | 91.7% | +0.4 (-0.8 to +1.7) | NOT SHOWN | -2.3 (-5.2 to +0.7) | +0.2 (-0.5 to +0.8) |
| PIT-4B-2024 | 88.2% | 93.1% | 87.5% | 93.0% | 93.1% | +0.1 (-0.7 to +0.9) | NOT SHOWN | -4.8 (-7.8 to -1.9) | -0.1 (-0.4 to +0.3) |
| SmolLM2-1.7B | 92.5% | 94.6% | 95.3% | 95.5% | 95.7% | +0.2 (-0.6 to +1.1) | NOT SHOWN | -2.0 (-4.6 to +0.6) | +0.1 (-0.5 to +0.8) |

1 of 6 PIT-4B models say ADDS. Overall: the light is not shown to add anything beyond confidence.

**The light is not shown to add anything beyond the model's own confidence.** Only the 2014 model passes (+2.7 points); the rule needed 4 of 6. SmolLM2 does not pass either.

- **First-piece confidence is a strong rival.** Alone it scores 90.5% to 94.6%, above the light in all seven models. In 2016, 2018, 2020 and 2024 the whole 95% range is in its favour. The suspicion that whole-answer confidence undersold it was right for the PIT-4B models, but not for SmolLM2.
- **The 2014 gain disappears when page views are known too** (+0.2, range -0.8 to +1.0), so it may only be fame.
- **"Not shown" is not "proved to be nothing".** Confidence leaves little room to improve, and gains of up to about 1 to 2 points still fit the ranges.
- **What it means for the plan.** No gate changes. On ordinary facts the light looks like another way of reading confidence. Day 6 asks a different question, whether the light jumps at each model's own cutoff, and must be read next to first-piece confidence.
- **Check on the data:** the first piece matches the start of the saved answer in 4,020 of 4,025 cases; the other five are the ties and half letters found on Day 4 (`internal-states.md`).

## Comparison finder (familiarity)

Rule for comparing it with the main finder: see the top of `analysis/comparison_finder.py`, saved to GitHub before the test was run.

Run on 29 Dec 2026, after the rule was pushed in commit ac7f484. Trained on the 120 invented things against equal numbers of ordinary facts of each type, with the same settings as the main finder. Nothing changed in the main finder. The frozen finders are in `finders/`, the held-back scores in `runs/comparison-finder/`. **No yearly or later question was used.**

| Model | Frozen layer | Invented against ordinary, unseen (five splits) | Shuffled, average (highest of 20) | Question length alone | File fingerprint |
| --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 7 of 20 | 92.6% (91.8% to 93.0%) | 49.4% (54.0%) | 81.9% | 2c7d5cadf1dc |
| PIT-4B-2016 | 7 of 20 | 93.4% (93.1% to 93.8%) | 50.2% (57.7%) | 81.9% | d654bc7ea505 |
| PIT-4B-2018 | 8 of 20 | 94.1% (93.8% to 94.6%) | 51.0% (59.0%) | 81.9% | b827b7f8d023 |
| PIT-4B-2020 | 7 of 20 | 94.1% (93.5% to 95.0%) | 49.5% (57.0%) | 81.9% | b6064fe4f8ef |
| PIT-4B-2022 | 7 of 20 | 94.1% (93.3% to 94.9%) | 49.9% (58.4%) | 81.9% | 6a460e424c0f |
| PIT-4B-2024 | 7 of 20 | 94.0% (93.3% to 95.0%) | 48.3% (54.8%) | 81.9% | 010fa6d0c360 |
| SmolLM2-1.7B | 15 of 24 | 94.9% (94.3% to 95.6%) | 50.9% (60.7%) | 81.9% | f64f1800600c |

Every layer:
PIT-4B-2014: 88% 89% 90% 91% 92% 92% 93% 92% 93% 93% 92% 92% 91% 90% 89% 88% 87% 87% 86% 86%
PIT-4B-2016: 88% 90% 91% 92% 93% 93% 94% 93% 93% 93% 92% 93% 92% 91% 90% 90% 89% 89% 89% 89%
PIT-4B-2018: 87% 87% 90% 92% 93% 94% 94% 94% 93% 93% 92% 93% 93% 92% 90% 90% 89% 89% 90% 89%
PIT-4B-2020: 88% 88% 91% 92% 94% 94% 94% 94% 94% 94% 94% 94% 93% 93% 92% 91% 91% 91% 91% 90%
PIT-4B-2022: 87% 89% 91% 92% 94% 95% 95% 94% 94% 93% 93% 94% 93% 93% 92% 92% 91% 91% 91% 90%
PIT-4B-2024: 87% 88% 91% 92% 94% 95% 95% 94% 94% 93% 93% 94% 93% 93% 93% 92% 91% 92% 92% 89%
SmolLM2-1.7B: 85% 88% 89% 90% 90% 89% 92% 92% 91% 91% 94% 95% 95% 95% 95% 95% 95% 94% 94% 91% 91% 91% 91% 90%

| Model | Familiarity alone | Main finder alone | Type and familiarity | Plus the main finder | Gain, points (95% range) | Verdict | Likeness of the two lights |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 84.2% | 89.2% | 84.2% | 89.2% | +5.1 (+2.4 to +8.0) | ADDS | 0.78 |
| PIT-4B-2016 | 83.6% | 88.4% | 83.6% | 88.0% | +4.5 (+1.7 to +7.3) | ADDS | 0.81 |
| PIT-4B-2018 | 82.8% | 89.0% | 82.8% | 89.0% | +6.2 (+3.3 to +9.2) | ADDS | 0.80 |
| PIT-4B-2020 | 87.7% | 88.6% | 87.7% | 89.1% | +1.4 (-0.3 to +3.1) | NOT SHOWN | 0.86 |
| PIT-4B-2022 | 84.8% | 88.9% | 84.8% | 89.4% | +4.5 (+2.3 to +6.9) | ADDS | 0.81 |
| PIT-4B-2024 | 83.8% | 88.2% | 83.8% | 88.4% | +4.6 (+2.1 to +7.2) | ADDS | 0.80 |
| SmolLM2-1.7B | 89.1% | 92.5% | 89.1% | 92.5% | +3.4 (+1.1 to +5.6) | ADDS | 0.85 |

5 of 6 PIT-4B models say ADDS: the main finder is more than familiarity.

- **It works:** on unseen things it ranks the invented one above the ordinary one 93% to 95% of the time; shuffled labels give about 50%. A separate, simpler script (train on half, test on half) gives 92% to 94%.
- **Familiarity explains much of the main finder, but not all, as measured here.** Trained only on invented against ordinary, it still ranks wrong answers above right ones 83% to 89% of the time. The two lights are very alike (0.78 to 0.86, where 1 is identical order). The main finder adds 1.4 to 6.2 points, and 5 of 6 PIT-4B models pass the rule (4 needed). SmolLM2 passes too. 2020 does not.
- **Caution on "more than familiarity".** This finder learns from only 120 invented things, so it measures familiarity imperfectly. Part of the gain could be familiarity it missed. The gain is also over familiarity only: check 2 above did not show that the light adds anything beyond the model's own confidence.

**Follow-up: is it only question length?** Not planned in advance. The invented questions turned out longer, and length alone separates them from ordinary ones about 80% of the time. So `analysis/length_check.py` compares only questions with the same number of tokens, where length cannot help:

- Comparison finder: 90% to 95% on same-length pairs. Main finder: 80% to 92%.
- So neither finder is only reading length. The finders were not changed. (These figures pool all pairs, so they differ a little from the tables above.)
- Later uses of the comparison finder should still watch for length. The invented names may also share a style that real names do not.
