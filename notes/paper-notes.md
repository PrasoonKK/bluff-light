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
## 3. Internal-signals paper (2610.04512): not read yet
## 4. Training-exposure paper (2611.40760): selected pages only so far
