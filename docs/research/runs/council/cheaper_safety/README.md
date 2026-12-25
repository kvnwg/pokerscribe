# Can the council be kept safe at a lower cost? ($0, on the lab file)

**Status, 25 December 2026, 21:30 UTC: first table, on paper; more hands are being played.** It adopts nothing and changes no gate.

**In short (first table, 20 sessions a kind):**

- **One change looks worth building, and it isn't one of the four on the list.** The price stays, but what a player was charged early in a session is counted again
  as soon as we know who else at the table is no council. On paper **+4.3 ± 1.4 bb/100** over the flat price at the first bar and **+4.6 ± 1.3** at the
  second, in the plain mean of the five weak kinds, at exactly the same price and the same bound against five councils.
- **Charging only hands in which the council could act (B), or only changed moves (C): no.** 12 to 14 and 10 to 12 bb/100 behind. The reason is the one
  principle: an attacker has *more* idle hands than a weak player, not fewer.
- **A price by seat or street (A, D): the data can't tell.** No class stands out; the errors are half as big as the figures.
- **The bill (E): right on average, far too loud.** Not finished; see below.

## Like you're five

Our bot may play a trick only on somebody who has paid for it. At the start of an evening it doesn't know who the other four players are. They could all be its
own brothers, and then the same trickster would be robbing five of us at once. So it asks for the fivefold price. After ten minutes it knows: these four are
no brothers. From then on it asks for the single price. But it never gives back what it took too much in the first ten minutes. The new rule gives it back. A real
trickster among five brothers gets nothing back, because there the others really are brothers.

## The first table

V2's words, 20 sessions of 300 hands a kind, the same hands for every rule. "Open" is the share of the hands left in which the council may act, of those in which it could without a
price. The five kinds: formula, amateur, learned, gut, folk. Without any price they are worth +54.5, +16.7, +21.8, +94.6 and +32.8 (mean +44.1 ± 4.4).

**As safe as today's bot (V0 at 0.06):**

| Rule of charging | Price | Open, by kind | bb/100, by kind | Mean | Less the flat price |
| --- | --- | --- | --- | --- | --- |
| Flat, as now (credit 5) | 0.127 | 37, 35, 30, 55, 45% | 32.7, 7.2, 8.2, 67.7, 24.1 | +28.0 ± 3.8 | |
| **Flat, counted by who can still be a council (F)** | 0.127 | 49, 42, 57, 59, 52% | 42.8, 8.5, 11.8, 74.0, 24.2 | **+32.3 ± 3.8** | **+4.3 ± 1.4** |
| The same with credit 7.5 | 0.135 | 51, 44, 59, 61, 53% | 45.5, 8.7, 12.5, 75.5, 24.3 | +33.3 ± 3.7 | +5.3 ± 1.4 |
| Flat, with debts | 0.107 | 35, 25, 26, 42, 28% | 31.4, 5.9, 6.3, 63.2, 10.4 | +23.4 ± 3.5 | -4.6 ± 1.4 |
| B: only hands in which it could act | 8.7 | 6, 6, 8, 15, 7% | 12.3, 1.1, 1.7, 28.1, 2.9 | +9.2 ± 2.2 | about -19 |
| C: only changed moves | 15.3 | 8, 8, 12, 21, 9% | 8.0, 2.1, 3.3, 39.9, 5.7 | +11.8 ± 2.4 | about -16 |

