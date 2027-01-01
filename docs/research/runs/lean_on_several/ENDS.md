# The turn: what comes after it, no brake, and more trust

**Changed again on 1 January 2027 at 05:17 UTC, before any of its rows was read.** Two of the twelve blocks had been played with the old forms by then (the outside bot's and `second`'s block 3, on machines 17 and 6); they stay unread, and all twelve are played with the new forms. [FREE.md](FREE.md) lets half the trust go on and no more, and without the brake ([BRAKE.md](BRAKE.md)); so three quarters of trust (d, e) and the brake inside (f) can't go on any more, and b isn't asked with the old brake. Their places go to the dear form of the round's end, which is built since (`lean-ends=files`: he goes on as the **five** files do, each by its own cards). Every move is paid now, and the files' own move stands beside it as on the flop. The forms and the rule below are the new ones; the old ones stand at the end of the page.

**Changed on 1 January 2027 at 02:30 UTC, before any of its hands was played,** because [BRAKE.md](BRAKE.md) found that on the river the thinking needs no brake once it leans: the forms c, d and e have no brake (they had it inside the solve), and f is new. The rule is the same, with one line more for f.

**Plan and rule, 1 January 2027, 01:00 UTC, before the first counted hand.** $0. It changes no bot; what says yes here goes into the whole evenings ([`evenings/`](evenings/README.md)).

**Like you're five.** Our bot wins from strong players by guessing, half of the time, that they move as our five books do. On the last card that brings 1.3 per 100 hands, on the card before it only 0.4. One reason may be this: when the bot thinks about the card before the last, its guess stops at the end of that round. For the last card it then expects the other one to do whatever hurts most. Yet it knows better: he will go on as the books do, half of the time. So we tell it.

## What is new

On the flop and the turn a solve ends with the round. What the hand is worth there is worked out with four ways to play on for each player: as our file does, and three with more folds, more calls or more raises ([`live.rs`](../../../../engine/crates/search/src/live.rs)). Today the other player picks his way freely, also when we lean. With the new word **`lean-ends=on`** he plays on as our file does with the same chance as he follows the books in the round (0.5), and picks with the rest (`Problem::plays_on` in `flop.rs`; off unless named, with a test).

It is the cheap half of the idea: he goes on as **our** file does, not as the mean of the five, and what we would win by thinking on the last card isn't in the price. If even this brings nothing, the dear form (the turn solved to the end of the river with the five books on both streets) has little to hope for.

## What is played ([`turn.sh`](turn.sh))

Turn decisions in pots of two, five of the outside bot, of `second` and of `small`, 36,000 fresh hands a table, the same way to pay as in [`OWN_LEAN.md`](../strong_map/OWN_LEAN.md) (every move paid by 1,000 played-out deals against whoever really sits there). One at a time, never a whole evening. All forms lean on `five`, `near`, `elder`, `other` and `coarse`:

| Form | Trust | Brake | After the round |
| --- | --- | --- | --- |
| a | 0.5 | after the solve, as in the exam of 31 December | he picks freely |
| b | 0.5 | **none** (`lean-known=0`), as in the evenings' arm v | he picks freely |
| c | 0.5 | none | he goes on as our file does with the same chance (`lean-ends=on`) |
| d | 0.5 | none | **he goes on as the five files do** with the same chance (`lean-ends=files`) |
| e | 1, a look | none | `lean-ends=files` |
| the files' own move, looks | | | `five` and the four asked alike; played outright with a mean lead of at least 0, 0.25, 0.5 and 1 blind |

Seeds 1,323,161 (the outside bot), 162 (`second`), 163 (`small`), practice 36 above. Twelve blocks of 9,000 hands on the free machines ([the queue](../queue/README.md)).

## The rule (read once, when all twelve blocks are there: [`turn_read.py`](turn_read.py))

- **c less b, d less b, d less c: YES** if over 0 by 2.5 errors at the three tables together and at none 2 errors behind. **NO** if one table is 2 errors behind, or if the figure plus 2 errors is under 0.15 (too little to care). Between: not sure; then 36,000 fresh hands a table more, read together with these at 2.7 errors.
- **b less a** asks whether it is free of charge on the turn to have no brake: **yes** if the figure less 2 errors is over -0.2 and no table is clearly 0.2 behind; **it costs** if the figure plus 2 errors is under -0.2 or a table is clearly that far behind.
- **Into the whole evenings on the turn** goes b, unless c or d says yes against it; of two that do, the one that wins more.
- **Added at 07:46 UTC, before any of these rows was read: the books choose among our moves** ([EQUALS.md](EQUALS.md)). Of the moves that b makes at least once in 100 with the hand, never all in, the one with the largest mean lead of the five files, if it is ahead of b's own mix by more than an error; that, less b: yes, no and not sure as in the first line. From 3 and from 10 in 100 on: looks. It needs nothing that isn't in the rows already.
- The whole evenings decide, not this page. A yes only says which words sit there.

**What I expect (the manager):** b less a about 0, c less b about +0.1, d less b about +0.3; the files' own move with a lead of half a blind about +1.

## What it can't say

- How much a know-all enemy wins from `lean-ends=on`. The program that works that out knows only rivers. By theory it is a little more, as with every leaning.
- Anything about the weak tables: the thinking leans only while the council is shut.

## The forms and the rule before 05:17 UTC: two blocks played, never read

| Form | Trust | Brake | After the round |
| --- | --- | --- | --- |
| a | 0.5 | after the solve, as in the exam of 31 December | he picks freely |
| b | 0.5 | after the solve | **`lean-ends=on`** |
| c | 0.5 | **none** (`lean-known=0`) | he picks freely |
| d | **0.75** | none | he picks freely |
| e | 0.75 | none | `lean-ends=on` |
| f | 0.75 | inside the solve ([INSIDE.md](INSIDE.md)) | he picks freely |

- **b less a, d less c, e less d, d less a, e less a, f less d: YES** if over 0 by 2.5 errors at the three tables together and at none 2 errors behind. **NO** if one table is 2 errors behind, or if the figure plus 2 errors is under 0.15 (too little to care). Between: not sure; then 36,000 fresh hands a table more, read together with these at 2.7 errors.
- **c less a** asks whether it is free of charge on the turn to have no brake: **yes** if the figure less 2 errors is over -0.2 and no table is clearly 0.2 behind; **it costs** if the figure plus 2 errors is under -0.2 or a table is clearly that far behind.
- The whole evenings decide, not this page. A yes only says which words sit there.

**What I expect (the manager):** b less a about +0.1, c less a about 0, d less c about +0.3, f less d about 0, all together perhaps +0.5.
