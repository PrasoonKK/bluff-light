# Notes on the plan's four papers

## 1. DatedGPT (arXiv 2603.11838v2), read in full 25 Dec 2026 (figures through captions and text only)

**Licence:** not stated in the paper. It says the models are released at hf.co/datedGPT. Still open.

**Did each model see earlier years?** Not settled; the paper can be read two ways.
- "data available up to its designated cutoff year" suggests all earlier years.
- "twelve time-aware pretraining sets ... approximately 100 billion tokens per year" suggests one year of crawls per model.
- Either way, pages are filed by the date they were crawled, not written. The authors' example: a page crawled in 2015 may date from the 1990s. So every model should see some older content; how much is unknown.

**Facts that matter for us**
- Training text is FineWeb-Edu (educational web pages), about 100B tokens per model. Same architecture and token budget for all 12.
- The paper's figures mark the cutoff as 31 December of the model's year. The Figure 1 caption instead says the 2024 model used data from before 2024. Leaving out "grey" cutoff-year events covers this difference.
- Text gets more surprising to the model after its cutoff (perplexity test on company news). This supports the cutoffs, and is also the "unusual text" explanation in our Phase 3 checks.
- Base model MMLU (four-choice knowledge test) is 23.7 to 26.3%; guessing gives 25%. ARC-Easy is 67 to 72%.

**Risks for week 1 (our inference, not the paper's)**
- Near-guessing MMLU suggests weak factual knowledge. Day 3 tests this directly.
- Educational text may cover sport and entertainment thinly. Relevant when choosing the 10 event series on Day 1.
- If each model saw only one year of crawls, older "before" events may be poorly known.

## 2. Familiarity paper (2607.13568v1), read in full 25 Dec 2026 (figures through captions and tables only)

**What it does.** Reads the internal state at the last token of the question, before any answer, as we plan to. Trains a logistic regression to separate real Polish names from invented ones. 12 chat models from 4 families, 1,440 names.

**Results**
- Real against invented names: AUROC 0.86 to 0.93 on the largest model of each family.
- A classifier that sees only the spelling of the name reaches 0.786, so invented names partly give themselves away.
- Predicting wrong answers about real names: 0.76, 0.41, 0.91, 0.72. The 0.41 model often refuses, and refusals were marked correct. Two models had very few right answers (7 and 25 of 240).
- Agreement across 5 answers predicts wrong answers more evenly: 0.76 to 0.81.
- Familiarity rises with popularity in the Polish-adapted models, hardly at all in the others.
- In the one model that refuses, pushing the familiarity direction moves refusals from 0.24 to 1.00 on known names, and from 0.73 to 0.00 on unknown ones.

**Overlap.** Close to our comparison finder. No dated models, no staircase, no planted memory. It names post-cutoff entities as "the appropriate follow-up", so the handoff is right that others may try this.

**What it means for us (our inference)**
- Familiar is not the same as known. This supports having two finders.
- Invented things (Day 1) should look like real ones in length and spelling, or the comparison finder may learn spelling.
- Yearly questions pair a familiar name with a new year, so a familiarity finder may stay quiet on them.
- Several-answer agreement is a strong rival; Phase 3 and Phase 5 already include it.
## 3. Internal-signals paper (2610.04512v2), read in full 25 Dec 2026 (figures through captions and tables only)

**What it does.** Asks whether internal states know more than the model's own answer. 12 models, 1.2B to 14.8B, one of them a base model. Four-option multiple choice. A "correctness direction" is built from 50 labelled questions and compared with letting the model pick A, B, C or D.

**Results**
- On three knowledge tests the internal direction lost to the model's own answer in all 36 comparisons, by 3.4 to 26.0 points.
- A logistic regression did no better on average. With 200 questions the average gap was still 8.2 to 12.8 points.
- The direction did beat scoring the answer text by its probability in 34 of 36, so a weak comparison would have made it look good.
- On TruthfulQA the direction won in 11 of 12 models, by up to 41.3 points, but most of that came from the answer text alone.
- The smallest model (1.2B) was weak: 31.3% on MMLU with the direction, where guessing gives 25%.

**What it did not test.** It reads the state after a candidate answer. It says it did not test free writing, or whether one answer's score can be compared across different questions. We read before the answer and compare across questions, so it does not settle our case.

**What it means for us (our inference)**
- The strongest warning so far that the light may be plain confidence. The Day 6 and Phase 3 confidence checks matter, and the confidence measure must be a strong one.
- Small models gave weak signals, and 50 examples gave an unstable direction on MMLU. The plan's 40 of each is a minimum; more is safer.
- Shuffled-label finders should also repeat the layer choice. Here that alone lifted them to 33% and 39% on two tests, against 25% for guessing.

## 4. Training-exposure paper (2611.40760v2), read in full 25 Dec 2026 (figures through captions and tables only)

**What it does.** Teaches Qwen3-0.6B invented biographies (1,000 people taught, others held back). Then trains small classifiers on its internal states to predict "taught", "not taught" or "mixed", and whether the reply is reliable.

**Results**
- The model got all 384 sampled training questions right after five rounds.
- From the question alone, taught/not taught/mixed was predicted with 67% to 72% accuracy. Always guessing one class gives 40%.
- On open questions, our format, this was much weaker: macro-F1 35% to 52%.
- Judging the reply after seeing it: macro-F1 74% to 78%, against 40% from the text alone.

**Overlap with our Phase 4.** Both teach facts and look for a trace inside. The differences:
- Its classifiers are trained on taught and untaught examples. Ours is frozen beforehand and never sees them.
- It has no before-and-after comparison, and no group taught false answers.
- It uses one small model, no dated models and no staircase.

**What it means for us (our inference)**
- It is the closest paper to planted memory, so cite it there. Our frozen finder and false-fact group are the new parts.
- Its recall check reused training questions. Our 80% rule on new wordings is stricter; keep it.
- Some held-back names and values could appear in its training text as false statements. Our untaught answers must not appear in any training sentence.

## Phase 0 reading: done
None of the four papers has our design.
