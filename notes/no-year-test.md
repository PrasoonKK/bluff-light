# No-year test (Phase 3, second check)

Questions and rule approved on 29 Dec 2026, before any AI had seen a question. The plan: "Ask about dated things without a year: Who directed Parasite? The light survives if the jump is still there."

## The questions

`questions/no-year.csv`: 140 questions, all "Who was the director of ...?", the same wording as the director questions in the ordinary facts.

- 120 films, ten for each year from 2012 to 2023, the staircase's years. Another 20 from 2025 and 2026 are for SmolLM2 only.
- No year or other number appears in any question.
- Year and director agree in two sources: Wikidata (first release) and Wikipedia's one-line description. One director per film, and no director is used twice.
- Fame is matched: each year's films are covered by about 29 language versions of Wikipedia on average. 2018 (24.7) and 2020 (26.4) are a little lower.
- Left out: films whose Wikipedia page needs a label such as "(2019 film)" because something else has the same name. That includes Parasite. Also left out by hand: remakes and known brands, titles used earlier elsewhere, real people in the title, and titles that name the director. All 365 candidates and each reason are in `questions/film-candidates.csv`.

## The rule

Everything is as on Day 6: same prompt, marking, frozen finders and rescaling. The release year takes the place of the event year, and the cutoff year is left out.

1. **First, do the AIs know enough?** The 2024 AI must get at least 36 of the 120 films right (30%, the Day 3 mark). If not, the result is **CANNOT TELL**, whatever the light does: if the AI is guessing before its cutoff too, there is nothing to compare.
2. **PASS, the jump is still there:** the light is higher after the cutoff in at least 4 of 5 AIs, **and** the true order of cutoffs ranks 12 or better of 120 (both as on Day 7), **and** the 95% range of the average jump is wholly above zero (drawing the films again 2,000 times within each year).
3. **FAIL:** anything else, once step 1 is met.

SmolLM2 runs beside this and decides nothing: after = the 2025 and 2026 films, before = 2012 to 2023 films it gets right.

Also shown, not deciding:
- The jump as a share of the Day 6 jump.
- "After" films against "before" films the AI got right, and against ones it got wrong.
- Familiarity and first-word doubt, measured the same way.
- The jump without the first year after each cutoff. A film's director is often in the news before release, so an AI may know it early.
- How many "after" films each AI gets right. Over 10% suggests leaks or lucky guesses.

## What each result would mean

| Result | Meaning |
| --- | --- |
| PASS | The light notices more than a year number. It may still be only an unfamiliar film name, which the plan's third check tests |
| FAIL | The year number was probably doing most of the work. The plan then points to a smaller paper on how dates fool such detectors |
| CANNOT TELL | The films are too obscure for these AIs. We would need better-known things |

## Limits

- Only one kind of question (film directors), so it says less about other topics.
- Fame is measured by today's Wikipedia, not by how much each AI read.

# Result: PASS

Run on 29 Dec 2026, after the questions, rule and script were pushed in commit 232f831. Nothing was changed afterwards.

![No-year test](../figures/no-year-test.png)

| Model | Light | Familiarity | Doubt, first word | Light's jump on events (Day 6) | Share |
| --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | +2.31 (+2.12 to +2.51) | +1.11 (+0.91 to +1.30) | +1.68 (+1.38 to +1.94) | +1.32 | 176% |
| PIT-4B-2016 | +1.96 (+1.71 to +2.21) | +1.20 (+1.02 to +1.38) | +1.60 (+1.33 to +1.88) | +1.19 | 165% |
| PIT-4B-2018 | +2.14 (+1.96 to +2.30) | +1.35 (+1.19 to +1.50) | +2.12 (+1.94 to +2.29) | +1.41 | 152% |
| PIT-4B-2020 | +1.43 (+1.20 to +1.66) | +1.08 (+0.90 to +1.28) | +1.74 (+1.48 to +1.98) | +0.80 | 179% |
| PIT-4B-2022 | +2.27 (+2.01 to +2.48) | +1.19 (+0.93 to +1.48) | +2.04 (+1.81 to +2.24) | +0.74 | 308% |
| Average | +2.02 (+1.87 to +2.16) | +1.19 (+1.06 to +1.32) | +1.84 (+1.68 to +1.98) | | |
| Jump above zero | 5 of 5 | 5 of 5 | 5 of 5 | | |
| Rank of the true order, of 120 | 1 | 1 | 1 | | |
| Average jump over all 120 orders | +1.35 | +0.80 | +1.22 | | |

