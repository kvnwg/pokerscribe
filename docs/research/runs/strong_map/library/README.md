# The library: six more small files that differ on purpose

**Status, 1 January 2027, 02:57 UTC: all six are there, and all six are strong players.** Alone among five of `five` they are 4.2 to 7.5 bb/100 behind it, two errors included at most 8.4 (the line was 10). None needed a second go. The two with a leaning play as they were meant to, each with something missing ([How they play](#how-they-play)). The list was written on 31 December 2026, 20:52 UTC, before any of the six was trained. $0, one container of four cores. Nothing is adopted by it. They never play a hand by themselves for us: our bot asks them while it thinks.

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

| Name | Rounds | Small form | Behind `five`, bb/100 | Apart from `five` before / after the flop |
| --- | --- | --- | --- | --- |
| `pot` | 135.5M | 32.8 MB | 6.15 ± 0.43 | 0.22 / 0.35 |
| `drip` | 59.0M | 145.6 MB | 5.62 ± 0.64 | 0.26 / 0.40 |
| `hammer` | 81.3M | 23.3 MB | 4.72 ± 0.43 | 0.22 / 0.39 |
| `quick` | 9.0M | 87.9 MB | 4.24 ± 0.43 | 0.22 / 0.40 |
| `careful` | 45.8M | 149.8 MB | 5.12 ± 0.37 | 0.09 / 0.25 |
| `caller` | 37.5M | 229.1 MB | 7.45 ± 0.46 | 0.17 / 0.23 |

- **Line 1, a strong player: all six passed.** *Behind `five`*: what the file wins alone among five of `five`, less what `five` wins in the same chair; 300,000 hands each in 1,000 sessions, one error over the sessions. Every decision where the two would play otherwise is priced for the file's own hands, and these prices add up to the whole difference ([`measure.sh`](measure.sh)). The plain chips of a second set of a million hands say the same: 2.5 to 6.9 behind, each ± about 1.3.
- **Line 2, a second go: none was needed.**
- **Line 3, size: all six passed.** 23 to 229 MB, 668 MB together, and their card groups 138 MB more for each. Each small form is the same as its big one in all its numbers (137 to 1,642 million of them).
- *Apart from `five`*: how much of its mix of moves is another one in the same spot, 0 the same, 1 never the same move. **The four with a menu of their own are further away than the two on `five`'s tree.** How far the six are from each other isn't measured.
- **Eight minutes were enough for `quick`** to be the nearest to `five`. It has another menu and other card groups than the rest, so this doesn't say that practice is useless.

| Name | sha256 of the small form | sha256 of its card groups |
| --- | --- | --- |
| `pot` | `09b258ffbd45110b4839a200a3e95acc0d583c654d4b0559ff4036a721f74256` | `eaa5586d0af3cc1616f215733ba330f12a24bac10ff1533fa7a2d00182a0e7e6` |
| `drip` | `4acbbb116b5b12a451fad53882e4774c1179bd2af6bbae2a73a1123c793a4d9e` | `4f6c56ae485fab71d0a9d1f4144eea8ad800e4cc8e0216eb0270f43036608a04` |
| `hammer` | `ad8458c6664d3d4decbe2299e38329f8e1cab439ea7dbde2cfb6a17e159e7cc1` | `3e86fb0072e1078f1436ff6e3b2bc3b0bf756aa4213e52335dd8410e53d296ff` |
| `quick` | `d8c5f8afafe227f6da09e6c6963fcfe55089bec21f02ba9cba306ece7f518b19` | `e57bcb97288d74ac27d1bf90f06fae8af69105bdd3ba4065644a1795753f1d02` |
| `careful` | `5fae4bb7073bc814cbfd2142b56b1197b51047ff07bfd18780000448f6376f9d` | `cfb369aa80048e759d15f0323f8ee0906980fc9c77b52be2dbe484d7cd9dff21` |
| `caller` | `60ebf033a90c5b968d87c1fbba89046781c47c483a9a2fb1d7f2dfade5ab6848` | `12da2dfce1043f2032b21960caff5bdd20688630c2c2dcaf1d10448398e774d9` |

The second is of the three lines that `sha256sum flop.abs turn.abs river.abs` prints in the folder. A file needs its own card groups. By name: `blueprint:~/bots/lib-NAME/small.bps?tables=~/abstraction/lib-NAME&read=never-all-in+near-all-in&map=1`, and so they were measured.

## How they play

Line 4, a look and no bar. Each alone among five of `five`, a million hands, all with the same cards ([`style.rs`](style.rs), [`how_they_play.jsonl`](how_they_play.jsonl); seed 1,322,747). Counting error at most about half a point, 0.8 where a file is raised after a bet of his own.

| | `five` | `pot` | `drip` | `hammer` | `quick` | `careful` | `caller` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Plays so many hands | 26% | 21% | 28% | 22% | 26% | 24% | 34% |
| Before the flop, against a raise: folds / calls / raises | 75 / 18 / 7% | 82 / 11 / 7% | 67 / 25 / 8% | 80 / 13 / 7% | 75 / 17 / 8% | 80 / 14 / 7% | 63 / 30 / 7% |
| Raised himself there and is raised back: folds | 55% | 48% | 27% | 57% | 54% | 68% | 44% |
| Folds to a bet on the flop / turn / river | 46 / 49 / 53% | 60 / 55 / 55% | 42 / 36 / 52% | 57 / 56 / 56% | 49 / 49 / 55% | 48 / 52 / 54% | 45 / 48 / 51% |
| Bet himself after the flop and is raised: folds | 52% | 62% | 49% | 59% | 56% | 52% | 48% |
| Bets when he may, flop / turn / river | 36 / 31 / 37% | 24 / 26 / 31% | 36 / 37 / 42% | 26 / 28 / 32% | 36 / 31 / 35% | 39 / 33 / 34% | 40 / 33 / 36% |
| Mean size of a bet, in pots | 0.68 | 1.12 | 0.47 | 1.02 | 0.71 | 0.66 | 0.72 |
| River, weak hand: bluffs | 41% | 38% | 48% | 39% | 40% | 38% | 33% |
| River, strong hand: bets | 51% | 42% | 60% | 44% | 49% | 47% | 56% |

A weak hand on the river beats fewer than 35 of 100 other hands, a strong one more than 70; he has it and nobody has bet yet.

- **`careful` folds too much to raises before the flop, and hardly after it.** Raised back there, he gives up 68 hands of 100 (`five` 55). After the flop it is 1 to 2 points more, and once he has bet himself and is raised, about the same. Why the leaning doesn't show there isn't measured.
- **`caller` calls too much before the flop and bluffs too little on the river.** He calls 30 raises of 100 (`five` 18) and bluffs 33 weak hands of 100 (`five` 41); his strong hands he bets more often. After the flop he calls about as often as `five`. He is the one who bluffs too little that the manager asked for.
- **After the flop `pot` and `hammer` fold the most:** on the flop 60 and 57 bets of 100 (`five` 46). That comes with their menus, nobody gave them a leaning. A file of ours that folds too much there because it is afraid isn't among the six; it would need another way than this goal.
- **The bets are as far apart as they were meant to be:** 0.47 of the pot for `drip`, 0.68 for `five`, 1.0 for `hammer` and 1.1 for `pot`.

## What this doesn't say

- **Whether our bot gains by them.** Nobody has asked them anything yet.
- How they do against anybody but `five`. Nobody has looked at them beside `small`, `second` or the outside bot.
- **They are on one container only.** If it is lost, six hours give files of the same kind, but never these. If an exam is to use them, they need a locked copy first, and that is the owner's word.

## How it is made

`bash docs/research/runs/strong_map/library/library.sh WORK` makes all six on any machine with four cores in about six hours ([`library.sh`](library.sh)). Four threads practise together, so another machine gets files of the same kind, never the same bytes. **An exam needs these very files,** by their sha256. They stay on this one container; nothing is uploaded. It ran from 21:21 to 02:41 UTC, the measuring included.
