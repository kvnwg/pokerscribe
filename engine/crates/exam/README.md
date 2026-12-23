# exam: the exam every new version sits

Approved on 23 December 2026 (decision 1 of the engineering audit). This crate holds the weak tables
and `exam play`, which plays one table. `tools/exam/` holds the job that runs the whole exam and the
reader that decides.

## The test job

One config, one job, one reader (`tools/exam/`). Any strategy file goes in. One scorecard and one
ledger line come out.

| File | What it does |
| --- | --- |
| `make_config.py` | Writes the config: the files with their sizes and sha256s, the strong files to play against, the seeds, the sizes |
| `job.py` | Plays and measures, step by step. It goes on after a Spot stop |
| `read.py` | Decides. Every rule and every bar is here and nowhere else |

**The rule** (the audit's appendix, section 5, as `OUTSIDE_REVIEW.md` changed it):

1. **Does it beat strong players?** It sits among five copies of each strong file. Today's best
   plays the same seat with the same cards. A clear win is 2.5 standard errors in test 1 and 2.5
   again in test 2, on fresh deals. It must also show against strangers: z at least 2.
2. **Does it beat weaker players?** The same, at the three kinds of weak tables.
3. **Does it fail anything?**
   - At every single kind of weak player its lower 97.5% bound must be above -2, and among strong
     files above -0.75 (a searcher: -3 and -3). Against today's best, and against the fixed file R+.
   - LBR6 may win at most 10 (fcpa6) and 20 (wide-T) more from it than from R+, error included.
     BR6 may win at most 5 more. BR6 runs only on a plain file of an unchanged game.

| Verdict | When |
| --- | --- |
| adopt | It clearly wins question 1 or 2, and fails nothing |
| don't adopt | It fails something, or it has no clear win at full size |
| not yet | Something is missing or has too few hands to say, or the exam itself is at fault |

**Sizes.** The tables: a standard error of 0.22 or less for each question in each test. The
attackers look at 3, 10, 25, 50 and 100% of their deals (100,000 and 22,000) and stop at the first
bar they pass (z 3.62, 3.19, 2.80, 2.48, 2.06). The stop decides. The reading then runs on to 25%
for the record. Everything uses all-in equity. The session of 300 hands is the unit at the tables,
the deal is the unit for the attackers.

**The exam checks itself first.** If one of these goes wrong, no version is adopted or refused:

- It repeats a known reading on its old seeds. It must come out the same to the last digit written
  down. If not, the job stops before it plays a table.
- Three known bad versions sit in every exam. Each must be refused for its own reason:

| Bad version | What it is | Refused by |
| --- | --- | --- |
| `likeliest` | R+, playing only its likeliest move | BR6 |
| `thinker` | The audit's quick thinking step on R+ (`think:`, `engine/crates/search/src/think.rs`) | Strangers |
| `big-pot` | The searcher with the big-pot fault, on a small file | The limit among strong files |

`tools/multiway_guard.py` refuses the faulty searcher everywhere. The exam may play it only as a
known bad version that the config lists under `faulty`.

### Use

A new plain file on R+'s card tables (SEED is the first of three in a row):

```bash
python3 -m tools.exam.make_config version mark-5 FILE.bps BYTES SHA256 SEED exam.json
```

The job, by hand (tools/cloud runs the same command):

```bash
python3 -m tools.exam.job --config exam.json --checkpoint-dir RUN
```

The page again, and the ledger line:

```bash
python3 -m tools.exam.read --config exam.json RUN --ledger docs/research/exam_ledger.csv
```

- **Another strong file**: add it to `files`, `agents` and `pool` in the config, and to `strangers`
  if it sorts cards differently. An outside bot is one more name in `agents`.
- **A searcher, or an agent with memory**: `kind` is `searcher`, and `attack` and `br6` are either
  `true` or the reason why not. An agent the attackers can't read is never adopted.

### On a free container

The whole job at small size, with two trainings of the 10-group game in the place of R+ and a new
version. It takes about half an hour on 4 cores. `D` is any folder with 5 GB free. Never run it on a judging seed.

```bash
D=/tmp/exam-lab; A=docs/research/runs/audit_2026_12_23/programs/vec; mkdir -p $D/files $D/out $D/bins $D/run
```

The programs, and the audit's quick trainer from a copy of the engine (it isn't part of ours):

```bash
cp -r engine $D/engine && cp $A/vec_lab.rs $D/engine/crates/blueprint/examples/ && for e in engine $D/engine; do (cd $e && cargo build --release -p exam -p search -p lbr6 -p blueprint -p abstraction --bins); done && (cd $D/engine && cargo build --release -p blueprint --example vec_lab) && ln -s $PWD/engine/target/release/{exam,search,blueprint,abstraction-build} $D/engine/target/release/examples/vec_lab $D/bins/
```

Card tables, and one training read after 2 minutes and again after 8:

```bash
$D/bins/abstraction-build build --out $D/files/k10 --buckets 10 --seed 1 --threads 4 && sed "s#K10_DIR#$D/files/k10#" $A/spec-k10.json > $D/spec.json && $D/bins/vec_lab train --spec $D/spec.json --rows $D/rows.bin --out $D/out --wall 120,480 --threads 4 --linear 20000,800000 --seed 1 --name s1 && ln $D/out/s1-120.bps $D/files/one.bps && ln $D/out/s1-480.bps $D/files/two.bps
```

The known reading: `lbr6`, built from an older commit, on both files (4,000 deals, seed 1,316,650).
Write the difference into `$D/files/known.json`, with the fields of `KNOWN` in `make_config.py`. Then:

```bash
python3 -m tools.exam.make_config lab $D/files $D/lab.json && ln $D/files/*.bps $D/run/ && python3 -m tools.exam.job --config $D/lab.json --checkpoint-dir $D/run --bins $D/bins
```

## The weak tables

A table is five weak players for a session of 300 hands. Then a new table comes. There are three
kinds, and a table has one kind:

| Kind | What it is | Where its numbers come from |
| --- | --- | --- |
| `formula` | The simulator's bot formula, every player with numbers of their own | How often to play, raise and raise again: how widely real people differ. After the flop: near the tuning bots |
| `amateur` | Hand-written habits: likes suited cards, limps, a favourite bet size, calls with a pair, chases, sometimes calls "to see" | Written by hand, checked against real people's shares |
| `learned` | Players learned from recorded hands | Its own files, `data/README.md` |

Nothing comes from the held-out bots. The audit's own random formula players used the held-out
wildcard's ranges, so they were not taken over.

**Three ranges of seeds** (`docs/research/seeds.json`):

| Range | Seeds | For |
| --- | --- | --- |
| tuning | 1,316,601 to 1,316,700 | Anyone who builds or chooses |
| judging | 1,316,701 to 1,316,800 | Deciding about a version, nothing else |
| sealed | 1,316,801 to 1,316,900 | The final validation. Refused without `--open-sealed WHY` |

A seed belongs to one range, and each range has learned players from files the others never saw.

### Use of the tables

```bash
cd engine
```

How often each table folds, calls and raises, beside real people:

```bash
cargo run --release -p exam -- tables --seed 1316603
```

One table, several versions on the same cards (the job runs this; one JSON line comes out):

```bash
cargo run --release -p exam -- play --seed 1316612 --table learned --arms tag,lbr-call --sessions 100
```

In code: `exam::table(Kind::Learned, seed, number)` gives the five players of a table, ready for
`arena::play_sessions`.

## Tuning seeds used

| Seed | Use |
| --- | --- |
| 1,316,601 | The pinned bot decisions (`tools/pin_simbots.py`) |
| 1,316,602 | A longer check of the same |
| 1,316,603 | `exam tables`, while the ranges were chosen, and a test |
| 1,316,604 to 1,316,606 | Tests |
| 1,316,610 to 1,316,614 | Trying `exam play`, and the spread of a session |
| 1,316,615 | More deals of wide-T against the two small files (is the small run's +91 real?) |
| 1,316,650 to 1,316,653 | The whole run on a free container: the known reading, test 1, test 2, the attackers |

## How they compare with real people

Percent of decisions, 12 tables a kind, 2,000 hands each (seed 1,316,603):

| Players | Before the flop: raise | call | fold | Bet when nobody has | Facing a bet: fold | call | raise |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `formula` | 10 | 14 | 72 | 25 | 66 | 33 | 1 |
| `amateur` | 10 | 19 | 66 | 40 | 54 | 40 | 6 |
| `learned` | 15 | 10 | 74 | 35 | 56 | 35 | 9 |
| Real people, six players (the tuning files) | 14 | 11 | 73 | 35 | 55 | 35 | 10 |
| Real people, tables of 2 to 10 (the audit) | 14 | 14 | 69 | 36 | 53 | 37 | 10 |

- The formula hardly ever raises a bet. That is the formula, not the numbers: it only raises with
  hands near the top of its scale.
- Matching these shares doesn't make a player human. The audit found players who matched them and
  still foretold real hands worst of all. So the learned players are scored on hands too, below.

## The learned players

Bits needed to foretell a player's hand, lower is better. The test: 40,410 player-hands from
people of another site, in none of these fits.

| Players | Bits |
| --- | --- |
| Tuning, judging, sealed | 1.405, 1.407, 1.410 |
| 12 types learned from that other site itself, stacks known | 1.406 |
| The same, stacks ignored | 1.399 |
| One type for everybody (tuning files) | 1.472 |

- The three sets are about as good as one learned from the site being tested, so they describe
  people in general and not one site.
- Ignoring the stacks does no harm here, which matters because the exam's site doesn't record them.
- These readings have no error bars. They check for a mistake and don't rank close sets.

**What to know before using them**

- The learned tables look alike: two or three types hold most seats, as they did in 2009. The
  amateurs and the formula players differ more from table to table.
- They play every hand as if stacks were 100 big blinds, and they don't adapt to anybody.
- They are people of 2009 at stakes of $1 and up, so not the weakest players there are.
