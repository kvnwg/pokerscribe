# Can the council be kept safe at a lower cost? ($0, on the lab file)

**Answer, 26 December 2026, 00:05 UTC: no, not by enough to show.** Two rules that keep an attacker under the same bound as the flat price were built and played against it on fresh cards, 400 sessions each. **The better one (G) is ahead by +3.0 ± 1.6 bb/100, that is 1.9 errors where 2.5 were asked. The simpler one (F) by +1.4 ± 1.3, 1.1 errors.** Neither passes, so the flat price stays. This page adopts nothing and changes no gate.

**In short:**

- **F** (`counts=now`): the price stays, but what a player was charged early in a session is counted again as soon as we know who else at the table is no council. Paper said +2.6 ± 1.1, fresh cards say +1.4 ± 1.3.
- **G** (`counts=now&own=0.75`): F, and once everybody else is surely no council, the table's other gifts may pay a quarter of a player's price. Paper said +3.9 ± 1.3, fresh cards say +3.0 ± 1.6.
- **What they are really worth, this can't tell.** For G anything from 0 to +6 fits, for F from -1 to +4. Neither is clearly behind at any kind. If somebody wants G: it needs a new test on fresh cards, about 250 sessions a kind for a true +3 (four times out of five). G's safety margin is thin (see "Rule G").
- **The bigger fact is what it stood beside.** V2's words at a flat price as safe as today's bot win **+9.5 ± 1.9 bb/100 more than today's bot** in the mean of the five kinds (F +10.9 ± 2.0, G +12.5 ± 1.9), but **they are behind at the amateurs: -6.7 ± 3.2** (F -4.9 ± 3.7, G -3.9 ± 3.5). How to charge doesn't repair that.
- **Charging only hands in which the council could act (B), or only changed moves (C): no.** About 19 and 16 bb/100 behind on paper. An attacker has *more* idle hands than a weak player, not fewer.
- **A price by seat or street (A, D): the data can't tell.** No class stands out; the errors are half as big as the figures.
- **A cheaper ticket for pots with several players in: no.** Cheap enough to pay, it isn't safe; safe, it brings nothing.
- **The bill afterwards (E): no.** Right on average, far too loud. Calmed by a reserve, it shuts the council nearly always.
- **By the way:** with F a smaller credit costs little on paper, and the credit is what somebody with ever new names lives on.

**An earlier version of this page said that F is worth +4.3 on paper. That was wrong:** the sum forgave accounts that had been miscounted, and an attacker could have used that. The rule as built doesn't forgive.

## Like you're five

Our bot may play a trick only on somebody who has paid for it. At the start of an evening it doesn't know who the other four players are. They could all be its
own brothers, and then the same trickster would be robbing five of us at once. So it asks for the fivefold price. After ten minutes it knows: these four are
no brothers. From then on it asks for the single price. But it never gives back what it took too much in the first ten minutes. The new rule gives it back. A real
trickster among five brothers gets nothing back, because there the others really are brothers.

We tried it at 400 tables. It helped a little, but so little that it could have been luck. So we leave things as they are.

**The question.** Is there a way of charging that is just as safe against somebody who plans a whole session around our council, and leaves more hands open at weak tables than the flat price a hand does?

**The one principle.** Only a ratio counts: what an attacker wins for each blind charged, against what we win from weak players for each blind charged. A rule that charges both less in the same proportion gains nothing.

## The first table

V2's words, 20 sessions of 300 hands a kind, the same hands for every rule. "Open" is the share of the hands left in which the council may act, of those in which it could without a
price. The five kinds: formula, amateur, learned, gut, folk. Without any price they are worth +54.5, +16.7, +21.8, +94.6 and +32.8 (mean +44.1 ± 4.4).

**As safe as today's bot (V0 at 0.06):**

