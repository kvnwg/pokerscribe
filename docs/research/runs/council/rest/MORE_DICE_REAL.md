# More dice for our best bot, on its real file ($0, free machines; the rule stands here before the first counted hand)

**Answer, 31 December 2026, 16:37 UTC, read once: yes, and both together win the most. `deals=2` with `margin=0.7` is 12.1 ± 1.1 bb/100 ahead of our best bot at the three weak kinds, and 2.9 ± 1.1 ahead at the folk.** By the rule it goes on into the next exam. It is not a change of the bot.

**Like you're five:** before our robot dares a move of its own, it tries the move out in its head on a pile of made-up deals. With a small pile, luck decides too much, so it is careful. What if the pile is twice as big? Would it win the same by just being a little less careful, which costs no time? And what if it does both?

The lab asks the same on a small file ([MORE_DICE.md](MORE_DICE.md), still playing). This page doesn't wait for it: it asks on the real file, with the bot that is our best one today.

## The answer

bb/100 more than our best bot, on its real file, 256 evenings of 300 hands (64 at each table):

| | Three weak kinds | `formula` | `amateur` | `learned` | The folk | ms a move |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deals=2` | +7.3 ± 0.9 | +13.2 ± 2.2 | +2.4 ± 1.5 | +6.3 ± 0.9 | +3.4 ± 1.0 | 405 |
| `margin=0.7` | +7.6 ± 0.6 | +14.8 ± 1.6 | +1.7 ± 0.8 | +6.3 ± 0.7 | -0.1 ± 0.7 | 205 |
| **both** | **+12.1 ± 1.1** | +21.0 ± 2.5 | +4.1 ± 1.6 | +11.3 ± 1.2 | +2.9 ± 1.1 | 404 |
| no plan (no bar) | -31.6 ± 1.4 | -39.5 ± 2.6 | -40.0 ± 2.8 | -15.1 ± 1.3 | -14.3 ± 1.6 | 6 |

Our best bot takes 206 ms a move there. All times are at the decisions where the council is open.

1. **Line 1:** all three hold.
2. **Line 2:** the dice alone don't win more than `margin=0.7` (-0.3 ± 0.9). So of the two, `margin=0.7` goes on, as in the lab.
3. **Line 3:** both together win 4.5 ± 0.9 more than `margin=0.7`, five errors. **So both together go on.**
4. **How many evenings.** After 48 rounds the error of `deals=2` was 1.08, over the 1.0 asked for, so 64 rounds were read (0.94), as the page says. No figure was seen before that.

**Beside it, no bar:**

- **By street,** both together: +7.7 ± 0.6 before the flop, +1.6 ± 0.5 on the flop, +1.5 ± 0.4 on the turn, +1.4 ± 0.5 on the river. They move otherwise in 16 to 17 of 100 open decisions at the weak kinds.
- **It leans on one kind.** `formula` makes 58% of the mean. At `amateur` the lead is only 2.6 errors. Why: [WHERE_DARING_PAYS.md](WHERE_DARING_PAYS.md).
- **At the folk only the dice help:** `deals=2` is 3.5 ± 1.1 ahead of `margin=0.7` there, which wins nothing.
- The even and the odd evenings say the same: +12.4 ± 1.6 and +11.8 ± 1.4.

**What this doesn't say:**

- **Nothing about cheats, strong players or mixed tables.** Both words make the council dare more, and that is what a cheat lives on. The exam has to read the attackers.
- **Whether the double time is needed.** Twice the dice with 0.7 errors take off about what `margin=0.5` would with the usual dice, for no time. That form didn't sit here. At the weak kinds it may win as much; at the folk the dice did something that less care didn't.
- **Chips haven't confirmed it.** These are the ruler's prices, right to the first order (see the last section).

Rows: [rows.tar.xz](more_dice_real/rows.tar.xz) (the 256 evenings that were read; the machines played 80 more that weren't needed), everything that was read: [reading.txt](more_dice_real/reading.txt).

## Who sits

Our best bot's council to the letter ([FROZEN_NEXT.md](../../exam/told/FROZEN_NEXT.md): `five` in its small form, its mend, `ahead=12:2&trust=10:0.2`, told that it sits alone), and beside it, behind the same chair and with the same notes:

| Form | What it is |
| --- | --- |
| `deals=2` | It tries each move on twice as many deals: about twice the time |
| `margin=0.7` | It takes 0.7 errors off what a move seems to win instead of one: the same daring, no time |
| both | |
| no plan | Beside it, no bar: what the plan itself wins on the real file. It also plays our hand on in the ruler's prices, as in the lab, because a plan inside a plan would take hours |

**The ruler** is the lab's ([more_price.rs](more_planning/more_price.rs)): our best bot's move is played, and wherever the others would move differently, each different move is played out on the same 200 deals against the very players at the table. It is right to the first order: what a form gains by meeting other spots later isn't in it. At decisions where the council is shut all forms play the file's move, so they are alike there.

**The tables:** evenings of 300 hands with five weak ones of one kind: `formula`, `amateur`, `learned` (people of 1,316,651, tables 7,000 to 7,095) and the folk's open people (1,317,853, the same numbers). Nobody has played these tables. Cards 1,322,242 to 1,322,245; 1,322,241 is the practice.

## How many

The lab's error of `deals=2` was 1.18 bb/100 in the mean of the three weak kinds, from 33 evenings a kind. For an error of **1.0** that makes 46 a kind. So: **48 rounds** (an evening at each of the four tables: 192 evenings, 16 for each of twelve machines). If the real file swings more, the first 64, 80 or 96 are read instead: the fewest whole rounds at which the errors of `deals=2` and of `margin=0.7` are both 1.0 or less, at the latest 96. The reader shows errors and counts before that, and no figure. The clock decides nothing.

## The rule, read once

1. **A form holds** if it wins at least **3 bb/100** more than our best bot in the mean of the three weak kinds, with **2.5 errors**, and isn't behind it at the folk by 2 errors.
2. **The dice are worth their time** only if `deals=2` holds and also wins more than `margin=0.7`, by 2 errors in the same mean. If not, `margin=0.7` is the form to go on with, if it holds by itself.
3. **Both together** go on only if they hold and also win more than the form that goes on by line 2, by 2 errors (or more than each of the two, if none does).
4. **Going on means** the next exam, beside the bot of today, not a change of the bot. There the attackers have to be read too: daring more is what a cheat lives on, and this page says nothing about cheats, about strong players or about mixed tables.
5. **Beside it, no bar:** each kind and the folk, by street, ms a move, no plan.

With three forms there are three chances: by luck alone one of them passes line 1 in about 1 of 60 such pages. The exam, on other cards, is what guards against that.

## For the free machines

A tree of its own, then one line. Each machine takes its own K of 12 and its own branch, and keeps both.

```
git fetch origin 3553ebe4dbabffdca506133fd1dc766401f5f945 && git worktree add --detach ~/more-dice-tree 3553ebe4dbabffdca506133fd1dc766401f5f945 && cd ~/more-dice-tree
COMMIT=3553ebe4dbabffdca506133fd1dc766401f5f945 MACHINE=K/12 BRANCH=claude/its-own UNTIL=2026-12-31T14:30Z bash docs/research/runs/council/rest/more_dice_real/play.sh
```

- **The first five minutes tell:** `look` says STOPPED and why if a file is missing. Otherwise it says "it plays until".
- It comes back at once. `... play.sh look` says how far it is, `... play.sh stop` ends it; the same start line (with a new `UNTIL`) goes on where it stopped.
- It looks for `five` (8853ca44...), its mend (53f720e7...) and `k200` (its `river.abs` 2f5dad0a...) by sha256 in the usual places and says so if one is missing. It builds the cards if they aren't there (about 20 minutes).
- Four evenings at a time. No evening begins that wouldn't end before `UNTIL`.
- **The clock** (a full-size practice on a lab file, 13:49 UTC, on a machine that was twice as full as yours will be): an evening takes about 20 minutes of a core, the folk's a little more. So a machine's 16 evenings take about an hour and a half to two hours, and twelve machines have the 48 rounds after that. The real file may be slower. If `UNTIL` comes first, the same start line with a new `UNTIL` goes on, and nothing is read before the 48 rounds are whole.
- Every 15 minutes, and at the end, its rows go unread to `more_dice_real/rows/machine-K-of-12.tar.xz` on its own branch. No figure stands on any screen, and nobody opens the rows.
- Reading them: all packs in one folder, `python3 -I read.py FOLDER` ([read.py](more_dice_real/read.py)).

## How the ruler's price is checked against plain chips (written 31 December, 15:35 UTC, before the reading; it changes nothing in the rule)

The ruler picks who goes into an exam. **It adopts nobody: that is for chips.** Whoever brings it into the exam's kit needs this check beside it:

1. **Two whole bots, plain chips.** The form and our best bot each sit alone in the same chair, at the same tables, with the same cards and the same people, for whole evenings of 300 hands. What the form wins more, evening by evening, is set against what the ruler says **for the same evenings**. The unit is the evening. If the two are less than 2.5 errors apart, they agree. If not, the chips count and the ruler is wrong until somebody has found out why.
2. **How many.** Chips swing by about 38 bb/100 an evening between two bots that differ at a few moves of 100 (the loaded coin: ± 1.1 after 1,188 evenings, [second_look.md](../alone/loaded_coin/second_look.md)). For an error of 1.2 that makes about **1,000 evenings for each bot**, against 192 for the ruler. A check on 200 evenings has an error of 2.7 and can find only a big mistake.
3. **A test that must say nothing.** Our best bot with other dice (`salt=2` instead of `salt=1`) beside itself: the same bot, other luck. The ruler has to say 0 within 2.5 errors. If it doesn't, it pays for being different.
4. **Where the two can honestly part.** The ruler takes the spots that our best bot comes to. After the priced move somebody else plays on for us (here the council without its plan). So it doesn't see what a form wins or loses by its own later moves. Chips see all of it.
5. **Where there is no ruler.** It needs the players' ways as open books. It can't price `gut`, an outside bot, a stranger who thinks, or an attacker who remembers. In the exam that leaves it the weak tables of kinds we can open; strong players and attackers stay with chips.

What we know so far, on the lab file only: at the loaded coin the ruler said +4.6 ± 0.7 and chips +6.4 ± 1.1, 1.4 errors apart. That was the ruler in the `room`, a relative of this one, with the plain file playing on. **This ruler itself hasn't been checked against chips yet.**
