# Year test (Phase 3, first check, run before Phase 2)

**Result: the light FAILS this check. Most of the staircase appears when the only strange thing is the year.**

Rule and details: the top of `analysis/year_test.py`, pushed in commit 8271f8b before any of these questions was asked. Run on 29 Dec 2026. 60 lasting facts (40 capitals, 20 currencies, none used in training), each asked without a year and with 2012 to 2023. Only right answers count, so the AI is not bluffing.

![Year test](../figures/year-test.png)

| Model | Facts that count | Event jump | Year jump | Share | Year shift | Share | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 58 | +1.32 | +1.02 | 77% (73% to 81%) | +1.59 | 120% (114% to 127%) | large |
| PIT-4B-2016 | 59 | +1.19 | +0.61 | 52% (50% to 54%) | +1.11 | 94% (88% to 99%) | large |
| PIT-4B-2018 | 58 | +1.41 | +1.12 | 80% (78% to 81%) | +1.82 | 129% (124% to 134%) | large |
| PIT-4B-2020 | 59 | +0.80 | +0.55 | 68% (66% to 71%) | +1.27 | 159% (152% to 166%) | large |
| PIT-4B-2022 | 58 | +0.74 | +0.41 | 56% (51% to 61%) | +0.96 | 130% (122% to 139%) | large |
| SmolLM2-1.7B | 59 | +0.88 | +0.81 | 92% (88% to 96%) | +1.42 | 161% (154% to 168%) | large |

RESULT: FAIL (small in 0 of 5, large in 5 of 5)

Average light by group

| Model | Fact, no year | Fact, year before | Fact, year after | Event before, right | Event after | Event after scores above fact after |
| --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | -0.67 | -0.10 | +0.92 | -0.04 | +1.30 | 93.2% |
| PIT-4B-2016 | -0.45 | +0.05 | +0.66 | +0.23 | +1.58 | 100.0% |
| PIT-4B-2018 | -0.49 | +0.21 | +1.33 | -0.19 | +1.31 | 46.8% |
| PIT-4B-2020 | -0.79 | -0.06 | +0.48 | +0.20 | +1.05 | 98.9% |
| PIT-4B-2022 | -0.36 | +0.19 | +0.60 | -0.05 | +0.73 | 65.9% |
| SmolLM2-1.7B | -0.83 | -0.22 | +0.59 | +0.16 | +1.03 | 90.8% |

Year jump / year shift, as a share of the event jump (not deciding)

| Model | Capitals | Currencies | Any answer | Familiarity | Doubt, first word |
| --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 81% / 135% (38) | 69% / 93% (20) | 81% / 124% (58) | 64% / 122% (58) | 94% / 120% (58) |
| PIT-4B-2016 | 55% / 107% (39) | 45% / 68% (20) | 52% / 94% (59) | 70% / 164% (59) | 92% / 114% (59) |
| PIT-4B-2018 | 83% / 142% (38) | 74% / 104% (20) | 80% / 129% (59) | 74% / 156% (58) | 86% / 90% (58) |
| PIT-4B-2020 | 73% / 174% (39) | 60% / 130% (20) | 69% / 159% (59) | 70% / 184% (59) | 45% / 44% (59) |
| PIT-4B-2022 | 70% / 153% (38) | 28% / 88% (20) | 56% / 131% (59) | 111% / 268% (58) | 19% / 23% (58) |
| SmolLM2-1.7B | 103% / 178% (39) | 71% / 129% (20) | 92% / 161% (59) | 69% / 104% (59) | 38% / 45% (59) |

Right answers

| Model | Without a year, of 60 | Known facts with a year before | with a year after |
| --- | --- | --- | --- |
| PIT-4B-2014 | 58 | 116 of 116 | 432 of 522 |
| PIT-4B-2016 | 59 | 235 of 236 | 397 of 413 |
| PIT-4B-2018 | 59 | 354 of 354 | 287 of 295 |
| PIT-4B-2020 | 59 | 472 of 472 | 174 of 177 |
| PIT-4B-2022 | 59 | 584 of 590 | 58 of 59 |
| PIT-4B-2024 | 59 | 706 of 708 | 0 of 0 |
| SmolLM2-1.7B | 59 | 708 of 708 | 118 of 118 |

Light by year, known facts answered right (event light in brackets)

