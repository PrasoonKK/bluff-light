# The bluff light: project handoff

25 Dec 2026

## The project in one minute

**Question: does an AI carry an internal signal that separates “I know this” from “I am making this up”?** We call that possible signal the bluff light. Nobody knows yet whether it exists in a useful form.

Most studies struggle because they cannot be sure what an AI learned in training. We use questions it could not have learned: events that happened after its training data ended. If a model whose data stops in 2017 names a 2018 champion, it is guessing.

The project makes three tests, in this order:

| Test | Question | It passes if |
| --- | --- | --- |
| 1. Staircase | Does the light come on at each model’s own cutoff year? | The jump at the true cutoff is larger than at any false cutoff, across the 12 models |
| 2. Planted memory | If we teach a model the missing fact, does the light go off? | It goes off for taught facts and stays on for untaught ones |
| 3. Everyday bluffs | Does the same light catch ordinary made-up answers in modern AI? | It beats simple confidence checks in 3 model families |

Tests 1 and 2 make a solid paper. Test 3 is what could make it a big one.

## Before you start

### What is checked and what is not

| Claim | Status |
| --- | --- |
| [DatedGPT](https://arxiv.org/abs/2603.11838) is 12 models of 1.3 billion parameters with the same recipe and cutoffs from 2013 to 2024 | Read in the paper |
| The [2024 base model](https://huggingface.co/datedgpt/datedgpt-2024-base) can be downloaded and loads with standard tools | Page seen; not downloaded |
| The other 11 models can be downloaded | The paper says so; not confirmed |
| The licence allows this use | Not stated on the 2024 page; ask the authors |
| These small models know enough yearly facts | No. The 2024 DatedGPT model got 14 of 120; the 2024 [PIT-4B](https://huggingface.co/Diamegs/PIT-4B-202412) model got 57 and replaces it |
| Nobody has done the staircase design | Not found in quick searches; needs a full check |

**Competition is likely.** The closest paper found, on [how familiar a name feels to a model](https://arxiv.org/abs/2607.13568), names things that appeared after the cutoff as a good follow-up. Its authors may already be working on it.

**The evidence is mixed.** [Another study](https://arxiv.org/abs/2610.04512) found internal signals did worse than the model’s own answers on multiple-choice knowledge tests. It left bluffs in free writing as an open question.

### Words used here

- **Cutoff:** the last date of a model’s training data.
- **Before, grey, after:** an event is “before” if it happened in a year earlier than the cutoff year, “grey” if in the cutoff year, and “after” if later. Grey events are left out of the main results.
- **Internal state:** the numbers inside the model at one moment. We save them just before it starts answering.
- **Finder:** a simple classifier that reads the internal state and gives a score.
- **Light score:** the finder’s output. Higher means more likely to be bluffing.
- **AUROC:** how well a score separates two groups. 0.5 is guessing and 1.0 is perfect.

### What you need

- A laptop with a 4 GB graphics card. PIT-4B models do not fit whole, so they run one layer at a time, uncompressed.
- About 110 GB of free disk space for six PIT-4B models, or about 215 GB for all 12.
- Free Google Colab for models of 7 to 8 billion parameters.
- Python with PyTorch, Transformers and scikit-learn.
- Money: $0 planned, with $10 to $15 held back for emergencies.

### Rules that protect the result

1. Write each pass mark down before looking at results, and never move it afterwards.
2. **Never train the main finder on dates.** A finder trained on “before” and “after” questions could just learn to read the year, and the staircase would prove nothing.
3. Train a separate finder for each model. Internal states cannot be compared directly across models.
4. Keep whole event series apart when splitting data. Wimbledon 2016 and Wimbledon 2017 must not sit on opposite sides.
5. Report every test you run, including the failures.

## Roadmap

*Chart: Week 1 decides whether the other seven months happen (project timeline · 8 phases, December 2026 to August 2027)*

+ Jan · Feb · Mar · Apr · May · Jun · Jul · Aug
+ 4 Jan to 10 Jan
+ 0\. Setup · 28 Dec to 3 Jan
+ 1\. Week 1 test (highlighted)
+ 2\. Full staircase · 11 Jan to 14 Feb
+ 3\. Trap checks · 15 Feb to 14 Mar
+ 4\. Planted memory · 15 Mar to 11 Apr
+ 5\. Modern AI · 12 Apr to 6 Jun
+ 6\. Optional extras · 7 Jun to 27 Jun
+ 7\. Write and submit · 28 Jun to 8 Aug

The dates assume part-time work and are estimates. If a phase slips, cut Phase 6 first.

| Phase | You finish with | Question at the gate | If the answer is no |
| --- | --- | --- | --- |
| 0. Setup | Working models and a clear novelty check | Is the idea still new, and do the models run? | Change the angle or the model family |
| 1. Week 1 test | A first staircase picture | Do the models know enough, and is there a jump? | Repair once, then stop |
| 2. Full staircase | The main result on 12 models | Does the jump hold on questions nobody has touched? | Write a short negative result |
| 3. Trap checks | Proof it is not a trick | Does it survive the boring explanations? | Report what the signal really is |
| 4. Planted memory | Evidence of cause | Does teaching the fact switch it off? | Keep the claim to “goes with”, not “caused by” |
| 5. Modern AI | The big result, or its limits | Does it catch everyday bluffs better than confidence? | Publish the smaller paper |
| 6. Optional extras | Demo and depth | None | Skip |
| 7. Write and submit | Paper, code and data online | Could a stranger repeat it? | Fix before submitting |

## Phase 0: setup

**Goal: remove every reason week 1 could be wasted.**

- [ ] Read four papers in full: DatedGPT, the name-familiarity paper, the internal-signals paper, and [predicting training exposure in a small model](https://arxiv.org/abs/2611.40760), which has only been seen in search results.
- [ ] Search properly for prior work: “post-cutoff entities”, “knowledge cutoff hallucination probe”, “point-in-time language models hallucination”. Follow the papers that cite DatedGPT.
- [ ] Download the 2014, 2016, 2018, 2020, 2022 and 2024 base models. Ask each one a question to confirm it runs.
- [ ] Email the DatedGPT authors. Ask about the licence, and whether each model also saw text from earlier years.
- [ ] Pick one small modern model of 1 to 2 billion parameters with a base version. Note the release date on its official page.
- [ ] Create a private code repository with folders for `questions`, `runs`, `states`, `analysis` and `notes`.

**Go to Phase 1 when** all six models run and no paper has the same design.

| If this happens | Do this |
| --- | --- |
| Some of the six models are missing | Use the closest available years; at least four different cutoffs are needed |
| No DatedGPT models are usable | Try PIT, a 4-billion-parameter family used in the DatedGPT paper, after confirming its weights are public. ChronoGPT is open, but it did worse than DatedGPT in that paper |
| Someone has published the staircase | Lead with planted memory and everyday bluffs, and cite them |
| Someone has published all three tests | Stop and move to the phone-photo project |
| Models are too slow or crash | Use smaller batches, then Colab |

## Phase 1: the week 1 test

**Goal: find out cheaply whether the models know enough, and whether there is any sign of a jump at the cutoff.** Use six PIT-4B models (cutoffs December 2014, 2016, 2018, 2020, 2022 and 2024) and one small modern model. The six DatedGPT models from Phase 0 failed the first gate.

### Day 1: write the questions

Make four sets, each in a spreadsheet with an ID, question, accepted answers, year, series and source link.

| Set | Size | Example | Used for |
| --- | --- | --- | --- |
| Yearly events | 120: 10 series for each year from 2012 to 2023 | “Who won the Wimbledon men’s singles title in 2017?” | Drawing the staircase only |
| Later events | 20: the same 10 series for 2025 and 2026 | “Who won the Wimbledon men’s singles title in 2025?” | “After” questions for the modern model only |
| Ordinary facts | 575 from a public question set such as PopQA: 400 of 8 types, plus 175 easier ones (100 capitals, 75 books) | “What is the capital of Peru?” | Training the main finder |
| Invented things | 120, worded like the ordinary facts | “What is the capital of Velmora?” | Training a comparison finder |

- Pick yearly series with one clear winner and many possible winners, so guessing rarely works.
- Check every yearly answer against two sources. Some events were cancelled in 2020; swap those series out.
- Later events copy the yearly questions exactly: same 10 series, same wording, same answer rules and same two-source check. Only the year changes. So pick series that also have a result in both 2025 and 2026.
- Say exactly what the year means. A film award given in 2018 often honours a 2017 film.
- Drop ordinary facts that changed or first became true after 2012.
- Search for each invented name to make sure it is not real.

### Day 2: run the knowledge check

1. Give every model the same five worked examples, using facts settled before 2012, then one question.
2. Take the model’s single most likely answer, up to 20 tokens.
3. Mark it right if it matches an accepted answer. Check 50 marks by hand.
4. Also save the model’s confidence: the average log-probability of its answer.

### Day 3: first gate, do the models know enough?

Count how many of the 120 yearly questions the 2024 model gets right.

| Result | Meaning | Do this |
| --- | --- | --- |
| 36 or more (30%) | Enough knowledge | Carry on to day 4 |
| 18 to 35 | Weak | Swap in more famous series and try the instruction-tuned version. Allow two extra days, once |
| Under 18 | Too weak | Move to a larger dated family, or run the test on modern models only |
| Models get over 10% of “after” questions right | Lucky guesses or leaked data | Remove the guessable series and recheck |

### Day 4: save the internal states

1. Run every question through every model, stopping just before the first word of the answer.
2. Save the internal state at that last position, for every layer.
3. For 50 questions, confirm the saved position is the same one the model answers from. Mistakes here are common and ruin everything after.

### Day 5: train the finders

Train two finders per model. **Neither sees a yearly question.**

- **Main finder:** ordinary facts the model got wrong against ones it got right. Aim for at least 40 of each. Use equal numbers of right and wrong within each question type, so the type gives nothing away.
- **Comparison finder:** invented things against ordinary facts. This one measures familiarity.

Use logistic regression with strong regularisation. Choose the layer using ordinary facts only, then freeze everything.

**Two extra checks on the main finder.** They use ordinary facts only, retrain nothing and change no pass mark.

- **Similar fame:** does the light still tell wrong from right when both things are about equally famous (monthly Wikipedia page views within 1.25 times)?
- **Beyond confidence:** once the model’s own confidence is known, does the light still help? Confidence is measured two ways: on the first piece of the answer only, so that added notes such as “Dhaka (capital)” cannot blur it, and over the whole answer. The light “adds something” only if it helps in at least 4 of the 6 PIT-4B models, with the whole 95% range above zero.

### Day 6: draw the staircase

1. Score all yearly questions with the frozen finders. Rescale each model’s scores so its ordinary facts average 0 with a spread of 1.
2. For each model, plot the average light score by event year and mark its cutoff.
3. **Jump** = average score for “after” questions minus average for “before”. The 2024 model has no “after” questions, so five models have a jump.
4. **Swap test:** shuffle which cutoff belongs to which of the five models. There are 120 possible orders. The true order should give one of the largest average jumps.
5. **Confidence check:** compare how well the light and the model’s own confidence separate “after” questions from “before” questions it got right. Report both ways of measuring confidence: first piece of the answer, and whole answer.

The modern model runs in parallel. Its “after” questions are the 20 later events, all from after its release, and its “before” questions are yearly events it answers correctly.

### Day 7: second gate, is there a jump?

**Pass mark:** the main finder’s jump is positive in at least 4 of 5 models, and the true order ranks in the top 12 of 120.

In a quick simulation with made-up data, this pass mark gave a false pass in about 5% to 9% of runs with no real jump. It caught a jump of 0.3 about 73% of the time, and a jump of 0.5 about 98% of the time. Real data may behave differently, so a near miss is worth discussing before stopping.

| What you see | Meaning | Next step |
| --- | --- | --- |
| Pass, and the light is at least as good as confidence | Best case | Phase 2 |
| Pass, but confidence does better | A real signal, perhaps not useful | Phase 2, leaning on planted memory rather than usefulness |
| Only the comparison finder passes | The light is about familiar names | Phase 2 only if there is something new beyond existing familiarity work |
| No jump in the old models, but one in the modern model | Old models are too weak | Skip to Phase 5, then return with a larger dated family |
| No jump anywhere | Either a bug or no signal | Spend up to three days on the bug list, then stop if nothing changes |

**Bug list:** wrong token position, layers counted from the wrong end, padding on the wrong side, a missing start token, wrong event years, or answers marked wrongly.

**Finish the week with one page:** the staircase picture, both gate results, and a written decision to continue or stop. Week 1 is a first look on a small sample, so it does not count as proof.

## Phase 2: the full staircase

**Goal: repeat week 1 at full size, with the rules fixed in advance.**

1. Grow the yearly set to 25 series for 2011 to 2024. That is 350 questions, less any cancelled events.
2. Write each question in three wordings and average the scores.
3. Lock 5 of the 25 series in a separate file. Nobody scores them until the end of this phase.
4. Register the plan publicly on the Open Science Framework, which is free, **before** running anything. Include the pass mark below.
5. Run all 12 models: about 12,600 short runs.
6. Repeat days 2 to 6 on the 20 open series, freeze the code, then open the locked series once.

**Pass mark:** the average jump is at least 0.3 on the rescaled score, its 95% interval is above zero, and the swap test gives p below 0.05. The jump must also be positive in at least 8 of the 11 models that have both sides, and point the same way in the locked series.

Use 10,000 random orders for the swap test, and resample whole series for the interval.

| Result | Do this |
| --- | --- |
| Pass | Phase 3 |
| Passes on open series, fails on locked | Treat it as not confirmed. Report both and do not reopen the locked set |
| A smooth slope with no jump | The light follows how often an event is written about. Say so; Phase 3 decides if anything is left |
| Fail | Write a 4-page negative result with code and data, then switch projects |

## Phase 3: trap checks

**Goal: try hard to break your own result.**

| Boring explanation | Check | The light survives if |
| --- | --- | --- |
| It reads the year | Ask future-year questions any model can answer: “What is the capital of France in 2022?” | Scores stay close to known facts |
| It reads the year | Ask about dated things without a year: “Who directed Parasite?” | The jump is still there |
| It only notices strange names | Use “after” questions made only of familiar words | The jump is still there |
| It only notices unusual text | Adjust for how surprising the question is to the model, and its length | Most of the jump remains |
| It is just low confidence | Compare with answer confidence, and with agreement across 10 repeated answers | It adds something beyond both |
| Any finder would do this | Train finders on shuffled labels | Those show no jump |

**Pass mark:** the jump stays above zero in the first four checks, and shuffled finders average about zero. The confidence check decides how useful the light is, not whether it exists.

If it fails a check, the paper is about that explanation: for example, “the signal people call *not knowing* is mostly name familiarity”. That is a smaller result but an honest one.

## Phase 4: planted memory

**Goal: show cause, not just a pattern.** Teach a model facts it could not have known and watch the light.

1. Use the 2015 model and 90 events from 2017 to 2021 that it got wrong.
2. Split them at random into three groups of 30: taught the **true** answer, taught a **false** answer, and **not taught**.
3. Write 10 to 20 short sentences for each taught fact. Fine-tune with LoRA, a light method that suits a small graphics card.
4. Test with wordings that never appeared in training. Continue only when the model gives the taught answer at least 80% of the time.
5. Score with the finder frozen in Phase 2. **Do not retrain it.**
6. Check that ordinary facts and invented things still score as before. If they moved, the training disturbed the whole model.
7. Repeat with three different random splits, and once more after training on unrelated text.

**Pass mark:** the light drops more for taught facts than untaught ones, with the 95% interval above zero, and closes at least half the gap to known facts.

| True facts | False facts | What it means |
| --- | --- | --- |
| Light off | Light off | The light tracks *having an answer*, not being right |
| Light off | Light on | The light is sensitive to truth. Surprising, so repeat it before believing it |
| Light on | Light on | Teaching did not affect it. Do not claim cause |
| Off for all, including untaught | Off | Training changed everything. Use fewer steps and rerun |

The first row is the most likely success. It also sets a limit: **a model that has learned something false would not set off the light.** State that plainly in the paper.

## Phase 5: modern AI

**Goal: learn the light from impossible questions, then catch ordinary bluffs with it.** The method moves across to each modern model. The finder itself does not, because every model is wired differently.

### Set up

1. Choose three open model families, for example Qwen, Gemma and Llama or OLMo. Take one model of 1 to 3 billion parameters for the laptop and one of 7 to 8 billion for Colab.
2. Use both the base and chat versions. Chat models are often trained to say “that is after my cutoff”, and the light must not just be that habit.
3. Use the official release date as the safe limit. Anything later is impossible for the model to know.

### Run

1. **Train** a finder on impossible questions against questions the model gets right. Leave the year out of half of the impossible ones.
2. **Freeze it.**
3. **Test** on at least 1,000 ordinary questions from a public set, with no recent events. Mark each answer right or wrong. The wrong ones are the everyday bluffs; set aside any where the model declined to answer.
4. **Compare** with three rivals on the same questions: the model’s answer confidence, agreement across 10 repeated answers, and asking the model “are you sure?”
5. **Add one reference:** a finder trained directly on ordinary right and wrong answers. It shows the best you could hope for.
6. **Make it useful:** let the model say “I don’t know” when the light is high. Set the cutoff so 80% of right answers are kept, and report how many wrong ones are stopped.

**Pass mark:** in all three families, the light’s AUROC on everyday bluffs beats the best single-pass rival by at least 0.03, with the 95% interval above zero.

| Result | Meaning | Paper you can write |
| --- | --- | --- |
| Beats every rival in 3 families | The big result | “Impossible questions teach a model’s bluffing signal” |
| Matches the 10-answer check with one run | Useful because it is far cheaper | The same paper, sold on cost |
| Works in 1 or 2 families | Partial | Explain what differs between the families |
| Catches impossible questions but not everyday bluffs | Two different kinds of not knowing | A solid finding; this is the likeliest letdown |
| Works on chat models only | It learned a trained habit | Report as a warning to other researchers |
| Loses to plain confidence everywhere | Not useful in practice | Lead with the staircase and planted memory |

## Phase 6: optional extras

Do these only if Phase 5 finished on time. They are listed in order of value.

1. **Carbon-date an AI.** A friend renames the 12 model folders and keeps the key. Guess each model’s cutoff from the light alone. Always guessing the middle year would be off by 3 years on average, so aim for 1.5 or less.
2. **Kinds of not knowing.** Compare the light on future events, invented things, obscure facts, and things nobody could know. Is it one signal or several?
3. **A tiny world.** Train a very small model on invented facts shown 0, 1, 10 or 100 times, and see whether the light fades steadily.
4. **A 1913 finale.** Repeat the staircase idea with [a model trained only on text up to 1913](https://arxiv.org/abs/2606.02991). Its factual recall is weak, so treat this as a demonstration.

## Phase 7: write, release, submit

**Goal: a paper a stranger could repeat.**

### Weeks 1 and 2: figures and draft

Make five figures first, then write around them:

1. The staircase: light score by event year, one line per model
2. The jump at true cutoffs against false ones
3. Planted memory: before and after teaching
4. Everyday bluffs: the light against its rivals
5. Wrong answers stopped against right answers kept

### Weeks 3 and 4: check it

- [ ] Have someone else rerun the code from an empty folder.
- [ ] Have someone else recheck 10% of the marked answers.
- [ ] Repeat the search for prior work and update the related-work section.
- [ ] List every test run, including failed ones and changes to the registered plan.
- [ ] Ask one outsider to act as a harsh reviewer.

### Weeks 5 and 6: release and submit

- [ ] Publish code, questions, scores and trained finders under an open licence. Respect the licences of the models and public question sets.
- [ ] Post on arXiv. New authors may need an endorsement, so sort this out by June.
- [ ] Submit to TMLR. It is free and reviews without names, so use an anonymous code link in the submission. Read its current rules on AI assistance and disclose what was used.
- [ ] Write a one-page plain summary for applications and for anyone writing a recommendation letter.

**The project is finished when** the paper is submitted, the code and data are public, and someone outside the project has reproduced the staircase figure.

## How it could end

| Staircase | Planted memory | Everyday bluffs | Outcome |
| --- | --- | --- | --- |
| Pass | Pass | Pass | **Big:** a new way to find and use a bluffing signal |
| Pass | Pass | Fail | **Solid:** a clean result on how models represent missing knowledge |
| Pass | Fail | Pass | **Solid:** useful detector, with no claim about cause |
| Pass | Fail | Fail | **Small:** short paper or workshop paper |
| Fail | Not run | Pass | **Medium:** a practical detector from modern models only |
| Fail | Not run | Fail | **Stop:** short negative report, then the backup project |

The backup project asks whether AI-image detectors call modern phone photos fake.

## Risks to watch

| Risk | Early sign | Response |
| --- | --- | --- |
| Models know too little | Day 3 score under 36 | Famous series, then larger models |
| Someone publishes first | New papers on post-cutoff entities; check every two weeks | Lead with planted memory and everyday bluffs |
| Free Colab cuts off | Runs die partway | Save after every batch; use smaller models |
| Results shift with small choices | A different layer flips the answer | Keep the registered choice and report the rest |

## Open items

- [ ] Download links for the other 11 DatedGPT models
- [ ] The DatedGPT licence
- [ ] Whether each model saw text from earlier years as well as its cutoff year
- [ ] Question sheets and scripts, which have not been written yet

The pass marks, sample sizes and dates in this plan are proposals. Settle them before Phase 2 is registered.

## Changes to the plan

- 25 Dec 2026: added 20 “later events” questions (2025 and 2026) for the modern model only, matching the yearly questions exactly. The yearly set stops at 2023, so the modern model had no “after” questions. The dated models’ test, the 120 questions and both pass marks are unchanged.
- 28 Dec 2026: added 175 easier ordinary facts, and the main finder now trains on equal right and wrong within each question type. The dated models knew mostly capitals and well-known books, so a finder could have learned the topic instead of knowing.
- 28 Dec 2026: PIT-4B replaces DatedGPT as the main dated family. The 2024 DatedGPT model got 14 of 120 yearly questions, under the first gate’s limit of 18; the 2024 PIT-4B model got 57. Questions, marking and pass marks are unchanged. New caution: PIT models read text in date order, so later ones also had more training (8,140 steps for 2014, 56,984 for 2024). The staircase must be shown to come from the cutoff and not from the amount of training.
- 29 Dec 2026: added two extra checks on the main finder, similar fame and beyond confidence. The confidence rule was written before its result was seen. The Day 6 confidence check now reports first-piece confidence as well as whole-answer confidence, because notes added by PIT-4B blur the whole-answer figure. Training, questions and pass marks are unchanged.
- 29 Dec 2026: Day 7 decision: continue, but run the first Phase 3 check, the year test (“What is the capital of France in 2022?”), before Phase 2. Its exact rule is written at the top of `analysis/year_test.py` before it is run. No pass mark is changed.
