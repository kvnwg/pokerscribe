# Which finer cards should `five` get at full size?

**ANSWER (26 December 2026, 16:49 UTC): the simple version. `five` gets 200 / 200 / 200 card groups.** The finer cards pay only with a lot of practice, and in rare spots `five` won't have it. All figures of the last reading: [`results/finer_light.txt`](results/finer_light.txt)

**In plain words:** more drawers help the small bot when it has practised a lot. With a third of the practice the help among strong players is gone, and against ordinary people it loses twice as much. The big bot has far more spots to learn, so in many of them it's the one with little practice. So we keep the 200 drawers. They are also cheaper, and they are the version already checked on the Mac.

| `flopturn` (1,000 / 550 / 200) less `k200` (200 / 200 / 200), bb/100, six sets | After 20 million rounds | After 7 million | 7 less 20 million |
| --- | --- | --- | --- |
| **Among strangers** | **+0.45 ± 0.10** | **+0.06 ± 0.11** | -0.39 ± 0.12 |
| **Weak tables, mean** | **-0.17 ± 0.12** | **-0.66 ± 0.13** | -0.49 ± 0.16 |
| Folk | -1.02 ± 0.23 | -1.93 ± 0.25 | -0.91 ± 0.33 |
| Formula | +0.27 ± 0.15 | +0.18 ± 0.16 | -0.09 ± 0.23 |
| Amateur | -0.20 ± 0.19 | -1.07 ± 0.24 | -0.87 ± 0.27 |
| Learned | +0.26 ± 0.19 | +0.18 ± 0.27 | -0.08 ± 0.26 |

- **M, the plain mean of the four figures in bold, is -0.08 ± 0.08. Above zero was asked** (the manager's rule, written before this reading, section "The files after 7 million rounds").
- **It's a close answer, one error from zero.** It doesn't show that finer cards are worse. It shows no gain that would be worth the extra $3.50 and the larger machine.
- **My suspicion about the folk holds.** I had written before: if the loss there comes from too little practice, it is larger after 7 million rounds than after 20. It is, by 0.91 ± 0.33. The amateurs show the same. The formula players, who take the usual lines, don't.
- **What this means for later:** the finer cards were still gaining. If `five` is ever trained several times longer, this question is open again.
- **Not read:** `turn` (200 / 550 / 200) after 7 million rounds. A few sets lie there because the machines had already begun. Nobody needs them for the launch.

## Look 1, after 20 million rounds: `flopturn` was ahead

**The answer of that look (read once with five sets and two known steps, 15:47 UTC): `flopturn`, 1,000 / 550 / 200.** It holds for files with that much practice. The reading above has replaced it for `five`. All figures: [`results/finer_look1.txt`](results/finer_look1.txt) **The second question, only the finer turn (16:38 UTC, section "Turn alone"), changed nothing.**

| bb/100, minus 200 / 200 / 200 | `flop` 1,000 / 200 / 200 | **`flopturn` 1,000 / 550 / 200** | `flopriver` 1,000 / 200 / 300 |
| --- | --- | --- | --- |
| **Among strangers** | +0.13 ± 0.10 | **+0.46 ± 0.11** | +0.24 ± 0.11 |
| In errors (3.28 asked) | 1.3: no | **4.4: yes** | 2.2: no |
| Set by set | +0.23, +0.11, +0.06, +0.17, +0.09 | +0.44, +0.40, +0.54, +0.46, +0.48 | +0.37, +0.24, +0.12, +0.26, +0.19 |
| By stranger: b, third, lean | +0.14, +0.13, +0.13 | +0.54, +0.48, +0.37 (± 0.12) | +0.15, +0.38, +0.18 |
| **Weak tables, mean** (not behind by 2 errors) | -0.38 ± 0.13: no | **-0.15 ± 0.13: yes** | -0.30 ± 0.13: no |
| **Folk** | -1.57 ± 0.27 | **-1.01 ± 0.26** | -1.36 ± 0.32 |
| Formula, amateur, learned | +0.30, -0.25, -0.01 | +0.34, -0.26, +0.34 (± 0.2) | +0.28, -0.18, +0.06 |

- **It pays on the turn.** The finer flop alone brings little. With the finer turn on top it is 0.33 ± 0.10 more.
- **The small tree feels cards:** 60 groups beat 36 by 1.00 ± 0.17, as today's tree did (1.09 ± 0.10).
- **What isn't good: the folk, players made of real people, win about 1.0 ± 0.3 back.** All three rows with a finer flop are clearly behind there. My rule asked only for the mean of the four weak kinds, so it lets this through. In the long test `five` was +0.24 ± 0.47 against today's tree at the folk. If the loss carries over in full, it would be about -0.8 there.
- **After a third of the training** (7 million rounds, one set, no rule): +0.20 ± 0.27. That is the fairer look at rare spots, and one set can't say yet whether the lead holds there. **More sets play these files behind the next test,** at the weak tables too.
- **The figure can't be carried over to `five`,** as written below. It says which street pays, not how much.
- **What the manager asked besides: what would a doubling of all groups bring?** By the curve through 36, 60 and 200 groups +0.07 (0.03 to 0.14), and four times the memory +0.10 (0.04 to 0.23). **I wouldn't trust that curve:** `flopturn` alone brought 0.46, much more than the curve gives to any number of groups. So the gain doesn't die down as fast as it says, or it hangs on the street more than on the number.
- **What it costs:** 7,978,545,695 places instead of 5,496,955,745, about 116 GB instead of 80, on the same machine. The training's cap stays at $6.50. The check for holes afterwards needs a larger machine, cap $10.50 instead of $5.00 (the kit's page).

