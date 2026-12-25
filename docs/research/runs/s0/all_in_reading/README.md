# ALL-IN READING: the parked repair FAILS (it cuts the 14 spots' loss by 4%, half was asked). Today it happens in 0 to 0.2 of 1,000 hands at strong tables, 0.8 to 1.8 at weak ones ($0)

**Asked by the manager on 25 December 2026, 23:21 UTC. The test (the last part of this page) was written and pushed at 23:29, before any figure existed. Played and read 23:34 to 23:41.** Nothing is adopted by this page. Background: [`../SPOT_BANK_PARKED.md`](../SPOT_BANK_PARKED.md), "The one find to keep". Everything in bb/100 with one standard error.

**Like you're five.** Our bot knows only a few bet sizes. If somebody bets one blind and the only size the bot knows there is "everything", it hears "everything!" and answers as if it had to risk all its chips. So it folds hands that should pay one blind. And if it does pay, it thinks the hand is over, and from then on it pays every bet, whatever it holds.

## The three answers

1. **Does the repair cut the loss by more than half? No.** With the others' exact ranges known (A) the 14 spots cost 0.73 instead of 0.76 (4% less). With any two cards for them (B) 0.78, a little more than today. Even the best possible folding and calling leaves 0.71.
2. **How often does it happen to our tree with today's words?** In 0.2 of 1,000 hands against the outside bot, never in 300,000 hands against another file of ours, and in 0.8 to 1.8 of 1,000 at the four kinds of weak players.
3. **What could a repair win at most?** 0.55 ± 0.12 at the outside bot and 4.0 ± 0.2 at the mean of the weak tables, but only for somebody who sees the others' cards. **The simple repair (B) wins at none of these tables** (-0.2 ± 0.1 at the outside bot, -0.2 ± 0.2 to -2.2 ± 0.2 at the weak ones).

**By the rule written beforehand it isn't closed for good:** two weak kinds are above 1 of 1,000 hands, and the most is above both bars. **What is closed is the parked repair**, "call when the price is right".

**My advice: don't build a repair now.** What a rule without a look at the cards could win is small (below: about +0.8 at weak tables, +0.1 at the outside bot). Whoever plans the next tree should know the cause, though: at these places it has no raise but all in.

## 1. The 14 spots

| Answer | Cost of the 14, bb/100 | Less than today |
|---|---|---|
| Today | 0.755 | |
| A: call when the price is right, their exact ranges known | 0.728 | 4% |
| B: the same, any two cards for them | 0.776 | -3% |
| Always call | 1.552 | -106% |
| The best that fold or call can do | 0.711 | 6% |

- 0.755 is the parked study's own 0.75, so the scoring is the same. A loses less than today in 7 of the 14 spots, B in 5. In 7 of the 14 the bet wasn't far from all in, so the old answer stayed there, as written beforehand.
- **Looked at afterwards:** the loss is almost all from **never raising**, not from folding too much. If all in is allowed beside fold and call, the best answer costs 0.008 (99% less). In 10 of the 14 spots a raise is best with 30 to 100% of the hands. The 1 bb bets into 122 to 247 bb are of that kind: today's bot already calls them, and it should often raise.

## 2 and 3. The census: 1,000 sessions of 300 hands at every table

(a): a bet that isn't near all in stands in front of us and was read as all in. (b): later in the same hand, off the tree because of it.

| Table | Hands with (a) or (b), of 1,000 | The most, their cards seen: (a), (b), **both** | B at (a) | Always call at (a) | Always all in at (a) |
|---|---|---|---|---|---|
| Outside bot | 0.20 | 0.36, 0.19, **0.55 ± 0.12** | -0.20 ± 0.09 | -0.25 ± 0.09 | -0.45 ± 0.14 |
| Another file of ours | 0 | **0** | | | |
| Formula | 0.84 | 1.13, 2.41, **3.53 ± 0.44** | -0.57 ± 0.12 | -0.57 ± 0.12 | -0.56 ± 0.19 |
| Amateur | 1.57 | 2.44, 2.01, **4.45 ± 0.37** | -2.16 ± 0.22 | -2.32 ± 0.22 | -3.18 ± 0.35 |
| Learned | 0.88 | 1.56, 0.64, **2.19 ± 0.22** | -0.17 ± 0.15 | -0.22 ± 0.16 | +0.34 ± 0.20 |
| Folk | 1.75 | 3.35, 2.41, **5.76 ± 0.42** | -0.69 ± 0.22 | -0.94 ± 0.22 | -0.27 ± 0.29 |

