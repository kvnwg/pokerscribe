# Three in: is it worth thinking on the flop and the turn when three or more players are still in?

**The whole bot with it (31 December 2026, 10:34 UTC): neither yes nor no.** +0.30 ± 0.22 bb/100 at strong tables, -0.14 ± 0.22 at weak ones, 315,000 hands. It stays off: `INSIDE.md`, section 4.

**The answer (30 December 2026, 19:33 UTC): yes, on our real file too, but it is small.** With the brake (never a move that the file makes less than 1 time in 100 with that hand), thinking on the flop and the turn with three or more in wins **+0.31 ± 0.04 bb/100** for `five` among two real strangers (8.8 errors, 90,400 hands), and +0.36 ± 0.09 among copies of itself. By the rule that was written down before, it is worth building into the bot. **Without the brake it wins nothing among strangers** (+0.04 ± 0.12). That is measured on the file alone, not yet in the whole bot, and nothing is adopted.

**In the lab first:** the same on a coarse lab file won +1.60 ± 0.40 with the brake. There is less to mend in `five`, so the real win is a fifth of that.

**The size (part 1, 30 December 2026, 12:41 UTC): big enough to go on.** Among five strangers our seat has 13.7 such decisions in 100 hands (in 7.5 of 100 hands), in pots of 7.7 big blinds on average. Somebody who knew the strangers' book exactly would win at most +7.0 ± 0.5 bb/100 more there than the lab file does. The end was set at 0.3. **That isn't what thinking would win:** the lab file is coarse and little trained. Against a long solve the lab file gives up about 2% of the pot, roughly 2 bb/100, and 300 rounds a solve, as the yardstick had, are no better than the file. Part 2, the four settings at the forks, comes next.

**The plan, 30 December 2026, 10:16 UTC, written before the first counted hand.** $0, one free machine with 4 cores, lab files only. It measures at forks, puts nothing in a bot, changes no gate, and `tools/multiway_guard.py` stays as it is. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

## Like you're five

Our bot has a big book that says what to do. After the flop it stops and thinks, but only when one other player is left. With two or more others it just looks in the book. The famous bot Pluribus thinks there too. Should ours?

First we count how much there is to win at all. If it is nearly nothing, we stop. If not, we let a thinker try, in four ways.

## What is known

| | |
| --- | --- |
| Thinking on the river with three and more | +0.13 ± 0.05 among strangers, nothing at weak tables (`../big_pots/README.md`) |
| The yardstick's thinking in all pots of three and more | -1.20 ± 0.30 (`../pluribus_yardstick/README.md`), with no doubt about the others' cards, no brake, and 300 rounds a solve |
| In pots of two | The brake turned a leak of 0.67 around, and brought +0.88 ± 0.10 (`../anchored/README.md`) |
| In rivers of three | Thinking 16 times longer turned "worse than the book" into "better" (`../big_pots/README.md`, point 2). So the number of rounds is chosen here before anything is counted |

"Three or more in" means: when the round began, three or more had not folded. That is how our bot decides whether to think.

## Who plays

| | |
| --- | --- |
| **The file** | A lab file: today's tree (`six-mwi`), 60 card groups, 40 minutes of training on 4 cores. Far coarser than `five` |
| **The strangers** | The same, but its 60 groups sort the cards differently, and it was trained on other cards |
| **The thinker** | The yardstick's solver for three and more, on the flop and the turn alone: `yardstick:two=off&before=0&many=N/N/0`. The file plays everything else |
| **The doubt** | `blind=0.2`: a fifth of the others' hands may be any hand |
| **The brake** | `known=0.01`: never a move that the file makes less than 1 time in 100 with that hand |

A coarse file leaves more lying than `five` does, so the lab's figures are more likely too high than too low for our real bot.

## Part 1: how much is there? (`engine/crates/exam/examples/three_in.rs`)

One seat of the file among five strangers, 100 big blinds each. At each of its decisions on the flop and the turn with three or more in:

