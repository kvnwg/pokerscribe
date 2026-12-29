# The quick bot: what has a bot made in two hours that ours lacks?

26 December 2026, $0. Nothing here adopts a version or changes a gate. ± is one standard error, wins are bb/100 (big blinds per 100 hands), 100 big blinds each, no rake.

**The plan below was written and pushed before the first counted hand.**

## Like you're five

An assistant made a poker bot in two hours, without looking at ours. It is about as good as our best bot, which had practised about twenty times as long, and it wins more from people who play badly. So: what does it do better? And is there a catch, a hole that a clever thief would find?

- **The bot** (`../week_bot/`) is ours to take from. The sealed one stays as it is; the changed ones here are other bots with other names.
- **The catch we look for first:** a thief who has read the bot's whole book and knows what it does with every hand. Our own file alone loses about 40 to him with ordinary bets and about 320 with any bets.
- **What we found:** the catch is real. The thief takes about 100 with ordinary bets, two and a half times as much as from ours, and more practice doesn't help. What it does better against weak players it learned in its practice, because now and then somebody at the practice table played loosely on purpose. Without them nothing is left of its lead. A smaller help is that it never makes a move it would make only rarely. Neither goes into our bot as it is, because both open the door wider for the thief.

## The answer (27 December, 14:06 UTC)

All five questions are answered. Among five of the outside bot the two-hour bot and our file alone are level as far as we can see (+0.72 ± 0.51, part 6). Two side parts of the plan weren't played, and I wouldn't play them, because the recipe is out anyway: the trained attacker against the quick bot itself (`learned-again`), and the attackers against it with moves under 10% dropped.

| What it has | Should our bot take it? | Why |
|---|---|---|
| Rule 4, no rare moves, in our file | **No** | +0.56 ± 0.19 at weak tables, costs 10.93 ± 1.50 against ordinary bets and 21.87 ± 4.02 against a trained attacker |
| Rule 4 in the council, against recognised amateurs and folk only | **Not now.** First a test with somebody who plays like an amateur on purpose and then attacks. My advice: leave it | It would bring about 1 over the four kinds (+2.69 ± 0.37 and +1.73 ± 0.46 there), perhaps less, because the council may already get it. And the trained attacker is clearly better off with it |
| The river solver | **No** | Nothing at weak tables (-0.07 ± 0.30) |
| The whole recipe, trained for longer | **No** | An attacker with ordinary bets wins 48 more, and three times the training takes nothing off |
| Loose seats in the training | **Not in the file.** Our own trainer has tried it, at a better price, and failed its rule | They are the whole lead at weak tables (13.46 ± 0.50), and the attacker with ordinary bets wins 22.33 ± 1.60 more because of them |
| Stretched bet sizes in the training | **No** | They cost about 2 at weak tables and close no hole that we can see |

## Should our bot take "drop the rare moves"? (26 December, 08:58 UTC)

**In the file: no. In the council, only against players it has recognised as amateurs or folk: not before a test with a faker** (changed on 27 December, when the trained attacker was read; before that it said "worth a try, for a small gain").

| `big-tree` with moves under 20% dropped, against `big-tree` as it is | bb/100 |
|---|---:|
| wins more at the four weak tables together | +0.56 ± 0.19 |
| wins more at `amateur` / `folk` | +2.69 ± 0.37 / +1.73 ± 0.46 |
| wins more at `formula` / `learned` | -1.35 ± 0.31 / -0.82 ± 0.36 |
| **loses more to the attacker with ordinary bets** (five of it, 50,000 deals) | **10.93 ± 1.50** |
| loses more to the attacker with any bets (11,000 deals) | -7.25 ± 3.75, so not more |
| loses more to a perfect opponent on the river, for the milder 10% (another session, `../exam/thinker/holes/README.md` on `claude/exam-thinker-review-1`) | 2.49 ± 0.15 |
| **loses more to a trained attacker** with any bets (two trainings, 100,000 deals; read 27 December) | **21.87 ± 4.02** |

