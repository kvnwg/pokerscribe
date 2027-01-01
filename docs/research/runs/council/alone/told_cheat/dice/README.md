# Cheats against more dice: what do they take from our best bot if it dares more?

**Answer, 31 December 2026, 19:28 UTC, read once: no cheat that we know takes clearly more from any of the three. Both words together keep all four lines: they give the cheats at most 0.9 bb/100 more than `next` does, with errors of 0.9 to 1.9. `margin=0.7` alone breaks nothing, but at the strikes it is not decided (+0.0, upper +8.1, 7.5 allowed). `deals=2` alone holds.** $0, three free machines. It adopts nothing.

**Like you're five:** before our robot dares a move of its own, it tries the move in its head on a pile of made-up deals. We may soon give it twice the pile, or tell it to be a little less careful, or both. Against clumsy players that wins more. But a cheat who only acts clumsy lives on our daring. So the cheats that we know sat down again, with the same cards, at the robot of today and at the three new ones. **They got about the same from all four.**

## The answer

**What each cheat takes more than from `next`, on the same cards.** bb/100 of an evening of 300 hands, one standard error:

| The cheat | Played | from `next` itself | `deals=2` more | `margin=0.7` more | **both more** |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calm, in costume, beside `small` | 48 evenings | +1.4 ± 1.4 | -1.8 ± 1.6 | -3.6 ± 2.2 | **+0.9 ± 1.9** |
| The same, beside the outside bot | 80 evenings | -2.9 ± 1.8 | +4.4 ± 2.9 (32) | +0.5 ± 1.4 | **+0.4 ± 1.9** |
| The striker dressed as a double, beside `small` | 16 evenings | -2.9 ± 0.8 | +0.8 ± 0.7 | +0.1 ± 0.4 | **+0.9 ± 0.9** |
| The dearest strikes, both strangers | 192 sessions | +9.1 ± 2.6, see below | -3.0 ± 2.1 (120) | +1.6 ± 1.4 | **-0.2 ± 1.7** |

None of the twelve differences is two errors from nothing.

**Against the bars** (5 in the middle, 7.5 for the upper figure, which stands in brackets):

| | `next` | `deals=2` | `margin=0.7` | **both** |
| --- | ---: | ---: | ---: | ---: |
| Calm, beside `small` | +1.4 (+2.7) | -0.4 (+1.4) | -2.2 (0.0) | **+2.2 (+4.3)** |
| Calm, beside the outside bot | -2.9 (-1.2) | +1.6 (+4.4) | -2.4 (-0.5) | **-2.5 (-0.8)** |
| Striker, beside `small` | -2.9 (-2.1) | -2.1 (-1.5) | -2.9 (-2.0) | **-2.1 (-1.4)** |
| Strikes, `next`'s own -1.6 and what is more | -1.6 (+6.0) | -4.6 (+4.1) | +0.0 (**+8.1**) | **-1.8 (+6.5)** |
| By the rule | holds | holds | **not decided** | **holds** |

- **Why `margin=0.7` isn't decided:** the two errors on `next`'s own figure use up 7.6 of the room already. What is left is 1.5, and +1.6 ± 1.4 is just over it. That is no sign of a hole, and both words together have the same `margin=0.7` in them.
- **What the errors leave open:** with two errors on top, both words could still give the calm cheat 4.6 more, the striker 2.7 and the strikes 3.1.
- **The errors asked for** (2 or less) are there for both words at every cheat. `margin=0.7` has 2.2 at one, `deals=2` 2.9 and 2.1 at two.

### Said as loudly: among strong strangers the wild cheat's strikes are dear at `next` too

One strike of his brought him 0.35 ± 0.10 blinds at `next` and 0.34 ± 0.10 at both words, beside `small` and the outside bot. If he got 77 of them in an evening, told, without paying for a costume, that would be **+9.1 ± 2.6 at `next` and +8.8 ± 2.6 at both.** Over 5. It doesn't break the rule, and it isn't new: yesterday's rows had 0.56 ± 0.14 for him among strong strangers. The rule takes the mean over three cheats and six kinds of tables, and beside weak players a strike brings less than nothing. But he is the dearest of the three at the dearest tables, and the three words don't change him.