1. **How often, and how big is the pot.**
2. **How much could somebody win more who knew the strangers exactly?** The strangers' hands are drawn as they really can be, every move of the file's menu is played out on the same draws with the file playing on. The best move of one half of the draws is paid by the other half (a little too small), and by its own half (a little too large). Added up, this is the most that any thinking there could bring, apart from bets that the file's menu doesn't have.
3. **What does the file give up against a very long solve?** In % of the pot, on a part of these decisions, with everybody's hands as the file believes them.

| Row | Seed | Size |
| --- | --- | --- |
| Among strangers, 1 and 2 | 1,321,145 | 40,000 hands, 8,000 draws a move |
| Among copies of the file, 1 and 2 | 1,321,146 | 20,000 hands, the same |
| The long solve | 1,321,147 | about 150 decisions among strangers |

**The end here:** if the larger figure of point 2, two errors added, is under 0.3 bb/100 among strangers, the answer is "too small", and part 2 isn't played.

## What came out of part 1

Among strangers (`results/size-strangers.txt`) and among copies (`results/size-copies.txt`), each read once.

| | Decisions in 100 hands | Mean pot, bb | At most to win, bb/100 | In % of the pot |
| --- | --- | --- | --- | --- |
| **Strangers, all** (40,000 hands) | 13.74 | 7.7 | **+7.03 ± 0.45** to +7.36 ± 0.45 | 6.6 |
| Flop | 10.29 | 7.1 | +4.03 ± 0.28 to +4.30 ± 0.28 | 5.5 |
| Turn | 3.44 | 9.4 | +3.00 ± 0.35 to +3.06 ± 0.35 | 9.2 |
| Three in | 11.88 | 7.9 | +5.93 ± 0.40 to +6.21 ± 0.40 | 6.3 |
| Four or more | 1.86 | 6.5 | +1.10 ± 0.18 to +1.16 ± 0.18 | 9.1 |
| Facing a bet | 5.06 | 11.8 | +4.56 ± 0.39 to +4.66 ± 0.39 | 7.7 |
| No bet yet | 8.68 | 5.4 | +2.47 ± 0.18 to +2.70 ± 0.18 | 5.3 |
| Pots of 40 bb and more | 0.18 | 80.4 | +1.05 ± 0.29 | 7.1 |
| **Copies, all** (20,000 hands) | 12.61 | 8.1 | +6.56 ± 0.64 to +6.87 ± 0.64 | |

It is as much among copies as among strangers. So what lies there is mostly the lab file's own mistakes, not that the strangers are strange.

The long solve, 185 decisions among strangers (`results/long.txt`). How much less than the file each solve gives up:

| Rounds | All, % of the pot | Flop (141) | Turn (44) |
| --- | --- | --- | --- |
| 300, as the yardstick had | -1.23 ± 1.15 | -1.12 ± 1.56 | -1.49 ± 0.75 |
| 1,000 | +1.34 ± 0.79 | +1.66 ± 1.02 | +0.52 ± 0.63 |
| 2,000, the judge's own solve, so a little too good | **+1.91 ± 0.69** | +2.14 ± 0.89 | +1.36 ± 0.68 |

- **Only these differences count.** What each gives up by itself is too large on some turns: in the worst eight of the 44 the judge makes even its own solve give up 30 to 60% of the pot, and everybody else as much. The other players' answers to a bet that is hardly ever made aren't learned there, and the bet looks too good. (My plan's note further down said the mend took this away. On four practice turns it did, here it didn't.) Such a judge can also favour whoever bets more, so these figures choose the rounds and decide nothing else. The forks of part 2 don't use this judge.
- A solve of 2,000 rounds took 48 s on a flop and 12 s on a turn, on one core with all four busy.

## Part 2: the four settings

Counted at the forks (`../exam/thinker/README.md`), all settings on the same hands, among five strangers (seed 1,321,151) and among five copies (seed 1,321,152): as it is, with the doubt, with the brake, with both. Planned beside the four, told apart from them, and dropped before the first counted hand (below): both, and the others' moves are always read by the file (`read=file`), as our own bot does it.

