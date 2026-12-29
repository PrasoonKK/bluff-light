# Draft: one-page plan for the new direction (29 Dec 2026)

**Status: closed on 29 Dec 2026. This plan was not taken up; the project ended with `report.ipynb`.**

## Update after the teaching test (29 Dec 2026): do not go ahead with this plan as written

Step 2 was tried early. **Verdict: CANNOT TELL** (notes/teaching-test.md). The best clue is that the light reacts about equally to a seen name and to a known answer. So the paper sentence below ("mostly reacting to questions that look unfamiliar") is **not supported**, and must not be used.

| Idea | Standing now |
| --- | --- |
| The light is a bluff detector | Not supported. It reacts to later years and to names merely seen, and it was not shown to add anything to plain confidence |
| The light is mostly familiarity | Not supported. Knowing the answer lowers it further |
| It is a mix of both | Fits everything so far, but the general point is already published |

**Recommendation: C, then D.** Write a short, honest report from what is already done, then move on. The months of work in choice A are not worth it: its likely answer is "a bit of both", which is hard to publish on its own. Choice A below was recommended before this test.

## The paper in one sentence

A bluff detector can look nearly perfect on events after an AI's cutoff and still not be detecting bluffs: it is mostly reacting to questions that look unfamiliar.

## What is known and what would be ours

- **Already published:** internal states show familiarity or recall more than truth (Cheang et al. 2026, Brzezinka 2026). We cannot claim this as our discovery.
- **Ours, as far as the search shows:** the same question given to AIs that differ in cutoff, and one frozen detector tested separately on strange year, strange name and unknown answer.
- **What we must not claim:** that the detector sees *only* familiarity. It still told right from wrong 70% to 82% of the time between equally famous things.

## The weak spot

The key result, "the light hardly moves when only the answer is unknown", rests on one small test: 7 people a year, later leaders probably less famous, and "before" twins the AIs often got wrong. A reviewer would start there.

## The work, in order

| Step | What | Why |
| --- | --- | --- |
| 1. Bigger leaders test | About 20 people a year, matched on fame across years, with twins the 2024 AI gets right. Add a second kind of familiar question | Fixes the weak spot |
| 2. **Planted names (the strongest step)** | Teach an AI in three groups: the **fact**, the **name only** (mentioned, never with the answer), or **nothing**. Then ask the same questions | Separates "I have seen this name" from "I know this answer". It is the plan's Phase 4 with a name-only group added |
| 3. Bigger year test | More facts, with both past and future years | Shows how much a year alone does |
| 4. Other detectors | Plain confidence, agreement across 10 answers, and a second simple detector, on the same questions | Shows whether the problem is wider than our detector |

Steps 1 and 2 decide the paper. Steps 3 and 4 support it.

## Proposed pass marks (to settle before any AI sees a question)

- **Step 1.** Measure how much bigger the jump is at the true cutoffs than on average over all 120 orders. So far: events 0.32 (1.09 minus 0.77), films 0.67 (2.02 minus 1.35), leaders 0.02 (0.47 minus 0.45). Proposed limit: 0.15, about half the events figure. If the whole 95% range is below it, the claim holds. If the whole range is above it, the claim is wrong and we say so. Anything else is "cannot tell". Before locking this, check with made-up numbers that 20 people a year is enough to decide.
- **Step 2.** If teaching the name alone brings the light at least half as far down as teaching the fact, the light is mostly about names. If only teaching the fact brings it down, the light does follow knowing, and the paper changes.

## Time and cost

- Dates are estimates that reuse the old slots: step 1 by 14 Feb, steps 3 and 4 by 14 Mar, step 2 by 11 Apr, writing after that. Phase 5 (modern AI) becomes optional.
- Money: $0 planned. The six AIs are already downloaded.
- **To check first:** whether step 2 can run at all. Teaching a 4-billion-parameter AI does not fit the 4 GB card in the normal way. It may need free Colab, or SmolLM2 instead.
- **To check first:** whether about 20 fame-matched people a year exist. Later years were already thin at 7.

## Choices

| Choice | Good | Bad |
| --- | --- | --- |
| **A. This plan, with planted names (recommended)** | A clear question with an answer either way, and the least like the published papers | Step 2 may be hard on our computers |
| B. Steps 1, 3 and 4 only | Easier and safer | Close to what is published; more likely a workshop paper |
| C. Write up what we have now | Fastest | The key result rests on one small test |
| D. Stop, and move to the phone-photo project | Fresh start | Leaves a useful finding unfinished |

**Why A:** the published papers mostly compare *different* questions or names. Teaching only the name, only the fact, or neither tests the cause directly.

**Biggest risk:** someone else gets there first. Two related papers appeared in the last month. Repeat the search every two weeks.
