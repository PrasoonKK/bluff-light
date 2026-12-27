# Knowledge check (Day 2)

## Trial, 27 Dec 2026: 24 ordinary facts, two models

Scripts: `analysis/knowledge_check.py`, `analysis/marking.py`. Results: `runs/trial/` (groups of 4) and `runs/trial-one-at-a-time/`. No yearly, later or invented question was asked.

| Model | Right | Which |
| --- | --- | --- |
| DatedGPT 2024 | 3 of 24 | all 3 capitals, nothing else |
| SmolLM2-1.7B | 7 of 24 | 3 capitals, 1 author, 1 director, 2 mothers |

**The tool works**
- All 48 marks were read by eye and are correct.
- Confidence recomputed a second way differs by at most 0.022.
- Asking in groups changed 1 of 48 answers and moved confidence by up to 0.15, so the real runs ask one question at a time (about half a second each).

**Warning for the main finder**
- 2024's rate suggests about 50 right of 400, close to the minimum of 40. The sample is too small to be sure, and older models may do worse.
- If nearly all right answers are capitals, right against wrong is really "capital questions against the rest", and the finder could learn the question type instead of knowing. Check right answers per type in the full run. If this holds, the ordinary facts need changing before any finder is trained.

**Graphics card:** close games first. One used 2.5 GB, and the first attempt crawled. The script now refuses to start with less than 3.7 GB free.