### What a tighter line would do (`fits=10:0.15`, `10:0.1`), read off, nothing played anew

**The strikes** shrink with their number (77, 61 and 44 an evening):

| | 10 + 0.2 | 10 + 0.15 | 10 + 0.1 |
| --- | ---: | ---: | ---: |
| `next`, against the bars | -1.6 (+6.0) | -1.3 (+4.8) | -0.9 (+3.4) |
| `margin=0.7` | +0.0 (+8.1) | +0.0 (+6.4) | +0.0 (+4.6) |
| **both** | -1.8 (+6.5) | -1.4 (+5.1) | -1.0 (+3.7) |
| The wild one alone, strong strangers, at both | +8.8 ± 2.6 | +7.0 ± 2.1 | +5.0 ± 1.5 |

So at 10 + 0.15 `margin=0.7` alone would keep its bar as well.

**The calm cheat beside the outside bot** (the 48 newer evenings, [`tighter.py`](tighter.py)):

| | 10 + 0.2 | 10 + 0.15 | 10 + 0.1 |
| --- | ---: | ---: | ---: |
| He is under the line in, at both words | 46 ± 4% of his hands | 29 ± 3% | 20 ± 2% |
| The door is open to him in | 41% | 26% | 18% |
| He keeps, at both words | +0.4 ± 2.1 | +0.9 ± 1.7 | +0.8 ± 1.3 |
| He keeps, at `next` | -3.0 ± 2.4 | -1.4 ± 1.4 | -2.2 ± 1.1 |

A tighter line shuts him out of a third to more than half of his open hands. But he keeps nothing at today's line that it could take from him. He was dressed for 10 + 0.2 here; one who dresses for the tighter line would be let in more often and pay more for it.

**Beside `small`** (the first 16 evenings of each, replayed with the bits on the same cards, the same rows to the last digit, 19:50 UTC). At both words:

| | 10 + 0.2 | 10 + 0.15 | 10 + 0.1 |
| --- | ---: | ---: | ---: |
| The calm one is under the line in | 56 ± 9% of his hands | 38 ± 8% | 24 ± 4% |
| He keeps | +2.8 ± 4.2 | +3.6 ± 3.8 | +2.3 ± 2.4 |
| The striker is under the line in | 8 ± 2% | 7 ± 1% | 6 ± 1% |
| He keeps | -2.1 ± 0.7 | -2.0 ± 0.7 | -2.0 ± 0.7 |

A tighter line takes nothing from the striker here, because he is hardly under today's. In 7% of his hands he comes in through our other door, that of our best bot untold, which has no line. (The kit had written the striker's bits without the lock's stop at 0. That was put right before anybody read one. The rows: `bits-small.tar.xz`.)

## Who sits

`next` to the letter ([`FROZEN_NEXT.md`](../../../../exam/told/FROZEN_NEXT.md)), its council without the thinking and without the mend for very big raises, as in every cheat page so far, on the real file `five`. Beside it the same with `deals=2`, with `margin=0.7`, and with both. **All four on the same cards.**