**Why do all three rows lose at the folk?** (Asked by the manager; read from the rows of look 1 at 15:51 UTC, no new hands.) **The loss comes with the 1,000 groups on the flop. Why, the rows don't show.**

- **It isn't finer cards as such.** From 60 to 200 groups on every street the small tree gained at the folk, +0.92 ± 0.52 and +0.72 ± 0.53. From 36 to 60 nothing changed (-0.16 and -0.23). Only the three rows with 1,000 on the flop lose, and the finer turn gives a part back (`flopturn` minus `flop` +0.55 ± 0.26).
- **It isn't a few big pots or a few people.** Without the largest 1% of the tables each way, or even 25%, `flopturn`'s loss is the same (-0.97, -0.96). The same people sit at the same table number in all five sets, and no table loses more than luck explains. So it is a small, even loss everywhere: 50.9% of the tables are behind instead of half.
- **What I suspect (and the files after 7 million rounds bear it out, see the top):** too little practice. With 1,000 groups each flop group gets a fifth of the rounds, and real people often take lines that the file rarely met in training. The formula players take the usual ones. **Written before the early files are read: if that is it, the loss at the folk is larger after 7 million rounds than after 20.** If it's the same or smaller, my suspicion is wrong.
- **If it is practice, `five` at full size stands nearer to the files after 7 million rounds in rare spots.** So the folk's line there is the one to look at.

## Turn alone: would 200 / 550 / 200 be better still? (rule written at 16:01 UTC, before a row or a counted training of it)

**ANSWER (read once with five sets, 16:38 UTC): no, `turn` isn't better than `flopturn`.** (`five` got neither in the end, see the top.) All figures: [`results/finer_turn.txt`](results/finer_turn.txt)

| bb/100 | `turn` minus `flopturn` | `turn` minus `k200` | `flopturn` minus `k200`, same five sets |
| --- | --- | --- | --- |
| **Among strangers** | **-0.17 ± 0.10** | +0.26 ± 0.10 | +0.43 ± 0.11 |
| **Weak tables, mean** | **+0.07 ± 0.13** | -0.10 ± 0.13 | -0.17 ± 0.13 |
| Mean of the two leads (above zero by one error asked) | **-0.05 ± 0.10: no** | | |
| Folk | +0.69 ± 0.25 | -0.33 ± 0.24 | -1.02 ± 0.26 |
| Formula, amateur, learned | -0.50, +0.32, -0.23 (± 0.2) | -0.21, +0.06, +0.06 | +0.30, -0.26, +0.29 |

