# A second file for open hands: the kit

**READY FOR THE PR: the second file's kit** (25 December 2026, 19:50 UTC). Nothing is launched, $0 spent. The form stays empty until the lab has chosen it. The last two readings at $0 are in (23:13 UTC): no attacker wins clearly more from a longer training (end of part 1).

**Like you're five.** Our best bot, `big-tree`, plays well against everybody. A bot that practised with bad players takes much more from bad players, but clever ones take much more from it. So it can't be our bot. The new idea is to keep both: the good one plays, and only when everybody still in the hand is surely a bad player, the practised one plays that one hand. This kit makes the practised one at full size.

**Whether the idea works is not decided here.** The lab of the two files decides it tonight (`docs/research/runs/council/two_files/PLAN.md`, on the branch `claude/better-reading-1`), and it chooses the form. If it says no, this isn't bought.

**What is asked for if it says yes:** one training on a rented machine, **about $4, never more than $5.00, under three hours.** It adopts nothing.

| Part | Where it stands |
| --- | --- |
| The form: how often a weak player sits there, and which kinds | **Empty.** The lab chooses it tonight, most likely `TD` or `GR` with a chance of 0.2, perhaps 0.1. **All four kinds are refused** unless a word forces them: such a file has met a relative of every weak table, so only `gut` could judge it, and the council's job refuses a file with fewer than three honest tables |
| The length | **818 million rounds for every chance, about $4** (part 1) |
| The job, with its new stops and measurements | Written and tested (part 2, `tools/full_size/second_job.py`) |
| Both files on one machine | Fits easily (part 4) |
| The dry run of what is new | **Passed at the first try,** on the real engine: the weak tables, all three attackers, a Spot stop with an empty and with a kept disk, and the cut at the cap (`dry_run/README.md`) |
| The launch steps | `LAUNCH.md` |

It is the kit of the training with weak seats (`../weak_seats_full/`, parked) for another purpose. The training is that one's. What differs is below, and a test holds the two configs against each other.

| | The parked kit | This one |
| --- | --- | --- |
| Rounds | 1,190 million (chance 0.1) | 818 million, for every chance |
| The discounts end after | 450 million, 38% | **31% of the training,** as that kit's review asked (370 of 1,190) |
| Files after | 409, 818 and the last | 204, 409 and the last |
| It ends early if | it is too slow or out of time; **a seat among strong players loses too much; an attacker wins too much** | it is too slow or out of time; **or it is broken** |
| Each file meets | R4, `big-tree` and fcpa6 | The exam's three weak kinds, beside `big-tree` on the same cards |
| The last file also meets | the same | fcpa6, off6 and trap6, and `big-tree` in both seatings. All of it is reported and decides nothing |
| The machine's disk | 1,000 MB a second | 1,500, so that a save takes 66 seconds of Google's 120 at a Spot stop |

## 1. The length: 818 million rounds, whatever the chance

**Proposed: 817,750,000 rounds.** The training takes 83 to 98 minutes, the whole job 146 to 161, and it costs **$3.90 to $4.30**. It is the longest that fits under $5 and three hours with some room. **Against the parked kit's 1,190 million it costs 0.1 to 0.8 bb/100 at the weak tables, by the chance: under the 1 that was asked for. Half of it, 409 million, may cost over 1.**

**A practised file needs its rounds more than `big-tree` did.** `big-tree` gained nothing visible after 818 million rounds, and I took that over at first. A test at $0 says that it doesn't carry over by itself (`length/`): one training with nobody weak, one with a chance of 0.2 and one with 0.4, all kinds, 20 card groups, 4 threads. Each file sat at the exam's three weak kinds on the same cards, 24,000 sessions a kind. bb/100, their mean:

| Twice the rounds bring | Nobody weak | Chance 0.2 | Chance 0.4 |
| --- | --- | --- | --- |
| From 1.5 to 3 million | +2.49 ± 0.17 | +5.55 ± 0.20 | +6.73 ± 0.23 |
| **From 3 to 6 million** | +1.64 ± 0.15 | **+3.88 ± 0.18** | **+5.12 ± 0.21** |
| So the last doubling brings, against nobody weak | | 2.4 times as much | 3.1 times as much |
| Each doubling brings, of the one before | 0.66 | 0.70 | 0.76 |

