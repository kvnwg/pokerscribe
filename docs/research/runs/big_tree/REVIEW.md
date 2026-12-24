**Launch after these fixes: findings 1 and 2 before the launch, 3 in the question to the owner, 4 to 7 on paper. The blanks can still turn it into "don't launch" (table at the end).**

**Re-check, 24 December, 09:45 UTC: launch after one line in the settings and six written rules. It is at the end of this page.**

# Independent review of the bigger tree's full-size training

24 December 2026, on commit 7eeb78dc. $0 spent. "Measured" is my own run or sum, "estimated" says so. **The job itself is sound.** The weak spots are the
reasons for the launch and the rules that should stop it.

## Findings, worst first

**1. The two extra raises may cost strength among strong files. The plan prices that at zero, and the free check's rule can't stop for it.**
- `chances.py:27` has no such cost, and `DETAILS.md`'s lab table leaves the figure out. It exists (`audit_2026_12_23/APPENDIX.md`, section 8): among strong
  files Route L's tree reads +1.2 ± 0.2 over today's, this tree +0.2 ± 0.2. So the raises read **-1.0 ± 0.3** there (one training each).
- That is among files of one kind, and such figures have misled here before (they also put MW above MWI, and strangers turned that round). So the true cost is
  unknown, which counts as over the line of 2.
- It decides the exam. Measured, `chances.py` with that cost added, 1,500 exams a cell:

| Chance of adoption if the raises cost, among strong files | 0 | 0.2 | 0.3 | 0.4 | 0.5 | 0.75 |
| --- | --- | --- | --- | --- | --- | --- |
| Case 1, as in the lab | 1.00 | 0.98 | 0.92 | 0.74 | 0.48 | 0.03 |
| Case 2, half of the gains | 0.90 | 0.73 | 0.51 | 0.26 | 0.09 | 0.00 |

- Free check question 7 reads this among strangers for the first time. But `read.py:85-86` prints "nothing to stop for", however far this tree is behind, as
  soon as fcpa6 wins more from Route L's tree, and that is the expected result.
- **Fix:** one more line in the rule, before the result is read: if this tree reads more than 0.3 behind Route L's among strangers, or more than 2 behind over
  the ten tables, stop and ask the owner. Put the measured cost into `chances.py` and print the table again.

**2. Free evidence on this very choice isn't cited, and more is due today.**
- **#302** trains today's tree, Route L's, MW and this one to 256M with today's trainer: three times the free check's length. Its page says "Don't pay for a
  training yet: the 256M strength readings finish first, at $0". It expected the first three around midday today, this tree tonight. It also warns that at seven
  bot tables the trees with the multiway raise are 1.44 ± 0.68 behind the same trees without it. I saw that some 256M files are there and didn't open them: they
  are registered to be read once.
- **#297** answers most of question 8 (a preliminary reading, four trainings). From 64M to 256M, two doublings, what fcpa6 wins extra from Route L's tree in
  flops of three or more fell by 1.17 ± 0.32 and is still +6.42. Option C needs about 2 for each doubling. **So C is out**, whatever the free check's one
  training says.
- **`claude/trainer-length`** asks, at $0 and by tonight, whether training beyond 3 rounds a situation still pays.
- **Fix:** cite the three. Wait for #302's reading of this tree: it costs a night and no money. If the owner wants to launch before it, say that it is open.

**3. The owner should be told more plainly what this buys.** The plan does say "adopted only by the weak tables" and "about level with R4". Three things are
missing:
- **Against the strongest real opponent it is probably about 1 behind R4.** L4096 reads -0.57 ± 0.32 against the outside bot, R4 +0.84 ± 0.25
  (`exam/first/RESULTS.md`). With the plan's own +0.35 for training the gap is 1.06 ± 0.41 (estimated). The average over four files hides that.
