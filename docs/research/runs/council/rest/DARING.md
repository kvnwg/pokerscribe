# How far does daring pay? ($0, the lab file; the rule stands here before the first counted hand)

**Status, 31 December 2026, 16:59 UTC: the plan. No counted hand has been played.**

**Like you're five:** our robot got better by being a little less careful and by trying its moves out on more made-up deals ([MORE_DICE_REAL.md](MORE_DICE_REAL.md)). What if it is less careful still? Somewhere that stops paying. And could it do without the extra deals, which cost time?

## Who sits

The council of our best bot, word for word, on the lab file. All behind one chair with the same notes, on the ruler of the last pages ([more_price.rs](more_planning/more_price.rs)): where they move otherwise, each different move is played out on the same 200 deals.

| Form | Errors taken off | Dice | Time |
| --- | ---: | ---: | --- |
| **both** (`deals=2&margin=0.7`): goes into the next exam, moves at the table, everything is counted against it | 0.7 | twice | twice |
| `deals=2&margin=0.5` | 0.5 | twice | twice |
| `deals=2&margin=0.35` | 0.35 | twice | twice |
| `margin=0.5` | 0.5 | usual | usual |
| `margin=0.35` | 0.35 | usual | usual |

`deals=2&margin=0.7` and `margin=0.5` take off about the same in blinds, so between these two only the dice differ.

**Each of the five also with a tighter line at the told door** (`fits=10:0.1` instead of `10:0.2`): the door shuts to a player whom none of our kinds explains, by more than 10 bits and 0.1 a hand. That needs no second set of councils. The line only says when the door is shut, and then a council plays the file's move. So the program notes at every decision whether the tighter door would be open, prices the file's move too, and the reader puts that in where it is shut.

**How many:** 48 rounds of four evenings of 300 hands, one each of `formula`, `amateur`, `learned` (people of 1,316,671) and the folk's open people (1,317,841, 849 and 859 in turn), tables 200 to 247, where nobody has played yet. That is 48 of each. By the last pages' rows that makes an error of about 0.6 in the mean of the three weak kinds for the forms with twice the dice and about 1.0 for the others. The number is fixed, the clock decides nothing. Cards 1,322,522 to 1,322,525; 1,322,521 is the practice. [day.sh](daring/day.sh).

## The rule, read once

1. **A form is worth a real test** if it wins at least **2 bb/100** more than both together in the mean of the three weak kinds, with **2.5 errors**, and isn't behind it at the folk by 2 errors. (The manager's line.) It counts for each form with today's line and with the tighter one.
2. **If several are,** the least daring of them goes: a braver one takes its place only if it is ahead of it by 2 errors. Daring is what a cheat lives on. Between the two lines, the tighter one goes unless today's is ahead of it by 2 errors.
3. **For half the time:** a form with the usual dice that doesn't pass line 1 may still stand in for both together in a later test if it is no worse: its lead less 2 errors is over -2 in the same mean, and it isn't behind at the folk by 2 errors. If both forms are, `margin=0.5` goes, unless the other is ahead by 2 errors.
4. **Beside it, no bar:** what the tighter line costs each form, and how often it shuts the door; each kind and the folk; by street; ms a move.

**What it can't say:** nothing about cheats, so not what the tighter line is good for, only what it costs. Lab file, five weak ones of one kind, right to the first order. Eight chances at line 1, though they hang together closely: what passes is a candidate and has to repeat on the real file.

Reading it: `python3 -I daring/read.py FOLDER` ([read.py](daring/read.py)). It shows no figure before all 192 evenings are there.