- **It isn't the 1 bb bet into 135.** On average the pot is 50 to 76 bb, we owe 21 to 34, and 49 to 63 are left behind: big bets and re-raises. Today's bot folds 50 to 65% of the time there, and that is mostly right.
- **Half of "the most" lies later in the hand (b)**, where the bot checks or calls everything because it thinks the hand is over.
- **Looked at afterwards, what a real rule might win** (`hand_rule.py`): it sees our own hand, the street and whether we owe something, but no other cards. It is made at four of the five tables and scored at the fifth: **+0.80 ± 0.14 at the mean of the weak tables, +0.07 ± 0.08 at the outside bot.** Most of the +0.80 is (b). It ranges from -0.04 at the amateurs to +1.70 at the formula players. Such a rule often goes all in with nothing when checked to, and a strong player could punish that.

## What a repair would look like, if somebody wants one

- **At the bet:** the reader must be able to answer with a raise, not only fold or call. That needs a second size where all in is the only one, so a new tree and a new training, or a small solve at that moment. A price rule can't do it.
- **After it:** something better than "check or call everything" for the rest of the hand.
- **The test:** free. Stage 2's unread spots, then these five tables again on new seeds, then the exam like every new version.

## What to keep in mind

- **1,000 sessions a table were played instead of the 100 written down,** because it took under a minute a table. That was decided after a try-out of 8 sessions (numbers 1,000 to 1,007, not in the table) and before the counted ones.
- **"The most" isn't a strict ceiling,** as the plan had said. It prices one decision at a time, and only fold, check or call, and all in. A smaller raise isn't priced, and in a hand with several such decisions the gains are simply added up. It also picks the best of three figures of 60 play-outs each, which makes it look bigger than it is.
- Our side is a small lab file of `big-tree`'s tree, not `big-tree` itself. The tree and the words are the same, but how often we get to such a place isn't quite.
- The hand rule was thought of after the figures, so its +0.80 is a hint, not a result.

## Files

`spots.py` and `raises.py` (part 1; `spots.txt`, `raises.txt`), `census.rs` (an example of the `council` crate, run by `run.sh`), `census.py` and `hand_rule.py` (the tables above), `rows.tar.gz` (every counted decision). Seed 1,318,584 used, 1,318,585 and 1,318,586 not.

---

## The test as it was written beforehand (23:29 UTC; only its headings are one level lower)

### 1. The repair on paper: the 14 known spots

- **Which:** the 14 of stage 1's 98 spots where a bet that isn't all in is read as all in, the menu's only size (`only_all_in` in `../s0_3/remarks.py`). Together they cost 0.75 of the 0.97 bb/100. Stage 2's 60 measured spots stay unread.
- **The new answer:** where the bet is far from all in (it leaves more than a quarter of the pot behind, `commits` in `table_play.rs`), call every hand whose share of the pot covers the real price, and fold the others. Price: what a call costs over the pot after the call. Never raise. In spots where the bet isn't far from all in, the old answer and its loss stay.
- **Two versions.** **A** knows the others' hands as the spot bank does (their exact ranges at that moment). **B** takes any two cards for each of them; a file alone can do that much.
- **Score:** what the answer loses against the best answer, by the parked values of every action for every hand, in the study's own weights (bb/100, `remarks.py`).
- **It passes if A cuts the 14 spots' loss by more than half.** B is reported beside it: only if B passes too can the repair be a simple rule. Also reported: calling always, and the best that call or fold can do.

### 2. The census: how often does it happen to our tree today?

- **Our side:** a plain lab file of `big-tree`'s tree (`six-mwi`, limps merged, 100 bb), 20 card groups, 11.1 million rounds, trained here, with today's words (`read=never-all-in+near-all-in`). The tree and the words decide what is read as what. The file decides only how often we get there.
- **Tables:** five of the outside bot, five of another lab file of ours (60 groups), formula, amateur, learned, folk. 100 sessions of 300 hands each, one of ours at each table.
- **Counted at every decision of ours, by street:** (a) the last raise in front of us isn't all in, leaves more than a quarter of the pot behind, and was read as all in; (b) we are off the tree later in the same hand because of that.

### 3. What a repair could win at most

- At every decision of (a) and (b) each of fold, check or call, and all in is played out 60 times against the very players and cards at the table, as the council's moves are priced. **The most:** the best of the three less what the file does. No rule can win more, because no rule sees the others' cards.
- Beside it: what version B wins at (a).

### What closes it

- If (a) and (b) together come up in fewer than 1 of 1,000 hands at every table, or the most that a repair could win is under 0.5 bb/100 at strong tables and under 1 bb/100 at the mean of the weak ones, **it is closed for good.**
- Otherwise the page says what a repair in the file's reader would look like and what testing it would cost. Building it is somebody else's decision.

Seeds: the planner's 1,318,584 to 1,318,586.
