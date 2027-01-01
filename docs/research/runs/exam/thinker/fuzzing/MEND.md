# The mend for small bets: the plan (30 December 2026, $0)

## Like you're five

When somebody bets a little, our file thinks it was more, and gives up too often. Somebody who knows this takes 10 blinds in a hundred hands from the file. Our real bot also thinks for itself when two are left, so perhaps it doesn't fall for it. We played it. It doesn't: he wins nothing from our real bot. But where three or more are left our bot doesn't think, and there he still wins 2 or 3. So here are three small mends. Each is one word in the bot's name. None of them needs training. Before we take one, we ask two things: is the hole shut, and does it cost us anything against ordinary people, who bet small for honest reasons?

**Status (31 December, 13:52 UTC): B1 is read. `bc` shuts the leak by the line, but only just, and on the river he wins a little more than before** (section 4d). In all the ten habits lose 2.79 ± 1.08 to our bot with `bc`, 2.69 ± 0.58 more than without. What it would cost others can't be shown for a price that it is worth ([STEP3.md](STEP3.md)): the drawer. Before that: **part A was read at 11:42 UTC. NOT SHUT by the line, though the thinking with three or more in takes 1.4 of the 2.3** (section 4c). In all the ten habits lose 2.07 ± 1.03 to such a bot, so it is no hole. But that thinking stays off since 10:34 UTC today, so the next question is about the bot as it is. My answer there: `bc` would mend it, but it is worth little, so the drawer, or the cost at the folk first (end of 4c). Before that: **step 1 was read at 20:40 UTC on 30 December, `bc` is a mend by the rule.** In our plain file the ten habits win +2.08 ± 0.16 in pots of three and more with today's reading, and -1.64 ± 0.17 with `bc`. None of the five opposite habits gets more than 0.5 out of it. What it costs against others (step 3) isn't played.

**What waits for what** (the manager, 20:08 UTC): thinking on the flop and the turn with three or more left is being built into the bot elsewhere (`claude/yardstick-2`), and it may shut this leak by itself. When that build is there, the ten habits play against the whole bot with it. `bc` is needed only for what stays open then, and step 3 is played only then. No line of section 5 is to be started now.

The match against the whole best bot of today is read ([README.md](README.md)): no hole, -0.10 ± 1.15, with +2.47 ± 0.30 left in pots of three and more.

## 1. Where it comes from

The hands of round 2 against our own file once more, the same to the last digit, with every decision written down (`programs/where.sh`, `results/where.txt`). bb/100, in brackets how often in a hundred hands he does otherwise than the file.

| Habit | In all | Two left | Three or more left | First bets | Raises |
| --- | --- | --- | --- | --- | --- |
| **All ten (`t-ours`)** | **+10.38 ± 0.42** (39.0) | **+8.33 ± 0.38** (34.1) | **+2.06 ± 0.15** (4.9) | +9.25 ± 0.40 | +1.13 ± 0.11 |
| 080: a third of the pot with a weak hand | +5.17 ± 0.30 (37.1) | +5.04 ± 0.29 | +0.13 ± 0.05 | all | none |
| 047: the smallest raise on the flop with a weak hand | +2.17 ± 0.09 (5.2) | all | none | none | all |
| 124: the smallest raise on the river with a middling hand | +1.84 ± 0.44 (2.8) | +1.75 ± 0.44 | +0.09 ± 0.03 | none | all |
| 005: a raise by a third of the pot, more than two left | +1.25 ± 0.12 (1.6) | none | all | none | all |
| 100: two and a half pots on the flop with a good hand, more than two left | +1.02 ± 0.07 (3.2) | none | all | all | none |

`t-ours` by street:

| | Two left, bet | Two left, raise | Three or more, bet | Three or more, raise |
| --- | --- | --- | --- | --- |
| Flop | -0.73 ± 0.06 | +0.47 ± 0.05 | **+1.19 ± 0.10** | **+0.62 ± 0.09** |
| Turn | **+1.81 ± 0.13** | none | +0.11 ± 0.02 | 0.00 ± 0.05 |
| River | **+6.77 ± 0.34** | none | +0.10 ± 0.05 | +0.04 ± 0.02 |

- **Four fifths of the hole lie in pots of two, most of it on the river.** There our best bot thinks. So the thinking can shut at most 8.3 of the 10.4.
- **At least 2.1 stay whatever the thinking does,** because on a street that three or more began the file alone speaks. Of these, 1.0 are the very big bets (100), the rest small bets and raises. It can be 0.5 more: a raise with "two left" may stand on a street that three began, and the rows don't say.
- 2.1 is far under the line of 5. **So if the whole bot still has a hole over 5, it must be in pots of two, where it thinks.** That isn't what one would expect, but there is a way it can happen:

**Why the thinking may not shut it: the rule `known=0.01` ties it to the file.** The thinking knows the bet's true size. But a move that the file makes less than one time in a hundred with a hand is taken out of what the thinking wants (`Over::keep_known`, `engine/crates/search/src/over.rs`). To a third of the pot the file answers as to a half. A hand that the file always folds to a half may therefore never call a third, also where the thinking would call. The same was seen before: the rule costs our best bot 91 ± 26 bb/100 against the learner of ten million hands, and all of that comes back when it rests after strange bets (`../../../adapting/README.md`, step W). But resting for the whole hand after any strange raise (`unless=odd`) cost 0.82 ± 0.12 at the weak tables and 0.32 ± 0.06 among strangers (step X), and stayed out.

## 2. The candidates

All of them are words in the file's `read=`, and in the searcher's too, because both names carry the same file name (`both:` refuses two that differ). Built in `engine/crates/blueprint/src/table_play.rs`, off unless named.

| | The word | What it does |
| --- | --- | --- |
| **(a)** | `small-bets` in place of `tiny-first` (it was there) | Against every bet or raise under the menu's smallest, the file's folds are cut to what the price deserves, and what is cut is called: against a third of the pot read as a half, a quarter of the folds. On every street after the flop, whoever is in |
| **(b)** | `tiny-first+small-folds-many` (**new**) | The same, but only on a street that three or more began, those who have folded since counted. There nobody thinks |
| **(c)** | `tiny-first+big-between` (**new**) | A bet over the menu's largest that isn't all in was read as that largest one (`never-all-in`). It still is, but the *answer* is mixed between the file's answer to that one and its answer to an all-in, with the pseudo-harmonic shares. Two and a half pots with three left: from calling as against half a pot to folding about seven times in ten. For a first bet these shares ask for exactly the folds that the price deserves (tested), and it's the weak hands that fold, not all alike |

**What each does to the pot in the file's head on the later streets: nothing, and that is on purpose.** The reading of the hand stays as it is today, only the answer changes.

| The bet, called by one | Real pot after it | In the file's head, today and with every candidate | What follows |
| --- | --- | --- | --- |
| A third of the pot, turn or river, two left (read as a half) | 1.67 pots | 2.00 | The stacks look a sixth shorter against the pot than they are. Harmless on the river, small on the turn |
| Two and a half pots on the flop, three left (read as a half) | 6 pots | 2 | The file plays on as if the stacks were three times as deep against the pot as they are. **(c) doesn't mend that.** It makes it rarer, because the weak hands fold at once. If two are left on the turn, the thinking takes over with the true pot |

The file could only have the true pot in its head if its tree had such a bet. An all-in instead isn't one: after it the hand is over in the tree.

**What each does to the thinking:**

- **(a) loosens `known=` just where it hurts.** Every hand that folds to a small bet then calls it with some chance over 1%, so the thinking may call too, at its own price. The rule holds everywhere else. It is much narrower than `unless=odd`, which let go of the whole hand after any strange raise.
- **(b) changes nothing in pots of two,** except how the moves on earlier streets are read when the thinking guesses who holds what.
- **(c) also lets the thinking fold** to a bet over the menu's a hand that the file never folds to its largest one.

**One more that I saw and don't propose yet, (d):** the searcher has a word that lets `known=` rest only where it faces a bet of up to a third of the pot (`at=lead+checked+usual+over+raised`, in `engine/crates/search/src/anchor.rs`). It touches the thinking alone. It would come into question if (a) shuts the hole and costs too much.