| Rule of charging | Price | Open, by kind | bb/100, by kind | Mean | Less the flat price |
| --- | --- | --- | --- | --- | --- |
| Flat, as now (credit 5) | 0.127 | 37, 35, 30, 55, 45% | 32.7, 7.2, 8.2, 67.7, 24.1 | +28.0 ± 3.8 | |
| **Counted by who can still be a council (F)** | 0.127 | 46, 40, 45, 59, 51% | 39.9, 8.9, 8.8, 74.0, 24.1 | **+31.1 ± 3.7** | **+3.1 ± 1.1** |
| Flat with credit 7.5 | 0.135 | | 34.5, 7.8, 8.9, 71.2, 24.5 | +29.4 ± 3.7 | +1.4 ± 0.5 |
| F with credit 7.5 | 0.135 | | 42.6, 9.8, 9.4, 75.5, 24.4 | +32.3 ± 3.7 | +4.3 ± 1.2 |
| Flat, with debts | 0.107 | 35, 25, 26, 42, 28% | 31.4, 5.9, 6.3, 63.2, 10.4 | +23.4 ± 3.5 | -4.6 ± 1.4 |
| B: only hands in which it could act (with debts) | 8.7 | 6, 6, 8, 15, 7% | 12.3, 1.1, 1.7, 28.1, 2.9 | +9.2 ± 2.2 | about -19 |
| C: only changed moves (with debts) | 15.3 | 8, 8, 12, 21, 9% | 8.0, 2.1, 3.3, 39.9, 5.7 | +11.8 ± 2.4 | about -16 |

**As safe as V2 at 0.19 (the planner's "under +5"):**

| Rule of charging | Price | bb/100, by kind | Mean | Less the flat price |
| --- | --- | --- | --- | --- |
| Flat, as now (credit 5) | 0.190 | 27.0, 4.1, 6.2, 65.7, 18.5 | +24.3 ± 3.6 | |
| **F** | 0.190 | 32.2, 7.5, 6.7, 72.3, 19.1 | **+27.6 ± 3.7** | **+3.3 ± 0.9** |
| Flat with credit 7.5 | 0.211 | 28.4, 5.0, 5.6, 66.2, 16.4 | +24.3 ± 3.6 | 0.0 ± 0.4 |
| F with credit 7.5 | 0.211 | 30.3, 7.7, 6.6, 73.3, 18.4 | +27.3 ± 3.6 | +2.9 ± 0.9 |

With today's words (V0) F brings less, because that council changes a third as many moves: +1.2 ± 0.5 at 0.06 and +1.3 ± 0.5 at 0.105, where V0 is as safe as V2 at 0.19.

## The rule F, and why it is as safe

For each player we keep two numbers: what the player gave (credit and gifts), and how many blinds of price we have used, *not* multiplied. The council is open if

> given - m x used >= m x price

where m is the number of players who can still be councils **now**, us included. Today the multiplied charge is taken off for good, with the m of that hour.

**The proof.** If n of us really sit there, each of the n thinks m is at least n. So each has used at most a part 1/n of what was given, and together we have used at most all of it. That is all the flat price ever promised. Against five councils m is 5 all the time and nothing changes, to the hand.
If m goes up again, the account goes down again, below 0 if need be, and only new gifts lift it. A second file's price is counted alike: one account, two prices, one count.

**What could break it: a council that takes another council for a stranger.** Then m is too small. With today's rule that costs from that hour on, with F it also gives back what was taken before. How often it happens (V2's words, `strikes/odds_pairV2.jsonl`): 1.3% of the pairs after 5 hands of an attack, 2.0%
after 10, 2.5% after 20, 2.4% after 40, 80 tables. With a second file `../two_files/` found 0 of 320 without one or with a mild one, and 2 of 80 with a strong one. What it does to somebody who plans a session against five of us (`lost.py`; upper bound in brackets, V2 at 0.13):

