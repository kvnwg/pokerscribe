# Why does the gain live among copies, and what would it take to change that?

24 December 2026. On paper only, no code. Two matches are behind it: ours (`RESULTS.md`) and the outside bot's file B (`../../outside_bot/river/RESULTS.md`).

**Step 1 is played and read: `truth/RESULTS.md`.** For weak players it stops there. For strong strangers step 2 may be proposed, but on the outside bot's file there is little to win (1.3 at most). On our lab file there is more.

**Added at 18:23 UTC, before any figure of that test: the reason below is in doubt.** Our lab file's searcher also wins among five of the outside bot, +2.2 ± 0.5 (`AMONG_B.md`), and they play nothing like it. So the table below holds for
the outside bot's file, not for search in general. The simplest reading now: search wins what a file's own river leaves to repair, and pays for its wrong guess. A lab file leaves a lot, B little. `TRUTH.md` measures
both sides, on both files.

## Why

| The five others play | River search wins, bb/100 |
| --- | --- |
| like the searcher's own file (copies of B) | +3.6 ± 0.6 |
| nearly like it (our strangers: same tree and trainer, other card groups) | +1.8 ± 0.3 |
| really differently (B among five of our lab file) | -1.3 ± 0.6 |

On the river everything hangs on what the others hold. Search guesses it by asking what **its own file** would have done to get here, adds 20% blind guess, and then trusts that guess fully for this one hand. The plain
file trusts no guess about this hand: its play was trained against everything that comes up. So the closer the others are to the file, the more search wins. This is the likely reason, not a proven
one. Bets of sizes the file doesn't know are the other suspect.

## What the council's weights would do

The council already has what is needed. For every player it keeps a weight for each of its models of weak players and for our own file, and `council::models::range` gives the hands
each model would hold after these moves. The guess would be the mix of all those, by weight, with a small rest of blind guess.

- **It fits only the bot with both**, because the council has the notes.
- **A solve then belongs to one player, not to a spot.** The work stays about the same. Attackers can read it only with frozen notes, as they do the council.
- **It can only mend half of the trouble.** All those models are weak players. A strong player who plays differently looks to the notes like our own file, or like nothing they know. At the
  table where B lost 1.3, nothing would change.

**For the other half there is a known safeguard** (safe re-solving). In the solve, the other side may choose for each hand: play on, or take what our file's play would give it here. Then a wrong guess
can't make us easier to beat than the file is. It costs a part of the gain among copies. One building block is there (`engine/crates/subgame/src/exploit.rs`), the rest isn't.

## The smallest free test that can fail

No match. Rivers of two from real tables: `learned`, `formula`, `amateur`, five of B, five copies. On each the hand is played on from the same spot in several ways, and scored against **what the other
player really holds and really does**, over all its hands. That takes the luck of the cards out. What a weak player really holds can be found by asking it: the same moves, every hand, many times.

1. **First, only today's guess against the truth.** If knowing the truth isn't worth at least 1 bb/100 more than today's guess at `learned` and among B, by 2 errors, then the guess isn't
   the trouble. **Then it stops here**, and nothing is built.
2. **Then the two remedies.** The council's weights must get back half of that at the three weak kinds. The safeguard must lose nothing against the plain file among B, and keep half of the gain among
   copies. What fails is dropped.

Size: 400 rivers a table gave an error of 0.4 to 0.5 bb/100 on paper (`../streets/PAPER.md`), at 0.1 to 0.2 seconds a solve. So it is about an hour on one free machine, with step 1 the smaller part (estimated).
Bars and seeds would be written first.
