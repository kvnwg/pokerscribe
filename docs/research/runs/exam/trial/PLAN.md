# The exam's own trial

Before the new exam may decide about a version, it sits an exam itself. Known good files must fail
nothing. Known bad versions must be refused. It decides nothing about the files in it. Approved in
the audit's plan (step 2.5, `../../audit_2026_12_23/APPENDIX.md`, section 13). **Not launched: a fresh
session reviews this plan first.** `LAUNCH.md` has the commands, `trial.json` every setting, and
`engine/crates/exam/README.md` the exam's rule.

## Who sits it

| Version | What it is | What must happen |
| --- | --- | --- |
| `r-plus` | Mark 3's 1,024M file, also today's best and the fixed file here | Exactly 0 everywhere. No win, no fail |
| `m2048` | The same training, 2,048M | Fails nothing |
| `r4` | The same training, 4,096M | Fails nothing |
| `l4096` | Route L's file, with limps | Fails no limit at the tables. Its attackers are only reported, see below |
| `likeliest` | R+, playing only its likeliest move | Refused by BR6 |
| `thinker` | R+ with the audit's quick thinking step | Wins from R+ but not from the stranger |
| `big-pot` | The searcher with the big-pot fault, on a small file | Refused by the limit among strong files |

**L4096 is not a clean good file.** On 17 December both attackers were over their limits against it
(fcpa6 +9.27 ± 3.38, wide-T +11.89 ± 8.64, `docs/research/experiments.md`, "Route L"). The bars here are
the same. If the exam refuses it for that reason again, the exam agrees with the old reading. That
is no fault of the exam.

**The trial passes if** the known reading repeats, all three bad versions are refused for the reason
above, `r-plus`, `m2048` and `r4` fail nothing, `l4096` fails no limit at the tables, and nobody makes an
illegal move. This is fixed before the run. If it doesn't pass, the exam isn't used, and the failed
row is looked at first.

**One second look, also fixed now.** If the only thing that goes wrong is that `m2048` or `r4` fails a
limit, that file sits a whole exam of its own once more, on fresh judging seeds (1,316,704 to 1,316,706,
about $1). If it fails the same limit again, the file really is worse there and the exam was right: the
trial passes. If not, the exam isn't steady enough and isn't used.

## What is played

All seeds are judging seeds, used here for the first time: 1,316,701 (test 1), 1,316,702 (test 2),
1,316,703 (attackers and BR6). The known reading uses its own old seed, 1,316,495.

| Part | Size | Standard error (bb/100) |
| --- | --- | --- |
| Known reading: R4 against R+, fcpa6, +0.00 ± 1.27 | 100,000 deals a file | the same to the last digit |
| Strong files: R+, L4096, one stranger. Four versions | 15,000 sessions of 300 hands a file, twice: 13.5M hands a version and test | about 0.20 in each test |
| Weak tables: three kinds. Four versions | 18,000 sessions a kind, twice: 16.2M hands a version and test | about 0.20 in each test |
| `thinker` against R+ and the stranger | 400 sessions each, twice | about 1.9 a table, both tests |
| `big-pot` among copies of its own small file | 400 sessions, twice | about 1.2 over both tests |
| fcpa6 against `m2048`, `r4`, `l4096`, `likeliest` | up to 100,000 deals, stops early | 1.3 to 2.5 |
| wide-T against the same | up to 22,000 deals, stops early | 3.5 to 7 |
| BR6 against R+, `m2048`, `r4`, `likeliest` | 600M iterations, 6M hands to value it | about 1 |

- **The stranger** has 10 card groups and is trained on the machine in 4 minutes. It is a weak
  stranger. The two full-size ones come from the faster trainer later.
- **The big-pot row** runs on a small file because R+'s leaf tables need a bigger machine. Its
  searches in pots of two are switched off, so that only the faulty part plays.

## Chances

`chances.py` draws 4,000 made-up trials at these sizes and gives them to the exam's own reader. "Exact"
takes the old readings as the truth. "Careful" lets the truth vary by the old readings' own errors.

| Version | Must happen | Exact | Careful |
| --- | --- | --- | --- |
| `r-plus` | Fails nothing | 1.00 | 1.00 |
| `m2048` | Fails nothing | 0.99 | 0.78 |
| `r4` | Fails nothing | 1.00 | 0.94 |
| `l4096` | Fails no limit at the tables | 1.00 | 0.97 |
| `likeliest` | Refused by BR6 | 1.00 | 1.00 |
| `thinker` | Refused by the stranger | 1.00 | 1.00 |
| `big-pot` | Refused among strong files | 1.00 | 0.97 |
| **All of it** | | **0.99** | **0.69** |

`l4096` fails an attacker with chance 0.95 (exact) or 0.83 (careful). That is reported, not counted.

- **0.69 is too dark.** It treats every old error as if it said something about the file. `m2048` sits
  between R+ and `r4` in one and the same training, and `r4` reads +0.00 ± 1.27 with fcpa6. So a big hole
  in `m2048` alone is unlikely. The second look above is there for the rest.
- **`thinker` rests on one reading:** -6.4 ± 2.9 on a file with 200 card groups among files with 10, as
  here (the audit's X31). On small files with 10 groups of their own it keeps about +3.5. If R+ behaved
  like those, the row would be caught only about half the time, and the exam would call itself unsound.
- `m2048` and `r4` can fail for two honest reasons: the old readings of the attackers are rough, and
  nobody has measured these files at the new weak tables. A true loss of more than 2 at one kind
  would be refused, as it should be.
- What they gain at the new tables is a guess from the seven old ones (+1.7 and +1.9). The guess is
  in `chances.py`, `CASES`.

## The free check

The whole job ran on a free container first, with small files and practice seeds. The known reading
repeated to the last digit, all three bad versions were refused for their own reasons, and nobody made an
illegal move (`engine/crates/exam/README.md`, "What was measured"). It doesn't show how fast the full
files play, or that R+'s rows come out as the small files' do.

## Time and money

One `c4a-highcpu-64` Spot machine at about $1.52 an hour. **About 1 hour and $1.45, cap $4** (2.6
hours). At half the speed below it takes 1 hour 35 and costs $2.40.

| Step | Minutes | From |
| --- | --- | --- |
| Set-up: machine, 32 GB of files, build, two small trainings side by side (4), leaf tables | 19 | The council's plan and the small run |
| Known reading | 1 | fcpa6: 800 hands a second and core |
| Tables: 119M hands a test, two tests, five tables at a time | 18 | 245,000 hands a second. The big-pot row: 0.06 to 0.08 core-seconds a hand |
| Attackers, look by look, all files side by side | 7 | wide-T: 30 hands a second and core |
| BR6 on four files | 11 | 4.6M iterations a second |

Nothing is bought twice: a Spot stop costs the step that was running, and the job goes on after it. The
whole phase has $18, and the outside bot's match comes out of the same money.

## Trade-offs

| Choice | What it may cost | How it would show |
| --- | --- | --- |
| BR6 trains on 600M iterations, not the 7,000M of the older readings | It finds big holes, not small ones. The likeliest-move file stands out by about 370 bb/100 even after 5M iterations on a small file | fcpa6 and wide-T look for the smaller holes |
| Only one stranger, and a weak one | A version that beats weak strangers only could pass question 1 | Two full-size strangers replace it as soon as they exist |
| The big-pot row runs on a small file | It shows that the exam sees the fault, not how big it is on R+ | The old reading on R+ is -24.0 ± 7.4 |

**What the trial does not test:** an agent with memory, a whole searcher against the attackers, the
outside bot, and players that change. Bets off the menu are tested by the weak players and by wide-T.
