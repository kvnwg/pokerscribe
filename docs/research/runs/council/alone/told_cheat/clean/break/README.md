# Break the clean purse: can somebody who knows all of it fill it for less than it is worth?

**Status, 30 December 2026, 14:46 UTC: STOPPED, its target is gone.** `claude/mixed-pots-1` found at 14:42 UTC (commit 719afb91f) that no purse can tell a cheat from a weak player, so the clean purse is dropped. The next question is [`../../quiet/README.md`](../../quiet/README.md).

What the paper had said by then, 24 evenings beside each of two lab strangers, chosen on one half and counted on the other; what the best cheat with one chair keeps above B untold, g 0.076 (upper 0.115), limit 5:

| | beside the small file | beside the second file |
|---|---:|---:|
| As ordered (his gifts after our fold count, and all in uncharged hands), credit 5, price 0.12 | +5.7 (+8.7): breaks | +5.4 (+8.3): breaks |
| The same, credit 30, price 0.19 | +5.9 (+8.9): breaks | +5.8 (+8.8): breaks |
| As built (only gifts to us while we play the file), credit 10, price 0.12 | +4.8 (+7.4) | +4.4 (+6.8) |
| As built, credit 20, price 0.12 | +5.8 (+8.9): breaks | +5.5 (+8.5): breaks |
| As built, credit 10, price 0.19 | +3.6 (+5.7) | +3.2 (+5.1) |
| As built, credit 10, price 0.19, and only if we are there at the showdown | (without credit +1.2) | (without credit +1.0) |

- **A booked blind costs him 0.1 to 0.3 of a real one** if he takes only the cheap ones (his own sums), 0.5 when he takes three times as many, 0.7 to 0.75 above that. The limit was 0.4 to 0.6, so there are always cheap ones to be had.
- **`debts` closes nothing** (0.0 to 0.2 less): he plays for the bookings, so there is no bad luck to forget. What helps is a higher price, a small credit, and counting only hands in which we are there at the showdown: before the flop he makes "gifts to us" while we haven't acted yet, and then we fold.
- Two chairs of one owner: one all in before the flop against the other, before our turn, books up to 40 to 50 blinds for nothing, enough for a whole evening at any price of the grid. Today's account has the same hole.
- Not done: the salt unknown, his own file, the built word played live.

**Like you're five:** our bot may be told "you sit alone, be brave". Then it plays wild against somebody only as long as that person has given us presents. A cheat wants us to be wild, because he knows how to win from it.
The new rule says: what he does while we are wild doesn't count as a present, only what he gives when we are out of the hand or not wild. So: can he make cheap presents there, and get more back than they cost him?

## The sum

An open hand is worth g to him: 0.076 blinds for the clever cheat (upper 0.115). It costs PRICE from the clean account. In the hands that aren't charged ("shut") every move of his that is shown is booked, in the charged ones ("open") only his moves after our chair has folded.
Both kinds of booking cost him something: what he wins less from the strangers than he would with his best play. What he keeps of an evening is

`g x (open hands) - (what his presents cost him)`, in blinds, and a third of it is bb/100 in an evening of 300 hands.

He chooses, hand by hand, how much a booked blind is worth to him, by what stands on his account and how many hands are left. That choice is worked out backwards from the evening's last hand, so it is the best there is among the ways of play that were measured.

## The rule

1. **The purse breaks** if the best cheat with one chair keeps more than **5 bb/100** above what our best bot B gives him untold, by the middle figure (g 0.076). The upper g is said beside it and decides nothing.
2. The best cheat is chosen on one half of the evenings and counted on the other half, then the halves are swapped; so luck in choosing isn't called skill.
3. First on paper with plain files (the first word), then on the built word with live councils (the answer). If the two don't agree, the played one counts.
4. If it breaks, the page says which change closes it: `debts`, a higher price, a cap on what one hand may book, or another one, each by the same sum.
5. Two chairs of one owner: only how big the hole is. It decides nothing, because today's account has it too.

## The ways to try

| | What he does | How it is measured |
|---|---|---|
| 1 | Presents after our fold: moves against the strangers that our file's play-outs call bad and that cost him little there | `fill open:trap-all:M`, a booked blind being worth M blinds to him, M 0, 0.3, 0.6, 1, 1.5 |
| 2 | Presents in uncharged hands: the same with every move, and he goes to the showdown only with the hands that book well | `fill shut:trap-all:M`, the same M |
| 3 | An empty account forgets what is taken off it: he plays his best and lets luck fill it | `floor`: at zero only the sum above zero counts |
| 4 | He knows the salt, so he knows the errors of the 400 play-outs; or he doesn't; or he hasn't got our file | with and without `--guess`, `--his` |
| 5 | Hovering: the account just over and just under the price; hands that are open and yet not charged; the first hands of a name | reading the built code, then playing it |
| 6 | New names, with and without credit | in the sum |
| 7 | Two chairs of one owner, one gives the other its chips once we are out | the size, by hand |

## Cards

Seeds 1,321,661 to 1,321,700 are this page's (`players/seeds.rs`). 1,321,661: the paper evenings, the same cards for every way of play, evenings 0 to 19 beside four of the lab's small file, 1,000 to 1,019 beside four of its second file. 1,321,662: more of them, if the first are too few.
1,321,663 to 1,321,669: the built word. 1,321,691 to 1,321,700: practice, never counted.

## What it can't say

The lab's files are small and its strangers weak: `trap-all` wins far more from them than from the exam's. What he gives up by his own sums is said beside what he really won less. g is the figure of `../README.md`'s own evenings with a live council, not of this page, until the built word is played.
