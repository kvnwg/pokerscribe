# Two gears for the thinking: a high one while nobody still in looks weak

**The end, 31 December 2026, 12:38 UTC: no.** The sign works (strong or weak), but at a stranger with another tree every form of the high gear loses what it wins at one with ours. Nothing went to the real files; the switch is off unless named.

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
- **Everywhere else** the searcher of the name without the word plays, the very same one. If the words speak of the river alone, the high gear also plays the usual one's flops and turns. So nothing is solved twice.
- **How often it is on** stands in the rows of `forks` as a line of its own (`gears`), and `gears.py on` prints that and nothing else.
- **Tests** (`cargo test --release -p search --test gears`, and `our_searcher_with_a_crowd` in `yardstick`): with too many hands asked for, or with a leaning that nobody has, every chance of every decision is the one of the bot without the word; always high, it is the bot that has the new words in its own name; by the notes, it is the one or the other as they say; read by somebody else it is what it plays in its chair. All of it with and without `hands=posterior@river`, and beside `many=` where three or more are in.

## Step 3: a look on the lab files, both bots in one chair

Today's best bot in its lab form (`../three_in/programs/whole.py`, our lab file with its mend) against the same with a gear, both asked at every decision, and only the moves in which they differ priced, as in the exams (`more:NEW than TODAY`). Forms on the same cards: `doubt` (`blind-river=0.05`), `leaning` (`anchor=4&floor=0.0001`, the river's alone) and `both` of them.

*Changed on the way, each time before any row was looked at: at 22:18 UTC the doubt became the river's alone, because that is all that was ever measured (`blind=0.05` on the flop and the turn too is a question of its own, and nobody asks it here). At 22:36 the run began anew, because the two gears now share what they solve on the flop and the turn. That makes a session about half as dear, and no digit changes (tests `gears`).*

| Table, five of | Cards | Sessions of 300 hands |
| --- | --- | ---: |
| `other`, `spec` | 1,321,943 and 944 | 120 each |
| `formula`, `amateur`, `learned` | 1,321,945 to 947 | 24 each |

**Halved at 03:49 UTC, 31 December, with not one figure read:** 240 and 48 sessions a table (48 weak ones for `soft`) would have taken until 15:00 UTC, and the machines for the real files are free from about 12:45. Only seconds and counts of sessions had been looked at. The rule stays the same, and with fewer hands it is harder to pass at the weak tables.

**The rule, written at 22:10 UTC, before the first counted hand. Read once, at full length:**

- **Weak tables:** a form passes if the three together, two errors added, aren't behind by more than 0.3, and `odd` is 0.
- **Strong tables:** a form goes on to the real files unless the two together are behind by two errors. "It still wins" is said only at 2.5 errors.
- **What this can see:** in two practice sessions a form was off by 2 to 3 bb/100 a session. So 480 sessions have an error of 0.10 to 0.14. A true +0.3 would be seen at about two errors, +0.2 hardly. And neither lab stranger is the outside bot, at whose table both changes won. The answer comes from the real files; this look is there to find a fault.

**READ ONCE, 05:30 UTC, 31 December, at the length of 03:49** ([`results/look.txt`](results/look.txt); 120 sessions at each strong table, 24 at each weak one; `odd` 0 everywhere, chips within 2 errors of the forks). bb/100 more than today's bot:

| | `other` | `spec` | Strong ones together | Weak ones together | By the rule |
| --- | ---: | ---: | ---: | ---: | --- |
| `doubt` | +0.23 ± 0.07 | -0.12 ± 0.08 | +0.05 ± 0.05 | -0.04 ± 0.03 | goes on, nothing won yet |
| `leaning` | -0.14 ± 0.22 | -2.27 ± 0.41 | **-1.20 ± 0.23** | +0.08 ± 0.06 | **out** |
| `both` | +0.23 ± 0.25 | -2.13 ± 0.42 | **-0.95 ± 0.24** | +0.06 ± 0.06 | **out** |

