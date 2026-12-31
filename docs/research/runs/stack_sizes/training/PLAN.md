# Our file at other stack sizes: the training (30 December 2026, 06:47 UTC)

**Ask for $4.00 at the most, about $1.70 expected: one training of `five`'s tree with 50 big blinds. Not yet for 200 blinds: $12.00 at the most, about $9.15 expected, and three free readings can still say no to it. Together $16.00.** Nothing is launched, nothing is rented, $0 so far.

**ANSWER FOR 50 BLINDS (30 December, 20:12 UTC): NOT BOUGHT.** The free check says GO for the free file `free50`. The finer of two files leads by only 0.60 ± 0.61 when both think, and 0.5 and two errors were asked, so the owner isn't asked for the paid one ([`free_check/README.md`](free_check/README.md)). The programs and the dry run stay as they are.

**Changed after a fresh reading ([`REVIEW.md`](REVIEW.md), 30 December, 10:35 UTC), decided by the manager at 10:47 UTC, before any row of the free check was read:** the free check's GO speaks for the free file, `free50`, which then goes on the shelf for nothing. The owner is asked for the paid file only if the finer of two files of one tree still leads by at least 0.5 bb/100, and by 2 errors, when both think (`think100` in [`free_check/README.md`](free_check/README.md), 480 numbers a table and file instead of 120). `four-flopturn` was such a pair and led by nothing. The programs lie in `tools/full_size/`, the dry run passed twice, [`LAUNCH.md`](LAUNCH.md) has the steps.

## Like you're five

Our bot has a book. All the stories in it are about players with 100 chips. At real tables one player in three has fewer than 70. So we print a second book, for 50 chips. It is thinner, so it is cheap: about $1.70. The book for 200 chips is very thick. It costs about $9, it is too big for a small Mac, and against weak players the lab's 200-chip book did *worse* than our old one. So: the thin one first, and the thick one only if some free tests like it.

## The answers in short

| | |
| --- | --- |
| **1. The job** | Two jobs, not one. 50 blinds: 409 million rounds, about 70 minutes, **about $1.70, cap $4.00**. 200 blinds: 1,636 million rounds, about 4 h 45 min, the dearer machine, **about $9.15, cap $12.00** |
| **2. Which depths** | **50 first.** It takes away about half of what the wrong depth costs at old recorded tables. 40 and 60 instead bring a little more for twice the money. 150 is worth as much as 200 and costs a quarter less. A file for 30 or 25 blinds costs **$0**, on a free machine |
| **3. In play** | The switch works with six different stacks. Council and thinking stand on it: the lab's shelf is built and proved since 06:39 UTC, 1,000 hands without one difference. The mend for big raises doesn't: it is silent away from 100 blinds, today as well |
| **4. The free check** | Half of it is there. **Missing before any money: attackers at 50 blinds, and `five`'s own tree there.** One free machine, an evening |
| **5. The exam** | At 50 blinds about 190 core hours, 3 hours on 18 free machines. At 100 blinds the new bot has to make the very same moves, so a test replaces the exam there |
| **6. Before the launch** | The free check, the dry run, a fresh reader, the owner's yes. In that order |

**WATCH, two things that the finding hides:**

- **The price at 50 blinds is flattered.** All lab files had the same 20 million rounds. The 50-blind tree has 3.6 times fewer places, so each of them was practised about three times as often as in the 100-blind file in the same chair. A part of +4.82 (+3.58 with the thinking) is practice, not depth. **I expect 2 to 3 bb/100 among strangers at full size, not 3.6** (my guess, from what a doubling of practice was worth in other tests). At 200 it is the other way round: each place was practised less than half as often, so 5.72 is held down. A cheap test: `o50` once more with 7 million rounds, a third of the time, in the same chair.
- **The 200-blind tree doesn't fit beside `five` on a Mac with 8 GB.** The small file does (1.9 GB), but the program keeps the tree itself in memory, and that takes 4.0 GB, 5.3 while it is being built (the lab's count of 06:16 UTC on `claude/stack-sizes-1`, `results/shelf/tree-memory.txt`; my own, without the searcher's part, says 3.2). Today's whole bot takes 2.7 GB (measured on this machine). With 50 blinds beside it about 3.3, with 200 as well about 9. A cure would be engine code: the tree read from the disk, or a leaner tree. I haven't touched it.

