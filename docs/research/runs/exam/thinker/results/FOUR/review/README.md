# Independent reading of `four-flopturn`'s exam

**28 December 2026, 16:08 UTC. Nothing I found stops the exam, and nothing makes its verdict wrong. The author has answered my three faults (`9d624a941`), and I tried each mend. Launch from that commit or a later one.**

**Still open, and not mine to close:**
1. **The trial on 8 cores.** No rows of it are on any branch, so I have not seen the two strangers and the outside bot sit in this job. The list at the end says what it has to show before the launch.
2. **The word, G or GO.** The job refuses to start without it.
3. **Before the reading, not before the launch:** the fifth exam's `raw.tar.xz`. At 16:05 UTC it was neither on main nor on that exam's branch.

**Like you're five.** I checked the exam's ruler with bots whose strength I made up myself. The ruler said the right thing every time. It also stayed silent whenever a page was missing. I found three small holes in the plan for bad luck. Two are closed, and for the third somebody has to bring a file.

I read the programs, not only the pages. Nothing here cost money.

## The three faults, worst first, and what became of them

**How likely an early cap is:** the job expects 345 minutes, and the cap leaves 381. So 36 minutes are to spare. One Spot stop costs about 20 (the lost pieces, a new machine, the outside bot's file once more; my estimate). Two stops, or cores 12% slower than planned, and the cap comes before the end.

**1. If the cap comes early and free machines finish the exam, the reader refuses all rows.**
- Where: `kit/kit.py:403` writes the commit beside every row, and `kit/kit.py:565` wants it to be the same everywhere. `FOUR.md:62` says "the same engine and settings", and that isn't enough.
- What goes wrong: the rented machine writes the commit that the manager launches from (on main). Free machines write the commit they check out. I made up a whole exam in which one archive has another commit, and the answer was "No verdict".
- Mend: free machines play the leftovers from **exactly the launched commit**. Let `play.py missing` print it (it stands in every archive's head), and say so in `FOUR.md` and in `rented/README.md`. `kit/four.sh` looks for the headline "FOUR'S EXAM: CLOSED" instead, so it needs that commit in `$W/closed` first.
- **Mended.** `play.py missing` prints the launched commit and the whole command for each part, and refuses rows from two commits. I ran it on rows with holes in them: it named the right sessions.

**2. The two parts that repeat a few sessions come last, and without them there is no verdict.**
- Where: `rented/plan.json:20` and `:21`, the end of the line: `tiny:10 again-five-1:10 again-formula-1:10`. `rented/README.md:20` says that the part which decides nothing comes last. That is `tiny`, and it isn't last.
- What goes wrong: a cap that comes a few minutes early takes `again-...` first. Without `again-five-1` the page says "No verdict"; without `tiny` it gives its verdict (both tried). Played later on a free machine, the repeats would be Intel or AMD against Arm. One different last digit stops the reading (`kit/kit.py:504` and the check of the repeats).
- Mend: put both `again` words before `check-bad:10`, in both steps. They take about 15 minutes of 4 cores.
- **Mended,** in both steps, and a test holds it. Nothing else in the plan changed. My 25 runs of the queue with random failures, once more with the new order: nothing lost, nothing twice.

**3. The one reading needs the fifth exam's `raw.tar.xz`, and it is on no branch.**
- Where: `kit/new_file.py:116` opens it, by the line "rented" in the settings. Main has that exam's `reading.txt` and `RESULTS.md`, not the raw rows.
- What goes wrong: nothing wrong is read, but the reading can't begin.
- Mend: the manager commits it to `docs/research/runs/exam/fifth/results/`, as for the earlier exams, before the line "rented" goes in. `FOUR.md`, "After it", should say so.
- **Written down there.** The file itself is still missing.

## Small things, none of them stops it

- **The outside bot's file.** The other workers play on while it is made small. While it is *downloaded*, all 64 cores wait (`tools/exam/steps.py:338`), because the step `play` needs it. The download starts with the machine, so a fast one costs nothing. A slow one costs 2.5 cents a minute. The trial will show how long it takes. If its checksum is wrong, the whole job ends, not only its parts.
- **Two hard crashes of the machine** (not Spot stops, those are announced and don't count) end the step `play`. Then `rest` plays everything but the outside bot's parts.
- **`rented/play.py:147`** gives up the outside bot's parts too if every other part that is still left has a wrong file. Only after a stop, and hardly possible: the job checks all files before.
- **The page never checks** that the rented exam's council had today's options. I compared them by hand: the same.
- **After a failed piece** the repeat can land at the worker that played the original (1 of 25 made-up runs with many failures). Harmless.

## What I checked

| Question | Answer | How |
| --- | --- | --- |
| 1. Same rules as `five`'s exam | **Yes** | Both settings compared key by key. Every limit, error and check is the same. Different is only what the page names: file, guess, switch, sizes, seeds |
| 2. The reader's sums | **Right** | My own program, without a line of the kit, on made-up rows: 75 figures, largest gap 0.005 (rounding). The author's second program agrees too |
| 2. A truly better bot | **Passes,** "but not to be adopted yet" (holes, fooled notes, mend) | Made-up rows, the author's own command |
| 2. Worse against one weak kind (`learned`) | **Fails** | The same |
| 2. Worse among strong files | **Fails** | The same |
| 2. A session missing; another file's rows; a repeat that differs by a billionth | **"No verdict",** and no figure is shown | The same |
| 2. `five`'s real rows | **Accepted:** 44 parts, 36,878 sessions, nothing wrong with them | The author's program on the real archives |
| 2. The real page of the fifth exam | **Read rightly** | Compared by hand |
| 3. Both sides differ only in what is tested | **Yes** | All 34 commands compared. New and best bot get the same cards, seats and opponents. `GO` without `unless=odd` is `G`, word for word |
| 4. Files, card tables, word, cap | **Right** in the plan | Checksums compared with the settings. `lab.py` refuses to launch while the word is open. I tried it |
| 4. The queue | **Nothing lost, nothing twice** | All 34 parts, 401 pieces, every session once. 25 runs in which every tenth piece fails, 10 in which one fails twice, one without the outside bot's file |
| 4. A stop in the middle | **Goes on rightly** | Small files of my own, a folder without git: killed hard after 7 pieces, then a "new machine" with only the finished archives |
| 4. The same rows as the kit | **To the last digit,** 20 sessions of 10 kinds | The rented form (4 workers with 1 thread, stopped once) against `kit.py` with 4 threads |
| 4. The launch | **Refused while the switch is open, and after midnight UTC. Allowed** after `close GO` and after `close G`, and then it plays counted hands | Both tried in a throwaway copy, with the plan as it is now |
| 4. Judging seeds | **Only for this plan,** and only the two it names | `lab.py` read. The author's 53 tests of the exam and its job pass here |
| 5. Seeds never used before | **Yes** | `seeds.json`, and a search through all branches |

**Not done:** the author's practice digits played again. They need the files `four-flopturn` and `five`, which aren't on this machine. I checked the practice rows' form instead: right settings, right engine, right files, nothing odd, and both repeats the same. My own miniature ran on small files that I trained here, so its figures say nothing about strength.

## What the trial has to show before the launch

- All its parts are there, also those with `second`, `small` and `bot`, and `again-...` are the same.
- A rented core does at least 1.45 times what a free one does. The plan counts on 1.6, and below about 1.43 the cap comes before the end even without a stop. If the sizes are cut because of it, that has to happen before the first counted hand, and from the seconds alone.
- How long the outside bot's file takes to come.
- Its rows of `five-1`, `formula-1`, `fcpa6` and `wide-t` against the author's practice rows (`kit/rows-practice-FOUR`): the same to the last digit or not. If not, no session may be played on both kinds of machine.
