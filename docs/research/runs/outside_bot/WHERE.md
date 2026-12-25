# Where does the outside bot's lead come from? ($0)

Written on 25 December 2026, 09:07 UTC, before anything was built, trained or played. The question and the kinds of agents are the manager's. A reading: nothing is chosen or adopted by it.

**The question.** The outside bot's file B is about 1.3 bb/100 ahead of our best full-size file (`big-tree`). Is that before the flop, on the river, in the blinds, or because we misread its bet sizes? The answer decides what the next tree
should have.

**The idea.** Our file plays, but at decisions of one kind it asks B. If that brings much, the lead sits there. Each file reads the real hand in its own way, as it always does.

## The kinds of decisions

Decided at each decision of our seat, from what everybody can see.

| Name | Which decisions |
| --- | --- |
| `pre`, `flop`, `turn`, `river` | The street |
| `two`, `more` | After the flop: two players still in, or three and more. Before the flop is neither |
| `blinds`, `others` | Our seat is one of the two blinds, or not |
| `foreign` | Somebody else has made a bet or raise in this hand, now or earlier, of a size that our menu doesn't have at that place |
| `odd-now` | The same, but only the last raise of this street, the one we face |

**When is a size foreign?** At the real situation before the bet, our menu's bets are worked out from the real pot. The bet is known if what it adds to a call is within 10% of one of them, and foreign if not. That is
`oddness` in `search/src/quality/rest.rs`, already in use. All in is always known. Our own bets never count, also not borrowed ones. A limp isn't a size.

Kinds can be joined: `river+turn` (either), `foreign.pre` (both), `!river` (all but the river).

## What is played

| Agent | What it is |
| --- | --- |
| Ours | The lab file alone |
| B | B's file, read by our reader. The small form, the same chances |
| `borrow:when=KIND` | Ours, and B at decisions of that kind |
| B in our sizes | B, but each bet it makes is moved to the nearest one of our menu at the real situation, by its share of the pot. No bet in our menu there: check or call |

"B borrows ours at a kind" is the same agent as "ours borrows B at all but that kind". So the other way round needs no extra hands.

**Tables.** One seat among five of B, and one seat among five of ours. Both on the same deals for all versions, every deal six times with the seat moved round, the same random numbers a seat.
All in is scored by its chances, as in all our matches. **2,000,000 deals (12 million hands) a version and table.** A third table, five of "B in our sizes", for ours, B and that one.

**Our side in the lab.** The bigger tree (`six-mwi`) with 60 card groups, 128 hands a deal, 40 minutes on 4 cores, as in `../trainer_hands/pairs/`. 200 groups need 20 to 25 GB for this tree and this machine has 15, so that isn't possible here.

## How it is read

**The parts of a whole don't add up by themselves.** B's river play is made for B's turn play. So borrowing one kind alone can bring little, or even cost, though the kind matters. Three things handle it:

1. **Alone:** ours plus this kind, minus ours. What it brings as the first repair.
2. **Last:** B minus "all but this kind". What it brings as the last one.
3. **The share:** the average over every order in which the kinds could be repaired. For that every combination is played: 16 for the four streets, 8 for before the flop, pots of two and pots of more, 4 for the seats, 16 for the sizes
   (foreign or not, before or after the flop). **These shares add up to the whole exactly.** Alone and last stand beside them. Where they lie far apart, the parts work together, and the page says so.

- The four splits are four views of the same whole. Shares of one split add up, shares of two different splits don't.
- **Beside each share, how many of our decisions are of that kind.** A kind with half of the decisions and half of the lead is nothing special.
- **Errors** come from the differences on the same deals, in blocks of 1,000 deals. A share is called **clear** if it is over 2.5 errors away from 0 at both tables together and has the same sign at each. Else it's "not seen".
- The main figure is the average of the two tables. Both are shown.

**Foreign sizes that we misread.** `foreign` alone can't answer this: B may simply play those places better. So a second test: the third table, where B bets only our sizes. **What our misreading costs** = how much less ours loses there than
among five of B, minus how much B itself wins there (those five are weakened a little, and anybody gains from that). If this isn't clearly over 0, misreading isn't shown to cost us.

**Its own bet sizes.** B minus "B in our sizes", among five of B and among five of ours: what B's extra sizes are worth to B. It's an upper bound for what they would be worth to us, since B was trained to use them.

**From the lab to `big-tree`.** The lab file is weaker everywhere than a full-size one: in the pairs it was 2 to 3.4 behind B, `big-tree` is 1.3 behind. Fewer card groups hurt after the flop only, so **the lab should show too little before the flop
and too much after it.** So the lab's shares are a first look. The same programs with `big-tree` itself give the real answer, on a rented machine as a step of another job (the commands are below once they have run here).

**Added at 09:15 UTC, after the programs ran in miniature on practice cards with an old lab file, before the training of the lab file that counts:**

- Among five of ours nobody else ever bets a size our menu doesn't have. So the split by sizes is read among five of B only.
- Our seat is the same for a whole hand. So the two shares of the seats add up by themselves: alone and last are the same figure.
- "Our decisions" counts the seat with that kind borrowed. It plays a little differently from ours alone, so these shares of decisions add up to 100% only roughly.
- The 61 pairs of version and table are played in 4 parts of 500,000 deals (`where/run.sh`), and read once, at the end (`where/read.py`).

## Checks before the first figure

- Borrowing everything is B itself, to the last digit, at both tables. Borrowing nothing is ours itself.
- The combinations of one split give the same agent when they name the same decisions (all three kinds after the flop = `two+more`).
- No illegal move.

All of these held on the practice cards: B alone wins 0.000000 among five of B in every block, ours 0.000000 among five of ours.

## Seeds

1,318,166 to 1,318,225, in `docs/research/seeds.json`: training 1,318,166, counted deals 1,318,167, full size 1,318,170, practice 1,318,225. No held-out table, no judging seed.