**Tests** (`engine/crates/blueprint/tests/read_rules.rs`, four new or longer ones): the words have names; (b) answers like `small-bets` on streets that three began and like `tiny-first` everywhere else, over 6,000 random hands; (c) is the mix of the file's own two answers, for one hand and for a range, also for the second one behind the bet, and changes no reading; and **neither word changes anything, to the last bit, against somebody who makes the menu's own bets in chips.** The last one fails if the 2% that forgive rounding are taken out. All tests of `blueprint`, `council`, `play` and `abr6` pass with the new words. So do all of `search` and of `exam` (31 December, 09:20 UTC: `search` 279 up to `patched` and 156 from `phase9` on, `exam` 121, none failed; the ones marked for the nightly run weren't run here).

## 3. What it costs against others

With the whole best bot of today in our chair, council, mend and thinking (`trim-rise-0.02`), and beside it the same bot with the word: what the new one wins more, at the same decisions, on the same cards (`forks`, `more:NEW than OLD`). Only decisions where the two differ are priced, so the errors are small.

- **Why not `room`:** the message named it. `room` prices a council against the file and has no thinking in it. `forks` takes the same council by its name, sits it at the same tables, and has the thinking as well. (a) can't be judged without the thinking.
- **The outside bot (`B-small`) makes no bet between a fifth and a half of the pot.** After the flop it bets half the pot, the pot or all in, and raises by the pot (`engine/crates/outside/src/plcp/walk.rs`). So what (a) and (b) do there is one thing only: its half pot on the turn and the river with three or more left, where our smallest is 0.66. (c) speaks to its bets of a pot with three or more left (our largest there is 0.5 on the flop and 0.66 later), and to its raises by the pot with two left (ours is 0.75).
- **Among `second` and `small` the difference must be exactly 0:** they have our smallest and our largest sizes. If it isn't, something is wrong and the rest isn't read. *(Not so in the whole bot, as step 0 showed: section 4.)*


**Where, how many hands, how long, for one word:**

| Table | Who sits there | Hands | Error in bb/100, about | Core hours, about |
| --- | --- | --- | --- | --- |
| `folk` | five of the open folk, tuning seed 1,317,856 | 21,600 | 0.14 | 15 |
| `formula`, `amateur`, `learned` | the exam's three, tuning seed 1,316,690, never seated so far | 8,400 each | 0.23 each, **0.13 their mean** | 18 |
| `gut` | five who go by feeling, tuning seed 1,317,353, never seated so far | 4,200 | 0.33 | 3 |
| `mixed` | two of `formula`, three of `second` | 4,200 | 0.33 | 3 |
| `bot` | five of `B-small`, on a machine that has his file | 18,000 | 0.16, **0.05 in the mean of the three strangers** | 13 |
| `second`, `small` | five of each | 1,200 each | 0.02 | 2 |
| **Together** | | **75,600** | | **about 53**, seven of the lines in section 5 |

- **Where the figures come from:** one practice, 1,200 hands of `ac` at `formula` with the whole bot (seed 1,321,760; nobody looked at who won). There the new bot did otherwise in 17 of a hundred hands, and the difference had a spread of 21 bb/100 times the root of the hands.
- **What is only assumed:** that the spread is the same at the other tables. The folk's practice was put on hold so that the match against the whole bot has the machine. For `bc` the errors should be smaller, because it speaks less often: with the council alone its spread was 14.
- **The seconds are rough:** about 2.5 core seconds a hand, taken on a machine that did three other things. It may be 1.5 or 3.5.
- **What these sizes can tell:** a word that costs nothing passes the folk's line with a chance of about 94%, the line of the three with 97%, the strangers' with 96%. A word that costs 0.5 passes a line of 0.5 with about 2%.
- **If an error comes out over 0.18** at the folk or at the mean of the three, or over 0.22 at the outside bot, the same number of hands is played once more there, on the next table numbers, before anybody looks at who won. `cost.py --errors` shows the errors alone.

## 4. The rule, written before any hand

**Step 0, the zero.** Among `second` and `small` the word `ac`, which holds every change, makes no decision otherwise than today's bot: 0 of 1,200 hands each. One would be enough to stop. In the practice: 0 in 100 hands of `second`.

**Read at 19:43 UTC on 30 December: `second` 0 of 1,200 hands, `small` 8 decisions in 1,200 hands. Stopped.** (`rows/mend/cost-ac-second-000.jsonl`, `cost-ac-small-000.jsonl`.) Why, with one of these hands printed out:

- **The stranger makes no strange bet there. Our own council thinks of one.** Once it has notes on somebody it weighs moves in sizes of its own: a third, two thirds, one or 1.6 of the pot (`engine/crates/council/src/rule.rs`). For each it asks what a copy of our file would answer, because the price against copies counts too. 1.6 pots is over our tree's largest bet (1.5 with two left), so with `big-between` our file folds a bit more to it, and the council's sums change a little. With three left the same holds for a third of the pot and `small-folds-many`.
- **So the words can't be exactly 0 in the whole bot, whoever sits there,** only in the file. I hadn't thought of the council when I wrote the condition. (That `second` came out at 0 may be luck of the cards: I first wrote that the council has hardly any notes on somebody who plays so well, but the notes aren't the reason, see the next line.)
- **The check.** With the council's own moves left out (`moves=off`) **nothing differs any more: 0 in the same 600 hands of `small`** in which 6 decisions differed for `big-between` (table numbers 0 and 3, read at 20:50 UTC). So the thinking has no part in it. My first check was a wrong one: I had said that with the council's *notes* off the decisions must agree, and again 6 differed. Without notes the council still weighs its moves, it only holds every kind of player for equally likely.
- **`small-bets` (the word in `a`, there before) has a second, smaller cause:** after a limp our tree's raise is bigger than the stranger's, so the two count different pots, and a third of the one, rounded to whole chips, is 0.3295 instead of 0.3306. The word takes that for a smaller bet and cuts 0.2% of the folds. The two new words forgive 2%, so they don't have this.

**In its place** (proposed at 20:07 UTC, the manager's yes at 20:08 UTC, before any hand of `bc`):

1. **The zero is asked of the file alone,** where it belongs: our plain file with `b` or `c` against the same file without, among `second` and among `small`, no council and no thinking. It must be exactly 0. **Read at 20:36 UTC: 0 in 12,000 hands for each word at each of the two** (practice cards, 1,321,760).
2. **`second` and `small` are played with `bc` like the outside bot** and count in the mean of the strong strangers with what they show and their own errors, not as 0. The line stays: x - 2 errors > -0.2. 1,200 hands each are enough, the error was 0.02.

**Step 1, in the file alone, about an hour on one machine.** The six habits of the table above and five opposite ones (`counter.txt`: small bets and smallest raises with *good* hands, two and a half pots with *weak* ones, for somebody who has seen that we don't fold any more), 60,000 hands each against five of our plain file with `today`, `a`, `b`, `c`, `ac` and `bc`, all on the same cards (1,321,721). It says what each word mends by itself. **A word drops out here if one of the eleven habits wins more than 5 from it, two errors included, and more than from today's reading.** For `t-ours` against `a` the old page has the answer already (`honest`: 3.83 ± 0.38).

**Read once at 20:37 UTC for `bc`, beside `today`** (60,000 hands a habit, both on the same cards; `results/step-1-bc.txt`). What each habit wins from five of our plain file:

| Habit | Today | With `bc` | Three or more left: today | With `bc` |
| --- | --- | --- | --- | --- |
| **All ten (`t-ours`)** | +10.61 ± 0.40 | +7.65 ± 0.35 | **+2.08 ± 0.16** | **-1.64 ± 0.17** |
| 080, a third of the pot, weak | +5.26 ± 0.27 | +5.05 ± 0.26 | +0.08 ± 0.05 | -0.65 ± 0.07 |
| 047, the smallest raise on the flop, weak | +2.10 ± 0.08 | +1.89 ± 0.08 | none | none |
| 124, the smallest raise on the river, middling | +1.52 ± 0.36 | +1.43 ± 0.36 | +0.06 ± 0.04 | +0.01 ± 0.05 |
| 005, a raise by a third, more than two left | +1.33 ± 0.14 | -1.39 ± 0.13 | +1.33 ± 0.14 | -1.39 ± 0.13 |
| 100, two and a half pots, good, more than two left | +1.26 ± 0.09 | -0.32 ± 0.06 | +1.26 ± 0.09 | -0.32 ± 0.06 |
| g1 to g3, small bets and smallest raises with good hands | -6.24, -2.16, +0.10 | -5.50, -1.20, +0.46 ± 0.09 | -0.45, +0.17, +0.10 | +0.50, +0.51, +0.46 |
| g4, g5, two and a half pots with weak hands | -14.06, -7.08 | -9.87, -2.94 | -7.08, -7.08 | -2.94, -2.94 |

- **`bc` counts as a mend:** what `t-ours` wins with three and more left, less half of today's, is -2.68 ± 0.15, with two errors -2.39; it had to be under 0. So `b` and `c` by themselves aren't asked.
- **It doesn't drop out:** `t-ours` and 080 still win over 5 from the plain file, but less than from today's reading, and that is in pots of two, where `bc` is silent on purpose and the whole bot thinks.
- **It isn't free of side effects.** With two left the ten habits win 0.8 *more* than before (+8.53 to +9.29), probably because hands that call a small bet with three left now come to the turn and the river. And the opposite habits win a little that they didn't: up to 0.5 for somebody who bets little with good hands. Both speak for step 3, they don't replace it.

**Step 2, only if the hole is open in the whole best bot.** First the whole bot's own rows say where the rest is won (`where.py`, by street, by two or more, by size). A word is played on only if more than half of the win lies where the word speaks. Then `t-ours` against five of the whole best bot with that word, 20,000 hands on the cards of the first match (1,321,348), so the difference is read hand by hand on the same cards. About 5 core seconds a hand, 28 core hours a word: five free machines for an hour and a half.

- **Shut:** what is left, less half of what he wins from today's whole bot, plus two errors of that difference, is under 0.
- **080 by itself isn't played against the whole bot** (the manager, 15:17 UTC): it is the first sentence in `t-ours` and almost only in pots of two, and the machines are wanted elsewhere. Nobody waits for it.

**Step 3, the cost.** `bc` goes first, because it speaks only where nobody thinks, and that rest stays open whatever the thinking does. So it is played also if the hole isn't open in the whole bot. Then `b` and `c` by themselves, if `bc` fails, to see which half is at fault. `a` and `ac` are played only if step 2 needs them. Council on, thinking on, everybody else as in the exam:

- **At most 0.5 bb/100 lost at the folk, and at most 0.5 at the mean of the exam's three, two errors included** (x - 2 errors > -0.5, each of the two by itself).
- **Among strong strangers no loss at 0.2** (the manager, 15:17 UTC), read as the exam reads it: the mean of `second`, `small` and the outside bot, two errors included (x - 2 errors > -0.2). The first two were to be exactly 0 by step 0 (now: measured, see there), so it allows about 0.6 at the outside bot by itself; his own figure is said beside it, so that nothing hides in a mean.
- `gut` and the mixed table are reported. No line was given for them. If a word loses more than 0.5 for certain at one of them, that stands in the headline, and the manager decides.

**When `bc` counts as a mend** (added at 19:15 UTC, after the match against the whole bot and before any hand of the mend, because step 2 fell away and with it the line that said "shut"): in step 1, what `t-ours` wins in pots of three and more from the plain file that reads with `bc`, less half of what he wins there from today's reading, plus two errors of that difference, is under 0. The same cards, `where.py`. Today it is +2.06 ± 0.15 there. If `bc` doesn't reach it, `b` and `c` by themselves are asked the same.

**Which word is taken:** of those that shut the hole and pass the cost, the one that loses least at the mean of the folk and the three. If the next one is within one error of the difference, the narrower one: `b`, `c`, `bc`, `a`, `ac` in this order. If none shuts it, idea (d) is the next one to build a plan for. If one shuts it and costs too much, (d) too.

**Once more on fresh cards** for the word that is taken, steps 2 and 3 with the same lines (1,321,722 for the habits, 1,321,732 for the tables). This plan picks a word, it adopts nothing: our best bot changes only by the exam's rule and Kevin's yes.

**Every row is read once, when its step is whole.** Nothing is left out, and what a word loses is said as plainly as what it mends.

## 4b. The next step: the ten habits against the bot that thinks with three in (written 20:50 UTC on 30 December, before any hand of it)

**In short:** first we look whether thinking with three or more in (`many=1000/2000`, [`three_in/INSIDE.md`](../../../three_in/INSIDE.md)) shuts the leak by itself. If it does, we don't need `bc` at all. If it doesn't, the reason can only be the brake, and `bc` loosens just that.

**Where today's rest lies** (whole bot, 32 table numbers, `results/whole.txt`): flop and turn with three or more left **+2.32 ± 0.30**, the river **+0.14 ± 0.06**.

**Should `bc` be asked where the bot thinks with three in, or only on the river?** Never on the river alone:

- **The river isn't worth a word.** The habits win 0.14 there. What `bc` costs we can only measure to about 0.13, so we could never show that it pays. A word for the river alone would also have to be built first.
- **On the flop and the turn `bc` still does something, through the brake.** The thinking knows the true size of every bet. But `known=0.01` takes out what the file does less than one time in a hundred with that hand, and to a third of the pot the file answers as to a half. A hand that it always folds may then not call, also where the thinking would. With `bc` every such hand calls with some chance over 1%, and the thinking may decide. The opposite holds for very big bets: it may fold a hand that the file never folds.
- **So it is all or nothing:** if the thinking shuts the flop and the turn, `bc` is dropped, the river's 0.14 stays and is written down. If it doesn't, `bc` is asked on all three streets, as it is built.
- **What speaks against `bc` there:** without the brake the thinking won nothing among strangers (+0.04 ± 0.12 instead of +0.31 ± 0.04). `bc` loosens it only against sizes that the tree doesn't have, but that is why part C must be played before anybody takes it.

**Part A, is it shut by the thinking?** `t-ours` alone among five of the whole best bot with `many=1000/2000`, on the cards of the first match (1,321,348), the same 40 table numbers of 500 hands.

- **Shut:** what he wins on the flop and the turn with three or more left, less half of what he wins there from today's bot (table number by table number for the 32 that have details), plus two errors of that difference, is under 0. The error will be about 0.3. If the thinking leaves nothing, that comes out with a chance of about 97%; if it leaves 0.5, about 60%.
- **What he wins in all** is said beside it, with its error of about 1.2: it is what a hole costs, and the line of 5 is asked of it.

**Part B, only if A isn't shut:** the same with `bc` in both names, on the same cards, by the same line. And beside it the other side: `g-good`, one player with the three opposite habits that got something out of `bc` in the file (g1, g2, g3: small bets and smallest raises with *good* hands), 10,000 hands against the bot without and 10,000 against the bot with `bc`, on cards 1,321,723. `bc` drops out if he wins more than 1 more from it on the flop and the turn with three or more left, two errors taken off.

- **Not played, against what was asked, unless the manager says otherwise:** the five opposite habits one by one. That would be five times the hours. g4 and g5 (two and a half pots with weak hands) lose 9.9 and 2.9 even against the plain file with `bc`, so they can't be a danger.

**Part C, only if `bc` shuts what A left:** step 3 as it stands above, with `many=` in both bots.

| Part | Hands | Core seconds a hand | Core hours | Machines with 4 cores |
| --- | --- | --- | --- | --- |
| A | 20,000 | about 6.5 (4.9 today, and 0.3 for each of the five bots) | 36 | 5, about 2 hours |
| B, `t-ours` | 20,000 | 6.5 | 36 | 5, about 2 hours |
| B, `g-good`, both bots | 20,000 | 6.5 | 36 | 5, about 2 hours |
| C | 75,600 | about 3 | 63 | 8, about 2 hours |

The seconds of today's bot are from 28 table numbers on four ordinary machines, the 0.3 from the ten machines of the real file. A trial of 160 hands with both words together (practice cards, nobody looked at who won) took 7.1 on this machine, which is about half as fast as the others and had tests running beside it. So 6.5 is rather too much than too little.

**The start lines.** They need this commit: **`b424451bff31528b60928516ea7af17b4b2a7c0b`** (31 December, on `claude/big-pots-1`; nothing is played with it before the test of thinking with three in is read and the manager says so).

- **Not `main`:** `main` has `many=` and the words of the mend since #474, but not the player of the machine-written habits (`on=`), so these lines stop there with an error. The commit is `main` of 31 December, 05:57 UTC (`fd0f6d12f`), with that player and its tests, and nothing else in the engine. All tests of `exam` pass there (136, none failed).
- **It plays the first match again, move by move:** the first 100 hands of table number 16 against today's bot, all 93 decisions that differ from the file, with the same values. So the tables can be compared one by one with those of 30 December.
- **The bot is still the right one:** our best bot is a new one since 31 December, but only where it sits alone. Where two or more of ours sit, as the five here, it is still the bot of 30 December (`exam/told/FROZEN_NEXT.md`).
- **Tried on practice cards** (1,321,760, 60 hands each, nobody looked at who won): `today` and `bc` with `MANY=1000/2000` both run, `odd` 0. On this slow machine 60 hands took 7.9 core seconds a hand with three in and 7.7 without. That is too few hands to change the table above.

Files as in section 5, once on each machine, then one line:

```
(cd engine && cargo build --release -p exam --example forks)
export FILE=... MEND=... CARDS=... BIN=$PWD/engine/target/release/examples MANY=1000/2000 OUT=docs/research/runs/exam/thinker/fuzzing/rows/three
M=docs/research/runs/exam/thinker/fuzzing/programs/mend.sh
SEED=1321348 COUNT=8 FIRST=0 bash $M whole today            # A: FIRST=0, 8, 16, 24, 32 on five machines
SEED=1321348 COUNT=8 FIRST=0 bash $M whole bc               # B: the same five
SEED=1321723 COUNT=4 FIRST=0 bash $M whole today g-good; SEED=1321723 COUNT=4 FIRST=0 bash $M whole bc g-good      # B: FIRST=0, 4, 8, 12, 16 on five machines
```

Each part is read once, when it is whole, with `programs/three.py`.

## 4c. Part A, the answer (read once at 11:42 UTC on 31 December): not shut, but most of it is gone

**In short:** we let the bot think also where three or more are left, and the man with the ten habits sat down again, with the same cards. Where he won 2.3 before he now wins 0.9. We had said beforehand that at least half must be gone *for certain*, two errors counted. It misses that by a little: so by our own line the leak isn't shut. In all he loses 2 blinds in a hundred hands. Nobody has to fear him.

`t-ours` alone among five of the best bot of 30 December with `many=1000/2000`, cards 1,321,348, 40 table numbers of 500 hands, all with details (`results/three-part-a.txt`). bb/100 in his chips:

| | Today's bot | It thinks with three in | Change on the same cards |
| --- | --- | --- | --- |
| **Flop and turn, three or more left** (the same 32 numbers) | +2.32 ± 0.30 | +0.89 | **-1.43 ± 0.24** |
| The same, all 40 numbers | not written down | +0.79 ± 0.30 | |
| River, three or more left | +0.14 ± 0.06 | +0.09 ± 0.05 | |
| Two left (the same 32) | -2.67 ± 1.38 | -2.79 ± 1.23 | -0.12 ± 0.54 |
| **In all** (40 numbers) | **-0.10 ± 1.15** | **-2.07 ± 1.03** | **-1.97 ± 0.53** |

- **By the rule: NOT SHUT.** What is left less half of what it was is -0.27 ± 0.22, and with two errors +0.18; it had to be under 0. It is near the line, and near isn't shut.
- **The line of 5 for a hole:** far from it. -2.07 and two errors are 0.0.
- **Where the rest lies** (looked at after the verdict, it decides nothing): almost all that went, went on the flop (+2.03 to +0.64). The turn is as it was (+0.29 ± 0.14 and +0.25 ± 0.14), but that is little and its error is big.
- **Why something stays** isn't shown by this match. The brake (`known=0.01`, 4b) is what I expected before, and nothing here speaks against it or proves it.

**The rows are whole:** ten pieces from five machines (`rows/three/part-a-*.tar.xz`), every table number once, `odd` 0, and at all 40 the plain file wins the same as on 30 December, so the cards are the same. The engine was `ed1bc2060`, the same as this branch's. 39 core hours.

### What follows: part B needs another form (written before any hand of it)

The plan says: not shut, so part B. But part B asks for `bc` *beside* the thinking with three in, and **that thinking stays off** since its own test (10:34 UTC today, `three_in/INSIDE.md` on `claude/yardstick-2`: +0.30 ± 0.22 at strong tables, "neither yes nor no"). So part B as written would mend a bot that we don't have, and the one we have keeps its 2.3.

| | What is asked | Core hours |
| --- | --- | --- |
| **B1, what I proposed at 11:47 UTC** (no longer first, see the next heading) | `t-ours` against **the bot as it is, with `bc`**, no `many=`. Cards 1,321,348, the same 40 numbers, the same line: what is left on the flop and the turn with three or more left, less half of today's 2.32, and two errors, under 0 | 27 |
| B2, as in 4b | the same with `many=` in both. Only worth it if somebody still wants to bring that thinking in | 39 |

- **What I expect of B1:** shut. Where three or more are left nobody thinks in that bot, so the plain file answers, and there `bc` turned +2.08 into -1.64 (step 1).
- **One more condition for B2, if it is played:** the line alone would be too easy there. 0.89 is left, and 0.2 less would already pass, which could be luck. So `bc` must also take something itself: with `bc` less without it, two errors added, under 0.
- **`g-good` only after `t-ours`, and only if that is shut.** If it isn't, `bc` is out anyway, and his 27 (B1) or 39 (B2) core hours are saved. His line stays as in 4b.
- **Then the cost** (step 3, about 53 core hours). There our bot sits alone at the table, so it has to be asked of `next`, our best bot for that since this morning, and no longer of the bot of 30 December. `bc` goes into its name (see below); how it plays there isn't measured.

**What it is worth** (more under the next heading)**:** at most the 2.3 that somebody wins who knows this leak and plays only for it, and only from us. Nobody at the exam's tables was built to do that. It is a mend for safety, not strength, so it may well wait behind the big exam.

**The start line for B1** (commit and files as in 4b, five machines, about an hour and a half each, `FIRST=0`, 8, 16, 24, 32; **without** `MANY`):

```
unset MANY; SEED=1321348 COUNT=8 FIRST=0 OUT=docs/research/runs/exam/thinker/fuzzing/rows/bc bash $M whole bc
```

This line was tried here at 11:46 UTC on practice cards (1,321,760, 60 hands): it runs, `odd` 0, and nobody looked at who won. The seconds behind the 27 core hours are those of 30 December (4.9 a hand on ordinary machines); part A took 7.0. **Nothing of B is started before the manager says so.**

### Is `bc` worth its test in a bot without `many=`? (the manager's question of 11:43 UTC, answered at 12:10)

*The manager had said yes to B1 at 11:49 UTC, before this was written, so B1 was played first after all: 4d. The lines for the cost are now those of [STEP3.md](STEP3.md).*

**In short: not the whole of it, and not now.** The leak is there, but it costs us little, and the mend may cost as much. If it is asked at all, then the cost first, and there the folk first.

**What part A says about it:** only what is left when the thinking helps. In the bot without `many=` nothing has changed, the 2.3 are there in full, and `bc` would very likely shut them (section "What follows", B1). So the question isn't whether it mends, but what the mending is worth:

| | bb/100 |
| --- | --- |
| What the man with the ten habits wins there from **five** of ours together | 2.3 |
| What **one** of ours loses to him, a fifth of it (reckoned, not measured) | about 0.5 |
| What `bc` may lose at the folk and still pass (section 4, step 3) | 0.5 |
| What the wider mend (`small-bets`, on every street, whoever is in) lost at the folk | 1.9 ± 0.3 |

- **The gain is only against somebody who knows the leak.** `next` sits alone, so it loses its fifth to each such man at the table, and to others only what they stumble on.
- **The line allows a loss as big as that gain,** and at everybody's table. I wrote that line when the leak looked like something for five of ours. For `next` it is too wide: 0.2 would be right, as among the strong strangers. A narrower line needs more hands, not fewer.
- **Among `second` and `small` it does almost nothing,** so no strength is to be had there. At weak tables it may win or lose, nobody knows; the 1.9 speaks for losing, but `bc` speaks far less often than that word did.

**So I take back the order that I proposed at 11:47 UTC (B1, then the cost).** What B1 would say we can nearly guess, and what the cost would say we can't. If it is played:

1. **The folk first,** `next` with `bc` against `next` without. That is where the mend is most likely to fail, by the 1.9 above. If it is behind there for certain, `bc` is out, and the other 65 of the 80 core hours aren't needed. All lines have to be passed anyway, so asking the hardest one first makes nothing easier.
2. Then the exam's three weak kinds and the strong strangers.
3. B1 and `g-good` last, only for a word that costs nothing.

**What I'd do:** put `bc` in the drawer, with "somebody at our tables plays for this leak" or "machines have nothing better to do" as the events that take it out. The one thing that can be had for nothing is the folk's part on this container alone, because it is free now. The hours for it are being measured (`next` plans ahead, so it is slower than the bot in the table of section 3).

`programs/mend.sh` can now ask the cost of `next` (`AS=next`, off unless named). Both names, with and without it, are the frozen pages' to the letter.

## 4d. B1, the answer (read once at 13:50 UTC on 31 December): shut by the line, but only just

**In short:** this time our bot didn't think more, it only read small bets and very big bets better where three or more are left. The man with the ten habits sat down again with the same cards. On the flop and the turn he now wins 0.5 instead of 2.3. That is enough by our line, by a hair. But on the river he wins a little more than before, and our line didn't look there. In all he does much worse than before: he loses nearly 3 blinds in a hundred hands.

Played on the manager's word of 11:49 UTC: `t-ours` alone among five of the best bot of 30 December with `bc`, no `many=`, cards 1,321,348, the same 40 table numbers (`results/b1-bc.txt`). bb/100 in his chips, the same 32 numbers unless it says 40:

| | Today's bot | It thinks with three in (part A) | **With `bc`** | `bc` less today, same cards |
| --- | --- | --- | --- | --- |
| **Flop and turn, three or more left** | +2.32 ± 0.30 | +0.89 ± 0.29 | **+0.50 ± 0.35** | **-1.82 ± 0.26** |
| River, three or more left | +0.14 ± 0.06 | +0.09 ± 0.05 | +0.49 ± 0.16 | +0.35 ± 0.15 |
| All three streets | +2.47 ± 0.30 | +0.98 ± 0.29 | +1.00 ± 0.37 | -1.47 ± 0.30 |
| Two left | -2.67 ± 1.38 | -2.79 ± 1.23 | -3.74 ± 1.26 | -1.07 ± 0.61 |
| **In all, 40 numbers** | **-0.10 ± 1.15** | **-2.07 ± 1.03** | **-2.79 ± 1.08** | **-2.69 ± 0.58** |

- **By the rule: SHUT.** What is left on the flop and the turn less half of what it was is -0.66 ± 0.27, and with two errors -0.13; it had to be under 0.
- **But my line had a gap, and I say so against myself.** It leaves the river out. I wrote it that way for part A, because there the file plays the river in both bots. For B1 I took it over as it was, and `bc` *does* speak on the river. With the river in, the figure is -0.24 ± 0.30, with two errors +0.37: that wouldn't be shut. The rule stands as it was written, but nobody should read more into it than "well over half of it is gone".
- **I had expected more:** -1.6, as in the plain file (step 1). It is +1.0. Why the whole bot gains less than the file, I don't know.
- **`bc` and the thinking with three in do about the same** against him: +1.00 and +0.98 are left on all three streets, 0.02 ± 0.34 apart. That one is called shut and the other not is luck of the line. `bc` costs no time, the thinking does.
- **In all it is a clear gain against him,** 4.6 errors. That is about 0.5 for each of the five bots.

**The rows are whole:** five pieces (`rows/bc/`), every table number once, all with details, `odd` 0, the plain file wins the same as on 30 December at all 40. 32 core hours.

**What follows:** by 4c the opposite player (`g-good`, 27 core hours) would be next, and then the cost. I'd turn that round and do neither now: [STEP3.md](STEP3.md) says why.

## 5. How to play it

Seeds for the mend are 1,321,721 to 1,321,760: the habits 721 and 722, the tables 731 and 732, practice 760. From the repository's root, with the engine of this branch, once on each machine:

```
(cd engine && cargo build --release -p exam --example forks)
export FILE=... MEND=... CARDS=... SECOND=... SECOND_CARDS=... SMALL=... SMALL_CARDS=... BIN=$PWD/engine/target/release/examples
export OUT=docs/research/runs/exam/thinker/fuzzing/rows/mend; M=docs/research/runs/exam/thinker/fuzzing/programs/mend.sh
```

**On hold since 20:08 UTC, see the status** (`bc`: steps 0, 1 and 3; 0 and 1 are played). One line a machine with 4 cores, two hours or less each. If there are fewer machines, from the top:

| Machine | Line |
| --- | --- |
| 1 | `for w in today a b c ac bc; do SEED=1321721 COUNT=120 bash $M hole $w; done; for t in second small; do SEED=1321731 COUNT=4 bash $M cost ac $t; done` |
| 2 | `SEED=1321731 FIRST=0 COUNT=36 bash $M cost bc folk` |
| 3 | `SEED=1321731 FIRST=36 COUNT=36 bash $M cost bc folk` |
| 4 | `SEED=1321731 COUNT=28 bash $M cost bc formula` |
| 5 | `SEED=1321731 COUNT=28 bash $M cost bc amateur; SEED=1321731 COUNT=14 bash $M cost bc gut` |
| 6 | `SEED=1321731 COUNT=28 bash $M cost bc learned; SEED=1321731 COUNT=14 bash $M cost bc mixed` |
| 7, with `B-small` | `export BOT=... BOT_CARDS=...; SEED=1321731 FIRST=0 COUNT=30 bash $M cost bc bot` |
| 8, with `B-small` | the same with `FIRST=30` |

Machine 1's line was played here, for `ac` at the two strangers and for `today` and `bc`.

**Only if the match says open** (step 2, for a word W that `where.py` leaves in): `SEED=1321348 FIRST=0 COUNT=8 bash $M whole W`, with `FIRST=0`, 8, 16, 24 and 32 on five machines, an hour and a half each. Then the eight lines above with that word in place of `bc`.

A piece that is there isn't played again. The first line of every row file says word, table and cards. The rows go unread to the branch of whoever played them; I read each step once, when it is whole, with `programs/cost.py` (`FOLDER WORD hole`, `FOLDER WORD whole`, `FOLDER WORD`).

**What this can't show:** how somebody does who learns against the mended bot for a long time. The habits are ten sentences and their opposites, done always. A bot that calls small bets more can be bled by small bets with good hands; the five opposite habits ask that, but only in the form in which I could think of it. And the people at the weak tables are made by us.
