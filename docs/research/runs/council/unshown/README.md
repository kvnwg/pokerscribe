# What nobody shows: gifts in hands without turned-up cards ($0)

**In plain words.** The council may act only while everybody still in has paid for it, and only hands whose cards were turned up count as paid. That is 6% of the hands. Somebody who calls with 45% of the hands where our file calls with 20% must have given something away even if no card is ever shown. This page asks how much, and whether it can be booked so that no cheat can fake it. **Nothing here adopts anything.**

**The plan, written on 29 December 2026 before the first counted hand** (the idea and the bars are the manager's of the same evening).

## The rule

At a player's first decision of a hand the player's cards are uniform, whatever the player is up to. For a public spot s, cards h and a move a, g(s,h,a) is what the account would book if the cards were shown: the strict gift less the gain (`engine/crates/council/src/account.rs`). A score S(s,a), fixed before the hand, may be booked in every hand if the average over h of [the largest S(s,a) - g(s,h,a) over a] is at most 0. Then nobody books more on average than they gave there. The best S for a player who does a with chance q(a) books the least that anybody with these chances can have given: the cheapest way to hand out the moves over the cards.

## Steps, sizes and stops

| Step | What | Size | Go on only if |
| --- | --- | --- | --- |
| 1. How much is there? | Every move of a player priced (400 deals a move, as in the account) with the player's own cards, shown or not (`examples/unshown.rs`): strict gift less gain, by street, first decision or later, shown or not | `formula`, `amateur`, `learned`, `gut`, open `folk`: 30 tables of five of a kind and our file, 300 hands, every one of the five counted. Our file, a stranger's file and six ways to act weak: 60 sessions beside five copies of our file | Hidden gifts before the flop, less the gains, are 8 big blinds a session or more in the mean of the five weak kinds; if not, only with a safe way to the later streets |
| 2. On paper | The table g for the spots that come up, S chosen hand by hand from the player's own past, and what it books, beside today's account | The hands of step 1, and fresh ones for the final count | The accounts hold 30% more than today's in the mean of the weak kinds, at hand 100 and at the end, and no player books more than they truly gave by two errors, the best cheat against this very book among them |
| 3. At the table | A word of the engine, off by default and in `NOT_IN_AN_EXAM`: today's council with the new book against today's council, and the same for `bold=0.19:1:agreed`; then the cheats | Sizes are written here before it starts | One booked blind costs every cheat at least one blind, with two errors |

- **File:** the lab file of [`../../fresh_eyes/MIXED.md`](../../fresh_eyes/MIXED.md) (12 minutes of training, 20 card groups), and its stranger. Small files, so the figures say how the parts compare, not what `five` would book.
- **Seeds:** `unshown-gifts`, 1,320,701 to 1,320,740; 731 to 740 practise and are never counted. Step 1: cards 1,320,701, weak players of the tuning seeds 1,316,672 (exam kinds and `gut`) and 1,317,858 (open `folk`) unless the program says otherwise. The sealed people and the held-out tables are played by nobody.
- **The unit of error is the session.** Big blinds a session of 300 hands, ± one standard error.

## Step 1: how much is there? (read 29 December 2026, 21:33 UTC)

**Enough, and nearly all of it in one place: the first decision before the flop.** Big blinds a session that one player gives, strict gifts less gains, on the lab file; [`step1.txt`](step1.txt) has every part.

| | All of it | **Never shown, before the flop** | Shown: what is booked today |
| --- | ---: | ---: | ---: |
| `formula` | 85.6 ± 3.6 | **21.1 ± 1.1** | 28.6 ± 3.2 |
| `amateur` | 67.1 ± 5.1 | **16.8 ± 1.6** | 38.5 ± 4.5 |
| `learned` | 80.0 ± 5.1 | **38.0 ± 2.1** | 15.1 ± 3.1 |
| `gut` | 205.8 ± 34.4 | **52.1 ± 5.5** | 112.8 ± 27.2 |
| Open `folk` | 140.7 ± 14.3 | **34.9 ± 3.0** | 47.9 ± 7.0 |
| **Mean of the five** | | **32.6 ± 1.4** | 48.6 ± 5.8 |
| Our own file | 0.8 ± 0.6 | 0.0 ± 0.1 | 0.8 ± 0.3 |
| The stranger's file | 20.9 ± 5.1 | 1.6 ± 0.6 | 8.7 ± 3.5 |
| Limps with every hand it can | 64.1 ± 1.6 | 50.2 ± 1.0 | 12.5 ± 1.0 |

- **The bar was 8, it is 32.6.** It passes at each kind alone.
- **It is the first decision.** Second and later ones before the flop are rare (4 to 5 in 100) and add little.
- **A strong player hardly gives there:** the stranger 1.6 against 8.7 that today's book takes for gifts. So a book of first decisions would be the more honest one with strong players.
- After the flop as much again is hidden (12 to 58), but there the cards are no longer uniform.
- **A warning:** somebody who limps with everything gives 50 there by our file's word, and today's book sees 12 of his 64. What it really costs him has to be measured in chips before step 2 may count.
