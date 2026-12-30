# Throw everything at it: habits written by machine (from 30 December 2026, $0)

## Like you're five

Somebody can beat a very good player with one silly rule, if the good player has never seen it. People have thought up thirteen such rules, and five of them worked. A machine can write hundreds. So we let it write 180 rules of one sentence each ("on the turn, when nobody has bet and I speak last, I bet the pot with a weak hand"), and each of them plays against our bot and against two strangers. A rule that beats us is a hole that we have to mend. A rule that beats the strangers and not us is a weapon.

**Status (30 December 2026, 12:20 UTC): the plan is written, the 180 rules are drawn, nothing is counted yet.**

## The plan, written at 12:20 UTC on 30 December, before any counted hand

**The question** is the manager's of 11:56 UTC: which one-sentence habits win against (a) `second`, (b) `small`, (c) the best bot's own file with its mends as it sits at the table.

**The habits** (`habits.txt`, 180 of them, `python3 programs/draw.py 1321341 180`). Each says WHEN and WHAT:

| | |
| --- | --- |
| **When** | the street (before the flop, flop, turn, river, any after the flop); nobody has bet, somebody has bet, or it was raised once more; first or last to speak (before the flop early, on or next to the button, or a blind); two left or more; the pot small (under 10 big blinds when the street began), middling or big (25 and more); the hand weak (the lower half of all hands), middling, or good (the best fifth), told by its card group |
| **What** | check, call, fold, or a bet or raise: from a tenth of the pot to two and a half pots, the smallest raise, all in; before the flop to 2 to 8 times the bet or the big blind |

- **He plays as our own file otherwise.** The habit takes the place of whatever the file would do there, always. He bets or raises by habit once a street. Where a move isn't allowed, the file plays.
- **A card group's strength** is its chance to win against any two cards, counted on 400,000 dealt hands a street (`engine/crates/exam/src/habits.rs`). On our 200 groups the weak ones win 25% to 42%, the good ones 64% to 91%.
- **Thrown away before anything was played,** because everybody knows that they lose: folding good hands or everything, calling every bet with anything or after the flop with nothing, and bets of a pot and more with middling hands or whatever one holds. The words and how often each is drawn stand in `programs/draw.py`.
- **Left out on purpose:** "one blind wherever you would check after the flop", which `claude/fresh-eyes-1` has, and the habit next to it (a tenth of the pot whenever nobody has bet, whatever one holds). A tenth of the pot under some condition stays in, so relatives of that weapon will turn up among the strangers.
- **Three known ones play beside them** (`known.txt`: five times before the flop, the smallest raise instead of a fold, a fifth of the pot instead of a check), to show that the instrument sees what it saw before. They take no place among the best.

**The figure:** what the habit wins MORE than our own file would in the same chair, on the same cards, in bb/100 (the forks, `engine/crates/exam/src/forks.rs`). Against our own file that is what he wins from it. Everybody has 100 blinds, six at the table, five of the same around him. `second` and `small` read as they did in our exams. Our file reads and is mended as in our best bot; the council and the thinking aren't there.

**Round 1, the sieve.** Every habit against each of the three, 12,000 hands (24 table numbers of 500), cards 1,321,342 (ours), 343 (`second`), 344 (`small`). In a practice on 1,321,380 (3,000 hands, only errors and times looked at) the errors were 0.4 in the middle and 3.5 at most, so now they are about 0.2 and 1.7. **Kept: the ten best for each of the three, by the figure less one error** (`programs/choose.py`). Round 1 counts nothing else. (Added at 12:22 UTC, while round 1 was running and before any figure was read: if more than five of a ten are bets of a fifth of the pot or less, the best five that aren't come along too, so that relatives of the known weapon don't take all the places.)

**Round 2, the answer.** All that were kept, each against all three (a weapon is only a weapon if it is known what it does to us), on fresh cards 1,321,345 (ours), 346 (`second`), 347 (`small`), 60,000 hands (120 table numbers), more for all if an error is over 1. Beside them, for each of the three, **one player with all ten of its habits together** (`together.txt`, in the order of round 1; the first that has something to say decides), because somebody who finds one finds the next too.

**How it is read,** once, when a round is complete:

1. **A habit holds** if in round 2 its figure is more than 3 of its errors above nothing. Among 30 habits that win nothing, one gets through by luck in about 25 such pages.
2. **A hole:** it holds against our own file and wins more than 5 bb/100. That is told at once. Under 5 it is called a leak, with its size.
3. **A weapon:** it holds against `second` or `small`, and doesn't hold against our own file.
4. For every habit that holds: whom it beats, by how much, on which street, and in one sentence why. The why is a guess unless something was counted for it, and says so.
5. **If there is a hole,** the same habit then plays against the whole best bot with its thinking, on cards 1,321,348 and on. That size is written here first.

**What this can't show.** The five others are plain files that learn nothing; our best bot has a council that notices habits after a while, and it thinks after the flop. One sentence is a small thing: something that needs two steps (bet the flop so that the turn is cheap) isn't in this grammar. And a habit that wins nothing always may win something when it is used now and then.

## How to run it

```bash
export FILE=.../five/strategy.bps MEND=.../five/big.patch CARDS=.../k200 SECOND=.../second/strategy.bps SECOND_CARDS=.../k200-second SMALL=.../stranger/strategy.bps SMALL_CARDS=.../k10
export BIN=engine/target/release/examples    # cargo build --release -p exam --example forks
AGAINST=ours SEED=1321342 COUNT=24 OUT=rows/round-1 bash programs/play.sh
python3 programs/read.py rows/round-1 ours --top 10
```