**As safe as V2 at 0.19 (the planner's "under +5"):**

| Rule of charging | Price | Open, by kind | bb/100, by kind | Mean | Less the flat price |
| --- | --- | --- | --- | --- | --- |
| Flat, as now (credit 5) | 0.190 | 25, 26, 21, 49, 35% | 27.0, 4.1, 6.2, 65.7, 18.5 | +24.3 ± 3.6 | |
| **Counted by who can still be a council (F)** | 0.190 | 36, 32, 48, 53, 43% | 36.6, 7.7, 7.9, 73.4, 19.0 | **+28.9 ± 3.7** | **+4.6 ± 1.3** |
| The same with credit 7.5 | 0.211 | 37, 32, 49, 53, 43% | 35.6, 8.0, 8.1, 73.7, 18.7 | +28.8 ± 3.6 | +4.5 ± 1.3 |

With today's words (V0) F brings less, because the council changes a third as many moves: +1.2 ± 0.5 and +2.0 ± 0.6.

**The rule F.** For each player we keep two numbers: what the player gave (credit and gifts) and how many blinds of price we have used, *not* multiplied. The council is
open if `given - m x used >= m x price`, where m is the number of players who can still be councils **now** (us included). Today the multiplied charge is taken off for good,
with the m of that hour. Why it is as safe: if n of us really sit there, each of the n thinks m is at least n, so together we have used at most `given`, and that is all the flat
price ever promised. If m goes up again, the account goes down again. Against five councils m is 5 all the time and nothing changes, to the hand.

**What I believe:** B and C are finished. F costs nothing at five councils. **What I don't believe yet:** the size (+4.3 is 3.1 of its errors, 20 sessions a kind, and I looked at several rules);
that m never falls among real councils (being counted: how sure councils are of each other after 5 to 40 hands); and what an attacker wins from *one* of ours among weak players, where F and today's rule both ask for the single price (to be measured next).

**Pots with two or more players in are the big prize and the open question.** They are worth more than half of all we win at the weak tables (formula 27.8 of 53, gut 74.2 of 93), and against five councils
they never happen: only one of us can be alone with the attacker. If they were free, F would be +10.5 ± 2.4 over the flat price. But two attackers who play together could
use that. They are being played now.

## The bill so far

| | trap6 | fcpa6 |
| --- | --- | --- |
| What an open hand really wins more than against five plain files, same cards | +0.88 ± 0.17 | +0.64 ± 0.14 |
| The raw bills say | +0.78 ± 0.16 | +0.02 ± 0.26 |
| Hands with a bill | 27% | 28% |
| How much one bill jumps (its standard deviation) | 20 blinds | 30 blinds |

- 4,800 open hands each. **Taking a guess out doesn't calm it, and it can blow up:** one bill came out at -12,593 blinds, where the council's own chance of the course was tiny. It needs a cap.
- **The overshoot is the whole trouble.** A council that shuts as soon as the bills have used up the credit stands 18 to 24 blinds below zero by then, in 69 to 83% of the sessions. On paper five councils
  with a credit of only 1 to 5 still lose +11 to +15 bb/100 (upper bound +19 to +24).
- Next: the curve over a reserve of 0 to 40 blinds, on both sides.

**The question.** Is there a way of charging that is just as safe against somebody who plans a whole session around our council, and leaves more hands open at weak tables than the flat price a hand does?

**The one principle.** Only a ratio counts: what an attacker wins for each blind charged, against what we win from weak players for each blind charged. A rule that charges both less in the same proportion gains nothing.

## The plan, written before any figure

**What is measured,** hand by hand and council by council, on both sides:

1. **Attackers:** `trap6`, `fcpa6`, `off6` and wide-T, each against five councils whose notes say "not like us" (somebody acted weak before, as in `../room_safety/`), and against five plain files on the same cards.
2. **Weak players:** the five kinds, with the related models sitting out (`formula` without G, `amateur` without R, `learned` without T and D, `gut` and `folk` with all). The council plays there **without any price**, only with its notes and its gate, so that every rule of charging can be worked out afterwards on the same hands.
3. **For every hand:** the charge of the flat price; whether everybody still in was covered at one of our decisions, so that the council could act; the moves it changed, with seat, street, kind, size, pot and who was still in; what each change was worth, played out against the very players; and **the bill**, below.

**The rules of charging that are compared:**

| | Rule | Charged |
| --- | --- | --- |
| A | The flat price, as now | Everybody whom the council is open against, every hand |
| B | Only hands in which the council could act | Who was still in then |
| C | Only changed moves | Who was still in then |
| D | A price by class: seat, number of players, street, kind of change, size of the pot | As B or C |
| **E** | **A bill afterwards** | What our being open has really won for this player in this hand, estimated without bias |

**The bill (idea 4).** The players never see our cards. So for one and the same course of a hand we can ask of all the cards we could have held: how likely was this course with the council, how likely with the plain file, and what would the player have won? Call the first two `c(h)` and `f(h)`, and the win `u(h)`. Then

> bill = sum over our hands h of (c(h) - f(h)) x u(h), divided by the sum of c(h)

is on average exactly what the player wins more because our council played and not our file, whoever the player is and whatever they know. It needs no model of the player and no cards but those shown at the end. **If the council wins from a player, the bill is below 0 and pays into the account.** An attacker can't have that.
Its weak points, to be measured: how much it jumps, and lines that the file plays and the council never does (there it knows nothing).

**Equal safety** means: the planner's upper bound (`../planner/read.py` on `claude/outside-base-1`) is not above today's council's at 0.06, which is +10.9 bb/100. A second column asks for under +5.

**The bar for a second step:** a rule promises at least +3 bb/100 over the flat price at equal safety, in the plain mean of the five kinds. Otherwise this page ends with a "no".

## Step 2: the plan (written 25 December, 21:45 UTC, before a hand of it was played)

**The question.** Does an account that counts by who can still be a council win more at weak tables than the flat price, live and on fresh cards, at the same safety?

**Three councils,** all with V2's words (`salt=1&home=seat&agree=off&bluffs=agree&credit=5`, `pays=0.13`: as safe as today's bot by `../planner/EQUAL_SAFETY.md` and by my own sums), related models
sitting out, on the lab file:

