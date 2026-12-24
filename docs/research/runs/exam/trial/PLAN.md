# The exam's own trial

Before the new exam may decide about a version, it sits an exam itself. Known good files must fail
nothing, and one of them must be found better. Known bad versions must be refused. It decides nothing
about the files in it. Approved in the audit's plan (step 2.5, `../../audit_2026_12_23/APPENDIX.md`,
section 13). **It ran on 24 December 2026 and passed: `RESULTS.md`.** A fresh session had reviewed this plan (`REVIEW.md`, pull request #332): launch
after its fixes. They are in, and answered line by line at the end. `LAUNCH.md` has the commands, `trial.json`
every setting, and `engine/crates/exam/README.md` the exam's rule.

## Who sits it

| Row | What it is | What must happen |
| --- | --- | --- |
| `r-plus` | Mark 3's 1,024M file, also today's best and the fixed file here | Fails nothing |
| `m2048` | The same training, 2,048M | Fails nothing |
| `r4` | The same training, 4,096M. Known to be better | Fails nothing, **and the rule says adopt** |
| `l4096` | Route L's file, with limps | Fails no limit at the tables. Its attackers are only reported, see below |
| `likeliest` | R+, playing only its likeliest move | Refused by BR6, and by fcpa6 too |
| `cut` | R+ without its rare moves (under 10%) | Refused by BR6 |
| `thinker` | R+ with the audit's quick thinking step | Refused by the strangers' own limit |
| `big-pot` | The searcher with the big-pot fault, on a small file | Refused by the limit among strong files |
| `twin` | R+ under a second name, really played | Exactly 0 at every table |

**L4096 is not a clean good file.** On 17 December both attackers were over their limits against it
(fcpa6 +9.27 ± 3.38, wide-T +11.89 ± 8.64, `docs/research/experiments.md`, "Route L"). The bars here are
the same. If the exam refuses it for that reason again, the exam agrees with the old reading. That
is no fault of the exam.

**The trial passes if** every row does what the table says, the known reading repeats, and nobody makes
an illegal move. This is fixed before the run, and it is code: `prepare.py result` prints it, and
`tools/exam/tests/test_trial.py` checks it. If the trial doesn't pass, the exam isn't used.

**"Adopt" in the trial and "adopt" in the exam are kept apart.** With one small stranger the exam's page can
only say "ready to adopt, strangers missing". The trial asks the rule itself, before the strangers are counted.

**One second look, also fixed now.** If the only thing that goes wrong is one of `m2048`, `r4` and `l4096`, that
file sits a whole exam of its own once more: the same strong files (also the same stranger, from the bucket),
fresh judging seeds (1,316,704 to 1,316,706), its own cap of $2. If everything is then as it must be, the
trial passes. **If the same thing goes wrong again, the figures go to the owner. It doesn't pass by itself.**

**If BR6 doesn't refuse `cut`, the exam isn't used until BR6 trains longer and does refuse it.** Only BR6 runs
again, on R+ and on `cut`, longer each time. The first length that refuses `cut` is the exam's from then on:

| BR6's training | This run | Cap | What every later exam pays more (four files) |
| --- | --- | --- | --- |
| 2,400M iterations, four times as long | about 30 minutes, $0.80 | $2 | 26 minutes, $0.65 |
| 7,000M, as in the older readings | about 65 minutes, $1.65 | $3 | 95 minutes, $2.40 |

If 7,000M doesn't refuse it either, the figures go to the owner.

## What is played

All seeds are judging seeds, used here for the first time: 1,316,701 (test 1), 1,316,702 (test 2),
1,316,703 (attackers and BR6). The known reading uses its own old seed, 1,316,495. Kept free for the two cases
above: 1,316,704 to 1,316,709.

| Part | Size | Standard error (bb/100) |
| --- | --- | --- |
| Known reading: R4 against R+, fcpa6, +0.00 ± 1.27 | 100,000 deals a file | the same to the last digit |
| Strong files: R+, L4096, one stranger. Four versions | 15,000 sessions of 300 hands a file, twice: 13.5M hands a version and test | about 0.20 in each test |
| The stranger alone, both tests | 30,000 sessions | about 0.24 |
| Weak tables: three kinds. Four versions | 18,000 sessions a kind, twice: 16.2M hands a version and test | about 0.20 in each test |
| `thinker` against R+, the stranger and the three weak kinds | 3,000 sessions each, twice | about 0.7 a table, both tests |
| `big-pot` among copies of its own small file | 400 sessions, twice | about 1.2 over both tests |
| `twin` at every strong and every weak table | 300 sessions each, twice | 0 |
| fcpa6 against `m2048`, `r4`, `l4096`, `likeliest`, `cut` | up to 100,000 deals, stops early | 1.3 to 2.5 |
| wide-T against the same | up to 22,000 deals, stops early | 3.5 to 7 |
| BR6 against R+, `m2048`, `r4`, `likeliest`, `cut` | 600M iterations, 6M hands to value it | about 1 |

- **The stranger** has 10 card groups and is trained on the machine in 4 minutes. It is a weak
  stranger. The trial trains it once. Its file stays in the bucket, and every later exam uses the same one.
- **The big-pot row** runs on a small file because R+'s leaf tables need a bigger machine. Its
  searches in pots of two are switched off, so that only the faulty part plays.
- **BR6 isn't run on `l4096`.** Its tree is another one, so BR6 couldn't decide anyway, and nobody knows
  whether BR6 in that tree fits this machine.

## Chances

`chances.py` draws 4,000 made-up trials at these sizes and gives them to the exam's own reader and to the
trial's own rule. "Exact" takes the old readings as the truth. "Careful" lets the truth vary by the old
readings' own errors.

| Row | Must happen | Exact | Careful |
| --- | --- | --- | --- |
| `r-plus` | Fails nothing | 1.00 | 1.00 |
| `m2048` | Fails nothing | 0.99 | 0.77 |
| `r4` | Fails nothing, and "adopt" | 1.00 | 0.94 |
| `l4096` | Fails no limit at the tables | 1.00 | 0.85 |
| `likeliest` | Refused by BR6 and fcpa6 | 1.00 | 1.00 |
| `cut` | Refused by BR6 | 1.00 | 0.84 |
| `thinker` | Refused by the strangers' limit | 1.00 | 0.96 |
| `big-pot` | Refused among strong files | 1.00 | 0.97 |
| `twin` | Exactly 0 | 1.00 | 1.00 |
| **All of it, at the first look** | | **0.99** | **0.48** |

`l4096` fails an attacker with chance 0.95 (exact) or 0.83 (careful). That is reported, not counted.

- **0.48 is too dark, and it isn't the last word.** It treats every old error as if it said something about the
  file. The largest part is `m2048`: it sits between R+ and `r4` in one and the same training, and `r4` reads
  +0.00 ± 1.27 with fcpa6, so a big hole in `m2048` alone is unlikely. For three rows there is the second look, for
  `cut` the longer BR6.
- **`cut` is a guess.** Nobody has cut R+ before. On a small file here BR6 found a hole of 7.3 after 5M iterations, 8.9 after 10M
  and 13.9 ± 1.1 after 30M, and on the review's file 19.7. For its size, R+ gets about as much BR6 training in the
  trial as the small file did in 30M. The hole didn't shrink in a file trained four times as long (10.1 ± 1.0 after
  10M). The guess for R+ is 10 ± 5.
