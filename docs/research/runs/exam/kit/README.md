# The next exam's kit: name the candidate, and it plays by itself to the end

## Like you're five

An exam asks: is the new bot better than the old one? Until now somebody had to build each exam for a day. This is the box with everything in it. You write down who the new bot is and press start. Seventeen borrowed computers then play in four rounds. After every round one of them, the collector,
puts all cards on a pile, looks by itself and tells the others only one thing: which tables may stop and who plays what next. It never says who is ahead, and it can't. Nobody has to wake up in between.

**Status: in progress, 1 January 2027. The places with an @ are filled in at the end.** $0. It is for the exam after the pieces' exam ([`../pieces/`](../pieces)), which it doesn't touch. Its rule is the pieces' exam's, its rounds are [`../next_program/`](../next_program)'s.

## 1. From a name to the first hand

On one machine that has the files, in a tree of the newest commit. About @HOUR@

1. **Fill in `settings.json`:** the exam's name; the candidate's name and its one line of words (`WORD=VALUE` with blanks between, as in tonight's kit); under `leads` what it is expected to win more at the strong tables and at each weak kind, from its own tests; `files` and `cards` if it opens a new one; `tries before`.
   `python3 kit.py open` says what is still missing, `kit.py names` prints both bots as the engine gets them.
2. **Build and try:** `(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks --example whole_clock)`, then `python3 kit.py try`: a few practice hands at every kind of table, both bots word for word. It prints no figure.
3. **Close:** `python3 kit.py close`. It checks every name, sizes the tables and prints the hours and the chance of a pass. Without a good try on this engine it refuses.
4. **One commit** with the settings, and a push.
5. **One line for the machines' list** ([`../../queue/`](../../queue/README.md)): `python3 kit.py line COMMIT BRANCH BRANCH ..` prints it, with all machines' own branches in the order of their numbers. `WHERE="bot=1,2 second=3,4"` in front says who has which stranger's file; without it the kit finds out by itself in the
   first minutes.

Afterwards, once: `python3 kit.py last BRANCH BRANCH ..` is the page with the verdict. Before the exam is over and every row is on a branch it refuses.

**Left open on purpose:** the name, the candidate, its leads, and `close`. Everything else stands. A table without a lead (`null`) keeps the hands of tonight's plan and is read once at the end, like every question without a lead.

### If a base is new

`base` has a name and words like the candidate. If tonight's candidate becomes the best bot, its line of words goes into the base, and the next candidate's line is that line with its own words added. Two things belong to the old base and have to be said anew, and the kit refuses to close before:

- `attackers`: for the three limits on attackers, `known` is the way from the base to whoever he is held against. For a base that won an exam, add that exam's figure of the same attacker (`[bb/100, one standard error]`) to the second and the third list. The first stays empty.
- `attackers of`: the same text as `base`. It says that somebody has done this.

After an exam its seeds go into `seeds spent`, and `judging` gets new ones from `docs/research/seeds.json`. The kit refuses seeds that have dealt an exam.

## 2. How a night goes

| | Who | What |
| --- | --- | --- |
| Round 1 | every machine | its share of the first quarter, which everybody works out from the settings alone. Nobody waits for a word |
| The split | the collector | when every piece of round 1 is on a branch: errors and seconds, never a mean. The hours are split anew, **and this lies on its branch before anybody looks at a win** |
| Look 1 | the collector | the words of `tools/exam/looks.py`, what each table still has to play, and who plays what |
| Rounds 2 to 4 | every machine | the same again. A table that nobody needs any more isn't played |
| The end | every machine | the exam's looks at itself and the crossed seats, whole. Then `ALL ITS ROWS ARE THERE` |

**The pieces.** Every table is cut into pieces of four sessions or a multiple, one for each core, about 7 minutes long (15 where a program opens many files). The cuts lie on one grid that doesn't depend on any look, so a piece that somebody has played ahead fits whatever the collector says. Every piece is pushed as soon as
it is played, unread.

**What a machine does next,** in this order: its own share of the round; the share of a machine that is gone (nothing heard for 45 minutes); ahead, what is needed whatever the next look says (the hands of the limits, the attackers, the crossed seats, the looks at itself); then it helps whoever owes the most, from his end. It says what
it takes before it plays it, and of two that took the same piece one lets go.

**What the collector says** is one small file, `rows/NAME/state.json` on its own branch, beside two pages for people: `noise.md` (errors and seconds) and `words.md` (settled yes, settled no, go on). Each headline carries the words: `LOOK 2 OF 4: strong tables go on; weak tables settled yes; no limit refuses`.

**Nobody can read a figure before the end.** The collector's program has no line that prints, and its small file holds no mean. A test lets it read the same luck with the candidate far ahead and far behind: after round 1 it says the same to the letter.

**If something breaks:**

| What | What happens |
| --- | --- |
| A machine stops, or its container is lost | the same line goes on. What it pushed is fetched and not played again |
| A machine never comes back | after 45 minutes the others take its pieces |
| The collector stops | the same line goes on. If nobody has done its work for 20 minutes, the next living number does it. It works from the same rows, so it says the same |
| A piece crashes | once more on the same machine, last; then on another. After four crashes, or if nobody has the file, every machine stops and says which table |
| A row can't be right (another engine or file, a bot that did something else than it said, a session that came out different twice) | the collector stops the exam and says which table. No verdict |
| A push doesn't go through | nothing stops; the next one takes it along |

## 3. The rule: nothing is changed

Two win questions (four strong tables, three weak kinds), each in two tests on fresh cards, 2.5 errors, in up to four looks; "the three strangers alone" 2 errors in each test, read once; nine limits and three limits on attackers, **read once**, at the end of their hands. A test reads 400 made-up exams with tonight's rule and with this
one: the same passes and the same refusals. The names, the commands, the ruler, the checks and the crossed seats are tonight's program itself; a test holds the commands of three lines against tonight's, letter for letter.

Reading the limits in four looks stays locked (`../next_program/README.md`): `"the owner's yes to looks at limits"` is empty, and only a file with his words opens it.

## 4. Where I chose, because the order couldn't be kept to the letter

- **"One machine is the collector."** It is one, named in the settings (`collector`). But one lost container would end the night, so the next number steps in after 20 minutes of silence. Two that speak at once say the same.
- **"They play ahead, and after that help a machine that is behind."** One thing comes before playing ahead: the pieces of a machine that is gone, because the whole round waits for them.
- **A look asks for 110 sessions, and the pieces end at 112.** The looks read exactly the sessions that the plan names. The last few lie there and are only in the last column of the last page. The attackers and everything that isn't sized ends exactly with the plan.
- **The first round is sized with old noise,** because nobody measures a new line of words within the hour: the noise and seconds are those of tonight's three kinds of lines (the council changes, the thinking changes, both). The look at the noise after round 1 puts it right, within the same hours.
- **If a limit refuses early, the tables stop, but the crossed seats and the looks at itself are still played whole** (about 110 core hours): without them the page may not say anything.

## 5. What it costs in quality, and what it doesn't

| Choice | What it can cost | How we would see it |
| --- | --- | --- |
| Four looks instead of one | nothing in false passes (`../next_program`, 100,000 draws); 2% more hands at most | `tools/exam/tests/test_looks.py` |
| Hands are sized for half of the expected lead | a candidate with less than that is often not seen: with a quarter of it it passes 1 time in 4 (200 made-up exams) | `kit.py close` prints the chances before the first hand |
| A lead that somebody names too large | too few hands, so a good bot may not pass. Never a false pass: the bars don't move | the same print; `null` keeps tonight's hands |
| Rounds | the machines wait for each other: about 2% of the time (section 6) | `rehearsal.py` |

No bet size, no thinking time and no bar is changed for speed.

## 6. How long it takes

`rehearsal.py` plays an exam in pretended time: the kit's own programs say who plays what, only the hands are made up. For tonight's candidate with its expected leads (1, 21, 4 and 11 bb/100) and 270 core hours for the tables, 17 machines, five made-up exams a line. **Estimated, from the measured seconds of a hand:**

| The candidate truly has | Hours from the start line to the last page | Machines waited | Core hours played | Rounds |
| --- | ---: | ---: | ---: | --- |
| nothing anywhere | 5.5 (4.9 to 6.8) | 2% | 330 | 2, 2, 4, 2, 2 |
| a quarter of its leads | 6.7 (6.6 to 6.8) | 2% | 407 | always 4 |
| half of its leads | 6.6 (6.5 to 6.7) | 2% | 397 | always 4 |
| all of its leads | 6.4 (6.2 to 6.5) | 2% | 386 | always 4 |
| half, and the collector is lost after 2.5 hours and another machine after 3 | 7.1 (7.0 to 7.2) | 1% | 400 | always 4 |
| half, on 10 machines | 10.8 (10.5 to 10.9) | 1% | 397 | always 4 |

The 25 minutes for the build are in it, and the 20 and 45 minutes until somebody is missed. Of the core hours about 110 are the crossed seats and the looks at itself and 26 the attackers, which stay as in tonight's plan. The collector needs about three minutes a round. **A good candidate goes through all four rounds,** because the limits are read once, at the end of their hands. What is settled early saves hours only for a bot that is clearly no better.

## 7. The tries

**With made-up files, a made-up engine and a bare repository on one disk,** three pretended machines with a home and a checkout each (`kit_lab.py`). What runs is the kit itself. All of it passed, and it runs with every check of a pull request:

| Try | What happened |
| --- | --- |
| A candidate that is settled after round 1, and two machines that each lack a stranger's file | one look, then only the attackers, the crossed seats and the checks; the page says passes. The split lay on a branch before the first look |
| A candidate that is never settled, and machine 3 is lost with everything on it in round 2 | four looks; the other two play its pieces to the end |
| The collector is stopped in the middle and comes back in an empty container | the same split, the same exam. What it had pushed isn't played again |
| The collector never comes back | machine 2 speaks from then on. The same split |
| A counted exam through the real queue: the line of `kit.py line`, a job before it and one after | all three jobs are there on all three machines |
| A table that crashes everywhere | every machine stops and names it. Once it is mended, the same line plays to the end |
| A bot that says something else than it plays | the collector stops the exam, no verdict |

**Two faults that only these tries showed:** the queue leaves the name of its own folder in the environment when it asks a kit for its `look`, and the kit looked there (it listens to `KIT_W` now); and a session that was played twice took the seconds of whoever pushed first, so two collectors could split the hours a little differently.

@FAULTS@

@REAL@

## 8. Files

| File | What |
| --- | --- |
| `settings.json` | who plays whom, files, tables, ruler, limits, seeds. Once closed, the design too |
| `kit.py` | the steps before, a machine's night, the last page |
| `collector.py` | joins a round's rows and says what goes on. Prints nothing |
| `play.sh` | start, `look`, `stop`: the one line of the list |
| `rehearsal.py` | hours and waiting in pretended time |
| `tools/exam/tests/test_next_kit.py`, `kit_lab.py`, `fake_forks.py` | the tests, the three pretended machines, the made-up engine |
| `rows/NAME/` | on the machines' own branches: rows, lists, the collector's word. Never read before the end |