- **Why not in the file:** it costs far more against somebody who looks for the hole than it brings from everybody else. The exam allows 10 more with ordinary bets; 10.93 plus 2.5 errors is 15.
- **Why it looked possible in the council:** it plays its moves only against players it has recognised, where such an attacker doesn't sit, and "pays first" limits what a faker can take. Used at the right two tables alone it would bring about 1.1 on average over the four.
- **The narrow form is enough:** after the flop, don't raise a bet where the file would do so in under a fifth of the cases. At `amateur` that alone is 1.39 ± 0.25 of 2.53 ± 0.59, on 1 hand in 400.
- **Not known:** whether the council already gets this money with the moves it makes today. That needs the council with and without it on the same cards, then a new freeze and the exam's three questions.
- **The mild forms are cheap, and they bring next to nothing** (complete, 23:19 UTC; the same 50,000 and 11,000 deals):

  | dropped | weak tables, all four | ordinary bets: he wins more | any bets: he wins more |
  |---|---:|---:|---:|
  | under 20% | +0.56 ± 0.19 | 10.93 ± 1.50 | -7.25 ± 3.75 |
  | under 5% | +0.31 ± 0.11 | 1.96 ± 0.77 | -3.99 ± 1.82 |
  | under 3% | +0.16 ± 0.09 | 1.60 ± 0.59 | -3.32 ± 1.37 |

  Under 5% and under 3% stay inside the exam's limits for both simple attackers (10 and 20 more, with 2.5 errors added). What he wins more with ordinary bets is clear for all three forms. With any bets he wins a little less from each, and none of that is clear (2.4 errors at most). But a third of a big blind per 100 hands isn't worth an exam of its own.
  If a new file goes to an exam anyway, the 5% form is the only one that could ride along, and only if the trained attacker doesn't win clearly more from it. (He doesn't by the rule, but I would leave it out all the same: see below.)

**What the trained attacker's result will mean** (written 26 December, 22:00 UTC, before one of its rows exists; "clear" is the plan's 2.5 errors with the distance between the two trainings in it):

- **He wins clearly more with 20% dropped:** the council may not use the rule before a test in which somebody plays like an amateur on purpose and then attacks. Without that test the line in `waiting.json` stays shut.
- **Not clearly more:** no proof of safety. The page says how much could still be hidden, and the council's idea goes on as it stands, with its freeze and the exam's three questions.
- **The file stays as it is in both cases.** The 5% form gets the same reading; it matters only for the ride along above. (Added 23:24 UTC, the trained attacker still learning, nothing scored.)

### What the trained attacker says (27 December, 02:34 UTC; read once, both trainings together)

He starts with nothing and learns over 33.5 million of his own decisions how to beat five of one frozen file, with any bet size. Then he plays 100,000 fresh deals from all six seats.

| Our file, moves dropped | he wins (two trainings) | more than from our file as it is | by the rule |
|---|---:|---:|---|
| none | 588.6 and 594.9 | | |
| under 3% | 589.7 and 598.5 | +2.33 ± 2.06 | not clear; up to 7.5 more could be hidden |
| under 5% | 604.9 and 600.1 | +10.82 ± 5.80 | not clear; up to 25 more could be hidden |
| under 20% | 613.8 and 613.4 | **+21.87 ± 4.02** | **clearly more** |

- **Dropping rare moves under 20% is unsafe,** by the rule written before a row existed. So the council may not use it before a test in which somebody plays like an amateur on purpose and then attacks. For about 1 bb/100 that test, a new freeze and an exam aren't worth it: I would leave the idea.
- **The simple attacker with any bets saw nothing of it** (7.25 ± 3.75 less). The page had warned of that in its plan: he looks one move ahead.
- **Under 5%: leave it out too.** By the rule it isn't clear, because the two trainings lie far apart (+16.4 and +5.3). But the best guess is twice the 5 that BR6 may win more from a new file of ours, and there is only +0.31 to gain.
- **Checked after the fact, because two trainings are few:** with the luck of a training taken from all eight together (3.9), the three figures are 0.5, 2.5 and 4.6 errors. The verdicts stand.
- **What it says about our best bot: nothing bad.** When it thinks, it leaves out moves that the file makes under 1 time in **100**, far milder than anything here, and `../exam/thinker/holes/README.md` has looked for holes in it directly.
- **Don't read the 590 as what our best bot loses.** This is the file alone, as it stood on the morning of 26 December: without the two mends, for tiny bets and for very big raises, and without council or thinking. It is all from bet sizes that the file doesn't know: with the file's own sizes such an attacker never gets ahead (`../adapting/README.md`, which found 568 to 590 with any size after ten million hands). Whether dropping moves costs the same once they are mended isn't known.
- It is a floor: a better attacker could win more. 0 illegal moves on either side in 4.8 million hands. The deals are the same for all eight. To read it again: `python3 -I programs/read.py rows/learned-big`.

## Results so far

**1. The catch is real, for ordinary bets: the verdict is "far more than ours" (26 December, 07:54 UTC).** The thief who bets ordinary sizes wins about two and a half times as much from the two-hour bot as from ours. The thief who may bet anything wins about the same from both, and that is a lot.

