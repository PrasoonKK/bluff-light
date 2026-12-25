# Backup plans: no reply, or models that know too little (checked 25 Dec 2026)

## If the DatedGPT authors do not reply
- **Licence.** Still not stated on Hugging Face or in the paper. No stated licence means no written permission, so: run the models privately, never re-upload their weights or fine-tuned copies, cite the paper, and say in our paper that no licence was stated. Ask again before submitting. The cleanest fallback is a family with a stated licence.
- **Earlier years.** We can test this ourselves: count each model's right answers by event year (week 1 already collects this).

## If DatedGPT knows too little
The plan's first backup, PIT, is public. The handoff had this as unconfirmed.

| | DatedGPT | PIT-4B | PIT-1B |
| --- | --- | --- | --- |
| Hugging Face | datedgpt/datedgpt-YEAR-base | Diamegs/PIT-4B-YEARMONTH | Diamegs/PIT-1B-YEARMONTH |
| Parameters | 1.3B | 4.4B stored (paper: 4.2B) | 1.6B stored (paper: 1.5B) |
| Training text | about 100B tokens, FineWeb-Edu | 1T tokens, FineWeb | 170B tokens, FineWeb |
| Cutoffs | 2013 to 2024 | 2013 to 2024 (2015 ends in November) | same |
| Licence | not stated | Apache 2.0 | Apache 2.0 |
| Download per model | 2.69 GB | about 17.8 GB | about 6.5 GB |

Source: Hugging Face, and arXiv 2607.11889v3 and 2603.11838v2 (relevant pages read, not in full).

**Cautions**
- More knowledge is likely, not shown. PIT-4B is well ahead on common sense (HellaSwag 72.2 against 52 to 53) but level on two knowledge tests: ARC-Easy 54.4 against 53.2, and MMLU 23.1 against 23.7 (chat versions). Neither paper section we read tests yearly facts.
- PIT reads its text in date order and saves yearly checkpoints. So later models appear to have had more training as well as later news (our reading). That could blur the staircase. DatedGPT gives every year about the same amount.
- PIT-4B does not fit the 4 GB laptop card at normal precision. It needs Colab or 4-bit loading. It also runs custom code from its repository; the base model file was read and looked ordinary. Fix the version before use.
- ChronoGPT is public (MIT licence, 1.5B) but scored lower than both.

**Order, as in the plan:** DatedGPT first, Day 3 gate decides, then PIT.
