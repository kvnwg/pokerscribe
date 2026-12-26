# The next exam: `five` with today's council and `D`'s thinking, the whole bot at once

**Status, 26 December 2026, 23:35 UTC: `five` is here, all four open lines are decided, and two machines practise with it now ([below](#the-practice-on-the-real-five)).** The kit refuses every counted hand until they agree to the last digit. The plan and the kit have been tried on lab files, and the reviewer's second look says that the program holds and may read the exam ([below](#the-review-five-faults-all-mended)). $0, sixteen free machines, about 10 to 12 hours. Nobody has opened a row of any exam for this page. **Agreed as a plan with the sizes below (the manager, 17:04 UTC). It starts only by the manager's word.**

**Like you're five.** We have a new book (`five`). We have a helper that watches weak players (the council). And we have a bot that thinks for itself when a hand gets big (`D`). Put together that could be our best player ever. This exam asks whether all of it together really beats today's best bot, and whether every part pulls its weight.

**Three things to know first:**

1. **With `D`'s sizes it wouldn't work.** Even a clearly better bot would get its yes only 10 times in 100. With the sizes below it is about 61.
2. **All in one go is right,** but the page asks three questions, and all three need a yes. So bad thinking can't hide behind a good book.
3. **The fixed file R+ needs no rows here.** What is needed comes from the rented exam's page: 0 hours.

## The manager's questions

| Question | Answer |
| --- | --- |
| **Can the reading against R+ come from the rented exam?** | **Yes, 0 hours here.** That exam plays `five` with the council and R+ on the same cards. This page takes that figure and adds what the thinking adds. Rows of its own would cost about an hour on 16 machines (estimated), and R+ would have to be brought to all of them |
| **One go, or step by step?** | **One go, three questions from the same rows** (next section) |
| **The same rules, limits and sizes as `D`'s?** | **Rules and limits: yes, all of them.** Sizes: `D`'s don't work here. No size is smaller, most are larger (below) |
| **Card tables for each file** | **One folder for both:** `five` gets 200 groups on each street after all, `big-tree`'s own tables (the manager, 16:55 UTC). The kit holds them against their sha256s, and the engine refuses a file with somebody else's. If a later file gets finer cards: the kit can build such tables, and a lab file of 300 / 20 / 10 groups played at one table with one of 10 without a fault |
| **Memory on a 15 GB machine** | **No problem.** Lab: 3.3 GB at the most, with a file of 300 / 20 / 10 groups and one of 10 / 10 / 10 at one table. The real small forms are about 1 GB each (`big-tree` 0.99 GB; `five` estimated) |
| **Seconds a move** | On the real file I count with `D`'s own times: 0.33 s a hand at strong tables, 0.41 to 0.49 at weak ones. More card groups changed nothing that I could measure: 0.12 to 0.18 s a hand of thinking with 300 on the flop, 0.16 to 0.20 with 10 |

## What is asked

**Whole bot:** `five` + today's council + `D`'s thinking + `tiny-first`, and `five`'s own mend for big raises if it is there in time. **Against:** today's best at that moment, on `big-tree`: with `D`, with `C`, or without thinking. All three are in the rows, so nobody has to wait for `D`'s last page.

| | Question | Yes if | From |
| --- | --- | --- | --- |
| **1** | Is the file good by itself? | `five` with the council is adopted in the rented exam, `five` alone breaks no limit there, and BR6 finds no hole in `five`'s own tree | The rented exam |
| **2** | Is the thinking good on this file? | The bot beats the same bot without its thinking clearly, and breaks none of `D`'s limits: weak kinds, strong files in both seatings, R+, both attackers | These rows |
| **3** | Does the whole beat today's best? | A clear win over today's best (2.5 errors in test 1 and again in test 2), and the limits hold against it **and** against `big-tree` with the council and without thinking, so that they can't creep | These rows, `D`'s and the rented exam's |

**Why not only question 3?** A far better file could carry thinking that does harm. On made-up rows that happens, and question 2 stops it. **Why not only 1 and 2?** Because thinking may bring less on a better file: there is less left to repair. Then both steps say yes, and the whole is still no better than `D` on `big-tree`. Only question 3 sees that.

**The limits are `D`'s:** 2 at each weak kind, 0.75 among strong files in both seatings, fcpa6 at most 5 more than from the plain file, wide-T at most 20 more than from R+. Errors included, as always.

**One is tighter than `D`'s (the manager, 17:24 UTC): wide-T may also win at most 20 more than from the same bot without its thinking.** `five` reads tiny bets and R+ doesn't, so `five` stands about 50 under R+ against wide-T before anybody thinks. Without the second line the thinking could have given him about 70 and still passed. It should cost a good bot nothing: `C`'s thinking took about 17 from him.

## How the whole is measured

The two bots stand on different files. Played against each other's score directly, luck would drown everything. So the lead is a sum of three pieces, each measured where it is calmest:

    the new file against today's best file, nothing on either        the rented exam: 4.5 million hands a table and test, or more
    + what council and thinking add to the new file                  these rows, move by move
    - what council and thinking add to today's best file             D's rows, and fresh ones here in the same seats on the same cards

**New: the council's own part is measured in both exams, and each counts half at the weak tables.** At the strong tables the council hardly ever moves. Move by move that is known almost without luck (0.13 big blinds a hand), so there all of it comes from these rows. At the weak tables both ways are about equally exact, and they are independent. This costs nothing and does more than any number of hands:

| Where the council's part comes from (file +1.0 / +0.6, sizes below) | Gets its yes |
| --- | --- |
| All from the rented rows, as I had it before | 26 in 100 |
| All from these rows | 47 in 100 |
| **Half and half at the weak tables, all from here at the strong ones** | **61 in 100** |

The halves are written down now, before any row. The average is the same in all three.

## The sizes, and the chances

`python3 new_file_sizes.py`, 3,000 made-up exams a cell. The noise is that of `D`'s own 1,569 counted sessions so far (only the spread was taken, **never an average**). It is about 1.4 times what `D`'s sizes were counted with. Leads: strong files / weak tables. Thinking is taken to add 2.5 / 0.5 on both files.

| Hands a table and test: new bot strong / weak / other seating; fresh ones of today's best | Hours, 16 machines | File +1.0 / +0.6 (the lab's promise) | +0.8 / +0.6 | +1.4 / +0.8 | +1.0 / +0.6, but thinking adds 1.0 less to it | No better, or worse | Today's best is `C` | Today's best doesn't think |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `D`'s sizes: 75,000 / 100,000 / 50,000; none | 5.1 | **10** | 4 | 37 | 0 | 0 | 60 | 68 |
| 150,000 / 150,000 / 25,000; 100,000 / 50,000 | 7.7 | 45 | 21 | 80 | 0 | 0 | 84 | 89 |
| **200,000 / 150,000 / 50,000; 150,000 / 100,000 (in the settings)** | **10.3** | **61** | 35 | 85 | 0 | 0 | 86 | 91 |
| 250,000 / 200,000 / 50,000; 200,000 / 100,000 | 12.1 | 74 | 46 | 93 | 0 | 0 | 93 | 96 |

- **A no here isn't a no for good.** If the file is only +0.8 better, two exams in three end with "no clear win" though the bot is better. Then it stays the second best, and nothing is broken.
- **Why it is so hard against `D`:** both bots think, so all that is left to see is the file's lead of about 1, through the noise of two thinking bots.
- **The hours:** 10.3 with the times of `D`'s machines. The kit itself says 12.0, because it rounds every time up. With 20 machines it says 9.7, with 24 it says 8.2 (`EXAM=FIVE python3 kit/kit.py machines 24`).
- **If neither `D` nor `C` passes before the start,** the fresh rows of today's best can go (`"hands"` to 0): 7.3 hours, 84 in 100.
- `tiny` and the attackers are as in `D`'s exam.

## What is empty, by name

| In `kit/settings-FIVE.json` | Who fills it | When |
| --- | --- | --- |
| `files.five.sha256`: `five`'s small form | **In, 23:32 UTC:** 8853ca44..., 749,941,327 bytes, unlocked and checked here | |
| `files.five.made from`: the sha256 of the full file that the small form was made from | **In, 22:45 UTC:** 836d6567... (`one-tree-817750000.bps`, `../fourth/new_file.json`, written by the training's own kit) | The page looks for it among the files that sat in the rented exam |
| `candidate`: it says `D` | **Settled: `D`.** It passed its last page at 22:03 UTC and is our best bot since 22:44 UTC | |
| `patch` and `files.patch.sha256`: `five`'s own mend for big raises | **Decided: `null` for both bots** (the manager, 23:28 UTC). The mend is still being learned, and the exam doesn't wait for it. The short test "with the patch" follows as for `D` (`WITH_PATCH.md`) | |
| `against` | **In: `D`,** which passed its last page. A commit of its own | |
| `rented`: the page and the raw rows | The rented exam | The same |
| `br6 in its own tree` | The rented exam's extra job | The same |
| `tries before`, `hole finder`, `somebody who fools the notes`, `cut and the attackers` | As in `D`'s exam | The same |

**Seeds:** deals 1,319,913 to 1,319,940, weak players 1,316,729 and 1,316,730. Registered as "exam-five-thinking". Nothing of them has been played.

**The engine is today's main.** `D`'s rows come from the older one, so both have to be the same bot: see the trial.

## How it is read

Once: `EXAM=FIVE python3 kit/new_file.py read`. There is no first page and no look on the way.

**It says nothing** until every row is there and these lines are in: `against`, `rented`, `br6 in its own tree`, `tries before`. It also says nothing if
- `D`'s exam fails its own look at itself (if its known bad bot won there, its rows mean nothing here either);
- the rented exam played another `five` or another `big-tree` than the ones whose small forms sit here (sha256);
- the rented raw rows and the rented page don't agree, figure by figure.

**Its first line says "BUT NOT TO BE ADOPTED YET"** after three yeses, as long as nobody has looked for hidden holes in this very bot, nobody has tried to fool its notes, or `five` has no mend of its own for very big raises. These don't hold up the reading, because a bot that fails needn't be looked at.

If all three questions say yes, it still isn't adopted by itself: **who becomes the best bot is the owner's decision,** and somebody must have tried to fool the notes of this very bot (the test that `D` passed, on `five`).

## What it could cost us (quality safeguard 1)

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| **Holes that only thinking opens.** BR6 can't play against a thinking bot | **Unknown** | The hole finder, 5 hours on one machine, on `five` with `D`. Nobody has been asked yet |
| Without the mend for big raises in the exam, if it comes too late | Nothing for the comparison, both bots go without | The short test afterwards |
| The rented rows and `D`'s are played without the mend for big raises. If both bots carry it here, a part of what it adds isn't counted, or is counted for one bot only | About 0.1: on `big-tree` it was worth between -0.02 and +0.25 at these tables (`../../council/FROZEN_BIG_RAISES.md`). The page says so | The mend's own checks |
| `D`'s rows count again here, and `D` may have become today's best with their help | It makes today's best look a little too good. So it can only cost a yes | |
| A true loss of up to about 1 at one weak kind can pass | That much there | The limit of 2 with the error in it |

**What each part meets:** strong files with four other ways of betting or sorting cards, one of them somebody else's bot; three kinds of weak players, new ones every 300 hands; two attackers with bets off the menu. No real people, and nobody who knows this bot's thinking.

## The review: five faults, all mended

claude/exam-thinker-review-1 read `kit/new_file.py` on 26 December (2d8ac832c, 17:21 UTC). **The arithmetic holds:** seats, signs, errors, nothing counted twice. What was wrong is what the page didn't ask. No row existed, and nothing that the machines play has changed. **The mends are commit 26b9ea666. The reviewer's second look: it holds** (5d93b881c, 18:04 UTC; 2,250 more made-up exams, and none of the 500 bots that were no better than `D` got a yes). If `kit/new_file.py` or the reading parts of `kit/kit.py` change again before the exam is read, the new commit is named here and looked at first.

| | Fault | Now |
| --- | --- | --- |
| **1** | A `five` that breaks a limit when it stands alone still got its yes. The rented exam refuses it | Question 1 asks for it. The page names every limit that is broken or not settled |
| **2** | wide-T's limit had no teeth: `five` stands about 50 under R+ | The same 20 against the same bot without its thinking too. **And if both bots carry the mend for big raises, it is the mended one:** that mend alone takes about 134 from wide-T, which would have hidden far more |
| **3** | `D`'s exam may have failed its own look at itself, and nobody would have noticed | No verdict then |
| **4** | Nobody checked that the rented `five` and this small form are the same file | The full files' sha256s have to be among those that sat there. `big-tree`'s stands already in the settings |
| **5** | Lines that this page promises were missing: hole finder, tries before, the people who bet the least, the commit | All on the page. Without the hole finder a yes says "not to be adopted yet" |

**Checked:** a test for each, which fails on the program as it was. The file cards that the rented exam's own reader prints, made up and real ones of 24 and 25 December, are understood as they are meant. 144 made-up pages of `C`'s and `D`'s exams come out the same, byte for byte.

## The trial, on lab files ($0)

- **Every kind of part was played** (60 sessions, 15 parts, both files, 16:00 to 16:37 UTC): no odd hand, and what was played twice came out the same.
- **A file with 300 flop groups** (made here for this, main's trainer) sat at a table with one of 10: 4 sessions with `D`, no odd hand.
- **Planning and trial found three mistakes before the real file could:** `D`'s sizes, the way the council's part was measured, and a line that Python 3.11 can't read.
- **Main's engine is the same bot as the one `D`'s machines play with:** 16 sessions of four parts (five of `big-tree`'s stand-in, the formula players, the other seating, fcpa6) came out the same to the last digit. So `D`'s rows can count here.
- **Both bots share a little luck on the same cards** (0.07 to 0.32 in the thinking, 0.6 in the council's own part at the weak table; 1,200 hands each). The chances above don't count it, so they are a little too low.
- **The rented exam's page and raw rows are read as they will come:** tried on a whole made-up exam from that branch (e3e231c6b), printed by its own reader.
- **Not tried: the real `five`.** Before it is closed, two machines play 12 sessions of every kind on it and have to agree to the last digit. That takes about half an hour.

## The practice on the real `five`

12 sessions of every kind, on seeds that never count, by two machines from one commit. Both have to say the same to the last digit. Only times, spread and agreement are taken from it.

```text
C=c931057dc; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/five-practice $C && cd ~/five-practice
mkdir -p ~/thinker-exam/cards ~/five-practice-rows && ln -sfn ~/thinker-exam/cards ~/five-practice-rows/cards && export EXAM=FIVE PRACTICE=1 SMALL=12 W=~/five-practice-rows
K=docs/research/runs/exam/thinker/kit/kit.sh
PART="formula-1 amateur-1 learned-1 fcpa6 wide-t check-bad check-weak tiny" bash $K        # needs five at ~/bots/five/strategy.bps. About 40 minutes and the building
PART="big-tree-1 alone-big-tree-1 best-big-tree-1 best-formula-1" bash $K                  # needs five and big-tree. About 30 minutes
```

The rows are packed unread into `docs/research/runs/exam/thinker/kit/rows-practice-FIVE/` there. Copy that folder into the machine's own checkout, commit it on its own branch and push.

| Machine | First line | Second line |
| --- | --- | --- |
| claude/exam-thinker-1 | Runs | It has no `big-tree`. With its key it plays this too |
| claude/exam-thinker-review-1 | Wanted | Wanted |

## What has to happen, in order

1. About 19:00 UTC: `D`'s first page. `five` comes out of its training, and its small form is made and checked.
2. Two machines practise with it, about half an hour. The four empty lines go in. The headline "READY" names one commit.
3. Done: claude/exam-thinker-review-1 has read `kit/new_file.py`, twice.
4. Sixteen machines play from one commit of main, after this kit has been merged there: `EXAM=FIVE MACHINE=n/16 bash docs/research/runs/exam/thinker/kit/kit.sh`. They needn't wait for the rented exam. If `five` fails there, stop them.
5. `D`'s last page, the rented page, BR6 in `five`'s tree, the fooled notes and the hole finder on this bot.
6. One reading.

| File | What |
| --- | --- |
| `kit/settings-FIVE.json` | The bot, sizes, limits, seeds, and the list of what is open |
| `kit/kit.py`, `kit/kit.sh` | They play, as in `D`'s exam |
| `kit/new_file.py` | The page with the three questions |
| `new_file_sizes.py` | The chances |
| `RENTED_FIVE.md` | Why the rented exam needed three steps |
| `../../../../../tools/exam/tests/test_thinker_new_file.py` | The rule on made-up rows |
