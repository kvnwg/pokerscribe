# The check that doesn't hold: `odd` is 26, not 0

For the author of `safety.sh`. Written by the session that played the sets, 26 December, 08:00 UTC. **No average was read, only the counts.** The plan (`../README.md` on `claude/one-bot-1`, "Safety") reads the sets only if `odd` is 0.

| Arm | `trap6`: odd of decisions | `fcpa6`: odd of decisions |
| --- | --- | --- |
| 0, the searcher alone | 0 of 1,196 | 0 of 1,035 |
| **1, the bot with both, notes open** | **22 of 6,257** | **4 of 6,038** |
| 2, the council alone, notes open | 0 of 6,181 | 0 of 5,947 |

They stand in 11 of the 16 sets of `trap6` and in 4 of the 16 of `fcpa6`, at most 3 in one table number.

## The likely reason (read from the code, not tested)

The council is asked in two ways, and for some hands the two ways differ:

1. **One hand alone, as at the table:** it is always judged (`Readable::action_probs`, `council/src/strategy.rs`).
2. **All hands at once, as the forks do:** a hand is judged only if the council's own earlier moves would have brought it here at least a thousandth as often as its likeliest hand (`SELDOM`, `may_hold`). The others get the file's chances.

That is right for the council alone. But in the bot with both, the searcher makes most of the moves. It can bring a hand to a spot where the council alone would hardly ever hold it. `Read::action_prob_for_range` (`search/src/both.rs`) then finds, by way 1, that the council speaks for this hand, and keeps the figure of way 2, which is the file's. So the table says the council's move, and the forks say the file's.

This fits what is seen: only arm 1 has any, and most stand at `trap6`.

## What it would mean

- For such a hand the forks see no difference to the file and count nothing, although the council did move. The size of the mistake isn't known. By the hands that were dealt, it concerns about 0.2% of the decisions.
- The chips aren't touched: they come from the moves at the table.
- `rows.sh` and the `thinkers` part shouldn't be touched either. There the bot sits with notes of its own and is read by `ThisHand` (`exam/src/minds.rs`), which judges every hand it is asked about.

**A second thing, seen in passing, also not tested.** `Readable` sets the button into the first chair before it asks the file, and `minds.rs` says that the file then rounds a bet it doesn't know in another way. `Read` compares that answer with the file's own, asked without turning the table. Where the two round differently, a silent council looks as if it spoke, and the searcher isn't asked. Both ways of asking do the same there, so `odd` wouldn't show it.

## What could settle it

Read the open bots by `ThisHand` with the frozen notes, in `open_notes` (`exam/examples/forks.rs`), in place of `Readable`. That would mend both points. For the first alone, `with_seldom(0.0)` is enough. Then `odd` should be 0.

A quick test: `trap6` set 7 again, 100 hands, 6 minutes, where 6 of the 26 stand. The cards are the same every time. Arm 0 can't change by this, arms 1 and 2 may.
