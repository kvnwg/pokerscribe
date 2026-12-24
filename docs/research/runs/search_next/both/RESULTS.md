# "Both together", read: not shown

24 December 2026, $0, lab files only, six free machines. **Read once, at 19:20 UTC, when all six had finished, by the rule of `PLAN.md`.** 5,880 sessions of 300 hands, none played twice, no illegal move. It adopts nothing.

**The rule's answer: not shown.** Two of its three points hold. At one weak table, `amateur`, a loss of 1 bb/100 against the council alone isn't ruled out.

| Table | Both minus the council | Both minus river search | Lost or won by putting them together |
| --- | --- | --- | --- |
| formula | +0.9 ± 0.7 | +14.0 ± 0.6 | +0.3 ± 0.4 |
| **amateur** | **-0.8 ± 0.8** | +12.6 ± 0.7 | **-1.5 ± 0.5** |
| learned | +2.1 ± 0.8 | +10.6 ± 0.7 | -0.3 ± 0.4 |
| strangers | +1.8 ± 0.3 | +0.2 ± 0.1 | +0.0 ± 0.0 |

± is one standard error, bb/100.

| Asked for | Answer |
| --- | --- |
| 1. At every weak kind above -1 with two errors counted, against each of the two alone | **No.** `amateur` against the council: -0.8 minus 1.6 is -2.4. All five others hold |
| 2. Among strangers ahead of the council by 2.5 errors | Yes, 6.2 errors |
| 3. No illegal move | Yes |

## What it does say

- **Among strangers nothing gets lost.** The council is quiet there (it moved the result by 0.1), so the bot with both simply has river search's gain.
- **At `amateur` river search's gain is gone once the council plays.** It won 1.7 ± 0.6 alone in this match, and 0.2 ± 0.5 on top of the council. The likely reason: where the council acts, its own move is played, not the one search
  found. The other two weak tables don't show such a loss.
- **Against the plain file the bot with both has the highest figure at every table:** +14.7, +14.3, +11.5 and +2.5. The council alone has +13.8, +14.1, +10.9 and +0.1. That is what "not shown" means here: no sign that it is
  bad, but the safety at one table isn't proven.

## My shortcut made this reading weaker, not stronger

The plan took "both minus council" from two matches, because a pilot of 12 sessions said that this would save hands. It was wrong about that. On the real sessions the plain difference swings by 21 a session at `amateur`, not by 38. So
this match alone knows it better than the two together:

| Both minus the council, from this match alone | formula | amateur | learned | strangers |
| --- | --- | --- | --- | --- |
| | +0.9 ± 0.5 | +0.2 ± 0.5 | +0.5 ± 0.6 | +2.3 ± 0.8 |

Read like this, every weak table would hold (`amateur` -0.8 after two errors). **But the rule was fixed before the first hand, and it isn't changed after the result.** The answer stays "not shown".

## What I propose

1. **Nothing for the version after today's exam from this page.**
2. **First find out whether river search wins anything on R4** (`../river/truth/RESULTS.md`, about an hour on 4 free cores, $0). On the outside bot's file it loses. If it doesn't win on R4 either, this
   question is over.
3. **Only then ask again, with the plain difference and fresh seeds.** The same three points, 4,000 sessions at each weak table and 850 among strangers. If nothing is lost or won there, each weak table would pass with a chance of 0.75 to 0.92.
   About 80 core hours, so 3 to 4 hours on six machines (estimated from this match's times).

Raw lines: `lines/`. Again: `python3 read.py lines/lines-*.jsonl --river RIVER/lines-*.jsonl`, with the river match's lines from main (`../river/lines/`). The page it prints: `reading.md`.
