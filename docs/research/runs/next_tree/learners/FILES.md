# One command: what does a learner win from a file on this machine?

**Since 09:10 UTC on 26 December the tree of the proposal is `five`, not `six`: put `five` in the place of `six` in the command below** (`five=PATH/OF/five.bps`; the first name is the one that is compared).

For `six` against `wide` and today's tree (`mwi`), as soon as a machine of the lab has all of them. $0, offline, 4 cores, 7 GB of memory or more, 4 GB of disk. The question and the first answers: `README.md`.

**Like you're five.** Somebody who knows nothing sits down against five copies of the new file and learns for a million hands. Then we count what they win. The less, the smaller the hole.

As root, from a checkout with `claude/next-tree-1` in it. Machines 2, 3 and 4 of the longer look, after `six`'s 160 minutes:

```
git pull --no-rebase --no-edit origin claude/next-tree-1
F=~/next-tree-lab/longer; SIX=PATH/OF/six.bps
FILES="six=$SIX wide=$F/files/wide-160.bps mwi=$F/files/mwi-160.bps" CARDS=$F/k36 \
  setsid nohup bash docs/research/runs/next_tree/learners/one_file.sh > ~/learners-of-a-file.txt 2>&1 < /dev/null &
sleep 30; tail -3 ~/learners-of-a-file.txt      # says "build", or what is missing
```

- **The quick test's files** (40 minutes, 60 card groups): the same with that lab's `six`, `rich` and `mwi`, and `CARDS` its 60 groups. **All files of one command must have the same card tables.** The first name is the one that is asked about, and the table shows it minus each of the others.
- **It takes** about 8 minutes to build and 10 to 15 for each file (estimated: here two files took 10 minutes for each rule). It learns with the free reading rule `tiny-check` first, then with none. `RULES=tiny-check` leaves the second half out. (Until 08:07 UTC on 26 December the first rule was the pair `small-bets`, which is out: it costs 2 with ordinary people.)
- **The programs** come from two branches at fixed commits, `claude/people-kind-1` at `c57637a0b` (the learner, and the rules mended) and `claude/shared-tree-1` at `affdc3680` (trees that share). The script puts them together in a folder of its own, `~/learners-of-a-file`, and pushes nothing. `PY=` a python with torch, if there is one.
- **Tried from start to end on 26 December, 06:53 to 07:02 UTC,** on a `six` file of a minute's training with 5 card groups (the dry run's), 20,000 hands of learning, practice seeds: it built, learned, judged and wrote its table, no illegal move. No figure of that says anything.
- **The same cards and trainings as in `README.md`** (1,319,711 and 1,319,712, judged on 1,319,713), so machine 1's figures stand beside it. They aren't the same rule, though: there it was `tiny-check` as it stood in `474efef0a`.
- **The table is in `~/learners-of-a-file/out/table.txt`.** Please put it on your page, with the machine and the age of the files. The rows are the `judged-*.csv` beside it.
- Nothing that goes by the clock may run beside it, a training above all. The same command goes on after a stop.

**How to read it.** Each figure is what the learner wins from five seats, in bb/100. The error is the larger of the cards' and the two trainings'. One training stands behind each file, so a difference under about 30 says little. **What I expect with `tiny-check`: less from `six` than from `wide`, by 50 to 150,** because `wide` doesn't know a first raise above 2.5 blinds and `six` does. If `six` isn't clearly lower, the raise to 6 isn't doing its work, and that speaks against `six`.
