# Which files should our bot carry as "strong, but not one of us"? ($0)

**Status, 30 December 2026, 12:13 UTC: THE ANSWER IS NO, by a hair on both sides.** Five of our own small schools were chosen on the practice evenings. On the counted ones our notes were open against strong strangers 0.51 times as often as with `rise=0.02` (at most 0.50 was allowed), and against weak players 2.3 points less often (at most 2). So nothing is carried, and the next exam's bot is told that it sits alone without files: `trim-rise-0.04-told`, as fixed before any row. The plan is from 06:12 UTC, the first look at cut files from 07:25, and the kit that shares the work out from 10:18 ("Shared out over nine machines" below). Seeds 1,321,101 to 1,321,140 (`carried-files` in `../../../seeds.json`). Our own programs and files, offline. Nothing here adopts anything.

**Like you're five.** Our robot watches the others and says "that one is weak" or "that one is like me". Last night it learned a third answer, "that one is strong, but not like me", by looking into the notebooks of three other strong robots. But two of these robots are the teachers who mark our exams, and a pupil who has read the teachers' notebooks has an easy exam. Their notebooks are also far too heavy for a laptop. So now we look for other, light notebooks that teach the robot the same thing.

## The question

With `big-tree` and the examiners' files as guesses, the notes are open against strong strangers a quarter as often as with `rise=0.02`. **Which files do at least half of the job, if they are no examiner's and small enough for a laptop?**

