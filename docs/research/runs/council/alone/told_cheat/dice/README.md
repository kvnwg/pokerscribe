# Cheats against more dice: what do they take from our best bot if it dares more?

**Status, 31 December 2026: THE PLAN, written before the first counted hand. No figure has been seen.** $0, one container, more if anybody is free. It adopts nothing.

**Like you're five:** before our robot dares a move of its own, it tries the move in its head on a pile of made-up deals. We may soon give it twice the pile, or tell it to be a little less careful, or both. Against clumsy players that may win more. But a cheat who only acts clumsy lives on our daring. So the cheats that we know sit down again, with the same cards, at the robot of today and at the three new ones.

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

## How many

- **One evening strays by 26 bb/100 beside `small` and by about 15 beside the outside bot** (the calm cheat, 48 evenings of yesterday). An error of 2 needs 170 and 56 evenings a form (51,000 and 17,000 hands), one of 1.5 needs 300 and 100.
- **The differences to `next`** should stray less, because the forms play most hands alike. How much isn't known, so the errors decide: **an error of 2 or less for every difference is what is asked.**
- **This container, until 19:30 UTC:** about 70 evenings of the calm cheat beside each stranger, 70 of the striker, and 36 sessions of strikes beside each stranger, at all four forms. The clock ends it, never a figure.
- **While it plays** the reader shows counts and errors only (`read.py errors`). It says one thing more: that a form is over its bar by more than 3 errors, if that is so. If the errors say that more machines are needed, the page names the hours and the start line.

**Changed against the older programs:** our moves are priced by 24 play-outs instead of 8 for the calm cheat (it costs next to nothing, 36 s instead of 34, and brings the play-outs' own noise in an evening from about 2.8 to 1.6 bb/100, seen on four practice evenings), and the engine is today's, which plans twice as fast with the same moves. Both cheats' programs were laid on it unchanged; only the list of card seeds had to be joined.

**Cards:** 1,322,321 the calm cheat (evenings from 0 beside `small`, from 1,000 beside the outside bot), 1,322,322 the striker, 1,322,323 and 1,322,324 the strikes (hiding, striking), 1,322,351 to 1,322,360 practice, never counted.

## What it can't say

He has 60 of our hands in mind (100 for a strike), not all. One name all evening. `second` isn't on this machine, and beside it the costume was the best. Our bot plays here without its thinking.

## How it is played

[`play.sh`](play.sh), [`read.py`](read.py). In a tree of its own; the jobs of a machine are its own list:

```
git fetch -q origin COMMIT && git worktree add --detach ~/dice-play COMMIT && cd ~/dice-play
COMMIT=COMMIT MACHINE=1/1 JOBS="calm-small strike-small calm-bot striker-small strike-bot" BRANCH=claude/one-bot-1 bash docs/research/runs/council/alone/told_cheat/dice/play.sh
```
