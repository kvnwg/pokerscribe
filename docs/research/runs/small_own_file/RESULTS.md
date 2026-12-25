# Our own files made small: the results

25 December 2026, $0. **Our files become 9 to 23 times smaller, and not one answer changes.** All 2,548,872,495 numbers of a lab file with our bigger bot's own tree came back the same.
**The bigger bot's own file is made too: 0.99 GB instead of 16.5,** on the rented machine, all 8,250,834,215 numbers asked and none different (`../exam/after2/RESULTS.md`). This page was written before that. Its estimates stand beside the result.

- **Same name in our programs:** `blueprint:FILE?tables=DIR`. The first bytes say which kind of file it is. Old files play as before.
- **Nothing is adopted here.** It is a way to store a file, not a new version of a bot.
- **The next step** is the owner's: `docs/PLAY_OUR_BEST_BOT.md`, four steps on the Mac, and four on a PC after the bot has come to the Mac.

## How small?

| | The play table's small bot | Lab file, the bigger bot's tree, 60 card groups | `big-tree` itself, 200 groups |
| --- | --- | --- | --- |
| Before | 320.8 MB | 5,097.7 MB | 16,501.7 MB |
| **Small** | **36.4 MB** | **219.3 MB** | **0.99 GB.** Expected were 0.8 to 1.9, most likely 1.3 |
| Times smaller | 8.8 | 23.2 | 9 to 20 |
| Situations never reached in training | 88.8% | 92.2% | 84 to 90%, estimate |
| Reached, always one move | 6.8% | 4.6% | |
| Reached, mixed | 4.4% | 3.2% | |
| Index | 23.0 MB | 64.0 MB | 64.0 MB. Known: it is the same tree |
| Which groups were reached | 1.1 MB | 15.6 MB | |
| Which moves are played | 2.9 MB | 29.7 MB | |
| The numbers | 9.4 MB | 110.0 MB | |

- **Why the big file shrinks less than the lab file:** it was trained for much longer, so more of it is filled.
- **The estimate is the README's, with one change.** A mixed row holds 1.47 numbers in the lab file, not 1.25 to 1.35. That moves the upper end from 1.8 to 1.9 GB.
- **The tree is surely the same:** its numbers with 200 groups, 8,250,834,215 of them, give the big file's size to the byte.

## Is it exactly the same?

| Proof | What was compared | Small bot | Bigger tree |
| --- | --- | --- | --- |
| **Every number** | Each number of the old file asked in the new one, alone and with its whole decision. Nothing more is in the new one | 160,397,865, **0 different** | 2,548,872,495, **0 different** |
| **The old file again** | `undo` gives the same sha256 | yes | yes |
| Council sessions | Three weak tables and the strong one, 40 sessions of 300 hands each | 160, **0 different** | 160, **0 different** |
| Strong tables | The file among five of another file, and the other way round | 800, **0 different** | 800, **0 different** |
| Attacker `fcpa6` | 2,000 deals, one by one | **0 different** | **0 different** |
| Attacker `wide-T` | 100 deals, one by one | **0 different** | **0 different** |
| BR6 | It learns against the file, 200,000 rounds. The response file, and what it wins in 100,000 hands | **the same file, the same result** | not run |

- **A third file has 200 card groups, as `big-tree` has.** It lies on a small test tree: 23,125,169 numbers asked, 0 different.
- **The old file was played by the old programs,** built before the small form existed. So this also shows that nothing changed for ordinary files.
- **"The same" means to the last digit.** Left out are clocks, memory and file names, nothing else.
- **The storage rule in `CLAUDE.md` asks for BR6 and wide-T.** Both see a strategy only through its numbers. All numbers are the same, so the two are the same by construction. The small runs above show it. They say nothing about how strong the file is.
- **BR6 wasn't run on the bigger tree.** It needs every number several times in memory, more than this machine has.
- **The council really played:** in 158 of the 160 sessions with the small bot, and 146 of 160 with the bigger tree, it ended with another result than the file alone.
- **The attackers ran on one thread.** With more, the last digit of a sum moves from run to run with any file. In the speed runs below, on four threads, wide-T's sums differ by at most 4 parts in 10^16, and the old
  file differs from itself just so.
- **The seeds** are tuning seeds. No sealed people, no held-out tables.

Files: `proof/`. Programs: `prove.sh`, `same.py`, `blueprint small check`.

## How fast is it?

One free machine (4 cores, 16 GB), nothing else running, the bigger tree's lab file. "6 GB free": another program held the rest. Seconds, 4 threads:

| | Old, 16 GB | **Small, 16 GB** | Old, 6 GB free | **Small, 6 GB free** |
| --- | --- | --- | --- | --- |
| **The council, 12 sessions of 300 hands**, nothing read before | 41.7 | **30.7** | 40.8 | **32.9** |
| The same again, right after | 35.8 | **35.4** | 41.5 | **36.5** |
| The file alone, 2,000 sessions, nothing read before | 12.5 | **13.7** | 15.7 | **10.1** |
| The same again | 11.6 | **10.4** | 14.2 | **8.7** |
| wide-T, 60 deals, nothing read before | 24.3 | **25.9** | 25.7 | **22.6** |
| The same again | 24.5 | **23.5** | 29.7 | **27.5** |

- **Level where both files fit into memory, a bit faster where memory is short.** Such times move by 5 to 15% from run to run, so single differences here mean little.
- **The gain should be larger for `big-tree`.** Its old file has 16.5 GB and doesn't fit. This lab file has 5.1 GB and nearly does.

**One question** at a random decision that training reached, in memory, in microseconds, one thread, mean of two runs with 3,000 questions each:

| | Before the flop | Flop | Turn | River |
| --- | --- | --- | --- | --- |
| One card group, old | 1.9 | 2.0 | 1.3 | 0.8 |
| **One card group, small** | **0.9** | **0.9** | **0.8** | **1.2** |
| All groups of the decision, old | 1.1 | 1.1 | 1.0 | 0.8 |
| **All groups, small** | **1.5** | **1.2** | **1.1** | **1.8** |

- **The council asks for all groups at once.** It stays within about a microsecond of the old file.
- **With 200 groups, as in `big-tree`,** on a small test tree whose file has only 46 MB: all groups in 0.9 to 1.4 microseconds, old 0.1 to 1.1. One group in 0.1 to 0.3, both alike. That is the hardest case for the small form, because the old
  file fits into the processor's own memory there. **The council as a whole is level:** 12 sessions in 17.5 ± 1.2 seconds, old 19.3 ± 0.9, eight runs each.

Files: `speed/`. Programs: `speed.sh`, `engine/crates/blueprint/examples/small_speed.rs`.

## The play table

`table.py` plays 100 hands at the window's own table: the chairs, names and adviser of `app/play/bots.py`, and a simple player in place of the window. Bigger tree's lab file, 4 cores.

| The council in all five chairs | Old, 16 GB | **Small, 16 GB** | Old, 6 GB free | **Small, 6 GB free** |
| --- | --- | --- | --- | --- |
| Opens in | 14.3 s | **11.0 s** | 11.4 s | **8.7 s** |
| A bot thinks: half of the moves are done in | 1.4 ms | **1.6 ms** | 1.4 ms | **1.7 ms** |
| 95 of 100 moves | 66 ms | **68 ms** | 65 ms | **98 ms** |
| The longest of 852 | 0.37 s | **0.50 s** | 0.54 s | **0.52 s** |
| The advice to the player, the longest of 288 | 5 ms | **5 ms** | 5 ms | **8 ms** |
| The table's own memory | 1.05 GB | **1.05 GB** | 1.05 GB | **1.05 GB** |

- **Every move, every card and every piece of advice is the same with the small file.** Also with the council in some chairs, and with the file alone.
- **The memory is the betting tree,** and that is `big-tree`'s own tree. So the big file should also take about 1.1 GB, plus the pages of the file that were asked for. Those the computer can put aside at any time.
- **A bot's thinking stayed under 0.6 seconds,** so nobody at the table will notice it. With 200 card groups instead of 60 it may take a little longer. Not measured.
- **With only 2 GB free it plays the same way:** opens in 9.7 s, the longest thought 0.33 s. The old file, two and a half times larger than that memory, did as well here (11.8 s, 0.45 s). A few people's hands touch only a small part of a file.
- **The real window too:** opened on Linux by the command that `run_mac.sh` runs, with the small file and the council. 16 hands were played in it by key presses, without a problem. No Mac was near.

## Packing whole blocks

Not worth it (`README.md`, at the end). A general packer would save about another fifth and must unpack a block for every question.

## Does today's council still play its very hands with this build?

**Yes. All 14 tables, 528 sessions, are the same to the last digit** as with the build the council was frozen in (`../exam/next/same_council.py`). In 418 of them it played otherwise than the file alone.

- **The new mark of the code: `7794dcccda40b7aa`,** with the changes for Windows and main as of 25 December (`bdf1ffb0`). The council played all 14 tables once more with exactly this code: again no difference.
- **More than that:** main's code and this one give the same programs, byte for byte (`WINDOWS.md`, "The council's hands and the code's mark"). There too: **the fourth exam needs a new mark before it starts.**
- **It is written only here.** The exams' own settings weren't touched: the third exam was played with the code of its time.
- **The other runs on this page were made earlier,** with the mark `6d8114d9ec883e12`. After the first merge of main `exam` and `lbr6` were byte for byte the same programs, so everything here holds for them. Only `blueprint` changed, by the repair of
  BR6: with it the small bot's file is made byte for byte the same again, and BR6 finds the same response on both files.
- **The files** were lab files with 10 card groups, trained for 40 to 160 seconds. That says nothing about strength.

## The tests

- **Rust:** every crate that plays or writes a strategy file: 823 tests passed, none failed. 35 slow ones are left out, as on GitHub. 11 of them are new, for the small form (`engine/crates/blueprint/tests/small.rs`):
  each number of made-up files, whole decisions at once, `undo` byte for byte, cut files, broken files, and each program that must refuse.
- **Python:** the exam's kit, the engine's module, the play table and the smoke test: 350 passed.
- **A trial of the machine's line** on the small bot: the folder came out as described, and with one wrong byte in the small file the line stopped before the upload.
- **Again after main was merged in:** the two crates that the merge touched, 181 Rust tests, and the Python tests of the exam, the council's sealed list, the job's supervisor and the play table, 393. All passed.
- **With the changes for Windows, after the second merge:** all Rust tests of the engine, 1,383 passed, none failed, 51 slow ones left out.
- **With the final code, after main's last changes:** the six crates that main or this branch touched last, 364 Rust tests passed, none failed, 22 slow ones left out. And 879 Python tests of the play table, the engine's module, the exam, the council, the seeds, the guard of `app/interact`, the cloud tools and the checks: all passed, none skipped.
- **Run by hand on this machine.** GitHub's own checks run on the pull request. The one for Windows ran on the branch too: `WINDOWS.md`.

## What isn't shown

- **The big file at the play table.** It was made and checked on the rented machine. Nobody has played against it from this form yet.
- **A Mac.** Everything ran on Linux, and the play table also on Windows.
