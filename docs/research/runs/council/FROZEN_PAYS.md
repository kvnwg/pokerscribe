# The safer council, "pays first", frozen

**24 December 2026. This is no adoption and no launch.** A second version beside the one in `FROZEN.md`, which stays as it is. Which of the two sits the exam, and whether either is ever
used, is the owner's decision (`PLAN.md`, "The owner's choice").

**The version:** the frozen council, and one rule more: it acts only against players who have paid for it. In full:

```
council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5
```

The shorter name that was measured, `FILE?tables=DIR&read=never-all-in+near-all-in&map=1&salt=1&home=seat&pays=0.06&credit=7.5`, plays the same: 8 sessions, no row differs.

| Setting | Value | What it is |
| --- | --- | --- |
| all of `FROZEN.md` | the same | |
| `pays` | 0.06 | Big blinds a hand. Taken off a player's account for every hand in which the council is open against them, once for us and once more for everybody else at the table who may be a council too |
| `credit` | 7.5 | What every account starts with, in big blinds: the most that somebody who never pays can use up |
| `shared` | not set, so on | The councils at one table share the price |

**Fixed in the code, without a switch:** only hands with shown cards are booked; a move counts as one our file would make from a chance of 5%; 400 deals a move; the account never goes below 0.

**The code:** main at `97198bb2`. The folder `engine/crates/council` there is git's tree `26b4e56ac5e5fe4ffa806c9cc157df29bce13b80`. The runs used the code before two changes that are for the outside bot's file only; 8 sessions of
bar 1 were played again with `97198bb2`, and none of the 32 rows differs. Any change to a move of the council is a new version and needs a new freeze.

**On which grounds** (`PLAN.md`, "Pays first", the three bars written before the runs):

| Bar | Asked for | Read |
| --- | --- | --- |
| 1. The three weak kinds, 300 sessions each | two thirds of the frozen version's win, each kind 2.5 errors above the file | **73.4% ± 2.0%**: +12.2 ± 0.6 against +16.6 ± 0.7; each kind 12 errors above |
| 2. The two-step attack, five councils | at most +5 bb/100 over a session | **+1.6 ± 1.0**, the best of 21 attacks |
| 3. Five strong strangers, 200 sessions | lower 95% bound above -1 | **+0.28 ± 0.16**, lower bound -0.05 |

Beside the bars:

- **The blind reading** at a kind of weak player it wasn't built on, once, after the freeze: **+30.3 ± 2.9**, 84% ± 4% of the frozen version's win on the same cards.
- **One of ours among four real weak players and a faker:** a strike wins +0.011 ± 0.010 big blinds a hand, so a session costs us about 0.5 ± 0.4 bb/100.
- **On the outside bot's file** (another session's trial, `../outside_bot/COUNCIL_ON_B.md`): +10.6 ± 0.8 at the three weak kinds, the frozen version +14.3 ± 0.9.

**The label:**

> Wins about 2.4 bb/100 from each weak player within 300 hands, 1 less than the version without the account. Somebody who has our file, knows this rule and fakes weakness takes about 1.6 from five of ours over a session, about 0.5 from one alone among weak players.
> If they keep leaving and come back under a new name: about 2 per 100 hands from one alone, 7 to 11 from five.

**For the exam's page** (`../exam/outside/council-pays-first.json`):

```json
{
 "options": "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5",
 "frozen in": "97198bb2",
 "label": "Wins about 2.4 bb/100 from each weak player within 300 hands, 1 less than the version without the account. Somebody who has our file, knows this rule and fakes weakness takes about 1.6 from five of ours over a session, about 0.5 from one alone among weak players. If they keep leaving and come back under a new name: about 2 per 100 hands from one alone, 7 to 11 from five.",
 "fakes weakness": "+1.6 ± 0.9",
 "how": "it limped until the councils opened, struck for as long as the credit of 7.5 big blinds lasted, and then played our file; paying for more hands loses (-5.4 ± 1.7 at best)"
}
```

The page keeps ± 0.9, the error by deal, as it was sent to the exam's kit; by session it is ± 1.0. Who leaves and comes back reads +1.7 ± 1.5 to +2.4 ± 2.7 against one alone, +7.0 ± 6.3 to +9.6 ± 8.6 against five.

The figures of the label come from our lab file of 16 million rounds. No faker has been tried on the outside bot's file.
