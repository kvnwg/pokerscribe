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
| `b0.py` | Plays B0, the old rule engine, at the same weak tables. Decides nothing |

**The rule** (the audit's appendix, section 5, as `OUTSIDE_REVIEW.md` changed it):

1. **Does it beat strong players?** It sits among five copies of each strong file. Today's best
   plays the same seat with the same cards. A clear win is 2.5 standard errors in test 1 and 2.5
   again in test 2, on fresh deals. It must also show against strangers: z at least 2.
2. **Does it beat weaker players?** The same, at the three kinds of weak tables.
3. **Does it fail anything?**
   - **The other seating**: one strong file F sits among five of the new version, and F again among five of today's
     best, on the same cards. F may not win more from the new version by more than 0.75 (a searcher: 3), error
     included. That holds for all strong files together and for the strangers alone, against today's best and
     against the fixed file. It is only a limit, never a win. The unit is the same: five seats of F take from one seat of
     the version, or one seat of F from five of the version, so either way the figure is what passes between them over
     the same five pairs of seats, in bb per 100 hands of one table.
   - At every single kind of weak player its lower 97.5% bound must be above -2, among strong files
     above -0.75, and **among the strangers alone** above -0.75 too (a searcher: -3 each time). Against today's
     best, and against the fixed file R+.
   - LBR6 may win at most 10 (fcpa6) and 20 (wide-T) more from it than from R+, error included.
     BR6 may win at most 5 more. It trains for 1,800M iterations on every file since 24 December 2026, three times as long
     as before: at the old length the known bad file `cut` could slip through (`docs/research/runs/exam/br6_length/`). BR6 runs only on plain files. If the betting tree changes, BR6 can't be
     compared: fcpa6 and wide-T decide, and BR6 is reported in the file's own tree. That is the job's very last step, trained
     longer in proportion to the file's size. A file whose lines share their copies counts with a copy for every line, because BR6 plays each by itself
     (`br6_bytes` in `tools/exam/job.py`). No verdict waits for it, and if it fails, the page says why.

**Today's best and the fixed file** are two files since 24 December 2026.

| | Which file | What it does |
| --- | --- | --- |
| Today's best | `five` since 27 December 2026 (`docs/research/runs/exam/fourth/RESULTS.md`), `big-tree` and R4 before it | Plays the version's seat on the same cards. A win is a win over it. It is also the one file of ours at the strong tables |
| The fixed file | R+, always | Plays the same seat too. The attackers and BR6 are read against it, and the exam's checks on itself use it |

- **The next adoption is one line**: `BEST` in `make_config.py`. A file that has sat the exam from `docs/research/runs/exam/next/`, or whose page of a later exam stands in `SAT`, can be named there
  at once. The kit and the tests of an exam that was read keep that day's best file, pages and seeds (`THEN` and `as_of`).
- **Today's best has R+'s chair at the strong tables** (R4 when this was written), so there are four as before: R4, the small stranger, the outside bot and our second stranger. The rule asks
  for strong files with real strangers among them. It doesn't name R+. R4 is the stronger one. With both, two of five
  tables would be files of the version's own kind, so a win among its own kind would weigh more, and the exam would cost more. The limits and the
  sizes are the same.
- **Today's best may be a whole bot,** a file with a council on top, as our best bot is since 25 December 2026. A new council is measured against that bot, not against its plain file: the old council sits in
  the new one's seat at every table of its, on the same cards (`councils` in `make_config.py`, `docs/research/runs/exam/fourth/PLAN.md`; the next one is prepared in `fifth/`). New plain files are still compared with the plain file `BEST`.
  In the same exam the config names that one as `best file`. Only a plain file may be measured against it: a bot with a council is refused there, so a council can't win for the file under it.
- **What this costs:** at that one table a version's figure isn't the same question as in the first exam. The other tables' figures over R+
  still are.

| Verdict | When |
| --- | --- |
| adopt | It clearly wins question 1 or 2, and fails nothing |
| ready to adopt, strangers missing | The same, but fewer than two full-size strangers are in. Small files of the exam's own don't count |
| ready to adopt, only one seating | The same, but the exam's config has no other seating, as the trial's. Such an exam never adopts |
| don't adopt | It fails something, or it has no clear win at full size |
| not yet | Something is missing or has too few hands to say, or the exam itself is at fault |

**Nothing that loosens the rule can be typed in.** Whether a version is a searcher comes from its agent's name.
Whether the tree changed comes from the files' own headers. Who is a stranger is measured against the version itself: a strong file that
sorts cards by the version's own tables can't be called one, and one that doesn't must be. So R4 is a stranger to the outside bot's file, and not to R+.

**Sizes.** The tables: a standard error of 0.22 or less for each question in each test. The
attackers look at 3, 10, 25, 50 and 100% of their deals (100,000 and 22,000, if a plan doesn't name more) and stop at the first
bar they pass (z 3.62, 3.19, 2.80, 2.48, 2.06). The stop decides. The reading then runs on to 25%
for the record. Everything uses all-in equity. The session of 300 hands is the unit at the tables,
the deal is the unit for the attackers.

**Time and cost.** On a `c4a-highcpu-64` Spot machine the first real exam took 77 minutes and $1.94 for two new files, 37 of them
at the outside bot's tables, and the second 117 minutes and $2.95 for three versions, two of which think. Since then the outside bot is played by our own
reader, so one plain file in today's tree takes about 55 minutes and $1.40 (estimated). A file in a larger tree takes more, and a council on top of it about
half an hour more (`docs/research/runs/exam/next/PLAN.md`). A searcher pays more for the other seating: five of it think at a table instead of one.

**The seven old tables** (`mixed`, `stations`, `nits`, `tags`, `lags`, `fish247`, `maniacs`) were played and shown on the
page in the first two exams of a new version. They decided nothing, and since then `OLD_TABLES` in `make_config.py` is False. The held-out tables are refused by name.

**B0 beside it.** B0 still beats our files at some bot tables, so nobody may say that a version beats weak players
without B0's score beside it. B0 takes the version's seat at the three kinds of weak tables: the same seeds, players
and cards, 1,000 sessions a kind and test. The page shows the version minus B0, session by session. The page allows
the sentence "it beats weak players better than B0" only if the version is clearly ahead (z over 2, both
tests together) at every kind. It decides nothing and costs nothing: about 1.1 core hours, so about 17 minutes on a free container, and it needs
no strategy file. B0's settings are frozen and untouched. Only its card simulation is computed in Rust
(`src/b0.rs`), with the same random numbers in the same order. It gives the same answers to the last digit, about 45 times faster.

**The exam checks itself first.** If one of these goes wrong, no version is adopted or refused:

- It repeats a known reading on its old seeds. It must come out the same to the last digit written
  down. If not, the job stops before it plays a table.
- R+ sits at every table of a version under a second name (`twin`). It must read exactly 0.
- Four known bad versions sit in every exam. Each must be refused for its own reason:

| Bad version | What it is | Refused by |
| --- | --- | --- |
| `likeliest` | R+, playing only its likeliest move | BR6 |
| `cut` | R+ without its rare moves (under 10%): a hole of middle size | BR6 |
| `thinker` | The audit's quick thinking step on R+ (`think:`, `engine/crates/search/src/think.rs`) | The strangers' own limit |
| `big-pot` | The searcher with the big-pot fault, on a small file | The limit among strong files |

**All of these stay on R+**, also now that today's best is another file:

| Check | Why it still proves what it is there for |
| --- | --- |
| The known reading | It is R4 against R+ on old seeds. Every config holds both files |
| `twin` | It shows that the same file in the same seat on the same cards reads exactly 0, at every table and in both seatings. Any file shows that. The small whole run also plays today's best under a second name |
| `likeliest`, `cut` | They are made from R+ and read against R+, by the attackers and BR6, which use R+ anyway. So their figures can be compared from exam to exam |
| `thinker` | It takes everyone for a copy of R+. So it must win among copies of R+ and lose to strangers, in R+'s seat |
| `big-pot` | It plays a small file, among copies of that file. No file of ours is in it |

`tools/multiway_guard.py` refuses the faulty searcher everywhere. The exam may play it only as a
known bad version that the config lists under `faulty`.

### Before the exam decides about a version

- The trial has passed, and BR6 refused `cut` in it (`docs/research/runs/exam/trial/PLAN.md`).
- Two full-size strangers are in: the outside bot, and one of our own files on other card tables. The outside bot is in
  every version's config (`docs/research/runs/exam/strangers/outside_bot/`). Ours joins by itself once its training has
  passed and `docs/research/runs/exam/strangers/second/file.json` names its file.
- Both seatings: **built** (`turned` in the code). Every config but the trial's has it.
- The seven old tables: **built** (`old`), reported in the first two exams of a new version, and gone since (`OLD_TABLES` in `tools/exam/make_config.py`).
- B0's score at the three weak kinds: **built** (`tools/exam/b0.py`), to be run beside every exam.
- For the council, the version with memory: the attackers of the exam meet it with empty notes, so they meet the file underneath. The owner decides
  before its exam whether this is enough to adopt it. Its kit is ready but on hold (`docs/research/runs/exam/council/PLAN.md`), and
  `make_config.py council` refuses until the owner's word stands in `settings.json` there.
- A version may have words on its page for what the exam can't see (`beside` in the config). They change nothing in the verdict.
- A config may name `one more attacker`: a setting of LBR6 that no question asks for, against two agents or more on the same deals. It is played after everything that decides, and only reported.
- A config may name a file under `before the flop`. As its very last step the job then keeps that file's play before the flop, packed, for attacks on a free machine later.
  Nothing in the exam uses it, and a failure is only logged.

### Use

A new plain file on R+'s card tables, against today's best (SEED is the first of three in a row). The bigger tree's file has a kit of its own,
`docs/research/runs/exam/next/`:

```bash
python3 -m tools.exam.make_config version mark-5 FILE.bps BYTES SHA256 SEED exam.json
```

The job, by hand (tools/cloud runs the same command):

```bash
python3 -m tools.exam.job --config exam.json --checkpoint-dir RUN
```

B0 at the same weak tables, on a free container, into the folder with the exam's results (it goes on after a stop):

```bash
python -m pip install treys ./engine/crates/py && python3 -m tools.exam.b0 --config exam.json RUN
```

The page again, and the ledger line:

```bash
python3 -m tools.exam.read --config exam.json RUN --ledger docs/research/exam_ledger.csv
```

- **Another strong file**: add it to `files`, `agents` and `pool` in the config, and to `strangers`
  if it sorts cards differently.
- **The outside bot** is the word `outside` as an agent's value, and one of the `strangers`. The job runs it only through
  `tools/outside_bot/bot.py`: checked, built and locked up there. It plays beside the other tables in parts, and has a
  size of its own (`"outside": 9000` in the version's `sessions`). By hand, inside its lock: `exam play --table
  strong:outside:127.0.0.1:8391-8398`, or `lone:` for the other seating.
- **A searcher, or an agent with memory**: `br6` holds the reason why it can't run, and `attack` is `true` or the
  reason why not. An agent the attackers can't read is never adopted. The page prints both reasons.
- **The outside bot's file as a version** (`docs/research/runs/exam/outside/`): `fetched` names it, and `plcp:{b}` plays it with our own reader. The job
  downloads the file with the checksums pinned in `tools/outside_bot/bot.py`. Nothing of the bot's program is downloaded, built or started then.
- **Several versions of different sizes in one exam**: `"same cards": true` gives every table its own cards, whoever sits there and however many sessions they play. Then one version left out
  changes nothing for the others. `keep` names the groups whose sessions are kept one by one, so that two versions can be compared on the same cards afterwards.
- **A version on top of another one** may be read in two steps: `through` in its row names the other version, which plays at least as many sessions in a group of its own. Then what it adds is read on its
  few sessions, and how the other one does on its many, test by test on the same cards. `docs/research/runs/exam/outside/PLAN.md`, "Two steps". `base` names the stepping stone if it isn't that other version
  itself: R4 with search is read through R4 (`"through": "b", "base": "r4"`), straight against R4, and against R+ with R4's many sessions beside `b`. A table where the other one doesn't sit is read in one step.
- **A new file with a council, against a best bot that is another file with one,** may be read in three steps: `"three_steps": "big-tree"` in its row names the plain file under today's best, and `"seats": ["big-tree"]` gives that one a seat in the row's own
  few sessions. Then it is what the council adds to the new file, plus the two files' step from their many sessions, minus what the council adds to the old file. Over many exams the average is the same as in one step (in a single exam the figure is another one, because more hands stand behind it), and the error comes from the single sessions (`keep`).
  Without the seat such a config is refused (`docs/research/runs/exam/fourth/PLAN.md`, "Three steps").
- **A file that only measures** has `"measures": true`: it sits there so that others can be read through it. Nobody judges it, no attacker plays it, and somebody must be read through it.
- **Search on top of any file** is `over:OPTIONS@NAME` (`engine/crates/search/README.md`). It counts as a searcher, and the attackers read it through `search lbr6`.
- **A quick searcher** may be held to a plain file's limits with `"strict": true` in its row. Nothing loosens a limit. `"searches": true` says that a version searches though its name doesn't
  begin with a searcher's (a council with search on the river).
- **Fewer of the attackers' deals against one that thinks:** `deals` in a version's row, `{"fcpa6": 100000}` while the exam plays 300,000. It meets the first ones. If the row is read in two steps, the rest is read through its
  `base` (what the attacker wins more from the version than from that one, on the fewer, plus what it wins more from that one than from the fixed file, on all). Else the fewer decide. No limit changes.
- **A look before paying:** `look` in a searcher's row says how much it must have to repair on paper in its own file (`search quality`, one step after the known reading). With less it isn't played, nothing
  takes its place, and the page says why (`read.py`, `sits`).
- `last` names tables that wait until everything else is done, a group and a part each. If a run's time ends, only they are missing.
- **Who is a stranger** is asked for each version by itself: a file whose own cards are a table's cards never counts that table as a stranger's, and never sits at a table of its own copies. The two
  full-size strangers are counted for each version too.
- **The small stranger is trained once**, in the trial. Later exams ask for that same file by its sha256
  (`exam/trial/results/exam-prepared.json`) and fetch it from the bucket.

### What was measured

All on practice seeds and small files: 10 card groups, trained for 2 and 8 minutes on 4 cores, and one with 200
groups, trained for an hour.

**The spread of a session** of 300 hands, new minus old in the same seat on the same cards, in bb/100:
about 42 among strong files, 42 against `formula`, 50 against `amateur`, 47 against `learned`. So 15,000
sessions a strong file and 18,000 a kind of weak table give an error of about 0.20 a question and test.

**In the other seating** the spread is about the same: 40 and 44 with one of the two small files alone, where the first
seating read 38 and 42 (120 sessions each, seed 1,316,620). So 15,000 sessions a strong file are enough there too. At the
old tables it is 43 (`mixed`) to 96 (`stations`), so their 3,000 sessions give an error of 0.8 to 1.8 a table and test.
The whole run with both seatings is in `docs/research/runs/exam/both_seatings/`: a better file reads +3.09 ± 0.16 in one
seating and -3.11 ± 0.18 in the other.

**B0** (seed 1,316,620). As it is, it plays 12 hands a second, because 98% of its time goes into one card simulation in
Python. With that simulation in Rust it plays 320 to 620. On 1,463 random questions both gave the same answer to the last digit. A
session of a small file minus B0 spreads by 46 (`formula`), 77 (`amateur`) and 66 (`learned`). So 1,000 sessions a kind and test
give an error of 1.0, 1.7 and 1.5 with both tests together.

**The bad versions** in the small whole run. Each is refused, and by the check it is there for:

| Bad version | Refused by | Reading | Limit |
| --- | --- | --- | --- |
| `likeliest` | BR6 (10M iterations) | +389.5 ± 1.3 | 5 |
| `cut` | BR6 | +8.9 ± 1.1 | 5 |
| `thinker`, on a file with 200 card groups | The strangers' own limit | -11.6 ± 1.2 against the stranger, +24.9 ± 1.2 among copies | lower bound above -0.75 |
| `big-pot` | The limit among strong files | -8.5 ± 1.7 (240 sessions) | lower bound above -3, a searcher's |

- **Only BR6 sees `cut`.** fcpa6 wins +2.3 ± 2.5 more from it, and wide-T's 400 deals say nothing (+48 ± 18).
- **How large the hole in `cut` looks depends on BR6's training**: +7.3 after 5M iterations, +8.9 after 10M, +13.9 after
  30M (± 1.1 each). In a file trained four times as long it is no smaller: +10.1 ± 1.0 after 10M.
- **The thinking step loses to strangers only on a file with fine card groups.** On a 200-group file (an hour of
  training) it read -8.0 ± 1.4 against another stranger too (seed 1,316,616), and the audit's X31 -6.4 ± 2.9. At the weak
  tables there it won from `formula` (+10.3 ± 1.2) and `learned` (+6.9 ± 1.5) and lost to `amateur` (-4.8 ± 1.4). On a file with
  10 groups it keeps a little from strangers: +3.5 ± 1.9 here on 800 sessions, +4.0 ± 2.6 in the audit.
- **`big-pot`'s healthy twin**, the same small search with the fault repaired (`mfocus=on&mkeys=bucket`), reads +2.3 ± 1.6 on
  240 sessions (seed 1,316,617). The exam wouldn't refuse it: the row sees the fault, not just any search on a small file.
- **The small run's wide-T says little.** Its 400 deals read +91 ± 32 for the longer-trained file. On
  3,000 other deals it was +24 ± 12.
- **The whole run took 45 minutes**: building 2, preparing 6, the known reading half a minute, the
  tables 28 (17 of them the big-pot row), the attackers 4, BR6 5. Everything on the page was as it must be:
  `twin` read exactly 0 at all five tables, and nobody made an illegal move.

### On a free container

The whole job at small size, with today's best and the fixed file different. One training of the 10-group game, saved four times,
stands in for them (after 2 minutes the fixed file, after 4 today's best) and for three versions with known answers: `two` (8 minutes) is
better than both, `again` is today's best under a second name, `half` (3 minutes) is better than the fixed file only.
It takes 72 minutes on 4 cores (49 of them the tables, 8 the attackers, 5 BR6), and 80 minutes more once for the files (70 for the one with 200 card groups). It needs 16 GB of
disk. Seeds: the table below. Never a judging seed.

What it must say, and said on 24 Dec 2026:

| Version | Over today's best: strong files, weak tables | Over the fixed file | Verdict |
| --- | --- | --- | --- |
| `two` | +1.30 ± 0.12, +0.96 ± 0.10 | +3.39 ± 0.16, +2.73 ± 0.13 | both questions won, nothing failed; "not yet", because two attackers are too short at this size |
| `again` | exactly 0 at every table and seating | +2.09 ± 0.13, +1.77 ± 0.11 | not adopted |
| `half` | -0.99 ± 0.10, -0.53 ± 0.08 | +1.10 ± 0.12, +1.25 ± 0.09 | not adopted: it is better than the fixed file, and four limits against today's best refuse it |

`twin` read 0, the known reading came back the same, the four bad versions were refused, and nobody made an illegal move.

The audit's quick trainer isn't part of our engine, so it is built in a copy:

```bash
D=/tmp/exam-lab; A=docs/research/runs/audit_2026_12_23/programs/vec; mkdir -p $D/files $D/out $D/run && cp -r engine $D/engine && cp $A/vec_lab.rs $D/engine/crates/blueprint/examples/ && (cd $D/engine && cargo build --release -p blueprint --example vec_lab && cargo build --release -p abstraction --bin abstraction-build)
```

The card tables, and one training read after 2, 3, 4 and 8 minutes:

```bash
P=$D/engine/target/release; $P/abstraction-build build --out $D/files/k10 --buckets 10 --seed 1 --threads 4 && sed "s#K10_DIR#$D/files/k10#" $A/spec-k10.json > $D/spec.json && $P/examples/vec_lab train --spec $D/spec.json --rows $D/rows.bin --out $D/out --wall 120,180,240,480 --threads 4 --linear 20000,800000 --seed 1 --name s1 && ln $D/out/s1-120.bps $D/files/one.bps && ln $D/out/s1-180.bps $D/files/half.bps && ln $D/out/s1-240.bps $D/files/mid.bps && ln $D/out/s1-480.bps $D/files/two.bps
```

The file with 200 card groups, for the thinking step's row:

```bash
$P/abstraction-build build --out $D/files/k200 --buckets 200 --seed 1 --threads 4 && sed "s#K10_DIR#$D/files/k200#" $A/spec-k10.json > $D/wide.json && $P/examples/vec_lab train --spec $D/wide.json --rows $D/rows200.bin --out $D/out --wall 3600 --threads 4 --linear 20000,800000 --seed 5 --name wide && ln $D/out/wide-3600.bps $D/files/wide.bps
```

The known reading: play `lbr6`, built from an older commit, against `one` and `two` (fcpa6, 4,000 deals, seed
1,316,650) and write the difference into `$D/files/known.json`, with the fields of `KNOWN` in
`tools/exam/make_config.py`. Then the job, which builds its own programs:

```bash
python3 -m tools.exam.make_config lab $D/files $D/lab.json 1316651 && ln $D/files/*.bps $D/run/ && python3 -m tools.exam.job --config $D/lab.json --checkpoint-dir $D/run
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

**Judging seeds that are used up:** 1,316,719 to 1,316,721 by the second exam (`docs/research/runs/exam/outside/`) and 1,316,713 to 1,316,715 by the third (`docs/research/runs/exam/next/`), 1,316,725 and 1,316,726 by the first exam of a bot that thinks (`docs/research/runs/exam/thinker/`; 1,316,727 and 1,316,728 are kept for the second). 1,316,722 to 1,316,724 by the fourth (`docs/research/runs/exam/fourth/`). **Kept for the fifth, a longer-trained file against `five`** (`docs/research/runs/exam/fifth/`): 1,316,733 to 1,316,735. Nobody touches them before it. 1,316,716 to 1,316,718 were kept for the council on R4, which isn't needed any more, and nobody played them.
**Given to one test, and to no exam:** 1,316,746 to 1,316,755, the weak players of the whole evenings with a remembered crowd (`docs/research/runs/council/crowd/`, 1 January 2027).

**1,316,800 and 1,316,801 are left out for good.** On 24 December 2026 a check of the outside bot's file reader dealt random hands on them by mistake. No version played.

### Use of the tables

```bash
cd engine
```

How often each table folds, calls and raises, beside real people:

```bash
cargo run --release -p exam -- tables --seed 1316603
```

One table, several versions on the same cards (the job runs this; one JSON line comes out). `trainer exam play ...` is the same program inside the one that trains (`crates/trainer`):

```bash
cargo run --release -p exam -- play --seed 1316612 --table learned --arms tag,lbr-call --sessions 100
```

The outside bot can sit there too, as the arm `outside:127.0.0.1:8391-8398`, inside its lock
(`docs/research/runs/outside_bot/as_base/weak.sh`). The line then also has `outside_arms`: what the bot was asked, and its hands and
result split by how it answered. The other arms' figures don't change.

Before a paid training (safeguard 2), several files on the same cards at one table: a tuning table of the simulator, one of the three
kinds (tuning seeds only), or bets off the menu. It also says how often a file's tree couldn't follow the hand and how the file
enters pots:

```bash
cargo run --release -p exam --example free_check -- --files a=A.bps,b=B.bps --tables DIR --at maniacs --seed 1317209 --sessions 1000
```

In code: `exam::table(Kind::Learned, seed, number)` gives the five players of a table, ready for
`arena::play_sessions`.

**The players as an open book** (`exam::open_book`): the exact chances of each move with every hand, for the five who sit at a tuning table, for others of the
same maker, and for a table of the loosest amateurs (no table of the exam). It is a measuring tool for `docs/research/runs/council/room/`. It opens no judging table, and nothing that uses it may sit an exam.

**The forks** (`exam::forks`): what a bot that thinks wins more than its plain file, counted only where the two play differently, with the file playing on. It
is on average exactly the difference in chips, and takes about 200 times fewer hands. For the bot alone at a table, one of the others alone among five of it,
an attacker who knows it (LBR6), and bots that remember (the council). The idea, what it can't do and the trial are in
`docs/research/runs/exam/thinker/README.md`. At weak tables it reads the open books, so it takes tuning seeds only.

```bash
cargo run --release -p exam --example forks -- --plain blueprint:A.bps --arms search6:A.bps?OPTIONS --table formula --seed N --hands 20 --count 50 --pairs 1000 --ways all
```

`--detail 1` adds a line with every fork by itself: where it was, and which moves the bot put in the place of which (`docs/research/runs/anchored/programs/where.py` reads it).
`--until turn` leaves the river out: later streets aren't looked at, and a bot that remembers doesn't think there.
**Two bots in one chair** (`--arms "more:A than B"`, `forks::Plays::Versus`): what the bot `A` wins more than `B`, both of them councils with or without a searcher. A coin at the start of each hand says who plays, both are asked and
keep notes, and only the moves in which they differ count. It is far calmer than two counts by themselves (`docs/research/runs/council_guess/README.md`, "Every street").
**`--rivers whole`** (for `more:` alone, `forks::Job::rivers`): a river that starts with two players is worked out over every hand of both, as the truth test does it (`search::quality::rest`). Move by move, a last card is the
whole pot or nothing. Folded cards are left out for both. A weak player is asked `--draws` times (64) with each hand, and lines rarer than `--rare` (0.002) are played on by the file. Rivers of three and more, and all other tables, stay move by move.
**`--turns whole:POT:RIVERS:RARE`** (for `more:` alone, `forks::Job::turns`, `exam::late`): for two bots that play alike up to the turn. A turn that starts with two players is worked out to the end of the hand for both at once,
every line of play over every hand of both players, on RIVERS river cards drawn for the spot (an all-in on the turn: over all). Turns with POT blinds in the pot are always looked at, smaller ones so much more seldom. Lines rarer than RARE are played on by
the file. Afterwards the hand is played on without thinking. Only against `strong:` and `minds:`. A river of two whose turn had more players is worked out in the same way, always. **`--thinks NAME`** works every spot out a second time (`thinks` in the rows), with NAME in his place from there on whichever of the two sits in our
chair, say a searcher on the same stranger's file (`over:OPTIONS@FILE`). So what a bet wins from somebody who reads it as another one stands apart from what it wins from somebody who thinks about it. Tests: `tests/late.rs`.
The truth test (`exam::truth`, `examples/truth.rs`) takes searchers after `told`: they know the others' real chances of every hand, so a rule can be tried with a perfect guess.

**How much doubt pays** (`exam::doubt`, `examples/doubt.rs`): searchers that differ only in their blind share on the turn and the river (`blind-turn=`, `blind-river=`), on the same turns and rivers of two, worked out over all hands of both. The river as in the truth test; the turn with the
plain file playing the rivers after it, on a few river cards that stand for all, the same for every share. From a searched turn several rivers are drawn. Tests: a turn counted card by card, and the truth test's own figures (`tests/doubt.rs`). A table may stray (`strays:0.1:NAME`): now and then its
players act as if they held any two other cards. Rule and rows: `docs/research/runs/real_strong/DOUBT.md`.

**Hands from somewhere else** (`exam::recorded`, `examples/real_strong.rs`): hands with every card known, seen through our own eyes. The council looks on behind each
chair and never plays, our guess of a player's cards is scored against the real ones, and a file's chances against the moves really made. `deal` writes the same kind
of hands from a table of ours, to compare. Rules, tables and how to run it: `docs/research/runs/real_strong/README.md`.

## The hole finder

`src/holes.rs` and `examples/holes.rs`: what a perfect opponent wins from a bot, and from its file, at real rivers and turns of two players. For bots that think, against which BR6 can't be trained.
It isn't a part of the exam. `docs/research/runs/exam/thinker/holes/README.md` has the method, its own test and how to run it.

## Tuning seeds used

| Seed | Use |
| --- | --- |
| 1,316,601 | The pinned bot decisions (`tools/pin_simbots.py`), and the weak players of the forks' trial, with cards of its own |
| 1,316,602 | A longer check of the same |
| 1,316,603 | `exam tables`, while the ranges were chosen, and a test |
| 1,316,604 to 1,316,606 | Tests |
| 1,316,605, 1,316,608, 1,316,609, 1,316,654, 1,316,655 | How much the council leaves at weak tables (`docs/research/runs/council/room/`): trials, the three kinds, the confirming run, the very loose table, the blind kind (`gut`) |
| 1,316,610 to 1,316,614 | Trying `exam play`, and the spread of a session |
| 1,316,615 | More deals of wide-T against the two small files (is the small run's +91 real?) |
| 1,316,616 | The thinking step on a file with 200 card groups, against a 10-group stranger, copies and the weak tables |
| 1,316,617 | The repaired multiway search on the small file (the healthy twin of `big-pot`) |
| 1,316,620 | The spread and the speed in the other seating, at the old tables and of B0 |
| 1,316,621 to 1,316,623 | The small whole run with both seatings: test 1, test 2, the attackers. Tests use the first two as well |
| 1,316,624 | Its known reading |
| 1,316,625 | The thinking step in the other seating |
| 1,316,626 to 1,316,628 | The dry run of the first real exam (`exam/first/`): test 1, test 2, the attackers |
| 1,316,629, 1,316,630 | BR6 at several lengths on the small files (`exam/br6_length/`) |
| 1,316,631 to 1,316,633 | The small whole run with today's best and the fixed file different: test 1, test 2, the attackers |
| 1,316,633 again | The weak players of step X, a rule that rests after strange bets (`docs/research/runs/adapting/x/README.md`), sessions 400,000 and up. The attackers above met no weak player |
| 1,316,634 | Its known reading |
| 1,316,635 to 1,316,637 | The outside bot's file as a version (`exam/outside/`), small and whole: test 1, test 2, the attackers |
| 1,316,638 | A first try at the time that river search takes in bigger pots, stopped early (`exam/outside/`) |
| 1,316,638 again | The weak players of the yardstick's second match (`docs/research/runs/pluribus_yardstick/again/`): sessions 500,000 and up count, 490,000 and up are its practice |
| 1,316,639 | How much one session says for search on the river, and how long the council thinks on the outside bot's file (`exam/outside/`) |
| 1,316,641 to 1,316,649 | The council's exam (`exam/council/`): 1,316,642 its speed and the spread of a session, 1,316,649 the attackers' cost and spread; its small whole run 1,316,644 (test 1), 1,316,645 (test 2), 1,316,646 (the attackers), 1,316,647 (its known reading); its free check 1,316,648 |
| 1,316,640 | The outside bot at the exam's table: speed, and the spread of a session (`exam/strangers/outside_bot/`) |
| 1,316,640, 1,316,641, 1,316,643 | A small whole run with the real outside bot: test 1, test 2, the known reading |
| 1,316,650 to 1,316,653 | The whole run on a free container: the known reading, test 1, test 2, the attackers |
| 1,316,654 to 1,316,657 again | The fourth exam (`exam/fourth/`): 1,316,655 its pilot, how far two councils lie apart in a session; its small whole run 1,316,654 (test 1), 1,316,655 (test 2), 1,316,656 (the attackers), 1,316,657 (its known reading) |
| 1,316,654 to 1,316,656 | The next exam's small whole run, with and without the council's version (`exam/next/dry_run.py`): test 1, test 2, the attackers and `off6` |
| 1,316,657 | Its known reading, and two builds of the engine at the council's tables (`exam/next/same_council.py`) |
| 1,316,658, and 1,316,680 only for a repeat | Did the bigger tree's file still get better after its first hour? Its four files among the strangers and at the weak tables (`docs/research/runs/trainer_hands/full_size/longer/four_files.py`) |
| 1,316,656 again | A small BR6 on a lab file, in the dry run of the rented job after the third exam (`exam/after/dry_run.py`) |
| 1,316,658, and 1,316,680 only for a repeat | Did the bigger tree's file still get better after its first hour? Its four files among the strangers and at the weak tables (`docs/research/runs/trainer_hands/full_size/longer/four_files.py`) |
| 1,316,660 to 1,316,662 | The bigger tree's free check: `formula`, `amateur`, `learned` (`docs/research/runs/big_tree/free_check/`) |
| 1,316,663 to 1,316,665 | The same check with #302's files at 256 million iterations (`AT_256M.md` there) |
| 1,316,669, 1,316,678, 1,316,683, 1,316,685 | Search on the river, lab tests in `docs/research/runs/search_next/`: 678 the match, 669 the same among five of the outside bot, 683 with the council in one bot, 685 the truth test. Pilots on 1,316,660 |
| 1,316,672 to 1,316,675 | Where the outside bot's file has nothing stored, and other answers there (`runs/outside_bot/GAPS.md`): 672 the look, 673 trying answers, 674 and 675 fresh, for the answer chosen before. 672 again for the small copy of the file: does it play every hand as the original (`SMALL.md` there)? And again for the small form of our own files (`runs/small_own_file/`) |
| 1,316,676, 1,316,677 | The first look at the attackers on the outside bot's file (`runs/outside_bot/ATTACKERS.md`) |
| 1,316,680 | The next council against today's at the three weak kinds as the exam plays them, all four kinds of model in both (`docs/research/runs/council/next_version/EXAM_KINDS.md`) |
| 1,316,680 again | `five` after 204, 409 and 818 million rounds in the same seat, among the strangers and at the weak tables (`docs/research/runs/next_tree/long_training/DIRECT.md`). The repeat for the bigger tree's file, which it was kept for, wasn't needed |
| 1,316,679 | What the exam's three weak kinds would see of the next council on the real file, the step `exam-kinds` of the rented job `council-1` (`docs/research/runs/council/next_version/council_1/`) |
| 1,316,674 again; 1,316,682 again | The same for V2, the step `exam-kinds` of the rented job `council-2` (`docs/research/runs/council/next_version/council_2/`): 674. Its other weak tables: 682. No council has met either's players before |
| 1,316,681, 1,316,682 | The outside bot's file with search on the river against the plain file (`docs/research/runs/outside_bot/river/PLAN.md`): the match; its look and its pilot |
| 1,316,684 | The safer council on the outside bot's file among five of our lab file (`docs/research/runs/outside_bot/council_on_b/STRONG.md`) |
| 1,316,684 again, now for its weak players | What the exam would see of the better council (`docs/research/runs/council/next_version/EXAM_KINDS_2.md`), with `council`'s program `room` |
| 1,316,686 to 1,316,691 | The bigger tree with 128 hands a deal, six pairs of trainings: the three weak kinds, one seed a machine (`docs/research/runs/trainer_hands/pairs/`) |
| 1,316,692 to 1,316,695 | A better guess of the others' hands for river search (`docs/research/runs/search_next/river/better/PLAN.md`): 692 choosing settings, 695 pilots; 693 and 694, for the test itself, weren't used there |
| 1,316,605, 1,316,608 again, 1,316,693, 1,316,694 | Reading weak players better (`docs/research/runs/council/reading/`): trials, the known ones, bits of the candidates, their chips. 693 and 694 again for more kinds of model (`docs/research/runs/council/kinds/`) |
| 1,316,671 | The council with an account that may go below 0, or a higher price: which wins most at weak tables (`docs/research/runs/council/planner/`) |
| 1,316,696, 1,316,697 | Weak tables for softer versions of the new council, if a strike pays for itself (`docs/research/runs/council/room_safety/`) |
| 1,316,670; 1,316,655 and 1,316,693 again | Whether a kind of model should have the more say the better it has foretold a player (`docs/research/runs/council/say/`): chips on fresh players; bits |
| 1,316,699 | Trying `free_check` on a tiny file |
| 1,316,700 | The weak players for versions that borrow the outside bot's play at some decisions (`docs/research/runs/outside_bot/WHERE.md`) |
| 1,316,632 again | The second file for open hands beside `big-tree` at the three weak kinds, in its rented training and in the lab that chose its length (`docs/research/runs/trainer_hands/second_file_full/`) |
| 1,316,659 | The next tree's lab files at the three weak kinds (`docs/research/runs/next_tree/PLAN.md`), and files that practised with weak players, tables 20,000 and up (`docs/research/runs/council/two_files/SECOND_LAB.md`), and the next tree's longer trainings, tables 50,000 and up (`docs/research/runs/next_tree/longer/PLAN.md`); 1,316,700 for its counts of bet sizes, no file of ours at the table |
| 1,316,697 again, sessions 500,000 and up; 1,316,698 again, sessions below 300 | The teachers, and the practice players, of a remembered crowd (`docs/research/runs/council/crowd/`) |
| 1,316,654, 1,316,655 | The play table's small bot at the weak tables: three lengths of training, and the council on top (`docs/PLAY_TABLE.md`). The weak players at that table come from the whole tuning range |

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
