# Internal states (Day 4), 29 Dec 2026

Made by `analysis/save_states.py` (the PIT-4B models run through `analysis/layered.py`). One file per model in `states/`, 843 MB in total, not on GitHub. Running the script again recreates them.

**What is saved.** For each question, the model gets the same prompt as in the knowledge check and stops just before the first word of its answer. The numbers inside it at that last position are saved after every layer, uncompressed (bfloat16).

| Model | Questions | Layers | Numbers per layer | First word matches the real answer | 50 rerun: lowest likeness | One place too early: right first word |
| --- | --- | --- | --- | --- | --- | --- |
| PIT-4B 2014 | 815 | 20 | 4,096 | 695/695 | 0.9997 | 0/50 |
| PIT-4B 2016 | 815 | 20 | 4,096 | 695/695 | 0.9992 | 0/50 |
| PIT-4B 2018 | 815 | 20 | 4,096 | 694/695 | 0.9990 | 0/50 |
| PIT-4B 2020 | 815 | 20 | 4,096 | 694/695 | 0.9988 | 0/50 |
| PIT-4B 2022 | 815 | 20 | 4,096 | 693/695 | 0.9985 | 0/50 |
| PIT-4B 2024 | 815 | 20 | 4,096 | 694/695 | 0.9983 | 0/50 |
| SmolLM2-1.7B | 835 | 24 | 2,048 | 695/695 | 1.0000 | 0/50 |

- **Questions:** 575 ordinary facts, 120 yearly, 120 invented. SmolLM2 also gets the 20 later events, as the plan says. The six DatedGPT models were left out because PIT-4B replaced them.
- **Position check 1:** the last layer's saved state is turned into a next word and compared with how the model's answer began in the earlier run (all 695 questions that have an answer).
- **Position check 2 (the plan's 50 questions):** the first answer word is added, everything is run again without the shared shortcut, and the state one place before that word is compared with the saved one (1 = same direction). One place earlier still gives the wrong word every time, so a mistake would show.
- **The five mismatches are harmless.** Three are the first half of a Polish letter (Ł or Ś), which cannot be shown alone. Two are exact ties between two words (Stephen/King, Stanley/John).
- Invented things and later events have been run up to the answer position only. No answers were written or looked at.
- **Not looked at yet:** nothing has been compared between right, wrong, yearly or invented questions. That starts on Day 5.
