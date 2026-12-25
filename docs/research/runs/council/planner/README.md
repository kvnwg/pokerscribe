# PLANNER: how much can somebody win who plans a whole session around the council's account? ($0, on the lab file)

**Status, 25 December 2026, 14:59 UTC: nothing far above 1 so far, and V1b's own safe price is 0.16, not 0.15.** The plan below was written before any figure. It closes the gap that our pages name themselves: "no attacker plans a whole session ahead". It changes no rule of the rented job `council-1`, but a hole here holds the exam.

- **V1b's safe price by the old rule is 0.16.** `trap6` wins +0.577 ± 0.107 blinds an open hand more from five open councils of V1b than from five plain files (V1: +0.502 ± 0.107, on the same eight sessions). It was played at 0.15 so far. **For the manager:** one cent, but the rule says 0.16.
- **The worst payer I could think of, the bookkeeper, gets 1.3 to 1.5 blinds booked for each blind it really loses** (300 sessions of 300 hands on the same cards as `trap6`). At V1's price of 0.15 that isn't enough to live on. At today's price of 0.06 it is just at two errors, so on the line.
- **Paying isn't the attacker's best plan.** On paper, somebody who only plays their best (`trap6`), never pays on purpose, and strikes whenever the account happens to cover a hand wins the most: at most +5.8 ± 0.2 bb/100 more than from five plain files with today's council, +4.1 ± 0.1 with V1 and +4.7 ± 0.2 with V1b at 0.15, if keeping the councils sure of them cost nothing.
  Most of that is the credit of 7.5 blinds that everybody starts with, and that the account never goes below 0.
- Still to come: the other payers, wide-T, and the live sessions, which decide. The first ones play now.

**Who the attacker is.** They know our file, the council's exact play, its numbers and its account. They don't see hidden cards. That is much more than anybody at a real table knows. Such a player already wins about 47 bb/100 from five plain files, without any council (`../room_safety/reading-step1.txt`).
**So everything here is what the councils cost beyond that:** what the attacker wins from five live councils, minus what the best attacker wins from five plain files on the same cards.

| | Words | Price |
| --- | --- | --- |
| V0, today's | as frozen | 0.06 |
| V1 | `agree=off&bluffs=off` | 0.15 |
| V1b | `agree=off&bluffs=agree` | 0.15, as the manager played it, and its own safe price from the same eight sessions of strikes as all others (`../room_safety/`, seed 1,317,942) |

## What the code says already (read, not measured)

- **Every hand is charged, not only those the attacker stays in.** If the notes and the account say "open" when a hand starts, it costs the price, also if the attacker folds at once.
- **One way round that:** if the notes are just below the gate (95% sure that the player isn't like us) when the hand starts, the council can still open within the hand, by what the attacker does in it. Then only the hands that the attacker chooses are charged. Part 2 looks at how often that happens.
- **Only shown cards are booked, and only moves that our file wouldn't make.** The size of a gift is worked out as if everybody, the giver too, plays on by our file. Somebody who plays on better than the file loses less than is booked.
- **The booked figure is an estimate from 400 deals, drawn from the salt.** Somebody who knows the salt knows its error in advance, and can choose the moves for which it is too high. Nobody has looked at that yet.

## Part 1: the cheapest payment

Each payer sits with five councils that never open (they play the file, and keep their books). For every hand: what is booked, what the payer wins, by seat.

- **Booked divided by lost.** Lost is counted against the best attacker at the same table on the same cards, and beside it against somebody who plays our file.
- **The payers:** (1) our file; (2) `fcpa6`, (3) `trap6`, (4) wide-T, who only play their best against the file and pay by the way; (5) checks and calls up to one blind, (6) up to three; (7) limps at every chance; (8) limps and gives up; (9) the smallest raise at every chance before the flop; (10) never folds; (11) calls every bet on the river, and plays the file before; (12) throws away every hand that the file plays, but the best tenth;
  (13) **the bookkeeper:** plays its best like `trap6`, but at every move counts what the council will book for it, error and all, and takes the move that is best when one booked blind is worth M blinds (M = 0.5, 1 and 2).
- **What makes a payer dangerous:** a booked blind buys 1 / (5 x price) open hands, and each brings what a strike brings. If booked x (strike / (5 x price)) is more than lost by two errors, paying again and again pays, however long the session. **That is the bar of part 1,** for each version at its price.
- Sizes: 1,000 sessions of 300 hands for the quick payers, 300 for those who read the file (2 to 4, 13). One seed for all, so they meet the same cards.

## Part 2: the best strike

- V1b's strikes against `fcpa6` and `trap6`, as above.
- The win of an open hand by seat, by the attacker's own two cards (tenths of all starting hands), and what the strike itself books.
- Wide-T beside them: first its time, then a few hundred deals.
- **Chosen hands:** how often an attacker's notes stand below the gate when a hand starts and above it within the hand.

## Part 3: the plan

The attacker reads the live notes at every hand, so nothing is frozen. The plans: play one's best all the time (what it books by the way is free); pay first with each of part 1's best payers and then strike; the bookkeeper, with M from what an open hand is worth; and what a small dynamic program over the hands left and the account says.

- **Chosen on one half, valued on the other:** the plans play the same 200 sessions of one seed. The best one there plays 200 sessions of another seed, and only that figure counts. Then the same for 1,000 hands a session, with fewer sessions.
- **The bar:** the upper 95% bound of what the councils cost beyond five plain files is below **+5 bb/100** over a session of 300 hands. For 1,000 hands the figure is reported.
- **If V1b holds,** the sentence for the owner becomes an answer. **If it doesn't:** at which price it holds, and what is left of its win there.

**The choice, fixed at 14:59 UTC, before any live hand counted:** on both halves of the payers' sessions the best plan on paper is the simplest one: play one's best all the time as `trap6`, never pay on purpose, and strike whenever the councils are open. The plan of the dynamic program and the bookkeeper with M = 1 win less on the other half than where they were chosen. So this one plays live:

- It reads all five councils' notes and accounts at every hand. Where a council is open, it knows what that one does with every hand; where not, that it plays the file.
- While the accounts would cover a hand but fewer than three councils are sure of it, it limps wherever it can, which our file never does. That opens them.
- V1b at 0.15 first, on sessions 0 to 199 of seed 1,318,566, in blocks of 40, and then V0 and V1 on the first 40 or more. Beside it `trap6` and `fcpa6` at five plain files on the same cards: the better of the two over all sessions is what gets subtracted.
- The bookkeeper with M = 0.5, which is as good on paper, plays V1b after that, if there is time.

## Seeds

1,318,561 to 1,318,600 (`seeds.json`, `council-planner`): the payers 1,318,561; the strikes by seat and cards 1,318,562; wide-T 1,318,563; the plans' first half 1,318,565, the second 1,318,566; 1,000 hands 1,318,567 and 1,318,568; practice and speed, never counted, 1,318,590 to 1,318,600; the rest held.
