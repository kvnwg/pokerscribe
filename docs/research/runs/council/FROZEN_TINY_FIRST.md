# The safer council with the mend for tiny bets: our best bot since 26 December 2026

**The owner's yes: 26 December 2026, 09:28 UTC,** to "May I build the tiny-bet fix into your best bot, if its last three checks show no loss?" The three checks stand below. No money, no training, no new file: one word more in the name.

**The version:** the council of `FROZEN_PAYS.md` on `big-tree`, nothing in it changed, and one word more for how the file reads bets it never learned. In full:

```
council:FILE?tables=DIR&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5
```

**What the word does** (`ReadRules` in `engine/crates/blueprint/src/table_play.rs`; the study is `../adapting/README.md`, "A free mend for the tiny bets"): the first bet of a street after the flop, when it is far smaller than any the file learned, is read as a check, and folds to it are cut to what its price deserves. Whoever only makes bets that the file knows never meets it.

**Why:** the file folded to a bet of one big blind as if it were a third of the pot. Ordinary people who are told so took 34 bb/100 from it.

| Check | Asked for | Read |
| --- | --- | --- |
| Ordinary people who know the trick, file alone | the trick is worth nothing any more | the file wins **+26.7 ± 0.8** instead of losing 7.6 ± 0.7 |
| Ordinary people as they always play, file alone | no loss | **+0.94 ± 0.19** |
| The exam's weak kinds, file alone | no loss at any | amateur -0.04 ± 0.05, folk +1.13 ± 0.14, learned +0.33 ± 0.06, formula 0 |
| A learner with a million hands and any size after the flop | far less | **-24 ± 3** instead of +257 ± 4 |
| **1. Copies of the file** | no loss | **0 to the last digit** in 300 sessions: they never make such a bet |
| **2. The attacker with every size (wide-T)** | no loss | 57.9 ± 3.3 less from the mended file: 270.5 instead of 328.4 (22,000 deals) |
| **3. The attacker with the usual sizes (fcpa6)** | no loss | 0 exactly (100,000 deals: this attacker never bets so small, so the word never speaks) |
| The whole best bot, with the word and without it | beside the bars | people as they always play +0.1 ± 0.9 (36.5 against 36.3); people who know the trick: it wins 37.9 ± 3.9 instead of 13.7 ± 3.3, +24.2 ± 2.6; people with tiny bets and big raises: 30.3 ± 4.5 instead of 0.0 ± 3.9, +30.3 ± 3.5 (100 sessions of 1,000 hands) |

**What it doesn't mend:** very big raises before the flop. A learner who may use any size there still wins 372 ± 12 from five of the file. The patch for them (`docs/research/runs/preflop_search/README.md`, part 7, still on claude/trainer-average-1) is a decision of its own.

**Where the name stands:** `app/play/bots.py` (the play table). A test holds this page, `FROZEN_PAYS.md` and the app together. The exam's own reading for strangers and for the fixed file R+ (`tools/exam/make_config.py`) stays as it was.

**The engine at home has to be built again:** one from before 26 December 2026 doesn't know the word. The table says so by itself, and the script that builds it no longer takes an old one for good (`PLAY_TABLE` in `engine/crates/py/src/lib.rs`).
