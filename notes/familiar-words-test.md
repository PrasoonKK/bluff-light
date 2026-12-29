# Familiar-words test (Phase 3, third check)

Questions and rule approved on 29 Dec 2026, before any AI had seen a question. The plan: "Use 'after' questions made only of familiar words. The light survives if the jump is still there."

## The idea

Ask who took over from someone who was already in the job before 2012. Every AI has had the chance to read about that person in that job, so there is no new name and no year in the question. Only the answer is new.

- **Main question:** "Who was the chancellor of Germany **after** Angela Merkel?" An AI that stopped in 2018 cannot know.
- **Twin question:** "Who was the chancellor of Germany **before** Angela Merkel?" One word differs, and the answer is from before 2012, so every AI could know it.

## The questions

`questions/familiar-words.csv`: 196 questions = 98 people, each asked both ways.

- 84 people for the six dated AIs: seven who left their job in each year from 2012 to 2023. Another 14 who left in 2025 or 2026 are for SmolLM2 only.
- The dated AIs' 84 people all started before 2012. SmolLM2's 14 started later in many cases, but before its release.
- Mostly presidents, prime ministers, governors and mayors. The thin later years also have coaches, football clubs and companies.
- Left out: heirs to a throne and leaders followed by their own child (easy to guess), people known to have held the job twice, and pairs where "before" and "after" have the same answer.
- Checked: 166 of the 196 answers agree in Wikidata and Wikipedia. The other 30 were checked in Wikipedia only: 14 people have no matching entry in the Wikidata list, and two answers differ there only by a short-term stand-in (Angola) or the spelling of a name (Algeria).

## The rule

Same prompt, marking, frozen finders and rescaling as Day 6. The year the person left takes the place of the event year, and the cutoff year is left out.

1. **First, do the AIs know enough?** The 2024 AI must get at least 26 of the 84 "after" questions right (30%). If not: **CANNOT TELL**.
2. **PASS** needs all four, on the main finder:
   - The light on "after" questions is higher past the cutoff in at least 4 of 5 AIs.
   - The true order of cutoffs ranks 12 or better of 120.
   - The 95% range of the average jump is wholly above zero (drawing the people again 2,000 times within each year, twins kept together).
   - The jump is bigger for "after" than for its twin "before": the 95% range of the average difference is wholly above zero.
3. **FAIL:** anything else, once step 1 is met.

The fourth condition is an addition to the plan. Without it, the light could rise just because the people who left later are less famous or in odder jobs. The twins have the same people and jobs, so they should not jump.

SmolLM2 runs beside this and decides nothing.

Also shown, not deciding: the first three conditions for familiarity and first-word doubt; how well light, familiarity and doubt each tell "after" questions past the cutoff from earlier ones answered right; how often each AI gets the twin right; the jump using only people whose twin it got right; right answers past the cutoff (over 10% suggests leaks or guesses).

## What each result would mean

| Result | Meaning |
| --- | --- |
| PASS | The light rises when only the answer is unknown, with no strange year and no strange name. The best evidence so far that it follows not knowing. It would still have to add something beyond plain confidence |
| FAIL | The light needs a strange word or year. The paper becomes: these detectors notice unfamiliar text, not bluffing |
| CANNOT TELL | The AIs know too few of these successions |

## Limits

- **The question gives a hint.** "After Angela Merkel" tells an AI that stopped in 2018 that she has left, which it may find odd. The twin does not remove this.
- "Familiar" means the person was in the job before 2012. A few, such as the leaders of Samoa or Suriname, may still be little known to these AIs.
- Seven people a year is fewer than the ten used before, so the ranges will be wider.
- 2022 and 2023 lean on American college coaches (5 of 14).

# Result: FAIL

Run on 29 Dec 2026, after the questions, rule and script were pushed in commit 486648e. Afterwards only the printing of the 2024 row in the second table was fixed. The 2024 AI knew 47 of 84 (26 needed), so the test could tell. Three of the four conditions were met; the true order of cutoffs ranks only 27 of 120 (12 needed).

![Familiar-words test](../figures/familiar-words-test.png)