| | Flat price | F |
| --- | --- | --- |
| Nobody is ever lost | +5.8 (+12.1) | +5.8 (+12.1) |
| As measured to hand 40, and then for good | +6.0 (+12.3) | +6.0 (+12.4) |
| 2.5% of the pairs lost from hand 20 to the end | +6.1 (+12.4) | +6.1 (+12.5) |
| 10% of the pairs | +6.9 (+13.3) | +7.1 (+13.6) |
| 2.5% of all looks wrong, in stretches of 10 hands | +6.3 (+12.6) | +7.0 (+13.4) |
| 5% of all looks wrong, in stretches of 10 hands | +6.4 (+12.7) | +7.2 (+13.7) |

**So it costs 0 to 0.1 as measured, and at most 1 bb/100 at twice the measured rate in the worst shape.** A surer line for giving back than for playing isn't needed. The live run at five councils that was to check it once more wasn't played (step 2).

## Somebody who sits with one of ours among weak players

There only one of us is robbed, so the price is the single one, today as well. **But F gives this person the early hands at the single price too, so it helps them.** Measured with `trap6`, one council and four weak players, 32 tables of 300 hands a kind, the same cards against a plain file:

| An open hand is worth, V2's words | Really | By the bills |
| --- | --- | --- |
| Among `formula` | +0.176 ± 0.062 | +0.215 ± 0.083 |
| Among `folk` | +0.237 ± 0.102 | +0.084 ± 0.059 |
| Among `amateur` | +0.213 ± 0.080 | +0.188 ± 0.108 |
| Among `gut` | -0.128 ± 0.172 | +0.229 ± 0.064 |
| All four | +0.124 ± 0.057 | +0.179 ± 0.040 |
| **The mean of the two ways** | **+0.152 ± 0.036** | |

That is a little more than a fifth of what five councils give (0.62 / 5 = 0.125).

**What that makes in bb/100** (`names.py`: middle, upper bound in brackets; too good for them, because acting weak costs nothing there). N hands, then a new name:

| Middle (upper bound), bb/100 | 25 hands | 50 | 100 | 300 |
| --- | --- | --- | --- | --- |
| **All sit down together** | | | | |
| Today's bot (0.06, credit 7.5) | +4.8 (+9.2) | +4.7 (+9.0) | +3.9 (+8.0) | +3.2 (+7.1) |
| V2, flat 0.13, credit 5 | +6.3 (+11.0) | +4.0 (+8.1) | +3.6 (+7.7) | +3.6 (+7.6) |
| V2 with F | +8.2 (+13.6) | +7.3 (+12.4) | +6.4 (+11.2) | +5.0 (+9.3) |
| F with credit 2.5 at 0.119 | +5.4 (+9.9) | +4.9 (+9.3) | +4.8 (+9.1) | +4.6 (+8.8) |
| F with credit 1 at 0.113 | +2.4 (+6.1) | +2.6 (+6.5) | +3.5 (+7.5) | +4.2 (+8.3) |
| **The others are known from before** | | | | |
| Today's bot | +4.9 (+9.3) | +5.4 (+9.8) | +5.3 (+9.8) | +4.2 (+8.4) |
| V2, flat and with F: the same | +10.9 (+17.4) | +10.3 (+16.5) | +7.5 (+12.6) | +5.3 (+9.8) |
| F with credit 2.5 at 0.119 | +10.5 (+16.8) | +6.9 (+11.9) | +5.7 (+10.3) | +4.9 (+9.3) |
| F with credit 1 at 0.113 | +5.2 (+9.6) | +3.8 (+7.8) | +4.2 (+8.3) | +4.5 (+8.8) |

**Today's bot's rows are an estimate:** its strike in this seat was never measured. It is V2's, scaled down as at five councils (0.298 / 0.623). I stopped that run, because it couldn't change the answer. G isn't in this table: under G such a newcomer pays three quarters of the single price, so their rows would be worse than F's.

**Read it like this:** F's account at the old price stays within today's bot's own bound at five councils (+12.5) over a whole session. **New names were the weak spot before and stay it:** the credit is a gift to every new name. F adds to it only where everybody sits down together. Where the others are known already, a newcomer
pays the single price under both rules and F changes nothing. **What helps against names is a smaller credit, and with F it costs little,** because the early hands no longer eat it. On paper, at the same bound against five councils:

| F, less F with credit 5 | Price | Mean of the five kinds |
| --- | --- | --- |
| Credit 7.5 | 0.135 | +1.2 ± 0.5 |
| Credit 5 | 0.127 | |
| Credit 2.5 | 0.119 | -1.5 ± 0.8 |
| Credit 1 | 0.113 | -2.2 ± 1.1 |
| (The flat price with credit 5) | 0.127 | -3.1 ± 1.1 |

So F with a credit of 1 is still about as good as the flat price with 5, and leaves somebody with new names no more than today's bot does.

**Rule G.** At a table of weak players four of five accounts run empty while the fifth overflows, so one could let the table pay for everybody (`own=X`: the part a player has to pay alone). The one who sits beside one of ours gains the most by it, so their bound chose X, not the weak tables (`read.py own`; +12.5 is today's bot's own bound at five councils):

| The part X a player pays alone | 0 | 0.25 | 0.5 | **0.75** | 1 (that is F) |
| --- | --- | --- | --- | --- | --- |
| Their middle (upper bound), bb/100 | +12.6 (+19.7) | +10.8 (+17.3) | +8.6 (+14.2) | **+6.9 (+11.9)** | +5.6 (+10.2) |
| At the weak tables on paper, over the flat price | | | +6.9 ± 1.7 | **+3.9 ± 1.3** | +2.6 ± 1.1 |

**The margin is thin.** With the strike as it stood after two kinds (+0.178), the bound at 0.75 was +13.8, and no X was allowed. The kind that pulled it down is `gut`, where the attacker's real win on the same cards is -0.128 ± 0.172, so mostly noise. The bills alone (+0.179) would not have allowed it either.

## Pots with two or more players in

They hold more than half of all we win at the weak tables, and against five councils they never happen, because only one of us can be alone with the attacker. So a second, cheaper ticket for them looked like the big prize. Two attackers who play together could use it, so they were played (`trap6` twice, four councils, 4,800 hands, the same cards against plain files):

| One open hand of one player at one council is worth | Really | By the bills | Of it with one player in | With several in |
| --- | --- | --- | --- | --- |
| One attacker, five councils | +0.177 ± 0.035 | +0.156 ± 0.032 | all | |
| Two attackers, four councils | +0.137 ± 0.031 | +0.155 ± 0.023 | +0.136 ± 0.023 | +0.018 ± 0.007 |

Two together win no more for each blind charged than one alone. A ticket for pots would have to cost about 14% of the price, or 25% with two errors on it. **What it brings over F at the weak tables, on paper:** at 10% +2.3 ± 1.5, at 15% +0.9 ± 1.5, at 20% +0.3 ± 1.3, at 25% -1.5 ± 1.2 (it costs every hand, whether such a pot comes or not).
And beside one of ours among weak players, pots with several in are worth more to the attacker than the others (+0.116 ± 0.037 an open hand against +0.063 ± 0.016, four kinds, `read.py cheap`): a ticket at 15% of the price gives them an upper bound of +14.3, one at 25% +12.7, and +12.5 is allowed. **So: no second word.**

## The bill

| | trap6 | fcpa6 |
| --- | --- | --- |
| What an open hand really wins more than against five plain files, same cards | +0.88 ± 0.17 | +0.64 ± 0.14 |
| The raw bills say | +0.78 ± 0.16 | +0.02 ± 0.26 |
| Hands with a bill | 27% | 28% |
| How much one bill jumps (its standard deviation) | 20 blinds | 30 blinds |

