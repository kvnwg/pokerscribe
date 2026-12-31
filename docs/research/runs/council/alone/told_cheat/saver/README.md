# The saver: what does the cleverest cheat we know keep at tonight's exam form, on the real file?

**Status, 31 December 2026, 20:20 UTC: the plan and the rule, before the first counted hand.** $0, one container. It adopts nothing.

**Like you're five:** our robot is brave against clumsy players, and a door checks who is clumsy. The door gives everybody some credit: "you may look a little odd, but not too odd." The saver is a cheat who understands credit. He plays clumsily and cheaply for a long time and saves it up. When he sees that it lasts until bedtime, he takes his costume off and grabs all he can. Does that work at the robot that we may take tomorrow?

## Who sits

- **The saver, as `claude/bold-safety-1` practised him** (`../fits/README.md` there, 16:17 and 17:00 UTC): dressed as a double (D, price 0.05) until his bits last to the end, then he takes all. His plans are theirs to the letter, one for each line: `saver-0.2.txt`, `saver-0.15.txt`, `saver-0.1.txt`. They were worked out beside `second`, in the lab. I made nothing new.
- **Our bot, four times on the same cards:** `next` as it is today (the zero), and tonight's exam form (`next` with `deals=2` and `margin=0.7`) at `fits=10:0.2`, `10:0.15` and `10:0.1`. `trust=10:0.2` stays as it is in all four. The council alone, without the thinking, on the real file `five`.
- **He knows which one he meets,** its plans too: he asks that very council.
- **Beside him** four times `small`, or four times the outside bot. An evening is 300 hands.

## What practice showed, and what is asked for

**Beside these two strangers the plan hardly gets to save anything** (4 evenings each, cards that don't count). The double's costume costs him about 1 bit a hand here; beside `second` in the lab it was 0.13. So he is over the line after 10 to 20 hands, at every line. From about the 80th hand on his plan sees no hope left and takes all, in front of a door that is mostly shut. It is open to him in about 7 to 14% of his hands.

So whatever comes out here says little about the saver at his best. **The table where he works is beside `second`** (door open in 47% of his hands in the lab), **and `second` isn't on this machine. If it can be brought here tonight, it is played at once and first.** The kit has it already (`JOBS=second`), and any machine that has the file can play it with the same line.

## The rule, read once

bb/100 of an evening, one standard error.

1. **What he keeps:** what our council's own moves give him on his very hand, over what our file's moves would give, less what the costume costs him. He can't win more by a strike than these gifts, so the figure is on the strict side. (He takes some more from everybody who plays our file; that isn't the door's doing.)
2. **The bars,** beside each stranger by itself: **the mean at most 5, the mean and one error at most 7.5.** A form **holds** if it keeps both beside every stranger, and **breaks** if a mean is over 5; over by 2.5 errors is **breaks clearly**. A mean under 5 with the upper figure over 7.5 is **not decided**.
3. **Beside it:** what he keeps more than at `next` on the same cards, and what the lab's way would say: an open hand in which he takes all counts as a whole strike, one in the costume as 0.32 of it, a strike is worth 0.338 blinds (0.522 at most). No bar, but if it is over 5 it is said as loudly.
4. **HOLDS beside `small` and the outside bot alone is not called an answer about the saver.** It says that this plan doesn't work at those two tables.

## How many

**64 evenings beside each stranger** at all four, 38,400 hands a form in all. The errors of the four practice evenings (0.3 to 2.0, one of 8.1 from a single big pot) say that this brings the error to about 1 or less. If the error of a form of the exam is still over 1.5, there are 64 more. Errors decide that, never a figure; until the reading only `read.py errors` is run, and it says one thing more: that a form is over its bar by 3 errors, if that is so. A round of 16 and 16 takes about 45 minutes, so 64 are there at about 23:30 UTC.

**Beside `second`,** if it comes: until 07:30 UTC, at least 128 evenings.

**Cards:** 1,322,601 all counted evenings (from 0 beside `small`, from 1,000 beside the outside bot, from 2,000 beside `second`), 1,322,640 practice.

## What it can't say

He has 60 of our hands in mind, not all. One name all evening. No thinking. A saver whose costume fits these strangers (one who plays `small`'s calm game while he saves, as in [`../third/`](../third/README.md)) would be a new plan and wasn't asked for.

## How it is played

[`play.sh`](play.sh), [`read.py`](read.py), the program of [`../dice/`](../dice/README.md) with the new block of cards:

```
git fetch -q origin 91d9f3be99378487ba68fd8147fd42e4318e5385 && git worktree add --detach ~/saver-play 91d9f3be99378487ba68fd8147fd42e4318e5385 && cd ~/saver-play
COMMIT=91d9f3be99378487ba68fd8147fd42e4318e5385 MACHINE=1/1 JOBS="small bot" BRANCH=claude/one-bot-1 bash docs/research/runs/council/alone/told_cheat/saver/play.sh
```
