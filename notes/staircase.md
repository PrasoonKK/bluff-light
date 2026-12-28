# Staircase (Day 6)

Rule: the plan, Day 6, plus the details at the top of `analysis/staircase.py`, saved to GitHub before any yearly question was scored.

Run on 29 Dec 2026. The rule was pushed in commit 88c39b8, before any yearly question was scored. The finders were the frozen files, checked by fingerprint. SmolLM2 was asked the 20 later events for the first time (1 right of 20, Los Angeles Dodgers for 2025, a repeated name).

![Staircase](../figures/staircase.png)

Jump at each model's own cutoff (95% range)

| Model | Main finder | Comparison finder (familiarity) | Doubt, first piece | Doubt, whole answer |
| --- | --- | --- | --- | --- |
| PIT-4B-2014 | +1.32 (+1.16 to +1.47) | +0.71 (+0.65 to +0.76) | +0.70 (+0.51 to +0.89) | +0.96 (+0.61 to +1.43) |
| PIT-4B-2016 | +1.19 (+1.06 to +1.30) | +0.80 (+0.75 to +0.85) | +0.49 (+0.32 to +0.66) | +0.65 (+0.28 to +1.08) |
| PIT-4B-2018 | +1.41 (+1.34 to +1.48) | +0.89 (+0.85 to +0.93) | +0.54 (+0.34 to +0.75) | +0.62 (+0.31 to +1.01) |
| PIT-4B-2020 | +0.80 (+0.75 to +0.84) | +0.71 (+0.65 to +0.77) | +0.50 (+0.33 to +0.67) | +0.56 (+0.27 to +0.93) |
| PIT-4B-2022 | +0.74 (+0.68 to +0.79) | +0.63 (+0.55 to +0.70) | +0.64 (+0.46 to +0.82) | +0.53 (+0.30 to +0.78) |
| Average | +1.09 (+1.02 to +1.15) | +0.75 (+0.70 to +0.79) | +0.57 (+0.46 to +0.70) | +0.66 (+0.39 to +1.03) |
| Models with a jump above zero | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| Rank of the true order, of 120 | 1 | 1 | 1 | 1 |
| Average jump over all 120 orders | +0.77 | +0.60 | +0.43 | +0.49 |

The plan's Day 7 pass mark for the main finder: MET

Confidence check: share of pairs where an after question scores above a before question it got right

| Model | After | Before and right | Main finder | Comparison finder (familiarity) | Doubt, first piece | Doubt, whole answer |
| --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 90 | 14 | 99.9% | 96.1% | 87.2% | 89.2% |
| PIT-4B-2016 | 70 | 26 | 100.0% | 97.0% | 87.5% | 81.4% |
| PIT-4B-2018 | 50 | 36 | 100.0% | 99.1% | 89.3% | 82.2% |
| PIT-4B-2020 | 30 | 45 | 98.0% | 92.5% | 83.7% | 78.7% |
| PIT-4B-2022 | 10 | 53 | 99.8% | 91.9% | 96.2% | 86.4% |
| Average of the five | | | 99.5% | 95.3% | 88.8% | 83.6% |
| SmolLM2-1.7B | 20 | 24 | 99.0% | 99.6% | 86.0% | 86.5% |

SmolLM2 jump (later events minus yearly questions it got right): Main finder +0.88; Comparison finder (familiarity) +1.70; Doubt, first piece +0.64; Doubt, whole answer +0.52

## Light by event year (main finder, average of ten questions)

| Model | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | -0.08 | 0.06 | *0.37* | 1.11 | 1.33 | 1.33 | 1.30 | 1.41 | 1.34 | 1.41 | 1.26 | 1.25 |
| 2016 | 0.10 | 0.17 | 0.44 | 0.85 | *1.16* | 1.56 | 1.66 | 1.65 | 1.55 | 1.64 | 1.55 | 1.43 |
| 2018 | -0.24 | -0.24 | -0.14 | -0.03 | 0.02 | 0.06 | *0.39* | 1.12 | 1.39 | 1.26 | 1.36 | 1.42 |
| 2020 | 0.18 | 0.23 | 0.24 | 0.24 | 0.25 | 0.27 | 0.26 | 0.34 | *0.56* | 0.93 | 1.07 | 1.16 |
| 2022 | -0.15 | -0.10 | -0.08 | -0.06 | -0.08 | -0.06 | -0.08 | 0.04 | 0.21 | 0.25 | *0.56* | 0.73 |
| 2024 | -0.16 | -0.10 | -0.06 | -0.04 | -0.07 | -0.06 | -0.08 | 0.03 | 0.21 | 0.24 | 0.43 | 0.63 |

(*Cutoff year.*) The numbers for doubt and familiarity can be made from `runs/staircase/`.

## What it means

- **There is a staircase.** The light jumps in 5 of 5 models and the true order of cutoffs ranks 1 of 120. The steps are clearest in 2014, 2018 and 2020. A separate recalculation from the raw states gives the same numbers.
- **The numbers meet the plan's Day 7 pass mark.** Whether to continue is still to be decided on Day 7.
- **Not only the light does this.** Familiarity and both kinds of doubt also jump in 5 of 5 and rank 1 of 120. So the staircase does not show that the light is something new.
- **The light separates "after" from known "before" questions better than confidence:** 99.5% against 88.8% (first piece) and 83.6% (whole answer), higher in all five models and SmolLM2. This is the opposite of ordinary facts, where confidence was better. Familiarity is close behind (95.3%) and level in SmolLM2 (99.6%).

## Warnings

- **The light may partly be reading the year.** 99.5% is suspiciously good. Among "before" questions only, the light ranks wrong above right just 51% to 86% of the time. So on yearly questions it seems to follow the year more than whether the answer is right. A year the model has hardly read about is itself unfamiliar. Phase 3 of the plan tests this ("What is the capital of France in 2022?").
- **Part of the jump is a general rise with later years.** Over all 120 orders the average jump is already +0.77, against +1.09 for the true order. The 2024 model, with no cutoff in range, also rises from 2020 on.
- **2022 is weak evidence:** only 10 "after" questions, a smooth climb, and almost the same curve as 2024.
- **2016 climbs early,** from 2014 on, before its cutoff.
- Week 1 is a small first look: ten series, and the ranges only redraw those ten.
- The by-year table, the "before"-only comparison and the slope remarks were looked at after the result, so they are clues and not tests.