| | Added words | What they do |
| --- | --- | --- |
| V2 | | The flat price, as now |
| F | `counts=now` | What was used on a player counts by who can still be a council now |
| G | `counts=now&own=X` | The same, and once **everybody else is surely no council**, a player's own account need only cover the part X of what is used on them. The rest may come from what the other players gave and we haven't used |

**Why G.** At a table of weak players four of five accounts run empty while the fifth overflows. Nobody loses by moving it, as long as we are the only council there: all we spend is still covered by what the table gave. Against five councils G
is F, and F is V2. **The one who gains by G is an attacker who sits with one of ours among weak players: they pay for him.** That is why X isn't chosen for the weak tables, but by this:

> X is the smallest of 0, 0.25, 0.5 and 0.75 with which such an attacker's upper bound isn't above today's bot's at five councils (+12.5 bb/100 by this study's payers). The strike comes from `among` (one of ours,
> four weak players, `trap6`), four kinds together, 32 tables a kind: the mean of what it really wins more on the same cards and what the raw bills say (`read.py own`). If none of them does it, G isn't played.

**The rule.** 80 sessions of 300 hands at each of the five kinds, cards 1,318,861 to 1,318,865, the same for all three, and players whom no study has met (sessions 400 to 479 of the tuning seeds). `step2.sh`. Read once. **G passes (F, if there is no G) if it is ahead of V2 by 2.5 errors in the plain mean of the five kinds and
behind at no kind by 2.5 errors.** F against V2 is told beside it and decides nothing if there is a G.

**Before that:** every old name plays the same hands (the council's whole test set, and a run of old names before and after the change). **At five councils:** the planner's attacker plays live councils of all three kinds on the same cards
(1,318,866); the hands in which F or G does anything else than V2 are counted. There should be next to none; they come from councils that take each other for strangers for a while.

**Order, decided at 21:55 UTC after the first of the four kinds (`formula`):** V2 and F are played first. There a strike at one of ours was worth +0.196 ± 0.056 a hand, more than a fifth of what five of ours give (0.12 to 0.18), so G will probably fall by its own rule.
If the four kinds together allow an X after all, G is played afterwards on the same cards. The rule for passing doesn't change.

**Added at 22:10 UTC, still before the first hand** (the manager's wish): today's bot (V0, `pays=0.06&credit=7.5`) plays the same cards. What F wins more than today's bot is told beside the result, the amateurs in a line of their own, because the exam lets no kind fall
behind. It doesn't change the rule for passing.

**Added at 22:15 UTC, before the first hand was finished:** what counts is `priced` (a pot over 60 blinds counts at what all possible later cards give on average), as in the earlier tests of councils; the chips stand below it.
`python read.py tables` reads it, tried on made-up rows.

**What it can't tell:** the lab file isn't our best file, and passing adopts nothing.

## Seeds

`cheaper-safety`, 1,318,841 to 1,318,880 (`docs/research/seeds.json`): acting weak 1,318,841, the strikes 1,318,842, the payers 1,318,843, one of ours among weak players 1,318,844 (acting weak there 1,318,845), two of ours at a weak table 1,318,846, the weak tables' cards 1,318,851 to 1,318,855 (formula, amateur, learned, gut, folk); the second step 1,318,861 to 1,318,865 (weak tables) and 1,318,866 (five councils), held 1,318,867 and 1,318,868; practice, never counted, 1,318,879 and 1,318,880.
Weak players: 1,316,671 of the exam's tuning range and the folk's open tables 1,317,849, as in `../planner/`; who acts weak acts like 1,316,627.
