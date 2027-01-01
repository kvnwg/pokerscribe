**How it starts on 1 January 2027: by the queue** ([`../../queue/`](../../queue/README.md)), with this line in `jobs.txt` and no start text at all:

```
night-kit | all | edf3e7483026459cbe6451560895f90e0b749736 | MACHINE={N}/17 COMMIT={COMMIT} kit docs/research/runs/review_2026_12_31/night/play.sh
```

If a machine is gone, another one (here 3) takes its share (here 5) by one more line. `ROWS_OF` is the branch of the machine that is gone: what it pushed isn't played again.

```
night-kit-5 | 3 | edf3e7483026459cbe6451560895f90e0b749736 | MACHINE=5/17 COMMIT={COMMIT} ROWS_OF=claude/big-pots-1 kit docs/research/runs/review_2026_12_31/night/play.sh
```

Every machine needs `five` and its mend and nothing else, so it doesn't matter which one plays which share.

**When all shares are there,** put the row files of all machines into one folder and run `python3 docs/research/runs/review_2026_12_31/night/night.py read FOLDER`, once. It refuses if anything is missing, or if the practice hands weren't the same everywhere.

## By hand, for a machine without the queue

You are one of 17 free machines that play the review's night kit, for $0: four questions of an outside reader about our best bots. CLAUDE.md holds. Your number is **NUMBER** of 17. Start when tonight's exam (the pieces') is through on your machine, helping included.

**Your job:** play your share and push its rows unread. Nobody reads a row, a figure or a mean before all are there: don't look into them. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Save tokens: short outputs, never rows on the screen.

1. **The files.** Two, which every machine has from tonight's exam. The program checks them against their sha256 and takes no other form.

   | File | Where it lies | sha256 |
   | --- | --- | --- |
   | `five` | `~/bots/five/strategy.bps` | `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` |
   | its mend | `~/bots/five/big.patch` | `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` |

   The card groups of earlier exams are found by themselves, or built (20 minutes). The week bot comes out of the repository's history (22 MB) by itself, and is checked too.

2. **The start line,** from the repository's root, with your number in the place of NUMBER and your own branch in the place of BRANCHNAME. Numbers and branches are those of tonight's exam:

   1 `claude/exam-four-1`, 2 `claude/shared-tree-1`, 3 `claude/cheaper-safety-1`, 4 `claude/next-tree-lines-2`, 5 `claude/big-pots-1`, 6 `claude/exam-thinker-lines-6`, 7 `claude/one-bot-lines-amateur`, 8 `claude/better-reading-1`, 9 `claude/exam-thinker-review-1`, 10 `claude/quick-bot-1`, 11 `claude/search-road-lines-1`, 12 `claude/search-road-lines-2`, 13 `claude/week-bot-1`, 14 `claude/anchored-1`, 15 `claude/shared-tree-lines-2`, 16 `claude/shared-tree-lines-4`, 17 `claude/search-road-1`. If yours isn't the branch that you may push to, stop and say so in one line.

   ```
   git fetch -q origin edf3e7483026459cbe6451560895f90e0b749736 && git checkout -q --detach edf3e7483026459cbe6451560895f90e0b749736 && COMMIT=edf3e7483026459cbe6451560895f90e0b749736 MACHINE=NUMBER/17 BRANCH=BRANCHNAME bash docs/research/runs/review_2026_12_31/night/play.sh
   ```

   It comes back at once and goes on by itself: about 15 minutes for the engine, the week bot and two hands of every part, then about 3.3 hours of play. Nothing else may run on the machine. After any stop, a new container too, the same line goes on where it was: what lies in `~/night-kit` or was pushed isn't played again. If it says `NOT STARTED`, it says why in the same line.

3. **It pushes by itself,** every 15 minutes, one file: `docs/research/runs/review_2026_12_31/night/rows/machine-NUMBER-of-17.tar.xz`. Keep a background wait open so that the container stays awake (`sleep 3000`, again and again), and look every 50 minutes: `bash docs/research/runs/review_2026_12_31/night/play.sh look`. If it says IT DOESN'T RUN and the last line isn't its end, give the start line again. If that fails twice, push a commit with the headline `NIGHT KIT, MACHINE NUMBER: STOPPED` and the last five lines.

4. **The end** is the headline `NIGHT KIT, MACHINE NUMBER OF 17: ALL ITS ROWS ARE THERE`. The program writes and pushes it itself. Then you are through: three lines, no more.
