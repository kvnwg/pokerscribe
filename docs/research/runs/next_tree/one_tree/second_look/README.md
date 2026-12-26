# The fresh reader's second look at the training kit, and what is decided on it

**26 December 2026, 08:30 UTC, on commit 6929480fd of `claude/next-tree-1`. Its verdict: go with changes.** The same reader as at 07:36 UTC (`../REVIEW.md`). It read the code and the pages, and it tried ways to lose the finished file on
the real `control.py` with a stand-in for Google. $0, nothing launched.

**In short:** the watchdog, the tests and `wide` in the code are closed. **Four rare ways are left in which a finished file is deleted with its machine,** and three lines on the page need a number settled before the readings come.

## 1. The finished file: four ways are left

The supervisor's side is right. But `recover` looks for the list of unsent files only in `state.json`, and four ways end without one:

| | What happens | Where |
| --- | --- | --- |
| a | **`stop`, then `recover`** (probably the likeliest). A run that is done but not uploaded leaves no `state.json`, so the stop counts as "finished" | `tools/cloud/control.py:371`, `1061`, `1072` |
| b | **The extra start sends no report for 30 minutes.** `recover` itself writes "failed" without the list, and the next `recover` deletes | `control.py:1081` |
| c | **The extra start's setup or supervisor fails.** The same result | `tools/cloud/vm/startup.sh:53`, `254` |
| d | **A Spot stop during the last upload, then 30 failed starts.** The last word is "preempted", not "unsent", so a new machine replaces the old one | `supervisor.py:1965`; `control.py:403`, `1109` |

And `cleanup` doesn't warn about a run that is done and unsent (`control.py:1219`).

**Decided: all of it is mended before any launch.** `recover` deletes only after a final state that the supervisor itself wrote (`session` isn't null) and that has no list of unsent files. A finished run stays "unsent" when it goes down. `cleanup`
reads `status.json` too. The reader's tries stand here as `paths_1.py.txt` and `paths_2.py.txt`: they become tests in `tools/cloud/tests` and have to pass. In doubt the disk stays: a day of a stopped disk costs cents, the file costs $5.

## 2. The watchdog: closed, but for one case

Loads, saves, card tables and matches are safe. But a trainer that waits for room on the disk may be silent for an hour and doesn't hear a stop (`engine/crates/blueprint/src/train.rs:869`). It would be killed after 18 minutes and lose what it did
since its last save. **Decided:** it prints a line every minute while it waits. That changes no number of the training.

## 3. The conditions: one list, the same in both places. Three numbers were open

- **Condition 5 didn't say which row of `chances.py` counts.** With a lead of exactly 0.5 at 60 card groups the exam takes the file 0.56 of the time if nothing more is lost on the way to 200 groups, and 0.17 if half is lost. **Decided on 26 December,
  08:35 UTC, before any reading: the row in the middle counts, "a quarter of it is lost", and it has to say 0.50 or more.** That asks for a lead of about 0.67 at 60 groups. Why the middle: finer cards take from the lead, but the full-size training
  gives each card group about 2.5 times as many rounds as the finer-cards test does (4.1 million of today's tree against about 1.6), and that speaks for the bigger tree. The two other rows stand beside it on the page and in the owner's lines.
- **Condition 4 left out its error,** 0.22 from one pair, so a true lead of 0.3 would pass 1 time in 5. **Decided:** it is read over both machines that play it (this kit's and `claude/shared-tree-lines-3`), the error stands beside the figure, and the
  sentence that 0.5 is "where the exam becomes a fair bet" goes.
- **The owner's line 3 gave `wide`'s chances only.** `six` is the first choice, and the one figure so far says that the exam would refuse it 99 times in 100. That goes into line 4, until the long test's own figures take its place.

## 4. `wide` in the code: closed

## 5. New: two lines of `LAUNCH.md`

- Line 103 says "start `recover` again" after `NOT deleted`. That never starts the machine, `resume` does.
- Line 102 says 15 minutes and $0.40 for the extra start. It first downloads the last saved state again (`supervisor.py:1152`). The reader's estimate at 75 MB a second: 25 minutes and $0.65, for `wide` 40 minutes and $1.30.
