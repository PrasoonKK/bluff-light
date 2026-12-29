# Familiar-words test (Phase 3, third check): DRAFT, waiting for approval

**No AI has seen these questions.** 29 Dec 2026. The plan: "Use 'after' questions made only of familiar words. The light survives if the jump is still there."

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

## The rule (proposed)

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
