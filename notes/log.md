# Project log

## 25 Dec 2026 (Phase 0)
- Searched for prior work and read the closest paper (notes/prior-work-search.md). Plan unchanged.
- Created the local repository, folder layout and env.ps1. Everything the project downloads stays in this folder.
- Created the GitHub repository.
- Models, libraries and caches are kept apart from the project files.
- Checked Hugging Face: all 12 base models (https://huggingface.co/datedgpt/datedgpt-YEAR-base, 2013 to 2024) are listed and not gated, 2.69 GB each. The six for Phase 0 total about 16.2 GB; all 12 about 32 GB. No licence in the metadata of the six Phase 0 models. Nothing downloaded yet.
- Installed: Python 3.14.7, torch 2.14.1+cu130, transformers 5.27.1, scikit-learn 1.10.0. GPU: RTX 3050 Laptop, 4 GB.
- Downloaded the six Phase 0 models (analysis/download_models.py). Versions: 2014 40b51b14fc64, 2016 8f6d90155a97, 2018 8534797ffb98, 2020 cb3b9c005cd0, 2022 1e2f7b5d6a01, 2024 ed8abac3e81b.
- Tested each with "What is the capital of France?" (analysis/check_models.py). All six run, answer Paris, have the start token, and peak at 2.75 GB of GPU memory. No yearly event was asked.
- Read the DatedGPT paper in full (notes/paper-notes.md). Licence not stated; whether models saw earlier years is ambiguous. Plan unchanged.
- Read the familiarity paper in full (notes/paper-notes.md). No dated models or staircase in it. Plan unchanged.
- Read the internal-signals and training-exposure papers in full (notes/paper-notes.md). All four Phase 0 papers are done; none has our design. Plan unchanged.
- Checked backups (notes/backup-plans.md): PIT is public under Apache 2.0, in 4B and 1B sizes. A missing reply from the DatedGPT authors does not block week 1. Plan unchanged.
- Compared small modern models (notes/modern-model.md). SmolLM2-1.7B recommended, not yet approved or downloaded. Found that the 120 yearly questions give a modern model no 'after' events.
- SmolLM2-1.7B approved, downloaded (3.42 GB) and tested: answers Paris, peak 3.44 GB. First test failed because a download filter skipped .gitattributes; filter removed. DatedGPT 2024 rechecked, still passes.
- Plan changed with approval: 20 later-events questions (2025, 2026) for the modern model only, same 10 series and wording as the yearly set. No questions written yet.
- Day 1 started: 15 candidate yearly series, winners for all 14 years from Wikipedia (notes/series-candidates.md, questions/candidate-winners.csv). Final 10 not picked; second source not yet checked.
- Final 10 series approved. All 140 answers agree with a second source. Wrote 120 yearly and 20 later-events questions from one template per series; checks pass (notes/series-candidates.md).
- PopQA downloaded (5.2 MB). Picked 400 ordinary facts settled before 2012 and re-checked against Wikidata; read the picks and removed bad ones; checks pass (notes/ordinary-facts.md).
- Wrote 120 invented questions (15 per type, same wording as the ordinary facts). Searched 176 names, rejected 4, including Velmora, the plan's example. Day 1 question sets are complete (notes/invented-things.md).
- Day 2 started: wrote the knowledge check and marking scripts; marking checks pass. Trial not run yet: a game was using 2.5 GB of the 4 GB graphics card. The script now checks for free memory first.
- Trial done on 24 ordinary facts: 2024 got 3 right (all capitals), SmolLM2 got 7. Marks and confidence verified; questions will be asked one at a time. Warning: right answers may be mostly capitals (notes/knowledge-check.md).
- Asked all seven models the 400 ordinary facts: 46 to 70 right in the dated models, 148 in SmolLM2. Enough for the minimum of 40, but mostly capitals and authors, so a finder could learn question type. 50 marks and 321 near misses read by hand (notes/knowledge-check.md).
- Plan changed with approval: added 175 easier facts (100 capitals, 75 books) in their own file, and the main finder will use equal right and wrong within each type. Read all 175, swapped 4; checks pass. Not asked of any model yet.
- Asked all seven models the 175 easier facts. Matched pairs now 52 to 65 in the dated models (minimum 40) and 140 in SmolLM2. Fame alone (page views) still separates right from wrong well (AUC 0.80 to 0.93), so finders must beat that baseline (notes/knowledge-check.md).
- Day 3 gate: the 2024 model got 14 of 120 yearly questions (under 18 = too weak). It repeats one answer per series, so even the 14 shows no knowledge of years. SmolLM2 got 24 and does use the year. Plan's next step is a larger dated family or modern models only; to be decided (notes/knowledge-check.md).
- PIT-4B 2024 downloaded (17.8 GB) and passed the Day 3 gate: 57 of 120 (36 needed), and it uses the year. Compression broke it, so it runs uncompressed one layer at a time (analysis/layered.py). Knowledge fades for 2021 to 2023. Other PIT models not downloaded (notes/knowledge-check.md).
- PIT-4B is now the main dated family (plan updated with approval). Downloaded 2014, 2016, 2018, 2020 and 2022 (about 89 GB); all six files undamaged (fingerprints match Hugging Face). The five new ones have not been asked anything yet. The earlier models had far less training: 8,140 steps for 2014 against 56,984 for 2024 (notes/knowledge-check.md).
