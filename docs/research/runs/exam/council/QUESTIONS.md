# The council's exam: the questions that a plain file doesn't raise

Beside `PLAN.md`. Every figure here is from the lab, 24 December 2026, $0, if nothing else is said: small files, 12 models of each kind, tuning seeds 1,316,642 and
1,316,649. The council is the one with memory. Most runs had a hedge of 0.6, because they ran before 0.3 was settled. The frozen version has 0.3 (`../../council/FROZEN.md`).

## Speed, memory, attackers

**Is it slower? Yes, some hundred times.** R4 needs about 15 millionths of a second a hand. The council plays the rest of the hand out many times before it moves. Measured in the
lab on one core, a hand of the exam: 10 to 15 thousandths of a second. The notes after each hand cost more than the decisions. In
the other seating five councils think, so five times that. "Time and price" has the sum. No clock is involved: the council has no
time limit here, because then its moves would depend on the machine. A setting with a limit is refused.

**Does every new table start its memory fresh? Yes.** Each session of 300 hands makes its own players, and a council begins with empty notes. Five
councils at one table keep five separate notebooks. Tested in `engine/crates/exam/tests/council.rs`.

**Is a figure the same whatever the order and the number of threads? Yes, to the last digit.** The same sessions played together on 4 threads, and one by one
backwards on one thread by councils that had never played, gave the same results, in both seatings. Also with the
versions in another order. So it doesn't matter how the job splits the work, or whether a Spot stop falls in between. A council without a single model
is the file itself: it reads exactly 0 against it.

**BR6 can't run on it.** The owner's rule: plain files only. The page says "not asked" and why, and fcpa6 and wide-T decide.

**What can fcpa6 and wide-T see? Nearly only R4.** They meet a council with empty notes, in every hand, and the gate nearly always stays shut. fcpa6 won -0.3 ± 0.2 more in the
council's lab, with 0.1% of the deals changed. In the small whole run below 9 of 4,000 deals changed at fcpa6 (-0.5 ± 0.5). At wide-T it was 6 of 200 (-26 ± 14, so in our favour if anything): its odd sizes can
open the gate within one hand. So a pass says something about R4 and **nothing about what happens once the notes say "weak"**. The page says so beside every verdict.

To see the other part, the notes have to be frozen after some hands of acting weak, and the attacker then plays against that. The council's session has
done this in the lab (`PLAN.md`). It isn't in the exam, because the exam's rules don't change for one version.

**How often does the gate open among strong players?** Almost never. On R4 itself, in the paid test, sessions of 300 hands at the same settings
(`../../council_full_size/RESULTS.md`):

| The strong opponents | It changed this share of its moves | Without a gate it would have been | bb/100 against the file alone |
| --- | --- | --- | --- |
| Five copies of R4 | 0.0% | 3.1% | 0.0 |
| R4, playing only its likeliest move | 0.0% | 3.3% | 0.0 |
| A stranger (10 card groups, trained for 4 minutes) | 0.3% | 3.0% | -0.5 ± 0.4 |
| Route L (our cards, but it limps) | 0.7% | 3.3% | +0.6 ± 0.7 |
| *For comparison: weak tables* | *4.3 to 8.5%* | *4.2 to 6.8%* | *+7 to +42* |

So at a stranger the gate lets about one move in ten through, at route L one in five. In sessions of 3,000 hands it is less than half of that.

**Does the hedge change what it loses there? Not visibly.** On the same 80 sessions among five lab strangers with 200 card groups the council read +0.1 ± 0.7 against the file alone at a
hedge of 0.3, and 0.0 ± 0.8 at 0.6. An earlier 60 sessions at 0.6 read -0.6 ± 0.5. The
council's own session read +0.4 ± 0.3 over 200 sessions at 0.3, with 1 or 2 moves in 1,000 changed. The gate keeps nearly every move out, so there is little left for the hedge to do.

**What if somebody knows the council and fakes weakness?** Not in the exam. The lab's figure stands beside every verdict (`PLAN.md`).

## For one opponent

The lab's faker wins 18.4 ± 4.3 more **from five councils together**. The figures at the weak tables are what the council wins more **from five weak players together**. So both have to be
divided by five before they are set beside each other. One council loses about 3.7 to each faker, and wins about 3.3 more from each truly weak player (the lab read
+16.4 ± 0.5 from five, over 1,500 sessions).

