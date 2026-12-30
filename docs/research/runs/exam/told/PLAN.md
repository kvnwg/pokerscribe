# The told exam: our best bot, told that nobody else at the table is one of ours

**Status: READY TO PLAY, 30 December 2026: tried in miniature with the real files. It waits for the braver exam, because only what passes there sits here, and for the word to start. No counted hand is played.**

**Like you're five.** Our helper saves its tricks up, because some of the others at the table might be its own brothers, and a thief could then rob all of them at once. At a real table there are no brothers, and whoever sits the robot down knows that. So we tell it: you are alone. In the lab it then wins about 10 blinds in 100 hands more at tables where weak and strong players sit together. This exam asks whether that is true of the real bot, and whether it stays as good as before where only strong ones sit.

**The price:** $0 on free machines with 4 cores.

| Free machines | One bot | Two bots on the same cards |
| ---: | ---: | ---: |
| 20 | 3.1 hours | 3.6 hours |
| 18 | 3.5 hours | 3.9 hours |
| 17 | 3.6 hours | 4.1 hours |
| 16 | 3.9 hours | 4.4 hours |

From the start line to the last row, half an hour of building included. `forms.txt` names in this page: **A** is `lent-rise-0.02`, **B** is `trim-rise-0.02`.

## Who sits

| | Today's best | A told | B told |
| --- | --- | --- | --- |
| File, mend, thinking | `five`, its mend for very big raises, `D`'s thinking on every street after the flop | the same | the same |
| Council's words | `pays=0.06&credit=7.5` | A's words of the braver exam and `&shared=off` | B's words and `&shared=off` |

- Today's best is [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) to the letter.
- **Only what passes the braver exam ([`../braver/`](../braver/)) sits here.** `told.py choose A B`, `choose A` or `choose B` reads that exam's verdict with its own program and refuses who didn't pass. Its words come from there, so nobody types them.
- **`shared=off` is an old word of the engine.** The council then counts only itself. A hand costs 0.19 blinds from the first one on, and the whole 60 blinds of trust are there. Without the word, three strangers who may be ours make a hand 16 times as dear. The gate and the hedge stay as they are.
- Nobody at the table can fake the word: whoever seats the bot says it. **With a second bot of ours at the table it must never be said.**

## The rule, written before any counted hand

1. **A clear win at the mixed tables:** 2.5 errors over today's best in test 1, and 2.5 again in test 2 on fresh deals and fresh people. All 24 mixed tables count the same.
2. **A loss at one kind of mixed table stands in the headline.** If the bot is 2 errors behind today's best, both tests together, with two weak ones, with three, or beside one of the weak kinds, a pass reads "CLEARLY BEHIND AT MIXED TABLES ..." and names it. It refuses nothing, because the order names no such limit. The owner sees it before he decides. *Whoever wants a limit there has to say so before the first hand.*
3. **Among five strong strangers** not 0.75 worse, error included (1.96 errors), the three strangers together. The limit holds against today's best, against that bot without its thinking, and against the fixed file R+, as in every exam of a bot that thinks.
4. **Among five weak ones** no kind 2 worse, error included, against the three bots of line 3. The figure is a sum: told less the same bot untold, played here, and what the untold bot won there over today's best in the braver exam. What the word alone costs stands beside it and decides nothing by itself.
5. **fcpa6 must meet one and the same bot,** to the last digit (see "The attackers").
6. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
7. **Two bots are read each as if it sat there alone.** If a look at the exam itself fails for one, neither gets a verdict. If both pass, the owner chooses.
8. **If the exam says nothing** (a look at itself failed), the rows stay and the fault is looked for in that look alone. No figure that was seen may change a rule, a limit or a word.

**A pass reads "BUT NOT TO BE ADOPTED YET"** until the owner's line on what a cheat may take stands in the settings (`somebody who fakes weakness`). And it reads "for tables where nobody else is ours", because it says nothing about other tables.

## Which tables, how many hands

| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| **All mixed tables** | **249,600** | | **0.94** | **0.67** |
| 2 weak ones of five | 124,800 | | 1.33 | 0.94 |
| 3 weak ones of five | 124,800 | | 1.33 | 0.94 |
| beside formula | 76,800 | 5.00 bb | 1.80 | 1.28 |
| beside amateur | 96,000 | 4.50 bb | 1.45 | 1.03 |
| beside learned | 76,800 | 4.50 bb | 1.62 | 1.15 |
| five strong strangers, all three | 150,300 | 0.90 bb | 0.23 | 0.16 |
| five of formula, told less untold | 15,000 | 2.50 bb | 2.04 | 1.44 |
| five of amateur, told less untold | 50,100 | 2.50 bb | 1.12 | 0.79 |
| five of learned, told less untold | 15,000 | 2.50 bb | 2.04 | 1.44 |

- **Mixed tables:** two and three weak ones of five. The weak ones are `formula`, `amateur` or `learned`, one kind a table, new people every 300 hands. The strong ones are all `small`, all `second`, all the outside bot (`bot`) or all `big-tree`, a table each. `big-tree` is our own kin: it is the stranger who might really look like one of ours. The page shows each by itself. The weak ones' chairs move round from session to session.
- **Five strong strangers:** `small`, `second`, `bot`. `big-tree` doesn't sit here, because the limit is about strangers, and because the shield that the word takes away matters against those.
- **Five weak ones:** told less untold and nothing else. That difference is small and calm, and it is all that is new here. What the untold bot wins over today's best there is the braver exam's own question, answered with far more hands.

**How the noise was guessed.** From two sides, and the larger one was taken, with room above it.
- **The lab's page** (60,000 hands an arm at two weak ones, no thinking, `claude/mixed-pots-1`): a hand is off by 4.3 blinds at `formula` and `amateur` and 3.6 at `learned`, for A.
- **A practice here on the real files,** 2,400 hands a table, practice seeds, both told bots, thinking on. Only the spread and the clock were looked at. No mean was printed. Played with 50 play-outs a move, and reckoned here for the 20 of the exam.

| Table | A: a hand is off by | B | Moves that differ in 100 hands (A; B) | Core seconds a hand, one bot; two |
| --- | ---: | ---: | ---: | ---: |
| two `formula`, three `second` | 4.2 bb | 3.85 bb | 18.4; 19.2 | 0.73; 0.79 |
| two `amateur`, three `second` | 2.03 bb | 1.53 bb | 21.4; 22.5 | 0.99; 1.08 |
| two `learned`, three `second` | 4.36 bb | 2.2 bb | 18.6; 18.0 | 0.69; 0.75 |
| three `amateur`, two `small` | 2.26 bb | 2.42 bb | 35.2; 35.6 | 1.26; 1.42 |
| five `second` | 0.41 bb | 0.3 bb | 3.4; 3.5 | 0.59; 0.67 |
| five `formula`, told less untold | 1.61 bb | 2.04 bb | 52.4; 37.8 | 0.71; 1.00 |
| five `amateur`, told less untold | 1.36 bb | 1.65 bb | 19.8; 20.4 | 0.85; 1.19 |

The row with three `amateur` was timed beside another job, so it is a little slow. Eight sessions say little about rare loud hands, so the plan reckons with 4.5 to 5.0 at the mixed tables, 2.5 at five weak ones and 0.9 at the strong ones. The exam's errors come from its own rows, never from these.

**The ruler** is the braver exam's (`apart:NEW than OLD`): each bot plays its own sessions on the same cards, each move that differs is priced by playing on against the very people at the table, 20 times at tables with weak ones and 300 times among strong ones. Its proof is in [`../braver/PLAN.md`](../braver/PLAN.md), "The ruler".

**The new table.** `forks` knows `--table mixed:N:KIND:NAME` since this kit: N weak ones in chairs that move round, the strong one's name in the others. Tests in `engine/crates/exam/tests/forks.rs`: the plain chips and the ruler agree there to the last digit on small games, and the old tables give the same digits as main's engine before the change (`the_old_tables_stay_as_they_were`).

