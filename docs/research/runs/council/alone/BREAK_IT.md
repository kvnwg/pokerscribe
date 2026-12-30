# Can the new rule be broken? ($0, on the lab file)

**Status, 29 December 2026, 23:40 UTC: the plans are named and worked out on paper. The two worst go to the table next.**

**Like you're five.** Our robots hand a stranger some pocket money of trust. The new rule makes every robot stingy while it thinks that other robots of ours sit around the table. We played the thief and looked for ways to get more. Counting the robots can't be cheated. But a thief who leaves and comes back with a new hat gets the pocket money again each time, and two friends who hand each other presents look very generous. The first hole closes with one small change: share the pocket money too.

The rule (`README.md` here): a hand costs the price times the square of the number of councils that may share what a player gives (`copies=2&counts=now`), with a credit of 60 blinds. **New** below is `pays=0.19&credit=60&agree=off&bluffs=agree&copies=2&counts=now`. **Today** is `pays=0.06&credit=7.5`. All figures are what the cheat takes from all of ours together, bb/100, more than from plain files in the same seats.

## The plans, on paper

The sums are those of `bold/safety/paper.py` with its rented rows and `trap-all`'s strikes (`break_it/*.py`). Two, three and four of ours were never struck, so a strike there is drawn between the measured ones: 0.206 a hand from each of five, 0.227 from one alone (today's way: 0.073 and 0.096). The weak tables' payers are those beside one of ours.

| Plan | New (upper bound) | Today (upper bound) |
| --- | ---: | ---: |
| 1. Sit down with several of ours, all evening: **five** | +5.0 (+6.5) | +13.6 (+22.3) |
| four, and a weak player | +9.4 (+12.3) | +20.6 (+32.5) |
| three, and two weak ones | +13.2 (+18.4) | +20.1 (+33.1) |
| **two, and three weak ones** | **+21.5 (+31.4)** | +16.8 (+28.8) |
| one, and four weak ones | +22.6 (+34.0) | +9.3 (+16.5) |
| 2. Make a council rule out its mates, or wait until it has | adds 0.5 at most | |
| ... if it ever worked: two, three, five of ours fooled | +43, +64, +103 | +18, +24, +36 |
| **3. Leave and come back under a new name:** five of ours, every 22 hands | **+56** | +26 (every 40) |
| two of ours, every 100 hands | **+39** | +16 (all evening) |
| 4. Two friends who pay each other, at four of ours | about +55 | about +60 |
| **5. Buy the trust before the flop**, five of ours | +7.1 (+8.8) | **+23.5 (+38.9)** |
| three (the payers sat beside five files) | +13.2 (+22.5) | |
| two (the same) | +19.8 (+36.4) | +15.3 (+26.4) |

