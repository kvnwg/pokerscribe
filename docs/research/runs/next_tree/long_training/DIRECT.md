# The direct test: does practice still pay for `five` at full size? (at the most $2.00)

**ANSWER (read once, 21:37 UTC, 27 December 2026; it ran from 21:12 to 21:29 UTC and cost $0.42): the last doubling of `five` was worth +0.10 ± 0.02 bb/100 among strangers, as `big-tree`'s was. By the rule of part 2: YES for four times as long with finer cards (chance 0.66 in the exam), NO with 200 groups (0.04).** All nine tables were played, no illegal move, nothing left standing.

| bb/100, ± one error | 409M over 204M | **818M over 409M** | 818M over 204M |
| --- | --- | --- | --- |
| **Among the three strangers** | +0.20 ± 0.03 | +0.10 ± 0.02 | +0.31 ± 0.03 |
| `small` | +0.23 ± 0.05 | +0.10 ± 0.04 | +0.32 ± 0.05 |
| `second` | +0.14 ± 0.05 | +0.09 ± 0.04 | +0.23 ± 0.05 |
| `bot` | +0.24 ± 0.04 | +0.12 ± 0.04 | +0.36 ± 0.05 |
| **At the three weak kinds** | -0.01 ± 0.04 | +0.09 ± 0.03 | +0.08 ± 0.04 |
| `formula` | -0.14 ± 0.06 | -0.02 ± 0.06 | -0.17 ± 0.07 |
| `amateur` | +0.20 ± 0.07 | +0.26 ± 0.06 | +0.47 ± 0.08 |
| `learned` | -0.09 ± 0.07 | +0.04 ± 0.06 | -0.05 ± 0.07 |

| Over `five`, bb/100 at full size | strangers | formula | amateur | learned | the exam's chance | |
| --- | --- | --- | --- | --- | --- | --- |
| Two times, finer cards | +0.52 ± 0.07 | +0.18 ± 0.11 | +0.46 ± 0.14 | -0.07 ± 0.23 | **0.55** | shown only |
| Four times, 200 groups | +0.07 ± 0.03 | -0.03 ± 0.08 | +0.38 ± 0.15 | +0.06 ± 0.09 | **0.04** | **NO**: the exam's chance is 0.04, 0.50 is asked for |
| Four times, finer cards | +0.58 ± 0.08 | +0.17 ± 0.13 | +0.74 ± 0.19 | +0.08 ± 0.15 | **0.66** | **YES** |
| Eight times, 200 groups | +0.08 ± 0.04 | -0.05 ± 0.12 | +0.53 ± 0.23 | +0.08 ± 0.13 | **0.06** | shown only |
| Eight times, finer cards | +0.63 ± 0.08 | +0.16 ± 0.15 | +0.94 ± 0.26 | +0.03 ± 0.20 | **0.74** | shown only |

- **Each doubling brings about half of the one before it:** +0.20 ± 0.03, then +0.10 ± 0.02. So practice alone would bring about 0.07 more, and nearly all of the yes comes from the cards, which nobody has seen at full size with a shared tree.
- **Practice pays most at `amateur`** (+0.26 ± 0.06 in the last doubling) and nothing clear at the other two weak kinds.
- The tables lie in [`direct/results/`](direct/results), the program's whole output in [`direct/results/figure.txt`](direct/results/figure.txt).

**What follows is the page as it stood before the first row.** It was written at 16:24 UTC. **The rule in part 2 was written before any row existed, here or of the lab's long practice.** The manager asked for the test at 16:16 UTC and launched it at 21:11 UTC with the owner's yes.

