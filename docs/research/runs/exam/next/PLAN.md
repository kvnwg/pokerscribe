# The next exam: is the bigger tree's file better than R4, alone and with the safer council?

**Read on 25 December 2026: both are adopted by the rules below, and the owner chose `big-tree` with the council as our best bot. `RESULTS.md`.** The switch in `settings.json` is back on "no" until the next version is ready.

**The questions.** The bigger tree's file, `big-tree` (`../../trainer_hands/full_size/PLAN.md`): does it become today's best, or does R4 stay? And the same file with our
safer council on top, `big-tree-council`: is that our best own bot? **Launched on 25 December 2026, 08:22 UTC, from commit `f53015b2`**, with the owner's yes ("Start all three", 03:29 UTC). The file is the longest of
`../../trainer_hands/full_size/RESULTS.md`; its name, size and sha256 are in `file.json`.

**The council's version sits only if the switch in `settings.json` says "yes", and since 25 December 2026 it does.** The two free tests on the bigger tree's lab files hold (`../../trainer_hands/council_tricks/README.md`):

- **Somebody who holds the file, knows the council's rule and fakes weakness:** the best trick is worth +0.8 ± 0.5 bb/100 over a session, upper 95% bound +1.7, where 5 is allowed.
- **Among strong files:** the council minus the plain file is +0.11 ± 0.12 in chips and -0.02 ± 0.06 priced over 1,200 sessions. At the real stranger alone: +0.22 ± 0.24 and -0.06 ± 0.13. More than -1 after two errors was wanted.

Both were read on one pair of lab files, not on two as planned. The luck of one training is large, so that says less. If the switch goes back to "no", nothing changes for the plain file: it sees the same cards at the same tables, and a test holds that.

| What | Setting |
| --- | --- |
| `big-tree` | One plain file of about 16.5 GB, on R+'s card tables, in another betting tree. Its name, size and sha256 come from the training's own record |
| `big-tree-council` | The same file with the safer council, the frozen page `../outside/council-pays-first.json`, the one that passed on the outside bot's file |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it |
| Strong files | R4, the small stranger, the outside bot, our second stranger. Both seatings |
| Weak tables | The three kinds, new players every session |
| Attackers | fcpa6 100,000 deals, wide-T 22,000, against each of the two versions |
| Reported only | BR6 against the plain file in the new tree. `off6` against the plain file and R4: fcpa6 with half-pot and two-pot raises, which the new tree doesn't have |
| Judging seeds, never used | 1,316,713 (test 1), 1,316,714 (test 2), 1,316,715 (attackers and BR6) |

The limits, and the sizes for plain files, are the first exam's. Three things are new since the second one:

- **The outside bot plays through our own reader, not through its own program.** It is the same bot to the last digit (`../outside/PLAN.md`, "B as a stranger in other exams"). That
  saves its locked-up server and about 35 minutes.
- **The seven old tables are gone.** They were to be reported for two exams while the new tables settled in, and that has happened. They never decided anything.
- **BR6 trains longer** (`../br6_length/README.md`), as in the second exam.

## How the council's version is read

**In two steps, as in the second exam:** what the council adds to the file, on the same cards in a few sessions, and how the file alone does, on its many more. The council thinks before it
plays, so its sessions cost a thousand times a plain file's.

| Sessions of 300 hands, each test, each table | The plain file | With the council |
| --- | --- | --- |
| Strong files | 15,000 | 900 |
| Weak tables | 18,000 | 500 |
| The other seating, five of us and one of them | 15,000 | 300 |

**The attackers' word on `big-tree-council` is a word about the file, not about the council.** They play it too, but in every hand they are strangers to it. So its notes are empty, and nearly always the file underneath plays. Somebody who knows the
council's rule is tested in the lab, before the switch goes on. The page says both, and the owner has said yes to this for the second exam ("Launch the exam", 24 December, 19:30 UTC).
If he says something else for this one, the manager writes it into `settings.json`.

## What each verdict means, fixed now

| The page says | In plain words |
| --- | --- |
| adopt | It clearly beats R4 among strong files or at the weak tables, twice on fresh cards, and breaks no limit against R4 or R+ |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win over R4, even if it beats R+ |
| not yet | Something is missing, or it was played in full and still can't be told. The page says which |
| (the exam itself is at fault) | A check of the exam on itself failed. No answer about anybody. The owner hears it first |

## What each pair of verdicts means, fixed now

