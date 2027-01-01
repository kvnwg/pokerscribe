# Before the flop: do the helper files know better there too?

**Plan, 1 January 2027, written before the first counted hand. $0.** In the lab the answer is yes ([README.md](README.md), "And before the flop?", on `claude/mixed-pots-1`, read at 01:05 UTC): whoever asks several files of ours what each move is worth, and takes the move with the largest mean lead, wins +1.96 ± 0.21 bb/100 over the lab file at three strong tables and +3.86 ± 0.32 at a coarse stranger's. Nearly all of it is won facing a raise. Those were lab files. Here the same question is put to our best bot's own file at the three real strangers' tables.

Why it is worth a few hours: after the flop our bot already listens to four helper files. Before the flop it only plays its own file, and there is no lack of time there: the same few thousand spots come up again and again, so the answers could even be worked out beforehand.

## What is played

[`before.sh`](before.sh): our file `five` with its mend sits among five of the outside bot, of `second` or of `small`. 2,000,000 hands a table are played before the flop, every spot is counted, and each is judged by play-outs to the end of the hand (`strong_map --part before`), 4,000 a move and more for frequent spots. A spot that came up fewer than 200 times is taken by chance and counts for 200. Asked are the four helpers of tonight's exam (`near`, `elder`, `other`, `coarse`) and `five` itself. The moves are picked on other draws than those that pay. No all-in. Seeds 1,323,201 to 1,323,203.

## The forms

| | Before the flop it plays |
| --- | --- |
| *today* | the file's own mix |
| **all** | the move with the largest mean lead over the five files, wherever it is ahead of the file's mix |
| **raised** | the same, but only where somebody has raised before it; else the file |

Beside them, as a look: `five` alone as the adviser (what it could find out about itself), the four without `five`, `raised` only where the mean lead is 0.1, 0.25 or 0.5 blinds (do a few moves bring most of it?), and whoever knows the table by heart.

## The rule

Figures in bb/100 over today's mix, the three tables alike ([`before_read.py`](before_read.py), read once, when all three are there).

- **A form goes on** (into the engine, then into whole evenings) if it is ahead by 2.5 errors at the three tables together, by at least +0.5, and behind by 2 errors at no table.
- **Of two that go on** `raised`, unless `all` is ahead of it by 2 errors: it leaves our own play alone where nobody has done anything yet.
- **Nothing goes on** if the larger of the two is under +0.5 with 2 errors added. In between: 2,000,000 fresh hands a table more, both together at 2.7 errors.
- If `five` alone as the adviser wins over 2.5 errors, our file has a plain mistake before the flop, which is worth a look of its own.

**What it can't say.** This is one move at a time: everything after the changed move is played by the file. The lab's form moved otherwise in 31 of 100 hands, which a strong player could turn against us. So a yes here is a yes to building it, and whole evenings decide. Nobody here looks at what such a bot would lose to somebody who knows it.

## What follows a yes: whole hands

The engine can ask there since 01:20 UTC (`adviser-before=raised` or `on`, off unless named; `streets=none`: a bot that asks and never thinks, [`../pieces/README.md`](../pieces/README.md)). [`before_hands.sh`](before_hands.sh) plays both forms over whole hands at the same three tables: our file with the helpers asked at each of its moves before the flop, 4,000 play-outs a move, and the file from the flop on, less the file itself on the same cards (`forks`, 150 pairs a changed move). Seeds 1,323,211 to 1,323,213; how many hands is written here from the practice's noise, before the first counted one, for an error of 0.25 over the three tables. **The form goes into the next candidate** if it is ahead by 2.5 errors, by at least +0.5, and behind by 2 errors at no table. Whole evenings of the whole bot would be too dear for this (every changed move before the flop means 150 hands thought through to their end), so after that the next exam judges it with everything else. What somebody wins who knows that we do this is measured before anybody is asked to adopt it.

I expect about half of the lab's figure for `raised`, +0.8 one move at a time, because `five` has practised far longer than the lab file, and nothing for `five` alone.
