# Our best bot thinks on every street after the flop (26 December 2026)

**Our best bot until 27 December 2026.** Since then the same bot stands on a new strategy file: `FROZEN_FIVE.md`.

**The owner's yes: 26 December 2026, 12:53 UTC,** to "if the bot that thinks passes its exam, it becomes our best bot". It passed at 22:05 UTC. No money, no training, no new file.

**The version:** the best bot of 26 December 2026 (`../../council/FROZEN_BIG_RAISES.md`: `big-tree` with the safer council, the mend for tiny bets and the mend for very big raises), nothing in it changed, and where the council has nothing to say, the bot thinks the hand through on the flop, the turn and the river before it moves. In full:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@patched:blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

**As it sat the exam,** without the mend for very big raises, which wasn't on the exam's machines. Without that small file beside the strategy file it also plays so:

```
both:council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@blueprint:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1
```

**Do the two go together?** The mend speaks before the flop and the thinking after it, so they touch in one place: what the thinking believes that the others hold after a very big raise. **Yes** (`with_patch.sh`, 26 December 2026, `results/D/with-patch.txt`; 3,000 hands at `amateur` and 3,000 among five of the outside bot, the two lines written before a hand was played): of 5,692 hands without a very big raise not one came out differently with the mend, and under the council no session of 20 first differed in any other place. In the 308 hands with such a raise the thinking adds neither clearly more nor clearly less than before (-8.9 ± 10.4 big blinds per 100 of them at `amateur`, +41.3 ± 17.2 at the outside bot, where they were only 21): too few hands to say more.

`FILE` is `big-tree` (small form, sha256 `05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c`), `DIR` its 200 card groups, `MEND` the file `big-raises.patch` (sha256 `22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed`).

**What the new words do** (`over:` in `engine/crates/search`, the page is `../../one_bot/README.md`):

- `streets=flop+turn+river`: on these three streets, in pots of two. It solves the rest of the hand with the hands that the file gives both players, on the bets that were really made. On the flop and the turn it looks a street ahead and lets the file play from there.
- `live=...`, `live-turn=...`, `iters=...`, `stop=0.004`: how fine that look ahead is and when it is good enough. Frozen, never tuned on an exam.
- `blind=0.2`: a fifth of the time it counts on an opponent whose hands it doesn't know, so that a wrong belief costs less.
- `known=0.01`: never a move that the file makes less than one time in a hundred. The cure for the weak tables, where a free search had thrown chips away.
- `both:A|B`: when the council has moved away from the file, it plays; everywhere else B does.

**The exam** (`D.md`, `README.md` and `kit/settings-D.json`, sixteen free machines, 26 December 2026, $0; read once by two readers):

| Question | Asked for | Read |
| --- | --- | --- |
| Strong players, four kinds, three of them real strangers | clearly more than our best bot, in both tests, or not behind | **+2.11 ± 0.16** over `C` (+2.34 ± 0.21, again +1.88 ± 0.24), the three strangers alone +1.94 ± 0.18. Over the bot that doesn't think +4.06 ± 0.15 |
| Weak players, three kinds | clearly more, or not behind at any | +0.73 ± 0.28 over `C`: formula -0.29 ± 0.48, amateur +1.40 ± 0.55, learned +1.09 ± 0.40. Over the bot that doesn't think +1.33 ± 0.33 |
| Attackers | at most 5 more (usual sizes, against our bot that doesn't think) and 20 more (every size, against R+) | 8.62 ± 1.60 less, and 21.96 ± 4.86 less |
| One strong file alone among five of it | wins at most 0.75 more than among five of `C` | 2.17 ± 0.20 less |
| **Verdict** | | **Passed, 26 December 2026, 22:05 UTC** |

**Beside the exam:**

| Check | Asked for | Read |
| --- | --- | --- |
| A perfect opponent on the river and the turn (`holes/README.md`) | wins no more than from the file | river 14.9 ± 0.8 big blinds per 100 hands less, turn 16.6 ± 1.3 less: no hole |
| A cheat who fools the council's notes (`../../one_bot/FOOLED.md`) | wins no more than from today's best | -0.10 ± 0.08 big blinds a hand (trap6), +0.01 ± 0.06 (fcpa6), 0.3 and 0.9 bb/100 over a session at the most where 5 are allowed |
| Under the council at the weak tables (`../../one_bot/README.md`) | not behind at any | +1.67 ± 0.41 on average, behind at none |

**What it doesn't do:** it doesn't think before the flop, nor in pots of three or more. It guesses the others' cards by our own file, and one time in five it reckons with any hand. Against strong players who play otherwise than our file that guess is its weakest place (`../../strong_guess/`, `../../real_strong/`).

**The one before it:** `C`, the same bot thinking on the river alone (`FROZEN_RIVER.md`). It passed its own exam 35 minutes earlier, and this one was held against it.

**Where the name stands:** `app/play/bots.py` (the play table). A test holds this page, the exam's settings and the app together.