| The plain file | With the council | Today's best for our own files | Our best own bot |
| --- | --- | --- | --- |
| adopted | adopted | `big-tree` | The file with the council |
| adopted | adopted, but the council adds less than two errors at the weak tables | `big-tree` | **The file alone** |
| adopted | refused, or not shown | `big-tree` | The file alone |
| adopted | not settled | `big-tree` | No word yet on the council. The file's answer stands without it |
| not shown | adopted | R4 stays | The file with the council. The owner hears both |
| refused only at the weak tables | adopted | R4 stays | The file with the council. The owner hears both |
| **refused among strong files (all, or the strangers), in the other seating, or by an attacker** | **refused too, whatever its own figures say** | R4 stays | R4 stays |
| not shown, or refused only at the weak tables | anything else | R4 stays | R4 stays |
| no answer: something is missing, or it was played in full and isn't settled | no answer, because it is read through the file | R4 stays | R4 stays |

**Which bot is fielded, this one or the outside bot's file with the council, is the owner's word in every case.** The answer page ends with one table for him: both bots over R4, each from its own exam, at the strangers
that sat in both, and at the weak tables, each kind and all, with the error of the difference. The outside bot's own table stands by itself, because that bot can't sit against itself. **No verdict comes from that table.**

Two of these rules are additions to the manager's, written before any hand is played:

- **A refusal at the weak tables alone doesn't refuse the council's version.** The council is there for exactly those tables, and its version is measured at them itself. Every other limit is about the file, which the
  council plays nearly always against strong players.
- **If the council adds nothing that can be seen, the file alone is the bot.** Then both pass on the file's strength, and of two that are level the simpler one is safer.

**BR6 can't be compared across trees**, so fcpa6 and wide-T decide. But today's best isn't switched before the owner has said yes, if BR6 wins over 5
bb/100 more from the new file in its tree than from R+ in R+'s, or if that figure couldn't be read. `prepare.py result` prints
all of this. It is code, with tests (`tools/exam/tests/test_next.py`). No second try on other seeds.

## The chances

What the training's own plan expects, 3,000 made-up exams each, through the exam's own reader with this exam's real config (`chances.py`). Over R4, bb/100:

| The truth | Strong files, weak tables, fcpa6 | The plain file is adopted | With the council, adopted | Not settled | What stops the council's version |
| --- | --- | --- | --- | --- | --- |
| 1. The middle of what is expected | -0.2, +2.4, +3 | **0.93** | **0.77** | 0.03 | strangers 0.18, strong files 0.02 |
| 2. The best of it | 0, +3.3, +1 | **1.00** | **0.97** | 0.01 | strangers 0.03 |
| 3. The worst of it | -0.5, +1.4, +5 | **0.26** | **0.10** | 0.05 | strangers 0.78, strong files 0.57, fcpa6 0.10 |
| 4. As 1, but the council adds a third | | 0.94 | 0.77 | 0.03 | strangers 0.19 |
| 5. As 1, but the council loses 0.5 among strong files | | 0.94 | **0.00** | 0.01 | strangers 0.98 |
| 6. As 1, but the council does nothing | | 0.95 | 0.48 | 0.32 | strangers 0.18 |
| 7. The file wins nothing at the weak tables, the council works | -0.2, 0, +3 | 0.00 | 0.78 | 0.04 | strangers 0.18 |

