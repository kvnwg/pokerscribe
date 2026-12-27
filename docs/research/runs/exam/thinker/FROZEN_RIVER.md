# The bot that thinks on the river: passed on 26 December 2026, and overtaken the same evening

**Our best bot for 35 minutes.** It passed its exam at 21:30 UTC. The owner's yes (26 December 2026, 12:53 UTC, to "if the bot that thinks passes its exam, it becomes our best bot") held for it too, but at 22:05 UTC the bot that thinks on every street passed against it (`FROZEN_EVERY_STREET.md`), so this one never came into the app. No money, no training, no new file.

**The version:** the best bot of 26 December 2026 (`../../council/FROZEN_BIG_RAISES.md`: `big-tree` with the safer council, the mend for tiny bets and the mend for very big raises), nothing in it changed, and where the council has nothing to say, the bot thinks the river through before it moves. In full:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=river&blind=0.2&known=0.01@patched:blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

**As it sat the exam,** without the mend for very big raises, which wasn't on the exam's machines. Without that small file beside the strategy file it also plays so:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=river&blind=0.2&known=0.01@blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1
```

**Do the two go together?** The mend speaks before the flop and the thinking on the river, so they touch in one place: what the thinking believes that the others hold after a very big raise. **Yes** (`with_patch.sh`, 26 December 2026, `results/C/with-patch.txt`; 3,000 hands at `amateur` and 3,000 among five of the outside bot, the two lines written before a hand was played): of 5,692 hands without a very big raise not one came out differently with the mend, and under the council no session of 20 first differed in any other place. In the 308 hands with such a raise the thinking adds neither clearly more nor clearly less than before (-8.8 ± 7.3 big blinds per 100 of them at `amateur`, +1.2 ± 1.2 at the outside bot): too few hands to say more.

`FILE` is `big-tree` (small form, sha256 `05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c`), `DIR` its 200 card groups, `MEND` the file `big-raises.patch` (sha256 `22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed`).

**What the new words do** (`over:` in `engine/crates/search`, the page is `../../one_bot/README.md`):

- `streets=river`: only on the river, in pots of two. It solves the rest of the hand with the hands that the file gives both players, on the bets that were really made.
- `blind=0.2`: a fifth of the time it counts on an opponent whose hands it doesn't know, so that a wrong belief costs less.
- `known=0.01`: never a move that the file makes less than one time in a hundred. The cure for the weak tables, where a free search had thrown chips away.
- `both:A|B`: when the council has moved away from the file, it plays; everywhere else B does.

**The exam** (`README.md` and `kit/`, ten free machines, 26 December 2026, $0; read once by two readers):

| Question | Asked for | Read |
| --- | --- | --- |
| Strong players, four kinds, three of them real strangers | clearly more than our best bot, in both tests, or not behind | **+2.04 ± 0.15** (+1.98 ± 0.22, again +2.11 ± 0.20). The three strangers alone +1.74 ± 0.17 |
| Weak players, three kinds | clearly more, or not behind at any | +0.33 ± 0.19: formula +0.02 ± 0.28, amateur +0.57 ± 0.34, learned +0.40 ± 0.35 |
| Attackers | at most 5 more (usual sizes, against our best bot) and 20 more (every size, against R+) | 7.50 ± 1.07 less, and 15.54 ± 4.59 less |
| One strong file alone among five of it | wins at most 0.75 more than among five of ours | 2.15 ± 0.16 less |
| **Verdict** | | **Passed, 26 December 2026, 21:30 UTC** |

**Beside the exam:**

| Check | Asked for | Read |
| --- | --- | --- |
| A perfect opponent on the river and the turn (`holes/README.md`) | wins no more than from the file | 14.0 ± 0.4 less on the river, 13.0 ± 0.7 less on the turn |
| A cheat who fools the council's notes (`../../one_bot/FOOLED.md`) | wins no more than from today's best | -0.105 ± 0.030 a hand (trap6), -0.023 ± 0.013 (fcpa6) |
| Under the council at the weak tables (`../../one_bot/README.md`) | not behind at any | +0.75 ± 0.08 on average: amateur +0.67, learned +1.11, formula +0.47 (± 0.14 each) |

**What it doesn't do:** it doesn't think before the river, nor in pots of three or more. A perfect opponent still wins 31.5 bb/100 on the river, against 42.4 from the file alone. The one that thinks on every street (`D.md`) sits its own exam.

**Where the name stands:** `app/play/bots.py` (the play table). A test holds this page, the exam's settings and the app together.