- **Points 1 and 3 hold, point 2 doesn't.** `turn` beats `k200` among strangers by 2.5 errors, but it isn't better than `flopturn`: behind among strangers in all five sets, level at the weak tables.
- **What `turn` does better is the folk:** two thirds of `flopturn`'s loss there are gone. It pays for that at the formula players and among strangers. So it is close to a draw, and the rule gives a draw to `flopturn`.
- **The finer flop does bring something once the turn is finer too:** 0.17 ± 0.10 among strangers. Alone it brought 0.13 ± 0.10.
- **If somebody ever wants the smaller file:** `turn` needs 108 GB instead of 116, so nothing is saved on the machine.

**The question and the rule, as written before:**

**Like you're five.** We gave the bot more drawers for three cards and for four cards, and it got better. But the drawers for three cards alone brought little and cost something against ordinary people. So maybe only the drawers for four cards are good. That was never tried. Now it is.

**Why:** 1,000 groups on the flop bring +0.13 ± 0.10 among strangers and cost 1.57 ± 0.27 at the folk. The 550 on the turn, on top of them, bring +0.33 ± 0.10 and +0.23 ± 0.16 at the weak tables. (Asked by the manager, 16:00.)

- **`turn` is `k200`'s flop and river with `flopturn`'s turn.** Nothing is built, only copied. The program takes them (tried with 100,000 rounds, seed 1,319,840, not counted). sha256: `river.abs` and `flop.abs` as `k200`, `turn.abs` as `flopturn` (table below).
- **The same sets, training seeds, 20 million rounds, games and cards as look 1.** Only the new file is trained and played, the others' rows stand.
- **Size:** 7,456,827,295 places in `five` (added up from the other rows), about 108 GB (estimated).

**One look, when 5 sets are in, or at 17:00 UTC with at least 4. `turn` is taken instead of `flopturn` if all three hold:**

1. It is ahead of `k200` among strangers by 2.5 errors, and not behind at the weak tables by 2 errors.
2. The plain mean of its two leads over `flopturn` (among strangers, weak tables) is above zero by one error.
3. Among strangers it isn't more than 0.25 behind `flopturn` (the figure itself, not less errors).

**Otherwise `flopturn` stays.** The errors are look 1's. For point 2 the mean is taken set by set.

- **I find no fault in the rule. What to know about it:** `k200`'s and `flopturn`'s rows were seen before. `flopturn`'s luck speaks against `turn` (it won on these rows), `k200`'s luck speaks for both. Point 2 asks for one error only, so between two rows that are truly alike `turn` is taken about one time in six. That costs nothing, it is the smaller one.
- **`flopturn`'s flop was sorted by its finer turn, and `turn`'s flop wasn't.** So a part of what the finer turn seemed to bring may hang on that flop. That is one reason why `turn` may be weaker than the sum says.

| Machine | The command, after `git pull origin claude/shared-tree-1`. It goes before everything else |
| --- | --- |
| 2 | `M=2 SETS=1 TURN=1 bash docs/research/runs/shared_tree/finer_five.sh` |
| 3 | `M=3 SETS=1 TURN=1 bash docs/research/runs/shared_tree/finer_five.sh` |
| 4 | Stop set 2. Then `M=4 SETS=1 TURN=1 bash docs/research/runs/shared_tree/finer_five.sh` |
| The fifth | In its folders and with its words as before, and `TURN=1`: first 1,319,824 (`M=2 SETS=2`), then 1,319,826 (`M=3 SETS=2`) |
| The writer's | Set 1 |

It trains one file (13 to 18 minutes), plays it (about 7), pushes ("turn alone, set 1 played, unread"), and then goes on by itself with the files after 7 million rounds of `k200`, `flopturn` and `turn`, at the weak tables too. **No rule reads those.** They are a warning light: if the winner were clearly behind `k200` there, the manager stops and asks the owner. No other early files are played, and no more second sets.

