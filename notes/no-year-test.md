# No-year test (Phase 3, second check): DRAFT, waiting for approval

**No AI has seen these questions.** 29 Dec 2026. The plan: "Ask about dated things without a year: Who directed Parasite? The light survives if the jump is still there."

## The questions

`questions/no-year.csv`: 140 questions, all "Who was the director of ...?", the same wording as the director questions in the ordinary facts.

- 120 films, ten for each year from 2012 to 2023, the staircase's years. Another 20 from 2025 and 2026 are for SmolLM2 only.
- No year or other number appears in any question.
- Year and director agree in two sources: Wikidata (first release) and Wikipedia's one-line description. One director per film, and no director is used twice.
- Fame is matched: each year's films are covered by about 29 language versions of Wikipedia on average. 2018 (24.7) and 2020 (26.4) are a little lower.
- Left out: films whose Wikipedia page needs a label such as "(2019 film)" because something else has the same name. That includes Parasite. Also left out by hand: remakes and known brands, titles used earlier elsewhere, real people in the title, and titles that name the director. All 365 candidates and each reason are in `questions/film-candidates.csv`.

## The rule (proposed)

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