- **Why:** weak players lead it into more situations, 66 and 88 million against 38 million, and each of them wants its own rounds. Most is still open at `amateur` (+5.99 and +8.09 from the last doubling).
- **The practice pays from the start:** ahead of nobody weak by 21.1, 24.1 and 26.4 after 1.5, 3 and 6 million rounds with 0.2, and by 42.4, 46.6 and 50.1 with 0.4 (errors 0.3). These tables are relatives of the practice, so the size of it is too kind. The steps with more rounds are what counts here.

**What that means at full size is an estimate,** and it has a lower and an upper end. Lower: `big-tree`'s own measured step, times 2.4 or 3.1. Upper: the lab's step, faded on to full size, which is 3.8 doublings further (136 times the rounds for ten times the card groups). For `big-tree` this way says 0.34 where 0.15 ± 0.05 was measured, so the upper end is probably too high.

| What a shorter training costs at the weak tables, bb/100 | `big-tree`, measured | Chance 0.2 | Chance 0.4 | Money and time |
| --- | --- | --- | --- | --- |
| 409 instead of 818 million | 0.15 ± 0.05 | 0.4 to 1.0 | **0.5 to 1.8** | $1.10 to $1.30 less, 41 to 49 minutes |
| **818 instead of 1,190 million** | About 0 to 0.1 | 0.1 to 0.4 | 0.2 to 0.8 | $1 to $1.20 less, 38 to 45 minutes |

- **With a chance of 0.1** it lies between `big-tree` and the column of 0.2.
- **The test had all four kinds.** Nobody has read `TD` or `GR` alone over the length. As many seats are weak there, so I take the same figures.
- **All of it counts only in the hands that this file plays.** At a real table that is a part of them, so the cost shrinks with it.
- **The job shows it by itself:** its three files, after 204, 409 and 818 million rounds, sit at the same weak tables on the same cards. If the last doubling still brings 1 bb/100 or more, ask for a longer one.
- **One length for all three chances,** because they are equally fast: the same 6 million rounds took 577 seconds with nobody weak, 651 with 0.2 and 647 with 0.4. An earlier reading with 0.2 was slower, 0.70 of the plain speed. The plan takes that one, 139,000 rounds a second on the big machine. 0.4 was never read with 62 threads. If it is much slower, the first 12 minutes show it.
- **Fewer rounds than planned aren't a drama:** at minute 135 the training ends wherever it is, and `result` asks only under 60% of them.
- **What attackers win doesn't visibly grow with the length.** Four times the rounds, 60,000 deals a file, the same deals for all, bb/100 more than from the file with nobody weak:

| | After 1.5 million | After 6 million | Four times the rounds |
| --- | --- | --- | --- |
| fcpa6, chance 0.2 | +11.0 ± 2.3 | +13.7 ± 2.3 | +2.7 ± 2.9 |
| fcpa6, chance 0.4 | +30.0 ± 2.5 | +29.6 ± 2.5 | -0.4 ± 3.0 |
| off6, chance 0.2 | +18.0 ± 2.3 | +23.1 ± 2.3 | +5.1 ± 2.9 |
| off6, chance 0.4 | +35.3 ± 2.6 | +37.9 ± 2.6 | +2.6 ± 3.1 |
| trap6, chance 0.2 | +21.6 ± 2.3 | +18.6 ± 2.2 | -3.0 ± 2.8 |
| trap6, chance 0.4 | +48.8 ± 2.6 | +36.4 ± 2.4 | -12.3 ± 3.0 |

  The gain at the weak tables grew by 5.3 and 7.7 over the same steps. All of trap6 and off6 was read at 23:13 UTC. Only trap6's -12.3 is clear, and it is good news. off6's +5.1 is 1.8 errors, so a small growth isn't ruled out.
  In the first lab off6 won the most from four of five files, 1.3 to 1.8 times what fcpa6 won.

## 2. The stops, and what is measured instead

**This file never sits down alone.** So a seat lost among strangers and what an attacker wins from it are no reasons to stop. They are its price instead: what a wrong guess about the table costs. The council's settings need that figure, so it is measured, not judged.

| After | It ends if | Why |
| --- | --- | --- |
| 12 minutes of training | Under 91,000 rounds a second | The last file would get under 60% of its rounds. Something is wrong with the machine |
| The first two files | Under 80,000 with the saves counted in | The same |
| | **It isn't clearly (2.5 errors) ahead of `big-tree`, on average over the three weak kinds** | That is all it is for. The lab's files are ahead by 6 to 33 after far less training. So a file without it is broken. **The stop looks at all three kinds, not only the honest ones:** it asks whether the machinery works, and that shows best where the file practised |
| | It can't be played at all, or it makes an illegal move | Broken |
| Spot stops | Under 10 minutes of training are left before the next file | The files so far stay |
| The cap | $5.00. The job asks the cloud program when that is, and ends its training 22 minutes before | Never raise it |