- **The gear itself does what it should.** At the weak tables no form costs anything: the high gear answered 0% of the questions at `formula`, 4% at `amateur`, 8% at `learned`, against 86% and 75% at the strong ones.
- **`leaning=river`, the whole price of 4 big blinds, loses at `spec`** and wins nothing at `other`. At the outside bot's table, without a council, it had won 1.39 ± 0.10 over today's thinking ([`../anchored/`](../anchored/README.md), B). So its lead belongs to that table, not to strong players as such.
- **What was asked too much:** the sign can't tell strangers for whom a form is good from those for whom it isn't. It tells only weak kinds from everybody else.

**`soft`, READ ONCE, 08:34 UTC, 31 December: out by the same rule** ([`results/look-soft.txt`](results/look-soft.txt); seeds 1,321,966 to 970, 120 and 24 sessions a table, `odd` 0):

| | `other` | `spec` | Strong ones together | Weak ones together |
| --- | ---: | ---: | ---: | ---: |
| `soft` | +2.04 ± 0.94 | **-4.82 ± 0.76** | **-1.39 ± 0.60**, 2.3 errors behind | -0.02 ± 0.04 |

- **So no form but `doubt` may go to the real files, and `doubt` has won nothing worth a machine (+0.05 ± 0.05). Step 4 isn't started.**
- **The picture is the same for all three forms that play closer to the book:** fine or good at `other`, who plays our tree and has learned what we have, and a clear loss at `spec`, another tree with ten card groups. Playing close to the book pays where the others play like the book. The map's strangers (60 and 40 groups) lay nearer to us than `spec` does. Whether the outside bot is more like the one or the other isn't known here.
- **The sign was made to tell weak kinds from everybody else, and it does that.** It wasn't made to tell who plays like our book, and that is the question that counts for these forms.

**The engine after the merge with main:** all 776 tests of `search`, `council` and `exam` pass (09:31 UTC, 31 December; 18 wait for built tables or the nightly run).

### A stricter line (written 08:34 UTC, before a hand of it; an idea after the fact, so on fresh cards)

The notes know more than the sign asks. In the pots of step 1 (hands 101 to 300; both halves, 1,321,941 and 942):

| High where the leaning to "unlike us" is at most | `other` | `spec` | `learned` | `amateur` |
| ---: | ---: | ---: | ---: | ---: |
| 3, today's line | 100%, 99% | 93%, 91% | 1%, 2% | 0% |
| -6 | 98%, 97% | 61%, 62% | 0% | 0% |
| **-15** | **83%, 80%** | **23%, 22%** | 0% | 0% |
| -20 | 65%, 62% | 8%, 9% | 0% | 0% |

So with -15 the gear is high for whoever really plays like our file, and hardly for `spec`. **Asked:** `soft` with `gear=unsure/-15/50`, inside the new best bot, 240 sessions each at `other` (1,321,975) and `spec` (1,321,976), [`programs/stricter.sh`](programs/stricter.sh).

**The rule:** it is worth a word to the manager if the two tables together are ahead by 2 errors and neither is behind by 2. It starts nothing by itself. -15 was picked from the table above and nothing else is tried on these cards. The weak tables aren't played: whatever -15 lets through, 3 let through as well, and there `soft` cost 0.02 ± 0.04.

**Looked at too early (12:16 UTC, 31 December), my mistake:** the wait ran into its time limit and I took that for the end, so the figures were read with 220 of the 240 sessions at each table. The run wasn't touched and goes on to its fixed length. It is judged there, by the rule above.

**READ at full length (12:38 UTC, 240 sessions a table; [`results/stricter.txt`](results/stricter.txt)): no.** The early look changed nothing: it had said the same with 220.

| `soft` with `unsure/-15/50`, over the best bot of today | bb/100 | High gear on |
| --- | ---: | ---: |
| `other`, our own tree | +1.19 ± 0.39 | 56% |
| `spec`, another tree | **-0.82 ± 0.16** | 16% |
| both alike | +0.18 ± 0.21 (0.9 errors, 2 asked) | |

`odd` 0. The rule asked for 2 errors together and for neither table behind by 2; `spec` is 5 errors behind. **The stricter line keeps the gain at whoever plays like our file, and lets the gear come on often enough at a real stranger to lose there.** The sign knows "not weak", it doesn't know "like us". So the two gears end here: nothing goes to the real files, and the switch stays in the engine, off.

## Step 4: the plan for the real files (the rule stands, the sizes come from the lab's scatter)

