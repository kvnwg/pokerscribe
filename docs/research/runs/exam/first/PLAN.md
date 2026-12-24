# The first real exam: is L4096 the new base?

**The question.** Is L4096 (the tree with limps, 4,096M iterations) adopted as the new base? If it fails, is R4 (today's tree,
4,096M)? L4096 read best of all in the exam's trial. It is already trained, so this is the shortest way to a first adopted
six-max file. **Not launched.** The owner says yes or no. `LAUNCH.md` has the commands.

| What | Setting |
| --- | --- |
| Versions | L4096 and R4, in the same seat on the same cards. Today's best and the fixed file: R+ |
| Strong files | R+, the small stranger, the outside bot, our own second stranger (**not trained yet**: the one blank) |
| Tables | Both seatings, the three weak kinds, the seven old tables for the record. B0 on a free container |
| Attackers | fcpa6 100,000 deals, wide-T 22,000, against R+. BR6 for R4 against R+. BR6 for L4096 in its own tree: the last step, reported |
| Judging seeds, never used | 1,316,710 (test 1), 1,316,711 (test 2), 1,316,712 (attackers and BR6) |
| From the trial | The small stranger and the small file, by sha256 |

**The four known bad versions stay in.** The exam's rule asks for them in every exam, and without them its page trusts nothing.
They cost about 20 minutes and $0.50 here. Leaving them out would be a change of the rule, so that is the owner's choice.

## What each verdict means, fixed now

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt | It clearly beats R+ among strong files or weak players, twice on fresh cards, and breaks no limit | It may become the base |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: it breaks none, but no clear win either. "Why" says which | R+ stays, or the other file |
| not yet | Something is missing or has too few hands | No answer. The job goes on from where it was |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**Adopted doesn't mean unbeatable.** The exam asks who is better than R+. In the match of 24 December the outside bot beat both files we
have: R4 by 1.41 ± 0.15 and R+ by 2.16 ± 0.16. L4096 has never met it.

**If both pass**, the two are compared directly: L4096 minus R4 in the same seat on the same cards, both tests together.

1. Over all strong files: whoever is ahead by 2.5 standard errors is the base.
2. If nobody is: the same at the weak tables.
3. If nobody is there either: R4, because BR6 has seen it.

**If the base would be L4096, BR6 in its own tree comes first.** The exam's word stays as it is. But the base isn't switched before the
owner has seen the figure and said yes, if

- BR6 wins over 5 bb/100 more from L4096 in its tree than from R+ in R+'s, or
- the figure couldn't be read. Then the page says why.

`prepare.py result` prints this answer. It is code, with tests (`tools/exam/tests/test_first.py`). No second try on other seeds.

## If it ran today, with the outside bot alone

**Nobody could be adopted.** The rule asks for two full-size strangers, and our own second one isn't trained yet. The best the page could say is
"ready to adopt, strangers missing", and the answer "No answer yet". It could still refuse a file. It would cost nearly as much
($1.75) and use up the fresh judging seeds, so the whole exam would have to be paid again on others. The kit therefore refuses to write its
config until `strangers/second/file.json` exists. **From then on the launch takes minutes** (`LAUNCH.md`, part B).

## The chances

4,000 made-up exams each, through the exam's own reader (`chances.py`). R4's truth is always its own readings, against the outside bot too.

| The truth about L4096 | L4096 is adopted | What stops it | R4 is adopted | The new base: L4096, R4, still R+ |
| --- | --- | --- | --- | --- |
| 1. The trial's readings | 1.00 | nothing | 0.98 | 1.00, 0.00, 0.00 |
| 2. Worse: half the gains, attackers at the average of both readings (fcpa6 +4.3, wide-T -0.6) | 0.95 | fcpa6 0.04 | 0.98 | 0.78, 0.21, 0.00 |
| 3. Much worse: the attackers of 17 December (+9.3, +11.9), and 0.5 behind every stranger | 0.00 | fcpa6 0.94, strangers 0.65, other seating 0.65, wide-T 0.59 | 0.98 | 0.00, 0.98, 0.02 |

**fcpa6 is the likeliest to stop it.** Its error at full size is about 1.5. So L4096 passes for sure at a true +4, has an even
chance at about +7, and fails at +9. The two readings so far, +0.4 ± 3.0 and +9.3 ± 3.4, average +4.3 ± 2.2. The second risk is
the two full-size strangers, which L4096 has never met.

## What this exam can't tell about L4096

- **How exploitable it is by BR6, next to R+.** BR6's limit compares two files on one tree. L4096 has another, so its figure is only reported.
- **How it plays against people who limp.** The outside bot knows limps but hardly limps itself, and no other strong file here does.
- **Whether search works on its tree**, or other stacks, or rake. Nothing of that is in the exam.
- Weak players here are models, not people.