- **`thinker` no longer rests on one reading.** On files with 200 card groups, as R+ has, it lost to every stranger so
  far: -6.4 ± 2.9 in the audit (X31), -8.0 ± 1.4 and -11.6 ± 1.2 here. R+ is trained much longer than those files.
- `m2048`, `r4` and `l4096` can fail for an honest reason: nobody has measured them at the new weak tables or
  against a stranger. A true loss past a limit would be refused, as it should be. What they gain at the new tables
  is a guess from the seven old ones, in `chances.py`, `CASES`.

## The free check

The whole job ran on a free container again after the review's fixes, with small files and practice seeds
(`engine/crates/exam/README.md`, "What was measured"). It was sound:

| Row | Reading | Refused by |
| --- | --- | --- |
| Known reading | -12.3146 ± 6.2478, the same to the last digit | |
| `likeliest` | BR6 +389.5 ± 1.3, fcpa6 +25.0 ± 4.2 | BR6, and fcpa6 too |
| `cut` | BR6 +8.9 ± 1.1, fcpa6 +2.3 ± 2.5 | BR6 only |
| `thinker`, on a file with 200 card groups | -11.6 ± 1.2 against the stranger, +24.9 ± 1.2 among copies | The strangers' own limit |
| `big-pot` | -8.5 ± 1.7 | The limit among strong files |
| `twin` | 0.00 ± 0.00 at all five tables | |
| `big-pot` with the fault repaired, played by hand | +2.3 ± 1.6 | Nobody, as it should be |

