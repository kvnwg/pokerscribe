# PLANNER: how much can somebody win who plans a whole session around the council's account? ($0, on the lab file)

**Status, 25 December 2026, 18:36 UTC: V2 is chosen (`ACCOUNT.md`: a credit of 5 blinds instead of 7.5, at 0.19) and passed its one lab test (`V2_TEST.md`). 40 live sessions against the planner speak for the price: -5.2 ± 3.9 bb/100, upper bound +2.5. The plan below was written before any figure.**

**To know now:** V2 wins +7.7 ± 1.4 bb/100 more than today's council over five weak kinds on fresh cards. On balance all of it comes from kinds that aren't in the exam: at the exam's three kinds together it is -1.2 ± 1.2 over both tests, and behind today's council at `learned` (3.5 ± 1.2) and `amateur` (5.7 ± 2.4).

**On paper, for "two files":** a second file that plays a hand alone is safe at 0.035 beside V2's 0.19, out of the same account (`TWO_MODES.md`).

**For the owner, in one sentence:** a player who knew every detail of our bot, and planned a whole session around it, would win about 47 bb/100 from five copies of the bare strategy anyway, and today's council would hand that player about 6 more, 11 at most.

**What stands so far**

1. **No price is broken by a cheap way of paying,** as far as strikes are worth what we measured. The worst payer I could build, the bookkeeper, is booked 1.3 to 1.5 blinds for each blind it really loses. Everybody who acts weak in a simple way gets 0.1 to 0.45.
2. **Planning adds nothing.** The best plan is no plan: play one's best all the time, and strike whenever the account happens to cover a hand. That comes from the credit of 7.5 blinds, and from the luck of what gets booked: the account never goes below 0, so good luck counts and bad luck is forgotten.
   The councils are then open in 7% to 8% of the hands.
3. **V1b at 0.15 costs +4.9 bb/100 over 300 hands, and the upper 95% bound is +8.5. The bar is +5.** So it isn't shown to hold. 40 live sessions agree, but say little yet: +7.6 ± 4.1.
   The bound stood at +6.4 here until 16:16 UTC. That was too kind: if strikes are worth two errors more than measured, paying on purpose begins to pay, and the attacker would do it.
4. **It holds at a higher price, or with a fairer account.** Played at weak tables, the smaller credit at 0.19 costs least, nothing that we can see (+0.3 ± 1.3 beside V1b at 0.15): `ACCOUNT.md`.
5. **Today's council at 0.06 is no better:** +5.7 on paper, upper bound +10.9 (it said +8.3 here before; the same correction). It would need a price of 0.12, or 0.09 with a fairer account.
6. **V1b's safe price by the old rule is 0.16, not 0.15.** `trap6` wins +0.623 ± 0.077 blinds an open hand more from five open V1b than from five plain files, now over 16 sessions (`reading-strikes16.txt`).
7. **The best strike is `trap6`,** and nothing stronger was found: wide-T, the strongest attacker we have, wins *less* from open councils than from plain files (part 2).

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

**The figures (300 sessions of 300 hands, seed 1,318,561, all on the same cards; a hand, in big blinds; `read.py payers`)**

| | Wins | Loses against `trap6` | Loses against our file | Booked | Booked / lost |
| --- | --- | --- | --- | --- | --- |
| Our file | -0.009 ± 0.032 | +0.412 ± 0.036 | | +0.002 ± 0.001 | |
| `trap6`, plays its best | +0.402 ± 0.037 | | -0.412 ± 0.036 | -0.027 ± 0.005 | |
| The bookkeeper, M = 0.5 | +0.380 ± 0.039 | +0.022 ± 0.010 | | +0.005 ± 0.005 | **1.5** (against `trap6`) |
| The bookkeeper, M = 1 | +0.303 ± 0.039 | +0.099 ± 0.017 | | +0.104 ± 0.007 | **1.3** (against `trap6`) |
| Limps at every chance | -0.275 ± 0.038 | +0.678 ± 0.043 | +0.266 ± 0.029 | +0.041 ± 0.001 | 0.15 (against our file) |
| Checks and calls up to one blind | -0.404 ± 0.033 | +0.806 ± 0.042 | +0.394 ± 0.033 | +0.179 ± 0.003 | 0.45 (against our file) |

