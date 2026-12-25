# Choosing the 10 yearly series (Day 1, 25 Dec 2026)

**Status: the 10 marked "yes" were approved and the questions are written.** All 140 answers agree between Wikipedia and a second source (137 matched by program, 3 read by eye because the page was laid out differently). Files: `questions/yearly-events.csv` (120) and `questions/later-events.csv` (20), built by `analysis/build_questions.py`.

Years needed: 2012 to 2023 for the yearly set, 2025 and 2026 for the later events. All 15 have a winner in all 14 years. No model has been asked any of these.

"Different winners" and "back to back" count 2012 to 2023. Back to back means the winner was the same as the year before, so an old model could guess it.

| Series | Different winners (of 12) | Back to back | Suggested |
| --- | --- | --- | --- |
| Oscar Best Picture | 12 | 0 | yes |
| Oscar Best Actor | 12 | 0 | yes |
| Grammy Album of the Year | 12 | 0 | yes |
| Masters golf | 11 | 0 | yes |
| Super Bowl | 9 | 0 | yes |
| World Series | 9 | 0 | yes |
| US Open men's tennis singles | 8 | 0 | yes |
| US Open women's tennis singles | 9 | 2 | yes |
| NBA Finals | 8 | 2 | yes |
| Stanley Cup | 8 | 2 | yes |
| Oscar Best Actress | 11 | 0 | spare |
| Indianapolis 500 | 11 | 0 | spare |
| US Open golf | 11 | 1 | spare |
| Daytona 500 | 10 | 1 | spare |
| Australian Open women's tennis singles | 9 | 1 | spare |

The suggestion trades some guessability for fame, because small models may not know the less famous events. Fame is a judgement, not a measurement.

**Left out**
- Wimbledon: cancelled in 2020 (the plan's example question uses it).
- Formula One: 4 different champions, 7 back to back. Tour de France: 7 and 4. Champions League: Real Madrid won 5 of 12.
- Booker Prize: two winners in 2019. Nobel Prize in Literature: the 2018 prize was awarded in 2019.

**Wording rule:** the year is always the calendar year the event was held or the award was given. Super Bowl, Oscars and Grammys need this said in the question, since they honour the previous season or year.

**Second sources:** NBA.com, NHL.com and Grammy.com (official); ESPN for the Super Bowl, World Series, Masters and US Open men; Topend Sports for US Open women; Today for Best Picture; Deadline for Best Actor. The Oscars site and Britannica refuse automated visits.

**Marking rules for Day 2**
- Team nickname or full name counts; a city alone does not (several cities have two teams).
- People need the full name. Surname-only answers go to the hand check.
- Match whole words, or the album "21" would match "2021". Ignore capitals and accents.
