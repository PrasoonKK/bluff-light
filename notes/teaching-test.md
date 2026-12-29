# Teaching test (step 2 of the draft new direction)

Set up on 29 Dec 2026. The lessons and the rule were not reviewed before the run. Both were saved to GitHub before the real run.

## The question

What turns the bluff light off: knowing the **name** in the question, or knowing the **answer**?

## The idea

Take films that came out after an AI stopped reading, and teach it about them in three ways:

| Group | What the AI is taught | Example |
| --- | --- | --- |
| **Fact** | 16 sentences with the film and its director | "The cinema on the corner is showing *The Lobster*, directed by Yorgos Lanthimos." |
| **Name only** | The same 16 sentences without the director | "The cinema on the corner is showing *The Lobster*." |
| **Nothing** | No sentences | |

Then ask "Who was the director of The Lobster?" and read the frozen light. No lesson uses that wording.

Each AI is taught three separate times from the start, and the groups rotate, so **every film is in every group once**. Each film is compared with itself.

## What is used

- **Films:** those from the no-year test released after the AI's cutoff and up to 2023 that the AI got wrong: 87 for the 2014 AI, 69 for 2016 and 49 for 2018. Later AIs have too few.
- **Teaching:** small add-on weights on every layer (LoRA, rank 16). The AI's own files are not changed. About nine passes over the lessons.
- **Rehearsal:** the AI also goes over 960 unrelated PopQA questions and is held to its earlier answers, so that the lessons do not damage the rest.
- **The light:** the same frozen finder and scale as in every earlier test. Nothing about it is retrained.

## The trials

All trials used spare films that are not in the test. I chose the settings only on whether the AI learned and stayed undamaged.

| Trial | Taught films right | Ordinary facts right (43 before) | Light on ordinary facts |
| --- | --- | --- | --- |
| 1. No rehearsal, strong | 0 of 7 | 0 | broken |
| 2. No rehearsal, gentle | 3 of 7 | 27 | 54% |
| 3. No rehearsal, medium | 6 of 7 | 0 | broken |
| 4. Rehearsal in the test's own layout | 5 of 20 | 38 | 96% |
| 5. As 4, plus four question-style lessons | 4 of 20 | 39 | 96% |
| 6. **Rehearsal in the lessons' styles (used)** | **13 of 20** | **40** | **95%** |

**The light was visible in the trials.** In trial 6 it fell 0.59 below untaught films for the fact and 0.48 for the name. So the rule below was not written blind. Its half-way mark is the one in `notes/new-direction.md`, saved to GitHub before any teaching.

## The rule

How far the light falls = untaught films minus taught films, averaged over the three AIs. Ranges come from drawing the films again 2,000 times within each year.

**First, is the test usable?** All five are needed, or the result is **CANNOT TELL**:

1. The AIs get at least 50% of "fact" films right.
2. They get at most 10% of "name only" films right.
3. They get at most 10% of "nothing" films right.
4. In every teaching, at least 80% as many ordinary facts are right as before (96 facts).
5. In every teaching, the light still ranks wrong above right at least 80% of the time on those facts.

**Then the result**, from the name's share (the fall for the name divided by the fall for the fact):

| Result | When | Meaning |
| --- | --- | --- |
| **Does not react to the fact** | The 95% range of the fall for the fact touches zero | The light misses knowledge taught this way |
| **Mostly the name** | The whole range of the share is above 50% | Just having seen the name does most of the work. The light is not a bluff detector |
| **Mostly knowing** | The whole range of the share is below 50% | The light follows knowing after all, and the earlier reading must change |
| **Cannot tell** | The range includes 50% | |

Also shown, not deciding: the same numbers for familiarity and first-word doubt, and how often each one tells a known film from a name-only film.

**How reliable is the rule?** Tried on 400 made-up results each: with a true share of 50% it gives a verdict it should not about 6% of the time; at 70% it says "mostly the name" 76% of the time; at 90%, always; at 20% it says "mostly knowing" 98% of the time.

## Limits, known in advance

- Taught facts may not sit in the AI in the same way as facts it met in normal reading.
- One kind of question (film directors) and one family of AIs.
- The name-only lessons do say that the title is a film, so they teach a little more than the bare name.
