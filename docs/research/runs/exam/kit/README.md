# The next exam's kit: name the candidate, and it plays by itself to the end

## Like you're five

An exam asks: is the new bot better than the old one? Until now somebody had to build each exam for a day. This is the box with everything in it. You write down who the new bot is and press start. Seventeen borrowed computers first play a practice, about an hour. It shows two things: that everything runs, and how bumpy
the luck is with this very bot. From that the box works out how many hands are needed so that a bot that is just as good as the old one isn't thrown out by bad luck. If that can't be done, it says so and stops. Otherwise the real exam begins, in four rounds. After every round one computer, the collector, puts all cards on
a pile, looks by itself and tells the others only one thing: which tables may stop and who plays what next. It never says who is ahead, and it can't.

**Status: ready since 1 January 2027, 20:20 UTC, with the candidate, its leads and its try. Nothing is open. What starts it is one line on the machines' list (section 1, 5). No counted hand was played.** $0. Its rule is that of the pieces' exam ([`../pieces/PLAN.md`](../pieces/PLAN.md)), its rounds are [`../next_program/`](../next_program)'s. Nothing in those folders is changed.

**What is new since that exam was read** (1 January 2027: a bot that won clearly was refused, because one attacker's part was too small, and nobody had noticed before): the practice comes first, `fcpa6` plays at least 100,000 hands, and the exam doesn't close if a candidate that is exactly as good as the base would be
refused more than 15 times in 100 by one limit, or 25 times by any.

## 1. From a name to the start

On one machine that has the files, in a tree of the newest commit. **On a machine with the files and a built engine that is a quarter of an hour,** nearly all of it the try (13.5 minutes, measured on 4 cores). For `everything` steps 1 to 4 are done. A try counts for one engine and these two bots: after a change of either it has to be done again.

1. **Fill in `settings.json`:** the exam's name; the candidate's name and its one line of words (`WORD=VALUE` with blanks between, as in the pieces' exam); under `leads` what it is expected to win more at the strong tables and at each weak kind, from its own tests; `files` and `cards` if it opens a new one; `tries before`. If it plays a page of its own before the flop, `book=page` stands among its words and `page` under `files`, with its
   place and its sha256 (no `cards`). If it reads our own file otherwise than the base, `reads` says how, in the engine's words.
   `python3 kit.py open` says what is still missing, `kit.py names` prints both bots as the engine gets them.
2. **Build and try:** `(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks --example whole_clock)`, then `python3 kit.py try`: a few practice hands at seven parts, both bots word for word. It shows that the engine knows every word, and it prints no figure.
   (`try all` plays a few hands at every part on this one machine. The night's own practice does that too, on all machines.)
   **A machine that lacks some of the files** may try with others of the same kind in their place: `STAND_INS=FILE`, a small list with `at`, `sha256` and `cards` for each. Nobody stands in for our own file or its mend. Who stood in is written down with the try, and `ready-to-go` says so: then the practice is the first
   to meet the real files, before any counted hand.
3. **`python3 kit.py ready-to-go`** checks every name, file and seed, and says what the exam will cost if the noise is what the settings expect. Without a good try on this engine it refuses.
4. **One commit** with the settings, and a push.
5. **One line for the machines' list** ([`../../queue/`](../../queue/README.md)): `python3 kit.py line COMMIT BRANCH BRANCH ..` prints it, with all machines' own branches in the order of their numbers. `WHERE="bot=1,2 second=3,4"` in front says who has which stranger's file; without it the kit finds out by itself in the
   first minutes.

**The line for `everything`,** printed by that command on 1 January 2027, 20:23 UTC. Numbers and branches are those of the list's machines, taken from the headlines of their own finished jobs, and so is who has which file: a machine stands under `bot` or `small` if it has finished a job with that very file, and all 17 have
finished one with `second`. 42 of 42 parts are dealt, each to a machine that has its files.

```
exam-everything | 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 | b9ab61f6b27c6f9b82c6644608aafa5aa63ace49 | MACHINE={N}/17 COMMIT={COMMIT} BRANCHES=claude/exam-four-1~~claude/shared-tree-1~~claude/cheaper-safety-1~~claude/next-tree-lines-2~~claude/big-pots-1~~claude/exam-thinker-lines-6~~claude/one-bot-lines-amateur~~claude/better-reading-1~~claude/exam-thinker-review-1~~claude/quick-bot-1~~claude/search-road-lines-1~~claude/search-road-lines-2~~claude/week-bot-1~~claude/anchored-1~~claude/shared-tree-lines-2~~claude/shared-tree-lines-4~~claude/search-road-1 WHERE=bot=1,2,10,15,16,17~~small=4,5,6,7,8,11,12,13 kit docs/research/runs/exam/kit/play.sh
```

**If fcpa6 is read before the start and wins more from the candidate** ([`ATTACKER.md`](../../lean_on_several/ATTACKER.md)): the 165,680 hands that he gets are enough up to about +1.4 bb/100, by that page's own two examples (**estimated**). Over that, up to its bar of +2.4, `sessions`, `fcpa6` goes up (+2: 11,000), and with it come
`ready-to-go`, one commit and this line with that commit: minutes, and no new try.

Afterwards, once: `python3 kit.py last BRANCH BRANCH ..` is the page with the verdict. Before the exam is over and every row is on a branch it refuses. If the practice didn't close the exam, it says that and why.

**The candidate is filled in** (the manager, 1 January 2027, 17:35 UTC: "final, unless tonight's whole evenings refuse it"): `everything`, which is `next` with the words in `settings.json`. They are letter S of [`arms.txt`](../../lean_on_several/evenings/arms.txt), compared word for word with the program that plays its evenings. `lock=both` and a page
before the flop aren't in it. **Its leads are careful ones** (the manager, 1 January 2027, 20:09 UTC): 4 at the three strangers' tables and 2.5 among five of ours who think, which makes 3.6 over the four
strong tables, the one number the kit has for them; at the weak kinds 21.2, 8.4 and 10.7, what the pieces' exam measured for the form before it, whose council is the same. In whole evenings it won +4.96 ± 0.75 over that form at the four strong tables (the manager, same message).

**Left open on purpose:** nothing any more. A table without a lead (`null`) keeps the hands of the pieces' plan, or more if a limit needs them, and is read once at the end, like every question without a lead.

**What kinds of candidates fit:** new words for the thinking or the council, other files to ask or lean on, a page before the flop, our file read otherwise, another file of our own, or a whole name that somebody types into `bots`. A word that the pieces' exam didn't know stands in `new words` with its place. There already, for the next form:
`lock=` in the council; `book=`, `adviser-many=` (other files asked where three or more are in), `lean-lost=`, `lean-blank=`, `lean-least=`, `lean-ends=` and `lean-share=` in the thinking (`lean-known=` was known). The last three may come once for each round that they name, as in `lean-ends=hand:flop lean-ends=hand:turn lean-share=0.5:flop`.
`ready-to-go` refuses a word that the engine of the commit doesn't have at that very place.

**A page before the flop is its own bot's alone.** `book=` stands in the candidate's name and nowhere else: a test looks through every command, and the strangers, the weak players, the ruler, the prices and whoever attacks get the plain file. A machine without the page says `MISSING: page` and plays nothing.

### Another base

`base` has a name and words like the candidate. If a candidate becomes the best bot, its line of words goes into the base, and the next candidate's line is that line with its own words added. Two things belong to the old base and have to be said anew, and the kit refuses to go on before:

- `attackers`: for the three limits on attackers, `known` is the way from the base to whoever he is held against. For a base that won an exam, add that exam's figure of the same attacker (`[bb/100, one standard error]`) to the second and the third list. The first stays empty.
- `attackers of`: the same text as `base`. It says that somebody has done this.

Seeds: the kit refuses seeds that have dealt an exam (`seeds spent`, and the settings of every exam beside this folder). The ones in it are deals 1,323,481 to 1,323,520 and weak people 1,316,756 to 1,316,760. Until 1 January 2027 two other blocks stood here (1,323,401 to 1,323,440 and 1,316,746 to 1,316,755), which belong to
another test: **nothing was ever dealt from them by this kit,** neither counted hands nor practice.

## 2. The practice, and when it says no

**Every part of the exam is played on practice cards,** with practice people, by the same programs with the same words, on all machines: 42 parts, or 37 where only the thinking changes. The looks at itself `check-bad` and `check-mixed` are among them in their mended form (the pieces' exam's commit a125e87219). Each part is also **opened once with the counted seeds and
asked for no hand:** the engine refuses some things only there, and that is what stopped those two on the night before. Nobody sees a counted card.

**Each kind of table plays long enough to measure its noise** (24 sessions of 300 hands at the strong and the weak tables, 1,000 sessions of 20 for `fcpa6`, 12 for `wide-t`), always with this candidate's own words, the attackers included. Nothing is carried over from an older exam, with one exception that only makes the exam larger:
noise never counts for less than half of what the settings expect, because rare huge pots hold most of it and a practice may have seen none.

**Then the collector closes the exam.** For every limit it works out how often it would refuse a candidate that is exactly as good as the base, chooses the sizes that keep this at 15% for each and 25% for all together, for the fewest hours, and pushes a page with both numbers for every limit (`closing.md`) **before the first counted
hand.** An attacker's hands stand from then on, so his noise counts one error up. If it can't be done within 1,200 core hours, or not at all, its headline is `NOT CLOSED, AND NO COUNTED HAND IS PLAYED`, with the limit that asks for most and how many hands that would be, and every machine stops.

**What this costs,** for a candidate like the last one (its words, and leads of 1, 21, 4 and 11 bb/100), **estimated** from the noise and the seconds of its exam:

| An equal candidate may be refused, by one limit / by any | Core hours of the counted tables |
| --- | ---: |
| no such rule, 270 hours as before | 270 |
| 50% / 75% | 329 |
| 30% / 50% | 465 |
| 20% / 40% | 528 |
| 15% / 33% | 578 |
| **15% / 25%, which is the order** | **658** |

Where they go: `formula` 278 (its limit is -2 bb/100 and one of its hands is off by 3.4 blinds, so it takes 313,000 hands), `amateur` 162, `learned` 83, `fcpa6` 74 (166,000 hands), the strong tables 55, `wide-t` 6. The four limits "not two errors behind" refuse an equal candidate 2.3% of the time each, whatever is played: that is 9
of the 25. What the extra hands buy besides: the same candidate passes 98 times in 100 if its true lead is half of the expected one, and 97 times with a quarter of it.

**For `everything`,** with its four leads (3.6, 21, 8 and 11) and the noise of the last exam, `ready-to-go` says the same **658 core hours** (with 2.5 or 4 in the place of 3.6 too), and beside them 103 for the crossed seats, the looks at itself and the shown table, and 55 for the practice; an equal candidate is refused 24 times in 100 at most, 9 of them by
`formula`. It is the same because what an equal candidate takes decides the sizes here, and not the leads. What can still move it is the noise: `everything` plays more moves otherwise than the last candidate did, so its own may be higher. The practice measures it, and 1,200 is the end.

`fcpa6` gets more than the 100,000 hands of the order here because his hands are cheap: every hand of his lets the weak tables play fewer. 100,000 is his floor. If he was asked about the candidate before the exam ([`ATTACKER.md`](../../lean_on_several/ATTACKER.md)) and that page wants more hands for him, they
go into `settings.json` before the start: `sessions`, `fcpa6`, hands divided by 20. The closing may give him more, never less.

## 3. How a night goes

| | Who | What |
| --- | --- | --- |
| The practice | every machine | its share of all parts on practice cards, and every part opened with the counted seeds |
| The closing | the collector | sizes, chances, hours. Or: not closed, and the night is over |
| Round 1 | every machine | its share of the first quarter |
| The split | the collector | when every piece of round 1 is on a branch: errors and seconds, never a mean. The hours are split anew, **and this lies on its branch before anybody looks at a win** |
| Look 1 | the collector | the words of `tools/exam/looks.py`, what each table still has to play, and who plays what |
| Rounds 2 to 4 | every machine | the same again. A table that nobody needs any more isn't played |
| The end | every machine | the exam's looks at itself and the crossed seats, whole. Then `ALL ITS ROWS ARE THERE` |

**The pieces.** Every table is cut into pieces of four sessions or a multiple, one for each core, at least 10 minutes long (25 where a program opens many files). The cuts lie on one grid that doesn't depend on any look, so a piece that somebody has played ahead fits whatever the collector says. Every piece is pushed as soon as
it is played, unread.

**Slow machines** stand in the settings under `speed` (8 and 15 two thirds as fast, 16 half): they get less to do, and whoever is through helps the one who needs longest.

**What a machine does next,** in this order: its own share of the round; the share of a machine that is gone (nothing heard for 45 minutes); ahead, what is needed whatever the next look says (the hands of the limits, the attackers, the crossed seats, the looks at itself); then it helps whoever owes the most, from his end. It says what
it takes before it plays it, and of two that took the same piece one lets go.

**What the collector says** is one small file, `rows/NAME/state.json` on its own branch, beside pages for people: `closing.md` (in `rows/NAME-first/`), `noise.md` (errors and seconds) and `words.md` (settled yes, settled no, go on). Each headline carries the words: `LOOK 2 OF 4: strong tables go on; weak tables settled yes; no
limit refuses`. Where the machines had played far ahead it says two or more at once, `LOOKS 3 TO 4 OF 4`: each was read by its own rows, one after the other.

**Nobody can read a figure before the end.** The collector's program has no line that prints, and its small file holds no mean. A test lets it read the same luck with the candidate far ahead and far behind: in the practice and after round 1 it says the same to the letter.

**If something breaks:**

| What | What happens |
| --- | --- |
| A part can't be played, or not opened with the counted seeds | the practice stops with its name, and no counted hand was played. Mended and committed anew it is another exam's engine, so the practice begins again |
| A machine stops, or its container is lost | the same line goes on. What it pushed is fetched and not played again |
| A machine never comes back | after 45 minutes the others take its pieces |
| The collector stops | the same line goes on. If nobody has done its work for 20 minutes, the next living number does it. It works from the same rows, so it says the same |
| A piece crashes | once more on the same machine, last; then on another. After four crashes, or if nobody has the file, every machine stops and says which table |
| A row can't be right (another engine or file, a bot that did something else than it said, a session that came out different twice) | the collector stops the exam and says which table. No verdict |
| A push doesn't go through | nothing stops; the next one takes it along |

## 4. The rule: nothing is changed

Two win questions (four strong tables, three weak kinds), each in two tests on fresh cards, 2.5 errors, in up to four looks; "the three strangers alone" 2 errors in each test, read once; nine limits and three limits on attackers, **read once**, at the end of their hands. Every limit is the pieces' exam's. What the new order changes is
only how many hands stand behind them. A test reads 400 made-up exams with that exam's rule and with this one: the same passes and the same refusals. The names, the commands, the ruler, the checks and the crossed seats are that exam's program itself; a test holds the commands of three lines against it, letter for letter.

Reading the limits in four looks stays locked (`../next_program/README.md`): `"the owner's yes to looks at limits"` is empty, and only a file with his words opens it.

### Shown, and no limit hangs on it

`second-thinks`: the candidate against the base in our chair, among five of the stranger `second` who think on every street as our own bot does, without a council and without leaning. Why: what a bot wins by expecting that the others play like our books it wins from bots that play from a file, and on the river somebody who thinks gave almost
nothing of it ([`../../lean_on_several/FREE.md`](../../lean_on_several/FREE.md)). The last page shows this table beside the one where `second` plays from its file, under that heading. It gets as many evenings as an error of 0.5 bb/100 asks for, by the noise of the practice, within 60 core hours (about 68,000 hands and 28 core hours for a candidate like the last
one, estimated). It is in no question, in no limit and in no look; a test holds that. Its rows have to be there and right before the page is read, like those of the crossed seats.

## 5. Where I chose, because the order couldn't be kept to the letter

- **"`close` works out … from noise measured with this candidate's own words."** That takes about 55 core hours, more than half a day on one machine. So it isn't a step before the start but the first hour of the night, on all machines, and the collector does the closing. Nobody has to come back for it.
- **"`try` really plays every part."** So does the practice, for the same reason. `try` itself is seven parts, so that a typing error doesn't wait for seventeen machines; `try all` is every part on one machine.
- **"Inside the hours."** The pieces' plan allows 270 core hours, and no such exam would close with that. The hours may grow for an equal candidate alone, up to 1,200 (`level`, one number, mine). Every other question stays under the 270, or takes the hands that are there anyway.
- **"All together over 25."** The chances are joined as if the limits had nothing to do with each other. Limits that share a table refuse together more often, so the true figure is a little lower. That is the safe side.
- **After round 1 the noise is measured once more,** with far more hands, and the sizes follow, within the same hours. If a table turns out louder than the 1,200 hours can pay for, the page says by how much the chance has grown. The attackers' hands don't move.
- **"One machine is the collector."** It is one, named in the settings (`collector`). But one lost container would end the night, so the next number steps in after 20 minutes of silence. Two that speak at once say the same.
- **The try with stand-ins** (section 1). This machine lacks five of the real files. A try on a machine that has all of them would say a little more, but would have to wait for one.
- **"They play ahead, and after that help a machine that is behind."** One thing comes before playing ahead: the pieces of a machine that is gone, because the whole round waits for them.
- **A look asks for 110 sessions, and the pieces end at 112.** The looks read exactly the sessions that the plan names. The last few lie there and are only in the last column of the last page. The attackers and everything that isn't sized ends exactly with the plan.
- **If a limit refuses early, the tables stop, but the crossed seats and the looks at itself are still played whole** (about 100 core hours, the shown table among them): without them the page may not say anything.

## 6. What it costs in quality, and what it doesn't

| Choice | What it can cost | How we would see it |
| --- | --- | --- |
| Four looks instead of one | nothing in false passes (`../next_program`, 100,000 draws); 2% more hands at most | `tools/exam/tests/test_looks.py` |
| Hands are sized for half of the expected lead, within 270 hours | a candidate with less at the strong tables is often not seen there | `closing.md` prints the chances before the first hand |
| A lead that somebody names too large | too few hands, so a good bot may not pass. Never a false pass: the bars don't move | the same print; `null` keeps the plan's hands |
| A practice that saw no huge pot | an equal candidate is refused more often than the page says | the look at the noise after round 1, except for the attackers, who count one error up |
| Rounds | the machines wait for each other: about 2% of the time (section 7) | `rehearsal.py` |

No bet size, no thinking time and no bar is changed for speed.

## 7. How long it takes

`rehearsal.py` plays a night in pretended time: the kit's own programs say who plays what, only the hands are made up. Candidate and leads as in section 2, 17 machines, five made-up exams a line. **Estimated, from the noise and the seconds that its exam showed:**

| The candidate | Truly has | First counted hand, hours after the start line | Last page | Machines waited | Core hours played | Rounds |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| thinks and counts otherwise (like the last one) | nothing anywhere | 1.3 | 12.7 (9.9 to 15.9) | 2% | 810 | 4, 2, 4, 2, 4 |
| | half of its leads | 1.3 | 14.2 (12.7 to 15.9) | 2% | 909 | always 4 |
| | all of its leads | 1.3 | 14.2 (12.7 to 15.9) | 2% | 909 | always 4 |
| | half, and the collector is lost after 5 hours and another machine after 6 | 1.3 | 15.3 (13.7 to 17.2) | 2% | 914 | always 4 |
| | half, on 10 machines | 1.9 | 23.6 (21.2 to 26.3) | 1% | 909 | always 4 |
| **`everything`**, 17 machines of which 8 and 15 are two thirds as fast and 16 half | half of its leads (4, 21, 8 and 11; with 3.6 in the place of 4 the sizes are the same) | 1.4 | **15.2 (13.8 to 16.9)** | 2% | 909 | always 4 |
| | all of its leads | 1.4 | 15.2 (13.8 to 16.9) | 2% | 909 | always 4 |
| changes the council alone | half of its leads | 1.3 | 12.4 (11.1 to 14.0) | 2% | 789 | always 4 |
| changes the thinking alone | half of its leads | 1.5 | 17.0 (16.4 to 18.4) | 1% | 1,094 | always 4 |

The nights differ because a practice of 24 sessions measures the noise only roughly, and the exam is sized with what it saw. For the last line there is no measured exam of this kind yet: its noise is the older practice's, which was high.

The 25 minutes for the build are in it, and the 20 and 45 minutes until somebody is missed. Of the core hours about 55 are the practice, 75 the crossed seats and the looks at itself, 28 the table that is only shown and 80 the attackers. The collector needs about three minutes a round. **A good candidate goes through all four rounds,** because the limits are read
once, at the end of their hands. What is settled early saves hours only for a bot that is clearly no better.

## 8. The tries

**With made-up files, a made-up engine and a bare repository on one disk,** three pretended machines with a home and a checkout each (`kit_lab.py`). What runs is the kit itself, with both halves of the night. All of it passed, and it runs with every check of a pull request:

| Try | What happened |
| --- | --- |
| A candidate that is settled after round 1, and two machines that each lack a stranger's file | practice, closing, one look, then only the attackers, the crossed seats and the checks; the page says passes. Closing and split each lay on a branch before what follows them |
| A candidate that is never settled, and machine 3 is lost with everything on it in round 2 | four looks; the other two play its pieces to the end |
| One kind of table is so loud that an equal candidate can't be kept in | `NOT CLOSED`, no counted hand on any branch, and the page says which limit wants how many hands |
| A part that runs on practice cards and is refused with the counted seeds, as on the night before | the practice stops and names it. No counted hand |
| The collector is stopped in the middle and comes back in an empty container | the same split, the same exam. What it had pushed isn't played again |
| The collector never comes back | machine 2 speaks from then on. The same split |
| A counted exam through the real queue: the line of `kit.py line`, a job before it and one after | all three jobs are there on all three machines |
| A table that crashes everywhere | every machine stops and names it. Once it is mended, the same line plays to the end |
| A bot that says something else than it plays | the collector stops the exam, no verdict |

**Two faults that only these tries showed:** the queue leaves the name of its own folder in the environment when it asks a kit for its `look`, and the kit looked there (it listens to `KIT_W` now); and a session that was played twice took the seconds of whoever pushed first, so two collectors could split the hours a little differently.

**Faults put in on purpose:** 69 of them, one at a time, in copies of the kit: a limit turned round, a machine that forgets what it has pushed, an exam that isn't fair and goes on all the same, a crash that is counted as played. Every one of them is noticed by a test now. 15 weren't at first and got tests of their own. Once the tries found
a real one: a piece that ended while a machine was packing its rows stood in its list without its row. And once a test cried wolf: it took `again-bot-2` for `bot-2` and said that a piece had been played twice.

**With real files,** on practice cards, on one machine of 4 cores; no figure was printed or read:

| Try | What happened |
| --- | --- |
| `everything`, word for word, at the seven parts of `try` | all ran, 13.5 minutes. Others of the same kind stood in for `second` and the four files it leans on, because this machine doesn't have those |
| An earlier guess at the candidate, with `lock=both`, a real page before the flop and `lean-least=` for one round, at every part, each opened with the counted seeds and asked for no hand | 14 parts ran; then the final candidate was named, and I stopped it |
| `everything` at every part, in the same way | **all 42 parts ran,** each opened with the counted seeds and asked for no hand, 2 hours 10 minutes. The same stand-ins. The night's practice does it again on all machines, with the real files |

Those tries found two gaps that made-up files couldn't show: the kit didn't know `adviser-many=`, and it took `lean-least=` for one round alone as a mistake.

## 9. `fcpa6` calmer, not built

Asked for with the new order: cheap ways to a calmer figure with the same mean. From the rows of the pieces' exam, which are read (one of his hands is off by 4.8 blinds; measured unless it says estimated):

- **Dealing all-in boards out in full gains nothing.** He is priced already: before the flop and on the flop his figure has no noise at all, the turn has 2.5 blinds a hand and the river 4.2.
- **More play-outs for a price: about a quarter to a third fewer hands** (estimated). Each price is the mean of 100 pairs of play-outs, and those alone are about 2.2 blinds in each of the two bots, up to 40% of the noise's square. Pricing takes only 0.1 of his 1.42 seconds a hand, so 300 to 500 pairs cost 14 to 28% more time. Net gain:
  about 1.2 times, so 74 core hours would become about 60.
- **The third bot in his rows decides nothing** (the candidate without the files it leans on) and takes 0.44 of the 1.42 seconds. Asked on a fifth of the hands it would save a quarter of his time (estimated).
- **Half of his sessions say exactly zero,** and the loudest 50 of 1,000 hold 86% of the noise. Nobody can know beforehand which: I see no cheap way in that.

Together about 25 core hours of 780, an hour's work and a check that the mean stays. Not urgent: `formula` holds four times as many.

## 10. Files

| File | What |
| --- | --- |
| `settings.json` | who plays whom, files, tables, ruler, limits, seeds, the practice's sessions, the two chances (`level`) |
| `kit.py` | the two bots, the steps before, a machine's night, the last page |
| `collector.py` | joins a round's rows, closes the exam and says what goes on. Prints nothing |
| `play.sh` | start, `look`, `stop`: the one line of the list |
| `rehearsal.py` | hours and waiting in pretended time |
| `tools/exam/sizing.py` | the sizes, and the chance that an equal candidate is refused |
| `tools/exam/tests/test_next_kit.py`, `kit_lab.py`, `fake_forks.py` | the tests, the three pretended machines, the made-up engine |
| `rows/NAME-first/`, `rows/NAME/` | on the machines' own branches: the practice's and the exam's rows, lists, the collector's word. Never read before the end |