**Still open: the attacker** (the manager holds the launch if his figure speaks against the row). **The kit's author, 16:29 UTC: no objection to `flopturn`, fcpa6 wins 2.1 ± 0.9 less from it than from `k200`** (from `flop` 1.1 ± 0.9 less; one training each, 200,000 deals, `../next_tree/finer_attack/` on `claude/next-tree-1`). **Since 15:50 UTC my machine plays a second pair of trainings** (`finer_fcpa6.sh`: set 2's `k200` and `flopturn`, 100,000 deals of seed 1,319,839, first after 20 million rounds, then after 7 million), first figure at about 16:25 (estimated). Written before a hand of it: it is read as on that page. 5 or more by 2 errors speaks against the row, under 5 there is no objection. My own second set isn't needed any more, so it was stopped for this. **Since 16:01 UTC my set of `turn` goes first,** so this figure comes at about 17:00, behind the author's own. **The attacker also plays against `turn`** (its file of set 1), which nobody else has: 100,000 deals each. **16:35 UTC: no objection to `turn` either. fcpa6 wins 0.5 ± 1.2 less from it than from `k200`** (91.0 and 91.6 outright, one training each, so the trainings' luck comes on top; `finer_fcpa6.py`). **16:39 UTC: from `flopturn` he wins 3.5 ± 1.2 less than from `k200`,** set 1,319,822's trainings, so a second pair says the same as the author's.

**The rule was written on 26 December 2026 at 11:55 UTC, before anything of this test was trained.** One thing was added at 13:30, before a hand of any set was played: an early look ("Two looks instead of one"). (One trial with 300,000 rounds and 6,000 deals ran at 12:10 to try the programs. It isn't counted.) $0. It changes nothing in `DECIDE.md`, `CHOICE.md` or `LAST_WORD.md`: those say whether a tree is bought and which. This page only says which cards `five` would get. If `five` loses its long test (about 13:20 UTC), nobody needs this answer. (It didn't.)

**Like you're five.** The bot can't remember every hand, so it puts hands that are alike into one drawer. The new tree is smaller than the machine has room for, so it could have more drawers. More drawers tell hands apart better, but each drawer gets less practice. Where do more drawers help: after three cards, after four, after five, or nowhere?

## The files after 7 million rounds: the light gets a rule (the manager's, 16:42 UTC by their clock, written here at 16:41 UTC before the reading)

**ANSWER (read once with six complete sets, 16:49 UTC): M = -0.08 ± 0.08, so `five` gets 200 / 200 / 200.** The table is at the top of the page. The error is the cautious one: it takes the luck after 7 and after 20 million rounds as the same luck.

**The rule and the table of sets, as written before:**

**Like you're five.** Will the big bot get much practice or little? In common spots much, in rare ones little. So we look at the small bot after much practice and after little, and take the middle. If more drawers still help there, we buy them. If not, we keep the simple version.

**The rule, as the manager gave it:**

- **M = the plain mean of four figures, `flopturn` less `k200`: strangers and weak tables, after 20 million rounds (all sets that are in) and after 7 million.**
- **M above zero: `five` gets 1,000 / 550 / 200. M at zero or below: `five` gets 200 / 200 / 200,** the version that is checked on the Mac and needs nothing more.
- Read once, when five sets have both rows after 7 million rounds at the six stranger tables and the four weak ones, or at 17:15 UTC with what is there (at least three sets). Errors beside every figure, the folk by itself too.
- **Why:** by my own reckoning (section "The test") the full run stands near 7 million rounds in rare spots and far beyond 20 million in common ones, so the truth lies between. Finer cards cost about $3.50 more and a word of the owner's.

**What was seen before the rule:** all sets after 20 million rounds (+0.46 and +0.43 among strangers, -0.15 and -0.17 at the weak tables), and one set after 7 million rounds (+0.20 ± 0.27 among strangers; -0.73 ± 0.31 at the weak tables in the manager's own reader, I haven't opened that one).

**What to know about it:** with those figures M starts out near zero, and its error will be about 0.1. So if the light stays where that one set has it, the answer is close to a toss. That does little harm, because then the two versions are about equally good, and the simple one is cheaper. Look 1's yes was for 20 million rounds only.

| Set (training seed) | After 7 million rounds, `k200` and `flopturn` | When (estimated, UTC) |
| --- | --- | --- |
| 1,319,823 (machine 2) | Complete | In |
| 1,319,825 (machine 3) | Strangers in, weak tables playing | 16:43 |
| 1,319,827 (machine 4) | Playing | 16:44 |
| 1,319,821 (mine) | Playing | 16:44 |
| 1,319,822 (mine) | Its files were kept, it plays next | 16:49 |
| 1,319,826 (the fifth machine) | Playing, if its command went on by itself | 16:44 |
| 1,319,824 (the fifth machine) | Lacks one stranger table (`in-lean`) and the four weak ones. Nobody plays them now | Not needed for the five |

My set 1,319,822 also plays its two files after 20 million rounds afterwards. They count if they are in at the reading. (Neither was in: five sets had come without it, so it was stopped at 16:50.) The reader is `finer_five.py light` (`finer_look.sh light`). It was tried on made-up rows with known gains on both sides of zero and gave the right answer both times. For M it takes only sets that have all ten tables.

## Found on the way: the trainer refuses more than 256 card groups

**The fast trainer, the one the full-size kit uses, takes at most 256 card groups on a street.** With 1,000 on the flop it stops at once and says so. The older pages that offer finer cards (mine too: `README.md`, "What the saved third could buy") only counted the memory. So as things stand every row below but the first can't be bought.

It's easy to mend. With 128 hands a deal the trainer only works on the few groups those hands fall into, so the limit is just a byte in three places. **`many_groups.patch` lifts it to 65,534 groups.** This test applies it in a copy. **Since 12:39 UTC the manager takes the same change into `main`** (commit `ec15d54c0`), so that a yes here costs no time.

| Check of the patch | Result |
| --- | --- |
| 200 groups, one thread, 60,000 rounds: the old trainer and the patched one | The same file to the byte, but for the noted training time and the checksum over it |
| 740 groups of which 720 are empty, against 20 groups (new test `many_buckets_are_the_same_run`) | The same training to the bit |
| The engine's tests of the changed parts (`cfr`, `toygames`, `abstract_game`) | 266 passed, none failed, 4 left out (they are always left out) |
| All tests of `cfr`, `toygames`, `abstract_game` and `blueprint` on a clean copy of `main` (5b18852cc) with the change, 12:43 UTC | 448 passed, none failed. 27 weren't run: 21 need built card tables, the others are slow ones that are always left out |
| The 7 of `blueprint`'s tests that train every hand on real card tables, 200 groups | 7 passed |
| The same with 1,000 groups on the flop, as they are | 6 refused to start, as they should: they train with all the hands of a deal, and there the limit stays 256 |
| The same with 1,000 groups on the flop and 128 hands a deal, as in the kit (a throwaway edit of the tests) | 6 passed. The seventh passed all but its last step, which asks the old trainer to start, and that one doesn't take 128 hands. **A run that is stopped and goes on ends in the same state to the byte as one that wasn't stopped,** and the cloud trainer takes it |
| 1,000 groups on the flop: trains, plays, no illegal move | Yes, in a trial of 300,000 rounds |

**If finer cards win here, the kit has to have run dry with them** before a full-size training may use them. That is part of their price. Without it, up to 256 groups on every street are possible (6.95 billion places), a much smaller step.

## What there is to choose

`five` with 200 card groups on every street needs 5.50 billion places. Today's machine holds `mwi`'s 8.25 billion.

| Name | Groups on the flop / turn / river | Places in `five` | Memory (estimated from the kit's 80 GB) |
| --- | --- | --- | --- |
| `k200` | 200 / 200 / 200 | 5,496,955,745 | 80 GB |
| `flop` | 1,000 / 200 / 200 | 6,018,674,145 | 88 GB |
| `flopturn` | 1,000 / 550 / 200 | 7,978,545,695 | 116 GB |
| `flopriver` | 1,000 / 200 / 300 | 7,994,326,645 | 116 GB |

The flop is cheap: five times the groups cost a tenth more. The last two spend the rest of the room, one on the turn, one on the river, about the same amount.

## The test: a small tree with the real cards

The lab can't hold `five` with 200 groups. With 36 it can, but there a step from 36 to 180 says little about one from 200 to 1,000. So the test does it the other way round: **the real numbers of card groups, on a much smaller tree of bets** (`small` in `finer_five.txt`: 0.40 million decisions against 12.9 million).

- Four trainings a set, one for each row above, with the same seed and the same 20 million rounds. By rounds, not by the clock, because at full size every file would get the same rounds too.
- Then each plays 2 million deals at each of the six seatings among the three strangers, and 10,000 tables of each of the four weak kinds, all four files on the same cards.
- **Two sets on each of four machines** (2, 3, 4 and the writer's own), so 8 sets.
- **Does the small tree feel cards at all?** On the writer's machine it is also trained with 36 and with 60 groups, for both sets. (Since 13:12 UTC the second time is on machine 2, see below.) Today's tree gained 1.09 ± 0.10 from that step in the lab.

**Is 20 million rounds the right amount?** There's no single answer, so here are both.

- By the share of all situations that practice has ever visited, the small tree after 0.2 million rounds stands where `five` stands after 24 million (60 groups, both measured). So 818 million rounds of `five` are about 7 million here, and 20 million are three times that. This speaks for the finer cards.
- A spot that comes up all the time gets less practice here than at full size, roughly ten to twenty times less (reckoned, not measured). That speaks against them.

The truth lies between. The files after 7 million rounds are played as well, on fewer deals, to show whether more practice helps the finer cards. No rule reads them.

## The rule

Every figure is among the strangers, minus `k200`, on the same cards. The error over the sets is the usual one (`PLAN.md`): the larger of how far the sets lie apart, and the cards' luck together with 0.2 for the luck of one pair's trainings. **Read** by `finer_five.py` when all 8 sets are in, or at 17:05 UTC with those that are complete, and since 13:30 UTC once before that (next section). Fewer than 5 sets aren't read.

0. **The small tree must feel the known step:** 60 groups beat 36 by 2 errors, over the sets played. If not, the test says nothing, and `five` stays at 200 / 200 / 200.
1. **A row passes** if it is ahead of `k200` by 2.5 errors (2.52 with the early look), and isn't behind `k200` at the weak tables by 2 errors.
2. **None passes:** `five` stays at 200 / 200 / 200.
3. **Otherwise the row that is furthest ahead is taken.** The one exception: if `flop` passes too, and the furthest is ahead of `flop` by less than one error, `flop` is taken, because it needs 28 GB less.

## Two looks instead of one (added at 13:30 UTC, before a hand of any set was played)

**Why:** the full-size training waits for this answer since 13:25 (the manager, 13:28). The first trainings were running then, nothing had been played. The error of 2.5 is now spent over two looks, so the chance of a wrong yes stays the same (0.62% for each row).

| | Look 1 | Look 2 |
| --- | --- | --- |
| **When** | As soon as 5 sets and at least one known step are in, about 15:35 UTC. Whatever is in at that moment is read | All 8 sets, or 17:05 UTC with those that are complete |
| **A row passes** | Ahead of `k200` by **3.28 errors** (with 6 sets 2.96, with 7 sets 2.71) | Ahead by **2.52 errors** (2.53 or 2.57 if look 1 had 6 or 7 sets) |
| **"None" at once** | If no row is ahead by even one error. `five` then goes with 200 / 200 / 200 | As the rule says |
| **The rest of the rule** | As written: the known step by 2 errors, not behind at the weak tables by 2 errors, which row is taken. If a row passes but the known step isn't felt yet, the test goes on | As written |

- **The bars** are Lan and DeMets' with O'Brien-Fleming spending, from `tools/sequential.py`, rounded up. The manager proposed 3.27 and 2.52. I checked them: 3.2702 and 2.5103.
- **"None" at look 1 can only make a yes rarer,** so it needs no bar of its own.
- **What it costs, for one row** (reckoned, with an error of 0.10 at the end): a true gain of 0.3 passes 68 times in 100 instead of 69. A true gain of 0.3 is given up at look 1 9 times in 100, one of 0.2 28 times.
- **What it brings:** with a row that is worth nothing, look 1 ends it 84 times in 100. A gain of 0.4 is seen there 46 times in 100. Otherwise it goes on, and look 2 is no later than it would have been.
- **If 8 sets are in before look 1 is read,** there is only one look, with 2.5 errors.
- **With 5 sets the error itself is less well known** than the bars pretend. The floor in it (0.2 for each pair's trainings) keeps it from coming out far too small by chance.
- **A known step from one set alone** gets the 0.2 for the luck of the trainings too (the reader first left it out there, mended before any row existed).
- **Nothing has to be left out to be faster:** the early files, which no rule reads, are played after both sets on every machine.

## Who plays which set: a fifth machine helps (13:12 UTC, before any training that counts had begun)

Sets, seeds, sizes, the rule and the one reading stay as they are. Only the places change. The manager lent the machine at 13:10.

| Set (training seed, games' seed) | Played by | Its rows |
| --- | --- | --- |
| 1,319,821 and 822 (831, 832) | the writer's machine | `shared_tree/lines/fine-1`, branch `claude/shared-tree-1` |
| 1,319,823 (833) | machine 2 | `lines/fine-2`, `claude/next-tree-lines-2` |
| **1,319,824 (834)** | **the fifth machine** | **`lines/fine-2-set-2`, `claude/shared-tree-lines-3`** |
| 1,319,825 (835) | machine 3 | `lines/fine-3`, `claude/next-tree-lines-3` |
| **1,319,826 (836)** | **the fifth machine** | **`lines/fine-3-set-2`, `claude/shared-tree-lines-3`** |
| 1,319,827 and 828 (837, 838) | machine 4 | `lines/fine-4`, `claude/next-tree-lines-4` |

- **If machine 2 or 3 has begun its own second set all the same, that copy isn't read,** even if the fifth machine's isn't there in time. The reader leaves it out by the folder's name, and it stops if a set appears twice.
- **On the fifth machine two of the three strangers are others:** `lean` and `third` from the shared tree's lab there, made by the same recipe from other seeds. All four files of a set meet the same strangers, so the differences are as fair as elsewhere (`lines/fine-2-set-2/NOTE.md` on that branch).
- **The known step (36 and 60 groups) is played after two sets, as before, but no longer both on the writer's machine:** after its set 1 (821), and after machine 2's set 1 (823). On the writer's machine the second one would have ended at about 17:15, last of all and past the reading.

## What it can see, and what it can't

- **The error will be about 0.10 (estimated).** A true gain of 0.3 then passes seven times in ten, one of 0.2 three times in ten. From the known step, the finer cards should be worth between 0.03 and 0.4, depending on how fast the gain dies down. **So "none" is a likely answer, and it would mean "probably less than 0.3", not "worth nothing".**
- **Three rows are asked at once.** If finer cards are worth nothing, the chance that one passes by luck is under 2%.
- **From the small tree to `five` is a step of faith.** The cards and the practice are like the real thing, the bets aren't: `five` has more sizes after the flop, so telling hands apart may be worth more there. The size of the gain can't be carried over, only which street pays.
- **No attacker plays.** Whether finer cards give a learner more is left to the exam of the full-size file. (Since 14:40 UTC the kit's author measures it for fcpa6 with the same small tree and cards, `../next_tree/finer_attack/` on `claude/next-tree-1`. Lab files with 60 groups gave him 3 to 4 more than those with 36. It is one more figure beside this answer and doesn't change the rule.)
- **The full-size price and memory** of a row with finer cards have to be tried by the kit's dry run again.

## One more figure, which decides nothing (asked by the manager, 12:29 UTC)

36, 60 and 200 groups on the same small tree are three points of one curve. The reader draws it (the loss falls like a power of the number of groups) and says what more groups on every street would bring beyond 200: one doubling, today's machine filled up (305 groups in `five`), twice the memory (623) and four times (1,257), each with the range that holds two thirds of the chances. It assumes that every group keeps getting enough practice, and it's the small tree's curve, not `five`'s.

## If a row passes: what has to happen before a full-size training with it

None of this is needed for `five` with 200 groups. **About two hours of free work (estimated).**

1. **The engine change into `main`,** with green checks: `ec15d54c0`, the same as `many_groups.patch`. It first stood here that it mustn't go in before this test says yes. The manager changed that at 12:39 UTC: it goes in now, and the last look at both trees runs on it, so the kit with 200 groups can still be launched. The rule and the reading stay as they were.
2. **The kit's last look at `five`** on that commit, as it stands: `elsewhere.sh ~/one-tree-dry five`, 10 to 25 minutes. It shows that nothing else has changed.
3. **The same whole run with more than 256 groups on the flop.** The kit's own tables have 5 groups, which never meet the new code. 300 on the flop over those 5 and 5 are enough (0.62 billion places, and 2 minutes to build): `abstraction-build build --flop 300 --streets flop --over k5 --out k300`. `elsewhere.sh` takes only its own tables so far, so it needs a word for others. What it must show: the count of places, a stop and going on from a saved state on an empty disk (**the change touches the place where a saved state is checked**), the small form with `"different": 0`, the exam's tables and BR6.
4. **The real card tables:** built once on the Mac (`flop` 5 minutes, `flopturn` 20, `flopriver` 15) and sent up beside `k200`. The sums of the files (sha256) are below.
5. **Where the kit says 200 by hand:** `prepare.py`, in `holes` twice (the size, and the cards' name), the count of places it checks, and the cards of the exam's page and of the home bot. Then the speed and the price once more.

Steps 3 and 5 are being prepared by the kit's author (`claude/next-tree-1`) and played dry by `claude/exam-thinker-lines-5`, before the answer is known.

**The real card tables, sha256 of each file** (built with the default seed; `river.abs`, `turn.abs` and `flop.abs` of a row belong together):

| Row | river.abs | turn.abs | flop.abs |
| --- | --- | --- | --- |
| `k200` | `2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325` | `5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e` | `668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc` |
| `flop` | as `k200` | as `k200` | `290d46112ce4e6784971cc85a75c737d1d1e9b7d2a7fa55a594e4b31718aeb57` |
| `flopturn` | as `k200` | `1c093a82c1292434bc9b9d042c8188e2970d9be6166c1a9e551b9eb33130d7e3` | `bdfcbdc2bd837cf3a97747e4e876e8a25e60a00c1527b8a06a92bba2557d1545` |
| `flopriver` | `64d2929fc72d0cfaa7b42e07e8a27ff5bce888712b7a34fe194469ea490249c1` | `1cddce536083144b11d4c29bd8926fe3a0a7dd7e32ae0b6a0b8bf6d75f1c1e9f` | `b1d3a9c288276857050a61a4ada8841ea7b0a7c75b17636cc1aa7a8e04507ec9` |
| `turn` | as `k200` | as `flopturn` | as `k200` |

## How long

| Machine | Free from | Card tables | What it plays | Through |
| --- | --- | --- | --- | --- |
| 4 | 13:05 | 43 minutes with the trainer's build | two sets, 2 hours 30 | about 16:20 |
| the fifth | 13:15 | the same | two sets | about 16:30 |
| 2 | 13:35 | the same | one set, then 36 and 60 groups | about 16:15 |
| 3 | 13:35 | the same | one set | about 15:35 |
| the writer's | 12:52 | 35 minutes | two sets, and 36 and 60 groups after the first | about 16:40 |

A training takes 13 minutes (25,000 rounds a second, measured; 1,000 groups on the flop aren't slower), a set's games about 22 (estimated). Memory: under 5 GB a training. Disk: 7 GB.

## Commands

On machines 2, 3 and 4, as root, any time (it waits for `five`'s games and the habits):

```
git pull origin claude/shared-tree-1
```

```
M=4 setsid nohup bash docs/research/runs/shared_tree/finer_five.sh > ~/finer-five.txt 2>&1 < /dev/null &
```

On machine 3 (since 13:12 UTC; if the older command waits there, stop it first, nothing is lost):

```
M=3 SETS=1 setsid nohup bash docs/research/runs/shared_tree/finer_five.sh > ~/finer-five.txt 2>&1 < /dev/null &
```

On machine 2, with the known step:

```
M=2 SETS=1 KNOWN=1 setsid nohup bash docs/research/runs/shared_tree/finer_five.sh > ~/finer-five.txt 2>&1 < /dev/null &
```

- **If machine 2 already runs without `KNOWN=1`** (it started at 13:10:49, a minute before this line was pushed): let it go on. When its branch says "set 1 of 1 played", stop the program there, pull, and start the line above. It skips what is done and adds the known step.
- **The card tables of `flopturn` and `flopriver`** couldn't be compared on machines 2 and 4, because my sums came later than their build. This says it afterwards, at any time, and must print nothing (pull first):

```
cat ~/next-tree-lab/fine/tables/flop{turn,river}/sums | grep -vxFf docs/research/runs/shared_tree/finer_five.txt
```

On machines 2 and 3 the leftover games of `six`, which no rule reads, are stopped for this and go on at the very end. The rows go unread to `claude/next-tree-lines-$M`, folder `shared_tree/lines/fine-$M`.

Seeds: 1,319,821 to 1,319,840, "five-finer-cards" in `docs/research/seeds.json`. 821 to 828 are the trainings (two a machine), 831 to 838 their games, 840 trials, which are never counted.
