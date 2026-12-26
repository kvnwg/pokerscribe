# Review of the exam for a bot that thinks: not a yes as it stands: the way of counting is right, but the plan's own condition (rule 9) was played and failed

**Status: first page, corrected at 02:40 UTC on 26 December 2026 (verdict, point 0, the figure in point 2). The whole review follows by about 05:30 UTC.** By a fresh session that saw only the plan, the code and the repository. $0. ± is one standard error, wins are bb/100.

## For a five-year-old

Two bots play the same game. One looks in a book, the other also stops to think. We want to know if thinking helps. The new way looks only at the moves where the thinker does something else than the book, and tries both moves many times. **That is a fair way to count, I checked it.** But some of the rules around the counting have holes: a thinker could get a prize that its book has won, and the prices on the list are for a bot that can't win the prize at all.

## Verdict: not as it stands

At 02:22 this page said "go, with changes". Then I read the row that the plan had left open, and the plan had written beforehand what it must say. It says the opposite (point 0), so by the plan's own words the plan falls. The counting isn't what failed: I still found no case in which the sum leans to one side. What it takes to come back is in the points below.

## Findings so far, the gravest first

0. **Rule 9 has been played, and it failed.** `thinker`, the exam's known bad bot, on `big-tree` among five of the outside bot had to come out below 0 by 2.5 errors; "if it clearly wins there, this plan falls". It reads **+3.13 ± 0.37** (`claude/search-road-1`, 02:18 UTC). I read the raw rows again by myself: the same figure, +3.67 ± 0.54 and +2.60 ± 0.50 in the two halves, not made by a few hands (+2.63 without the 50 largest), and the chips say +3.39 ± 1.24.
   So the counting told the truth and the expectation was wrong: this bot isn't bad at that table. But that means nothing yet has shown this exam refusing a bot that beats only its copies. **Fix:** the owner hears that the condition failed. A new one is written down before it is played, on a case whose answer the chips already know: the same bot on R+ against the small stranger (-10.62 ± 0.68 in the exam's own trial).
1. **The bot that is priced can't be adopted, and the one that could be isn't priced.** Today's best is `big-tree` **with the council**. The council wins 12.77 ± 0.53 at the weak tables. By rule 4 the first step is "the file against today's best", and that is about -13 there, far below the limit of -2. So search on the plain file must fail, however well it thinks. Only "council with search"
   can pass. For it the program can't average the bot's own hand, can't skip small pots (it refuses to), and the noise isn't known. **Fix:** point 7 of the plan's last list is the first question, not the last. Price that bot, or say plainly that this exam only answers "does thinking help the file?".
2. **Bad thinking can be adopted on its file's back.** The plan adds the file's gain and the thinking's gain. A new file that is 2 better, with thinking on it that loses 1 everywhere, reads +1 and gets through about 45 times in 100, one that is 3 better with thinking that loses 1.5 about 96 times, though each one's own plain file is the better bot. (The first version of this page said 97 for the first case. That left out the file's own error, so it was too high.) **Fix:** thinking must clearly win by itself, against its own file, in both tests. The file's gain may count for the limits, never for the win.
3. **The choice between A and B isn't needed.** The plan takes five thinking seats to cost five times the thinking and 2.4 bb of noise a hand (marked there as not measured). For a searcher that thinks in pots of two it is **the same as in the first seating**: the hand is over for the count when the one stranger folds, so what is left is one stranger against one bot. On a made-up bot of that kind, 30,000 hands each:
   0.405 changed moves a hand against 0.406, and a spread of 0.22 against 0.24. **Fix:** keep today's limit for files (A), with 100,000 hands there as at the other tables. By my reckoning A then lets a bot that is 2 better at weak tables alone through 96 times in 100, not 12. Real search on a lab file follows.
4. **"100,000 hands" and "half the thinking" don't go together.** Skipping small pots saves thinking but adds noise. From the helpers' rows: with `--whole-from 20` thinking falls to about 0.2, and the variance of a hand grows 1.6 to 2.8 times. The plan's table counts the saving and leaves the noise out. With it, 100,000 hands let a bot that is truly 1 better through 70 times in 100, not 97 (at B).
   **Fix:** about 175,000 to 200,000 hands dealt; the price stays below the plan's.
5. **The trial can't see a fault of the instrument of the size that the exam decides on.** Its four sharp rows together say forks minus chips = -0.64 ± 0.49, so a lean of 1.5 isn't ruled out, and the exam wants to call +1 a win. **Fix:** ten times the hands in one quick row among strong files and one at a weak table, one night on a free machine.

## The questions, so far

| Question | Answer so far |
| --- | --- |
| 1. Right on average? | **Yes on paper**, in every case the plan uses, and to the last digit (1e-15) on a small game of my own with three players: one bot among others, one other among bots, an attacker who knows the bot, several changed moves in a hand, small pots counted more, everybody's cards averaged. Leaving out later moves or the attacker's own moves breaks it, and the check sees that. The program against chips in large numbers: running |
| 2. Is the error right? | **Yes at full size, no in short runs.** With tails fitted to the helpers' rows, 2.5 errors by luck come in 0.2 to 0.9% of tests at 50,000 hands a table (0.6% in theory), so "twice" is about 1 in 10,000 or rarer. At 2,500 hands the stated error is a quarter too small in a third to a half of the cases |
| 3. Weaker anywhere? | Yes: points 2 and 3 above. The attackers follow |
| 4. The worst bad bot | Being built: the exam's own `cut` (no rare moves), called a thinker. BR6 alone catches it among files, and BR6 isn't asked of a thinker |
| 5. The tables | The sums are right: my own program gives the same figures within 3 in 100. Two inputs aren't, points 3 and 4 |
| 6. What is missing | Points 1 and 5, and rule 9 (the known bad bot on `big-tree`), which the plan itself makes a condition |
