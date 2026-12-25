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

## 2. Familiarity paper (2607.13568): selected pages only so far
## 3. Internal-signals paper (2610.04512): not read yet
## 4. Training-exposure paper (2611.40760): selected pages only so far
