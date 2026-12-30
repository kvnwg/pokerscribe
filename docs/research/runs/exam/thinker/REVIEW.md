# Review of the exam for a bot that thinks: confirmed, it may go to the owner as written. The counting is right, my seven points are in, and what is still open is named in the plan

**Status: the next exam's program stands first (27 December 2026, 16:15 UTC: it holds at e672ba8e0, nothing to mend). Under it the reader of `five`'s exam (26 December 2026, 18:05 UTC: it holds at 26b9ea666, all five faults are mended). Under it the five faults as I reported them at 17:25 UTC. Then the program that reads D's rows (16:24 UTC: one line, mended by the author in 7e641e3fc). Then D's kit, the reading and then the playing (14:15 UTC, done). Then the kit for C, the kit as it was first closed (08:40 UTC) after it, then the last look at the plan (05:30 UTC) after it. Under them, unchanged, the review of the third draft that it answers** (verdict there: go, with changes).

## The next exam's program (`e672ba8e0`), 27 December 2026, 16:15 UTC: it holds, nothing has to be mended before it starts

**In plain words: I read the whole program as a stranger and tried to break it. I found no error that could give a wrong yes or a wrong no.** The new way of counting says the same as plain chips and as the old way, also at the weak tables, where the exam's own check doesn't look. Three small remarks stand at the end; none of them holds the exam up.

**What I read:** `forks.rs` (two bots in one chair, a last card worked out whole), the arithmetic under it (`quality/rest.rs`, `truth.rs`), the example's words, `next_version.py`, `deal_next.py`, `next.sh`, and `kit.py` wherever `direct` changes it. The exam's engine and kit are unchanged up to 2a67849bf (15:31 UTC).

### Does the new count say the truth where it matters?

The guess can win only at the weak tables, but the exam's look at its new ruler (`check-direct`) sits among strong files. The author's tests hold whole rivers against plain chips at a strong table only. So I did it at the weak ones, with the exam's own words. **A bot that plays its last card almost at random, against the same bot without that fault.** The rule was written before the first deal (`review/next/plan.txt`): all within 3 errors.

| Five of, bb/100 | New way: whole rivers, one chair | Plain chips | Old way: one by one | New less chips | New less old |
| --- | ---: | ---: | ---: | ---: | ---: |
| `formula` | -14.8 ± 1.5 | -12.9 ± 2.6 | -15.8 ± 1.7 | -1.9 ± 2.9 | +1.0 ± 1.9 |
| `amateur` | -36.8 ± 1.9 | -31.1 ± 3.2 | -35.6 ± 2.4 | -5.7 ± 3.4 | -1.1 ± 2.6 |
| `learned` | -19.3 ± 0.9 | -16.9 ± 3.0 | -16.9 ± 1.8 | -2.4 ± 3.0 | -2.4 ± 1.9 |
| **All three** | **-23.6 ± 0.9** | **-20.3 ± 1.7** | **-22.8 ± 1.1** | **-3.3 ± 1.8** | **-0.8 ± 1.3** |

- **They agree,** at most 1.9 errors apart. 60,000 hands a table the new way, 180,000 the other two.
- **How fine this check is:** against the old way it would show a fault of about a sixth of the lead, against chips one of about a quarter. A smaller fault it can't see. The new way reads a little larger than chips at all three tables; the old way, which has nothing to do with the new arithmetic, does so at two of them, so I take that for luck.

### The 3% at `learned`: found, and harmless

`NEXT.md` leaves a mark open: at `learned` the new way said 46 ± 16 more than the old one on about 1,500, and the author suspected the sorting of bets into three sizes. **That is it.** On the same 80 tables (chips a table on the last card):

| Five of | Up to 12 sizes, not 3 | Every size | Asked 256 times, not 64 |
| --- | ---: | ---: | ---: |
| `learned` (1,545) | **-52 ± 11** | **-48 ± 10** | -3 ± 4 |
| `formula` (1,461) | +3 ± 3 | +2 ± 2 | -7 ± 5 |
| `amateur` (-1,795) | -7 ± 4 | -6 ± 3 | 0 ± 6 |

64 askings are enough, and three sizes are too few only at `learned`, by 3 in 100. Of a lead of 0.13 that is nothing. Leave it as it is.

### Can luck give a wrong yes, when a few big pots make most of the noise?

**No.** I drew the 12,192 real rivers of the guess's own test again and again, weighed as the exam weighs them, with the lead taken out (4,000 made-up tests each):

| Hands at each weak table | Error that the exam would name | How far it really spreads | Past 2.5 errors by luck, one test | Both tests |
| ---: | ---: | ---: | ---: | ---: |
| 100,000 | 0.035 | 0.035 to 0.036 | 4 to 6 in 1,000 | under 1 in 10,000 |
| **200,000, as planned** | **0.025** | **0.025** | **6 to 7 in 1,000** | **under 1 in 10,000** |
| 400,000 | 0.018 | 0.017 to 0.018 | 4 to 6 in 1,000 | under 1 in 10,000 |

(0.6 in 100 is what a well-behaved noise gives too.) If the guess is worth what its test said, it wins clearly at the weak tables in both tests nearly always, as the page says. This can't know of pots larger than any that those 180,000 hands had.

### What else I tried

| Tried | What came out |
| --- | --- |
| The author's tests | 37 in the engine and all of the kit's for this exam pass here. Two long ones are switched off on purpose; I didn't play them |
| All 21 choices the kit takes, dealt out | Every session once, every file on the machine that needs it, one seed for each part, whole rivers only where both bots share a chair |
| May one bot read what the other has solved? They share a searcher | No. The one with the guess solves in a memory of its own wherever the guess speaks |
| Last cards of three players, where the old noisy count stays | The guess doesn't act there, because the search needs two players. So all it does is counted the calm way |
| The rule on made-up figures with the real distances | The guess as tested passes. No gain, a loss of 2.6 at one weak table hidden behind +3 at the others, a loss among strong files, and 0.8 more to somebody alone among five of it: all refused |
| The constants | `OF_D`, `OF_FIVE`, `OF_MEND` and what the guess is worth are the figures of their pages |
| The weak players | New ones, 1,316,731 and 1,316,732; no exam before had them. No counted hand while the choice is open |
| The practice | 28 sessions, the same to the last digit on both machines |

### Three remarks, none of them urgent

1. **Say on the verdict's page that the new ruler was tried at the weak tables too** (the table above), because `check-direct` says nothing about them. `check-direct` itself is strong enough: it should see `D`'s lead with 7 errors or more.
2. **The page names the ten largest hands only for the other seating.** The guess wins or loses at the weak tables, where ten rivers of 60,000 hands hold 44 to 68% of the noise. The rows keep every hand, so `measured` could name that share there as well.
3. **A third file isn't a word this kit knows.** `next_version.py` has `five` and `big-tree` built in (`WAS`, `OF_FIVE`, `strong`, who lies where in `deal_five.py`). If the exam is played with the file after `five`, that is a change of the program: a short second look at the changed lines, and the practice once more. The counting itself needs none.

**What this exam can't say:** it counts with the same arithmetic as the guess's own test, on fresh cards and against fresh players. It confirms the guess, but not by another method. The first table above is the other method, for that arithmetic, not for the guess.

