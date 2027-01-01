# The library: six more small files that differ on purpose

**Status, 1 January 2027, 00:47 UTC: four of six are there** ([below](#the-files)); all should be about 02:45 UTC. The list was written on 31 December 2026, 20:52 UTC, before any of the six was trained. $0, one container of four cores. Nothing is adopted by it. They never play a hand by themselves for us: our bot asks them while it thinks.

**Like you're five:** our robot guesses better what a strong stranger holds when it can ask friends who play like that stranger. Four friends are there already, but three of them bet much as our robot does. So we raise six more, each with a habit of its own: one bets only the whole pot, one only a little, one only a lot, one practised for eight minutes, one is afraid of big losses, one always wants to see the cards.

**Why.** In the lab the right family of files is worth +18.8 ± 1.1 bb/100 against +5.4 ± 1.2 for a wrong one, and taking whichever file he plays most like costs next to nothing when none fits ([`siblings`](https://github.com/kvnwg/pokerscribe/blob/claude/yardstick-2/docs/research/runs/siblings/README.md), section 6). We can't have a stranger's file. We can have files that lie far apart, so that one of them lies near him.

## The list, chosen by spread alone

| Name | Tree ([`trees.txt`](trees.txt)) | How it sorts cards | Practice | What is his own |
| --- | --- | --- | --- | --- |
| `pot` | own: raises and bets the size of the pot or all in, nothing else | 100 groups, by strength against eight groups of hands | 60 min on a small tree, so the longest practice for each spot | Pot or all in |
| `drip` | own: opens to 2 blinds, bets a quarter to 0.6 of the pot, raises of half the pot | 40 groups, by strength against any hand (equity) alone | 60 min | Small bets on every street |
| `hammer` | own: opens to 3, reraises 4 times, bets 0.8 to 3 pots | 120 groups on the flop, 60 on the turn, 20 on the river: looks at what a hand can become, roughly at what it is | 45 min | Large bets |
| `quick` | own: many moves before the flop (opens of 2.2 and 4, two reraises, limps from every seat), about one bet after it | 30 groups, by strength against only three groups of hands | **8 min** | Short practice, knows much before the flop |
| `careful` | `five` | 36 groups | 60 min, goal `scared=0.3` | **Folds too much to raises:** every blind lost beyond ten hurts 1.3 times as much |
| `caller` | `five` | 36 groups | 60 min, goal `curious=0.15` | **Calls too much and bluffs too little:** 15% of a loss doesn't hurt if the cards were shown |

Seeds: card groups 1,322,721 to 726, practice 731 to 736, in the order of the table. Every set of card groups has a seed of its own, so no two of them, and none of the four that are there, are wrong in the same places.

**What was there:** `near` (tree of `five`, 60 groups), `elder` (`mwi-s`, 60), `other` (`third`, 40), `coarse` (`five`, 12), all by strength against eight groups, all with middle bets, 30 to 60 minutes, none with a leaning ([`ADVISERS.md`](../ADVISERS.md)).

| Differs in | There were | The six add |
| --- | --- | --- |
| Bets after the flop | a third to one and a half pots, 0.4 to 1.8 | only the pot; a quarter to 0.6; 0.8 to 3; one middle bet |
| Opens | 2.5 and 3 | 2, 2.2 and 4, 3.5 |
| Sorting | strength against eight groups, 12 to 60 groups | strength alone; against three groups; fine early and coarse late; 100 groups |
| Practice for each spot | middle | very long (`pot`), very short (`quick`) |
| What he wants | chips | chips, less of a big loss, or to see the cards |

**How the leaning is made.** The trainer has a setting for it since the council's kind W ([`goal`](../../../../../engine/crates/abstract_game/src/goal.rs)): it practises for something a little other than chips. There it was strong and made weak players. Here it is mild and sits on a good file. Everybody at the practice table has the same leaning, so they also learn to live with it: among callers a bluff doesn't pay, and that is why `caller` should bluff too little. Whether it came out like that is measured below, not assumed.

**What stays away from the exam's strangers.** `small` is the tree `six-lean` with 10 groups and 4 minutes, `second` the tree `six-lean` with 200 groups by strength alone and 2,048 million rounds, the outside bot a Pluribus recipe with 200 groups. None of the six has such a tree or such a number of groups. **One thing is shared and said here:** `drip` sorts by strength alone, as `second` does. The manager's list asks for that way of sorting; I gave it to the file whose bets lie furthest from `second`'s. No program here opens `small`, `second` or the outside bot, and nobody looks at how a file does against them.

## The lines, before the first figure

1. **A strong player and no weak kind:** alone among five of `five`, a file is at most **10 bb/100** behind `five` in the same chair, two errors included. (Cheap files of the same trainer were 0 to 5 behind, the council's weak kinds are far more.)
2. **If one is further behind:** for `careful` and `caller` the leaning is halved once and the file practised again; any other gets twice the practice once. If that fails too, it is left out and said.
3. **At most 250 MB** in the small form, and the small form says the same as the big one in every number.
4. **The leaning is looked at, no bar:** how often each file folds to a raise, and how often it bets the river with a hand that loses, beside `five`.

## The files

Behind `five`: what the file wins alone among five of `five`, less what `five` wins in the same chair; 1,000 sessions of 300 hands, every decision where the two would play otherwise priced for the file's own hands (`forks`, the way `own`), one error over the sessions.

| Name | Rounds | Small form | sha256 | Same as the big one | Behind `five`, bb/100 | Line 1 |
| --- | --- | --- | --- | --- | --- | --- |
| `careful` | 45.8M | 149.8 MB | `5fae4bb7073bc814cbfd2142b56b1197b51047ff07bfd18780000448f6376f9d` | all 1,232 million numbers | 5.12 ± 0.37 | passed: a strong player |
| `caller` | 37.5M | 229.1 MB | `60ebf033a90c5b968d87c1fbba89046781c47c483a9a2fb1d7f2dfade5ab6848` | all 1,232 million numbers | 7.45 ± 0.46 | passed: a strong player |
| `quick` | 9.0M | 87.9 MB | `d8c5f8afafe227f6da09e6c6963fcfe55089bec21f02ba9cba306ece7f518b19` | all 842 million numbers | 4.24 ± 0.43 | passed: a strong player |
| `pot` | 135.5M | 32.8 MB | `09b258ffbd45110b4839a200a3e95acc0d583c654d4b0559ff4036a721f74256` | all 194 million numbers | 6.15 ± 0.43 | passed: a strong player |

## How it is made

`bash docs/research/runs/strong_map/library/library.sh WORK` makes all six on any machine with four cores in about six hours ([`library.sh`](library.sh)). Four threads practise together, so another machine gets files of the same kind, never the same bytes. **An exam needs these very files,** by their sha256. They stay on this one container; nothing is uploaded.