1. **Several of ours.** The manager's sentence holds: together ours use at most 1/n of what was given. But with two of ours a hand costs 0.38 for each, 0.76 in all, and the credit alone keeps a quarter of the evening open, what the cheat books anyway at a weak table (0.07 to 0.12 a hand) and by the strikes themselves (0.12) another quarter. So two of ours together lose about as much as one alone, 11 each. That is above today's 13.6 for five, and above today's 16.8 for two. Three and more lose less than today.
2. **The count can't be cheated, as far as this shows.** Two or three of ours beside weak players of three kinds, 40 sessions of 300 hands each: a mate is ruled out in 0.0 to 2.0% of the hands, never more than 2.7% in any hundred. From hand 51 the mean of 1/m² is 0.238 to 0.261 with two (right: 0.250) and 0.107 to 0.110 with three (0.111). A mate's odds at hand 100 stand at -10 to -15 in the middle and need +2.9, so there is nothing to wait for.
3. **New names are the hole.** With five of ours the first 13 hands are open on the credit alone, and the braver way pays 1.03 a hand there. The figures give ten hands of each name to open the gate, for nothing. Who has to stay an evening gets +5.0. How often somebody can come back as a stranger is for the owner to say: on a site with checked names hardly ever, at our own test tables whenever he likes.
4. **Two friends.** The book doesn't ask who gets a present. Two who raise each other all in with anything as long as nobody else is in (56% of the hands) are booked 4.3 ± 0.2 blinds a hand between them, and it costs the two 0.65 ± 0.09 a hand, most of it blinds that anybody loses who folds. At 3.04 a hand one of them can keep all four of ours open and strike in about two hands of three. That breaks today's council just as well, because there both can strike all the time. No price stops it.
5. **Buying before the flop** is a better way to pay than any the paper knew. Its payers wait before the flop. `books:trap-all:1` weighs there too what each move will book, and is booked 1.02 blinds a hand more for 0.56 ± 0.13 that it gives up: 0.55 ± 0.12 for each booked blind (`trap6`'s bookkeeper finds only 0.11 a hand to buy). Against today's council with five of ours that pays: +23.5 and not +13.6. Against the new rule it hardly does, because a hand costs 4.75 there. These payers are the lab file's, 40 sessions, and the strikes are the real file's.
   **The dice of the book** bring nothing: with the wrong ones a booked blind costs him 0.54 ± 0.16. (`planner`'s bookkeeper, who "knows the salt", had thrown them with another function than the account, so nobody had ever known the errors of the book. That is mended. What `../planner/README.md` says of a secret salt stays true.)
6. **A table that changes** gives nothing new. If a mate sits down, the account is counted anew at four times the price and shuts. If the mates leave, a hand gets cheap, but then one council alone can lose no more than its +22.6, open all the time.
7. **Somebody who plays our own file next to one of ours** takes no chips, but makes every hand of ours four times as dear, and so takes away much of what the rule wins. Not counted.
8. **Not on paper:** the price is the same in every seat, a strike isn't, and a cheat could pay just before his best seats. That matters only where the account is short, with three of ours and more.

## The smallest mend for plan 3

**Share the credit as well (`lent=1`, built, off in every named council):** a council uses 60 blinds of credit when it surely sits alone, 30 if two of ours may be there, 12 if five. What a player really gave counts in full. `lent=2` shares it by the square: 15 and 2.4.

| bb/100 (upper bound) | Rule as it is | `lent=1` | `lent=2` | Today |
| --- | ---: | ---: | ---: | ---: |
| Five of ours, an evening | +5.0 (+6.5) | +1.5 (+2.5) | +0.8 (+1.8) | +13.6 (+22.3) |
| ... who buys before the flop | +7.1 (+8.8) | +3.7 (+4.5) | | +23.5 (+38.9) |
| ... new names, at their best | +56 | +10 | +1 | +26 |
| Three | +13.2 (+18.4) | +7.9 (+11.0) | +6.2 (+8.6) | +20.1 (+33.1) |
| ... new names | +48 | +35 | +13 | |
| Two | +21.5 (+31.4) | +15.1 (+22.1) | +11.9 (+17.4) | +16.8 (+28.8) |
| ... new names | +39 | +34 | +29 | +16 |
| One | +22.6 (+34.0) | the same | the same | +9.3 (+16.5) |

With `lent=1` every table with two of ours or more loses less than today in an evening. What it costs us is only the hands before the council knows that it is alone, about the first 50. That is measured below, not guessed.

A mend for plan 4 would be to book only what somebody gives away while we are still in the hand. It would leave 0.6 of the friends' 4.3, but also only 35 to 48% of what is booked for real weak players (formula 0.035 of 0.072 a hand, amateur 0.032 of 0.112, learned 0.039 of 0.084). That is no small mend, and it isn't proposed.

## The plan for the table (written 23:41 UTC, before any counted hand)

The lab file, live councils with their real notes, accounts and count, and a cheat who reads them after every hand (`planner --beside KIND --councils N`, `plans:trap-all:0`). `trap-all` now gives up to half a blind for a limp while the councils aren't sure of it. Everything also with plain files in our seats, on the same cards.

- **A. New names, five of ours.** 480 sessions of 30 hands, seed 1,320,708: the new rule, the new rule with `lent=1`, today's council. Read: how many of the five are open at each hand, and by the number of hands T after which the name is thrown away what the cheat takes a hand. The worst T counts.
- **B. An evening at a weak table.** 300 hands, `formula`, `amateur`, `learned` (tables 1,316,671), seed 1,320,709. `trap-all` against two and three of ours with the new rule, 24 sessions a kind; with `lent=1` 12 a kind; today's with two, 12 a kind. `trap6` against two and three with the new rule, 12 a kind.
- **How the take is read.** A hand of the difference scatters by about 13 blinds, so 24 sessions a kind leave ± 9 bb/100 in chips. The number of open councils is known far better. So the main figure is (open councils a hand) x (what an open council loses a hand), the second factor pooled over all cells of `trap-all` in B, and in A over all of A. The plain chips stand beside it.
- **It is broken** if five, three or two of ours lose more with the new rule than today's council does under the same attack. **The mend holds** if they lose less with `lent=1`.
- **C. The cost of the mend for one of ours alone** (written at 01:04 UTC, before its hands): `room`, the new rule with and without `lent=1` at `formula`, `amateur`, `learned` (tables 1,316,671), 120 sessions of 100 hands a kind, seed 1,320,713, priced 60 times. Read: priced changes, the one less the other, by session. The mend works only until the others are known, so a longer evening adds nothing to its cost.
- **Changed at 00:15 UTC on 30 December, after A's first cell and before any hand of the rest.** The cheat of A opens the gate as fast as the paper thinks (3.2 of five open in the mean of the first 17 hands), but an open council loses only 0.03 ± 0.06 a hand to him, and in the paper 0.21: his own strong hands teach the councils who he is. The paper's strikes hit councils who had only seen somebody weak. So A's other cells aren't played, and a cheat who does it right takes over everywhere: `fakes:trap-all:small:1` acts weak in every hand until the councils are open, and then strikes. A: 320 sessions of 30 hands, seed 1,320,711, the new rule, `lent=1`, today's. B as written, with him in place of `plans:trap-all:0`, and `trap6` the same way against two only. What an open council loses is read on the hands in which one was open.
- **Shortened at 01:04 UTC for time, before those hands:** `lent=1` with two of ours 6 sessions a kind and with three none (the paper has it), today's with two and `trap6` 8 a kind.
- **D. The three figures read the same way** (written at 02:05 UTC, after A to C were read and before its hands). The cheat of B wasted chips: he went on acting weak also while the councils were sure of him and only his account was short (58 ± 16 blinds an evening beside two of ours). The one of D acts weak only until most councils are sure. The new rule against `fakes:trap-all:small:1`, seed 1,320,714, 300 hands: one and two of ours beside the three weak kinds, 24 sessions a kind, and five of ours, 40 sessions. Read as B, each cell's own strike and the pooled one, and the chips.
- No stops: every size is fixed. Practice was 1,320,736 and 737 (four sessions, and sixteen of 40 hands).

## What was counted for the paper (written before it was counted)

1. **Do two or three of ours go on counting each other?** `warm --councils 2` and `--councils 3` with the new form, the other seats (the cheat's too) weak players of the exam's three kinds, tables 1,316,671, seed 1,320,705, 40 sessions of 300 hands a kind and a number of councils, no stop. Read: the share of (council, mate) pairs in which the mate is ruled out (odds of 19 and more), after 50, 100, 200 and 300 hands and in the mean of all hands; and how many councils each of ours counts.
2. **What do two friends book who pay each other?** `pair`, beside four plain files, seed 1,320,706, 20 sessions of 100 hands, both ways of paying.
3. **What does it bring to know the book's own dice?** Added at 22:58 UTC, after the fault had turned up. Five plain files, seed 1,320,707, 40 sessions of 300 hands: `trap-all` and `books:trap-all:0.5`, `:1`, `:2`, with the right salt and with a wrong one (`--guess 7`). Read: what one booked blind costs him, both ways. (A time limit stopped the runs after the right salt. Of the wrong one only `:1` was played.)
4. **What would the mend against two friends cost?** `pair --beside`, the three kinds, tables 1,316,671, seed 1,320,706, 40 sessions of 100 hands: what is booked for a weak player, and what would be left if a council booked only gifts from the time when it was still in the hand itself.

Practice that doesn't count: seeds 1,320,733 to 735.
