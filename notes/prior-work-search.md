# Prior-work search (Phase 0)

Date: 25 Dec 2026. Tools: alphaXiv and OpenAlex.

## What was searched
- alphaXiv: "post-cutoff entities" with "knowledge cutoff hallucination probe"; "point-in-time language models hallucination"; an extra search aimed at Tests 2 and 3 (probes trained on unanswerable questions, fine-tuning new facts).
- OpenAlex: one search by meaning on internal states and post-cutoff hallucination (2023 onward), and all 37 works citing DatedGPT (titles only).

## Verdict
No paper found with the same design: same-recipe dated models, a finder never trained on dates, and a jump at each model's own cutoff. One paper is close (Elbadry et al.). This is a search result, not proof that none exists.

## Closest papers (relevant pages read, not full papers)

| Paper | What it does | How it differs from us |
| --- | --- | --- |
| [Detecting Outdated Knowledge](https://arxiv.org/abs/2605.09195) (Elbadry et al., NeurIPS 2026) | Linear probe on hidden states predicts whether a fact changed after the model's cutoff. Score rises near and after the cutoff. Same prompts given to models with different cutoffs. 6 instruction-tuned models, 4 families. | Probe is trained on drift labels, which depend on dates. Facts that changed (office holders, owners), not one-off events. Different model families, not one recipe. No planted memory. |
| [Graded Entity-Familiarity](https://arxiv.org/abs/2607.13568) (Brzezinka) | Probe for real vs invented entities. Names post-cutoff entities as a follow-up, as the handoff said. | No dated models, no staircase. Close to our comparison finder. |
| [Predicting Training Exposure](https://arxiv.org/abs/2611.40760) (Suslov) | Fine-tunes Qwen3-0.6B on synthetic biographies and predicts whether a fact was shown. | Related to Test 2. No dated models or post-cutoff events. |
| [Geometry of Confabulation and Refusal](https://arxiv.org/abs/2611.01272) (Kazei) | Probes on pre-cutoff and post-cutoff questions. Text features alone predict the cutoff class about 94-95% of the time, because of the year. | No dated model family. Supports our rule of never training on dates, and our year-reading trap checks. |

## Seen in search results, not read
- [Do LLMs Really Know What They Don't Know?](https://aclanthology.org/2026.findings-acl.34.pdf): abstract says internal states mainly reflect knowledge recall rather than truthfulness.
- [Do I Know This Entity?](https://arxiv.org/abs/2411.14257): entity recognition and hallucination.
- [Generalizable Probes for Factual Correctness](https://arxiv.org/abs/2611.39659): relevant to Test 3.
- [How Well Do Pre-Generation Answer Error Probes Transfer?](https://arxiv.org/abs/2611.39575): relevant to Test 3.
- [LLMs Don't Know What They Know](https://arxiv.org/abs/2611.06808): models' knowledge of their own cutoff.

## Not done yet
- Also read in full: arXiv 2605.09195 (below), which is not one of the plan's four.
- DatedGPT read in full (notes/paper-notes.md). The familiarity paper too. Still to read: the internal-signals paper (arXiv 2610.04512) and the exposure paper in full (Phase 0 item).
- Repeat the search every two weeks (plan's risk table).

## Full read: Elbadry et al. (arXiv 2605.09195v2), 25 Dec 2026
All text read, including the appendix (figures only through their captions).

**Method.** 3,511 questions on 4 kinds of changing facts (head of government, head coach, chair, owner), query years 2010 to 2026. Label "drifted" = the holder at the model's cutoff differs from the holder in April 2026. Linear probe on the hidden state at the first answer token, split by fact. 6 instruction-tuned models, 2B to 9B.

**Results that matter to us.**
- Drift probe AUROC 0.80 to 0.93 on post-cutoff query years.
- With all years it scores 0.94 to 0.98: the year in the question is a shortcut.
- Confidence measures and truthfulness or uncertainty probes score 0.49 to 0.56 on the same split.
- The drift direction is nearly perpendicular to their correctness and uncertainty directions.
- A correctness probe catches 29% of stale facts at a 20% check budget, the drift probe 63%.
- Cross-cutoff test on identical prompts: the older model scores higher in 97.5% to 99.8% of pairs.
- Their limits and future work: base models, larger models, other kinds of knowledge, need for drift labels.

**Overlap with our plan.** A hidden-state score that rises around the cutoff (their Figure 1), and a same-question comparison across cutoffs.
**Not in it.** A finder trained without date-derived labels, dated models built from one recipe, one-off events, planted memory, everyday made-up answers.

**Risk for Test 1.** Our main finder learns from right against wrong ordinary facts, close to their correctness probe, which did much worse than the drift probe. Their setup differs (changing facts, chat models, different token position), so it does not settle our case. Plan unchanged.