| Five of this bot against the attacker | He wins with ordinary bets (`fcpa6`) | with any bets (`wide-t`) |
|---|---:|---:|
| the two-hour bot, sealed | **+102.26 ± 1.40** (100,000 deals, his play before the flop is the bot's own) | **+332.38 ± 6.23** (22,000 deals) |
| the two-hour bot, he plays `big-tree`'s way before the flop (`same`) | **+104.48 ± 1.49** (100,000 deals) | |
| the same bot with no move dropped (`clean-0`), the first half of the same deals | +86.58 ± 2.00 (50,000 deals) | +307.94 ± 9.05 (11,000 deals) |
| `big-tree` on the same deals, he plays its own way before the flop | **+40.30 ± 1.34** (100,000 deals) | **+324.06 ± 5.36** (22,000 deals) |
| `big-tree`, from the exam: other deals, and he plays R+'s way before the flop | +39.65 ± 2.67 | +338.5 ± 5.3 |

- **Ordinary bets: FAR MORE than ours, by the plan's rule.** With the same play before the flop against both, on the same 100,000 deals, he wins **64.18 ± 1.88** more from it. The exam allows 10. (With each bot's own play before the flop: 61.96 ± 1.84.)
- **Any bets, the same deals: he wins 8.32 ± 6.82 more from it than from ours. By the plan's rule: not settled.** The difference and 2.5 errors come to 25, and the exam allows 20. No difference is seen, and up to 25 can't be ruled out. The size was fixed beforehand, so it isn't played on.
- **Practising with stretched bet sizes has not closed the big hole.** That was the hope for this part of the recipe: a bot that has seen every size should lose less to odd ones. It loses about as much as ours. Without the stretching it loses the same (part 5).
- **Where he gets it:** 86 of the 102 in pots of two, 15 in pots of three. By his own estimate, pushing all-in on the flop is worth more to him than anything else he does: he does it in 42 of 1,000 hands against this bot, and in 15 of 1,000 against ours. Dropping no move changes nothing about it (42 again). So the bot answers a very big flop bet badly, and that comes from its training. Looked at after the fact, not planned: a hint for what to test, not a finding.
- **Rule 4 is a part of the hole, not the main one** (06:09 UTC). On the same deals the attacker wins 15.27 ± 1.66 less with ordinary bets and 37.32 ± 6.32 less with any bets when the bot drops nothing. That still leaves about 87 with ordinary bets, against 40 from ours. The rest comes from the training itself: its length, what it forgets, or its loose seats.
  LBR6 sees only a part of what a trained attacker would, so the true price of rule 4 is higher.
- 0 illegal moves on either side in 2.4 million hands.

**2. Why it wins more at weak tables: about three fifths is its training and how it sees the game, two fifths is rule 4, and nothing is the river solver (26 December, 13:28 UTC, complete).** 5,000 sessions a table, the same people and cards. Compared is our file alone, without the council.

| More than `big-tree`, bb/100 | formula | amateur | learned | folk | **all four** |
|---|---:|---:|---:|---:|---:|
| the two-hour bot, sealed | +28.23 ± 0.93 | -5.40 ± 1.18 | +15.01 ± 1.01 | +11.26 ± 1.35 | **+12.28 ± 0.56** |
| moves under 10% dropped (`clean-10`) | +28.52 ± 0.93 | -9.47 ± 1.18 | +13.79 ± 1.02 | +8.11 ± 1.35 | **+10.24 ± 0.57** |
| no move dropped (`clean-0`) | +27.74 ± 0.94 | -14.79 ± 1.19 | +12.66 ± 1.04 | +3.77 ± 1.36 | **+7.34 ± 0.57** |
| *so rule 4 is worth* | +0.49 ± 0.50 | +9.40 ± 0.65 | +2.35 ± 0.53 | +7.49 ± 0.76 | **+4.93 ± 0.31** |

- **Rule 4 is clear: +4.93 ± 0.31** over all four tables, nearly all of it at `amateur` and with the folk. It helps this bot nine times as much as it helps our file (+0.56 ± 0.19). My reading, not tested: after 90 minutes of training its rare moves are mostly noise, ours less so.
- **The other 7.34 is what it learned**, above all at `formula` and `learned`: its training, and how it sees the game. Part 5 says which: without the loose seats nothing of the lead is left.
- **The river solver brings nothing at weak tables:** without it the bot trained again wins 0.07 ± 0.30 less, which is nothing (`amateur` -4.14 ± 0.58, folk +2.53 ± 0.78, `learned` +1.41 ± 0.52, `formula` -0.10 ± 0.45), and it plays about fifty times faster.
- **Our best bot isn't our file alone.** With the council it is already ahead of the two-hour bot over the four kinds, by 6.4 ± 1.3 after rake, and behind only at `formula` (-7.8 ± 2.1) and `learned` (-3.0 ± 2.4) (`../week_bot/README.md`). So what could still be taken is smaller than this table looks.

