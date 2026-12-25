# Does the council believe too much in its bets of more than three pots?

25 December 2026, 17:15 UTC, $0, one free container, two hours at most. **Written before any figure of it.** A question of the manager after `../big_bets/README.md`: a forecast of calls that is right doesn't tell where a huge bet pays. So is it the price of such a bet that is wrong, and not the chance of a call?

**It adopts nothing. It ends in one idea with a test, or in "nothing clear".**

## What is looked at

V1b at four tables, on step 4's cards, 120 sessions of 300 hands each: formula (kinds TDR), amateur (GTD), learned (GR), folk's open people (GTDR). These are moves that were played and priced already. The program now writes a diary beside them. **Its moves and prices must be the old ones to the last digit,** or nothing is read.

A **huge bet** is a move of V1b's after the flop that isn't the file's and puts in more than three pots, as in `../big_bets/`. All its other moves after the flop that aren't the file's stand beside it for comparison. For each move there are three figures, always what it gains over the file's own move, in big blinds:

1. **Believed:** what the council's play-outs said when it chose, the average of its kinds. Before anything is taken off for safety.
2. **Asked anew:** the same models, the same hand, the same way, but other deals and four times as many.
3. **Won:** the price, 60 play-outs against the very players with the cards they really held. We then play on by the file.

**Believed less asked anew is the luck of the choice.** Whoever tries eight moves on 96 deals and takes the best one takes the lucky one too. Asked anew less won is what the models get wrong. It has three parts:

- **the chance of a call:** how often everybody folds at once;
- **what a call brings:** our chips when somebody stays in, less those when nobody does;
- **the file's own move:** what the move that we give up would have brought.

The first two are split at the mean of both sides: a gap in how often times the mean of what it costs, and the other way round.

## Rules

- **The belief is too high at a table** if believed less won is above 0 by 2.5 errors. "Everywhere" is all four tables. Errors by session (the jackknife over the 120).
- **The culprit** is a part, of the four (luck, chance of a call, what a call brings, the file's own move), that over the plain mean of the four tables is above 0 by 2.5 errors, is at least half of believed less won, and is at no table below 0 by 2.5 errors. If there are two, the bigger one.
- **A culprit gets one idea with a test,** written down for the manager and not played here. Without a culprit the page says so, and this stops.

Beside it, deciding nothing: won by what was believed (up to 5 bb, 5 to 15, 15 to 40, more), and the same for the other moves.

## What it can't say

The sessions are the ones where the question came up, so what is found is a guess until fresh cards have confirmed it. The price lets us play on by the file, not as the council would. The council takes one standard error off and weighs in copies of the file before it chooses. The diary shows the plain belief before that.

## Seeds

Players 1,316,676 (folk: 1,317,848), cards 1,318,538 to 1,318,541, all as in step 4. No new seed. 1,318,521 for trials.

## Played again on the V1b that would be bought (18:01 UTC, before any figure of it)

The first reading (17:55 UTC, `huge.txt`) played V1b with its first weighing of bluffs. Main weighs them another way since commit `5903579d0`: a bluff of `bluffs=agree` counts by the kind that sees the least, no longer by the average. The manager's message about it came after the reading. **So the same run is played again with those 11 lines,** which are now in this branch too: the same players, cards, sessions, tables and rule. `../next_version/JOINED.md` (branch `claude/exam-four-1`) found that this branch with the 11 lines plays the joined code's hands to the last byte.

**Both readings stay on the page. If they differ, the second one is the answer,** because it is the code that would be bought. The check against the old rows (`read.py same`) can't hold this time. It counts instead how many moves are other ones.
