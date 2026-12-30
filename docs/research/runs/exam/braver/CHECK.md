# The braver exam, checked from outside before it is played

## Checked again at acb28bee5, "READY FOR FREE MACHINES" (30 December 2026, 01:52 to 02:00 UTC)

**Nothing is left that should hold up the start. Every cure does what it says, and none of them breaks something else that I could find.** The engine hasn't changed since the first check.

| Finding | Now | Seen in |
| --- | --- | --- |
| 1. Two forms of one stranger | Machine 2 is refused before anything starts | `machines.sh forms` |
| 2. `PUSHED`, and it wasn't | Somebody else's commit on the branch comes along, and the rows go out. The place to push to gone for half a minute: it says so, tries on, and then both headlines are there. Gone for good: `NOT PUSHED`, and no word of being done | `machines.sh moved refused` |
| 3. One verdict beside a failed look | Both say nothing, and A's page names B's look as the reason | `verdicts.py 5` |
| 4. One crash, one lost machine | Died once: named with its signal, the others go on, played at the end, all rows there. Dies every time: the nine other parts are played and pushed, the headline names the four dead ones, and the second share follows | `machines.sh crash` |
| 5. A changed reader | The page says which program was changed, and the command that shows it. Unchanged: "the one of that commit, to the letter" | a copy with a line added to `braver.py` after the rows |
| 6. After "says nothing" | The rule is in the plan, before the first hand | `PLAN.md` |
| 8. `FETCH` | `start` refuses it | |
| 9. Number 0, or 4 of 3; practice; two `pack`s | Refused; the headline says PRACTICE; each archive is moved into its place whole | `machines.sh numbers` |

**What a cure could have broken, and didn't:**
- All made-up exams give the same verdicts as before, for one candidate and for two, and A's page is still line for line the page of A alone (`verdicts.py 1 2 4 7 8`).
- A container that dies in the middle comes back with everything that was pushed. A branch with older work that clashes joins, and the kit stays the commit's to the letter. Both also from a shallow clone, as cloud containers have (`SHALLOW=1 machines.sh container older`).
- **The step that is still to come:** in a copy I put in both candidates' words with `rise=0.04`. `choose` takes them with their names and changes `settings.json` alone, all 75 tests hold, and `start 18` prints its text. Without words it refuses.

**Left, both small and none worth a delay:**
- **A figure that isn't a number still passes a limit,** and rows without B's arm still stop the reader with a bare `IndexError` (`verdicts.py 8`). The engine has made neither in any try. If the page ever shows `nan`, it is no verdict.
- **While the last push fails, the machine doesn't help its neighbour,** up to an hour and a half. That costs time and no rows.

**Not tried by me:** the real files, and another kind of processor.

---

# The first check, up to ba8df84b5

30 December 2026, 00:44 to 01:30 UTC, $0. Read and tried at `claude/braver-exam-1`, 4f102a235, 85692527f's two candidates (c677ac5f9, 14a189a6c) and **ba8df84b5, the newest then**. Nothing in the kit was changed. Made-up rows, practice seeds and small lab files alone.

**In one paragraph.** The reader does what the plan says in every made-up exam but one: with two candidates it can give a verdict on one while the exam's look at itself has failed for the other. No figure can be seen before every row that decides is there. One thing could have cost the night, two forms of the bigger stranger; it is cured. The thing most likely to go wrong unseen now is a machine that says `PUSHED` when its push failed.

The commands below are run from this repository's root, with `C=docs/research/runs/exam/braver/check` and `KIT=` a checkout of the exam's branch. They write nothing into it.

## Findings, worst first

| | What | State at ba8df84b5 | Command |
| --- | --- | --- | --- |
| 1 | The bigger stranger could sit in two forms. Every machine said its rows were there, and then nothing could be read | **Cured:** one form, and the start line refuses the other | `bash $C/machines.sh forms` |
| 2 | A push that fails is announced as done | **Open** | `bash $C/machines.sh moved` |
| 3 | With two candidates, one gets a verdict while the other's page says that the exam says nothing. The plan says neither does | **Open** | `python3 $C/verdicts.py 5` |
| 4 | One crash of the game program ends the machine's night, without a reason, under a headline that speaks of waiting | **Open** | `bash $C/machines.sh crash` |
| 5 | A reader that is changed after the rows are in goes unnoticed | **Open** | `python3 $C/verdicts.py 3` |
| 6 | An exam that "says nothing" shows all its figures, and nobody has written what happens then | **Open** | `python3 $C/verdicts.py 3` |
| 7 | A bot that wins among strong files alone can't pass | A matter of size; the owner should know | `python3 $C/verdicts.py 6` |
| 8 | A start text printed with `FETCH=` names other files than the machines then need | **Open, small** | see below |
| 9 | Small things | see below | |