**It may be skipped (the manager's decision of 20:48 UTC, 27 December, before any row of this test exists).** It is launched first only if the owner's Mac comes on while the review and the checks of the big training still run. If the Mac comes on when everything else is ready, the training (four times as long, finer cards) is launched at once. The reason is the table in part 2b: with the lab's real rows the answer is yes for every last doubling from about -0.05 up, and `big-tree`'s was +0.09. So this test could stop the training only with a clearly worse answer than `big-tree` gave.

**In plain words.** Before anybody pays $15 for four times the practice, we ask our own best file: did it still get better in its last hour? It left two younger copies of itself in storage. All three sit in the same chair, with the same cards, against the same players. If the oldest hardly beats the middle one, more practice alone won't make a better bot.

**Two things to know first:**

- **For `big-tree` this same test was played on 25 December, and the answer was small** (`../../exam/after2/RESULTS.md`, part 3): from 409 to 818 million rounds it won **+0.09 ± 0.02** more among the strangers and +0.15 ± 0.05 at the weak kinds, and after that nothing (-0.02 ± 0.02 among strangers up to 1,438 million). My plan said until 16:20 UTC that such a test had never been played. That was wrong. `five` is another tree, so it still has to be asked, but **a small answer is the likelier one, and then only finer cards can carry the next training.**
- **The games can't have the seeds that were given.** The exam's program takes only seeds of the exam's own ranges (1,316,601 to 1,316,900), and changing that would be engine code. So they are on **1,316,680**, a tuning seed that was kept for a repeat of `big-tree`'s test and wasn't needed. 1,320,121 to 1,320,125 stay registered as `five-early`; 121 is for the draws in part 2.

## 1. What is played

| | |
| --- | --- |
| The files | `five` after 204.25, 408.75 and 817.75 million rounds, 11 GB each, all three from the run `one-tree-1` |
| Among strangers | `stranger`, `second` and the outside bot (played by our reader), each in both seatings: one of ours among five of it, and one of it among five of ours. 240,000 sessions of 300 hands each |
| At the weak kinds | formula, amateur, learned, 240,000 sessions each |
| The same for all three | seat, cards, opponents, and how bets that aren't in the tree are read (the exam's rule without `tiny-first`, as in `big-tree`'s test) |
| Not played | attackers, BR6, the council, B0 |
| The errors to expect | about 0.02 to 0.03 among strangers, about 0.04 over the three weak kinds (from `big-tree`'s test) |
| The machine | c4a-highcpu-64, Spot, one, ends itself |
| Time and price | about 33 minutes, **about $0.90**. Cap **$2.00** |

**Why no dry run:** nothing new runs on the rented machine. The program (`tools/exam/steps.py`), the machine and the nine commands are those of the job `after-2`, whose step `longer` was this test for `big-tree`. `tools/full_size/tests/test_direct.py` checks that the commands are the same word for word, but for the files, the seed and twice the sessions at the weak kinds. New are only a list of steps, and on the Mac one line of `exam/after/prepare.py`: a training's record may also be proved by a last file whose checksum stands in the job's own list. The two younger files' checksums come from that record, so none is typed.

## 2. The rule

**One figure for each candidate: what it should win over `five` at full size, with its error, and the exam's chance from it.** Worked out by `direct/figure.py`, for the strangers and for each weak kind.

1. **The last doubling at full size (a)** is the start: 818 less 409 million rounds, from this test.
2. **The fade (b)** says how much of a doubling's gain the next one still brings, one number between 0 and 1. All fades start equal. Each counts by how well it fits the doublings that were measured: 204 to 409 to 818 here, and 25 to 50 to 100 to 200 in the lab with 200 groups (the last one if at least 3 sets have it). One fade for the strangers, one for the weak kinds together.
3. **Practice** = the last doubling x (fade + fade x fade): two more doublings make four times. **From the lab comes only the fade, never the size, so where the two disagree about practice alone, full size counts.**
4. **Finer cards (c)** = what they won over 200 groups after the same 100 million rounds in the lab, less a quarter. A loss isn't made smaller.
5. **The figure** = practice, and for the finer cards practice plus (c). The errors are added as errors are.
6. **The exam's chance** by `../one_tree/chances.py`, its row "nothing lost", because the quarter is off already. It adds the luck of a new training itself.

**A candidate is proposed only if all three hold:**

- the exam's chance is **at least 0.50**;
- in the lab it isn't behind at the folk by 2 errors (`LONG.md`);
- in the lab fcpa6 wins at most 5 more from it than from `k200` after 25 million (`LONG.md`).

**If both hold them,** the finer cards are taken only if their chance is higher by 0.05. **If neither does, the plan says no,** and what the test taught us for the next tree. Eight times the practice is shown and never proposed from here.

**This figure takes the place of the exam's chance in `LONG.md`.** That one takes the size of practice from the lab, this one from full size. If they disagree, both stand on the page and this one counts.

**What each result would mean,** worked out beforehand with made-up figures (the lab's doublings among strangers as +0.60, +0.40, +0.25, finer cards at the weak kinds as 0.00 ± 0.15):

| 818 over 409 million, strangers | Practice alone, four times | Its chance | Chance with finer cards, if they win +0.5 in the lab | +0.7 | +1.0 |
| --- | --- | --- | --- | --- | --- |
| +0.09, as `big-tree` | +0.09 | 0.05 | 0.45 | 0.69 | 0.92 |
| +0.20 | +0.20 | 0.13 | 0.63 | 0.84 | 0.96 |
| +0.30 | +0.30 | 0.28 | 0.80 | 0.92 | 0.99 |
| +0.50 | +0.61 | 0.70 | 0.97 | 0.99 | 1.00 |

**What it can't say:**

- **The two younger files flatter practice a little.** They were taken out of the long training, which gives rounds less weight up to 260 million. A training that is told 409 million from the start would be a little better than the file after 409. So the true doubling is at most what we measure here.
- **It measures practice with 200 groups.** How finer cards do at full size stays the lab's word.
- **It says nothing about the check for holes,** or about the bot with its council and its thinking.
- `big-tree`'s flat stretch after 818 million isn't in the figure. If it held for `five` too, practice alone would bring nothing.

## 2b. Twice as long with finer cards: proposed and refused

**Proposed at 20:47 UTC on 27 December, refused by the manager at 20:48 UTC, before any row of this test.** At the likely doubling its chance is about 0.12 lower than that of four times, and a failed exam costs $4 and a night, more than the $5 that it saves. Part 2 stands as it was. `direct/figure.py` shows the row for twice and never proposes it.

**What each answer of this test would come to** (`direct/what_if.txt`: the lab's real rows, made-up answers here):

| 818 over 409 million at full size, among strangers (made up) | Twice, finer cards | Four times, finer cards | Four times, 200 groups |
| --- | --- | --- | --- |
| -0.10 | +0.45 ± 0.07, chance 0.44 | +0.48 ± 0.08, chance 0.49 | -0.03 ± 0.03, chance 0.01 |
| 0.00 | +0.48 ± 0.07, chance 0.48 | +0.52 ± 0.07, chance 0.54 | +0.00 ± 0.02, chance 0.02 |
| +0.09, as big-tree, also at the weak kinds | +0.51 ± 0.07, chance 0.54 | +0.57 ± 0.08, chance 0.66 | +0.06 ± 0.03, chance 0.04 |
| +0.20 | +0.59 ± 0.08, chance 0.65 | +0.69 ± 0.08, chance 0.79 | +0.17 ± 0.04, chance 0.10 |
| +0.30 | +0.65 ± 0.08, chance 0.74 | +0.79 ± 0.09, chance 0.89 | +0.28 ± 0.05, chance 0.20 |

## 3. The commands for the Mac, in order

Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time. **Never write a project, bucket or account name in a reply, a file or the repo.**

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The training's small record,** a few KB, only if `ls ~/one-tree-1/results/s1b-bp2-summary.json` finds nothing:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env artifacts --download ~/one-tree-1/results --only 's1b-bp2-summary.json'
```

**3. The price, the settings and the sources.** It must say about $0.89, cap $2.00, then `ready: early` and `sources match` with the commit.

```bash
cd ~/pokerscribe && J=docs/research/runs/next_tree/long_training/direct && P=docs/research/runs/exam/after/prepare.py && python3 $P --job $J price && python3 $P --job $J settings && python3 $P --job $J sources
```

**4. The files in the bucket and the checks.** `all 5 files are there`; `leftovers` finds nothing running; `check` passes; the dry run shows `c4a-highcpu-64`, Spot, and a $2.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file first.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/direct files
```

```bash
cd ~/pokerscribe && S=~/.config/pokerscribe/cloud-five-early-1.env && python3 -m tools.cloud --settings $S leftovers && python3 -m tools.cloud --settings $S check && python3 -m tools.cloud --settings $S launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-five-early-1.env launch
```

**6. Watch over Spot stops,** in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/five-early-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-five-early-1.env recover 2>&1 | tee -a ~/five-early-1/recover.log
```

**7. The answer of the test,** after about 35 minutes: what each doubling brought.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-five-early-1.env artifacts --download ~/five-early-1/results --only 'after-*.[jt]*' && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/direct result ~/five-early-1/results
```

**8. Nothing may stand there any more.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-five-early-1.env leftovers
```

**9. The nine small tables go into `direct/results/` by a pull request,** with the real cost for `experiments.md` and `MANAGER.md`, "Spend".

**10. The figure and the word,** after the lab's own reading (about 19:00 UTC). I run it here as soon as the nine tables and the lab's rows are on a branch; it needs no Mac: `python3 direct/figure.py figure RESULTS .../shared_tree/long_practice.py SET SET ...`

**If something isn't as it must be**

- **"another training's record":** the record in step 2 isn't `one-tree-1`'s. Fetch it again. Never type a checksum.
- **`SOURCES DIFFER`:** something in `engine`, `tools` or the job's folder isn't the commit's. If nothing was launched yet, take `cloud-five-early-1.env` and `five-early-1.json` in `~/.config/pokerscribe` away and start at step 1.
- **The step says FAILED or "not started":** its last words stand on the page. Don't raise the cap; tell me, and what is done stays.
