# The safer council with the mend for very big raises: our best bot since 26 December 2026

**The owner's yes: 26 December 2026, 12:53 UTC,** to "it goes into your best bot if its last check passes". The last check passed at 13:10 UTC. No money, no gate changed. New is one small file beside the bot's own.

**The version:** the bot of `FROZEN_TINY_FIRST.md`, nothing in it changed, and one word more. In full:

```
council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5
```

- **FILE** is `big-tree-small`, 988,522,300 bytes, sha256 05a2ae68...
- **MEND** is `big-1319016.patch`, 14,931,946 bytes, sha256 `22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed`. It belongs to this FILE and to no other. It is a piece of our bot, so it lies in no repository that anybody can read.

**What it does.** Our file learned to open to 2.5 blinds and to re-raise to 3 times the bet. It answered a raise to 6 blinds as if it were one to 2.5, and whoever found that out took a lot from it. The mend holds 7,830 lines of betting before the flop with bigger raises in them, and our answer with every hand. They were learned in 150 minutes beside the finished file, which wasn't touched. **It speaks only once somebody has raised to 1.6 times our largest size there or more:** 4 blinds as a first raise, 4.8 times as a re-raise, 3.6 times as a third raise. After the flop, and against everybody who raises as our file does, nothing changes.

**What was checked** (`../preflop_search/README.md`, part 7; bb/100, ± is one standard error; the rules were written before the hands):

| Check | Asked for | Read |
| --- | --- | --- |
| A learner who starts with nothing and may bet any size, 100,000 hands, file alone | less than from the plain file | **110 ± 13** instead of 247 ± 19 |
| The same with a million hands | less | **339 ± 6** instead of 488 ± 9 |
| The same with a million hands, **the mend and `tiny-first` together** | beside the bars | **+11 ± 11** |
| A learner with many sizes only before the flop, a million hands, the mend alone | less | **+20 ± 7** instead of 389 ± 12 |
| The attacker with every size (wide-T), 22,000 deals | no more | **134.5 ± 4.6 less** (176.7 instead of 311.2) |
| Weak tables, file alone, 300,000 hands a kind | no kind down to -2 | formula -0.02 ± 0.01, amateur +0.07 ± 0.05, learned +0.25 ± 0.10 |
| Among the outside bot, 600,000 hands | not behind | +0.11 ± 0.03 |
| Among copies | no change | none |
| Weak tables under the council | no kind down to -2, less 2 errors | formula -0.09 ± 0.09, learned +0.47 ± 0.71, **amateur -1.02 ± 0.64 at the first asking (a no: -2.29), -0.51 ± 0.56 at the second, on 48,000 fresh hands (a yes: -1.64)** |

**What to know about it:**

- **The last check was a second asking.** The rule for it was written before its first hand. Both readings lie a little below zero, together -0.60 ± 0.48. So it may cost something against amateurs, about 1.5 bb/100 at the most, and it closes a hole of hundreds against somebody who has found it.
- **The two checks under the council were played without `tiny-first`.** The one speaks before the flop, the other after it.
- **Not closed:** re-raises to 5 times still pay a little (+1.25 ± 0.07, before +2.93), and what a learner with ten million hands finds against both mends hasn't been tried.
- A second training from another seed is being made, to see how much hangs on the luck of one.

**Where it stands:** `app/play/bots.py` (the play table). If a file `big-raises.patch` lies in the folder of the strategy file, our bot plays with it, alone, under the council and under the search. If it doesn't, it plays as before (`FROZEN_TINY_FIRST.md`). A test holds this page and the app together. The engine must be from 26 December 2026, 11:33 UTC or later (`PLAY_TABLE` 3); the scripts that build it see to that.