**What is measured, always for the new file and `big-tree` on the same cards:**

| When | What | How much | Error, bb/100 | Minutes |
| --- | --- | --- | --- | --- |
| After every file | The plain file at `formula`, `amateur` and `learned`, as the exam seats them | 100,000 sessions of 300 hands a kind, tuning seed 1,316,632 | 0.20 to 0.30 a kind, 0.15 their mean | 1 |
| After the last | **fcpa6, off6 and trap6**, R4's play before the flop in all three | 300,000 deals a file | About 1.1 | About 10 |
| | The new file alone among five `big-tree`, and one `big-tree` among five of it | 2 million deals each | 0.2 | 2 |

- **All three attackers fit,** so the kit doesn't have to guess which two matter. The lab may still say that one is enough: `attack.attackers` in the config.
- **If one of the last measurements fails, the run still ends well:** the training is paid for by then. `result` then says `ASK THE MANAGER before it plays`, and why.
- **The honest tables stand apart in `result`.** A file learns most about the players that it practised with. After `GR` only `learned` is honest here, after `TD` it is `formula` and `amateur`. If the last file isn't clearly ahead at the honest ones, `result` asks before it plays.
- **`result` prints each attacker's figure, and the cost of an open hand that comes out of it:** the worst one with two errors on top, divided by 5 x 0.65. So 13.4 ± 1.4 bb/100, as off6 won in the lab from `TD` with a chance of 0.2, are 0.05 big blinds an open hand, and 36.5 ± 1.6 from `GR` are 0.12.
- **That is the price for "an attacker's best plan stays under +5 bb/100", and not the one that will be used.** The candidates are held to the same safety as today's bot since 19:59 UTC, and what an attacker is booked comes on top. The council's job sets the price.
- **BR6, the strongest learned attacker, isn't in this job.** On this file it is the first step of the council's job (`council-3`). It took 34 minutes on this machine for `big-tree`, about $0.90, and doesn't fit under $5 with the rest.
- **The lab's plan also wants to know what this file loses among strong strangers,** to limit the share of hands that it may play there. `big-tree` is a near relative, so the seatings here are only a first word. The strangers sit in the council's job.
- **None of it says how good the two files are together.** At the weak tables here the new file plays every hand. At a real table it gets only the open ones.

## 3. The trade-offs, and what they may cost

| Choice | Possible cost, bb/100 | What shows it |
| --- | --- | --- |
| **818 million rounds, not 1,190 million** | **0.1 to 0.4 with a chance of 0.2, 0.2 to 0.8 with 0.4,** at the weak tables, and less at a real one (part 1, an estimate) | The job's own three files at the weak tables |
| **No stop for what attackers win** | None at the table if the council's price covers it. **At full size it may be higher than in the lab,** and then the council opens later and the gain shrinks | The three attackers on the last file. The council's settings have to be made from this file's own figures, not from the lab's |
| It learns another game than the strong players' | In the lab, alone among strangers: 0.1 to 1.8 with a chance of 0.1, and with 0.2 **1.8 (`TD`) and 9.7 (`GR`)**. It counts only in hands that the council opens by mistake | The two seatings beside `big-tree` |
| The weak players are our own models of people | Unknown. Real people may err differently. **Some of the exam's weak kinds are relatives of the practice table** (`../weak_seats/REVIEW.md`), so the gain is too kind there | The honest tables, which `result` prints apart. The folk and `gut` sit in the lab and in the council's job |
| One training, one seed | About 0.3 at the weak kinds, 1.3 for an attacker (measured in the lab) | Nothing here |
| 200 card groups, one tree, lagging copies | As in `big-tree`. Both files have them | `../full_size/PLAN.md` |
| 300,000 deals an attacker, not 600,000 | An error of 1.1 instead of 0.8. With two errors on top the price of an open hand is 0.002 big blinds higher, so the council opens a little later | The error itself |

**Over the line of 2: nobody knows what attackers win from this file at full size.** In the lab off6 won 13.4 more from `TD` with a chance of 0.2 and 36.5 more from `GR`. That is why it never plays alone, and why its price is read before it plays at all.

## 4. Both files on one machine, for the council's job afterwards

**Yes, easily.** The council's job rents the same machine, with 134 GB of memory.