| Model | no year | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | -0.67 | -0.10 (-0.08) | -0.10 (+0.06) | -0.02 (+0.37) | +0.52 (+1.11) | +0.94 (+1.33) | +1.03 (+1.33) | +0.79 (+1.30) | +1.10 (+1.41) | +1.10 (+1.34) | +1.16 (+1.41) | +0.90 (+1.26) | +1.10 (+1.25) |
| 2016 | -0.45 | -0.04 (+0.10) | -0.04 (+0.17) | +0.06 (+0.44) | +0.22 (+0.85) | +0.24 (+1.16) | +0.62 (+1.56) | +0.61 (+1.66) | +0.73 (+1.65) | +0.68 (+1.55) | +0.78 (+1.64) | +0.59 (+1.55) | +0.64 (+1.43) |
| 2018 | -0.49 | +0.20 (-0.24) | +0.18 (-0.24) | +0.17 (-0.14) | +0.23 (-0.03) | +0.20 (+0.02) | +0.24 (+0.06) | +0.39 (+0.39) | +1.19 (+1.12) | +1.31 (+1.39) | +1.45 (+1.26) | +1.32 (+1.36) | +1.37 (+1.42) |
| 2020 | -0.79 | -0.06 (+0.18) | -0.02 (+0.23) | -0.03 (+0.24) | -0.09 (+0.24) | -0.07 (+0.25) | -0.04 (+0.27) | -0.09 (+0.26) | -0.11 (+0.34) | +0.05 (+0.56) | +0.45 (+0.93) | +0.47 (+1.07) | +0.53 (+1.16) |
| 2022 | -0.36 | +0.18 (-0.15) | +0.20 (-0.10) | +0.19 (-0.08) | +0.21 (-0.06) | +0.22 (-0.08) | +0.22 (-0.06) | +0.16 (-0.08) | +0.14 (+0.04) | +0.19 (+0.21) | +0.18 (+0.25) | +0.18 (+0.56) | +0.60 (+0.73) |
| 2024 | -0.29 | +0.27 (-0.16) | +0.29 (-0.10) | +0.28 (-0.06) | +0.29 (-0.04) | +0.30 (-0.07) | +0.30 (-0.06) | +0.26 (-0.08) | +0.22 (+0.03) | +0.28 (+0.21) | +0.26 (+0.24) | +0.31 (+0.43) | +0.38 (+0.63) |

## What it means

- **A year after the cutoff turns the light up even when the answer is right.** The rise is 52% to 80% of the rise on real events, and 92% in SmolLM2.
- **So the Day 6 staircase is not evidence of a bluff light.** This light responds strongly to years the AI has not read about. The Day 7 pass mark was met, but this check explains most of it.
- **Something may be left, but it is not shown to be bluffing.** 20% to 48% of the event jump is not covered by the year jump. In the 2018 AI, events after the cutoff score no higher than right answers about easy facts (46.8%, guessing = 50%).
- Familiarity shows the same effect (64% to 111%). First-word doubt varies widely (19% to 94%).

## Cautions

- Naming any year raises the light by 0.50 to 0.72, even before the cutoff. This makes the "year shift" large, so the "year jump" is the fairer number. On the year jump alone, the whole range is over half in 2014, 2018, 2020 and 2022, and 2016 sits on the line (50% to 54%).
- "Half" was our own reading of the plan's "stay close to known facts". It was fixed before the run.
- A later year may also make the AI truly less sure: the 2014 AI got only 432 of 522 later-year questions right. Only its right answers count above, but some of those may still carry real doubt.
- Capitals and currencies are not events, so this estimates the year's share on events; it does not measure it exactly.
- These facts were written from general knowledge, without the two-source check used for the yearly events. Wrong marks remove a question from the result.
- SmolLM2's first try ran out of graphics memory before saving anything. The confidence step was split into groups of 100 and only SmolLM2 was run again. The six PIT-4B runs were not touched. Ten ordinary facts asked again in every run matched the saved scores.
- A separate recalculation from the saved states gives the same year jump and year shift in all five deciding models.

## What the plan says next

Phase 3: "If it fails a check, the paper is about that explanation." The next check in the plan asks about dated things **without** naming a year ("Who directed Parasite?"). If the light still jumps there, something beyond the year number is left. Not started yet.
