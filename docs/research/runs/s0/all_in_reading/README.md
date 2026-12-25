# ALL-IN READING: planned, not run yet ($0)

**Written on 25 December 2026, 23:33 UTC, before any figure of it exists.** The manager asked (23:21 UTC). Nothing is adopted by this page. Background: [`../SPOT_BANK_PARKED.md`](../SPOT_BANK_PARKED.md), "The one find to keep".

**Like you're five.** Our bot knows only a few bet sizes. If somebody bets one blind and the only size the bot knows there is "everything", it hears "everything!" and answers as if it had to risk all its chips. So it folds hands that should pay one blind. And if it does pay, it thinks the hand is over, and from then on it pays every bet, whatever it holds.

## 1. The repair on paper: the 14 known spots

- **Which:** the 14 of stage 1's 98 spots where a bet that isn't all in is read as all in, the menu's only size (`only_all_in` in `../s0_3/remarks.py`). Together they cost 0.75 of the 0.97 bb/100. Stage 2's 60 measured spots stay unread.
- **The new answer:** where the bet is far from all in (it leaves more than a quarter of the pot behind, `commits` in `table_play.rs`), call every hand whose share of the pot covers the real price, and fold the others. Price: what a call costs over the pot after the call. Never raise. In spots where the bet isn't far from all in, the old answer and its loss stay.
- **Two versions.** **A** knows the others' hands as the spot bank does (their exact ranges at that moment). **B** takes any two cards for each of them; a file alone can do that much.
- **Score:** what the answer loses against the best answer, by the parked values of every action for every hand, in the study's own weights (bb/100, `remarks.py`).
- **It passes if A cuts the 14 spots' loss by more than half.** B is reported beside it: only if B passes too can the repair be a simple rule. Also reported: calling always, and the best that call or fold can do.

## 2. The census: how often does it happen to our tree today?

- **Our side:** a plain lab file of `big-tree`'s tree (`six-mwi`, limps merged, 100 bb), 20 card groups, 11.1 million rounds, trained here, with today's words (`read=never-all-in+near-all-in`). The tree and the words decide what is read as what. The file decides only how often we get there.
- **Tables:** five of the outside bot, five of another lab file of ours (60 groups), formula, amateur, learned, folk. 100 sessions of 300 hands each, one of ours at each table.
- **Counted at every decision of ours, by street:** (a) the last raise in front of us isn't all in, leaves more than a quarter of the pot behind, and was read as all in; (b) we are off the tree later in the same hand because of that.

## 3. What a repair could win at most

- At every decision of (a) and (b) each of fold, check or call, and all in is played out 60 times against the very players and cards at the table, as the council's moves are priced. **The most:** the best of the three less what the file does. No rule can win more, because no rule sees the others' cards.
- Beside it: what version B wins at (a).

## What closes it

- If (a) and (b) together come up in fewer than 1 of 1,000 hands at every table, or the most that a repair could win is under 0.5 bb/100 at strong tables and under 1 bb/100 at the mean of the weak ones, **it is closed for good.**
- Otherwise the page says what a repair in the file's reader would look like and what testing it would cost. Building it is somebody else's decision.

Seeds: the planner's 1,318,584 to 1,318,586.