## 1. The job

**Your counts are right,** all six of them. My sums (`price.py`, `prices.txt`):

| | **50 blinds** | `five`, for comparison | **200 blinds** | 150 blinds |
| --- | ---: | ---: | ---: | ---: |
| Places | 1,784,165,459 | 5,496,955,745 | 13,865,702,671 | 9,688,584,067 |
| Memory while it trains | 35 GB | 80 GB | 186 GB | 133 GB |
| Machine | c4a-highcpu-64, as `five` | the same | c4a-standard-64 | c4a-standard-64: too tight for the small one |
| Rounds a second, saves counted in | 185,000 | 148,500 (measured) | 121,000 | 125,000 |
| **Rounds** | **409 million** | 818 million | **1,636 million** | 1,227 million |
| Practice a place, against `five` | 1.24 | 1 | 0.86 | 0.88 |
| Training / all of it | 37 / 68 min | 92 / 129 min | 225 / 283 min | 163 / 212 min |
| **Expected** | **$1.72** | $3.46 (paid) | **$9.15** | $6.87 |
| **Cap** | **$4.00** | | **$12.00** | |
| The file / its small form | 3.6 / 0.24 GB | 11.0 / 0.75 GB | 27.7 / 1.9 GB | 19.4 / 1.3 GB |

- **How I know the speed:** the same trainer on one core, `five`'s menu, two tries each (150: one): at 50 blinds 1.24 times as fast as at 100, at 150 0.96, at 200 0.92 (`counts/speed.txt`). For 150 and 200 I took off another tenth for the larger memory. That tenth is a guess. The same way of reckoning gives $3.45 for `five`, and $3.46 was paid.
- **Your rough sums:** 265 million rounds at 50 is right for as many *rounds* a place. A round at 50 blinds visits fewer places, so for as much *practice* it takes 329 million. At 200 it is 1,897 million, about $10.50. I take 1,636: the last seventh of the practice is worth under 0.1 bb/100.
- **Less at 200?** You asked for as much practice as `five` had, so the plan has it. But half of it, 818 million rounds, would be about $5.50 with a cap of about $8. By what `five`'s own halves were worth at full size (0.10 for the last doubling, 0.20 for the one before, `../../next_tree/long_training/DIRECT.md`) it plays about 0.15 worse. **If 200 is ever bought, I would buy that one.**
- **The bet sizes are `five`'s, word for word.** What an all-in reaches: in an ordinary raised pot of 5.5 blinds it is 8.6 pots at 50, 18 at 100, 36 at 200. At 200 three bets of 1.5 pots, one a street, still use up 173 of the 197 blinds, so the menu carries that far. **One gap at 200:** after a fourth bet of about 45 the only raise left is all in, for 200.
- **At 200 the numbers get a coarser unit** (25, and a floor of 80 million blinds) as in `longer.py`, because the sums grow with the stack and the rounds. That was measured to cost nothing.
- **Two jobs, not one.** One job on the big machine would save about $0.45 and needs a new kind of job. A crash in the long half would put the finished half at risk, and you couldn't stop between the two.

**What is ready here:**

| File | What it is |
| --- | --- |
| `stack-50.json`, `stack-200.json` | The plans as the machine will read them |
| `cloud-stack-50-1.env.example`, `cloud-stack-200-1.env.example` | The settings, without names |
| `tools/full_size/stack_tree.py`, `stack_job.py` | The two programs, there since the fresh reading (`REVIEW.md`) |
| `prepare.py`, `LAUNCH.md` | The launch's steps on the owner's Mac |
| `tools/full_size/tests/test_stack_tree.py`, `fake_stack.py` | The tests: only the stack and what hangs on it differs from `five`'s plan; time, cap, disk and memory fit; the whole run and its stops; the launch's steps |
| `dry_run/rehearse.py` | The dry run. What came out: `REVIEW.md` |
| `price.py`, `counts/`, `depths/` | The sums, the counts of places and speeds, the recorded depths |

