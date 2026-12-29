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
- All four of the plan's papers are read in full (notes/paper-notes.md). None has our design.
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

# Second search: has our finding been published? (29 Dec 2026)

Tools: alphaXiv (4 searches), OpenAlex (8 wordings, 526 results, first 200 titles read), one web search. For each paper below, the relevant pages were read, not the full paper.

**The finding searched for:** detectors that read an AI's internal state react to unfamiliar-looking questions, much more than to not knowing the answer.

## Verdict

**The general idea is already published. Our way of showing it was not found.** This is a search result, not proof that none exists.

| Paper | What it already shows | What it does not do |
| --- | --- | --- |
| [Do LLMs Really Know What They Don't Know?](https://arxiv.org/abs/2510.09033) (Cheang et al., Findings of ACL 2026). **The closest** | Internal states mainly show whether the AI is recalling something it learned, not whether the answer is true. Detectors score 0.81 to 0.93 when the wrong answer has no link to the subject, but 0.57 to 0.69 when it does. Two models | No cutoffs, no dated models, no test of years against names |
| [Does Bielik Know What It Doesn't Know?](https://arxiv.org/abs/2607.07670) (Brzezinka) | Familiarity of a name and being right are different things. Familiarity is easy to read (0.95 to 1.00); right against wrong within known names is much harder and patchy | No cutoffs or dated models. Right against wrong tested on 42 athletes only |
| [When Bias Pretends to Be Truth](https://arxiv.org/abs/2511.07318) (Wang et al.) | Internal detectors and confidence both fail when a wrong answer comes from a strong habit, such as a surname suggesting a country | Nothing on cutoffs or familiar questions |
| [Geometry of Confabulation and Refusal](https://arxiv.org/abs/2611.01272) (Kazei) | Warns that "after the cutoff" and "does not know" get mixed up. The question text alone predicts the cutoff group about 94% to 95% of the time | Different questions before and after, not the same question given to AIs with different cutoffs |
| [Detecting Outdated Knowledge](https://arxiv.org/abs/2605.09195) (Elbadry et al., read in full earlier) | The year in the question is a shortcut. Same question given to AIs with different cutoffs | Trained on labels that come from dates; models are not one recipe |
| [Diagnosing Correctness Probes](https://arxiv.org/abs/2607.16799) (Lu) | When being right and the AI's own opinion of its answer disagree, detectors follow the opinion | Reads the state after the answer; no cutoffs |
| [PARALLAX](https://arxiv.org/abs/2605.17028) (Hussain and Kantarcioglu) | Much reported progress in detecting made-up answers comes from how the test sets were built | About answers placed in the prompt, not familiarity |
| [LLM Knowledge is Brittle](https://arxiv.org/abs/2510.11905) (Haller et al.) | True against false gets harder to read as wording looks less like the training text | Changes the wording, not what the AI knows |
| [Do LLMs Know What They Have Seen?](https://arxiv.org/abs/2612.00380) (Lehmann, 30 Nov 2026) | Teaches invented facts while keeping name mentions equal. The AI learns the answers, but its stated familiarity hardly moves | Mostly asks the AI for ratings. Its one internal detector tells 4 from 16 repeats; it is not a bluff detector |

**On the other side:** [No Answer Needed](https://arxiv.org/abs/2509.10625) (Moreno Cencerrado et al.) reads the state before the answer, as we do, and reports a real signal of being right that carries over to other fact sets (but not maths). It does not test familiarity separately. [How Well Do Pre-Generation Answer Error Probes Transfer?](https://arxiv.org/abs/2611.39575) finds weak carry-over between medical question sets (0.62 down to 0.56).

## What still looks new in our work

1. The **same question** given to AIs built from one recipe that differ in cutoff. The words stay fixed; what the AI could have read changes.
2. A detector trained the usual way, on right against wrong, that looks excellent on after-cutoff events (99.5%) and then fails once the strange year and strange name are taken away.
3. Year, name and answer tested **separately** with one frozen detector.

## Seen, not read

- [Generalizable Probes for Factual Correctness](https://arxiv.org/abs/2611.39659), [Do I Know This Entity?](https://arxiv.org/abs/2411.14257), "Are Hallucination Probes Evaluated Correctly?", "Do Correctness Probes Transfer?" (Duan 2026), [Probe Hygiene](https://arxiv.org/abs/2612.16903). Read these before writing any paper.
