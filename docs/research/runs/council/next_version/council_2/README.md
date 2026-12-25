# council-2: V2 on the real file, one rented machine

**Written on 25 December 2026, before anything was launched and before V2's words were known (they came at 17:52 UTC). Cap $4, about $2.04. It adopts nothing.** It is a copy of `../council_1/`, the council's first rented job, for the version after it. `../council_1/` stays as it is. The sealed people aren't in this job.

**V2 has passed its own lab test** (25 December 2026, 18:19 UTC, read once: 7.7 ± 1.4 ahead of today's council over five kinds of weak player, nowhere behind by 2.5 errors, and not behind V1b; `../../planner/V2_TEST.md`). So its words `credit=5&agree=off&bluffs=agree` stand in `v2.json` as final since 19:09 UTC.
**What that test also says:** the lead comes from two kinds that nobody built a model of. At the exam's three kinds together V2 was level with today's council (-1.2 ± 1.2), and at `amateur` and `learned` rather behind, with the related models sitting out. In the exam they all sit. What the exam would see then is being measured at $0 (`../EXAM_KINDS_2.md`). **It should be read before this job is paid for:** point 7 below asks the same question, and with a clear no there the job can't end in GO ON.
Single real people as a fifth kind of model didn't pass their own test (25 December 2026, 18:01 UTC: +1.8 ± 1.2 over V1b, 1.5 errors where 2.5 were asked), so nobody sits here with them. The kit still has room for one more form, called V2P in it, which is empty.

**The question.** Is V2 better than today's council on the same file, in the same seat, on the same cards, at a price that holds against both kinds of trick we know?

| | | Its price |
| --- | --- | --- |
| **V0** | Today's council, word for word as frozen | 0.06 |
| **V1b** | The average of the four kinds, which adds a bluff only where every kind of model sees the gain: `agree=off&bluffs=agree` | **The higher of two:** the old safe price, and the planner's |
| **V2** | V1b with a credit of 5 instead of 7.5, which has passed its own test (`../../planner/V2_TEST.md`) | The same rule, with its own account. On the lab file it was 0.19 |

## What V2 can be

Every word is in the engine, off unless it is named, and checked against its own branch's code hand by hand (`engine/crates/council/README.md`, "The next version's words").

| Word | What it is | Where it is tested |
| --- | --- | --- |
| `debts=on` | The account may go below 0 | `../../planner/ACCOUNT.md` |
| `credit=5` | A smaller gift at the start | The same page |
| `kinds=GTDRP` | Single real people as a fifth kind of model | `../../after_next/PLAN.md`. **It was stopped there on 25 December 2026, 18:01 UTC** |
| `shy=` and its numbers | Models that fold to big bets more often than they say | `../../big_bets/README.md`. **It was stopped there on 25 December 2026, 16:31 UTC:** right about people, but 7.5 ± 2.8 behind in chips at the formula players. The code knows the word, nobody plans to use it |

**To say what goes into the job** (one command, about a minute; the words without a price, because the job works that out). The first line was said on 25 December 2026, 19:09 UTC. The second one is there in case the manager takes V2 back:

```
(cd engine && cargo build --release -p council --example room)
D=docs/research/runs/council/next_version/council_2/prepare.py; B=engine/target/release
python3 $D v2 $B 'V2=credit=5&agree=off&bluffs=agree'       # V2 passed its test
python3 $D v2 $B none                                       # it didn't: V1b goes alone
python3 -m pytest tools/council/tests/test_council_2.py
```

It writes `v2.json` and plays the councils' known reading again. It may be said again until the launch, and says what stood there. The tests say whether that reading sees that each form is another council. Then commit both files. With `open` at the end the page keeps saying that the words are under test, and nothing can be launched. The dry run played V0, V1b and V2, so it doesn't have to be repeated for either line. **For one more form** the same command gets a second part, `'V2P=...'`: it is then compared with everybody, and has notes and strikes of its own if its models are others. That one needs a dry run of its own.

## What is new against council-1

1. **A new form's price is the higher of two.** The old rule: what an open hand loses to the worse attacker, two errors on top, divided by five. The planner's rule (`../../planner/ACCOUNT.md`, rule 1): the lowest cent at which the upper 95% bound of somebody who plans a whole session of 300 hands is under +5 bb/100.
   That player plays `trap6` all session, or pays on purpose (a booked blind counts as 0.5 or 1), and strikes whenever the account covers a hand. The error holds the strike's and that of what paying costs, and the worst of the three ways counts.
   The rule looks from the old safe price up to 0.50. If no cent there holds, that form is played nowhere, and the other one goes on alone.
2. **The planner's sum is made on the real file.** 600 sessions a way of paying, played once in the step `price`: what a player books has nothing to do with the council's words, so every form's account is worked out from the same rows, each with its own credit and debts. The strike in it is the form's own, from the same step.
3. **Notes of its own for a form with other models.** council-1 made one set of notes for all forms with the same kinds. Notes hold how well each model has foretold a player, so with a fifth kind or `shy=` a form's price would have come from V1b's notes, and nothing would have said so. Now such a form gets its own. Another account alone asks for none.
4. **What an open hand loses is measured with today's account in every form.** With debts or a smaller credit some councils would be shut, and would lose nothing. So a form that differs from V1b in its account alone needs no strikes of its own. Price, credit and debts then go together into every later step.
5. **V1b goes by the same rule, so it can be chosen too.** On the lab file 0.15 doesn't hold against the planner (+8.5) and 0.20 does (`ACCOUNT.md`). So the real file decides between V1b at a price that holds and V2 with its own account, and a V2 that fails doesn't end the job.
6. **At the learned players the single people (P) sit out too,** with T and D: they learned from other sites of the same public hands.
7. **The reader is the repaired one** (#401): `room` writes a session's big blinds, not bb/100.
8. New cards and new players, so that nothing is read on tables whose answers are known from council-1.
9. **Decision speed** stands on the page, from the step `strong`, which plays these decisions anyway: the middle one, 95%, 99%, the slowest, how many above 250 ms, how often a time limit was hit, for the plain file and every form, and by street. Reported, never a gate. Pots of two players and larger ones aren't told apart, because the program doesn't.

**Beside the patch that the account's page wrote for this kit** (`../../planner/kit/`, read when most of this one stood): the same rule, worked out twice by two hands, and the tests here hold this one against that page's own table, cent by cent. Taken from it: every new form goes by the higher price, not V2 alone, and the way of paying is played without the notes that nobody needs there, which halves its time. Otherwise there:
the strikes are played with each form's own account (point 4), and its price is looked for up to 0.99.

## The steps, and my table of minutes

| Step | What is played | Seeds | Minutes | Limit | Price |
| --- | --- | --- | --- | --- | --- |
| The machine | Start, two files (16.5 and 5.9 GB), the build | | 14 | | $0.36 |
| 1. `price` | First two known readings. Then 16 sessions of acting weak, and what `fcpa6` and `trap6` win from five open councils of V0 and of V1b, 300 deals a session (V2 shares V1b's). The plain file on 12,000 deals. Then the planner's three ways of paying, 600 sessions each | 1,318,621, 622 and 630 | 14 | 34 | $0.36 |
| 2. `trick` | What acting weak truly costs, 4,000 sessions of four cheap ways; what the accounts hold after 60 sessions of each; 400 sessions of calling everything | 1,318,621, 623, 625 | 9 | 20 | $0.23 |
| 3. `exam-kinds` | Formula, amateur and learned players **as the exam seats them**, all kinds of model in every council, 600 sessions a kind | 1,316,674 | 10 | 22 | $0.26 |
| 4. `fresh` | V0, V1b, V2 and the plain file: 160 sessions at each of formula, amateur, learned and gut, without the kinds of model that are related to the players; 600 tables of single real people with all kinds | 1,318,626 to 629, players 1,316,682; people 1,317,853 | 14 | 28 | $0.36 |
| 5. `strong` | The same four among five strong strangers, 2,000 sessions of 300 hands | 1,318,624 | 10 | 20 | $0.26 |
| 6. `river-truth` | **Not the council's:** what search on the river could win on our best bot's file, at five kinds of table (`../../../search_next/river/truth/BIG_TREE.md`) | 1,318,641, players 1,316,700 | 4 | 8 | $0.10 |
| 7. `river-truth-b` | The same among five of the outside bot's file. It comes down beside the other steps, and only this one waits for it | 1,318,641 | 2 | 5 | $0.05 |
| The end | The last files, the clean-up | | 3 | | $0.08 |
| **Together** | | | **80** | | **$2.04** |

- The minutes are council_1's, which also had three forms, with the planner on top. They were first counted for a V2 with a fifth kind of model, so they are a little high for this one. But nobody has timed the real file, which is ten times as big as the lab's, so they stay. Even if every step of the council's ran into its limit, the job would end under the cap.
- **The two river steps ride along, at the manager's wish.** They come last, each with a limit of its own. One that has no time left isn't started, and one that fails doesn't fail the job: **the council's answer is whole without them.** They ask for a disk of 120 GB, because the outside bot's file has 28.3. Their page is read under the council's, by its own rule.
- **A form that a trick puts out isn't played any further,** and the other one goes on alone. If both are out, the job ends after about 40 minutes. Today's council needs no new tables then.
- The machine works out the prices by itself (`kit/sums.py`) and writes them down in `price.json`, with what the planner may win at every cent up to 0.50. Every later step reads them there. V0 keeps 0.06, and gets the same reading: does 0.06 hold on this file?

## How it is read

`python3 prepare.py result DIR`, written before the first counted hand (`read.py`). Its first line says GO ON, STOP, or what is missing. In this order:

1. **The two prices** of every form, and what the planner may win from it at its price.
2. **The best trick on paper** at that price, acting weak first: its upper 95% bound has to be below +5 bb/100 over a session. A form has to pass this one **and** the planner's. One that fails either isn't played any further. If both are out, the job stops there and today's council stays.
3. **The figure:** half the plain mean of the four kinds (priced), half the real people (chips).
4. **Which one?** council-1's rule, from V1b on: V2 only if its figure is an error ahead of V1b's, or if the exam would see V2 and not V1b and V2's figure isn't behind.
5. **The chosen one goes on only if** that figure is ahead of today's council by 2.5 errors, and it is behind today's council by 2.5 errors at none of the five places.
   **What counts as a stop at one kind: 2.5 errors or more behind today's council there, on the same cards, neither sooner nor later.** It is the bar of rule 1 in V2's own lab test, with the same models sitting out. The page says "a stop" or "no stop" for every new form at every kind.
   Two things differ from that test, both as in council-1: the real people count in chips here, not priced, and at 600 tables; and the figure that has to be 2.5 errors ahead is half the four kinds and half the people, not the plain mean of five.
6. **Among strong strangers** the council minus the plain file, less two errors, has to be above -1 bb/100, in chips and priced.
7. **Would the exam adopt it?** From `exam-kinds`, counted by kind, by the fourth exam's own program. One half or more buys the exam.

If a program counted an illegal move, that stands above everything else.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| The planner's bound is on paper, and he plays one attacker (`trap6`) | Unknown, so it counts as more than 2 bb/100 | On paper it is on the safe side: the councils count as open whenever the account pays, though live their gate is sometimes shut. `../../planner/README.md` has 40 live sessions of V1b. V2's live sessions are that page's |
| The error of the strike comes from 16 sessions | A form's price by one or two cents | Its error is in both prices |
| 60 sessions tell what the accounts hold | The trick's figure moves by a few tenths | Its error is in the bound |
| The people don't adapt, and there is no rake | Unknown | As in every test of ours |

This job trains nothing and adopts nothing, so no choice here can make the bot worse by itself.

## The seeds

`council-2` in `docs/research/seeds.json`, 1,318,621 to 1,318,640: acting weak 621, its attackers' deals 622, who calls everything 623, strong strangers 624, what acting weak costs 625, the four weak kinds' cards 626 to 629, the planner's ways of paying 630, the known reading 640.
Players: 1,316,682 for the weak kinds and 1,316,674 for the exam's way of seating them. Both have been used once before, for the outside bot's file, and no council has met either's players. The folk's open tables are 1,317,853, new. Who acts weak acts like 1,316,627, as in council-1. The river's two steps have a block of their own, `river-truth-big-tree`.

## The known readings

Both play on the rented machine before the first counted hand, and both are free.

- **people:** two simple bots at 20 tables of real people, the rows of the job after the third exam. **If one number differs in the last digit, the job ends there** and nothing is counted.
- **councils:** the plain file and the three forms at 10 sessions of formula players and 10 of the blind kind, in chips and priced, with a small file by formula. The new forms play at a price of 0.30 there, so that their accounts run dry and the reading sees what an account does. V2 differs from V1b in 6 of the 20. **Up to 2 of the 20 may come out different:** the rented machine's processor is another kind, and everything here is compared inside the job. With 3 or more the job ends there.

## If the base file is another one than `big-tree`

Written down at the manager's question of 25 December 2026, 17:59 UTC. **Nothing of it is built, and nothing has to be:** the next tree's answer was a no at 18:00 UTC, so the job runs on `big-tree`. It stays here for the next time. The figures are for a file of that tree, with the same card tables.

| What | Which line | Change |
| --- | --- | --- |
| Where the file is | `steps.json`, a new entry `files` beside `steps` | Its name, the run that made it, its file's name, size, checksum, and `"cards": "k200"`. The shared program (`../../../exam/after/prepare.py`) already takes such an entry, so nothing is added to the code for it |
| Who sits | `prepare.py`, `agents()` | One name in its list |
| The steps | `steps.json`: `needs` and `{agent:big-tree-file}`, five steps | Ten times the name |
| The machine | `cloud-council-2.env.example`: `DISK_SIZE_GB=120`; `steps.json`: `start` | About 130 GB and 15 minutes for a file of 23 GB instead of 16.5 (estimated). Memory is no matter: 110 GB, and the file is only read from |
| The dry run | `dry_run.py`, `config()` | One name, and a small file of that tree in place of `--big` |
| The tests, this page, `LAUNCH.md` | Whatever says `big-tree` | One test and a few lines |

- **What stays:** V2's words, the steps' own program, the reader, both known readings (they play without the file), and the seeds if this job hasn't run on `big-tree` before. The price of every form is worked out on the file itself, so nothing carries over from `big-tree`. V0 keeps 0.06, and the page says whether that holds there.
- **What has to come first:** the engine on main must know the tree. That changes the mark of the council's code, so the proof of the council's hands comes after that merge (`../JOINED.md` says how, about 40 minutes on four cores), and only then the fourth exam's settings.
- **The minutes may change.** Nobody has timed a council on a file of that tree.
- **Then the exam:** the file and the council on it sit together through `../../../exam/fourth/new_file.json`, with a disk of 170 GB (`../../../next_tree/REVIEW_FULL_SIZE.md`).
- **How long it takes me:** about 15 minutes for the changes and the tests, and one more dry run.

## The dry run

**Not run yet.**