**Is a fifth right?** For the weak tables about right: that is the table the exam plays, and all five are weak. **For the faker it is a guess, and maybe too low**, for two reasons:

- The gate opens only if everybody still in the hand looks unlike our file. With five councils at the table that takes the other four to fold. With one council among weak players the gate is
  open more often, so there one faker may take more than 3.7 from it. The council's session says the same (`../../council/PLAN.md`, "For the owner").
- Seats don't simply add up. In the lab, with the version without memory, one council among five files won 6.4 ± 2.7 more, and one file among five councils won 8.2 ± 1.6 more. If they
  added up, the second would have been a loss.

Nobody has measured one council alone against one faker. The page says all this beside every verdict, with this exam's own figure from the weak tables.

## The other seating

What one strong file wins more from five councils than from five plain files, bb/100, sessions of 300 hands. The exam's limit is 0.75:

| The one strong file | Sessions | It wins more |
| --- | --- | --- |
| A copy of our lab file | 60 | 0.00, no hand changed |
| A stranger (200 card groups, trained for a quarter of an hour) | 24 | -0.35 ± 0.22 |
| The free check, frozen settings: a copy | 300 | 0.00 ± 0.00 |
| The free check, frozen settings: a stranger (200 card groups, trained for 45 minutes) | 300 | -0.27 ± 0.35 |

Without memory it was +8.2 ± 1.6 (360 sessions) and +4.4 ± 2.1 (200). That version is out, but the finding stands: a win in the first seating says nothing about the second.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. Core hours, from the lab's time a hand on a full free container:

| | Core hours |
| --- | --- |
| Strong files: 4 tables of 4,000 sessions, twice | 28 |
| The other seating (five councils): 4 tables of 900, twice | 31 |
| Weak tables: 3 of 1,000, twice. The seven old ones: 150, twice | 9 |
| fcpa6, all 100,000 deals | 2 |
| wide-T, all 22,000 deals (it may stop early) | 4 |
| **Together** | **73** |

| | Minutes | Price |
| --- | --- | --- |
| The council, on 64 cores as fast as the lab's | 69 | $1.75 |
| BR6 against R+ and two known bad versions, three times as long as in the first exam (`../br6_length/README.md`) | 30 | $0.75 |
| The other tables: R4 and R+ in its seat, the known bad versions. The outside bot's own answers take most of it | 18 | $0.45 |
| Start, build, the known reading, the attackers of the other files | 12 | $0.30 |
| **The whole exam** | **about 2 hours 10** | **about $3.30** |
| If the rented cores are 1.6 times as fast as the lab's, as measured below | 1 hour 45 | $2.65 |
| If they are only half as fast | 3 hours 20 | $5.00: the cap |

- **How fast is a rented core?** The thinking step on a full-size file, the same program at the same tables, took 0.13 core seconds a session in the first exam (`../first/results/raw.tar.xz`) and
  0.21 in this lab. So a rented core was 1.6 times as fast. The council on a full-size file is only 2 to 7% slower than on a small one (same sessions side by side). The table counts with neither.
- **Cap $5** (3.3 hours). It is reached only if the rented cores are half as fast as the lab's. Then the page says "not yet", and nothing is lost: finished tables stay in the bucket.
- The minutes that aren't the council's come from the first exam's real 77, table by table.

**Why 4,000 sessions among strong files.** The risk is a loss to strangers that is a little under the limit. Case 1 of `PLAN.md` has it at 0.5, the limit is 0.75 with the error included:

| Sessions a strong file | Adopted if it loses 0.5 to strangers | If it loses 0.6 | The whole exam | On cores half as fast |
| --- | --- | --- | --- | --- |
| 3,000 (outside bot 1,500), the first plan | 0.78 | 0.39 | $3.15 | $4.80 |
| 3,500 | 0.89 | 0.53 | $3.20 | $4.85 |
| **4,000** | **0.90** | **0.60** | **$3.30** | **$5.00** |
| 5,000 | 0.93 | 0.68 | $3.45 | $5.35, over the cap |