- **The rounds and the size, written 12:49 UTC, before the first counted hand:** 1,000 rounds on the flop and 2,000 on the turn (`many=1000/2000/0`). 2,000 on the flop too would take twice the time for perhaps half a percent of the pot. **Strangers: 8,000 hands** (tables 0 to 399, 20 hands each). **Copies: 4,000 hands** (tables 0 to 199). From 320 practice hands (seed 1,321,175): 1.7 s a hand on 4 cores, so about 6 hours in all, and an error at the strangers of about 0.3 as it is or with the doubt, 0.15 to 0.2 with the brake. Played with `programs/play.sh`, 1,000 pairs a fork.
- **The extra one is dropped** (both, with `read=file`): it needs solves of its own and would cost half as much time again. The four that were asked for stay.
- **Good enough for the real file:** at the strangers the setting is ahead of the file by 0.4 bb/100 with two errors taken off, and among copies it isn't behind by two errors. Then the start line for free machines is written.
- **No:** no setting is.
- Each row is read once, at its full length. `odd` has to be 0, and the plain chips have to lie within 3 errors of the forks.

## What practice changed (11:32 UTC, before the first counted row was opened)

- **The rounds matter most, as on big rivers.** On practice flops the yardstick's 300 rounds a solve gave up more than the plain file does, by 2 to 3% of the pot. 1,000 rounds were about level with the file, 2,000 a little better. So the yardstick may have lost in big pots for no other reason than that. N is chosen from the row "long solve", which now has solves of 300 and 1,000 rounds beside the judge's 2,000.
- **A fault of my judge, found on practice turns and mended:** hands that the long solve never brings to a place played their later moves there at random, and the solve then seemed to give up 14% of the pot on turns. With the mend it is about 1.5%.
- The lab files are undertrained: somebody who knew the strangers would win more than 10 bb/100 in these decisions on 1,000 practice hands. A real file leaves far less. Part 1 will be read with that in mind.

## What came out of part 2

Each row read once, at its full length (`results/strangers.txt`, `results/copies.txt`). Ahead of the file, bb/100, all hands of the file at a fork averaged:

| Setting | Strangers, 8,000 hands | Two errors off | Copies, 4,000 hands | Two errors off / on | |
| --- | --- | --- | --- | --- | --- |
| As it is | +1.32 ± 0.51 | +0.29 | +0.15 ± 0.77 | -1.40 / +1.69 | under the bar of 0.4 |
| With the doubt | +1.04 ± 0.47 | +0.09 | +1.26 ± 0.37 | +0.52 / +1.99 | under the bar |
| **With the brake** | **+1.60 ± 0.40** | **+0.79** | +1.86 ± 0.81 | +0.23 / +3.49 | **passes** |
| With both | +1.49 ± 0.38 | +0.74 | +2.35 ± 1.38 | -0.41 / +5.11 | passes |

- **Which setting is best isn't shown.** On the same cards the brake is +0.28 ± 0.33 better than none, the doubt -0.28 ± 0.35. Where the brake shows most, on the flop: +0.66 ± 0.13 with it, +0.06 ± 0.13 without. The brake is taken on because it passes and needs no solve of its own.
- **Flop and turn** (strangers, with the brake): +0.66 ± 0.13 and +0.93 ± 0.31.
- **Of what lay there** (at most +7.0 in part 1), thinking takes about a quarter.
- **Why the yardstick lost with this:** it had 300 rounds a solve and no brake. Here a solve has 1,000 on the flop and 2,000 on the turn, and even without the brake it isn't behind. The two weren't taken apart here, and that was another file at another table.
- **Checks:** `odd` is 0. The plain chips lie within 1 error of the forks in every row. The halves of the strangers' row say +1.18 and +2.01 for the brake.
- **Speed, for the report:** about 2.1 s of thinking a hand on one core with all four busy, for 13.7 decisions in 100 hands, so about 15 s a decision. The brake costs nothing more, the doubt has solves of its own (3.5 s a hand).

## Part 3: the real file, on free machines (written 16:54 UTC, with the strangers row of part 2 read and the copies row still closed)

It is played only if the brake passes part 2 at both rows, and only when the manager gives the word. $0. `programs/real.sh` holds the start line, one a machine.