**1. Two forms of one stranger (cured).** The settings named `second` as `d6ae6db9...` (5.9 GB), the last three exams sat `1bfd3fde...` (0.4 GB), and the kit took both. Machine 2 of 9 with the small one, 1 and 3 with the big one: three headlines `ALL ITS ROWS ARE THERE`, then `collect` stops with `Nothing is mixed`. Since dcdb3f9fe the small form alone is right, and machine 2 says `NOT STARTED: a file is another one than the exam's` at once. The reader refuses two forms as before.

**2. `PUSHED`, and it wasn't.** `push` in `free.sh` tries five times in half a minute, writes `the push didn't go through; the next one takes these rows along`, and ends as if all were well. After the last share there is no next one: the loop ends with the program. Tried by moving the machine's branch under it: `steps.txt` ends with
```
the push didn't go through; the next one takes these rows along
BOTH SHARES ARE DONE AND PUSHED
```
The same line would stand there after a refused or broken connection, and the same goes for `ITS SHARE IS DONE AND PUSHED`. The machine's keeper sees its end and stops; if the container then sleeps for good, the rows are gone. **What saves the night today:** the headline is missing on the branch, and `collect` names the sessions. **Cure:** `push` should end with an error if nothing went through, the end should go on trying (every minute for an hour), and `DONE AND PUSHED` should be said only then. The start line again does bring the rows out, if the container is still there.

**3. One verdict beside a failed look at the exam.** The plan: "If a look at the exam itself fails, neither page says anything." That holds for the looks that both share (the bad bot, `check-direct`). But the ruler is held against the plain chips for each candidate by itself. With B's chips 60 off at `learned`: A `passes: adopted on the owner's word`, B `the exam says nothing`. The same ruler on the same cards has just failed. **Cure:** in `read`, if one page says nothing, both say so. Or the plan says otherwise, before the first hand.

**4. One crash, one lost machine.** A part whose file is missing waits, and the others go on. A call that dies does not: `play_all` stops there. Killed as by too little memory at `second-1`, machine 1 of 3 played 6 of its 13 parts. What it leaves behind is `second-1 FAILED: ` with nothing after it, and the headline `DONE BUT FOR WHAT WAITS`, though nothing waits. It stands still until somebody looks, up to 50 minutes later. If the same call dies again, the parts behind it are never played on that machine. **Cure:** name the exit status (`killed by signal 9`), go on with the other parts, try the dead one once more at the end, and give it a headline of its own.

**5. The reader isn't held against the exam's commit.** The rows carry the settings and the engine, and a changed limit in `settings.json` is refused, as it should be. `braver.py` and `kit.py` hold the rule itself, and nothing compares them with the commit in the rows. With the clear win at 1 error instead of 2.5, the same rows went from `don't adopt` to `passes`, and the page didn't say a word. A repair of the reader after the rows are in may well be needed (14a189a6c was one), but the page should say it. **Cure:** `read` compares the two files with the rows' commit and prints one line if they differ.

**6. "Says nothing", with 88 figures.** When a look at itself fails, the page still prints every table. There are six such looks with a bar of 3 errors, so a healthy exam fails one about 2 times in 100. Whoever then plays a new exam has seen this one. **Cure:** one sentence in the plan now: what happens after "says nothing", whatever the figures are.

**7. The first question can't be passed alone.** A bot that is level at the weak tables and truly 0.8 better at every stranger passes 2 times in 100, though it wins among strong files. Each weak kind must stay above -2 with its error, and those errors are 1.2 to 1.7. The reader does what the plan says; it is the number of hands. For this candidate it doesn't matter, its win is expected at the weak tables. But a refusal wouldn't mean "no better among strong players".