The council's own page proposes 1,500 a strong file and 500 at the other seating, about 50 cents cheaper. Then a council that loses 0.5 is adopted in 0.47 of exams, and one that
loses nothing in 0.73, because bad luck at the other seating refuses it.

The four strong files now have the same size, because each stranger counts the same in the average. The first plan gave the outside bot fewer sessions there and more
at the other seating, where it costs most.

**What the sizes cost in certainty.** One standard error, both tests together, bb/100:

| | Here | At a plain file's sizes ($18) |
| --- | --- | --- |
| Strangers, against R4 | 0.06 | 0.04 |
| Strong files, against R+ | 0.19 | 0.11 |
| The other seating, against R4 | 0.06 | 0.02 |
| The other seating, against R+ | 0.42 | 0.11 |
| One kind of weak player, against R4 | 0.85 | 0.20 |
| Adopted, case 1 of `PLAN.md` | 0.89 | 0.97 |

So a good council is refused or left open a little more often. A bad one isn't adopted more often: every limit counts the error against it.

## On another file

`COUNCIL_ON` in `tools/exam/make_config.py` is the one place that names the file underneath. For a file that its own reader opens, like the outside bot's, `council_on` puts the council on any player's
name: `plcp:{b}` becomes `council:plcp:{b}&map=1&...` with the same frozen options. `council_beside` gives the page's sentences for it. **Two things don't come along by themselves:** the council's program has to know that reader, which
it does only on that session's branch today, and all the figures here are the council's on our own files.

## The free check

**Passed: nothing in it stops the launch.** 24 December 2026, 90 minutes on a free container, $0, tuning seed 1,316,648, the frozen settings on small lab files, 300 sessions a table (`free_check.py`):

| The table | The council against the file alone, bb/100 | It stops the launch if it is past this by two errors |
| --- | --- | --- |
| Among five copies of the file | 0.00 ± 0.00 | -0.75 |
| Among five strangers | +0.49 ± 0.40 | -0.75 |
| Five of it, and a copy of the file: that one wins more | 0.00 ± 0.00 | +0.75 |
| Five of it, and a stranger: that one wins more | -0.27 ± 0.35 | +0.75 |
| Weak: formula, amateur, learned | +18.6 ± 1.6, +18.0 ± 1.9, +15.3 ± 1.9 | -2 |

It can only stop a launch. It says nothing about full-size strangers, or about somebody who knows the council.

## The small whole run

**Sound, from the first step to the page.** 24 December 2026, 81 minutes on a free container with 4 cores, $0, tuning seeds 1,316,644 to 1,316,646. The real job with the real reader: small files, few
sessions, and the council with the settings that were frozen while it ran (`dry_run.py`). It decides nothing about the council.

| The exam's checks on itself | What had to come out | What came out |
| --- | --- | --- |
| The known reading | The same to the last digit | -1.39 ± 5.72, the same |
| `likeliest`, `cut` | Refused by BR6 (limit 5) | +373.9 ± 1.3, +8.1 ± 1.0: refused |
| `thinker` | Refused by the strangers | -8.1 ± 1.2 there: refused |
| `big-pot` | Refused among strong files | -10.2 ± 1.8: refused |
| `twin`, the fixed file under a second name | Exactly 0 everywhere | Exactly 0 |
| `nobody`, the council without a single model | Exactly 0 against the file underneath | Exactly 0 at all 14 kinds of table, both tests |

| The council, bb/100 against the file alone | |
| --- | --- |
| Among five copies of the file, among five strangers | 0.00, +0.11 ± 0.20 |
| The other seating: a copy, a stranger wins more from five of it | 0.00, +0.63 ± 0.59 |
| Weak tables: formula, amateur, learned | +22.2 ± 2.3, +17.1 ± 2.8, +13.7 ± 2.5 |
| The seven old tables, average | +21.1 ± 3.3 |

- **Its verdict was "don't adopt", as it must be at this size:** 100 sessions a strong file can't show that it is above the limits against the fixed file. At the real size that error is 0.19 instead of 1.5.
- **The page prints what the exam can't see**, and the sum for one opponent, beside that refusal too. The council's label came later, and a test holds it to the council's page word for word.
- The page was printed again with the words as they are now. The figures are the run's own.
