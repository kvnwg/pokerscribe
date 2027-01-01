# Our best bot where nobody else at the table is ours (31 December 2026)

**The owner's yes: "Switch to the new bot", 31 December 2026, 05:12 UTC,** to "Should the new bot become your best bot now?" It passed its exam at 04:59 UTC ([`RESULTS.md`](RESULTS.md)).

**The version:** the best bot of 30 December 2026 ([`../braver/FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md)) with other words in its council, and two small parts beside it. The file, its mend and the reading of bets are the same to the letter. **It may sit only where no second one of ours does.** At every other table the best bot of 30 December plays. In full:

```
both:hands=posterior@river:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&unless=lost@patched:blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

Its council alone (a test plays it at the table, move for move as the exam's arena does):

```
council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off
```

| | |
| --- | --- |
| `FILE` | `five`, sha256 `836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f`; its small form, all numbers the same: `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` |
| `DIR` | the 200 card groups of `big-tree`, unchanged |
| `MEND` | `five`'s own, sha256 `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` |

**What is new, word by word:**

| Word | What it does |
| --- | --- |
| `pays=0.19` | as before: at the door that our best bot had, an open hand costs 0.19 big blinds of a player's account |
| `credit=60` | as before: everybody starts with 60 big blinds of trust there |
| `copies=2` | as before |
| `counts=now` | as before |
| `lent=1` | as before |
| `agree=off` | as before |
| `bluffs=off` | as before |
| `sizes=agree` | as before |
| `pull=1:1:0.03` | as before |
| `rise=0` | at the new door the council must be 95% sure that a player isn't one of our kind, all evening the same |
| `door=0.02` | the old door stays beside the new one, with its line that rises by 0.02 a hand: wherever our best bot would be open, this one is too |
| `fits=10:0.2` | the lock: the new door is shut to whoever none of our four kinds of weak models explains, by more than 10 bits of surprise and so many a hand |
| `shout=1` | the cap: at the new door no single hand may say more than 1 for "not like us" (the logarithm of the odds) |
| `ahead=12:2` | it plans: when it tries out a move against weak players, it asks itself again at every later move of its own |
| `trust=10:0.2` | but only while one of our kinds of weak players explains everybody still in the hand, and nobody has just sat down |
| `shared=off` | it is told that nobody else at the table is one of ours, so it doesn't save trust for the others |
| `hands=posterior@river:` | on the river its thinking starts from the council's guess of the others' cards |
| `unless=lost` | after a fourth raise that is called, it doesn't call the last 40 blinds with anything |

**The exam** ([`RESULTS.md`](RESULTS.md), seventeen free machines, $0), bb/100 over the best bot of 30 December:

| Question | Read |
| --- | --- |
| Mixed tables, two or three weak ones of five: a clear win in both tests | **+13.71 ± 0.81** (+15.60 ± 1.14 and +11.81 ± 1.15) |
| Five strong strangers (0.75 behind allowed, error included) | +0.03 ± 0.10 |
| Five weak ones: `formula`, `amateur`, `learned` | +44.06 ± 3.40, +36.94 ± 3.05, +18.87 ± 2.29 |
| Attackers who know our file | `fcpa6` wins 1.38 ± 0.54 less than from the bot before, `wide-t` 22.5 ± 3.1 less than from the bot before too |

**What the owner was told before his yes:**

- It wins about 33 more per 100 hands at tables full of weak players (from about 63 to about 96), about 14 more where weak and strong ones are mixed, and the same among strong ones.
- It takes up to about a second longer on some moves.
- A strong player who has a copy of our bot's files and pretends to be weak could win about 4 per 100 hands more from it than from the bot before, possibly 10. A longer check of this was still running, until about 15:00 UTC the same day.
- It only plays right where no second bot of ours sits at the same table.
- The bot before stays saved, so that it can be switched back if the last check goes badly.

**Decision speed** (reported, never a gate), measured on 31 December 2026 at 06:20 UTC on a Mac with 8 cores and 8 GB of memory, all cores used: `tools/play/seconds_a_move.py --against amateur --hands 94`, the bot alone among five of them, 167 moves. Seconds a move:

| | Half under | 95% under | 99% under | Longest |
| --- | ---: | ---: | ---: | ---: |
| **All moves** | 0.31 | 1.94 | 3.42 | 3.43 |
| Before the flop | 0.26 | 1.81 | 2.33 | 2.33 |
| Flop | 0.61 | 3.42 | 3.43 | 3.43 |
| Turn | 0.22 | 1.27 | 1.67 | 1.67 |
| River | 0.04 | 0.35 | 0.35 | 0.35 |

The table opened in 19.3 s. The bot has no time limit, so it has no fallbacks and misses no deadline. It plans its later moves only once it knows the others, so in a longer evening more of its moves take the longer time.

**Where the name stands:** `app/play/bots.py` (`ALONE`) builds it for any file of ours, for the adviser at a table of weak players. No chair at any table gets it. A test holds this page, the exam's settings and the app together.
