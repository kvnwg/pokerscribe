# Do real strong players play like our books?

**Plan, 1 January 2027, 00:33 UTC, committed before the first figure.** $0, one machine. It changes no bot, and nothing learns from these hands.

**Like you're five.** Our new trick guesses that a strong player moves a bit like our books would, and wins from that guess. Among strong robots it works. But those robots learned poker almost as ours did, so of course they move like our books. Do the best people in the world do so too? We have 10,000 hands that they really played, with all the cards. So we look: who guesses their last-card moves better, our books, or our own thinking?

## What is compared

Leaning (`../lean_on_several/`, `../strong_map/OWN_LEAN.md`) takes the other one with chance 0.5 for one of our five files, and else for somebody who does what hurts us most. Without it he is always the second one. So leaning pays where the books foresee him better than the thinking does. For every move on the river in a pot of two, with the hand that was really held, two pictures:

- **B, the books:** the mean of the chances that the five files give to each kind of move (check or fold, call, bet or raise): our best bot's own with its mend, `near`, `elder`, `other`, `coarse` ([ADVISERS.md](../strong_map/ADVISERS.md)).
- **T, the thinking:** the chances with which our own bot would move there with this hand if it sat in his chair and thought the river through, without our brake (`over:streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2`).

Each picture gets a mark for the move that was really made: 1 less the squared distance between its three chances and what happened (1 is perfect, a third for everything gives 0.33). **D is B's mark less T's,** the mean over all moves, with its error over the sessions (the days, for the real hands).

| Table | Why |
| --- | --- |
| **the real hands:** Pluribus, and the five professionals | the question |
| five of the outside bot, of `second`, of `small`, each 10,000 hands in sessions as long as the real ones | here we know what leaning wins on the river: +1.20, +1.12 and +2.18 bb/100 at 0.5 (OWN_LEAN.md) |
| five of `second` who think the river through | the same people as in test E5 ([THINKING_STRANGER.md](../lean_on_several/THINKING_STRANGER.md)); does D see them as it should? |

## The rule

Over all moves of Pluribus and the five professionals together:

- **The books have ground** if D is over 0 by 2 errors.
- **They have none** if D is under 0 by 2 errors. Then every page that gives leaning's gain has to say "against bots that learned as ours did".
- **Not decided** in between; the figure and its error are said.

Where the real players' D lies between those of our tables is shown beside it, and how big the gain could be there is a guess from that, never a figure of its own.

**What I expect (the manager):** D near 0 at the real players, over 0 at `second`, `small` and the outside bot, under 0 at those who think.

**What it can't say:** what leaning wins from real players in chips. And these people sat with five others like them, not with our bot.

## Programs

`real_strong look --hands FILE --foresee ...` (`engine/crates/exam/examples/real_strong.rs`; since today a thinking bot may be named there too, and the rows hold the three chances, how many are in and whether there is a bet to answer), `real_strong deal` for our tables (cards 1,323,121 to 1,323,124), `programs/leaning.sh`, `programs/leaning.py`. The hands and the rows stay on this machine; only tables come here.