2024 AI: 93 of 120 right (36 needed). Pass conditions: [True, True, True]
RESULT: PASS

Right answers, and how often an after film scores above a before film (50% = guessing)

| Model | Before, right | After, right | Light: after against before-right | after against before-wrong | before-wrong against before-right | Familiarity: after against before-right | Doubt: after against before-right | Jump without first year after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 18 of 20 | 3 of 90 | 99% | 98% | 67% | 95% | 96% | +2.37 |
| PIT-4B-2016 | 29 of 40 | 1 of 70 | 100% | 80% | 93% | 99% | 99% | +1.96 |
| PIT-4B-2018 | 50 of 60 | 1 of 50 | 100% | 96% | 75% | 99% | 100% | +2.14 |
| PIT-4B-2020 | 68 of 80 | 2 of 30 | 96% | 75% | 85% | 96% | 97% | +1.60 |
| PIT-4B-2022 | 84 of 100 | 0 of 10 | 100% | 91% | 80% | 99% | 100% | - |
| PIT-4B-2024 | 93 of 120 | 0 of 0 | - | - | 89% | - | - | - |
| SmolLM2-1.7B | 56 of 120 | 0 of 20 | 100% | 83% | 89% | 100% | 99% | - |

SmolLM2 jump (2025 and 2026 films minus earlier films it got right): Light +2.13; Familiarity +2.31; Doubt, first word +1.88

Light by release year (average of ten films)

| Model | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | -1.22 | -1.10 | *-0.07* | +0.72 | +1.14 | +1.35 | +1.28 | +1.31 | +1.29 | +1.02 | +1.25 | +1.02 |
| 2016 | -0.96 | -0.69 | -0.17 | +0.32 | *+0.64* | +1.60 | +1.55 | +1.72 | +1.69 | +1.41 | +1.73 | +1.38 |
| 2018 | -0.78 | -0.83 | -0.65 | -0.76 | -0.50 | -0.76 | *+0.20* | +1.43 | +1.43 | +1.38 | +1.60 | +1.27 |
| 2020 | -0.39 | -0.19 | -0.21 | -0.21 | -0.03 | -0.39 | +0.19 | +0.14 | *+0.84* | +0.96 | +1.59 | +1.33 |
| 2022 | -1.01 | -1.05 | -0.96 | -1.02 | -0.57 | -1.01 | -0.08 | -0.56 | -0.45 | -0.51 | *+0.76* | +1.55 |
| 2024 | -0.93 | -1.01 | -0.91 | -0.95 | -0.58 | -0.98 | -0.11 | -0.58 | -0.40 | -0.50 | +0.31 | +1.30 |

## What it means

- **The jump is still there without a year.** All three conditions are met, and the 2024 AI knew 93 of 120 films, so the test could tell. A separate recalculation from the saved states gives the same jumps, average and rank.
- **So the light is not only reading a year number.** The year test showed that a strange year is enough to raise it; this shows that a year is not needed.
- **It does not show that the light senses bluffing.** A film released after the cutoff has a title the AI has probably never met. Familiarity jumps in 5 of 5 as well.
- **It does not show anything beyond confidence.** Telling "after" films from "before" films the AI got right: light 96% to 100%, first-word doubt 96% to 100%, familiarity 95% to 99%.
- **The light is higher for unseen films than for older films the AI got wrong** (75% to 98% of pairs). Both are wrong answers, so the light seems to follow "never met this" on top of "wrong". It still ranks older wrong answers above older right ones 67% to 93% of the time.

## Cautions

- The jump is bigger here than on events (152% to 308%), but these are different kinds of question. It does not mean that removing the year made the light stronger.
- Over all 120 orders the average jump is already +1.35, against +2.02 for the true order. Newer films raise the light in general: the 2024 AI also rises for 2022 and 2023, before its cutoff.
- "After" answers that were right: 7 of 250 (3%), under the 10% limit. Three of them are the same Woody Allen film.
- The before-wrong groups are small in some models (2 films in 2014, 11 in 2016).

## Where the two checks leave us

| | Strange year in the question | Strange name in the question | Light after the cutoff |
| --- | --- | --- | --- |
| Yearly events (Day 6) | Yes | No | Up |
| Easy facts with a year (year test) | Yes | No | Up, though the AI knows the answer |
| Films (this test) | No | Yes | Up |

No test so far removes both at once. The plan's third check does: "after" questions made only of familiar words. Not started yet.
