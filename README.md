# The bluff light

**Does an AI carry an internal signal that separates "I know this" from "I am making this up"?**

**Not a clean one.** We built a detector, the "light", that ranks wrong answers above right ones about 89% of the time on ordinary facts. Four further checks showed that it also reacts to things that are simply unfamiliar. The project ended on 29 December 2026.

**[Read the full report: numbers, charts and code](report.ipynb)**

## What happened

Six AIs were trained the same way, but on text that stops in different years, so we know when each one must be guessing. At first the light looked like a success, stepping up at each AI's own cutoff:

![The light steps up at each AI's cutoff](figures/report-staircase.png)

Then we tried questions where a real bluff light should stay flat. It didn't:

![The light also jumps where it should stay flat](figures/report-overview.png)

| Test | Result |
| --- | --- |
| Tells wrong from right on ordinary facts | About 89%. The AI's plain confidence reaches about 93% |
| Jumps after the cutoff | 5 of 5 AIs, but familiarity and plain confidence do too |
| Easy facts with a late year, answered right | **Failed.** The year alone gives 52% to 80% of the jump |
| Films, no year in the question | Passed, but the film names are new to the AI as well |
| Familiar leaders, only the answer unknown | **Failed.** The control questions rise almost as much |
| Teaching the name only, or the answer too | **Cannot tell.** The AIs learned 41% of the films, and 50% was needed. The best clue is that about half the effect comes from the name alone |

**The lesson:** a detector can score about 90% and still be measuring the wrong thing. Test it on questions where it should stay quiet.

## What is here

| Folder | What |
| --- | --- |
| `report.ipynb` | The final report. It needs only `numpy` and `matplotlib`, plus something to open notebooks |
| `notes/` | One page per test, with its rule and result. `log.md` is the diary |
| `questions/` | Every question, with its sources |
| `runs/` | Every answer and score |
| `finders/` | The trained detectors |
| `analysis/` | The code that asked the AIs and trained the detectors. It needs the AIs themselves and a graphics card |
| `The bluff light project handoff.md` | The original plan |
