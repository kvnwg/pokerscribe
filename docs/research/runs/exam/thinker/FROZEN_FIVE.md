# Our best bot has a new strategy file, `five` (27 December 2026)

**The owner's yes: "ya", 27 December 2026, 13:52 UTC,** to "Should I make the new bot, with its shield on, your best bot?" (the shield is the mend). It passed its exam at 13:14 UTC the same day (`RESULTS_FIVE.md`).

**The version:** the best bot of 26 December 2026 (`FROZEN_EVERY_STREET.md`) with another strategy file under it, and with that file's own mend for very big raises. The council, the reading and the thinking are the same to the letter. In full:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@patched:blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

**As it sat the exam,** without its mend, as today's best bot sat there without its own. Without that small file beside the strategy file it also plays so:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1
```

| | |
| --- | --- |
| `FILE` | `five`, trained on 26 December 2026 (817,750,000 rounds, sha256 `836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f`). Its small form, all numbers the same: 749,941,327 bytes, sha256 `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` |
| `DIR` | the 200 card groups of `big-tree`, unchanged |
| `MEND` | `five`'s own, 18,115,954 bytes, sha256 `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` (`../../preflop_search/README.md`, part 8). **`big-tree`'s mend doesn't fit this file, and this one doesn't fit `big-tree`** |

**What is new in the file:** its tree of bets. In pots of two it knows five bet sizes on the flop instead of three (half the pot and the whole pot came in), before the flop re-raises of 1.25 and 2 pots beside three times, and a fourth bet of 1.1 pots. Lines that reach the flop alike share one copy, so it has two thirds of `big-tree`'s numbers (`../../next_tree/one_tree/README.md`). It had less practice, 818 million rounds against 1,439 million (`../fourth/RESULTS.md`).

**The exam** (`RESULTS_FIVE.md`, sixteen free machines, $0; read once by two programs), bb/100 over the best bot before it:

| Question | Read |
| --- | --- |
| Strong players, four kinds, three of them real strangers | **+1.22 ± 0.18** (+1.54 ± 0.25, again +0.90 ± 0.26), the three strangers alone +1.42 ± 0.21 |
| Weak players, three kinds | +0.42 ± 0.35: formula +1.32 ± 0.58, amateur +0.03 ± 0.64, learned -0.09 ± 0.57 |
| Attackers | win less than from the same bot without its thinking (10.6 ± 1.7 and 24.2 ± 2.4) |
| One strong file alone among five of it | wins 1.24 ± 0.30 less |
| Over the bot that doesn't think (`big-tree` with the council) | +5.55 ± 0.16 among strong files, +1.98 ± 0.31 at the weak tables |

**What the owner was told before his yes:**

- **The mend wasn't in the exam, on either side.** Alone it passes its own rule: a learner of a million hands wins 31 ± 13 from the file instead of 115 ± 8, and among strong files it changes nothing. Under the council it costs 0.71 ± 0.16 at the weak tables. With it the bot should be about level with the one before it there, and about 0.8 behind at one kind of weak player. Nobody has played that mixture as a whole. A cheaper mend is being tested (part 10 of the same page); if it passes, it takes this one's place.
- **The check for holes was close:** BR6 wins 4.37 more from `five` than from the fixed file R+, 5 are allowed (`big-tree`: 0.48).
- **Never tested:** somebody who plans a whole session ahead.

**Told to him right after it:** that one kind is `learned`, -0.8 ± 0.7 with both mends counted in. With the error that is -2.3, a little past the exam's limit of -2. The exam was read without the mend and passed, and the mend passed its own rule; the two together have no exam of their own.

**Do the mend and the thinking go together on this file?** Yes, at the one table that was looked at (27 December, 14:17 UTC, $0; `results/FIVE/with-mend.txt`, `with_patch.sh`'s program on D's cards): 10 sessions of 300 hands among `amateur`, where 287 hands had a very big raise. In the 2,713 others the thinking alone moves the same with and without the mend, all of them. Under the council the two bots first differ at a hand with a very big raise (6 sessions) or where the council alone differs too (4), never anywhere else. The table with five of the outside bot wasn't played again.

**Beside the exam, all passed:** the hole finder on the river and the turn (`holes/README.md`), and somebody who fools the council's notes (`../../one_bot/FOOLED.md`), both without the mend.

**Where the name stands:** `app/play/bots.py` builds it for any file of ours. A test holds this page, the exam's settings and the app together.
