# Why does our council fold hands that the week bot plays, and wins with?

**Short answer: because it is wrong about them, and mostly about ourselves.** Before a hand is thrown away, the council imagines how it would go on. In that
picture we don't play like our bot. We play by one of four very simple plans, and with those the hand loses. When the same models are asked with our own
file playing on, they say the hand is about worth playing. Played for real by our own bot, it wins.

It isn't the price, it isn't the "surely not like us" gate, nobody forgets to ask, and we do know how to win such hands after the flop.

Asked by the manager, 26 December 2026, 04:29 UTC. $0, nothing adopted, no gate changed.

## What the hands bring, and what the council thinks they bring

Every fold of our file with the council before the flop where the week bot, after the very same moves, calls or raises. 200 sessions (60,000 hands) a table: the first 200 of
the counted matches' cards. Blinds per 100 hands of the seat, more than folding, one standard error.

| | formula | amateur |
|---|---:|---:|
| Such folds | 7,526 (12.5% of hands) | 8,730 (14.6%) |
| The week bot plays them, and plays on itself | **+16.2 ± 2.9** | -3.0 ± 4.3 |
| **We enter with the week bot's move, and our council plays on** | **+13.8 ± 3.1** | +0.6 ± 4.1 |
| The council's models think: we play on by the simple plans (this is what it goes by) | **-7.6 ± 0.3** | **-12.3 ± 0.4** |
| The same models think: we play on by our own file | +1.4 ± 0.2 | +1.5 ± 0.3 |

As a whole, ours with these hands added wins 16.5 ± 3.7 more than ours at the formula table (71.5 against 54.9), and -3.1 ± 4.8 at the amateur one. The errors of the
models' lines say only how exactly they were counted, not whether they are right.

## The manager's four possible answers

| | |
|---|---|
| **a) The price, the credit or the gate forbids it** | **No.** They were shut at 46% of these folds at the formula table (mostly the price) and at 42% at the amateur one. But with everything open the rule would have played only 59 of those 3,491 hands, and 54 of 3,683. |
| **b) The models see no gain and are wrong about these players** | **Partly yes, at the formula table.** Even with our file playing on they say +1.4, and the truth is +13.8 ± 3.1. |
| **c) The models are right, but we don't know how to win there** | **No, the other way round.** Our bot wins nearly as much with these hands as the week bot does (+13.8 against +16.2). What doesn't know how to win is the picture of us in the council's head: the play-outs use four simple plans (`PLANS` in `council/src/playout.rs`), not our file. That alone takes 9.0 off at the formula table and 13.8 at the amateur one. |
| **d) Nobody asks** | **No.** The council is asked at every decision. |

- **Who says no**: of the kinds that refused the last move still in the race, it was the learned types (T) in 71% of the folds at both tables. All kinds must agree, so
  the strictest one decides. At the formula table two or three of the three kinds saw a gain in the week bot's move in 29% of the folds.
- **Where the gain is** at the formula table: after callers without a raise (+7.2 ± 1.4 for the week bot, +7.0 ± 1.5 for us), and facing one raise (+6.9 ± 2.4 and +6.8 ± 2.4).
  Facing one raise the council is most wrong: it thinks -7.1.
- **`asked=12` was not varied**, so nothing is known about it.

## Does the council know the two tables apart?

**Hardly, and it doesn't learn it during a session.** For a hand of this sort it expects -0.60 blinds at the formula table and -0.85 at the amateur one. The truth for us is
about +1.1 and 0. With our file playing on it says +0.1 at both. In the first 50 hands of a session its word is the same as in the last 50 (formula: -1.4 of the -7.6 in the first 50,
-1.2 in the last 50; amateur: -2.1 and -2.0).

## Other councils on the same cards

bb/100 more than today's council.

| | formula | amateur |
|---|---:|---:|
| Without the price | +4.5 ± 1.5 | +3.2 ± 1.5 |
| Without the price and without the gate | +5.9 ± 1.9 | +3.9 ± 1.9 |
| The average of the kinds decides (`agree=off`) | **+30.5 ± 4.0** | -11.0 ± 4.0 |
| All four kinds have a say, also the one this table is made from | -2.8 ± 1.8 | +5.4 ± 2.0 |

None of these is a proposal: the first three are easier to fool. The average stands here at today's price of 0.06, which is known to be too low for it (0.15 to 0.20 in `../../council/`),
so its figures are too high.

## What this suggests to the council's author

1. **Let our own file be a fifth plan in the play-outs.** It is the cheapest change that hits the cause. `Round::we` in `why.diff` does it. It isn't tested in play: with it the
   models say only +1.4, so under "all kinds must agree, less one standard error" many of these hands would still be folded.
2. **Look at the learned types' picture of players who raise**: that is where "no" comes from most often.
3. Loosening isn't free: with this change the models would see the same +0.1 a hand at the amateur table, where there is nothing to win.

## How it was measured

- `why.diff` is a patch on this branch's engine (commit 8049bf1a1): the council writes down at each such fold which gates were shut, what the rule would do with all gates open, who refused which move, and what
  each move is worth over 200 fresh deals a kind. The best plan is chosen on one half of the deals and counted on the other, so that luck doesn't choose it. It changes no move: over the first eight sessions
  both seats won exactly what they had won in the counted match.
- `why.py` adds up the rows (`rows.tar.xz`); `formula.txt` and `amateur.txt` are what it prints. How the folds are sorted was written before either table was read.
- Cards 1,318,883 and 1,318,884, weak players 1,316,671 (tuning). The kind a table is made from is left out of the council, as in the matches (`kinds=TDR`, `GTD`).

## What it can't say

- These are cards on which the hint was first seen, not fresh ones. There are many lines here, and none of the smaller ones was planned as a test.
- "The models with our file" is still their guess of what the others hold and do. How much of the rest is wrong about their hands, and how much about how they play on, wasn't taken apart.
- Two kinds of made-up weak players, not real people. No rake here; that table comes next.