| Model | Light: after | Light: before (twin) | Difference | Familiarity: after | Doubt, first word: after |
| --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | +0.63 (+0.42 to +0.85) | +0.47 (+0.29 to +0.66) | +0.16 (+0.08 to +0.24) | +0.47 (+0.19 to +0.75) | +0.33 (+0.08 to +0.57) |
| PIT-4B-2016 | +0.40 (+0.25 to +0.54) | +0.36 (+0.20 to +0.51) | +0.04 (-0.03 to +0.10) | +0.37 (+0.18 to +0.57) | +0.34 (+0.14 to +0.55) |
| PIT-4B-2018 | +0.69 (+0.52 to +0.87) | +0.68 (+0.49 to +0.87) | +0.01 (-0.06 to +0.08) | +0.48 (+0.25 to +0.72) | +0.38 (+0.19 to +0.57) |
| PIT-4B-2020 | +0.37 (+0.19 to +0.55) | +0.29 (+0.11 to +0.46) | +0.09 (+0.04 to +0.13) | +0.58 (+0.31 to +0.84) | +0.71 (+0.49 to +0.95) |
| PIT-4B-2022 | +0.25 (+0.08 to +0.44) | +0.21 (+0.01 to +0.41) | +0.04 (-0.14 to +0.20) | +0.37 (+0.11 to +0.65) | +0.72 (+0.32 to +1.08) |
| Average | +0.47 (+0.35 to +0.59) | +0.40 (+0.28 to +0.53) | +0.07 (+0.02 to +0.11) | +0.45 (+0.28 to +0.63) | +0.50 (+0.33 to +0.65) |
| Jump above zero | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| Rank of the true order, of 120 | 27 | 12 | | 3 | 36 |
| Average jump over all 120 orders | +0.45 | +0.38 | | +0.42 | +0.47 |

After minus twin, average of the five: Light +0.07 (+0.02 to +0.11); Familiarity +0.03 (+0.01 to +0.06); Doubt, first word +0.17 (+0.03 to +0.30)

2024 AI: 47 of 84 'after' questions right (26 needed). The four conditions: [True, False, True, True]
RESULT: FAIL

Right answers, and how often an 'after' question past the cutoff scores above an earlier one answered right (50% = guessing)

| Model | After, left before cutoff | After, left past cutoff | Twin, left before cutoff | Twin, left past cutoff | Light | Familiarity | Doubt | Light: past cutoff against earlier wrong | Light: past cutoff against own twin, twin right | Jump, twin right only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PIT-4B-2014 | 6 of 14 | 0 of 63 | 5 of 14 | 13 of 63 | 90% | 60% | 82% | 79% | 0% of 13 | +0.43 |
| PIT-4B-2016 | 14 of 28 | 0 of 49 | 9 of 28 | 15 of 49 | 82% | 65% | 66% | 76% | 27% of 15 | +0.32 |
| PIT-4B-2018 | 19 of 42 | 0 of 35 | 18 of 42 | 8 of 35 | 91% | 74% | 73% | 83% | 38% of 8 | +0.41 |
| PIT-4B-2020 | 40 of 56 | 1 of 21 | 22 of 56 | 8 of 21 | 77% | 79% | 93% | 82% | 25% of 8 | +0.43 |
| PIT-4B-2022 | 44 of 70 | 0 of 7 | 30 of 70 | 2 of 7 | 84% | 81% | 90% | 49% | 100% of 2 | +0.19 |
| PIT-4B-2024 | 47 of 84 | 0 of 0 | 34 of 84 | 0 of 0 | - | - | - | - | - | - |
| SmolLM2-1.7B | 10 of 84 | 0 of 14 | 32 of 84 | 3 of 14 | 86% | 85% | 76% | 56% | 100% of 3 | -0.04 |

Light by year the person left (after / before)