**The exam's look at itself:** a bot that is bad for certain must be refused at a mixed table; the ruler must agree with plain chips within 3 errors at two mixed tables and a strong one, and over all counted mixed and strong tables; the file under a second name must read exactly 0 everywhere; two parts are played twice, digit for digit, and one of them is a mixed one.

**Whose cards and people.** Deals 1,320,961 to 1,321,008, one seed for each kind of table. Weak players 1,316,740 in test 1 and 1,316,741 in test 2: no exam has judged on them. Practice 1,321,009 to 1,321,020 with the practice people. The sealed people play nowhere. All are in [`../../../seeds.json`](../../../seeds.json), `told-exam`.

## The chances of a pass

Made-up exams with these errors, read by the program that reads the real one (`sizes.py`). The figures for `amateur` at five weak ones are guessed at +4 ± 1.31 for the untold bot.

| The bot truly wins this much more at mixed tables (formula, amateur, learned) | Chance of a pass | What refuses it most often | Chance that the headline says CLEARLY BEHIND |
| --- | ---: | --- | ---: |
| +10, +0, +10 | 96% | five of amateur (3%) | 2% |
| +16, -3, +6 | 96% | five of amateur (3%) | 83% |
| +16, -5, +1 | 89% | no clear win (8%) | 100% |
| +5, +5, +5 | 96% | five of amateur (3%) | 0% |
| +7, +1, +7 | 96% | five of amateur (3%) | 0% |
| +4, +4, +4 | 89% | no clear win (8%) | 0% |
| +3, +3, +3 | 55% | no clear win (43%) | 0% |
| +2, +2, +2 | 13% | no clear win (87%) | 0% |
| +0, +0, +0 | 0% | no clear win (100%) | 9% |

| It loses this much more than today's best to each of three strong strangers | Chance of a pass | The word costs this much at five weak ones of each kind | Chance of a pass |
| ---: | ---: | ---: | ---: |
| 0.00 | 96% | 0.00 | 96% |
| 0.10 | 94% | 0.25 | 95% |
| 0.20 | 89% | 0.50 | 94% |
| 0.30 | 76% | 0.75 | 92% |
| 0.40 | 55% | 1.00 | 90% |
| 0.50 | 31% | 1.50 | 83% |
| 0.60 | 13% | 2.00 | 74% |
| 0.75 | 2% | 3.00 | 49% |

(The second table: with a true gain of 12, 3 and 9 at the mixed tables.)

- **A true gain of 5 is seen about 19 times in 20.** What stops it then is luck elsewhere. A gain of 4 passes 9 times in 10, a gain of 3 about every second time, and no gain never.
- **`amateur` decides nothing alone, but it is never hidden.** If the bot truly loses 3 there and wins 16 beside `formula`, as the lab's page would have it for A, it passes, and the headline very likely says CLEARLY BEHIND beside the verdict.
- **Among strong strangers** a true loss of 0.2 passes 9 times in 10, 0.4 about every second time, 0.6 rarely.

## What the word may break, and which part would see it

| The harm | Would this exam see it? |
| --- | --- |
| **Among strong strangers a shield is gone.** Untold, a stranger who may be ours makes a hand up to 25 times as dear, so the council soon shuts. Told, only its gate and its hedge hold it back | **Yes:** the strong tables, and the strong seats of the mixed ones |
| **`amateur` at mixed tables.** In the lab A told was -2.6 ± 3.9 there and B told -4.8 ± 3.4 | **Yes, but it refuses nothing:** the page shows the figure, and the headline names a loss of 2 errors |
| **Weak tables:** the council opens sooner, on fewer notes | **Yes,** told less untold |
| **A second bot of ours at the table** | **No, and it can't.** The word is then wrong. On paper two told ones lose a cheat 31 an evening with A and 16 with B, and five lose him 96 and 58. A rule for whoever seats the bot has to prevent it, not an exam |
| **A cheat against one of ours, told** | **No.** Paper figures below; the owner's line decides |
| **Two or more weak kinds at one table; one weak one or four of five** | **No** |
| **The same people for more than 300 hands** | **No.** In the lab most was won after hand 100, so 300 hands should say too little rather than too much |

