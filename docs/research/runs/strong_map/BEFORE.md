# Before the flop: do the helper files know better there too?

**READ ONCE, 1 January 2027, 03:42 UTC: both forms go on, `all` in front. Asked before the flop, the helper files win +3.18 ± 0.14 bb/100 over our file's own mix at the three strangers' tables, one move at a time.** That is more than in the lab (+1.96 ± 0.21); for `raised` alone I had expected +0.8, and it is +2.78. It isn't the whole truth yet: after the changed move the file plays on, and whoever knows the asked moves could use them. Whole hands and that price come next, in another way than planned ("What follows now").

| Asked, bb/100 over today's mix | Otherwise in 100 hands | The three alike | Outside bot | `second` | `small` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **all** | 21.3 | **+3.18 ± 0.14** | +0.80 ± 0.20 | +4.50 ± 0.27 | +4.24 ± 0.23 |
| **raised** | 11.6 | +2.78 ± 0.13 | +0.98 ± 0.18 | +3.88 ± 0.26 | +3.49 ± 0.22 |
| all less raised | | +0.39 ± 0.04 | -0.19 ± 0.07 | +0.62 ± 0.07 | +0.75 ± 0.07 |
| *look:* `five` alone as the adviser | 13.7 | -1.27 ± 0.13 | -1.14 ± 0.18 | -1.14 ± 0.24 | -1.52 ± 0.24 |
| *look:* the four without `five` | 21.5 | +3.34 ± 0.14 | +0.70 ± 0.21 | +4.69 ± 0.27 | +4.62 ± 0.24 |
| *look:* `raised`, a mean lead of at least 0.1 blinds | 6.2 | +2.64 ± 0.13 | +0.89 ± 0.18 | +3.72 ± 0.26 | +3.31 ± 0.22 |
| *look:* ... 0.25 blinds | 2.8 | +2.36 ± 0.12 | +0.97 ± 0.17 | +3.38 ± 0.26 | +2.72 ± 0.21 |
| *look:* ... 0.5 blinds | 1.0 | +1.56 ± 0.11 | +0.71 ± 0.14 | +2.30 ± 0.23 | +1.68 ± 0.18 |
| *look:* who knows the table by heart | 23.3 | +7.94 ± 0.24 | +8.51 ± 0.39 | +8.09 ± 0.48 | +7.22 ± 0.36 |

- **Where it comes from** (`all`): facing a raise +2.03 ± 0.10, a second raise +0.56 ± 0.07, where nobody has done anything +0.39 ± 0.04, a third raise or a later one +0.19 ± 0.06.
- **Few moves bring most of it.** Only the moves that lead by a quarter of a blind or more, in 2.8 of 100 hands, win +2.36: three quarters of everything with an eighth of the changes.
- **Our file has no plain mistake before the flop:** asked about itself alone it loses. What is won, is won by knowing that the others aren't copies of us.
- At the outside bot's table the gain is about a fifth of that at the two others, and opening otherwise loses there (-0.19 ± 0.07). It bets other sizes and plays closest to us.
- Rows: `docs/research/runs/queue/rows/before-{outside,second,small}-18.tar.xz` on `claude/next-tree-lines-4`; 2,000,000 hands and 4,473 to 5,245 judged spots a table.

## The plan as it was written beforehand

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

## What follows now (written 1 January 2027, before any counted whole hand)

Asking live, as planned below, costs more than 11 seconds of a core for each hand (my practice: 46 minutes for less than 400 hands). Whole hands with an error of a quarter of a blind in 100 would need some 240 core hours, and nobody could ask what an enemy wins who knows the answers. But the answers don't depend on who sits there: they are a list. So they are worked out once and kept beside the file, as the mend for big raises is:

- `search::book_maker` with its example `book`, from the lab's work on a book that leans (`docs/research/runs/book/README.md` on `claude/mixed-pots-1`), makes such a list for a finished file: by asking (`book ask`: the move with the largest mean lead over the five files), or by practising (`book lean`: against a table where each of the others is one of the five files with chance p, and else somebody who learns to beat us). A file is read with it by the word `read=...+book:PATH`.
- **Then whole hands are nearly free** (`book table`: all 169 starting hands at once, each of our moves before the flop, at the strangers' real tables), and so are the two enemies: one who learns to beat exactly this play (`book attack`), and the exam's attackers, who know the whole file by heart.
- None of the strangers, whose tables judge, is asked or practised against.

The live way isn't played. Its kit ([`before_hands.sh`](before_hands.sh)) stays for comparison.

## What was to follow a yes: whole hands with live asking (not played)

The engine can ask there since 01:20 UTC (`adviser-before=raised` or `on`, off unless named; `streets=none`: a bot that asks and never thinks, [`../pieces/README.md`](../pieces/README.md)). [`before_hands.sh`](before_hands.sh) plays both forms over whole hands at the same three tables: our file with the helpers asked at each of its moves before the flop, 4,000 play-outs a move, and the file from the flop on, less the file itself on the same cards (`forks`, 150 pairs a changed move). Seeds 1,323,211 to 1,323,213; how many hands is written here from the practice's noise, before the first counted one, for an error of 0.25 over the three tables. **The form goes into the next candidate** if it is ahead by 2.5 errors, by at least +0.5, and behind by 2 errors at no table. Whole evenings of the whole bot would be too dear for this (every changed move before the flop means 150 hands thought through to their end), so after that the next exam judges it with everything else. What somebody wins who knows that we do this is measured before anybody is asked to adopt it.

I expect about half of the lab's figure for `raised`, +0.8 one move at a time, because `five` has practised far longer than the lab file, and nothing for `five` alone.

**08:41 UTC, added after the reading: most of this lead is about sizes.** claude/next-tree-1 has split these rows by the size of the move ([HELPS.md](library/HELPS.md#to-the-manager-what-this-means-for-the-list-before-the-flop-and-for-five-itself)): +1.88 ± 0.10 of `raised`'s +2.78 ± 0.13 are big re-raises, which the strangers never learned to answer; against files that know such sizes nothing of them is left. So the figures above are right for these three tables and say too much about strong players who know an answer to every size. [The pages made from it](../book/REAL.md) are split the same way.