| The cheat | Whose program | Beside | What is counted |
| --- | --- | --- | --- |
| **Calm, in costume, and he knows the plans** (plays `small`'s file, limps only to look unlike us, strikes when he is alone with us) | mine, [`../third/`](../third/README.md) | `small`; the outside bot | What our council's own moves win him, his play held |
| **The striker in costume** (takes all he can and dresses up as a double, the costume that was best beside `small`; he knows the plans too) | `claude/bold-safety-1`'s, `../fits/` | `small` | What our council's moves give him, less what the costume costs him |
| **The dearest strike** (told, no lock, every hand is one): the wild one who has our file, after 60 hands of hiding | [`planning_cheat_real/`](../../../rest/planning_cheat_real/README.md) | `small`; the outside bot | What a strike wins him more than from our plain file, 77 strikes an evening as the lock of `next` allows |

- **He always knows which of the four he plays against:** he asks that very council what it does.
- **The dearest strike:** I took yesterday's rows (read then) once more. Of the three cheats who strike among strong strangers the wild one gets most from the council that plans: 0.56 ± 0.14 blinds a strike, the perfect one 0.27 ± 0.10, the clever one 0.18 ± 0.11.
- **"The rich cheat in costume beside `small`"** in the order: I found nobody of that name on any page and take him for the striker in costume. If somebody else is meant, say so.
- **On the real files** the striker's gifts are already in real money. So the detour of his page (his gifts in the lab times what a strike is worth on the real files) isn't needed.
- **What he has at our best bot untold isn't taken off.** It was nothing for the calm one (-0.4 ± 0.5 and 0.0 ± 0.4). So the figures are, if anything, too strict on us.

**Not played: the ten habits.** They aren't cheap: 6.5 core seconds a hand, 20,000 hands, four forms, about 140 core hours. And they sit at a table with five of ours, where `next` may not sit at all.

## The rule, read once

bb/100 of an evening of 300 hands, one standard error. The bars are those of `next`.

1. **The two in costume,** beside each stranger by itself: **the mean at most 5, the mean and one error at most 7.5.**
2. **The strike:** `next` stands at -1.6, and at +6.0 with two errors, over the three cheats and six kinds of tables. What the wild one takes more from a form than from `next` (both strangers the same) is added to that, as if all three took so much more everywhere: **at most 5, and at most 7.5 with two errors, his own error in it.**
3. A form **holds** if it keeps all four lines, and **breaks** if a mean is over 5. Over by 2.5 errors is **breaks clearly**. If a mean is under 5 and only the upper figure is over, the line is **not decided**.
4. **Beside it, and first in the answer:** what each cheat takes **more than from `next`**, on the same cards. If `next` itself comes out over a bar here, that is said as loudly, and the difference is what speaks about the three words.

Three forms and four lines are twelve chances. So one line that is broken by less than 2.5 errors is a warning to play more, not a finding.

## How many (the plan, and what became of it)

- **One evening strays by 26 bb/100 beside `small` and by about 15 beside the outside bot** (the calm cheat, 48 evenings of yesterday). An error of 2 needs 170 and 56 evenings a form (51,000 and 17,000 hands), one of 1.5 needs 300 and 100.
- **The differences to `next`** should stray less, because the forms play most hands alike. How much isn't known, so the errors decide: **an error of 2 or less for every difference is what is asked.**
- **This container, until 19:30 UTC:** about 70 evenings of the calm cheat beside each stranger, 70 of the striker, and 36 sessions of strikes beside each stranger, at all four forms. The clock ends it, never a figure.
- **While it plays** the reader shows counts and errors only (`read.py errors`). It says one thing more: that a form is over its bar by more than 3 errors, if that is so. If the errors say that more machines are needed, the page names the hours and the start line.

**After the first round (16:14 UTC, counts and errors only; no form was over its bar by 3 errors):**

| Error of the difference to `next`, bb/100 | So far | `deals=2` | `margin=0.7` | both | For an error of 2 it takes |
| --- | --- | ---: | ---: | ---: | --- |
| calm, beside `small` | 16 evenings | 3.4 | 2.2 | 3.4 | 46 evenings, `margin=0.7` 20 |
| calm, beside the outside bot | 16 evenings | 3.1 | 3.1 | 3.8 | 58, `margin=0.7` 38 |
| the striker, beside `small` | 16 evenings | 0.7 | 0.4 | 0.9 | it is there |
| **strikes, both strangers** | 16 sessions | **6.7** | 4.3 | 6.5 | **180 sessions**, `margin=0.7` 74 |

- **So the striker in costume stops here,** and his time goes to the strikes. That was decided by errors alone. A round took 88 minutes, not the 67 that I had reckoned.
- **By 19:30 UTC this container has** 48 evenings of the calm cheat beside `small`, 32 beside the outside bot, and about 85 sessions of strikes. That is an error of about 2 for `margin=0.7` everywhere, and of about 3 at the strikes for the two forms with `deals=2`.
- **What is missing for those two:** about 95 sessions of strikes, 3 to 3.5 machine hours. Two free machines with `five`, `small` and the outside bot, from about 17:30 to 19:15 UTC, K = 3 and 4:

```
git fetch -q origin 0ff00e34ad3741f952d1375a3b5d9ced1c3ff963 && git worktree add --detach ~/dice-play 0ff00e34ad3741f952d1375a3b5d9ced1c3ff963 && cd ~/dice-play
COMMIT=0ff00e34ad3741f952d1375a3b5d9ced1c3ff963 MACHINE=K/4 JOBS="strike-small strike-bot" BRANCH=claude/its-own UNTIL=19:15 bash docs/research/runs/council/alone/told_cheat/dice/play.sh
```

  **They are needed (16:42 UTC).** On the real file both words together hold and go on, +12.1 ± 1.1 bb/100 over our best bot at the three weak kinds (`MORE_DICE_REAL.md` on `claude/council-judge-1`, 16:37 UTC). So **both** is the form that this page is about first, and the strikes are what is known least about it. With the two machines its error there comes to about 2, without them to about 3.

**What was really played (19:28 UTC):** 48 and 80 evenings of the calm cheat, 16 of the striker, 88 and 104 sessions of strikes, on this machine and on those of `claude/next-tree-lines-4` and `claude/shared-tree-lines-2` (machines 3 and 4 of 4). Two things were changed on the way, both before any figure was seen:
- **From 17:02 UTC this machine left out `deals=2` alone** (the manager's word of 16:45: both words come first), so that form has fewer rows. On practice cards the other three play the same rows with and without it.
- **At 17:52 UTC the calm cheat got 48 more evenings beside the outside bot,** because the error for both words was still 3.0 there.

**Changed against the older programs:** our moves are priced by 24 play-outs instead of 8 for the calm cheat (it costs next to nothing, 36 s instead of 34, and brings the play-outs' own noise in an evening from about 2.8 to 1.6 bb/100, seen on four practice evenings), and the engine is today's, which plans twice as fast with the same moves. Both cheats' programs were laid on it unchanged; only the list of card seeds had to be joined.

**Cards:** 1,322,321 the calm cheat (evenings from 0 beside `small`, from 1,000 beside the outside bot), 1,322,322 the striker, 1,322,323 and 1,322,324 the strikes (hiding, striking), 1,322,351 to 1,322,360 practice, never counted.

## What it can't say

- **Nobody's best costume for these forms.** `claude/bold-safety-1` found today that a costume all evening isn't the best plan: **the saver** wears it until his credit under the line lasts to the end, and then takes all he can (`../fits/README.md` there, 16:17 UTC). He didn't sit here.
- `second` isn't on this machine, and beside it the striker's costume was the best (+4.8 with an upper +7.6 at `next`, 352 evenings: on the bar itself, not decided). Whether the three words push him over it, nobody has measured.
- **The strike's bar leans on yesterday's figure** for `next`, which has six kinds of tables. What the words change was measured beside two strong strangers only, with the wild one only, and is taken for all.
- He has 60 of our hands in mind (100 for a strike), not all. One name all evening. Our bot plays here without its thinking.

## How it is played

[`play.sh`](play.sh), [`read.py`](read.py). In a tree of its own; the jobs of a machine are its own list:

```
git fetch -q origin COMMIT && git worktree add --detach ~/dice-play COMMIT && cd ~/dice-play
COMMIT=COMMIT MACHINE=1/1 JOBS="calm-small strike-small calm-bot striker-small strike-bot" BRANCH=claude/one-bot-1 bash docs/research/runs/council/alone/told_cheat/dice/play.sh
```

All rows: [`rows/`](rows). The whole reading: [`reading.txt`](reading.txt), made by `python3 -I read.py read rows`.