- **The loss among strong files decides, not the win at the weak tables.** If the file is truly 0, 0.25, 0.5 or 0.75 behind R4 there, it is adopted with chance 0.99, 0.90, 0.31 or 0.01, and with the council 0.97, 0.67, 0.11 or 0.00.
- **The council's version passes a little less often than the file alone.** It plays fewer sessions, so its error is larger, and the limits count the error.
- **fcpa6:** if it truly wins 3, 5, 7 or 9 more than from R+, the plain file is adopted with chance 0.93, 0.84, 0.46 or 0.09.
- **What the council is taken to add:** +11.1, +11.2 and +8.1 at the three weak kinds, the smaller of two measurements each (the second exam, and the bigger tree's lab files).
- The guess at the outside bot's table is 1 behind R4. L4096, the only full-size file with limps, was 1.41 behind there.

## Does it fit the machine? Yes

| | Memory, of 134 GB |
| --- | --- |
| At the tables | 74 GB of files, shared by all programs: ours 46, the outside bot's 28 |
| BR6 in the new tree, when nothing else runs | Expected 66 to 80 GB (four times the file in the first exam). It can't pass 109 (6.6 times the file), and the file itself is 16.5 |

BR6 in the new tree starts only if 114 GB are free. If it doesn't start, fails, or runs into its limit of 60 minutes, the page says why. Then fcpa6, wide-T and
the tables are all there is, and the owner decides on that.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. **Cap $4**, which is 158 minutes. 15 of them are kept for the clean-up, so 143 can be used. The first column is from the second exam's real 117 minutes, the other
one is the lab's speed for everything that thinks: 1.6 times slower.

| Part, in this order | Minutes, as in the second exam | At the lab's speed |
| --- | --- | --- |
| Start, build, the known reading, the files (the outside bot's 28 GB too) | 15 | 15 |
| The plain file's tables, and the exam's checks on itself | 9 | 14 |
| The attackers | 5 | 8 |
| BR6 against R+, `likeliest` and `cut` | 26 | 30 |
| The council's tables (only with the switch on "yes") | 31 | 50 |
| **The page is there. All that decides is done** | **about 86** | **about 117** |
| `off6` against the plain file and R4 | 1 | 2 |
| BR6 in the new tree, 5,060M iterations (an estimate: 1.75M a second, and it was 1.85M for L4096) | 49 | **cut off by the cap** |
| **The whole run** | **about 136, $3.45** | 143, under $4 |

The council's row is no guess any more: on the bigger tree's lab file it takes 7.3 core seconds a session among strong files, 8.3 at the weak kinds and 42.8 in the other seating (measured, on lab machines). That is
47 minutes at the lab's speed. The council thinks no longer in the bigger tree than it did on the outside bot's file.

**What decides is through at both speeds.** With the switch on "no": the page after about 55 minutes, the whole run about 105 minutes and $2.65.

**One change to the order asked for:** BR6 against R+, `likeliest` and `cut` comes before the council's tables, not after. The plain file's own answer needs it: two of the known bad versions are caught only by BR6. So if the
time runs out, only the council's version has no answer. BR6 in the new tree and `off6` are the last steps, and `off6` goes first, because it takes a minute.

**If the machine is taken away once** (Spot), a new one starts from the finished tables and loses about 20 minutes. Then BR6 in the new tree is cut, and at the lab's speed the council's version may have no answer.

## The small whole run, on a free container

Done on 25 December 2026, $0, 81 minutes on 4 cores (`dry_run.py`). Small lab files, 10 card groups and a few minutes of training each, one of them in the bigger tree. Only the outside bot's file is the real one. Tuning
seeds 1,316,654 to 1,316,657. **The figures say nothing about any full-size file.** What it shows:

- **The job works from start to end with the switch on "yes"**, in the order of the table above. The four bad versions were refused, each by the check that is there for it, `twin` read exactly 0, the known reading came
  out the same to the last digit, and nobody made an illegal move. BR6 in the new tree and `off6` ran as the last steps.
- **With the switch on "no" the plain file's tables are the same to the last digit**: all 36 tables of the file and of `twin`, both tests and both seatings.
- **The page gives an answer for each version.** Both won clearly at the weak tables (+3.21 ± 0.53 and +18.53 ± 1.91 over the lab's R4), and neither got a verdict: the outside bot's tables have only 60 sessions there,
  too few for the limits among strong files. The page says so, and that nothing more will come.
- **Today's engine plays the frozen council's very hands** (`same_council.py`). The council was frozen in commit 97198bb2, and the engine has changed since: #380, #382, the play table (#383) and the trainer's repair for many cores (#386). Each time the build
  of that day and the new one played the same council's tables: 14 tables, 528 sessions, every seat the same to the last digit, and in about 370 of them the council played moves of its own. **The mark in `settings.json` is that of main with #386 in it.**
  Step 2 of the launch refuses any other code. The mark covers the `src` folders of the council's crate and of the 11 crates that it uses, and the council's data. It doesn't see a changed version in
  `engine/Cargo.lock`, a changed `Cargo.toml`, `eval/build.rs` or `arena/agents.json`: hold such changes back until the exam has run, or replay.
- **`off6` runs and is read.** It wins 18.69 ± 10.83 more from the bigger tree's file than from the lab's R4. Those are only 1,000 deals, too few to say how much; the exam plays 100,000.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| BR6 has no limit for a file in another tree | **Unknown**, so over the line of 2 | fcpa6 and wide-T decide. BR6 in its own tree is read, and over 5 more, or cut off, the owner decides |
| It passes fcpa6 with a true loss of up to about 7 | That much against such an attacker | Limit 10, error included, is the approved rule |
| The attackers don't meet the council with full notes | **Unknown to this exam** | The free test with somebody who knows the rule, before the switch goes on |
| The council's sessions are few | None to its play. Its error is larger: about 0.16 among strong files, where the plain file's is 0.13 | The errors are in every limit. In case 1 it costs 0.16 of its chance to pass |
| The seven old tables are gone | None known. They were reported only, and the three kinds took their place | The three kinds |
| No file of ours but R4 sits at the strong tables | Nothing known | R+ still plays the seat at every table |

**Coverage.** Strong files with another menu than the new file's (all four), weak players of three kinds, two attackers with bets off the menu. No strong
file here limps, and no real people play. The council is measured among strong files, where it should stay quiet, and at the weak kinds, where it should win.