**The examiners are only ever strangers here, never guesses:** `second` (our own full-size stranger), `small` (the exam's small stranger, if its file comes) and the outside bot. Without `small` the mean is that of the other two, and the page says so.

**Room:** at most 400 MB more in all on the disk, better 100, card tables included. A file with its own way of sorting the cards brings three tables of 139 MB: 1 MB for the flop, 14 for the turn, 123 for the river.

## The candidates

| | File | What is known |
| --- | --- | --- |
| **a** | `big-tree`, kin of ours, 989 MB. (`small` came at 06:17 UTC, so all three examiners are here. `four-flopturn`, kin too, 1 GB and with finer card tables of its own, only if the schools leave time) | `big-tree` alone leaves 4.8% and 6.1% of the hands open against `second` and the outside bot, where `rise=0.02` leaves 6.3% and 6.8%. That is far from half |
| **b** | **Schools:** small files trained here for this job. `schoolA`: tree `third` (opens 3 blinds, 3-bets 3.75 times, other shares of the pot), 40 card groups sorted by plain winning chances. `schoolB`: tree `between` with shared late streets (opens 2 or 3.5 blinds, limps, other shares again), 60 groups sorted as ours are, with another seed. `schoolC`: tree `mwi-s`, 20 groups sorted by plain winning chances. An hour each, and a copy of each after a quarter of it | None has the tree of `second`, which would be an examiner's recipe |
| **c** | The schools together, two and three | |
| **d** | **Only the first pages of a file.** The guess plays the hand by the other file up to a street, and after it by our own file: only before the flop, up to the flop, up to the turn. Such a cut file needs no card tables for what is left out. Before the flop a file of ours is 28 MB and packs to a few | If most of what is strange about a strong stranger shows before the flop, one could carry ten schools in the room of one |

**What a cut would save** (`sizes.py`, 06:19 UTC), MB on the disk in the small form, up to and with each street:

| | Before the flop (packed) | Flop | Turn | Whole |
| --- | ---: | ---: | ---: | ---: |
| `second`, full size, today's lean tree | 8 (4) | 57 | 171 | 416 |
| `big-tree` | 19 (15) | 92 | 356 | 989 |
| `five` | 61 (49) | 95 | 268 | 750 |
| Card tables of its own | none | 1 | 15 | 139 |

Whoever trains more than a quarter of an hour writes the time here. If a tree doesn't fit this machine's 15 GB, it gets fewer card groups, and that stands here too.

## The first look at cut files (07:25 UTC, throwaway cards, decides nothing)

Three examiners, 40 players each, and as guesses every full-size file that isn't their own. Open hands, as a part of those of `rise=0.02` (`results/look.txt`):

| The guesses are asked | `second` | `small` | Outside bot | **Mean** | Weak ones, points less |
| --- | ---: | ---: | ---: | ---: | ---: |
| Not at all (today's flat line) | 1.83 | 1.47 | 1.45 | **1.55** | +1.9 |
| Only before the flop | 0.56 | 0.62 | 0.88 | **0.69** | -0.5 |
| Up to the flop | 0.54 | 0.51 | 0.82 | **0.62** | -1.1 |
| Up to the turn | 0.31 | 0.27 | 0.61 | **0.40** | -0.8 |
| In the whole hand | 0.21 | 0.24 | 0.54 | **0.33** | -2.4 |

- **The river can be left out.** Up to the turn the files do nearly all of what they can, at less than half of the room and without the big card table of the river.
- **Before the flop alone does about seven tenths of it** (from 1.55 down to 0.69, where the whole files come to 0.33). With three files that isn't enough for the bar. The question is whether many schools are.
- **One file alone is never enough** in this look, whole or cut, against the mean of the two others that aren't its own.
- **The outside bot is the hardest.** Few players and one table each, so all of this is rough.

**What this changes in the plan (07:27 UTC, before any school is trained):** more schools, each trained for a shorter time, since many small files before the flop cost nearly nothing. Three more trees: `schoolD` (`loose`: opens 2 blinds, everybody may limp, up to two of them), `schoolE` (`steep`: opens 4 blinds), `schoolF` (`potty`: opens 2 blinds, every raise is a pot), 20 card groups each. A and B train 45 minutes, C and D 30, E and F 20. And the choice below is made among **all sets of schools with the same cut**, not only among sets of three.

## Shared out over nine machines (written 30 December, 10:18 UTC, before any school was trained; locked, and nine instead of six, at 10:49 UTC)

The next whole bot's exam waits for these files, and on one machine it would take until the evening. So free machines share it (`free.sh`, `kit.py`): six that train a school each and play, as far as they hold files, and three more that only play.

**The schools are locked.** This repository is public, and a chosen school is a piece of our bot, which stays out of it. So every piece of a school is encrypted before it is pushed (`openssl`, AES-256, a pass of its own for every piece), and the key comes only with the start line, never in a page, commit or log. The first kit (10:36 UTC) would have pushed them in the open; it was stopped here before any school was packed. Without the right key the kit doesn't start. A pass is made of the key, the school, the piece's number and the sha256 of the plain file, so the same pass never locks two different contents.

**What each machine does.** It looks for the strategy files that it holds, by their sha256, and says so on its branch. It trains one school: machine 1 `schoolA`, machine 2 `schoolB`, and so on. It pushes the school's first pages. Then it plays evenings.

**Who plays which evening: by table, not by school.** Every school has to be measured at nine tables, and three of those need an examiner's file that not every machine has. So each table belongs to one machine that has its file (the rarest file is dealt first, then the least busy machine), and that machine plays it for all schools as they come in on the branches. No school waits for a file that its own machine lacks. If a school has been there for 15 minutes and a table is still open, because its machine is training or gone, whoever else can play it does. Playing one twice does no harm: the rows must be the same, and that is checked.

**How the rows are joined** (`carried.py`). The evenings play without any change to our moves (`moves=off`), so the same evening on two machines may differ only in what the guesses say. Rows of one table are joined by session, player and hand. If the hands, the moves, what the notes say or what our own file says differ anywhere (the last two by more than the rounding), the join is refused.

**What was changed in the plan for this, before any row:**

- **Schools are carried and measured by their first pages only**, up to the turn. The whole form leaves the choice: a whole school brings 139 MB of card tables, so two would fill the room, and the first look put the whole files hardly above those cut before the river (0.33 and 0.40). Sets are cut before the flop, up to the flop or up to the turn.
- What is measured is the very file that would be carried. `blueprint small cut` makes it, and `abstraction-build name` leaves a table's name in place of a table that isn't needed. Whoever asks such a file about a missing street gets a stop, never an answer, and the council then reads on in our own file (`stranger=FILE@CARDS`, nothing more to say).
- The copies of `schoolA` and `schoolB` after a third of their time are dropped.
- `big-tree` stays a candidate where a machine has it. Its pages go into no branch.
- Its first pages are pushed in pieces of 44 MB. If they are over 100 MB packed up to the turn, only those up to the flop go, and `about.json` says so.

**The start line,** the same for all but for `MACHINE`. `BRANCHES` are the machines' own branches in their order; each machine pushes to its own and only reads the others. The key comes from the manager. A machine where the first kit runs takes the same line: the old kit is stopped, and a school in training trains on.

```
git fetch -q origin claude/search-road-1 && git checkout -q --detach f75c3d48d05f7e1d52756a0277b280f479201aa0 && KEY=... COMMIT=f75c3d48d05f7e1d52756a0277b280f479201aa0 MACHINE=K/9 BRANCHES="claude/search-road-1 claude/bold-safety-1 claude/fresh-eyes-1 claude/shared-tree-lines-2 claude/week-bot-1 claude/anchored-1 claude/search-road-lines-1 claude/quick-bot-1 claude/shared-tree-1" bash docs/research/runs/council/carried_files/free.sh
```

It comes back at once, and the same line goes on after any stop. `bash docs/research/runs/council/carried_files/free.sh look` says what it is doing. The headlines on each branch, in this order: `FILES TO CARRY, MACHINE K OF 9: it holds ...`; `... SCHOOL X IS THERE`; `... rows, unread`; last `... SCHOOL X IS THERE, AND ALL THE EVENINGS`. `STOPPED` or `BUT:` in one says what is wrong.

| Machine | School | Trains, minutes | Beside its cards |
| --- | --- | ---: | --- |
| 1 | A: opens 3 blinds, 40 groups by winning chances | 45 | this branch's own machine, which has all six files |
| 2 | B: like ours before the flop, 60 groups | 45 | began anew at 10:50 UTC, see below |
| 3 | C: 20 groups by winning chances | 30 | |
| 4 | D: everybody may limp, 20 groups | 30 | |
| 5 | E: opens 4 blinds, 20 groups by winning chances | 20 | |
| 6 | F: every raise is a pot, 20 groups | 20 | |
| 7, 8, 9 | None, they only play | | |

**School B keeps its 60 card groups.** Its first training on machine 2 stopped at 10:48 UTC, because Linux refused one request of 16 GB. The whole table would be 34 GB, but only what the training touches takes memory: 7.3 GB after 190 seconds, about 12 at the end. That machine's session found this and let such requests through (`overcommit_memory`), and B trains again since 10:50. (I had taken the 34 GB for the memory that it needs, and pushed a version with 20 groups at 10:55, commit 186575af3. It isn't used, unless B isn't there by 12:00.) The others' whole tables: A 3.4 GB, C 7.7, D 2.9, E 1.3, F 2.0. `free.sh` lets such requests through by itself in every later version.

Whoever has an examiner's file plays his table. Machines 2 and 3 hold no file, so they only train. The outside bot has to lie on at least one machine, `small` and `second` too.

**The kit was tried** (10:17 to 10:35 UTC, three pretend machines on this one, throwaway schools trained for a minute, cards 1,321,139). All nine tables came in, played by whoever had the file. One machine was stopped and started again, one lost its whole disk and one turned out to hold another file: each went on, and the tables were dealt anew. One evening was played by two machines and came out the same to the byte. A cut file and its whole one say the same of every player in 1,500 rows, for all three cuts. Not tried: the building of the engine on a strange machine, and pieces (the throwaway schools were 5 to 15 MB packed).

**The locked kit was tried** (10:48 to 10:50 UTC, pretend machines 1, 2 and 7 of 7, throwaway schools). Without a key it refused, with another key it refused and said so, and with the right one it stopped the old kit that was running there, left the school in training alone, packed it, locked it and pushed it. All three unlocked both schools. Machine 7 played its evening to the end; 1 and 2 stopped at the first hand, because the try had set `T=1` (threads) in the environment and the start program uses the same letter for the school's folder. Nobody else sets `T`, so the kit stays as it is, and the start line must not get one. The key stood in no file and no program list.

**A cut file is small now.** The first form kept the whole file's index, 76 MB of empty places for `schoolB`. Now it has only the entries that it needs: 8.8 MB before the flop, 11.7 up to the flop, 20.5 up to the turn (a school of one minute; the real ones will be longer). The sizes in the choice are those on the disk, with the card tables that such a cut needs (0, 1 and 15 MB).

**Which bar decides: the one below, word for word as it was fixed at 06:12 UTC.** The choice is made once, from the practice evenings of all machines together, and the counted evenings are read once.

**If nothing passes,** nothing is carried, and the next exam's bot is told that it sits alone **without files**: `trim-rise-0.04-told`, the told form with the steeper rise. That is fixed here before any row and isn't a choice made from the rows.

**Afterwards** the set goes into `picked.txt`, and the same start line with `WHICH=counted` shares out the counted evenings the same way.

## How it is measured

As in step 1b there: before every hand, what the notes say of every player, at today's line of 2.94, with the guesses beside our own file, each at its full weight. Five of each examiner; three weak of five of each of the five kinds; five copies of us. One run writes what every file and every cut of it says, so all sets are read from the same rows.

- **A first look at cut files** (06:19 UTC; cards 1,321,139, which never count): the files that are here, the examiners' too, as guesses for each other, whole and cut. It only says how much of the work is done before which street, and chooses nothing. 8 sessions of each examiner and 6 a weak kind (`track.sh try`, `carried.py look`).
- **Practice evenings** (cards 1,321,107): 24 sessions of each examiner, 20 a weak kind, 8 of copies. Here the choice is made.
- **Counted evenings** (cards 1,321,108, twice the sessions, other people): the chosen set, once.

**The bar, fixed now, for a set of files:**

1. Open against strangers, the mean of the examiners, in **at most half as many hands as `rise=0.02`**, and at none of them in more.
2. Open against weak players at least as often as `rise=0.02`, less two points. That is step 1b's own bar, because B's `rise=0.02` is what the files would replace. Today's flat line stands beside it.
3. Copies of us are called weak no more often than with today's line. The way it is built gives that.

**How the choice is made on the practice evenings:** among all sets of the schools and `big-tree` in which every file is cut at the same street, that stay within 400 MB and pass the bar there, the one that is open least often against the examiners; but a set of at most 100 MB is taken instead if it passes too and is open at most 1.25 times as often. **If nothing passes, nothing is counted, and the answer is no,** with the best figure beside it. Many sets are compared, so the practice figure of the best one flatters it. That is why only the counted evenings decide.

## The choice (11:52 UTC, once, by the rule above; `results/practice.txt`)

All nine tables are there for all six schools and `big-tree`, about 72 minutes after the start. Tables that two or three machines had played came out the same. 120 players of each examiner, 60 of each weak kind, 40 copies. Hands in which the notes are open:

| | `second` | `small` | Outside bot | **Strangers** | **Weak ones** | Copies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's flat line | 13.1% | 23.0% | 12.7% | **16.3%** | **86.5%** | 0 |
| `rise=0.02` | 7.1% | 13.2% | 6.8% | **9.0%** | **83.2%** | 0 |
| **Chosen: A, B, D, E, F up to the turn** | 4.4% | 5.1% | 1.6% | **3.7%** | **81.4%** | 0 |

- **22 of 319 sets within 400 MB pass.** The rule takes the one that is open least often against strangers: 0.41 times `rise=0.02`, 224.5 MB on the disk.
- **None within 100 MB passes.** The best there is A, D and F up to the turn: 0.52 times, 97 MB. All six schools and `big-tree` asked only before the flop come to 0.57.
- **It is tight on one side.** Against weak players the set is 1.9 points under `rise=0.02`, and 2 are allowed. The practice figure of a best set flatters it, so the counted evenings can go either way there. The rule was fixed before, so the choice stays as it is.
- `big-tree` up to the turn would do more (0.32 with four schools), but it takes 374 MB alone.
- Weak players of the kind `learned` lose the most hands, 39% open instead of 42%.

## The answer (12:12 UTC, read once; `results/counted.txt`)

Fresh cards and other people, twice as many: 240 players of each examiner, 120 of each weak kind, 80 copies. Hands in which the notes are open:

| | `second` | `small` | Outside bot | **Strangers** | **Weak ones** | Copies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's flat line | 13.9% | 23.2% | 11.2% | **16.1%** | **87.2%** | 0.08% |
| `rise=0.02` | 8.7% | 13.8% | 6.7% | **9.8%** | **84.2%** | 0.03% |
| **The five schools up to the turn** | 4.7% | 8.8% | 1.3% | **4.9%** | **81.9%** | 0.05% |

| The bar | Asked | Practice | Counted | |
| --- | ---: | ---: | ---: | --- |
| Open against strangers, times `rise=0.02` | at most 0.50 | 0.41 | **0.51** (0.43 to 0.58) | missed |
| At no examiner in more hands | none | none | none | met |
| Weak players, points less than `rise=0.02` | at most 2 | 1.9 | **2.3** | missed |
| Copies no more often than today | no more | same | fewer | met |

**So: no files.** The best of 319 sets looked better on the evenings it was chosen on than it is, as the plan had warned. What goes on is `trim-rise-0.04-told`. Nobody chooses another set from these rows: the counted evenings are used up.

**Looked at afterwards, decides nothing** (`results/afterwards.txt`, counted evenings). The bar was written for files that *replace* the rise. Beside each other:

| | Strangers | Times `rise=0.02` | Weak ones | Points less |
| --- | ---: | ---: | ---: | ---: |
| `rise=0.04`, no files | 5.7% | 0.59 | 80.8% | 3.4 |
| The five files, no rise | 4.9% | 0.51 | 81.9% | 2.3 |
| The five files and `rise=0.02` | 2.1% | 0.21 | 78.5% | 5.7 |

The files do a little better than the steeper rise on both sides, so what goes on without them would miss this bar too. Whether that is worth chips is another question than the one asked here. It would need its own rule, written first, and fresh cards (seeds 1,321,123 to 138 are held).

What stays: six small files of other recipes than ours or an examiner's, 25 to 103 MB up to the turn, locked on the machines' branches; files that hold only their first pages; and a kit that measured six files at nine tables on nine machines in 90 minutes.

## What the next exam would have taken

Nothing was packed, because nothing passed. If a set had passed, it would lie in `chosen/` here, cut at its street, in locked pieces under 45 MB, with the sha256 of every file in `chosen/chosen.json` (`carry.py make`). On any machine `KEY=... python3 carry.py fetch FOLDER` puts it together, checks every sha256 and prints the words for the council's name. The program that plays it needs commit a620055d8, which knows cut files and tables that are only a name. (If `big-tree` is in the set, its first pages are cut on the machine that has it, and only their sha256 lies here.)

The exam doesn't wait for the chips below, because it is that test itself (manager, 10:40 UTC).

## Then the chips (not played, because nothing was chosen; `chips.sh`, `chips.py`; rules written at 10:43 UTC, before any practice row was read)

**The forms:** today's bot; B with `rise=0.02`, untold; B with the chosen files in place of the rise, untold and told that it sits alone; B told **with the files and the rise together**, which is the form for the exam (added 07:14 UTC, after the strong tables of `../strong_stranger/README.md` and before any hand of this page: there the files alone, told, lost 0.53 ± 0.26 and didn't hold); and B told with `rise=0.04` and no files, which goes on if the files don't pass.

**The tables,** on fresh cards: five of each examiner, 120 sessions of 300 hands each; and two weak of five, beside three of `second`, 40 sessions of each kind on this machine alone, or 120 if the machines share it (that is settled before the first hand). A form **holds** at the strong tables if its lower 97.5% bound over our plain file stays above -0.75, and with two weak of five if it is ahead of today's bot by more than two errors. At both it must not be below its twin without files by more than two errors: the untold form's twin is `rise=0.02` untold, the told forms' twin is `rise=0.04` told. Read once each, when all sessions are there. If nothing is chosen, only the forms without files are left, and they have been played elsewhere, so no chips are played here.

| Seeds | Use |
| --- | --- |
| 1,321,101 to 103, 117 to 119 | The schools' card groups |
| 1,321,104 to 106, 120 to 122 | The schools' training |
| 1,321,107, 108 | Practice and counted evenings |
| 1,321,109 to 111 | Chips: five of `second`, of the outside bot, of `small` |
| 1,321,112 to 116 | Chips: two weak of five, by kind |
| 1,321,123 to 138 | Held |
| 1,321,139, 140 | Trying the programs out, never counted |
