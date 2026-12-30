# Our best bot has a braver council (30 December 2026)

**The owner's yes: "Switch to careful", 30 December 2026, 10:54 UTC,** to "Want me to switch your best bot to the careful version now?" It passed its exam at 07:24 UTC the same day ([`RESULTS.md`](RESULTS.md)).

**The version:** the best bot of 27 December 2026 ([`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md)) with other words in its council, `trim-rise-0.02`. The file, its mend, the reading of bets and the thinking are the same to the letter. It sat the exam exactly so, with its mend, and so did the bot before it. In full:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@patched:blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

Its council alone (a test plays it at the table, move for move as the exam's arena does):

```
council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02
```

| | |
| --- | --- |
| `FILE` | `five`, sha256 `836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f`; its small form, all numbers the same: `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` |
| `DIR` | the 200 card groups of `big-tree`, unchanged |
| `MEND` | `five`'s own, sha256 `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` |

**What is new, word by word:**

| Word | What it does |
| --- | --- |
| `pays=0.19` | an open hand, on which the council may play its own way, costs 0.19 big blinds of a player's account (0.06 before) |
| `credit=60` | everybody starts with 60 big blinds of trust (7.5 before) |
| `copies=2` | while others at the table could be bots like ours, the price goes by the square of their number: 25 times as much if all five could be |
| `counts=now` | who could be a bot like ours is asked anew at every move |
| `lent=1` | and the trust is shared too: 12 blinds each if all five could be ours |
| `agree=off` | the average of the four kinds of model decides, no longer the most careful one of them |
| `bluffs=off` | no extra bluffs at all |
| `sizes=agree` | another bet size only where all four see a gain |
| `pull=1:1:0.03` | each model is bent towards what this player really does |
| `rise=0.02` | with every hand it must be a little surer that somebody is weak, so that luck can't make a strong player look weak |

**The exam** ([`RESULTS.md`](RESULTS.md), eighteen free machines, $0), bb/100 over the best bot before it:

| Question | Read |
| --- | --- |
| Weak players, test 1 and test 2 | +21.02 ± 1.03 and +22.45 ± 1.17 |
| **Weak players, both tests** | **+21.73 ± 0.78** (formula +35.89 ± 1.74, amateur +7.70 ± 0.89, learned +21.61 ± 1.27) |
| The same in plain chips | +17.10 ± 1.88 |
| Four strong files, and the three strangers among them | -0.04 ± 0.04 and -0.05 ± 0.05 |
| One strong file alone among five of the bot wins more | +0.01 ± 0.06 |
| The attackers fcpa6 and wide-T | the very same bot to them, 0.00 |

**What the owner was told before his yes:**

- About 20 more per 100 hands from weak players (17 to 22), the same against strong ones; the brave one about 30 more.
- A cheat who has our file takes about 2 per 100 hands from it when it sits alone (3 from the bot before, 17 from the brave one), and about 1 from five of ours (13 before).
- Copies of real people whom it had never met pay it about 48 per 100 hands (38 to the bot before, 44 to the brave one).
- A clever cheat without our file takes nothing from it (6 from the bot before, 21 from the brave one), and a wild bluffer who only acts weak takes nothing either (5 and 21).
- With only two weak players at the table it wins about 1.5 less per 100 hands than the bot before. The next version, which is told that it sits alone, mends that.

**Where the name stands:** `app/play/bots.py` builds it for any file of ours. A test holds this page, the exam's settings and the app together.
