# Teaching test (step 2 of the draft new direction)

Set up on 29 Dec 2026. The lessons and the rule were reviewed after the run, not before, and no problems were found. Both were saved to GitHub before the real run.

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

---

# Results (29 Dec 2026)

Nothing above this line was changed after the run. Nine teachings, three AIs, 205 film-and-AI pairs.

## Verdict by the locked rule: CANNOT TELL

Two of the five conditions failed, so the test is not usable as a verdict.

| Condition | Needed | Got | |
| --- | --- | --- | --- |
| 1. "Fact" films right | 50% | **41%** (2014: 25%, 2016: 28%, 2018: 69%) | **Failed** |
| 2. "Name only" films right | at most 10% | 0% | Met |
| 3. "Nothing" films right | at most 10% | 0% | Met |
| 4. Ordinary facts kept | 80% in every teaching | lowest 86% | Met |
| 5. Light still ranks wrong above right | 80% in every teaching | lowest **79.55%** (2018, teaching 1); the other eight 83% to 93% | **Failed, just** |

**Why the learning fell short.** The trial passed with 40 taught films per teaching. The real test had 58 for the 2014 AI, 46 for 2016 and 32 or 33 for 2018, and the fewer the films, the better the AI learned. That is a likely reason, not a proven one, because the AIs differ too. The trial should have used as many films as the real test.

Every answer marked wrong in the fact group was read again. All really are wrong.

## The numbers

How far each measure falls below untaught films, averaged over the three AIs (95% range):

| Measure | Taught the fact | Taught the name only | Name's share |
| --- | --- | --- | --- |
| **Light** | 0.55 (0.47 to 0.63) | 0.33 (0.27 to 0.38) | 59% (51% to 68%) |
| Familiarity | 0.27 (0.20 to 0.34) | 0.20 (0.15 to 0.25) | 73% (62% to 88%) |
| First-word doubt | 0.80 (0.67 to 0.92) | 0.29 (0.20 to 0.38) | 37% (25% to 49%) |

**Do not read the light's 59% as "mostly the name".** Without the five conditions the rule would have said so. But when a fact is not learned, "taught the fact" is close to "taught the name", and that pushes the share up. The conditions were there to stop exactly this mistake.

## A look the rule did not ask for

Written after seeing the result, so it is a clue, not proof. Split by whether the AI could name the director after the lessons:

| Films | Pairs | Light falls: fact | Light falls: name only | Name's share |
| --- | --- | --- | --- | --- |
| Learned | 75 | 0.82 | 0.41 | 50% (41% to 59%) |
| Lessons given, not learned | 130 | 0.32 | 0.23 | 73% (59% to 92%) |

On the learned films:

- Knowing the director took the light down a further 0.41 (0.32 to 0.50) beyond the name. So the light does react to knowing.
- The name alone, with no answer known, took it down about as much. So the light also reacts to familiarity.
- For plain first-word doubt the name's share was only about a fifth. **The AI's ordinary confidence followed knowing more closely than our trained light did.**
- Of the 75 pairs, 34 come from the 2018 AI, the one that also failed condition 5.

![Chart](../figures/teaching-test.png)

## What it means

- **"The light is a bluff detector" is not supported.** It also goes down for a name the AI has merely seen.
- **"The light is mostly familiarity" is not supported either.** The best clue is a mix, roughly half and half.
- **This corrects the reading of the familiar-words test,** which was put too strongly as "it follows unfamiliar questions, not unknown answers".

## Checks

- Recalculated with separate code from the saved states (`analysis/teaching_recheck.py`): same averages and same verdict.
- Light and familiarity match for every question. Single first-word doubt scores differ by up to 0.06, because the original run rounds the word scores to 16 bits. The averages agree.
- The learned films were picked by the AI's own success, so they may be the easier ones. The name-only figures use the same films, which removes part of that problem.

## Is a repeat worth it?

A repeat with fewer films per teaching would probably reach 50% learned. But if the true share is near half, this rule says "cannot tell" about 93% of the time however well the teaching works. A repeat needs a new rule about the *size* of each part, not about which side of half it falls on. No repeat was run: the stop rule was "unclear: short report and move on".
