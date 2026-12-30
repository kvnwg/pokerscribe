# Two gears for the thinking: a high one while nobody still in looks weak

**Status, 30 December 2026, 21:52 UTC: the sign asked for fails, another one from the same notes works.** "Explained by no weak kind" tells nothing: strong strangers are explained as well as weak players are. "The notes don't lean to *unlike us*" does it: after 50 hands the gear is high in 97% of the pots at two strong lab tables and in 1.2% at five weak ones. The check on fresh cards is running. The switch is built, off unless named. $0, one container, lab files. It adopts nothing.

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
- **What `unsure` measures:** the logarithm of the odds that a player isn't like our file, by all that the notes hold, with the council's four weak kinds on the other side. It is the number behind the council's own gate (2.94 and more). So where the high gear is on, the council is as good as always shut, and where the council opens, the usual gear thinks.
- **What isn't known:** both strong lab files were trained by our own program. The outside bot wasn't, and [`../council/alone/STRONG_TABLES.md`](../council/alone/STRONG_TABLES.md) says that the notes stand still about a real stranger and wander over the line now and then. So on the real files the notes alone are counted first.