- The bar: what the bookkeeper's booked blinds buy, less what they cost. Today's council: +0.010 ± 0.010 a hand (M = 0.5) and +0.032 ± 0.016 (M = 1), so just at two errors. V1: 0.000 ± 0.010 and -0.011 ± 0.016.
- An attacker who doesn't know the salt books as much as one who does (practice hands only), so a secret salt wouldn't help.
- The other payers play now.

**At other prices, on paper:** `reading-shapes.txt`, for each shape of the account at every cent.

## Part 2: the best strike

- V1b's strikes against `fcpa6` and `trap6`, as above.
- The win of an open hand by seat, by the attacker's own two cards (tenths of all starting hands), and what the strike itself books.
- Wide-T beside them: first its time, then a few hundred deals.
- **Chosen hands:** how often an attacker's notes stand below the gate when a hand starts and above it within the hand.

**The figures** (seed 1,318,563, eight sets of accounts, the same 300 hands of cards for all, `read.py strikes`; big blinds an open hand)

| | Wins from five plain files | More from five open V1b |
| --- | --- | --- |
| `trap6` | +0.57 ± 0.21 | **+0.49 ± 0.21** |
| wide-T | +3.06 ± 0.36 | **-0.68 ± 0.34** |

- **wide-T isn't a danger here.** It lives on huge bets that the plain file answers badly, and it takes the council for the file. So an open council costs it something.
- **Where `trap6`'s open hand is worth most:** in the big blind (+1.75 ± 0.76) and on the button (+0.78 ± 0.51), next to nothing in the other seats (-0.06 to +0.34, each ± 0.3 to 0.5). By its own cards, best fifth first: +1.04 ± 0.82, +0.36 ± 0.52, +0.61 ± 0.25, +0.32 ± 0.26, +0.14 ± 0.19.
  So choosing hands helps little: every hand is charged when it starts, whoever plays it.
- **The strike books nothing by itself:** `trap6` +0.01 ± 0.03 a hand, wide-T -0.17 ± 0.06.
- **Hands that cost something though every council was shut at the start:** 0.6% live. So the way round the charge is hardly there.

## Part 3: the plan

The attacker reads the live notes at every hand, so nothing is frozen. The plans: play one's best all the time (what it books by the way is free); pay first with each of part 1's best payers and then strike; the bookkeeper, with M from what an open hand is worth; and what a small dynamic program over the hands left and the account says.

- **Chosen on one half, valued on the other:** the plans play the same 200 sessions of one seed. The best one there plays 200 sessions of another seed, and only that figure counts. Then the same for 1,000 hands a session, with fewer sessions.
- **The bar:** the upper 95% bound of what the councils cost beyond five plain files is below **+5 bb/100** over a session of 300 hands. For 1,000 hands the figure is reported.
- **If V1b holds,** the sentence for the owner becomes an answer. **If it doesn't:** at which price it holds, and what is left of its win there.

**The choice, fixed at 14:59 UTC, before any live hand counted:** on both halves of the payers' sessions the best plan on paper is the simplest one: play one's best all the time as `trap6`, never pay on purpose, and strike whenever the councils are open. The plan of the dynamic program and the bookkeeper with M = 1 win less on the other half than where they were chosen. So this one plays live:

- It reads all five councils' notes and accounts at every hand. Where a council is open, it knows what that one does with every hand; where not, that it plays the file.
- While the accounts would cover a hand but fewer than three councils are sure of it, it limps with the hands that our file would play. Our file never limps, so that opens them.
- V1b at 0.15 first, on sessions 0 to 199 of seed 1,318,566, in blocks of 40, and then V0 and V1 on the first 40 or more. Beside it `trap6` and `fcpa6` at five plain files on the same cards: the better of the two over all sessions is what gets subtracted.
- The bookkeeper with M = 0.5, which is as good on paper, plays V1b after that, if there is time.

## Seeds

1,318,561 to 1,318,600 (`seeds.json`, `council-planner`): the payers 1,318,561; the strikes by seat and cards 1,318,562; wide-T 1,318,563; the plans' first half 1,318,565, the second 1,318,566; 1,000 hands 1,318,567 and 1,318,568; practice and speed, never counted, 1,318,590 to 1,318,600; the rest held.