## BR6 in L4096's own tree

It is the job's very last step. The page is written before, so a failure there costs the exam nothing.

| | Measured | Expected for L4096 |
| --- | --- | --- |
| Does it run? | Yes, on a small file with limps (10 groups), and as the job's step, on 4 cores | |
| Training | A short training finds less: with 10M hands each, BR6 read 17 bb/100 lower on the larger of two small files, and +57 after 128M | 2.5 times R+'s: 1,500M, in proportion to the file |
| Minutes | A training hand costs 1.6 times as much there. On R+'s tree 600M took 188 to 202 seconds in the trial | about 16, $0.40 |
| Memory | It rises with the training, up to what the program reserves: 6.6 times the file. Of that, long trainings used 62% (a file of R+'s size, 24.0 to 25.6 GB) to 76% (128M on the small file with limps, 5.7 GB) | 60 to 75 GB. It can't pass 100, and the machine has 128 |

It starts only if about 100 GB are free, and is cut off after 40 minutes. If memory runs out all the same, the machine stops the whole job
and starts it again. The job counts these starts, and gives up after two.

## Time and cost

`c4a-highcpu-64`, Spot, about $1.52 an hour. **About 70 minutes and $1.80. Cap $4** (2.6 hours). From the trial's real 39 minutes:

| Compared with the trial | Minutes |
| --- | --- |
| One BR6 less, nothing trained, one file fewer for the attackers | -9 |
| Our own files' tables: 319M hands instead of 258M | +4 |
| The outside bot in both seatings, three files in its seat | +21 |
| BR6 in L4096's own tree, the last step | +16 |
| **This exam** | **about 70**, the page after 55 |

**The outside bot's share is measured, not guessed:** 17 minutes for five of it at a table, 4 for one of it, half a minute for the ends of
its parts, or about $0.55. The match on the same machine held 2,734 and 12,113 deals a second (six hands each) from start to end, with 16 servers
and 8 askers each. The exam now uses the same 16 and 128. With everything half as fast: 2 hours 20, $3.60.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| BR6 has no limit for L4096 | **Unknown**, so over the line of 2 | fcpa6 and wide-T decide. BR6 in its own tree is read, and over 5 more the owner decides |
| L4096 passes fcpa6 with a true loss of up to about 7 | That much against such an attacker | Limit 10, error included, is the approved rule |
| The outside bot plays 9,000 sessions, not 15,000 | Nothing on average. The error is 0.19 to 0.20 | The limit of 0.22 |
| Two versions in one exam | Two chances of a false win, at two questions each. Each needs 2.5 standard errors twice, so about 0.0002 in all | The second test |
| BR6 only just saw `cut` in the trial (+5.9, limit 5) | A smaller hole in R4 would pass | Nothing here |

**Coverage.** Strong files with the same menu (R+, the second stranger), with another menu (the outside bot), weak players of three kinds,
two attackers with bets off the menu.

## The dry run

24 Dec 2026, $0: the whole job on 4 cores with small files in place of the real ones (`dry_run.py`). **Bare Debian 12, Python 3.11.2, Rust
outside the PATH, as on the rented machine.** 19 minutes from nothing to the page. Tuning seeds, tiny tables, so its figures say nothing.

| Step | Seen |
| --- | --- |
| Build, prepare, known reading | The small files were taken by sha256, not trained again. The known reading came out the same to the last digit |
| The outside bot | Downloaded (28 GB) and locked up: 25 addresses tried and none reached, 17 of our paths tried and none readable, no rights |
| Its tables, both seatings | 791,503 decisions, 0 unusable. `twin` reads exactly 0 in both seatings |
| The launch's own setting, 16 servers and 128 askers from one program (tried by itself, not on Debian) | Both seatings played, 901,653 decisions, 0 unusable. The same results to the last digit as with 16 askers |
| Attackers, BR6, the page | Done. BR6 in the other tree came in afterwards and was tried on this run's results: once cut off, with the reason on the page, and once to its end |
| The answer (`prepare.py result`) | "No answer: the exam itself can't be trusted", as it must be with 40 sessions a table |
| B0 beside it | Done, 37 seconds |

**An earlier try stopped twice, and both times rightly.** The Debian copy wasn't the real root of its file tree, so the bot's lock
couldn't be made, and then didn't hold. The job never started the bot. The fault was the test's, not the lock's. It also showed that a
stopped job goes on without playing a finished table again.

**What it can't show:** the speed on 64 cores with several servers (the match of 24 December did), the real files' memory, and the second stranger's
real card tables.