**The kit that trained `five` can't be used as it is.** After its first file it plays matches with `table-match`, and that refuses two files with different stacks (`engine/crates/blueprint/src/table_match.rs:353`). The run would have failed on paid time, after about half an hour. No engine code has to change: `trainer exam play --stacks` can do it, and it is on main. So the new job does this:

- **After each file:** the new file and `five` in the same chair among five of `five`, everybody with 50 (or 200) blinds, 100,000 sessions. If the new one isn't clearly ahead there, something is broken and the run ends.
- **After the last file:** the three weak kinds, only reported.
- **The attackers wait for a free machine.** They would stop nothing, and here they cost paid minutes.

Tried on this machine at 05:40 UTC with the real program and two tiny files (5 card groups, 300,000 rounds, 50 and 100 blinds): it trains the 50-blind tree with exactly the counted places, plays all four tables with 50 blinds, and fcpa6 plays against both files.

**The dry run** (about 30 minutes on 4 free cores, only after the braver exam is whole): the real job in small, with 5 card groups. Machine 1 reads the speed, writes its first file, plays its chair and is stopped as Google stops a Spot machine. Machine 2 starts with an empty disk, takes everything back from the stand-in bucket and runs to the end. Then the sha256 of every file, the places, the stack in each header and the small form are checked. Once for 50. For 200 again with 2 card groups, because 5 don't fit into 15 GB.

**What can go wrong on the paid machine:** it is slower than reckoned (under 100,000 rounds a second in the first minutes at 50 blinds it stops itself, about $0.65 gone); Google takes it (the disk stays, 90 minutes to spare under either cap); at 200 a saved state takes 37 minutes to reach the bucket and about 75 of the 120 seconds that Google gives.

## 2. Which depths

