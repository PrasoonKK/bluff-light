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

**What this does not show.** The insides of the models differ between right and wrong answers, but this can still be fame or plain confidence. Page views alone reach 65% to 95% within a type, and the model's own confidence up to 99% for authors and directors (`knowledge-check.md`). The comparison with both, on the same facts, is not done yet.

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
