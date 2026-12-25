# Our own reader of the outside bot's file B

24 December 2026, $0. **It works: over 2.1 million decisions it never once gave a different answer from the bot's own server. B now has a name in
our programs, `plcp:FILE?tables=DIR`, and needs no server any more.**

**A mistake of mine first.** The first run of two checks used the seeds 1,316,800 and 1,316,801. They belong to the exam: the first to its judging
range, the second to its **sealed** range. I hadn't looked them up in `seeds.json`. Only random players played there, no version of ours was seated and
no score was printed, so nothing about any version was learned. But some deals may be the ones a later exam match on those seeds would use.
Both checks were run again on 1,316,912, this bot's own debugging seed. Those are the figures below. **Decided by the manager
that morning: both seeds are left out of the exam for good** (`docs/research/seeds.json`, `engine/crates/exam/README.md`).

## Is it right?

| Proof | What was compared | Decisions | Different |
| --- | --- | --- | --- |
| **1. No strange bets** | Random moves from B's own menu, 15,000 deals, all streets and seats | 238,132 | **0** |
| 1b. Any bets | Random moves of any size, 40,000 deals | 573,546 | **0** |
| **2. Real matches** | The server plays, the reader answers beside it: five B and one of ours, one B among five of ours, among test bots, among calling stations | 1,320,136 | **0** |

"The same" means every chance, to the last digit the server sends (six after the point), and the same move drawn. Together 2,131,814 decisions.

| Where B's answer came from | Proof 1 | 1b | Proof 2 |
| --- | --- | --- | --- |
| Its file | 167,955 | 170,064 | 1,154,820 |
| Its file, after a bet that isn't in its tree | 0 | 268,200 | 92,287 |
| Its simple rule: nothing stored | 70,177 | 38,733 | 72,519 |
| Its simple rule: it can't follow the hand any more | 0 | 96,549 | 510 |

**The simple rule isn't approximated.** It deals 400 random endings, and its random numbers come from the cards themselves. We draw the very same ones. So
there is no distance to theirs to report.

**3. The same matches and sessions again**, with the reader in the bot's seat instead of the server:

| Again | Result |
| --- | --- |
| **All of part 1** (`AS_BASE.md`): 36,000 sessions, 10.8 million hands | 36,000 of 36,000 the same. **2.4 minutes** |
| Yesterday's published small matches (`results/`: legal, self, station) | The same |
| The four matches of proof 2 | The same, except the luck-corrected figures from about the seventh digit on. The server rounds its chances, we don't |
| Attackers: fcpa6 400 deals, wide-T 40 deals | The same, deal by deal |

**Not done: the match of #346** (R4 and R+ among B, 1,000,000 deals). R4's and R+'s files aren't on this machine. Our 452.8 million round file sat in their place.

## How fast is it?

Microseconds, one thread, 300 situations a street, nothing else running.

| Question | Before the flop | Flop | Turn | River |
| --- | --- | --- | --- | --- |
| **All 1,326 hands at a new situation, in memory** | **56** | **154** | **164** | **170** |
| The slowest 1% of them | 130 | 217 | 247 | 256 |
| All hands, one move, the situation just asked before | 4 | 4 | 5 | 6 |
| One hand | 1.2 | 2.1 | 2.4 | 2.9 |
| All hands, first time, partly from disk | 303 | 626 | 512 | 451 |
| All hands, from disk, with the machine busy (worst seen) | 800 | 3,700 | 10,000 | 17,000 |

The last two rows are this machine: 16 GB of memory for a file of 28.3 GB. Over the server all hands would take about 190,000.

| On this machine, 4 cores, $0 | Over the server | With the reader | Our own file, in memory | Promotion size with the reader |
| --- | --- | --- | --- | --- |
| fcpa6, a deal | 0.44 s | **0.024 s** | 0.007 s | 100,000 deals: about 40 minutes |
| wide-T, a deal | 2.3 s | **0.31 s** | 0.17 s | 22,000 deals: about 1.9 hours |
| The council on it, 4 sessions of 300 hands | can't | **23.5 s** | 17 s | |

The promotion sizes are worked out from 1,000 and 100 deals, not run.

## How to use it

```bash
B="B-local-2e10.plcp?tables=data/buckets-200"                        # the file and the folder of its card groups
exam play --arms "plcp:$B" ...                                       # the exam; "council:plcp:$B" puts the council on top
outside-lbr6 --against "plcp:$B" ...                                 # fcpa6 and wide-T
outside-match --strategies "OURS.bps,plcp:$B" ...                    # matches at one table
outside-reader speed "$B" 300 1316912
outside-reader check 127.0.0.1:8391 "$B" menu 15000 1316912 4        # against the server (menu, any, server)
outside-match --strategies "OURS.bps,plcp-check:127.0.0.1:8391;$B" ...   # the server plays, the reader is compared
```

- **The file also comes in 4.2 GB instead of 28.3**, with the same answers and the same name: `SMALL.md`.
- **Same shape as our own files**: it is a `Strategy`, so the programs needed a name and nothing else. "All hands at one situation" is one call.
- **`lbr6` itself can't read it**, `outside-lbr6` can. The battery (`tools/battery.py`) runs `lbr6`, so it refuses the name and says why.
- **Limits**: six players, 100 big blinds each, no ante. Anything else is refused. The file was trained for nothing else.
- **Search from the turn on** on top of it isn't built or tried.
- **Tests**: small files made by the tests, no download. The checks against the server need B and are run by hand.

## Whose work it is

**The code is ours**, written from what we learned of the format. No piece of theirs was copied. Their code is Apache-2.0 (copyright 2026 Marko Kraemer).
**B's weights are Apache-2.0 too**: the model card says `license: apache-2.0` and lists this file. Neither is in our repository.

Code: `engine/crates/outside/src/plcp*`. Raw results: `reader/` (`speed.json`, the two checks, and `raw.tar.xz` with the matches, part 1, the attackers and
the first run on the wrong seeds).