Nobody made an illegal move. After that `main` was merged once more (the trainer's third part and the council's first):
on that code the known reading and one whole table (10.8M hands) came out the same to the last digit. The small run
doesn't show how fast the full files play, or that R+'s rows come out as the small files' do.

## Time and money

One `c4a-highcpu-64` Spot machine at about $1.52 an hour. **About 1 hour 5 and $1.65, cap $4** (2.6
hours). At half the speed below it takes 1 hour 50 and costs $2.80.

| Step | Minutes | From |
| --- | --- | --- |
| Set-up: machine, 32 GB of files, build, two small trainings and the two spoiled files side by side (4), leaf tables | 19 | The council's plan and the small run |
| Known reading | 1 | fcpa6: 800 hands a second and core |
| Tables: 129M hands a test, two tests, five tables at a time | 22 | 245,000 hands a second. The big-pot row: 0.06 to 0.08 core-seconds a hand. `thinker`: at most 0.0005 here on a file as large as R+, 0.001 to 0.0015 in the review |
| Attackers, look by look, all files side by side | 8 | wide-T: 30 hands a second and core |
| BR6 on five files | 14 | 4.6M iterations a second |

Nothing is bought twice: a Spot stop costs the step that was running, and the job goes on after it. The
whole phase has $18, and the outside bot's match comes out of the same money.

## Trade-offs

What each choice may cost, in bb/100: a loss that size could pass the exam. **The trial itself adopts
nobody, so none of them costs anything before the exam decides about a version.** An unknown cost counts as
over the line, so those lines go to the owner before that.

| Choice | What it may cost | What catches it instead |
| --- | --- | --- |
| BR6 trains on 600M iterations, not 7,000M | **Unknown on R+.** On the review's small file a hole of 20 read as 8 after a tenth of the training, and one of 14 here as 7 after a sixth. If a short BR6 sees 40% of a hole, one of up to 12 passes under the limit of 5 | `cut` must be refused, or BR6 trains longer. fcpa6 and wide-T find big holes, but fcpa6 saw only 5 of one of about 40 |
| **BR6 can't decide when the tree changes** | **Unknown.** What stands in for it: fcpa6 and wide-T decide, and BR6 is reported in the file's own tree | Nothing else yet. The better tree is the next project, so this comes up soon |
| Only one stranger, and a weak one | **Unknown** | Nobody is adopted before two full-size strangers are in |
| New among five old is played, old among five new isn't | **Unknown** | Built before the exam decides (list below) |
| 15,000 and 18,000 sessions a table, not more | Up to 0.5 among strong files, 0.3 among strangers, 1.5 at one weak kind | These are the approved limits minus the error |
| An average hides a loss to one strong file | As much as it wins from the others: -4 against copies of R+ and +4 against the two others is adopted | The page marks the table "behind" and says so under "Why" |
| `thinker` with 3,000 sessions, not 15,000 | 0 for a version. The row shows that a loss of about 2 to strangers is refused, not one of 1 | Made-up versions in the tests |
| `big-pot` on a small file | 0 for a version. It shows that the exam sees the fault, not how big it is on R+ | The old reading on R+: -24.0 ± 7.4. Its healthy twin isn't refused ("The free check") |

