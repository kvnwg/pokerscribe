# Three in: is it worth thinking on the flop and the turn when three or more players are still in?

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

## Part 2: the four settings

Counted at the forks (`../exam/thinker/README.md`), all settings on the same hands, among five strangers (seed 1,321,151) and among five copies (seed 1,321,152): as it is, with the doubt, with the brake, with both. One more beside the four, told apart from them: both, and the others' moves are always read by the file (`read=file`), as our own bot does it.

- **The rounds N and the size** are chosen on practice hands (seeds 1,321,171 to 180) and written here before the first counted hand.
- **Good enough for the real file:** at the strangers the setting is ahead of the file by 0.4 bb/100 with two errors taken off, and among copies it isn't behind by two errors. Then the start line for free machines is written.
- **No:** no setting is.
- Each row is read once, at its full length. `odd` has to be 0, and the plain chips have to lie within 3 errors of the forks.

## What practice changed (11:32 UTC, before the first counted row was opened)

- **The rounds matter most, as on big rivers.** On practice flops the yardstick's 300 rounds a solve gave up more than the plain file does, by 2 to 3% of the pot. 1,000 rounds were about level with the file, 2,000 a little better. So the yardstick may have lost in big pots for no other reason than that. N is chosen from the row "long solve", which now has solves of 300 and 1,000 rounds beside the judge's 2,000.
- **A fault of my judge, found on practice turns and mended:** hands that the long solve never brings to a place played their later moves there at random, and the solve then seemed to give up 14% of the pot on turns. With the mend it is about 1.5%.
- The lab files are undertrained: somebody who knew the strangers would win more than 10 bb/100 in these decisions on 1,000 practice hands. A real file leaves far less. Part 1 will be read with that in mind.

## Seeds

Block 1,321,141 to 1,321,180, "three-in", in `../../seeds.json`. 141 and 142: the file's groups and training; 143 and 144: the strangers'; 145 to 147: part 1; 151 and 152: part 2; 171 to 180: practice, never counted; the rest is held.

## What this can't say

- Two lab files with the same tree aren't strangers in their bet sizes.
- Weak tables and the council aren't here.