**3. The recipe repeats (13:28 UTC).** Trained again with another seed (`again`), it wins +0.98 ± 0.66 more than the sealed one at the four weak tables, -0.22 ± 0.95 alone among five of the sealed one, and the attackers win about the same from it (`fcpa6` 5.68 ± 2.28 less, `wide-t` 7.17 ± 8.49 less). A third training of the recipe (`again-2`) says the same: +0.87 ± 0.65 more than the sealed one at the weak tables.

**4. More training doesn't make it safe, so the long training doesn't start (13:28 UTC).** By the rule written down before any attacker row was opened:

| No move dropped, the attacker wins | ordinary bets (`fcpa6`, 50,000 deals) | any bets (`wide-t`, 11,000) |
|---|---:|---:|
| after a third of the training | +80.71 ± 1.97 | +265.21 ± 8.93 |
| at the end | +80.45 ± 1.97 | +302.88 ± 8.95 |
| so the last two thirds of the training took off (d) | +0.26 ± 2.20 | **-37.67 ± 8.61: the hole grew** |
| the sealed bot without dropping, more than `big-tree` | **+48.32 ± 2.62**, limit 10 | -16.63 ± 9.74, limit 20 |

- **(a) fails:** with ordinary bets he wins 48.32 more than from ours; minus 2.5 errors that is 41.8, and 10 is allowed. **(b) fails:** three times the training took nothing off that gap. One of the two had to hold. (The second condition does hold: `clean-0` isn't behind our file at the weak tables.)
- **So `long` and `long-400` aren't trained, and a paid training of this recipe isn't worth asking for.** Its hole is in how it sees the game or in what it practises, not in too little practice.
- What this can't say: one training, looked at twice. And `long` could have grown at the weak tables. The rule asks for safety first.

**5. The loose seats are the whole lead, and a good part of the hole (26 December, 21:05 UTC; read once).** In the sealed bot's practice each other seat plays loosely with a chance of 7%: half its own play, half mostly calling, also as the first one in. Each bot trained here drops rare moves (rule 4) and got one training of 795.7 million rounds.

| bb/100 | trained again, nothing changed (two trainings) | no loose seats | no stretched sizes |
|---|---:|---:|---:|
| four weak tables, more than `big-tree` | +13.72 ± 0.74 and +13.62 ± 0.73 | **+0.21 ± 0.60** | +15.63 ± 0.70 |
| the attacker wins with ordinary bets (`fcpa6`) | +96.17 ± 1.97 and +95.85 ± 1.96 | **+73.68 ± 1.78** | +102.88 ± 2.01 |
| with any bets (`wide-t`) | +338.09 ± 8.72 and +334.52 ± 8.69 | +328.54 ± 8.07 | +337.82 ± 8.11 |
| alone among five of the sealed bot (relatives, no strength) | -0.22 ± 0.95 and +1.50 ± 0.95 | +0.84 ± 0.87 | +0.37 ± 0.98 |

By the plan's rule, against the mean of the two unchanged ones:

| | no loose seats | no stretched sizes |
|---|---:|---:|
| four weak tables | **-13.46 ± 0.50, clear** | **+1.96 ± 0.50, clear** |
| `formula` / `amateur` / `learned` / `folk` | -25.30 / -0.48 / -17.63 / -10.43 (± 1.0 to 1.5) | +1.01 / +5.20 / -4.01 / +5.63 (± 1.0 to 1.4) |
| `fcpa6` wins | **-22.33 ± 1.60, clear** | **+6.87 ± 1.65, clear** |
| `wide-t` wins | -7.77 ± 6.89 | +1.51 ± 6.71 |
| among five of the sealed bot | +0.20 ± 1.34 | -0.28 ± 1.33 |

- **Without loose seats the two-hour bot is level with our file alone at weak tables,** even with rule 4. So how it sees the game, few card groups and a short memory, brings nothing there.
- **The same seats open the door:** about 22 of the roughly 96 that the attacker wins with ordinary bets. Without them it is still 35.42 ± 2.48 more than from ours on the same deals, far over the 10 allowed. That part comes from something else in the recipe.
- **We know this trade already, at a better price.** Our own trainer with weak players in 10% of the seats won about 14 more at the same four kinds and gave `fcpa6` 7.5 ± 1.4 more; with 5% it was about 7.5 and 4.6 ± 1.3. Both failed their rule (at most 4 more), and two files of that sort, as a second file inside the council, brought too little for an exam (`../trainer_hands/weak_seats/README.md`, `../council/two_files/README.md`).
  Those were small files on another tree, so the comparison is rough.
- **Stretched sizes: no help seen where they should help.** With any bets the attacker wins the same with and without them; up to about 18 could still be hidden. The small gain at the weak tables is probably real: three trainings of the unchanged recipe lie within 1 of each other there. The 6.87 of `fcpa6` may be the luck of one training: the sealed bot has the unchanged recipe too, and `fcpa6` wins 5.68 ± 2.28 more from it than from `again`. The rule took that luck from the two unchanged trainings, which happened to come out almost the same.
- **Not known:** what the loose seats bring without rule 4 (every bot here had both), and whether it is their calling before the flop. In this bot's practice nobody else is ever the first to limp, except the small blind.
- **How sure are the errors?** The rule takes the two comparisons as independent, and they share a bot. Worked out session by session the errors are 0.62 and 0.61 at the weak tables, 1.95 and 2.03 for `fcpa6`. No verdict changes.
- 0 illegal moves. The rule stood on the page for all tests, but in `read.py` only for the weak tables; the rest was added and pushed before a row was opened (`178d619fe`). To read it again: `python3 -I programs/read.py rows/*`.

**6. Among real strangers: level, as far as 3.6 million hands can tell (27 December, 14:05 UTC; read once).** Alone among five of the outside bot's file, the same 12,000 sessions for both:

| | bb/100 |
|---|---:|
| the two-hour bot, sealed | -0.55 ± 0.49 |
| our file alone, `big-tree` | -1.27 ± 0.50 |
| **the difference** | **+0.72 ± 0.51, not clear** (2.5 errors are asked for, it is 1.4) |

- So it isn't shown to be better or worse than our file there. A lead of up to 2.0 or a lag of up to 0.6 could still be hidden. The two halves of the sessions say +0.46 and +0.99 (± 0.72 each).
- **That is remarkable for two hours of training, and it changes nothing:** its hole is far bigger than ours, and what it wins from weak players our best bot already gets with its council.
- This is our file alone, as on the morning of 26 December. Our best bot thinks after the flop, and that wins about 3.5 more at this table (`../anchored/full/README.md`).
- 0 illegal moves.

### Where does rule 4 win at `amateur`? (the manager's question, 07:36 UTC)

Looked at after the fact, on the first 1,000 of the counted sessions, played again: all 1,000 came out the same. There the rule is worth 11.18 ± 1.42, a little more than over all 5,000 (9.40 ± 0.65). Every hand is put down to the first move that the bot makes differently with the rule and without it.

| What the bot does with rule 4 | before the flop | after the flop | hands of 300,000 |
|---|---:|---:|---:|
| **doesn't raise somebody's bet** where it would do so only rarely (it folds or calls) | +2.26 ± 0.48 | **+5.35 ± 0.57** | 3,300 |
| folds where it would rarely call | +1.26 ± 0.33 | +0.81 ± 0.36 | 2,043 |
| everything else (checks, bets, sizes, calls) | +0.63 ± 0.58 | +0.87 ± 0.94 | 14,449 |
| **all** | **+4.15 ± 0.82** | **+7.03 ± 1.16** | 19,792 |

- **So nearly two thirds is won after the flop, and most of that by one habit: against these players, don't raise a bet when your own plan would do it only rarely.** My guess at the reason, not checked: such a raise is mostly a bluff, and these players call too much. Not betting first, or choosing another size, matters little.
- It is a small rule: 1,696 of 300,000 hands after the flop. That fits the idea of giving it to the council, only against players it has recognised as weak.
- **Our own file shows the same, a quarter as big** (07:36 UTC; 2,000 sessions on cards that no counted test uses, seed 1,319,570). With rule 4 `big-tree` wins 2.53 ± 0.59 more at `amateur`: 0.04 ± 0.34 before the flop, **2.49 ± 0.49 after it, 1.39 ± 0.25 of that by not raising a bet** (1,505 of 600,000 hands).
- Program: `programs/split.py`; the splits themselves: `split/sealed-amateur.txt`, `split/big-tree-amateur.txt`.

### Our own file with rare moves dropped, at all four weak tables (07:49 UTC, complete)

| More than `big-tree` as it is, bb/100 | formula | amateur | learned | folk | **all four** |
|---|---:|---:|---:|---:|---:|
| moves under 20% dropped (5,000 sessions a table) | -1.35 ± 0.31 | +2.69 ± 0.37 | -0.82 ± 0.36 | +1.73 ± 0.46 | **+0.56 ± 0.19** |
| under 5% (3,000) | +0.20 ± 0.17 | +0.88 ± 0.22 | -0.22 ± 0.22 | +0.40 ± 0.28 | **+0.31 ± 0.11** |
| under 3% (3,000) | +0.21 ± 0.14 | +0.41 ± 0.17 | -0.18 ± 0.17 | +0.20 ± 0.22 | **+0.16 ± 0.09** |

- **For everybody at once, rule 4 isn't worth taking.** Clear for 20% and 5% by the plan's rule, but well under one bb/100. At 20% it wins clearly at two tables and loses clearly at `formula`.
- **Against recognised amateurs and folk it is worth 2 to 3.** So it belongs, if anywhere, to a council that has recognised them, not to the file. The simple attackers win 10.93 more from it with ordinary bets (above), and the trained attacker wins 21.87 ± 4.02 more, so it isn't safe there either before a test with a faker (above).
- `big-tree` alone wins +30.10 ± 0.68, +15.78 ± 0.83, +36.28 ± 0.85 and +23.66 ± 0.96 at the four tables.

## What is different in it

1. It forgets most of the hand: a short description of the situation, not the whole betting line.
2. Every bet size is stretched at random in practice.
3. With a chance of 7% each other seat plays loosely for the whole hand.
4. At the table it drops moves it would play less than a fifth of the time.
5. It solves the river between two players on the spot.

## The programs

- `engine/crates/quick`: the bot as a library. `quick:FILE?groups=GROUPS[&river=off][&clean=0.1]` seats it anywhere, also for the attackers. `cut:0.2:NAME` is its rule 4 for any other bot.
- **Is it the same bot?** `programs/check/` plays 6,000 hands, half of them with random bets, and asks both the sealed bot's own code and the crate at each of 65,898 decisions. Before the river, and on rivers of more than two: never a difference. On solved rivers (2,729 decisions) the two mixes are apart by 0.001 on average for hands really in play,
  from rounding, and by 0.018 for hands that hardly ever come there (one solve answers for all hands; the sealed bot solves for each and gives such a hand a little weight first). The card groups come out byte for byte the same.
- `programs/helper.sh`: one part on one free machine. `programs/read.py`: every figure and verdict.

## What is checked in the code (26 December, 04:07 UTC)

- Passed: all tests of `quick` and `abr6`'s table tests; `app/tests/test_agents_list.py` and `test_battery.py`, none skipped (the first failed for `quick:` and `cut:` until its list had an example of each).
- **Not run yet, after the merge with main (10:45 UTC):** the merged code builds, all 246 Rust test programs of it. Three of them had passed, none had failed, when the machine was called to the thinker's exam; the rest and all Python tests are still to be run.
- **One `cut:` since the merge, main's (`lbr6::cut`).** The rows here were played with this branch's own, which differed in one thing: a move of just the share always stays. Checked after the merge (13:31 UTC): `big-tree` with 20% and with 5% dropped, 10,000 deals each against `fcpa6`, 400 with 20% dropped against `wide-t`, and the sealed bot's first 1,000 against `fcpa6` came out the same to the last digit.

## The plan

### 1. Can a smart attacker take it apart?

LBR6 alone against five of the bot; he knows its chances for every hand. The same deals against every bot. Sizes as in every exam: `fcpa6` 100,000 deals, `wide-t` 22,000 (each played from all six seats).

- `fcpa6` needs somebody's play before the flop. **Two readings:** with the play of the bot he attacks (`own`), and with `big-tree`'s against both (`same`). `same` is the one that counts for the comparison; `own` comes first because it needs no file.
- **Yes, "no more than ours"**: what he wins more from it than from `big-tree`, plus 2.5 errors, is at most 10 (`fcpa6`, `same`) and 20 (`wide-t`): the exam's limits. **"Far more"**: the difference minus 2.5 errors is over the limit. Between them: not settled.
- Then, on the first 50,000 and 11,000 of the same deals, the bot with rare moves dropped under 10%, and with none dropped: what rule 4 costs against him.
- And `big-tree` with rule 4 (`big-tree-cut`), and with two mild forms of it, moves under 5% and under 3% dropped (`big-tree-cut5`, `big-tree-cut3`), the same 50,000 and 11,000 each: what rule 4 would cost **ours**. (Added 26 December, 03:24 and 03:50 UTC, before a hand of them or of `big-tree` was played.)
- **LBR6 sees only a small part of what dropping moves costs.** When Mark 3 always played its likeliest move, a trained attacker (BR6) won 254.04 ± 1.23 more from it, and LBR6 `fcpa6` only about 30 more (`../s1b/br6_mark3/results/README.md`). So a small loss to LBR6 here never proves that rule 4 is safe.

**A trained attacker beside the simple ones** (added 26 December, 04:06 UTC, before any attacker row was opened; the manager asked for it). LBR6 looks one move ahead. ABR6 (`../s0/abr6/`, its registered learner T3) learns over 33.5 million decisions how to beat one frozen bot, and may use any bet size.

- Against `big-tree`, and against it with moves under 20%, 5% and 3% dropped (`learned-big`); against `again` as it is and with no move dropped (`learned-again`), both with their own learned rivers: the live river solver is far too slow to train against (two days), so for the quick bot the solver's part is not tested.
- Two trainings each (seeds 1,319,567 and 1,319,568), then 100,000 fresh deals from all six seats (1,319,569). The error counts the deals and the distance between the two trainings. With two trainings it is rough: only big differences can be seen.
- **What counts:** dropping moves is **unsafe** if the trained attacker wins clearly more (2.5 errors) than from the same bot without it. If not, the page says how much could still be hidden. BR6's limit for our files, 5 more, is the yardstick. What he wins is a floor: a better attacker could win more.

### 2. Why does it win more at weak tables?

The same seat, cards and people for all, at `formula`, `amateur`, `learned` (the exam's tuning people, 1,316,671) and the folk's open people (1,317,849). Sessions of 300 hands, 5,000 a table, 1.5 million hands a bot and table. The unit is the session.

| Bot in the seat | |
|---|---|
| `sealed` | as it is |
| `clean-10`, `clean-0` | rare moves dropped under 10%, and none dropped |
| `big-tree`, `big-tree-cut` | our file alone, and with the same rule at 20% |
| `big-tree-cut5`, `big-tree-cut3` | our file, moves under 5% and under 3% dropped: the first 3,000 sessions of each table (added 03:50 UTC, before a hand of them was played) |

"Without the river solver" can't be asked of the sealed file: its maker left the learned rivers of two out. It is asked of the bot trained again (question 3), where they are kept.

**What counts:** the difference of two bots over all four tables, each table a quarter. Clear is 2.5 errors. A single table is reported and called clear only at 3.

### 3. Which part of the training does it?

Trained again with the sealed bot's recipe and rounds (795.7 million, about 90 minutes), one thing changed at a time:

| Name | Training | Seed |
|---|---|---|
| `again` | nothing changed: the yardstick, and a check that the recipe repeats | 1,319,561 |
| `no-loose` | no loose seats | 1,319,562 |
| `no-stretch` | the menu's sizes only | 1,319,563 |
| `again-2` | nothing changed, another seed: how much is luck of one training | 1,319,564 |

Each: the four weak tables, 3,000 sessions each (the first of question 2's), `fcpa6` with `own` play 50,000 deals and `wide-t` 11,000 (the first of question 1's), and alone among five of the sealed bot, 3,000 sessions. `again` also without the river solver at the weak tables, and, for the rule in question 4, its state after a third of the rounds and its end under attack with no move dropped (50,000 and 11,000 deals each).

**Which rows the file keeps.** The sealed bot's maker left rarely seen situations out, and didn't write down below how many visits. A practice training of 40 million rounds (seed 1,319,613), scaled up, keeps the sealed file's 76,643 rows at about 2,400 visits, and 79,900 at 2,000.
A small training spreads its visits a little wider, so the round 2,000 is taken for every bot trained here (`programs/cut.txt`, written before any of them had finished). A group seen fewer than 30 times borrows from its neighbours: that 30 is assumed, the sealed file doesn't show it.

**What counts:** against the mean of the two `again`. A part of the recipe matters if the difference is over 2.5 errors, the distance between the two `again` counted as an error too.

### 4. Does it grow?

`long`: the same recipe, six times the rounds (4,774 million, about 9 hours). `long-400`: the same with 400 card groups in place of 200. Tested as in question 3, and among five of `big-tree`, 5,000 sessions beside the sealed bot and `big-tree` on the same cards. The state after a third (twice the sealed bot's rounds) is kept and tested too.

**"It grows"**: `long` wins more than the sealed bot among five of `big-tree` and at the weak tables by 2.5 errors in at least one and loses clearly in neither, and the attackers don't win clearly more from it. Matches among relatives (five of the sealed bot) are reported and never called strength.

**When the two long trainings start** (written 26 December, 03:51 UTC, before any attacker row was opened; I had seen only practice runs of 512, 64 and 48 deals). They cost two machines for 12 hours, so they have to earn them. `long` starts only if **both** hold:

1. **It can be made safe.** Either (a) from `clean-0`, the bot with no move dropped, the attackers don't win far more than from `big-tree` on the same deals: the difference minus 2.5 errors is at most 10 (`fcpa6`, each file with its own play before the flop) and at most 20 (`wide-t`).
   Or (b) growing closes the gap: `again` is attacked twice with no move dropped, as it stood after a third of its rounds (`again-third-0`) and at its end (`again-0`). Say the attackers' win falls by d from the first to the second. Six times the rounds is 1.63 such steps. (b) holds if at each setting the gap of `clean-0` minus 1.63 d is within the limit, and d is over 2.5 errors at every setting where (a) failed.
2. **There is something to grow.** At the four weak tables together `clean-0` is not clearly behind `big-tree`. If it is, what wins there is rule 4, not the training, and our own file can have rule 4 without any training.

`long-400` starts only after `long` has been read and only if it "grows" by the rule above. If `long` doesn't start, its machines go to what our own file can take over.

### 5. How does it stand among real strangers?

Alone among five of the outside bot's file, beside `big-tree` in the same seat on the same cards: 12,000 sessions, 3.6 million hands each.

**What counts** (written 27 December, 12:51 UTC, while the first rows were playing and none was open): the sealed bot minus our file alone, on the same sessions; clear is 2.5 errors. Read once, when all 12,000 sessions of both are there. It is our file without the council, the thinking and the two mends of 26 December, so it says nothing about our best bot.
Whatever comes out, nothing of the recipe goes into our file: that was decided by the attackers. A clear win would only say that a file made in two hours can be good among strangers too, and that this is worth a look when the next tree is chosen.

### Who plays what

One free machine a part (`PART=... bash docs/research/runs/quick_bot/programs/helper.sh`). All parts were tried on practice hands first (seeds 1,319,613 to 1,319,619), except the outside bot's download.

| Part | Question | Needs `big-tree`'s file | About |
|---|---|---|---|
| `attack` | 1, on this session's own machine | | 3 hours |
| `attack-big`, `attack-big-cut` | 1, both on this session's own machine (attacking our file goes 15 times faster than attacking the quick bot) | yes | 1.5 hours, 1 hour |
| `learned-big`, `learned-again` | 1, the trained attacker | `learned-big` only | 3.5 hours; 2 hours, on the machine of `again`, after it |
| `weak-formula`, `weak-amateur`, `weak-learned`, `weak-folk` | 2 | | 70 minutes each |
| `weak-big` | 2, played on this session's own machine | yes | 10 minutes |
| `again` | 3, and the rule for `long` | | 5.5 hours |
| `again-2`, `no-loose`, `no-stretch` | 3 | | 3.7 hours each |
| `long`, `long-400` | 4, only by the rule there | only for its last table | 12 hours each |
| `strangers` | 5 | yes | 3 hours |

### Seeds, block `quick-bot`

| | |
|---|---|
| `fcpa6` / `wide-t` | 1,319,551 / 1,319,552 |
| formula, amateur, learned, folk | 1,319,553 to 1,319,556 |
| among five of the sealed bot / of `big-tree` / of the outside bot | 1,319,557 / 1,319,558 / 1,319,559 |
| trainings | `again` 1,319,561, `no-loose` 1,319,562, `no-stretch` 1,319,563, `again-2` 1,319,564, `long` 1,319,565, `long-400` 1,319,566 |
| trained attacker: trainings / scoring | 1,319,567 and 1,319,568 / 1,319,569 |
| a side look at our own file at `amateur`, by first different move | 1,319,570 |
| practice and speed, never counted | 1,319,611 to 1,319,620 |

**My guess, written down before the first counted hand:** the attackers win clearly more from it than from ours, mostly because of rule 4; at weak tables the loose seats and rule 4 are what helps; it grows with more rounds. A practice run of 512 deals, not counted, has already hinted at the first (`fcpa6` 108 ± 19).