Today's best bot to the letter ([`../exam/told/FROZEN_NEXT.md`](../exam/told/FROZEN_NEXT.md)) against itself with `gear=unsure/3/50/...`, in one chair, by the exams' ruler, 300 hands a session. Programs: [`gears.py`](programs/gears.py) and [`real.sh`](programs/real.sh).

**Changed at 07:35 UTC, 31 December, before any row of a real file: the bot under the gear is the best bot of today,** no longer that of 30 December. It is our best since 05:12 UTC wherever it sits alone, which is what it does at all six tables here. It differs in two ways that touch the gear: on the last card its thinking starts from the council's guess of the others' cards, and its brake lets it fold to the last 40 blinds after a fourth raise that was called (`unless=lost`). The look at the lab (step 3) was on the bot of 30 December; `soft` with a stricter line plays on the new one (above).

| Table, five of | Cards | |
| --- | --- | --- |
| `bot`, the outside bot | 1,321,951 | strong |
| `second` and `small`, our own strangers | 1,321,952 and 953 | strong |
| `formula`, `amateur`, `learned` | 1,321,954 to 956 | weak, the exams' people |

**The rule, written at 22:46 UTC on 30 December, before any hand on a real file:**

1. **First, is the gear on at all?** After the first four pieces at `bot` (40 sessions) `gears.py on` is read, and nothing else. If the high gear answers fewer than 40% of what the thinking is asked there (mostly last cards of two, each asked with every hand), the test stops: the lab's strangers were too much like us. (In one practice session in the lab it was 82% at `other` and 0% at `formula`.)
2. **Two questions side by side on the same cards, `soft` and `both`.** Each gets a yes if the three strong tables together, each counting the same, are ahead by 2.8 errors (2.8 and not 2.5, because they are two tries), and the three weak ones together aren't behind by 2. If both get a yes, the one that is further ahead at the strong tables goes on.
3. **Only if both say no, each half by itself,** `doubt` and `leaning`, by the same two lines, also with 2.8 errors.
   - **Changed at 05:32 UTC, 31 December, before any row of a real file: `both` and `leaning` aren't asked.** Step 3's rule threw them out: at the lab's strong tables they are 3.9 and 5.1 errors behind. So `soft` is the question, if it passes its own look, and `doubt` is asked only if `soft` says no. The bar stays at 2.8 errors.
4. `odd` has to be 0 and the chips within 3 errors of the forks. Read once, when all machines are done.
5. **A yes** means: on to the exam, together with thinking for three and more if that passes. It adopts nothing.

**The start line's program ran through once in small** on the lab files (22:57 UTC, seed 1,321,973, one session at `other` and one at `formula`): rows, pushes and headline were there, and `odd` was 0. Again with all four forms at 02:20 UTC, 31 December (seed 1,321,974, never counted): the same; the high gear answered 92% of the questions at `other` and none at `formula`.

**The third form, `soft`: `blind-river=0.05&step=4`, a small step from the book on the last card with the smaller doubt** (in since 23:48 UTC, 30 December, by the manager's word of 23:43, before any row of a real file). The map of strong tables says why (`../strong_map/README.md` on branch `claude/mixed-pots-1`, "The fresh hands, both tables", 240,000 hands at two lab strangers): on the river, over today's moves there, `step=4` with the doubt of 5% wins +2.35 ± 0.38, all of it at the stranger who is most like our file (+4.67 ± 0.53, the other +0.03 ± 0.56). `both` stands at +0.45 ± 0.21 there. Alone and without a council `step=4` lost 4.9 at the amateurs' table ([`../anchored/`](../anchored/README.md)), which is what a gear is for.

- **Its own look on the lab files first,** as in step 3 and by its rule (weak tables together, two errors added, not behind by more than 0.3; strong ones together not behind by two errors; `odd` 0), on fresh cards: 1,321,966 to 970, 120 sessions at each strong table and 24 at each weak one, after the look at the other three.
- **Its floor stays the usual 1%** (a move that the file makes more rarely counts as made that often). The map tried `floor=0.0001` on 240,000 fresh hands (00:16 UTC, 31 December): only 0.23 ± 0.12 better, 1.9 errors, not enough by the map's rule. The same hands confirm the form itself: +2.09 ± 0.39 over today's river moves, after +2.35 ± 0.38, and no loss at either table.