- Its own simulation wins the strong question in 0 of 4,000 exams. If adopted, the file replaces R4 as the base all the same.
- The three cases carry no weights, and none holds L4096's own error on fcpa6 (± 1.51) or the luck of one training. So 1.00 is not a chance of success. With
  finding 1 I would say 0.5 to 0.8 (a judgement, not a measurement).

**4. The attacker that decides has one raise size, and it is the size this tree was given.** fcpa6 raises the pot. This tree adds a pot-size raise. With
half-pot and two-pot raises instead (`off6`, #302), an attacker wins 2.52 ± 0.61 more from this tree than from today's in flops of three or more (9.36 from
Route L's), and 5.31 ± 0.30 in limped pots of three or more. wide-T has more sizes but rarely gets there (0.8% of its hands). So the exam can pass a hole that
is only partly closed. **Fix:** list it as a trade-off for the owner, and run `off6` on the finished file at $0, reported only.

**5. A Spot stop at the wrong minute makes the job fail after all its training.** Measured once each, with the real job and supervisor on a small game:
- The small result files wait behind each 99 GB checkpoint (`tools/cloud/supervisor.py:1547`, about 22 of every 32 minutes), while the strategy files have a
  lane of their own. I killed the machine when a strategy file was in the bucket and its line in `stages.jsonl` wasn't. The next machine kept the file, wrote no
  line, trained to the end and then stopped with "the trainer finished without big-tree-2321000.bps and its line". State: failed. No matches, no result page.
  The four strategy files were in the bucket. The chance is a few percent at most (estimated).
- If uploads run under 52 MB/s (75 was measured once), the small files never go up. I killed the machine then too: the next one measured the speed again and
  trained to four other lengths. `DETAILS.md` says that a restart never changes them.
- **Fix:** let the uploader send the small files after each checkpoint, even if the next one is waiting, and let `trained()` accept a whole file without its
  line (cost "unknown"). If the code stays as it is, add to `LAUNCH.md`: after an hour, look whether `s1b-bp2-points.json` is in the bucket, and after a
  "failed" the longest file still goes to the exam.

**6. After two Spot stops the third file sits the exam, and nobody says what that means.** The budget's stop comes at 446 minutes, the plan needs 373, one stop
costs up to 70 (by `length.py`'s sums). The 150-minute file has 0.9 times L4096's training a situation. In case 1 it would be adopted in 0.84 to 0.92
of the exams, not 1.00 (measured). The 15-minute margin is also shorter than a save and its upload (24 minutes), so the bucket's last checkpoint can be about 54
minutes old.
**Fix:** `BUDGET_MARGIN_MINUTES=30`, and one sentence: is the third file examined, or the training finished first?

**7. The weak tables' price is one row of six.** `-1.1` is the first row (+7.2 against +6.1). Over all six rows of the same table Route L's tree averages +9.4
and this one +4.0, so -5.4. Scaled to what limps gave at full size (+3.3, not +9.4) that is about -1.9 (estimated), and the chances stay 1.00 and 0.90
(measured). At -3 case 1 falls to 0.14. In its favour: over four trainings with strangers this tree read +3.66 ± 0.33 over today's. **Fix:** use -1.9 and say why.

**8. Small.** The curve of the four files will look steeper than it is: the discounts cover 79%, 39%, 20% and 10% of their training, so don't buy more hours on
it alone. Free check question 5 says that the full run gives a situation about as much training as R4 had. `DETAILS.md` says 0.7 times.

## What each blank should do

| Blank | Stop, or change the choice, if |
| --- | --- |
| fcpa6 on both trees again | fcpa6 doesn't win less from this tree by 2 errors: stop (the plan says so) |
| Question 8, option C | C is out on #297. If A stops too, train nothing |
| The two extra raises | More than 0.3 behind Route L's tree among strangers, or 2 over the ten tables: ask the owner (**not in the plan**, finding 1) |
| Today's trainer among strangers | Behind today's early file by 2 errors and 0.5: stop (in the plan). A reading of 0.3 to 0.5 behind: ask the owner. The full run gives 0.7 of R4's training, the check compares at equal training |
| Discounts, 8% or 27% | 27% wins by the rule: the end moves to about 2.2 billion, and config, tests and dry run are done again before the launch (**not in the plan**). It would still pass the job's own checks |
| Search on this file | An illegal move, or it doesn't run: ask the owner. This file would be the base that search stands on (the rules name only illegal moves of the files themselves) |
| RESULT | Any "stop and report" line of `read.py`: no launch that day |

## The other questions

- **Length: right.** The sums repeat ($9.69, 373 minutes). The last two and a half hours cost about $3.90 and lift case 1 from about 0.88 to 1.00. More hours
  don't fit the cap.
- **A better use of the same $10? I see none.** Nothing in the lab beats today's tree clearly among strangers (this one +0.09 ± 0.12, MW behind). More training
  of R4 is worth about 0.3 to 0.6 (estimated), about what the strong question needs at best. So inside this step the money buys weaker players, not strategic
  strength. That is a fair purchase if the owner wants it, and it is theirs to say.
- **What we still won't know afterwards:** whether the raises or the limps made the difference at full size, what a second seed gives, and how it plays strong
  people.

## Checked and fine

- **Tests and practice run (measured).** `tools/big_tree` and `tools/fast_trainer` pass. The practice run passes with an empty environment: Python 3.11, no
  Rust, no HOME, the PATH of a bare Debian. The job needs only its engine and the standard library. So the fault of 24 December isn't here.
- **Killed during the speed measurement:** the next machine starts again from nothing, as it should. **The engine killed twice on one machine,** after the first
  and after the third file: it went on from its checkpoint and finished (measured).
- **Sizes (measured with the engine):** 8.25 billion slots, 99.5 GB in memory, 99.0 GB a checkpoint, 16.5 GB a file. They match the plan. It is the first 100 GB
  training on a 128 GB machine. If it doesn't fit, that shows in the first hour, for about $1.20 to $1.60.
- **Disk, prices, reading back from the bucket, seeds, the file to beat:** no finding.

## Re-check

24 December 2026, 09:45 UTC, on commit 9028a66a. $0 spent. I read the code and ran the real engine under the real supervisor, on Python 3.11 with an empty
environment.

**Launch after one line in the settings and six written rules.** All of it costs $0. The rules have to be on the branch before tonight's results are opened.

### 1. The fixes in the job: they hold. One new fault, in the last upload

| What I tried (measured) | What happened |
| --- | --- |
| Machine killed with the second file in the bucket and its line not; the same with the fourth | The next machine finished: `trained`, all four files, only that file's cost is unknown |
| Engine killed, with a broken half-written `.part` file left on the disk | It wrote the file again. Its last checkpoint was byte for byte that of a run that never stopped |
| Second file cut to half in the bucket | The engine's own checksum refuses it at the third file: "it is damaged". Stops, never trains on it. The size check in `trained()` is a second net. All our 200-group files of one tree are within 200 bytes of each other, so 4,096 is a safe limit |
| Budget's stop, then a second start | With the same cap it stops at once and trains nothing. With a higher cap it went on from the checkpoint, to the same four lengths, and finished |
| `tools/big_tree`'s tests on bare Python 3.11 | All pass |

**The new fault: the run can end as "done" and delete its machine before its results are out.** At the end the supervisor waits 10 minutes for the upload that
is running and 10 more for the rest (`FINAL_UPLOAD_SECONDS`, 600 unless set, `supervisor.py:1929` and `:1935`). The last checkpoint and strategy file are 116
GB, 26 minutes at 75 MB/s, and the matches take only 10 of them. So below about 64 MB/s (estimated) the small files never go up. I made that happen on the small
game (measured): state "done", four strategy files in the bucket, but no `s1b-bp2-training.json` (it holds the sizes and sha256), no curve, no final summary, no
last checkpoint. "Done" can't be resumed. 75 MB/s was measured once, and a paid run has lost its last four small files this way before (`experiments.md`,
"Incident"). I missed this in the first review.
**Fix: `FINAL_UPLOAD_SECONDS=1800` in `cloud-big-tree.env.example`.** It costs time only when it is needed. It also helps the 30 minutes before the cap: with
600, a checkpoint whose upload had just begun can be cut off.

**The third file's rule** is right. `LAUNCH.md` should say how: `BUDGET_USD` counts what is spent already, so $3 more, with the owner's yes, means 15, and then
`resume`.

### 2. The discounts: the config is right, and 27% is sound as a default, not as a gain

- **Units: right.** `linear` counts iterations, the same count as the four lengths. 40 steps of 55 million end at 2.2 billion, 27.0% of 8.14 billion. The share
  moves with the speed: 20% at 600,000 iterations a second, 41% at 300,000. Harmless by #345, where 27% and 100% did equally well.
- **A restart inside the discounts: exact.** Stopped three times inside them, one thread, the last checkpoint is byte for byte the same (measured).
- **Speed: no change to speak of.** 40 passes over the table as before, about a second each (estimated from the lab's figure).
- **The first two files** lie wholly inside the discounts. They are good files, but against R4, a relative, they may look up to 0.3 better than they are (#345:
  +0.77 against +0.48 head to head, +0.25 against +0.27 at the stranger). So the curve can look flat too early. Don't read "more hours don't pay" from it.
- **The evidence:** +0.27 ± 0.06 is one training of each on the other trainer. Two trainings of one recipe have differed by 0.3 to 0.5
  (`trainer_length/README.md` on its branch), so the gain isn't shown, only that no harm was seen. wide-T's +5.1 ± 6.2 leaves room for some. Changing the rule
  before the matches is fine.

### 3. Results that ought to stop the run tonight and wouldn't

I gave `read.py` a made-up night (measured): level with today's tree at all ten tables, 0.29 behind Route L's among strangers, 1.9 behind it at the tables,
fcpa6 2.2 ± 0.9 less. **Every line said "nothing to stop for". The chance of adoption with those figures is 0.00.**

1. **No gain at the weak tables passes.** It is the only thing that can get this file adopted. *Stop if this tree isn't ahead of today's by 2 errors, over the
   ten tables and over the exam's three kinds.*
2. **Each line is read alone.** 0.29 behind and 2.2 less for fcpa6, with the full weak gain, pass every line at a chance of 0.70, or 0.44 with half the
   training's gain. *Put the measured cost and fcpa6's measured drop into `chances.py` as one row. Under 0.5 in case 1 or 2: ask the owner.*
3. **No 27% file meets a stranger or an attacker.** Questions 1, 5 and 7 use the 8% files, question 6 only plays copies. *Add LONG: fcpa6 on question 7's deals,
   and among Sb and Mb. If fcpa6 wins more from it than from MWI by 2 errors, or it is over 0.3 behind MWI: use the 10% config.*
4. **Bets off the menu have no line.** 20 behind against pot raisers passes (measured). *Ask the owner if this tree is behind today's by 3 errors and by more
   than 2 at any of question 2's four.*
5. **A failed step looks like a pass.** Without fcpa6's result `read.py` leaves out the strangers' and Route L's rules and ends normally. The searcher's illegal
   moves are printed without a rule. *No launch unless `failed.txt` is absent and all six "Rule:" lines are there, and give the searcher its own.*
6. **"Neither speaks against this run" has no figures** (`LAUNCH.md`). *#302: stop if this tree "loses M's strength" or the hole isn't "still closed" by its own
   registered rules. The outside bot's file: on "yes, as it is" don't train, on "only with the council" ask the owner, and say now what "open" means, because
   its page expects fcpa6 to stay unclear after one night.*

Smaller: 0.29 behind today's early file passes too. The full run has 0.7 of that comparison's training, worth up to 0.19 more (`length.py`). So ask the owner
from 0.1 behind, not 0.3.