**8. `FETCH`.** `FETCH=0.9 python3 $J/braver.py start 18` cuts the shares differently (the first machines have to make the outside bot's file), and the start line that it prints doesn't pass `FETCH` on. The machines then cut without it. The text would send machine 2 without the bigger stranger, and it needs him. Its parts would wait. The cut is right in itself with and without `FETCH` (`verdicts.py 7`). **Cure:** don't print with `FETCH`, or put it into the line.

**9. Small things, none worth a delay.**
- **`MACHINE=0/18`** plays 18's share and says `MACHINE 0 OF 18: ALL ITS ROWS ARE THERE`. `19/18` stops, under the headline that speaks of waiting. (`machines.sh numbers`)
- **Two `pack`s at once** write the same archive. The loop's push and the end of a part can meet. In 25 rounds against each other 9 archives were broken for a moment. The next `pack` mends them; only if the container dies in that minute does the start line refuse (`can't be unpacked`). Writing to another name and moving it there cures it.
- **A practice run has the exam's headline.** `PRACTICE=1` left in a shell: `ALL ITS ROWS ARE THERE`, and 3 to 6 hours are gone. `collect` says `NO ROWS YET`. The word PRACTICE in the headline would show it at once.
- **A session that two machines played differently** stops the reading only if both had pushed it before `collect`. So collect once more after the last machine has stopped, and only then read.
- **The rows don't say which cards they were played with or for how long.** Rows with 20 hands a session, and test 1's rows in test 2's place, pass as right. No machine can make such rows by itself; it would take a hand in the archives.
- **A figure that isn't a number passes a limit.** With `NaN` in B's rows at fcpa6 both candidates pass, because every limit asks "is it too much?" and never "is it enough?". The engine has given no such figure in any try. One line in `measured` that refuses it is enough. (`verdicts.py 8`)
- **`second`'s comment** says that the neighbour needs the same files. At some seams it doesn't (machine 1 and the bigger stranger). Those parts wait, which is harmless.

## The three questions

**1. Does the reader say what the plan says?** Yes, but for finding 3. All rows have the real settings' size and spread, and exactly the true lead that is named (`verdicts.py 1 2 4`):

| Made-up exam | Should be | Is |
| --- | --- | --- |
| No difference | Not adopted | Not adopted |
| +4 at every weak kind | Passes | Passes |
| +4 in test 1 alone | Not adopted | Not adopted |
| +4 weak, 1.0 worse among strong files | Refused | Refused, -1.00 ± 0.10 |
| +5 weak, one kind 3 behind | Refused | Refused, that kind named |
| +4 weak, fcpa6 wins 15 more | Refused | Refused |
| +4 weak, wide-T wins 15 more, or 90 | **Passes by the plan** | Passes. The plan says that this limit hardly bites; here it is seen. Look at his figure |
| +4 weak, one strong file alone wins 1 more | Refused | Refused |
| The strangers 1 worse, `big-tree` 3 better | Refused | Refused, the strangers named |
| The bad bot gets through, or the ruler doesn't see the thinking | Says nothing | Says nothing |
| A machine's rows missing | No verdict | `learned-2: 100 of 150 sessions are here` |
| Rows there twice, the same | As if once | As if once |
| The same session with two figures | Refused | `session 7 was played twice and came out different` |
| Another commit, another file, a session too many | No verdict | No verdict |
| Two candidates: one wins and the other loses, either way round | Each by itself | Each by itself. A's page beside B is line for line the page of A alone |

What today's best is worth over the bot without thinking, in `settings.json`, agrees with `../thinker/RESULTS_FIVE.md` figure by figure, signs included, and wide-T's over the fixed file with `../fourth/RESULTS.md`. The strong files' there is 2.87 ± 0.16 against +2.85 ± 0.13 on that page. The weak kinds' over the fixed file I couldn't find written anywhere, so they are **not checked**. By chance (`verdicts.py 6`): a bot that is level passes 0 times in 6,000, one that is truly at a limit 3 times in 100.

**Two candidates (`verdicts.py 4 5 8`).**
- **A's page is line for line the page of an exam where A sits alone,** whether B wins, is level, is 30 better or loses at every table and to both attackers. B's page is too, but for one line that is meant: the number of tries, which counts A. The one case where a page depends on the shared ruler is finding 3.
- **One candidate's rows can't be missing by themselves.** Both sit in every row, and the settings in the rows say both words; `WORDS_B=` counts in a practice alone. A session that is missing is missing for both, and then neither gets a verdict.
- **If B's rows are broken, A gets no verdict either.** B said something else than it played, or came out different where a part is played again: `No verdict` for both. That is the strict side. Rows made by hand without B's arm stop the reader with `IndexError`, which tells nobody what is wrong, but no figure comes out.
- **If somebody had put the two arms in each other's place, nobody would see it:** a row doesn't name its arms. The program always writes them in one order.

**2. Too early, twice, or in one's own favour?** Not too early: while a row that decides is missing, the page has no figure at all, for one candidate or two, and `errors` refuses counted rows. Not by order: the rows are sorted by number. Reading twice gives the same page. In one's own favour: findings 5 and 6 are the two ways left. A second candidate is a second try on the same cards, and the plan says so.

**3. What goes wrong unseen on a free machine?**

| | What happens |
| --- | --- |
| Another commit | Refused at the start, and again by `collect` and by the reader |
| Another file | Refused at the start since dcdb3f9fe, and by the reader |
| Older work on the branch, clashing with the kit | It stays in the history; the kit is the commit's to the letter (`machines.sh older`) |
| A share played twice, or cut otherwise | The same to the last digit. Tried with the real engine and two candidates at `formula-1`, `small-1`, `alone-small-1` and `fcpa6`: 8 sessions in one call, in halves with 3 threads, and one alone with 1 thread (`cuts.py`) |
| Every session is somebody's | Yes, once, for 6 to 30 machines, one candidate or two (`verdicts.py 7`) |
| A container that dies in the middle | A new one with the same line took back 15 of 16 pieces from the branch and played the rest (`machines.sh container`) |
| A push that fails at the end | **Unseen on the machine,** finding 2 |
| A crash | **Seen late,** finding 4 |

**Not tried:** the real files, the memory that they take with two candidates, and another kind of processor. The rows of the parts played twice would show the last one.
