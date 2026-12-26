# Part 3: played (26 December 2026, 02:43 UTC; this page 02:44 UTC)

**The attacker wide-T wins 172 ± 27 bb/100 less from the lab bot when it searches than from its plain file (z -6.3). A single stranger among five searching bots wins the same as among five plain files (+0.1 ± 1.4).** Both on one small lab file (24 million rounds). It isn't a verdict about our real bot.

**Whose chips.** In both rows the figures belong to the one player who sits alone, not to the bot. A minus is good for the bot. `reading.txt` writes "search" in front of them, which is easy to read the wrong way round (`HERO` in `engine/crates/exam/src/forks.rs` is the seat that sits alone).

| Row | Seed | Hands | By forks, all hands averaged (the figure, rule 4) | Own hand averaged | Chips | Forks minus chips |
| --- | --- | --- | --- | --- | --- | --- |
| `lone`: one S among five that search | 1,318,977 | 2,000 | **+0.08 ± 1.39** | -0.34 ± 3.39 | +20.23 ± 15.37 | -20.15 ± 15.49 (1.3 errors) |
| `wide-t`: the attacker against five that search | 1,318,979 | 1,000 | **-171.99 ± 27.38** | -133.40 ± 44.10 | -178.62 ± 59.42 | +6.62 ± 53.18 (0.1 errors) |

What the lone player wins against search, minus what he wins against the plain file, bb/100 with one standard error over 100 table numbers.

- **The rows are whole:** 100 of 100 numbers each, `odd` is 0, both error files are empty. I worked the figures out a second time from the raw rows: the same.
- **The attacker's gain doesn't hang on a few hands:** 79 of the 100 numbers are below 0, and without the two smallest and two largest it is -165.
- **`lone` can't tell small things:** by its error it leaves room for about 3 bb/100 either way.
- **What the attacker costs.** ± 8 bb/100 on this row would take about 12,000 hands and 19 core hours at this file's speed (5.8 core seconds a hand, five seats think). ± 0.5 would take 4,800 core hours, so an attacker's limit has to be a wide one.
- **Not shown here:** the attacker fcpa6 (the main machine's row), a second training, a full-size file.

**How it ran.** Code of `d3920a9aa` on `claude/exam-thinker-1`, lab files of this machine's own (seeds 1,318,994 to 1,318,996). It finished about an hour late: I had started it with 9 GB of free disk where 20 were asked for, B's last save found no room, and the training stopped at 01:25. It went on at 01:26 from its save of 00:18, before any hand was played. `steps.txt` has the times.