**With `five`'s own distance** in place of `D`'s (`next_sizes.py` still has `D`'s) the guess alone passes 99 times in 100 if it is worth what its test said and 91 if it is only as sure as that test: 1 and 2 more than the page says.

Programs and rows: [`review/next/`](review/next/). Seeds: my own block, 1,319,401 to 1,319,404, and the practice's weak players.

## The reader of `five`'s exam, second look (`new_file.py` at `26b9ea666`), 26 December 2026, 18:05 UTC: it holds, all five faults are mended

**In plain words: I tried to get a wrong "yes" out of it again and didn't. It may read the exam.** Nothing in `kit/` has changed between 26b9ea666 and the branch's tip (f93d6dcc1, 17:54 UTC). I tested with my own made-up exams and with pages that the rented exam's own reader printed (claude/exam-four-1 at e3e231c6b; its reader and plan are the same at e819b1992), not with the author's tests.

| Fault | What I tried now | What the page says |
| --- | --- | --- |
| **1. The file alone is refused** | Refused at the weak tables, among strong files, in the other seating, and by both attackers: four pages | Question 1 "NO" each time, with the limit that is broken. A good file whose card says "not yet" only because of BR6 still gets its yes |
| **2. wide-T's limit** | He wins 60 more by the thinking while `five` stands 50 under R+. With the mend for big raises on both bots: the mend takes 134 from him and the thinking gives 60 back | "don't adopt" both times. 10 back passes, as it should. The other way round, 60 that come from the mend and not from the thinking, are refused against R+ |
| **3. D's look at itself** | D's known bad bot wins | "No verdict", and it says why |
| **4. The same file** | Another `five`, another `big-tree`, and nobody has written down which full file it was | It stops, all three times. The sha256 written down for `big-tree`'s full file is the one in `../next/file.json` |
| **5. The missing lines** | Without the hole finder, with a bad answer from it, without the test of the fooled notes, without the mend for big raises, without the tries before | "BUT NOT TO BE ADOPTED YET" with the reason, or no verdict (the tries). The tries, both commits and the people who bet the least stand on the page |

**The extra rule that the author added is right.** Where both bots carry the mend for big raises, an attacker has to be held against the file with that mend, or the mend's 134 would hide what the thinking gives away.

**Nothing else has moved.** The cases of my first look: what was refused is still refused, and what was good still gets its three yeses. 2,250 more made-up exams: the spread is 0.95 to 1.06 times the error that the page gives, no figure leans to one side, and the new limit refused none of the bots that it shouldn't. None of the 500 bots that were no better than `D` got a yes. 200 made-up pages of `C` and one of `D` are the same letter for letter before and after. The kit's own tests pass.

**What it can't see, and says so itself:** the rented rows and D's were played without the mend for big raises (up to about 0.25 off), and hidden holes of this very bot.

**Also read, because D's rows go through it: `gather.py`** (287236a20). By reading only, I haven't run it, because no row of D is to be opened. It holds: a copy counts once, two archives of one name are both kept, and `kit.py` then stops if a session was played twice and came out different, or if the rows are of two commits. What is missing it names. The folder is empty at 7e641e3fc, as the program wants it.

## The reader of `five`'s exam (`new_file.py` at `a049662c5`), 26 December 2026, 17:25 UTC: five faults, two of them can give a yes

**In plain words: the arithmetic is right. What is wrong is what the page doesn't ask.** The sum of the three pieces, its signs, its seats and its errors hold. But the page says "yes" to a file that the rented exam refuses, and one attacker's limit has lost its teeth. No row exists, so all five can be mended before the start. None of them changes what the machines play, except that the settings get one line more (fault 4).

### The two that can give a yes

**1. A file that is refused when it stands alone still gets "The file by itself: yes".** The rented exam's plan says (`../fourth/PLAN.md`, "The best bot changes only if"): the file with the council is adopted **and the file alone breaks no limit**. `judged` looks only at the first half. I printed the rented exam's page with its own reader from its own made-up exam, for a file that alone loses 2.5 at the weak tables and with the council wins. The page of `five` then says:

> 1. The file by itself (the rented exam): **yes**
> - five: "don't adopt" in its own exam

and at the top "passes: adopted on the owner's word". `FIVE.md` has the same gap in its table (question 1). The verdict "adopt" can't be asked of the file alone, because its card always waits for BR6 and says "not yet". What can be asked is the line "Fails: nothing." on its card.

**2. wide-T's limit has no teeth here.** It says: at most 20 more than from R+. `five` and `big-tree` take a tiny first bet for a check, R+ doesn't, and that alone is worth 57.9 ± 3.3 against wide-T (`../fourth/PLAN.md`, "wide-T"). So `five` will stand about 50 to 57 **under** R+, and the thinking may give wide-T that much more and still pass. In a made-up exam wide-T wins 60 more from the thinking bot than from plain `five`, and the page says "passes". In D's exam this isn't so: there R+ is held against `big-tree` with the old reading on both sides (+1.2 ± 4.2), so D's thinking has about 19 to give, not 70. "The limits, unchanged" isn't true for this one.
**The mend:** the same 20 also against plain `five` itself, as fcpa6's 5 already is. The rows for it are there (`figs["wide-t"]`), it costs no hand. It tightens the rule, so it needs the manager's word before the first row.

### The three that are read past in silence

**3. D's exam may have failed its own look at itself.** Its rows are a third of the sum. If its known bad bot had won there, D's own page would say "the exam says nothing". `old_rows` keeps only what is missing or odd, so `five`'s page goes on and says "passes" (tried).

**4. Nobody checks that it is the same `five`.** The rented exam plays the full file, these machines its small form, and both are only called "five". A page and rows of another training under that name would be read. The rented raw rows hold the full file's sha256 (`exam-sources.json`). So: write that sha256 into the settings beside the small form's, as a line of its own before the first hand, and let the reader look for it in the raw rows.

**5. Lines that `FIVE.md` promises and the page doesn't miss.** "Once, when every row and every line is there", but only three lines are asked for (`against`, `rented`, BR6).
- Without the hole finder's line the first line of the page is a plain "passes: adopted on the owner's word". For this bot nobody has been asked yet.
- `tries before` is never printed, filled or not.
- The people who bet the least (`tiny`) are played, about 5 hours of one machine, and never printed, whole or not.
- The commit that the rows were played from isn't named, as it is on D's page.

### The mend for 1 to 3, tried

A few lines in `new_file.py`. With them the first and the second case say "don't adopt", the third says "No verdict", and a good bot still passes (also with wide-T at +10).

```python
# card(), after `end = ...`
    broke = re.search(r"^Fails: (.+?)\. ", body[:end.start()] if end else body, re.M)
    out["breaks no limit"] = bool(broke) and broke[1] == "nothing"
# judged()
    good = both["verdict"].startswith("adopt") and file_alone["breaks no limit"] and hole is True
    if K.too_much(cfg, "wide-t", figs["wide-t"]):       # before `whole, bare = ...`
        said, own = said if said == "the exam says nothing" else "don't adopt", [f"wide-t: he wins {figs['wide-t']} more than from the plain new file, the limit is {cfg['limits']['wide-t']:g}, error included", *own]
# old_rows(), instead of its return
        cfg_ = {**cfg, "against": "council"}
        figs, wrong, _ = K.measured(cfg_, got, all_)
        said, why = K.verdict(cfg_, figs)[:2] if not wrong else ("", [])
        return cfg, got, all_, wrong or why[:1] * (said == "the exam says nothing")
```

The made-up page in `test_thinker_new_file.py` has no line "Fails: nothing." and needs one then.

### What was asked, and what holds

| Question | Answer |
| --- | --- |
| **A wrong seat or sign?** | None found. In 13,200 made-up exams of mine with known answers every figure (strong, weak, strangers, the other seating, one table by itself; against D, against C, against nobody) lands on the true value. On the real raw rows of the exam of 25 December the single sessions give the same figure and error as the sums, in both seatings, and the few sessions are the first ones of the many |
| **A row counted twice?** | No. D's rows and the fresh ones are other deals (1,319,791 to 1,319,818 and 1,319,913 to 1,319,940), the pieces that are played again are left out, and D's "copies" goes to `five`'s table `big-tree`, once |
| **An error too small where rows share hands?** | No. The true spread over the error that the page gives is 0.98 to 1.03 everywhere, with shared luck between the two bots and between the council's sessions and the files' |
| **A yes that a file no better could get?** | By luck: 1 in 6,000 exams in which the whole bot is no better than D (the rule itself allows about 1 in 13,000 for each, so 1 is no surprise). By what isn't asked: faults 1 and 2 |
| **Rows it reads past?** | Faults 3 to 5. It does refuse: a missing or surplus session here or in D's exam, a missing part, an odd hand, two files under one name, another `big-tree` in D's rows, a rented page that doesn't fit its raw rows. A part that nobody knows (`best-alone-bot-1`) is passed over without a word, which does no harm |

### Two small things

- **If the mend for big raises comes in** (`"patch": "everybody"`), D's rows are of a bot without it and the fresh ones of a bot with it, and the reader takes their average as today's best. It is small, and `FIVE.md` names it for the rented rows only.
- **Seeds:** `FIVE.md` says that 1,319,913 to 1,319,940 are registered as "exam-five-thinking". They aren't in `docs/research/seeds.json`, neither on main nor on that branch (17:20 UTC).

**Not looked at:** the sizes and chances (`new_file_sizes.py`), the parts of `kit.py` that play (only the names and seats they use), and any real row of D or C.

## The program that reads D's rows (`03d5eeadb`), 26 December 2026, 16:30 UTC: one line to mend before a row is opened

**In plain words: no bad bot gets through, but D could be refused for something that never happened.** The new look back at the first page is right and closes a hole that I had missed. It reads that page against the wrong bot, though, if `C` has passed in between.

### The fault

The first page is read against the bot without search (`"against": "council"`). If `C` then passes, the last page is read against `C`, and the look back (`refused_before`, `kit.py` line 697) uses the same word: it reads the first page's rows **against `C`** too. So the last page can say "the first page refused it for good, and that stays" about a page that said "ready to adopt".

I played it on 800 made-up exams, both pages, whose tables differ much from each other. In 151 of them the last page against `C` says so and the first page had refused nothing. In 23 of these nothing else speaks against D, and its yes becomes a no for this alone. One of them: "the outside bot: -1.89 ± 0.06 against today's best" stands there as the first page's reason, and that page never held D against `C`.

It is a mistake to the safe side: it can only take a yes away. But the rule says "a bot that failed for good in step 1 stays refused", and that bot didn't fail in step 1.

### The mend

One line, in `refused_before`: look back the way the first page was read.

```python
    few = without_ours({**cfg, "against": "council"})
```

With it, on the first 200 of the same exams: the sentence never comes without a first page that really refused, everybody whom the first page refused stays refused (73 of 73, against either bot), and no page against the bot without search changes. **Only the last page against `C` is touched,** so D's first page can be read with `03d5eeadb` as it is. The better way is still to mend it first and name the new commit, so that nobody changes the reader after a look at D.

If the stricter way is what is wanted (D must not be far behind `C` on the first page's rows either), that is a new limit. Then it has to be written down now as one, and the sentence on the page has to say what it is.

### What I checked beside it

| Question | Answer |
| --- | --- |
| Does the new reader ever turn a no into a yes? | No: 0 of 1,600 last pages (800 exams, against either bot) |
| Is the first page's word the same as with the closed kit `b0fd914f9`? | Yes, 800 of 800 |
| Can a bot that failed for good on the first page still pass the last one? | No, 0 of 309. With the closed kit's reader 50 of 498 passes were such bots. **I had said that this doesn't happen; the author is right and I was wrong.** In my 600 exams of 14:15 UTC every strong table had the same true strength, so our own two strangers could never make up for the outside bot |
| Is C's page still the same, letter for letter, as from its own kit `0a654b59c`? | Yes, 400 of 400 |
| Do `f1c0cded5` and `03d5eeadb` write the same pages of D? | Yes, 480 of 480 (first and last, against either bot, some with a part missing). The parts that only the exam of `five` has don't come into D's |
| The lines that came in later | Three commits of one line each (`ccf03bfa8` 14:15, `bace37d9d` 14:49, `2f9601660` 14:56 UTC), and the page names them. The settings' mark is the one the machines play with (c9565dae...) |
| The five sentences | Put right. I read them on a made-up page |

**Not looked at:** the exam of `five` (`new_file.py`, `settings-FIVE.json`), which isn't closed yet, and the test with fooled notes (`runs/one_bot`), which isn't mine.

The hole finder's line for D is still empty. The river is played and the gain among copies nearly; the turn comes after it. Nothing of it is read before all three are there.

## D's kit, the reading (`b0fd914f9`), 26 December 2026, 14:15 UTC: done, nothing in it lets a bad bot through

**The rows may be opened, once three lines are written and pushed (below).** In plain words: whoever sits beside D can't change D's word, no limit is missing, no part can be missing without the page saying so. What I found is about the order of the steps and about five sentences on the page that will be wrong. None of it touches a figure, and all of it can be put right while the machines play, in the copy that reads.

### What to write down before the first row of D is opened

1. **Whom D has to beat when its page is read in two steps.** This is the one real gap. C hasn't passed yet: its last page waits for our own two strangers, and so does D's. So C's last page will most likely be read *between* D's first page and D's last one. Then the word in `"against"` changes after rows of D have been opened, and everybody has seen by then how D stands against both.
   That is harmless if C's page alone decides it, and if that is written down now:
   - **First page: `"against": "council"`,** because C hasn't passed.
   - **C's last page is read before D's last page.** If it says "passes", D's last page is read with `"against": "C"`, whatever D's first page looked like. If it doesn't, with `"council"`.
   - **This order can't refuse D wrongly.** Every limit against the bot without search and against R+ holds as well when C is the one to beat. I played it on 600 made-up exams with bots near the limits, both pages, both answers. Read first with `"council"`, "failed for good" came 255 times, and not one of them passed on the last page, with either word. Read first with `"C"`, 146 exams said "failed for good" and then passed against the bot without search. So `"C"` on the first page, before C has passed, could throw D out for a limit that never held.
2. **That line is a commit of its own, pushed before anybody reads,** and the page's head names it. The page always says "that was written down before any row was opened", whether it was so or not; the program can't know it, the history can. The same for the gate's own test (`"second's own test"`). Both lines only in the copy that reads, never on a machine that plays.
3. **`"tries before"` is still empty.** Read today, the page would say "This bot's first try", and `D.md` promises that C's sitting is named there.

### Sentences on the page that will be wrong (no figure is)

| Where | What is wrong | Better |
| --- | --- | --- |
| "fcpa6, more than from today's best" | If C is today's best, he is still counted from the bot without search (as the rule says). The page then gives two different figures for what looks like one thing: in my made-up page -2.93 in the table and -1.96 "than from `C`" below it | "more than from our file without search" |
| "What is known about today's best over the fixed file" | It is known about the bot without search, not about C | "about the bot without search" |
| "That was written down before any row was opened" | On the last page it isn't so any more, if C passes in between | "It follows from C's page alone", and the commit |
| The gate's bot: "it passes too, and is the better one" | D's own line has "BUT NOT TO BE ADOPTED YET" until somebody has tried to fool the notes. The gate's bot needs that test for itself (`D.md` says so, the page doesn't) | Add "its own test against somebody who fools the notes is still to come" |
| "This bot's first try" | See 3 above | |

### The rule, checked

| | Answer | How I looked |
| --- | --- | --- |
| **Switches off: is C's page the same?** | **Yes, letter for letter** | 800 made-up exams of C with rows of my own (passes, refusals, "says nothing", broken rows), page of the closed kit 0a654b59c against this one: 0 differ |
| **Can the gate turn a no into a yes?** | **No** | 800 made-up exams of D with the gate's bot, good ones and bad ones, then the same rows with that column cut out: D's word was the same every time. The gate's bot took D's place only when its own test said yes, D had passed, and it had won clearly over D in both tests. In the first page it isn't shown at all |
| **Is a part missing or counted twice?** | **No** | Every part taken away, one session taken away, one too many, `odd` set, another file for each stranger, the repeat on another machine changed: "No verdict" each time. Only `tiny` may be missing; it decides nothing, and the page says that it is missing |
| **D against whom?** | **No limit is missing, the signs are right** | At every table and in both seatings against today's best, the bot without search and R+, for the gate's bot against D too. Where one strong file sits alone, the figure is what *he* wins more, so there the upper end counts, and it does. What is known over R+ is added to the bot without search and not to C, which is right |
| **Do the sizes follow the rule as written?** | **Yes** | My own simulation of the rule at 75,000 / 100,000 / 50,000 with the measured noise, 20,000 exams a line: next table |

| Truly over today's best (strong / weak) | 1 / 0 | 1 / -0.5 | 0.5 / 0.5 | 1.9 / -0.5 | 0 / 0 | 3 / -2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `D.md`: of 100 pass | 96 | 84 | 23 | 87 | 0 | 0 |
| Mine | 95.5 | 84.3 | 21.6 | 87.0 | 0 | 0 |
| Mine, the attackers counted, who win no more from it than from the file | 92.9 | 82.2 | 21.1 | 84.6 | 0 | 0 |

wide-T's new size does what it was made for: 97.5 of 100 harmless bots get by both attackers with 80,000 hands, 85.8 with 40,000.

**The shared prices (the author's question 3): the list is complete.** A price depends on the deal, the moves so far, who may hold another hand, the weights of those seats and the two mixes for every hand. All of them are compared, exactly and not by rounding. The rest is the same for all bots of a deal. The list is emptied before each deal, and attackers are left out, rightly.

**The gate and the attackers:** an attacker has no notes, and a council that weighs by notes isn't asked about somebody without them (`both.rs`, `Read::new`). So for him the gate's bot *is* D. For the same reason the hole finder's rows of D count for it too.

**One thing D's yes won't say.** Since 13:48 UTC our best bot answers very big raises by a file of its own, and no bot in this exam has it. The page says so. The two haven't been played together, so the short look at the pair that `D.md` promises comes before D is made the best bot, not after.

**What I didn't look at:** the patch's own code (it is off) and the whole test run of the engine, which the author runs. The kit's 42 tests pass here.

## D's kit, the playing (`b0fd914f9`), 26 December 2026, 13:55 UTC: nothing stops it, the machines may start

I read the kit at 4d2150f96, then the last difference up to b0fd914f9, and played both. **Nothing in what the machines play would make the hands worthless.** The reading stands in the section above.

| What the machines play | What I found |
| --- | --- |
| **Who does what** | The start block's own words (`16` machines, `LATE="2=0.4 13=0.5 15=0.6 16=0.6"`, `FETCH=0`): every session of all 30 parts exactly once, all end between 6.32 and 6.35 hours. The outside bot's parts fall on machines 1, 2 and 3, which have its file. What is played twice for the check falls on two different machines (3 and 16) |
| **Seeds** | Deals 1,319,791 to 1,319,818, one for each part, players 1,316,727 and 728, people 1,317,857: registered on main, used by nothing before |
| **Names of the bots** | The council on `big-tree`, D, D with the gate, C, the file under a second name, and `cut`. All on the same file, reading and council. D's and C's words are letter for letter those of the hole finder's plan and of C's exam. The patch is in none |
| **Sizes** | 75,000 / 100,000 (`amateur` 200,000) / 50,000, fcpa6 100,000, wide-T 80,000: as `D.md` says, by the rules written before |
| **The engine** | Unchanged since 4d2150f96, and it plays as the one of C's exam: next table |
| **The gate beside D** | It changes no figure of D's: D alone and D beside all others gave the same digits at five tables, and so did the gate's bot |
| **Memory** | All six bots at one table: 1.4 GB of their own and the file's 0.8 |

**The engine, played.** The kit's own commands on `big-tree`, cards of my own block, sessions of 300 hands (the attackers' of 20). Compared is everything but the clocks: chips, every way of averaging, forks, `odd`, and the list of single hands. "Each alone" means that nobody sits beside the bot, so nothing is shared.

| Table | Sessions | Engine of C's exam against D's | Each alone against all together | `odd` |
| --- | ---: | --- | --- | ---: |
| `formula` | 4 | Same digits | Same digits, all five bots | 0 |
| `amateur` | 4 | Same digits | Same digits, D and the gate's bot | 0 |
| `learned` | 4 | Same digits | Same digits, D and the gate's bot | 0 |
| People who bet the least | 2 | Same digits | Same digits, all four bots | 0 |
| Five copies | 2 | Same digits | Same digits, D and the gate's bot | 0 |
| One copy among five of the bot | 2 | Same digits | Same digits, all five bots | 0 |
| fcpa6, wide-T | 4 and 4 | Same digits | Same digits, D | 0 |

The gate's bot really plays otherwise where it should (in all 4 sessions at `amateur` and `learned`, in 3 of 4 at `formula`) and nowhere else (copies: never). This table matters because the engine changed in 128 files since C's kit, not only in the four that the headline names; the rest came from main.

**Two things to do right on the machines:**

1. **They stay on b0fd914f9 to the end,** late ones and the strangers' parts too. Each row carries its commit. A machine that has pulled a later one, even with nothing but `"against"` filled in, writes the new commit, and then the page says "No verdict" to everything. `"against"` and `"second's own test"` belong into the copy that reads.
2. **No word left over from the dry run.** `PRACTICE`, `SMALL`, `LEFT_OUT`, `SHARE`, `PART`, `BIN` or `SETTINGS` still set in the same shell would play something else. `unset PRACTICE SMALL LEFT_OUT SHARE PART BIN SETTINGS T` as the block's first line costs nothing and changes no commit.

**Not played by me:** the outside bot's table and our two strangers' (their files aren't here). They are the same code with another file at the other seats.

## The kit for C (`0a654b59c`), 26 December 2026, 10:45 UTC: confirmed

**The machines may start from 0a654b59c.** I read every line that changed since `84fc6b452`, in two looks: up to `2e1f8689b` (first table) and from there to the closing (second table).

**Three things for whoever starts them,** none of them a fault:

- **After the first hand the exam needs both of our own strangers' files.** They can no longer be taken out of the settings, and without their rows there is never a page. The kit's README says so too.
- **A machine that begins later must also begin from 0a654b59c,** not from the branch's newest commit, although only a README lies between them. Rows that name two commits aren't read together.
- **A small form's sha256 may come in later without harm:** it stands outside the settings, every row says which file it was played with, rows of two files of one stranger give no verdict, and the page names the small form.

**The manager's three questions (10:37 UTC):**

1. **Can a wrong or a mixed row get into the verdict unseen? No.** On made-up rows I changed one part's commit, its engine, its settings and its `big-tree` file: each time "No verdict", with the reason. A missing session, or one that two machines played differently, was tried before, with the same end.
   What nobody can see is a row that somebody writes by hand.
2. **Can anything still be changed after the first hand without the page showing it? One thing: the program that reads.** The candidate, the reading, the council, the seeds, a limit, the earlier tries and the strangers' reading each gave "No verdict" when I changed them after the rows were there. A small form is named on the page. But the page prints the commit that
   *played*, not the one that reads. **So read it with `kit.py` from 0a654b59c**, as the kit's README says, and say so on the page.
3. **Is the candidate exactly C? Yes.** From the kit's own command: `over:streets=river&blind=0.2&known=0.01` under today's council, on `big-tree`, and `never-all-in+near-all-in+tiny-first` in the plain file, in today's best and in the bot, one and the same.

**Ten machines or eleven?** The start block says M=1/11 to 11/11. If only ten start, it has to be 1/10 to 10/10 on all of them (3.1 hours), or the eleventh part is played by nobody until somebody takes it. The number can't change once they have begun.

| The closing change | Right? | How I know |
| --- | --- | --- |
| The seeds are filled in | **Yes** | They are the block registered for this exam (on `main`, "exam-thinker-judging"), 28 of its 30 deal seeds are used, each by one part, and the two replayed parts share theirs on purpose. The weak players' seeds, 1,316,725 and 1,316,726, stand in no earlier exam |
| The candidate, the reading, the size, the limits | **Unchanged** since the first look | Only the seconds a hand came in from the practice. They share out the work and decide nothing |
| The engine | **Unchanged** since `2e1f8689b` | The same fingerprint, so the practice of the two machines counts for it |
| Who plays what on 11 machines | **Yes** | Every session of every part exactly once, and both replayed parts wholly on another machine than the first time |
| A missing stranger's file | **The machine says WAITS and goes on** | Tried with the kit itself on `big-tree`: `formula-1` was played and packed, `small-1` waited, `copies-1` began |
| The kit's tests | **30 pass** | Run here from 0a654b59c |

**The first look, up to `2e1f8689b` (10:05 UTC).** I played C and C-open on `big-tree` beside the counted runs.

| What changed | Right? | How I know |
| --- | --- | --- |
| **The candidate's words** (`C`, `C-open`, one entry each with its size and seconds) | **Yes** | The kit's command for `C-open` is `C`'s with `rest=open:` before the two names and nothing else. A word that brings a reading, a council or an unknown rest is refused. The candidate, its size and its seconds are part of the settings' mark, so nothing of them can be turned after the first hand |
| **The engine for `rest=open`** | **Yes** | It is `claude/one-bot-1`'s at 46f7aa266, line for line. The council's notes are still its own, and the reader for all hands and the seat at the table decide by the same question whether the council is open. **`odd` is 0** in 2,400 hands a bot at `formula` and `amateur` (council, C and C-open; about 2,750 decisions each) |
| **Without the new word** | **The same digits as before** | Council and C at `amateur`, 200 hands, the engine of e1b3d2bfa against this one: every row the same |
| **The attackers and `C-open`** | **They meet C itself** | fcpa6, 400 hands: C and C-open the same to the last digit. So the row says nothing about somebody who makes the council open on purpose. That is the job of the test with the fooled notes, as the kit says |
| **The reading in both bots** (`never-all-in+near-all-in+tiny-first`) | **Yes** | One switch for council, searcher and plain file, and the play-outs are played with it too. The strangers keep theirs. The page says that the figures over R+ and about `cut` come from the older reading |
| **The size** (50,000 a table and test, amateurs 100,000) | **Yes, by the plan's own rule** | It is never under 50,000 there. The attackers and the checks keep their own sizes |
| **What a machine writes down** (the commit in every row, no `BIN=` in a counted run) | **Yes** | Rows of two commits aren't read together. A commit that changes only a page keeps the first one's name on a machine that has begun, so **the commit that is named must stay the only one that machines start from** |
| **The practice's new figure** (`spread`) | **Shows nothing it shouldn't** | How noisy a table is, never which way it leans, and only for practice rows |

## The closed kit (`dbe2b7b1d`), 26 December 2026, 08:40 UTC: confirmed

**Playing may start from this commit.** I read every line that changed since `e6ef5b2ce`, gave the judge made-up rows with parts missing, and played the old and the new engine against each other. Two sentences of the page's first line have to be mended **before the page is read, not before it is played**: the patch is ready and touches no row.

| Question | Answer | How I know |
| --- | --- | --- |
| (a) Are the nine lines still the same? | **Yes,** word for word, but for the one sentence of my third note (line 5: "today's best" always means the plain file under the thinking bot) | Compared with `8cd4a1116` and `e6ef5b2ce`. "The rule" and every limit and size in `settings.json` are unchanged. In "The attackers" one sentence now says where the page shows the answer of the test with the fooled notes |
| (b) Does "one word" leave nothing else to choose after a hand is seen? | **Yes, nothing.** `full` or `D` is chosen on other seeds before the first hand, and after it nothing can be turned | I changed `candidate`, `read`, `tries before`, `limits`, `known` and `sessions` after the rows were there: each time "No verdict". Only three notes stay open (`cut`, the hole finder, the fooled notes), and the verdict doesn't look at them. A candidate that isn't one of the two words is refused |
| (c) Can the new engine change how today's best plays under the same name? | **No** | Old and new give the same digits for the council, `cut` and the file under a second name at `formula`, `amateur`, `learned`, `strong`, `lone:same` and `folk:tiny` (238, 90, 106, 0, 0 and 202 changed moves). The new settings are off unless they are named |
| (d) Can a missing or late part print a verdict that isn't one? | **Not a verdict, but a first line that says too much, in two cases** (below) | A table gone, or one part of it short: "No verdict", at all seven that I tried. `tiny` gone: the verdict stands and the page says that it wasn't read, as planned. A late row can take a "passes" back, never give one |

**To be mended before the page is read** (`review/kit_headline.patch`, the kit's 24 tests pass with it):

1. **The first line says "passes: adopted on the owner's word" also when the hole finder found a hole,** and when the test with the fooled notes failed or wasn't played. The lines under it say so, the headline doesn't, and the headline is what gets passed on. With the patch both answers are yes, no or "not played", and the first line then reads "passes the tables and the attackers, BUT NOT TO BE ADOPTED YET", with the reason.
2. **The strangers' files.** If they are taken out of the two lists of tables, but their names are forgotten under `full strangers`, the page says "adopted" instead of "ready to adopt, strangers missing". With the patch only strangers that really sat are counted.

**Three things to know, none of them holds anything up:**

- **"The same figures to the last digit" isn't true for the attackers' rows of a bot that thinks.** 2 of 40 hands of fcpa6 differ between the old and the new engine, and **the new one is right.** The old one gave the attackers a wrong picture of the bot: after a bet of an odd size it sometimes let them see the plain file's move where the bot at the table thinks. Why: the file reads an odd size as one of its two neighbours by a draw, and the draw depends on the chair numbers. The old view turned the table round before it asked. So it took a different draw for "the council has something to say". That is 142 of 3,778 spots after the flop, and all 25,937 hands in them are explained by it (`review/who_speaks.rs`). **Practice rows of fcpa6 and wide-T from before `dbe2b7b1d` count for their times only.** The exam's own tables never had this: they don't turn the table, and with strangers who bet odd sizes not one odd answer came in 1,201 decisions.
- **The same fault stood in the test against somebody who fools the council's notes** (`open:`, used by `runs/one_bot/safety.sh`), beside a second one, the 26 odd answers. That test isn't part of this kit, but line 9 of the page waits for it. **Both are mended on `claude/one-bot-1` (`3a7d45b9c`), found there without me.** I read the mend: it is the reader that the exam's weak tables use already. Read that test only from rows played with it.
- **All machines must play from one named commit, with programs built from it.** The rows carry the settings and the engine's fingerprint, but not `kit.py`'s own, and `BIN=` would let an older program play under a new name. The page should name the commit.

### Is there any other place where the bot says one thing for all its hands and plays another?

The manager's question of 08:01 UTC. **None that I could find, in the code or by playing.** `odd` counts how often the two answers differ.

| Place | What the code does | Can the two differ? |
| --- | --- | --- |
| The account that opens within a hand | It is only booked at the end of a hand. The notes are copied when the hand begins, and the bot in its chair uses the same ones until the hand ends | No |
| The price | Worked out from those notes and from who is still in. Everybody sees both | No |
| A second file | The council and the searcher must stand on one file, one set of card groups and one reading. Anything else is refused by name | No |
| `known=0.01` | The rare moves are taken out of the finished solve for every hand at once. The hand that is really held isn't named anywhere | No |
| A hand that the solve left out | One hand alone and all hands together both go to the file for it | No |
| Two moves that fall together | Added up in every reader | No |
| Notes read from a file (`open:`) | Written with all their digits, the account too | No |
| **A time limit for the council (`limit=`)** | At the table it stops after so many milliseconds and plays the file's move. Asked about all hands it never stops | **Yes.** No name in the kit has it. A bot whose council has one must not sit the exam |

**Played as well** (the bot with both, `D` as its searcher, my lab file, notes kept hand by hand): the exam's weak players 134 decisions, strangers who always bet 0.6 pots 156, strangers who bet 1.25 pots 146. **`odd` is 0 in all 436.** Small numbers, because it thinks at nearly every one of them; `claude/one-bot-1` counted 0 in 75,006.

**THE OPEN BOT IS RIGHT: `3a7d45b9c`** (09:10 UTC). Three bots with notes sat with three clumsy players who call too much and bet sizes that no file knows. Before each hand the notes were written out and read back, as `open:` does it. Then, at every decision, I held the
bot in its chair against the reader who has its notes (`review/seat_and_reader.rs`, lab file, seeds 1,319,415 to 417):

| Reader | Decisions | Council spoke | One hand asked: other than the chair | All hands asked: other than the chair |
| --- | --- | --- | --- | --- |
| **New** (`AsSeated`), another file as the searcher | **2,835** (776 after an odd size) | 209 | **0** | **0** |
| **New**, with the real searcher `full` | 99 (31) | 2 | **0** | **0** |
| Old, on 700 of the same decisions | 700 (197) | 41 | 5, all after an odd size | 14, of them 11 after an odd size |

The old reader's five and fourteen are the two known faults, so the check does find them where they are.

**What `odd` can't see.** Where the bot is asked as a strategy (both attackers, `open:`), the reader is held against itself. So a reader that is wrong both ways reads 0, as the turned table did. What stands against that: for the attackers the thinking bot is now the bare searcher to the last digit, and at the weak tables the answer for all hands is held against the bot in its chair.

**My own hole finder has no `odd`.** It needs none for `full` and `D`: they are searchers without a council, and one hand and all hands come out of the same solve there. It plays no `both:` name today. If it ever should, **build it from `dbe2b7b1d` or later**: the engine of the rows that play now still has the old view of `both:`.

**If `full` fails and `D` sits afterwards,** that is a second try by line 8, and `tries before` has to say so before `D`'s first hand.

The thinking bot itself at the table `formula`, old engine against new: the same digits too, but only on 29 changed moves in 40 hands, because it thinks slowly. Programs: `review/probe_kit.py`, `review/same_digits.sh`, `review/who_speaks.rs`.

## The last look: confirmed

**The fourth draft (`claude/exam-thinker-1` at `8cd4a1116`) may go to the owner as written.** I read every changed line of the plan, the kit, the programs and the tests, ran the tests, and worked the new figures out again.

| My point | What became of it | How I checked |
| --- | --- | --- |
| 1. Hidden holes: three lines, `cut` among the checks | **In.** Lines 7 and 9, `cut` at every table, the page's first lines | I gave the kit's new judge my lab figures of `cut`. As a bot it is refused (by wide-T, and by fcpa6 for his error alone). As the check, the page opens with "Nobody has looked for hidden holes in this bot" and says that `cut` even won clearly |
| 2. The column "strong players only", and the rule for the size | **In,** written before `big-tree`'s noise was read | All 30 chances come out of `sizes.py` as printed. The rule gives 125,000 hands, and 225,000 with a third more noise, as the plan says |
| 3. fcpa6's known figure | **Solved another way, and stricter.** It isn't used any more: at most 5 more than from today's best, the same first round in both halves, 100,000 hands | By the old way he could win 4.7 more from the thinker and it still passed, by the new one 2.3. A bot equal to today's best falls 4 times in 100, by wide-T 18 times: both right. **It can't creep up from bot to bot,** because each thinker is held against its own plain file, and that file sits today's exam against R+ |
| 4. A second try | **In,** line 8, and the page names every try | Test and page read |
| 5. Rule 12, and `big-tree`'s noise | **Rule 12 is met.** The noise comes after 09:00 UTC, and what follows from it is fixed already | I worked both rows out again from the raw table numbers: +0.24 ± 0.23 and -0.14 ± 0.21 apart. All rows with chips together, mine and the author's: **-0.08 ± 0.10.** A lean of more than 0.12 in the bot's favour is ruled out, if it is the same at every table |
| 6. `thinker` among copies of `big-tree`. One part played twice | **Both in.** +25.16 ± 0.44 among copies, and refused at `amateur` and among strangers. Two short parts sit on two machines in every exam, and one different digit stops the reading | The figure stands on `claude/anchored-1`. The comparison leaves out nothing but the times |
| 7. Somebody who fools the council's notes | **Open, and named.** It has to be played before such a bot is adopted | |

- **Tests:** all of the kit's 17 pass, and all of `exam` and `lbr6` (the two marked "10 minutes" and "15 minutes" not run here). The hole finder below builds and passes on that commit too.
- **The switch `cut:0.1:` is the real `cut`.** On my lab file I sat both attackers against it and against a file that really was cut, by another program: 300 deals of fcpa6 and 60 of wide-T, not one different digit. So `attackers.py` asks about the right bot.
- **The practice on `big-tree`:** I opened its rows. Not one odd answer, the file under a second name reads exactly 0, and the times are the ones that the plan's hours stand on.

**Four small things. None changes one of the nine lines, and none has to wait for the owner:**

1. **The page should name the open test.** With everything in order it says "passes: adopted on the owner's word". As long as the test against somebody who fools the notes isn't played, one more line should say so.
2. **An attacker can refuse `cut` out of bad luck alone.** With my lab's fcpa6 (+1.3 ± 2.4) the page drops the words "nobody has looked" and says "fcpa6 did". Count him as having found holes only if his figure is above 0 by two errors. Otherwise the words stay.
3. **Line 5 says "today's best".** If a thinker is adopted one day, that must go on meaning the plain file under it, or the limit does creep. One word more is enough.
4. **"Nothing stands in for BR6" may be out of date soon.** The hole finder of `holes/README.md` plays a perfect opponent against a bot that thinks. If it has passed its own test and has looked at this bot, the page's first line has to say that instead.

### 05:55 UTC: the kit went further than the plan (`e6ef5b2ce`, 05:52 UTC)

**My word stands for the plan as written, and for the kit as it is set: the judged bot is today's best with search, and nothing else.** My four notes are in the page now, with tests, and all 20 tests of the kit pass. The engine
of that commit plays the judged bot exactly as before: `formula`, five copies and fcpa6 on my lab file, 279 changed moves, not one different digit.

**But don't use the new switch yet.** The kit can now also seat a candidate with a mend of its own (another reading of small bets, say) beside the thinking. The plan doesn't mention that, and it opens again
what the third draft had closed: **bad thinking gets through on somebody else's back.** The judge looks at mend and thinking together. I gave it made-up bots:

| The mend wins (strong, weak) | The thinking wins (strong, weak) | The judge says |
| --- | --- | --- |
| +2, 0 | **-1, 0** | passes |
| +3, 0 | **-2, 0** | passes |
| 0, +3 | 0, **-1.9** | passes |
| 0, +4 | -0.4, **-2.5** | passes |

The page does show what the same bot wins without thinking, but only in a last column, and the first line says "passes". **The cure costs nothing, because the rows are there:**

1. **The mend is a change of the file.** By line 7 of the plan it sits as a file, first and by itself. If it passes, it belongs to both bots, and the thinking is judged alone, as the plan has it. This is the clean way.
2. **Or, if both have to sit at once:** the judge holds the thinking bot against the same bot **without** thinking (`both` less `mended`) by the same limits, and says "the thinking passes" only if that wins clearly. Otherwise
   the page says "the mend passes, the thinking doesn't".

Either way it is one more line for the owner, and it has to stand in the plan before he is asked.

## The review of the third draft

**Written 26 December 2026, 04:20 UTC, with two answers for the manager added at 04:30** (hidden holes with ten machines, and tonight's deciding test; both near the end), **and one correction at 04:45: wide-T is measured now, and on my lab file he alone refuses `cut`** (finding 1). By a fresh session that saw only the plan, the code and the repository. $0. ± is one standard error, wins are bb/100. My programs, raw results and how to run them: `review/README.md`.

**What I reviewed.** The plan of 02:05 UTC (`a80fb802`), and then its third draft with the code beside it (`claude/exam-thinker-1`, `3107756a`, 04:00 UTC), which answers my first page. The verdict is about the third draft. What I had against the first one is near the end, in one table.

## For a five-year-old

Two bots play the same game. One looks everything up in a book. The other has the same book, but sometimes it stops, thinks, and does something else. Does the thinking help?

The new way looks only at the moments where the thinker does something else than the book, and tries both moves many times. **That is a fair way to count. I tried hard to break it and couldn't.**

But it is like a very good pair of glasses: now you see small wins too, also the small wins of a bad bot. I took a book with some lines crossed out and called it "a thinker". At all the tables it wins its prize. In today's exam a special checker finds the crossed-out lines. When a thinker comes, that checker stays at home, and only one of the two that are left noticed something. In our last real exam he hadn't.

## Verdict: go, with the changes in the list

- **The counting is sound.** Exact on paper, exact in a small game of my own, and in line with played chips over 12 million hands.
- **The first draft was a "stop".** The third draft closed six of my findings, among them three of the four gravest.
- **Before the owner says yes:** the list near the end. It is all $0, a few lines of text, and one small change in the program.

## The findings that are open, the gravest first

### 1. A bot with a hidden hole can pass: of all that is left, only wide-T can stop it, and in the real exam he didn't

- **What I built.** The exam's own `cut`: a plain file whose moves under 10% are set to 0. No thinking at all. In the real exams BR6 alone refuses it (+5.55 to +7.82, limit 5), because an exploiter that trains against it finds the holes. **The two attackers that are left let it pass there:** fcpa6 +4.7 ± 1.6 (limit 10), wide-T -12.1 ± 6.5 (limit 20).
- **Then I ran it as "a thinker"** through the plan's program, on a lab file of my own (10 card groups, 6 million iterations), against its plain file:

| Table | Hands | `cut` | `pure` (always the likeliest move) | The limit |
| --- | --- | --- | --- | --- |
| Five copies | 200,000 | **+1.15 ± 0.03** | +2.17 ± 0.17 | -0.75, all strong files together |
| Five of my stranger (other card groups) | 200,000 | **+1.50 ± 0.04** | +3.46 ± 0.19 | -0.75 |
| `formula` | 150,000 | -0.27 ± 0.06 | **-2.12 ± 0.28** | -2 |
| `amateur` | 150,000 | **+2.90 ± 0.07** | +6.63 ± 0.30 | -2 |
| `learned` | 150,000 | +0.07 ± 0.03 | -0.70 ± 0.21 | -2 |
| One stranger among five of it (what he wins more) | 100,000 | -1.67 ± 0.05 | -3.97 ± 0.25 | +0.75 |
| fcpa6 (what he wins more) | 3,000 | +1.3 ± 2.4 | not played | +10 |
| wide-T (what he wins more) | 2,870 | **+11.4 ± 3.8** | not played | +20 |

- **I gave these figures to the exam's own judge** (`verdict` in `kit/kit.py`). `cut` wins clearly against strong and against weak players and holds every limit but one: **wide-T refuses it** (+12.6 with what he won from today's best, the limit of 20 taken with the error). `pure` is refused by `formula`, without the attackers. All three strangers get my one stranger's figure.
- **Correction, 04:45 UTC.** Until now this page said that the judge lets `cut` pass. That was with 0 for wide-T, before he was measured, and it was wrong for my lab file. What stands: in the exam's trial, on R+, both attackers let `cut` pass (above), so there nothing but BR6 refused it. So wide-T finds some holes of this kind and misses others. He is worth his price here: don't shorten him, and don't leave him for last if the time runs out.
- **The new sharpness makes it worse.** Today a searcher needs about +3 to win clearly. Here +0.6 among strong players or +1.1 at weak tables is enough. Small wins become clear, and rare big holes are as hard to see as before.
- **What I don't claim.** Nobody will hand in `cut` as a thinker, and on `big-tree` it might not win. But thinking can do what `cut` does: play some moves never that the file plays sometimes. The exam can't tell.
- **What would fix it:**
  1. A bot whose play can be written down as a file sits as a file, with BR6.
  2. `cut`, called a thinker, sits beside the exam's other checks on itself. The page says whether anything refused it.
  3. If nothing does, the page of the exam says in its first lines: "nobody has looked for hidden holes". Then the owner decides with open eyes. There is no quick replacement for BR6 that I know of.

### 2. A good bot passes less often than the table says

The table has no column for the case that the plan's own newest rows make likely. They say that thinking under the council won nothing at the weak tables (-0.5 ± 1.2 and -1.9 ± 1.7), "so it may have to win among strong players". I worked that case out, and what a noisier `big-tree` would do:

| Gets through, of 100 | 100,000 hands (the plan's choice) | The same, noise a third larger | 150,000 hands |
| --- | --- | --- | --- |
| 1 better everywhere (the table says 96) | 96 | 63 | 99 or more |
| 1 better among strong players, 0 at weak tables | **81** | 31 | 97 |
| 2 better among strong players, 0 at weak tables | **85** | 48 | 97 |
| 1 better among strong players, 0.5 worse at weak tables | **46** | 11 | 76 |

- **The noise isn't known well.** The table's spreads come from 6,000 hands a table. For `amateur` they say 4.1, and by the same rows anything from 2.1 to 6.0 is possible (90 of 100). Its ten largest hands hold 93% of the noise. If 6.0 is true, a bot that is 2 better at weak tables passes 69 times in 100, not 93.
- **What would fix it:** add the column "strong players only". And write down now, before the rows of `big-tree` come, how the size follows from them: for example "the smallest size at which a bot 1 better among strong players passes 90 times in 100". By today's figures that is 125,000 hands a table. The saving of 04:00 UTC (no thinking after the one stranger has folded, half the price by its author's word) pays for it.

### 3. fcpa6's known figure can't simply be added. The others can

The third draft adds what today's best won over R+ in the exam of 25 December. **At the tables that is fine, and it never decides anything there:** a bot that holds its limit against today's best holds the one against R+ with more than 1 to spare among strong files, and more than 9 at the weak tables. (One quarter of the figure for strong files is about copies of `r4`, not of `big-tree`. That is too small to matter.) wide-T's figure was read at the full 22,000 deals and may be added too.

**fcpa6's figure has two faults:**

- **It is about another man.** In today's exam fcpa6 plays the first round by the **fixed file R+** (`tools/exam/job.py`, `--play`). In the new program he plays it by **the bot's own file** (`attackers_move` in `forks.rs`). So he comes to the flop with other hands. I couldn't see that it matters: on my lab file, `cut` measured with each of the two gives +1.3 ± 2.4 and +3.3 ± 2.5, on the same cards 2.0 ± 1.7 apart. Room is left for about 5, half of the limit.
- **It was read early.** -1.21 ± 2.88 comes from a quarter of the deals, because the exam stops when fcpa6 looks harmless. Such a figure is too friendly on average. If he truly wins 5 more from `big-tree` than from R+, a figure that stops there is 4.4 too low, and a bot exactly at the limit of 10 passes 12 times in 100, not 2.5 (`review/known.py`).
- **What would fix both:** play fcpa6 once more against `big-tree` and against R+, all 100,000 deals, read once at the end. These are plain files, so nobody thinks and it costs $0. And one more field in the program, so that he plays R+'s first round in both halves. My patch is `review/attacker_his.patch`. It needs a test.

### 4. No word on what happens after a "no"

The kit can say "don't adopt" or "the exam says nothing". The plan doesn't say what may follow. A bot that is truly 0.5 better passes 16 times in 100. Played three times, it passes 40 times in 100.

- **What would fix it:** one line. A bot sits once. A second time only if the bot was changed or a fault was found, on fresh cards, and the page names every try.

### 5. Smaller points

- **The bad example should also win among its copies.** Rules 10 and 11 are met: `thinker` on `big-tree` is bad by its chips (-4.18 ± 0.60), and the new way refuses it (-3.54 ± 0.27). That closes the hole of rule 9. What isn't on the page is whether it wins among copies of `big-tree`, as it does on lab files (+37.65). One short row, and the sentence "it refuses a bot that beats only its copies" is proven.
- **The council's notes from hands without thinking** are the one inexact thing. The plan says so and hasn't measured it. One row with every hand looked at, beside the same row with small pots skipped, would do.
- **The chips column has some needless noise.** A bot with a memory that folds before the flop plays on in the program, and its chips are weighted later as if it were still in. Only the chips are touched, never the figure that counts (1 hand in 1,200 of mine).
- **The bot that plays must be the bot that was judged.** The exam refuses a clock. Then the real one can't have a fallback "after so many seconds" either.
- **Fix the hands, never the error.** The plan does so. "Play on until the error is small" would stop exactly when a big hand is still missing.
- **Play one part twice, on two machines.** The kit notices if the same session comes out different, but only if somebody plays it twice.

## What I tried to break and couldn't

- **A small exact game of my own,** three players, written before I read their tests: the sum over changed moves is the plain difference to 1e-15. One bot among others, one other among bots, an attacker who knows whom he plays, several changed moves in a hand, small pots counted more, everybody's cards averaged. Three versions that I broke on purpose are clearly off, so the check sees faults.
- **Their program against played chips,** with made-up bots that cost nothing to ask, wild ones that also bet sizes the file doesn't know:

| Case | Hands | The effect, by forks | Forks minus chips |
| --- | --- | --- | --- |
| One of it among five strangers, 4 runs (one with small pots looked at less often) | 6,000,000 | about -11 | **-0.26 ± 0.16** |
| Five of it, one stranger, 2 runs (one with small pots) | 1,200,000 | about +12 | +0.35 ± 0.45 |
| `formula`, 3 runs | 3,600,000 | about -100 | +1.08 ± 0.75 |
| `learned`, a bot with a memory | 750,000 | about -145 | +2.57 ± 2.05 |
| `amateur`, small pots | 600,000 | about -340 | -0.37 ± 4.17 |

- **It wasn't smooth, and that should be known.** After the first runs the strangers' row was off by 2.2 errors, and `formula` by 2.4 and then 1.3 to the same side. I read the pricing again line by line, and tested by itself what the program believes about hidden cards: over 11 million looks the really dealt hand ranks where it should, to 0.0003. Then I played 3 million more hands at the strangers' table (-0.10 ± 0.23) and 2.4 million more at `formula` (-0.09 ± 0.92), sizes fixed before. All runs together: chi-square 15 on 11 readings, as luck would have it.
- **A lean upwards of more than about 0.1 is ruled out,** if it is the same at every table. My runs and the author's nine rows with chips in numbers, together: -0.17 ± 0.13. If anything the new way reads a little low, which is the safe side. Rule 12 (24 million hands, still playing) will say it for one searcher at two tables.
- **The council with something under it,** the third draft's own question. The author's rows hold it against chips only to about ± 5. So I made exact checks: the plain file under the council must be the council, and `cut` under a council that knows nobody yet must be `cut`. Both came out the same **to the last digit**, 3,040 hands at three kinds of table (but for the chips of one hand, finding 5).
- **Error bars.** A bot with no edge passes about once in 14,700 exams with a bell curve, and once in 11,000 to 16,000 with hands drawn from the helpers' real rows, also when I turn them round (many small wins, few big losses). The plan says once in 10,000. In short runs it is worse: once in 3,400 at 2,500 hands a table. So nothing under 50,000 hands should decide.

## The six questions

| Question | Answer | How I know |
| --- | --- | --- |
| **1. Is the figure unbiased in every case?** | **Yes, in every case the plan uses** | The section above. A council with notes: exact against its file, so the difference of the two is exact too. The one inexact thing is the notes from hands without thinking (5). fcpa6's own row is unbiased, but the known figure that is added to it isn't (finding 3) |
| **2. Is the error right?** | **Yes at full size, no in short runs** | Counting by table number is right: hands of one number share players and notes, numbers don't. "2.5 errors, twice" is passed by luck about once in 10,000 exams. The size of the spread itself is still uncertain (finding 2) |
| **3. Weaker than for a plain file anywhere?** | **Yes, in one place by design and one by accident** | BR6 falls away (finding 1), and fcpa6's known figure doesn't fit (finding 3). All other limits are a plain file's now. The choice between A and B, the sum of two gains and the attackers' early looks were weak in the first draft and are gone |
| **4. The worst bad bot** | **`cut`, a file called a thinker** | Built, run, and passed by the kit's own judge (finding 1). `pure` is refused by `formula`. Bad thinking on a good file's back passed in the first draft and can't any more |
| **5. Are the tables right?** | **Yes, but a column is missing** | My own program gives all 20 chances within 1 in 100, and the hours, the dollars and the attackers' figures. The first draft's 16 chances came out within 3. Missing: finding 2 |
| **6. What is missing?** | The list below | |

## What I want to see before the owner says yes

1. **The three lines about hidden holes** (finding 1), and `cut` among the exam's checks on itself.
2. **The column "strong players only", and the rule for the size,** written before the noise of `big-tree` is read (finding 2).
3. **fcpa6 with R+'s first round** in both halves, with a test, and his known figure played again at full length (finding 3).
4. **The line about a second try** (finding 4).
5. **Rule 12's rows and `big-tree`'s own noise,** which the plan names as open itself.
6. **`thinker` among copies of `big-tree`,** one short row. And one part of the exam played twice, on two machines.
7. **The test against somebody who fools the council's notes,** played again with search under it. The plan asks for it too, and it isn't in the price yet.

Points 1 to 4 are text and a small patch. With them, and with 5 and 6 coming out clean, my answer is yes.

## How I would look for hidden holes with ten free machines for a day

BR6 can't sit against a bot that thinks. But one thing helps a lot: **the thinker is the file before the flop and in pots of three. New holes can only be where it thinks,** after the flop in pots of two. In this order:

1. **The perfect opponent at real spots. This first, about ten hours.** *(Built since, and it has passed its own test: `holes/README.md`, with measured times in place of the guesses below.)*
   - Take spots that the bot really reached. Ask it at every place of the rest of the hand what it does with every hand it could hold. Then its play there is written down completely, and the best answer to it can be worked out **exactly**. The engine has that part (`subgame::exploit`).
   - Do the same with the plain file at the same spots. The figure is: how much more does a perfect opponent win from the thinker than from the file?
   - My guess of the price, to be timed first: half a minute a river spot, ten minutes a turn spot. That makes 10,000 river spots in 2 hours and 2,000 turn spots in 8 hours, on ten machines.
   - It sees every hole on the turn and river, odd bet sizes too if they are in the list. It doesn't see a trap that begins on the flop.
2. **ABR6 against a copycat. The rest of the day.**
   - **Straight against the thinker is too dear.** ABR6 needs 15 to 19 million hands. At 1 to 2 core seconds a hand that is 4,000 to 10,000 core hours, and ten machines have 960 a day. Starting from the attacker that was trained on the file, and thinking only where it can matter, may bring 2 million hands. If he finds nothing in so few, that proves little.
   - **The cheaper way:** let the thinker answer a few hundred thousand spots, for all its hands at once. Train a small network to imitate it. Then ABR6 trains against the **copycat** at nearly full speed, a few core hours, starting from the attacker of the file. When he is done, he sits against the **real** thinker, 40,000 hands counted by the new way, about 20 core hours.
   - **Why that is honest:** it doesn't matter where he learned. What he wins from the real one is really won. A bad copy can only make him find too little, never too much. A second round, with spots that this attacker likes to reach, makes the copy better there.
3. **Both need a test of themselves, before the thinker's figure is read:** `cut`, but only after the flop in pots of two. If a method doesn't find its holes, then "found nothing" about the thinker says nothing.

**The limit must be written down first,** for example "he wins no more from the thinker than from the file, two errors included". BR6's limit of 5 can't be taken over: on the lab files ABR6 found 3 to 12 times as much as BR6. For the same reason ABR6 would be the better look at plain files, too.

## Tonight's deciding test (`search_road`): is its answer wrong anywhere?

**No.** I read `PLAN.md` and `programs/verdict.py` as they were at 04:13 UTC, no row and no figure. The error is counted right (by table number), the pieces are whole, so slow hands don't fall out, and the five points are read in the right order. Four things its page should say:

1. **A yes at `outside` is a yes about one stranger.** The exam's known bad bot, `thinker`, wins **+3.13 ± 0.37** at exactly this table, with the same file, and it costs nothing. So +2 there would be less than the bad bot has. Print the two side by side, and don't write "wins against strangers".
2. **The brakes are blunter than the plan says.** It reckons with a spread of 0.7. On the lab files search had 1.0 to 1.8 at the weak tables. With 1.7 at `amateur`, a search that truly loses 2 there trips the brake only 1 time in 5. And 2 is what the exam refuses. The page should print the lower bound of every brake and say for which ones a loss of 2 isn't ruled out.
3. **The check against chips is rough.** With 40,000 hands the chips have an error of about 3.5, so only a gap of 10 would be noticed. What speaks for the counting is rule 12 and this review, not that check.
4. **`full` ahead of `river` needs no error bar by the rule.** If the two are equally good, the road goes on half the time. The page should show that difference with its error.

One thing to do right: `verdict.py` would open the rows as soon as `outside` is complete. The plan says together, when all five have ended. So nobody should start it earlier.

## What I had against the first draft, and what became of it

| Finding | What I found | Now |
| --- | --- | --- |
| **The plan's own condition failed.** `thinker` on `big-tree` had to lose to five of the outside bot, or the plan falls | It won: +3.13 ± 0.37. I read the raw rows myself: the same, +3.67 ± 0.54 and +2.60 ± 0.50 in the halves, chips +3.39 ± 1.24. The counting told the truth, the expectation was wrong | **Closed** by rules 10 and 11, in the right order: bad by its chips first, then refused on fresh cards |
| **Nobody had said who is to be beaten** | Against our whole best bot the priced bot read about -12.8 at weak tables and failed however well it thought. Against the plain file a bot 10 worse than ours could have passed | **Closed:** council with search against the council |
| **Bad thinking on its file's back.** The sum of both gains decided | File +3, thinking -1.5: 96 of 100 passed. File +2, thinking -1: 45. (My first page said 97 there. I had left out the file's own error) | **Closed:** both bots have the same file |
| **"100,000 hands" wasn't the number behind the table** | Skipping small pots makes a hand noisier, by 1.6 to 2.8 in the variance, so the same error takes 175,000 to 200,000 dealt hands | **Closed:** the sizes now stand on rows with small pots skipped |
| **Choice B (a limit of 3 in the second seating)** | Its reason, five times the noise, wasn't there: one stranger against five searchers is a pot of two like any other. Under B a bot 1.5 worse in that seating passed 43 of 100 | **Closed:** measured (0.62 against 0.93 bb), the strict limit stays |
| **Early looks at the attackers** | A hole of 200 bb once in some thousand hands isn't in the row yet, nor in its error. "Holds" needed 6,000 and 3,000 deals at least | **Closed:** the sizes are fixed, 40,000 and 20,000 |

## What I ran

$0, on one free machine with 4 cores, seeds 1,319,401 to 1,319,420. Weak players from the exam's tuning range alone. No judging seed, no held-out table, no sealed person.

| What | Size | Seeds |
| --- | --- | --- |
| Lab files of my own: a base B (6 million iterations), its leaf values, a stranger S (3 million), and B's `cut` and `pure` | 10 card groups | 401 to 403 |
| Made-up bots through their program, against chips | 12.15 million hands | 404 to 411, 416, 420 |
| Where the dealt hand ranks among the hands the program believes in | 11 million looks | 418 to 420 |
| `cut` and `pure` at six tables | 950,000 hands each | 413 |
| `cut` against fcpa6, with each of his two first rounds | 3,000 hands each | 414 |
| `cut` against wide-T (300 table numbers were planned, 287 came in the time I had set before) | 2,870 hands | 414 |
| Exact checks of the council with something under it, on the third draft's program | 3,040 hands | 418 |
| Made-up exams, by bell curve and by the helpers' real rows, and the early look at fcpa6 | up to 20 million exams | 417 |
| The raw rows of rule 9, of the noise and of the trial, read again with my own programs | | |

**Begun and stopped, never read:** made-up bots against fcpa6 (too few hands to say anything), both bad bots against fcpa6 (too slow, only `cut` was played), a real quick searcher in both seatings (the author had measured it meanwhile), and council with `cut` under it against chips (hours too long, the exact checks took its place). Not played: BR6 on my lab files, and any real searcher in numbers.

## The practice for `five`'s exam: the two machines agree (27 December, 00:35 UTC)

My 144 sessions (12 of each of the 12 kinds, commit c931057dc) against the author's on claude/exam-thinker-1 (76e6e3a14), with a program of my own, field by field: **the same to the last digit in every figure**, single hands included.
Only the clocks differ (seconds in all, seconds of thinking, seconds of play-outs). The rows stand in another order where several sessions play at once. I looked at whether they agree and at the times, at no result.

Core seconds a hand here: five of `big-tree` 0.29, formula 0.37, amateur 0.34, learned 0.32, the other seating 0.69, fcpa6 0.46, wide-T 2.08, the people who bet the least 0.30, today's best among five of `big-tree` 0.22 and at the formula table 0.33.

## The practice for the next exam (`NEXT.md`): this is the second machine (27 December, 11:40 UTC)

Both lines of "The practice" play here from commit dc1bc4557, 4 sessions of each of the seven kinds, on seeds that never count. The rows are in `kit/rows-practice-NEXT/` on this branch.

**The two machines agree to the last digit (13:25 UTC):** all 28 sessions, single hands included, and the same commit, engine, settings and files in every head. Only the clocks differ. Compared by a program of my own.
