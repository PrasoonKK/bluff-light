# Week 1 on one page (Day 7)

29 Dec 2026. The question: does an AI carry an internal signal that separates "I know this" from "I am making this up"?

**In short: both gates are passed. Something inside the AI changes at its own cutoff year, but we cannot yet call it bluffing.**

![Staircase](../figures/staircase.png)

*Each box is one AI. Blue = our light, orange = the AI's doubt, grey band = the year its training data ends.*

## The two gates

| Gate | Needed | Result | |
| --- | --- | --- | --- |
| Day 3: does the 2024 AI know enough? | 36 of 120 yearly questions right | 57 of 120, with PIT-4B. The first family, DatedGPT, failed with 14 and was replaced | Passed |
| Day 7: is there a jump at the cutoff? | Light higher after the cutoff in 4 of 5 AIs, and the true order of cutoffs in the top 12 of 120 | 5 of 5, and 1st of 120 | Passed |

## What we can say

- The light is higher for events after the cutoff in all five AIs that can be tested, by 0.74 to 1.41 (average 1.09, where 1 is the usual spread among ordinary facts).
- The light tells "after" events from earlier ones the AI got right 99.5% of the time. Confidence in the first word does so 88.8% of the time, and familiarity 95.3%.
- The finders never saw a yearly question, and the rules were saved before scoring.

## What we cannot say

- **That the light senses bluffing.** It may be reading the year: "2021" is itself strange to an AI that stopped in 2016.
- **That it is something new.** Familiarity and doubt also jump in 5 of 5 AIs and rank 1st of 120.
- **That it beats confidence in general.** On ordinary facts confidence did better in all seven AIs (91% to 95%, against 88% to 93%), and the light added to it in only 1 of 6 PIT-4B models (4 needed).
- **That the cutoff alone causes it.** Later PIT-4B models also had more training. The 2022 AI is weak evidence, with only 10 "after" questions.
- **That it is proven.** This was a first look with ten event series.

## Where this falls in the plan's Day 7 table

Between two rows. On yearly events the light beats confidence ("best case"). On ordinary facts confidence wins ("a real signal, perhaps not useful"). Both rows lead to Phase 2.

## Decision

**Continue, with one change of order (29 Dec 2026):** run the year test from Phase 3 now ("What is the capital of France in 2022?"), before Phase 2. If the light rises just because a known fact has a later year in it, the big study would need a different detector first.

Details: `knowledge-check.md`, `finders.md`, `staircase.md`.

**Added later the same day:** the year test was run and the light failed it. Most of the jump appears for easy facts the AI gets right, once a later year is named. See `year-test.md`.