| Row | Table | Seed | Hands |
| --- | --- | --- | --- |
| How much there is | Our best bot's file `five` among five of `second` | 1,321,148 | 40,000 |
| Forks | Among five of `second` | 1,321,153 | 60,000 |
| Forks | Among five of `small` | 1,321,154 | 30,400 |
| Forks | Among five copies | 1,321,155 | 30,400 |

- **Two settings, one solve:** the brake, and as it is beside it for nothing. The doubt costs a solve of its own and won nothing in the lab.
- **The brake is worth building into the bot** if both strangers together (each weighed by its hands) are ahead of the file by 2.5 errors, and copies aren't behind by two errors. That is a word for the next step, a brake inside the whole bot and its exam. It adopts nothing.
- **It is not**, if the strangers together, two errors added, are under 0.2 bb/100: then there is too little in it, whatever the sign.
- **Anything between** is told as it is, with what more hands would cost.
- Each row is read once, when all machines are done. `odd` has to be 0, and the plain chips within 3 errors of the forks.
- **How long:** at the lab file's speed about 19 hours on one machine, so about 2 hours on ten, building not counted. The real file may be slower.
- **Tried:** on lab files into a local copy of the repository: a whole run, a start after a lost container, a branch with older work. Not tried: the real files, which aren't on this machine.
- **Not in it:** the council and the thinking in pots of two. They play other hands or other streets, so what is won here should add to theirs, but nobody measured that.

### What came out of part 3

Ten free machines, 18:40 to 19:30 UTC, engine and programs of commit 3c87fc5e4, all 152 pieces there, each row read once (`results/real-*.txt`, rows in `real/`). Ahead of `five` by itself, bb/100:

| Table | Hands | **With the brake** | Flop / turn | As it is | Decisions that were priced, in 100 hands |
| --- | --- | --- | --- | --- | --- |
| Five of `second` | 60,000 | **+0.29 ± 0.04** | +0.20 ± 0.02 / +0.09 ± 0.04 | +0.06 ± 0.10 | 4.5 |
| Five of `small` | 30,400 | **+0.36 ± 0.06** | +0.24 ± 0.04 / +0.11 ± 0.05 | +0.00 ± 0.30 | 4.3 |
| **Both strangers together** | 90,400 | **+0.31 ± 0.04**, 8.8 errors | | +0.04 ± 0.12 | |
| Five copies | 30,400 | +0.36 ± 0.09 | +0.26 ± 0.03 / +0.10 ± 0.08 | +0.36 ± 0.10 | 7.7 |

- **The rule:** both strangers together 2.5 errors ahead: yes, 8.8. Copies not behind by two errors: yes, they are ahead. So: worth building into the bot.
- **Two thirds of it is the flop.** The halves agree at every table (+0.31 and +0.28, +0.31 and +0.40, +0.37 and +0.34).
- **The brake makes the difference among strangers** (+0.23 ± 0.09 at `second`), and none among copies (0.00 ± 0.08). That is how it was in pots of two as well: thinking believes that the others play like our file, and strangers don't.
- **I had written that `five` leaves far less lying than the lab file. That was wrong.** Somebody who knew the stranger's book exactly would win at most +6.8 ± 0.5 bb/100 more in these decisions, as much as in the lab (+7.0), though there are only a third as many (4.5 in 100 hands, in pots of 14.2 bb). Thinking takes about a twentieth of it. What is left is probably mostly about how the stranger plays, which our bot doesn't know.
- **Checks:** `odd` is 0. The plain chips lie 1.6, 0.1 and 2.1 errors from the forks (3 allowed).
- **Speed:** 0.3 s of thinking a hand among strangers on one core, about 7 s a decision.

## Seeds

Block 1,321,141 to 1,321,180, "three-in", in `../../seeds.json`. 141 and 142: the file's groups and training; 143 and 144: the strangers'; 145 to 147: part 1; 151 and 152: part 2; 148 and 153 to 155: part 3; 171 to 180: practice, never counted; the rest is held.

## What this can't say

- Two lab files with the same tree aren't strangers in their bet sizes.
- Weak tables and the council aren't here.