## The attackers: why nothing new is asked

The exams' attackers sit against **five** of ours. There the word would be wrong five times over, and nobody will ever say it there. So their old tables can't be asked about a told bot, except for one thing:

- **fcpa6 and wide-T know our file and nobody's notes.** They play without a history of the council's notes, so the council never opens against them. Told, untold and today's best are then one and the same bot to them. In the braver exam's practice both met the same bot to the last digit.
- **So a small part checks just that** (1,000 hands of fcpa6). If he meets another bot, the reason above is wrong, and the exam refuses the pass instead of guessing.
- What they win from today's best stands in its own exam and stays as it is.

**What would be new with one of ours at the table is a cheat:** somebody who plays badly until the council opens, and then strikes. No attacker of ours does that, and building one is a job of its own. There are paper figures (`SITS_ALONE.md`, part 4, on `claude/mixed-pots-1`), bb/100 that a perfect cheat takes from one of ours, told and rightly so:

| | Today's best, told | A told | B told | Today's best as it is |
| --- | ---: | ---: | ---: | ---: |
| An evening under one name | +8.3 | +17.0 | +1.7 | +4.1 |
| A new name every 17 hands | +3.9 | +7.2 | +0.7 | +3.9 |

They are an upper bound: at the table a live cheat got about half of what the paper says. **Nobody has struck one of ours alone among strong strangers yet,** where the word gives up its shield. That is the gap for the owner to know of before his line.

## What it costs

| Part | Core hours, one bot | Two bots |
| --- | ---: | ---: |
| mixed | 133.9 | 145.6 |
| strong | 50.1 | 58.5 |
| weak | 37.5 | 50.1 |
| looks at itself | 3.0 | 3.2 |
| **all** | **225** | **257** |

The seconds a hand were measured on a free machine with the real files (below), with a tenth on top. A machine that is slower by a quarter still ends inside five hours at 18 machines.

## Trade-offs (the owner's four safeguards)

1. **Errors at the mixed tables** are larger than a small gain needs. A true gain of 3 is often missed. Nothing false gets through more often. Cost to play: none.
2. **`big-tree` left out of the five strong ones.** If the word costs something against our own kin alone, only the mixed tables show it. Expected cost below 0.2 bb/100: untold, the council never opened against it in the practice.
3. **Told less untold instead of told less today's best at five weak ones.** It leans on the braver exam's figures, played on other cards. Both errors are in the sum, so nothing is hidden.
4. **No second count of the ruler (`check-direct`)** as in the braver exam: the same ruler with the same thinking is judged there. The comparison with plain chips stays.
5. **A move that differs is played on 20 times** at tables with weak ones, 50 times in the braver exam. In the practice more than half of the hours at five weak ones went into these play-outs. With 20 a hand there takes 0.6 of the time, and its error grows by at most a fifth. The mean stays the same. Cost to play: none.
6. **Not measured, so over the line of 2 bb/100 by the rule on unknown costs: the cheat.** That is why a pass isn't an adoption.

**The free check before:** the lab's page for all five weak kinds, and `told_real.sh` on the real file if the manager wants it first. **Coverage:** three weak kinds, two mixtures, four strong files, one attacker. **Review:** not asked for, nothing is paid.

## Files, and what has to be delivered

| File | Machines of 18, one bot | Two bots |
| --- | --- | --- |
| the outside bot's (`bot`) | 1 to 5 | 1 to 4 |
| `second` | 5 to 9 | 4 to 8 |
| `small` | 9 to 13 | 8 to 12 |
| `big-tree` | 13 to 15 | 12 to 15 |
| `five` alone, with its mend | 16 to 18 | 16 to 18 |

