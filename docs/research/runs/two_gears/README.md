# Two gears for the thinking: a high one while nobody still in looks weak

**Status, 30 December 2026, 21:49 UTC: the sign asked for fails, another one from the same notes works.** "Explained by no weak kind" tells nothing: strong strangers are explained as well as weak players are. "The notes don't lean to *unlike us*" does it: after 50 hands the gear is high in 97% of the pots at two strong lab tables and in 1.2% at five weak ones; on fresh cards 95% and 1.5%. The switch is built, off unless named. $0, one container, lab files. It adopts nothing.

**Like you're five.** Our bot thinks a hand through with some doubt: "maybe he plays quite unlike me". Against strong players less doubt wins a little more. Against weak ones it loses. So it needs two gears, and somebody who says which gear is right. The council keeps a notebook on everybody at the table. We ask it: "Does anybody still in look weak?" If nobody does, and it has seen each of them long enough, the bot takes the high gear.

**Why:** two changes won among strong strangers and lost only at weak tables, so both stayed out: `blind=0.05` in place of 0.2 (+0.26 ± 0.06 at the outside bot, [`../strong_guess/`](../strong_guess/README.md)) and `leaning=river` (+0.31 ± 0.09 there, +0.17 ± 0.10 at another stranger, -0.39 ± 0.10 at the weak tables, [`../anchored/`](../anchored/README.md)).

## Step 1: how often is the high gear on, and how often wrongly? (from the notes alone)

Our lab file plays 300 hands a session with the council of today's best bot, which keeps notes on everybody. After every hand the program writes down how the notes stand (`room --books`). A "pot" here is a hand in which we have a decision after the flop with exactly one other player in, because that is where both changes of the thinking act.

**Two signs, both read from the same rows:**

1. **`explained`, the manager's:** the gear is high if no weak kind explains anybody still in, that is if the least surprise of the kinds is over FREE + RATE x hands. Lines: FREE 0, 2, 5, 10, RATE 0, 0.02, 0.05, 0.1, 0.2, 0.3.
2. **`unsure`, mine:** the gear is high if the notes don't lean to "unlike us" for anybody still in: the logarithm of the odds is at most X. Lines: X = -3, -2, -1, 0, 1, 2, 3.
Both only once so many hands are held on each of them: 30, 50, 100, 150.

**What I expect, written now:** the first sign fails. The rows of [`../council/alone/told_cheat/upper/`](../council/alone/told_cheat/upper/README.md) say that a strong stranger is explained by the best weak kind as well as an amateur is (0.05 and 0.03 bits a hand). It tells somebody who strikes from everybody else, not strong from weak. The second should do better: the notes stand still for a strong stranger and grow sure of a weak player.

| Table, five of | Cards | Sessions, each half |
| --- | --- | ---: |
| `other`: the same tree as ours, other card groups | 1,321,941 to pick, 942 to check | 24 |
| `spec`: another tree with other bet sizes, 10 card groups | the same | 24 |
| `formula`, `amateur`, `learned`, `gut`, the open folk | the same; people from 170,000 and 171,000 (folk 155,000 and 156,000) | 24 each |

**The rule, before the first counted hand:**

- **On:** the share of pots after hand 100 (hands 101 to 300) with the gear high, the mean of the two strong tables. It has to be at least 50%.
- **Wrong:** the share of all pots of an evening with the gear high at a weak table. It may be at most 2% in the mean of the five kinds; each kind is shown by itself.
- **Picked** on 1,321,941: of the lines with at most 2% wrong, the one that is on most often. **Checked** on 1,321,942, that line alone, by the same two numbers.
- If the first sign fails, the manager hears it at once, as asked. If only the second passes, that is said in the same headline.

### Picked on 1,321,941 (read 21:49 UTC, 24 sessions a table; [`results/pick.txt`](results/pick.txt))

| Sign | Its best line | High at strong tables, hands 101 to 300 | High at weak tables, all evening | |
| --- | --- | ---: | ---: | --- |
| `explained`, with at most 2% wrong | none | | | **fails** |
| the same, its least wrong line of those that are on in half the pots | FREE 0, RATE 0.02, 100 hands | 84% | 47% | |
| **`unsure`** | **X = 3, 50 hands** | **97%** | **1.2%** | passes |

