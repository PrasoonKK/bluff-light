# Choosing the small modern model (25 Dec 2026)

**Status: SmolLM2-1.7B approved, downloaded and tested on 25 Dec 2026.** Version effd688a1292; file fingerprint matches Hugging Face. Answers Paris, peak 3.44 GB of GPU memory for one question. Its tokenizer adds no start token (DatedGPT's does), so do not assume one when saving states.

The plan asks for 1 to 2 billion parameters, a base version and an official release date. It also has to know enough facts and fit a 4 GB graphics card.

| Base model | Parameters | Download | TriviaQA (base) | PopQA (chat version) | Date | Licence |
| --- | --- | --- | --- | --- | --- | --- |
| **SmolLM2-1.7B** | 1.7B | 3.42 GB | **36.7** | **16.4** | weights last changed 30 Oct 2024 | Apache 2.0 |
| Qwen2.5-1.5B | 1.5B | 3.09 GB | 20.9 | 15.5 | page created 15 Sep 2024 | Apache 2.0 |
| Llama-3.2-1B | 1.2B | 2.47 GB | 28.1 | 13.8 (listed as "Llama 3.1 1B") | page created 18 Sep 2024 | Llama licence, needs access approval |
| OLMo-2-0425-1B | 1.5B | 5.94 GB | not found | 12.9 | released 1 May 2025; data cutoff Dec 2023 | Apache 2.0 |
| Gemma-3-1b | 1.0B | 2.00 GB | not found | 9.6 | page created 20 Feb 2025 | Gemma licence, needs access approval |
| Qwen3-1.7B | 1.7B | 3.44 GB | not found | not found | released 29 Apr 2025 | Apache 2.0 |

Also looked at: granite-4.0-1b-base (released 28 Oct 2025, no fact-quiz score found). Qwen3.5-2B (2.3B) and Gemma-4-E2B (5.1B) are over the size limit.

Sources: Hugging Face pages and file history. TriviaQA from the SmolLM2 paper (arXiv 2502.02737, table 4), written by SmolLM2's own makers. PopQA from Ai2's OLMo 2 1B page, written by a competitor. Olmo date from allenai.org/olmo/release-notes; Qwen3 date from the Qwen3 GitHub page.

**Why SmolLM2**
- Best score on both fact quizzes, including the one published by a competitor.
- Same Llama design as DatedGPT, with the same 24 layers and state size of 2,048, so the same code should work.
- Oldest usable file date after Qwen2.5 and Llama, so all of 2025 and 2026 is safely "after".

**Cautions**
- No official announcement date found. The file history shows the weights have not changed since 30 Oct 2024, which is the limit that matters. Count only events from 1 Jan 2025 as "after".
- 3.42 GB on a 4 GB card is tight. Use small batches; if it fails, Colab.
- Runner-up: OLMo-2-0425-1B, which has an official release date and a stated data cutoff, but knows fewer facts.

**Gap in the plan, settled 25 Dec 2026.** The 120 yearly questions stop at 2023, so the modern model had no "after" questions. Approved: 20 later events (the same 10 series, 2025 and 2026), worded exactly like the yearly ones, for the modern model only.