A machine that goes on with its neighbour's share needs that one's files too, or it leaves those parts.


- **`five` and its mend** lie on every machine that played the braver exam. The table above says who needs what else, by number. **The numbers are free to give out:** let the machines that hold a stranger from the braver exam take the numbers that need it.
- `small` 0.4 GB, `second` in its small form 0.42 GB, `big-tree` 1 GB. The outside bot's file (4.2 GB) needs no delivery: the machine makes it itself in about 50 minutes (`docs/research/runs/outside_bot/small/get.sh`).
- A machine without a file plays what it can, says what waits, and the same start line goes on when the file has come.

## On the day

With `J=docs/research/runs/exam/told`, from the repository's root:

1. The braver exam's rows are all there and its page is read.
2. `python3 $J/told.py choose A B` (or one of them). It changes `settings.json` and nothing else.
3. `python3 -m pytest tools/exam/tests/test_told.py`, then commit and push. **From here on no rule, limit or size changes.**
4. `python3 $J/told.py machines 18` shows who needs which file, `python3 $J/told.py start 18` prints the one text for all machines. Each gets its number and nothing else.
5. Each machine builds, checks its files, plays detached and pushes its rows unread every 20 minutes. The same line goes on after a stop. Who is through early takes its neighbour's share from the end.
6. `python3 $J/told.py collect BRANCH BRANCH ...` says what is missing, with the command that plays it.
7. When it says `nothing is missing`: commit `rows/`, then once `python3 $J/told.py read > $J/RESULTS.md`.

## Tried here

Everything on 30 December 2026, on one machine with 4 cores that holds all the real files, on practice seeds.

- **The kit in miniature, 05:59 to 07:10 UTC:** two pretended machines, both bots, the real files, 2 sessions of 40 hands a part, a local repository in place of GitHub. All 66 parts were played and pushed, both headlines came (`TOLD EXAM, PRACTICE, MACHINE 1 OF 2: ALL ITS ROWS ARE THERE`), and both went on with the other one's share. `collect` said `nothing is missing`, and the page came out whole for both bots. On so few hands it says that the exam says nothing, as it must.
- **Who played twice:** sessions that both machines had played were the same in both, and so were the two parts that are played again on purpose.
- **A crash:** machine 1 was killed hard, its folder and checkout deleted. The same line took back the 13 parts that it had pushed, played none of them again and went on. One of the two branches was an old one: it was joined as history alone, without force.
- **One bot or two:** A's rows are the same to the last digit with B beside it and without (a mixed table, five weak ones, five strangers).
- **fcpa6 met one and the same bot** in his 40 hands.
- **The counted way itself,** in a copy with both bots chosen by hand and no bot files on the machine: machine 17 of 18 built its engine, let its parts wait, played no hand and pushed the headline that says so.
- **The old tables are the old tables:** main's engine and this one gave the same rows to the last digit on the real files (five `formula`, five `small`), and the engine's tests pin it on small games (`cargo test --release -p exam --test forks`, 46 passed).
- **The ruler at mixed tables,** a bot that is bad for certain or merely another one, a million hands a table, no council: the ruler and the plain chips were 0.63 ± 0.72 bb/100 apart at `check-bad` and 1.41 ± 0.66 at `check-mixed`. That second one is 2.1 errors, so 1.6 million fresh hands were played at the same table: 0.06 ± 0.54 apart. `check-strong` was not played whole; the braver exam's rehearsals cover strong tables.
- **The reader** (`tools/exam/tests/test_told.py`, 36 tests): a made-up win passes, a made-up tie doesn't, each broken limit is named and refuses a clear win, a missing row or another engine leaves the page without a verdict, two bots are read as if each sat alone, `choose` reads the verdict out of made-up rows of the braver exam and refuses who didn't pass, and every number of machines plays every session once.
- **Not tried:** a counted hand, of course, and a real night on 18 machines. The outside bot's file wasn't made anew, it lay here.