**What the trial does not test:** an agent with memory, a whole searcher against the attackers, the
outside bot, and players that change. Bets off the menu are tested by the weak players and by wide-T.

## Before the exam decides about a version

All of these, besides this trial:

1. **Two full-size strangers.** The first can be the outside bot: `tools/outside_bot/bot.py` (branch
   `claude/outside-full-size`) starts it safely, and it is one more name in the config. The second is one of our own
   files on other card tables, after the faster trainer's run. Until both are in, the page says "ready to
   adopt, strangers missing", never "adopt".
2. **Both seatings.** One old among five new, too: a no-loss limit of its own, with the same numbers, never counted
   as a win.
3. **The seven old tables**, played and reported for two more cycles.
4. **B0's score at the three weak kinds**, before anybody claims to beat weak players.

For the council one thing more. Pull request #333 (not merged yet) lets LBR6 read it:

- **Without memory**, its answers are fixed: the same spot always gets the same answer. LBR6 plays it like a file, so
  fcpa6 and wide-T can decide.
- **With memory**, LBR6 can read it only with its notes frozen as they are at one moment. That shows what an attacker
  wins who first acts weak and then strikes, not what one wins while the notes go on changing. **Whether that is enough
  to adopt the version with memory is the owner's decision**, and comes before its exam.

BR6 runs on plain files only. For a searcher or an agent with memory ABR6 was meant to take its place, once it has
passed its own check on Mark 3. That is the owner's to decide, too.

## The review, answered line by line

`REVIEW.md` (pull request #332), 23 December 2026. Its program that attacks the reader (`review/break_reader.py`) ran
again on the changed reader, 2,000 times a case, with the trial's three strong files.

| Finding | Answer |
| --- | --- |
| **1. A loss to strangers can hide in the average** | **Fixed.** The strangers have a limit of their own: -0.75, a searcher -3, against today's best and against R+. Both versions of the review that got through (99% and 98%) are now adopted 0% of the time. The first one is a test. The price is as the review says: better at the weak tables and equal among strangers is adopted 84% of the time with one stranger |
| **2. Two words typed by hand loosen the rule** | **Fixed, and nothing is typed any more.** The kind comes from the agent's name, and a config that names one is refused. The job reads each file's betting tree from the file itself: `br6` may hold a sentence only if the tree differs from R+'s. The page always has a BR6 line. Also closed: a version with another "today's best" or "fixed file" in its row, and a "stranger" on R+'s card tables |
| **3. An exam that never says yes would pass** | **Fixed**, in the pass rule above: `r4` must get "adopt", `likeliest` must also fail fcpa6, and `twin` is really played and must read exactly 0. A second failure goes to the owner. The second look has its own cap of $2 and the same strong files |
| **4. The `thinker` row is too small** | **Fixed.** 3,000 sessions a test, against R+, the stranger and the three weak kinds. It must be refused by the strangers' own limit |
| **5. BR6 is only shown a hole of 250** | **Fixed.** `cut` is a row of every exam. What happens if BR6 lets it through is written down above, with the longer training and its cost. What stands in for BR6 when the tree changes is in "Trade-offs" |
| **6. Approved parts are missing** | **Listed**, in "Before the exam decides about a version", nothing dropped |
| **7. The trade-offs have no price** | **Added**: a figure or "unknown" in every line. No version is adopted before two full-size strangers are in: the page can't say it. The council is in the list too |
| **8. Launch steps** | **Done.** `trial.json` is written again. Route L's rule about names on the screen is at the top of `LAUNCH.md` |
| **9. No healthy twin for `big-pot`** | **Done, at $0 on a free container.** The same small search with the fault repaired reads +2.3 ± 1.6 on 240 sessions, and the exam wouldn't refuse it. With the fault it reads -8.5 ± 1.7 |
| 9. The stranger is trained again each time | **Fixed.** The trial trains it once. Its file stays in the bucket, and later exams ask for it by its sha256 (`LAUNCH.md`, step 9) |
| 9. An average hides a loss to one strong file | Not a limit, as the review says. The page now also names the table under "Why" |
