# Which files should our bot carry as "strong, but not one of us"? ($0)

**Status, 30 December 2026, 06:12 UTC: the plan, written before anything was trained or measured for it.** It waits for the counted tables of [`../strong_stranger/README.md`](../strong_stranger/README.md), whose cores it needs. Seeds 1,321,101 to 1,321,140 (`carried-files` in `../../../seeds.json`). Our own programs and files, offline. Nothing here adopts anything.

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

## How it is measured

As in step 1b there: before every hand, what the notes say of every player, at today's line of 2.94, with the guesses beside our own file, each at its full weight. Five of each examiner; three weak of five of each of the five kinds; five copies of us. One run writes what every file and every cut of it says, so all sets are read from the same rows.

- **A first look at cut files** (06:19 UTC; cards 1,321,139, which never count): the files that are here, the examiners' too, as guesses for each other, whole and cut. It only says how much of the work is done before which street, and chooses nothing. 8 sessions of each examiner and 6 a weak kind (`track.sh try`, `carried.py look`).
- **Practice evenings** (cards 1,321,107): 24 sessions of each examiner, 20 a weak kind, 8 of copies. Here the choice is made.
- **Counted evenings** (cards 1,321,108, twice the sessions, other people): the chosen set, once.

**The bar, fixed now, for a set of files:**

1. Open against strangers, the mean of the examiners, in **at most half as many hands as `rise=0.02`**, and at none of them in more.
2. Open against weak players at least as often as `rise=0.02`, less two points. That is step 1b's own bar, because B's `rise=0.02` is what the files would replace. Today's flat line stands beside it.
3. Copies of us are called weak no more often than with today's line. The way it is built gives that.

**How the choice is made on the practice evenings:** among all sets of the schools and `big-tree` in which every file is cut at the same street or none is, that stay within 400 MB and pass the bar there, the one that is open least often against the examiners; but a set of at most 100 MB is taken instead if it passes too and is open at most 1.25 times as often. **If nothing passes, nothing is counted, and the answer is no,** with the best figure beside it. Many sets are compared, so the practice figure of the best one flatters it. That is why only the counted evenings decide.

**Then the chips:** B with the chosen files in place of its rise, told that it sits alone and untold, and told **with the files and the rise together** (added 07:14 UTC, after the strong tables of `../strong_stranger/README.md` and before any hand of this page: there the files alone, told, lost 0.53 ± 0.26 and didn't hold), beside today's bot and B with its rise, at five strong strangers (each examiner) and at two weak of five, on fresh cards, read by the rules of step 2 there.

| Seeds | Use |
| --- | --- |
| 1,321,101 to 103, 117 to 119 | The schools' card groups |
| 1,321,104 to 106, 120 to 122 | The schools' training |
| 1,321,107, 108 | Practice and counted evenings |
| 1,321,109 to 111 | Chips: five of `second`, of the outside bot, of `small` |
| 1,321,112 to 116 | Chips: two weak of five, by kind |
| 1,321,123 to 138 | Held |
| 1,321,139, 140 | Trying the programs out, never counted |