**How deep people really play.** I counted 388,662 recorded hands with six players (real money, 1 to 10 dollars a big blind, five sites, July 2009, [Zenodo record 13997158](https://zenodo.org/records/13997158), CC BY 4.0). Only sums left the program, no names (`depths/`). What a player plays for at the first move, own stack or the deepest other one, whichever is less:

| Blinds | under 25 | 25 to 35 | 35 to 71 | 71 to 95 | **95 to 122** | 122 to 141 | 141 to 225 | over 225 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Share | 13% | 10% | 13% | 7% | **37%** | 7% | 11% | 2% |

- **So 36% belong to a file for 50 or less, 51% to `five`, 13% to a deep one.** Between 40 and 60 blinds alone, your "short", sit only about 8%. The short players of 2009 sat down with 20 to 30.
- **Today that is different.** Tables where you may sit down with 20 are rarer: one site's ordinary tables ask for [40 to 100 blinds](https://en.wikipedia.org/wiki/Buying_in_%28poker%29), another's fast tables [40 to 100 too](https://somuchpoker.com/news/top-5-best-sites-with-fast-fold-poker). These are second-hand pages, and nobody publishes shares by depth. So I reckon with three crowds: everybody, from 20 up, from 35 up.

**What each set of files would leave of the price,** bb/100 averaged over those depths. **This is a model, not a measurement:** 3.58 for a file that is one doubling too deep, 4.25 for one doubling too shallow (a guess with the thinking), and the price grows with the distance to the power 1.5.

| Files at | Everybody | From 20 up | From 35 up | Extra money, expected |
| --- | ---: | ---: | ---: | ---: |
| 100 (today) | 3.7 | 2.9 | 1.4 | |
| **50 + 100** | **1.8** | **1.4** | **0.9** | **$1.72** |
| 40 + 60 + 100 | 1.3 | 1.0 | 0.9 | about $3.60 |
| **30 + 50 + 100** | **1.0** | **0.9** | **0.9** | **$1.72: the 30 is free** |
| 50 + 100 + 150 | 1.4 | 0.9 | 0.4 | $8.59 |
| 50 + 100 + 200 | 1.4 | 0.9 | 0.4 | $10.87 |
| 30 + 50 + 100 + 150 | 0.6 | 0.4 | 0.4 | $8.59 |

- **50 is the best first dollar** in every crowd.
- **40 and 60 don't pay.** The second dollar goes further in a file for 30 or 25 blinds. `five`'s tree with all 200 card groups takes 9.2 GB there (7.2 at 25), which fits a free machine: about 3 hours, $0.
- **At tables from 35 blinds up a deep file is worth as much as the short one,** about 0.5. But it costs four to five times as much, and it has the bad sign at the weak tables.
- **150 or 200: the same worth, 150 is cheaper** ($6.87 against $9.15) and lighter on a Mac (about 4 GB more instead of 6).
- **What the lab can say about how far a file reaches to its sides: nothing yet.** Its rows `75`, `150` and `mix` are written and have seeds, and none has been counted. They decide between 150 and 200, and they test my model.

## 3. In play

- **Which depth counts with six stacks:** at every decision, the smaller of my own stack at the start of the hand and the deepest of the others still in. The nearest file by ratio answers: up to 70 the 50, from 71 to 141 `five`, above that the 200.
- **At the recorded tables** (98,433 hands): all six in one band in only 7% of the hands. Before the flop somebody else still in plays for another band at 43% of the decisions, after it at 10%. Three flops in four are pots of two, and there the depth is exact.
- **The file can change in the middle of a hand,** at 2% of the decisions. The next one reads the whole hand anew. Nobody has measured what that costs.
- **What the switch doesn't cure:** a player with 20 shoves, a deep one is still in behind us, and our file reads "all in for 100". That was a third of all all-ins faced before the flop. I reckon 0.3 to 0.6 bb/100 for it, very roughly. A cure is engine code.

| Part of the bot | Does it stand on several files? |
| --- | --- |
| **Thinking** | Yes, a searcher for each file |
| **Council** | Yes: `shelf:LIST` gives one council, one set of notes and accounts, and each hand asks its own file (`claude/stack-sizes-1`, ab83833e0). **Proved on lab files:** 1,000 hands with the council and the thinking on, 1,422 moves of ours, none differs from the plain files'. Off unless named, and not on main yet. An exam can't write the list of books by itself yet: somebody has to put it on each machine |
| **The mend for very big raises** | **No.** It was learned beside `five`, belongs to that one file, and is silent unless everybody has 100 blinds (`engine/crates/search/src/patch.rs`). So nothing gets worse than today, and nothing better |

**Does each file need its own mend?** Probably at 200, where a raise to 60 isn't all in. At 50 hardly: a raise that big is all in, and the file knows that one. Making one takes about 150 minutes on a free machine, **but first the engine must learn it:** the stack is a fixed number in `patch.rs`, used in about twelve places. That is a change for its own page, with tests, not for this training.

## 4. The free check before paying

| At 50 blinds | |
| --- | --- |
| Strangers, three weak kinds | There: +4.82 ± 0.42 and +4.20 ± 0.40 |
| The same with the thinking on | There: **+3.58 ± 0.84** and +0.96 ± 0.69. Behind at `formula`: -1.69 ± 1.19 |
| The luck of a training | There, at 100 blinds: 0.10 ± 0.47 and 0.43 ± 0.51 |
| **Attackers with bets off the menu** (fcpa6, off6, wide-T at 50 blinds) | **Missing.** Safeguard 2 asks for them |
| **`five`'s own tree at 50,** against the real `five` | **Missing.** The lab's files have another tree and 30 card groups |
| Equal practice (the WATCH above) | Missing |

**One free machine closes all three:** `five`'s tree at 50 blinds with 90 card groups (10.5 GB) and 161 million rounds, as much practice a place as `five` had. About 3 hours of training, then about 3 of counting, in one chair with the real `five`. **The rule, written now:**

- **Go:** at least 1.0 ahead among strangers, by 2.5 errors; at no weak kind clearly more than 2 behind; fcpa6 and wide-T win no more than 5 and 20 more from it than from `five` at 50 blinds.
- **Else no launch,** and $0 is spent.
- **This file is also the free alternative.** If it closes most of the hole, the paid one only adds finer cards and somewhat more practice. I guess 0.3 to 0.7 bb/100 for that. For $1.72 I would still buy it.

**At 200 blinds, before anybody is asked:** the thinking there (being counted), `o200long`, and the weak tables with the thinking on. **As it stands a file for 200 would fail the exam:** `learned` -10.4 ± 1.7 and `formula` -4.4 ± 1.4, where -2 is allowed.

## 5. The smallest honest exam

**At 100 blinds: no exam.** The whole bot with the shelf must make the same moves as today's best at every decision, on thousands of hands with everybody at 100. One difference is a fault. The lab has shown that on 1,000 hands with its own files and without a mend. With `five` and its mend on the shelf it still has to be done.

**At 50 blinds,** the whole new bot against today's best in the same chair, on the same cards, two tests:

| Table | Who | Hands a test |
| --- | --- | ---: |
| Strangers | Three of our own that practised at 50, each with other card groups, and two with another tree. Trained first on the free machines, 1 to 2 hours. Files of ours that sort cards like ours don't count | 70,000 for each bot's thinking |
| Weak | `formula`, `amateur`, `learned`. The learned ones come from people with 50 to 250 blinds, so they may sit here | 45,000 a kind and bot |
| The other seat | One stranger among five of the new bot, and among five of today's best | 50,000 |
| Attackers | fcpa6 and wide-T at 50 blinds, against the new bot and against **today's best**. The fixed file R+ knows only 100 blinds, so "from R+" means nothing here | as in the exam |
| Mixed table | Every seat its own stack, drawn as at the recorded tables. Only a limit: not clearly behind | 50,000 |

- **What it can see:** an error of about 0.5 a test among strangers. If the file is really 2 ahead, it wins both tests clearly 9 times in 10; if 1.5, about half the time.
- **What could stop it:** `formula`, the kind where the lab reads -1.69 ± 1.19 with the thinking. All in all I give it 6 or 7 chances in 10.
- **Time:** about 190 core hours, so about 3 hours on 18 free machines after the strangers are trained. At 200 the luck is two to three times as large: 5 to 6 hours for twice the error. All of it reckoned from the lab's spreads and `five`'s exam, not tried.
- **BR6** can run in a 50-blind tree (about 43 GB, a rented machine, about $1 by my guess) but has nothing to be compared with. At 200 it would need about 490 GB, which nobody here has.
- **The seeds of the judging are yours to give.**

## 6. The four safeguards

**Trade-offs**

| What we save on | It may cost, bb/100 | Who would see it |
| --- | --- | --- |
| No file for 200 or 150 now | As today: about 0.4 to 0.5 over all recorded tables, about 5 at the deep ones. **Over the line, so the owner hears it** | The lab, then an exam at 200 |
| 50 alone, not 40 and 60 | 0.1 to 0.4 (the model) | Lab row `75` |
| 409 million rounds, not 818 | Under 0.1. 818 would be about $2.65 | Nobody by itself |
| No mend for big raises at 50 | As today. **Unknown, so over the line: the owner hears it** | fcpa6 and wide-T in the exam |
| No BR6 at the new depth | **Unknown, the owner hears it** | Nobody. LBR6 sees a part |
| A short all-in with a deep player behind is still misread | 0.3 to 0.6, as today | The mixed table |
| One training, no repeat | About 0.5 (the lab's check) | The exam judges this very file |

**The free check:** part 4. **Coverage:** the paid run itself meets only copies of `five` and the three weak kinds (who do bet sizes that aren't on the menu); strangers and attackers come in the free check before it and in the exam after it. **Not covered by anybody:** an attacker who plans a whole session against the council at 50 blinds.

**The independent review:** the two trainings together ask for $16, over $10. So a fresh reader gets this page and the code **before the first launch**, also if only the $4 is bought. Splitting it to get around the rule isn't allowed.

**Before the launch, in this order:**

1. The free check (one free machine, about 6 hours, $0), by the rule above.
2. The drafts go to `tools/full_size/`, the seeds 1,320,781 to 1,320,790 into `docs/research/seeds.json` (free in the registers of the 25 newest branches; 1,320,781 and 782 for 50, 785 and 786 for 200, 789 and 790 for the dry run). Then the dry run.
3. The fresh reader, and the answers to what they find.
4. The owner's yes to $4.00, and the launch from the owner's Mac. 64 of the project's 72 processors: nothing else of that size beside it.

**The question for the owner, if you want it in one line:** "May we spend at most $4, probably about $1.70, on a second book for players with about 50 chips, if the free test tonight says yes?"