- 4,800 open hands each. **Right on average where it can see.** Lines that the council never plays and the file does are missing from it: `1 - sum f / sum c` is 0.227 ± 0.026 a bill for two attackers, not small, and 0.03 ± 0.05 at the formula tables.
- **Taking a guess out doesn't calm it, and it can blow up:** one bill came out at -12,593 blinds, where the council's own chance of the course was tiny. Taking the later board cards out calms it by 1 to 2%.
- **The overshoot is the whole trouble.** A council that shuts as soon as the bills have used up the credit stands 18 to 24 blinds below zero by then, in 69 to 83% of the sessions.
- **A reserve cures that by shutting the council.** Five councils, credit 5, accounts with debts:

| Reserve, blinds | 0 | 1 | 2 | 5 | 10 | 20 and more |
| --- | --- | --- | --- | --- | --- | --- |
| Attacker, bb/100 (upper bound) | +13.8 (+23.5) | +12.0 (+20.7) | +5.8 (+15.1) | +1.4 (+8.6) | -0.2 (+3.3) | -0.8 (+2.6) |
| Hands open to them | 36% | 31% | 30% | 18% | 1% | 0% |

The bill has to be right five times over, from an account that starts at 5 blinds, with jumps of 20. A cap of 40 blinds on a bill changes nothing. Half of what V2 wins at the weak tables hangs on pots over 60 blinds (49%, today's bot 59%), so the weak side jumps as much. **I haven't played the weak tables with bills**, so this "no" rests on the attackers' side alone.

**What would have to change for it to work:** many more hands a session, or a file whose council never closes a line (say 2% of the file's own chances kept everywhere), which costs play. Neither is cheap.

## Step 2: the result

400 sessions of 300 hands, the same cards for all, people whom no study had met. V2's words at 0.13 and credit 5. bb/100, `priced`; the plan is further below, the whole reading in `step2.txt`, the rows in `step2.tgz`. V2, F and today's bot were read on 25 December at 23:05 UTC, G on 26 December at 00:02 UTC, each once.

| | formula | amateur | learned | gut | folk | Mean of the kinds |
| --- | --- | --- | --- | --- | --- | --- |
| V2, flat price, more than the plain file | +33.5 ± 4.1 | +3.2 ± 2.7 | +4.9 ± 1.5 | +64.2 ± 6.8 | +30.1 ± 5.2 | +27.2 ± 2.0 |
| F more than the plain file | +35.2 ± 4.3 | +5.0 ± 3.2 | +9.7 ± 1.9 | +61.0 ± 6.6 | +32.1 ± 5.1 | +28.6 ± 2.0 |
| G more than the plain file | +38.1 ± 5.0 | +5.9 ± 3.1 | +9.8 ± 2.0 | +65.4 ± 6.4 | +31.7 ± 5.1 | +30.2 ± 2.1 |
| Today's bot more than the plain file | +18.7 ± 2.4 | +9.9 ± 2.2 | +7.6 ± 1.4 | +34.2 ± 4.4 | +18.0 ± 2.5 | +17.7 ± 1.2 |
| **G more than V2: the test** | +4.5 ± 3.0 | +2.8 ± 2.9 | +4.9 ± 1.5 | +1.2 ± 5.8 | +1.6 ± 3.1 | **+3.0 ± 1.6** |
| F more than V2 | +1.7 ± 2.6 | +1.8 ± 2.4 | +4.7 ± 1.4 | -3.2 ± 4.7 | +1.9 ± 2.6 | +1.4 ± 1.3 |
| V2 more than today's bot | +14.8 ± 4.0 | **-6.7 ± 3.2** | -2.6 ± 1.7 | +30.0 ± 6.2 | +12.1 ± 5.1 | +9.5 ± 1.9 |
| F more than today's bot | +16.5 ± 4.4 | **-4.9 ± 3.7** | +2.1 ± 2.1 | +26.8 ± 5.8 | +14.1 ± 5.1 | +10.9 ± 2.0 |
| G more than today's bot | +19.3 ± 4.9 | **-3.9 ± 3.5** | +2.3 ± 2.1 | +31.2 ± 5.3 | +13.7 ± 4.9 | +12.5 ± 1.9 |

- **G: 1.9 errors ahead, 2.5 asked. F: 1.1. Neither passes.** In chips G is +2.5 ± 2.0 and F +1.8 ± 1.8. Learned alone would be over 3 errors for both, but one of five kinds picked afterwards is no proof.
- **They do what they were built for:** they leave more hands open, so they change more moves (formula 8.1% flat, 9.8% F, 11.5% G; learned 2.8, 3.9, 4.0; folk 9.6, 10.6, 11.4). Those moves just don't win enough to be seen.
- **Paper wasn't far off:** at 0.13 it said +2.6 for F, +3.9 for G, and +28.1 for the flat price, where the fresh cards say +1.4, +3.0 and +27.2.
- **G's plain rows are the first run's to the last digit** (400 sessions), so G really sat at the same tables.
- **A test that could decide** (four times out of five): a true +3 for G needs about 250 sessions a kind on fresh cards, a true +2 for F about 375. That is two to three hours on a machine like this one. I haven't started one. More cards on top of these would be a second look at a rule that said "read once".
- **Not played: the live run at five councils.** The plan had promised a count of hands in which F or G does something else than V2 there. It was stopped, because it can only hold against rules that have failed already. **Whoever takes F or G up again has to play it first** (`step2.sh live`). That F is the flat price at five councils rests until then on the proof and on `lost.py`.

## What I believe, and what not

- **I believe:** B, C, the pots ticket and the bill are finished. F costs nothing at five councils, by proof and by arithmetic (not by a live run). V2's words are well ahead of today's bot at equal safety in the mean, and behind at the amateurs.
- **I don't believe:** that F is worth the 3 the brief asked for. G may be, but this data doesn't show it, and G is the one with the thin margin.
- **Nobody has measured:** an attacker who makes one of ours look strange to another on purpose. The pairs above were attacked, but not with that aim.

**What I would ask the planner's author:** (1) Your planner knows the notes at every hand. Does it look for hours in which a council has lost sight of another? That is where F gives something back. (2) Is a strike among weak players (one of ours) worth more to a planner than to `trap6`? (3) New names live on the credit. Would you rather have F with a credit of 1 or 2.5 than with 5?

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

**A slip, 22:23 UTC:** while looking whether the run was alive I saw the program's own summary of the first of the ten files (`formula`, sessions 400 to 439), before the others were in. Nothing was changed because of it: the sizes, the rule and the reader were fixed before.

**Added at 23:35 UTC, after F was read and before a hand of G was played:** `read.py own` over the four kinds gives a strike of +0.152 ± 0.036 and X = 0.75: upper bound +11.9 there, +14.2 at X = 0.5. It is close, and one kind pulls it down (`gut`: really -0.128 ± 0.172, by the bills +0.229 ± 0.064).
The rule said "smallest X that isn't above", so X = 0.75 it is. G sits at the same 400 tables, on the same cards, and is read once by `read.py tables`: ahead of V2 by 2.5 errors in the mean, behind at no kind by 2.5. Nothing about the rule or the sizes is changed by what F did.

**G, read on 26 December, 00:02 UTC:** +3.0 ± 1.6, 1.9 errors. It doesn't pass.

**What it can't tell:** the lab file isn't our best file, and passing adopts nothing.

## Seeds

`cheaper-safety`, 1,318,841 to 1,318,880 (`docs/research/seeds.json`): acting weak 1,318,841, the strikes 1,318,842, the payers 1,318,843, one of ours among weak players 1,318,844 (acting weak there 1,318,845), two of ours at a weak table 1,318,846, the weak tables' cards 1,318,851 to 1,318,855 (formula, amateur, learned, gut, folk); the second step 1,318,861 to 1,318,865 (weak tables) and 1,318,866 (five councils), held 1,318,867 and 1,318,868; practice, never counted, 1,318,879 and 1,318,880.
Weak players: 1,316,671 of the exam's tuning range and the folk's open tables 1,317,849, as in `../planner/`; who acts weak acts like 1,316,627.