| | Raw | In the small form |
| --- | --- | --- |
| `big-tree` | 16.5 GB | 0.99 GB, made and checked (`../../exam/after2/RESULTS.md`) |
| The second file | 16.5 GB, the same to a few bytes: it is the same tree | **1.2 to 1.8 GB, an estimate** |
| **Both** | **33 GB** | **About 2.5 GB** |
| The card tables | Once for both files: they sort cards the same way | The same |

- **All programs share the raw files.** They are mapped, not copied. The last job had seven such files in memory at once, 101 GB, on this machine. So the raw files do, and nothing has to be made small for the council's job.
- **The small form's builder takes this file as it is.** Tried on the length test's three files (`trainer small look`, `make`, `check`): all 919,740,575 numbers of each came back the same.
- **A practised file gets less small,** because weak players lead it into more situations. In the length test 129 MB with nobody weak, 162 with a chance of 0.2 and 182 with 0.4. Without the index, which is the same for all, that is 1.5 and 1.8 times as much. From there comes the estimate. A longer training fills the plain file too, so the real one is more likely at the lower end.
- **Where the small form matters is the owner's own computer,** where both files have to lie beside each other.
- **It costs the council's job a minute or two more** to fetch the second file from the bucket.

### Does the training itself fit, now that weak players lead it into more places?

**Yes, and it can't run out later: all of the memory is taken and written before the first round,** also the places that nobody ever meets. The job refuses a config that doesn't do so.

| The whole table, every place touched | Counted by the layout itself (`trainer size`) |
| --- | --- |
| Numbers | 8,250,834,215 places x 12 bytes = **99.0 GB** |
| The rest: 24 bytes for each of 19.3 million decision points, the card tables, the threads' own copies, the program | 11.8 GB at the most in `big-tree`'s training, measured |
| The weak players, once for all threads | 0.13 GB, measured on 4 threads |
| **In all** | **110.9 GB of the machine's 134.8. 24 GB stay free** |

- **A strategy file and a save add nothing:** both are written block by block, and the system's own cache for them takes only what is free. `big-tree`'s training wrote four files and its saves on the same machine.
- **Measured in the length test:** with 0.4 the training met 2.3 times as many places as with nobody weak (88 against 38 million), and stood at 12.57 GB against 12.56, both with every place written first.
- **Why the lab's small machines were killed:** with 60 card groups the whole table takes 30.6 GB, and they have 15. Without weak players a short training met few enough places to fit.
- **137 GB is the next tree's saved state,** in a tree with 38% more places. That one isn't trained here. This training's is 99 GB.
- **If the sum were wrong after all,** the trainer would die while it takes its memory, before the first round: about 25 minutes after the start, **about $0.65**, and a little more if `tools/cloud` tries again. Nothing would be trained, and no result would be wrong.

## 5. The four safeguards

1. **Trade-offs:** part 3.
2. **The free check:** the two-files lab, at $0. It meets weak kinds, strangers and three attackers, and its rule stands on its own page. This kit can't be launched before it: `prepare.py` refuses without the form and the name of the page that says yes.
3. **Coverage:** this job meets three weak kinds, `big-tree` and three attackers, two of them with bets off the menu. No strangers, no `gut`, no folk and no council. These are in the lab and in the council's exam.
4. **An independent review** isn't needed under $10. The parked kit had one, and so had the next tree's (`../weak_seats_full/REVIEW.md`, `../../next_tree/full_size/REVIEW.md`). What they asked for is in the job.

## Files

| | |
| --- | --- |
| `tools/full_size/second_job.py` | The job: `tools/full_size/job.py`'s training, with these stops and measurements |
| `tools/full_size/second_file.py`, `tests/test_second_file.py` | This kit's config and what `result` says, and the tests on a stand-in program |
| `form.json`, `second-file-full.json` | The form (empty until step 0), and the plan |
| `prepare.py`, `cloud-second-file-1.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |
| `length/` | The length test: its plans and figures |
| `engine/crates/trainer` | The rented machine's program. New: `trainer exam`, the exam's own program inside it |

**Seeds.** From the block 1,318,276 to 1,318,295 (`docs/research/seeds.json`, "hands-file-3"), from which nothing has been trained for money: the training 1,318,276, its two seatings beside `big-tree` 1,318,279 and 1,318,280, the invented weak players 1,318,281, the attackers' deals 1,318,282, the dry run 1,318,283 and 1,318,284, the length test 1,318,285 to 1,318,288. The weak tables have the exam's tuning seed 1,316,632, which a small whole run of the exam used before; no tuning seed is free any more. No judging, sealed or held-out seed is used.
