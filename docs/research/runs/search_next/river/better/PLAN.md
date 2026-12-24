# A better guess of the others' hands for river search: three candidates

Written on 24 December 2026, before a line of the code and before any figure. $0, lab only. It adopts nothing. **The answer: `RESULTS.md`.** This is step 2 of `../READING.md`; the reason for it is `../truth/RESULTS.md`: the wrong guess costs
river search 2.0 to 3.9 bb/100 among strong strangers.

## The candidates

Each is an option of `over:`, off unless named. Without it every session comes out the same to the last digit.

| | What changes | Option | Settings tried |
| --- | --- | --- | --- |
| **1. Sizes** | After an odd raise (more than 10% off every size the file makes there) it reads only that it was a raise, not how big | `odd=raise` | none to choose |
| **2. Safeguard** | A share S of the other's hands is any hand, as in today's blind guess. But those hands may walk away at the river's start with what they could win against the plain file. The rest is today's reading. It replaces the blind guess | `safe=S` | 0.3, 0.6, 0.9 |
| **3. Blind by size** | The blind guess is X after known sizes and Y after an odd one | `blind=X/Y` | 0.1/0.3, 0.1/0.5, 0.05/0.5 |

**Why the safeguard works:** a hand walks away unless search would give it more than the plain file does. So search is pushed only where it becomes easier to beat than the file. Today's 20% blind guess is the same thing without the door.
"What they could win against the plain file" is the most they could win, with real cards and the solve's own bets. The larger S is, the stricter it is: at 0.9 nearly nothing may be given away, and little of the guess is used.

## The instrument

The truth test's own (`../TRUTH.md`), with more ways of playing on the same rivers: the plain file, today's guess, the candidates, the truth. Nothing else in it changes, and without candidates it must give the old lines again, digit for digit.

| The seat's file | Strong strangers | Copies | Weak, only to explain |
| --- | --- | --- | --- |
| **B** | five of our lab file | five of B | `learned`, `formula`, `amateur` |
| **Our lab file** (452.8 million) | five of a stranger lab file, five of B | five of itself | the same three |

The stranger lab file sorts cards differently and comes from the fast trainer (stranger A of `../../../trainer_length/`).

## The steps

1. **Choosing**, seed 1,316,692, strong tables and copies only, 22,500 hands each. For candidates 2 and 3 one setting is taken: the one that wins back most among strong strangers (the mean of the three tables) while losing at most 0.5 among
   copies at both tables. If none keeps to the 0.5, the one that loses least there.
2. **The test**, seed 1,316,693, every table, read once when all are complete: candidate 1 and the two chosen, side by side. Strong tables and copies 45,000 hands each, weak ones 22,500.
3. **The winner once more** on fresh rivers, seed 1,316,694, the same sizes and the same bar.

Pilots for times and errors only: seed 1,316,695, no average looked at.

**Changed at 20:00 UTC, before anything was read:** the strong tables were planned at 90,000 hands. The first pilot (960 hands) says 45,000 leave errors of about 0.1 and take half the night less.

## The bar

By the search session, written before this plan (`../truth/RESULTS.md`): it wins back at least a third of what the guess costs among strong strangers, by 2 errors, and loses no more than 0.5 among copies. **Read strictly, for each seat's file by itself:**

- **Strong strangers, at every such table:** (candidate minus guess) minus a third of (truth minus guess) is at least 2 errors above zero.
- **Copies:** candidate minus guess, less 2 errors, is above -0.5.

A candidate can pass for B, for our lab file, or for both. If a looser reading of the words would decide otherwise, the page says so and doesn't decide. Of several that pass, the winner is the one that wins back most among strong strangers.

**Passing isn't yet being useful.** On B today's search loses 1.8 to the plain file among strong strangers. So the page also says for every candidate whether it beats the plain file by 2 errors. If it doesn't on B, search stays off there.

## Found while building, kept apart

**Today's search doesn't offer B's own raises.** The bets of a solve on B come from our menu. Over a bet B raises by the pot; the solve offers half the pot or all in. As a first bet B never makes one and a half pots; the solve offers it. In the pilot
22 to 34% of what B's file would raise was a size the solve doesn't have. That may be a part of why search loses on B, whatever the guess. It isn't one of the three candidates, so it isn't in this test. For the safeguard such a raise counts as the
nearest one the solve has, so on B "what the plain file would have given them" is a little rough.

## What it can't show

- Pots of three or more, or what an attacker built against it would win.
- One lab file with 10 card groups and one outside file. Not R4.