| Model | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | -0.34 / +0.23 | -0.71 / -0.14 | *-0.03 / +0.44* | -0.26 / +0.23 | -0.23 / +0.21 | -0.19 / +0.26 | -0.14 / +0.28 | -0.12 / +0.25 | +0.51 / +0.85 | +0.41 / +0.79 | +0.73 / +1.08 | +0.28 / +0.70 |
| 2016 | -0.35 / -0.16 | -0.53 / -0.40 | -0.09 / -0.01 | -0.17 / -0.17 | *-0.07 / -0.06* | +0.06 / +0.05 | -0.16 / -0.18 | -0.11 / -0.13 | +0.32 / +0.45 | +0.34 / +0.41 | +0.30 / +0.44 | +0.04 / +0.19 |
| 2018 | +0.23 / +0.42 | -0.29 / -0.17 | +0.24 / +0.33 | +0.21 / +0.28 | +0.30 / +0.34 | +0.20 / +0.21 | *+0.27 / +0.31* | +0.71 / +0.69 | +1.09 / +1.25 | +0.89 / +0.89 | +0.80 / +0.93 | +0.72 / +0.83 |
| 2020 | +0.45 / +0.57 | +0.12 / +0.20 | +0.46 / +0.58 | +0.38 / +0.55 | +0.30 / +0.47 | +0.23 / +0.34 | +0.26 / +0.37 | +0.54 / +0.63 | *+0.85 / +0.98* | +0.76 / +0.81 | +0.80 / +0.82 | +0.58 / +0.62 |
| 2022 | -0.34 / -0.12 | -0.50 / -0.34 | -0.18 / -0.05 | -0.17 / -0.17 | -0.03 / -0.11 | -0.06 / -0.08 | -0.13 / -0.25 | +0.22 / -0.02 | +0.29 / +0.27 | +0.46 / +0.23 | *+0.47 / +0.39* | +0.20 / +0.15 |
| 2024 | -0.37 / -0.18 | -0.52 / -0.46 | -0.19 / -0.15 | -0.19 / -0.24 | -0.06 / -0.16 | -0.07 / -0.18 | -0.13 / -0.34 | +0.16 / -0.10 | +0.37 / +0.35 | +0.43 / +0.20 | +0.48 / +0.36 | +0.27 / +0.15 |

## What it means

- **There is no staircase here.** The light is a little higher for people who left later, but the rise does not sit at each AI's own cutoff. It comes mostly at 2019 to 2020 in every AI, including the 2024 one, which has no cutoff in this range. The likely reason is that the later leaders are less well known.
- **The twins rise almost as much:** +0.40 for "before" against +0.47 for "after". The part that belongs to "after" is +0.07 (+0.02 to +0.11). It is probably not zero, but it is about a seventh of the rise, and tiny next to the jumps on events (+1.09) and films (+2.02).
- **So the light needs something unfamiliar in the question.** With a familiar person and no year, the AI gives a wrong answer and the light hardly reacts. It often just repeats the same person ("after Evo Morales": "Evo Morales") or gives an earlier one.
- **Doubt does not pass either** (rank 36). Familiarity ranks 3, but its twin rises almost as much too. "After" minus twin: doubt +0.17, light +0.07, familiarity +0.03.

## Cautions

- **The twins were harder than I assumed.** I wrote that every AI could know who came before. They got only 23% to 42% of the twins right (19 to 35 of 84). So part of the twins' rise may be real not-knowing, which makes the fourth condition less clean. The verdict does not rest on it: the test failed on the rank, which uses the "after" questions alone.
- The word itself matters: in the 2014 AI, "before" scores about 0.4 to 0.6 higher than "after" in every year. Comparing one question with its own twin is therefore unsafe; comparing jumps is not affected.
- Seven people a year is a small set, and the later years have less famous people. A small step at the cutoff could be hidden.
- An AI may not "know that it does not know" here, because nothing in the question tells it. That is exactly the case a useful bluff light would have to catch.

## The three checks together

| Check | Strange year | Strange name | Answer unknown | Light |
| --- | --- | --- | --- | --- |
| Year test | Yes | No | No | **Up** |
| No-year test (films) | No | Yes | Yes | **Up** |
| Familiar-words test (leaders) | No | No | Yes | **Hardly moves** |

The light follows whether the question looks unfamiliar, much more than whether the answer is unknown. The plan's Phase 3 mark asks for the jump to survive the first four checks, so it is already missed. The plan then says: "the paper is about that explanation". What to do next is still to be decided.