- X = 3 with 50 and with 100 hands are on equally often after hand 100. The rule didn't say what then. I take 50, because it is on earlier in the evening and also under the 2%; both are looked at in the check.
- **Checked on 1,321,942 (read 22:16 UTC, [`results/check.txt`](results/check.txt)): it holds.** X = 3 after 50 hands: high in **95.2%** of the pots at the strong tables after hand 100, wrong in **1.5%** at the weak ones (`learned` 4.7%, `amateur` and folk 1.1%, `formula` and `gut` 0.4%). With 100 hands 95.2% and 0.3%. `explained` again: 86% and 45%.
- Most of what is wrong is `learned` between hand 50 and 100: one pot in five there, one in twenty in the next fifty hands, none after hand 200.
- **What `unsure` measures:** the logarithm of the odds that a player isn't like our file, by all that the notes hold, with the council's four weak kinds on the other side. It is the number behind the council's own gate (2.94 and more). So where the high gear is on, the council is as good as always shut, and where the council opens, the usual gear thinks.
- **What isn't known:** both strong lab files were trained by our own program. The outside bot wasn't, and [`../council/alone/STRONG_TABLES.md`](../council/alone/STRONG_TABLES.md) says that the notes stand still about a real stranger and wander over the line now and then. So on the real files the notes alone are counted first.

## Step 2: the word (built, off unless named)

`both:gear=unsure/MOST/HANDS/WORDS:COUNCIL|SEARCHER`, alone or in front of `hands=...:` ([`gears.rs`](../../../../engine/crates/search/src/gears.rs)). WORDS stand in place of the same words of the searcher or on top: `blind=0.05`, or `anchor=4&floor=0.0001`, which beside `known=` is the river's alone.

- **High:** a round of two, HANDS hands or more on the notes about the other one, and their leaning to "unlike us" at most MOST, both as they were when the hand began. So the gear never changes while the same two play a hand on, and each gear reads its own earlier moves by its own solves.
- **Everywhere else** the searcher of the name without the word plays, the very same one, so nothing is solved twice.
- **Tests** (`cargo test --release -p search --test gears`, and `our_searcher_with_a_crowd` in `yardstick`): with too many hands asked for, or with a leaning that nobody has, every chance of every decision is the one of the bot without the word; always high, it is the bot that has the new words in its own name; by the notes, it is the one or the other as they say; read by somebody else it is what it plays in its chair. All of it with and without `hands=posterior@river`, and beside `many=` where three or more are in.

## Step 3: a look on the lab files, both bots in one chair

Today's best bot in its lab form (`../three_in/programs/whole.py`, our lab file with its mend) against the same with a gear, both asked at every decision, and only the moves in which they differ priced, as in the exams (`more:NEW than TODAY`). Forms on the same cards: `doubt` (`blind-river=0.05`), `leaning` (`anchor=4&floor=0.0001`, the river's alone) and `both` of them; and beside them `doubt-all` (`blind=0.05`, on the flop and the turn too).

*Changed at 22:22 UTC, five minutes after the start and before any row was looked at: the doubt won on the river alone, that is all that was ever measured. So `doubt` is the river's now, and the same on every street stands beside it as a question of its own. The run began anew.*

| Table, five of | Cards | Sessions of 300 hands |
| --- | --- | ---: |
| `other`, `spec` | 1,321,943 and 944 | 240 each |
| `formula`, `amateur`, `learned` | 1,321,945 to 947 | 48 each |

**The rule, written at 22:10 UTC, before the first counted hand. Read once, at full length:**

- **Weak tables:** a form passes if the three together, two errors added, aren't behind by more than 0.3, and `odd` is 0.
- **Strong tables:** a form goes on to the real files unless the two together are behind by two errors. "It still wins" is said only at 2.5 errors.
- **What this can see:** in two practice sessions a form was off by 2 to 3 bb/100 a session. So 480 sessions have an error of 0.10 to 0.14. A true +0.3 would be seen at about two errors, +0.2 hardly. And neither lab stranger is the outside bot, at whose table both changes won. The answer comes from the real files; this look is there to find a fault.
