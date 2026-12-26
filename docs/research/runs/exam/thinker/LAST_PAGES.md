# The pieces for the last pages of `C` and `D`

**26 December 2026, 19:55 UTC.** `D`'s first page is read ("ready to adopt, strangers missing", the manager, 19:51 UTC), `C`'s too since 13:33. Both last pages wait for our own two strangers' parts and a few rows of `tiny`. The bigger stranger's small form should lie in the private store at about 20:20 UTC. $0. `tiny` 80-99 is in since 19:51. Every other session that is missing stands here exactly once (checked by a program). Nobody opens a row, and nothing about either bot is chosen or changed before both last pages are read.

**Three rounds.** Round 1 needs no missing file: it starts now. Round 2 starts on each machine the minute the bigger stranger's file and his sha256 are there. `C` comes first, on the nine machines that have `C`'s program built. The other ten begin with `D`. Round 3 is the rest of `D`, on the nine when `C` is done.

If the file is on the machines at 20:25: `C` whole at about 20:55, `D` at about 21:20 (estimated from the seconds measured in the first pages; no allowance for a stop).

| Machine | Round 1, now: `D` | Round 2, when the file is there | Round 3 |
| --- | --- | --- | --- |
| 1 search-road-1 | `tiny` 120-143 | **C** `second-1` 0-166 | D `alone-second-2` 12-27 |
| 2 exam-four-1 | `tiny` 284-299 | **C** `second-2` 0-166 | D `alone-second-2` 28-43 |
| 3 better-reading-1 | `tiny` 164-187 | **C** `alone-second-1` 0-47 | D `alone-second-2` 44-59 |
| 4 anchored-1 | `tiny` 188-211 | D `second-1` 0-99 | |
| 5 one-bot-lines-amateur | `tiny` 300-315 | **C** `alone-second-1` 48-95 | D `alone-second-2` 60-79 |
| 6 search-road-lines-2 | `tiny` 212-235 | D `second-1` 100-199 | |
| 7 search-road-lines-1 | **stop at once** (below), then `small-2` 124-159 | D `alone-second-1` 156-166, `alone-second-2` 0-11 | |
| 8 shared-tree-lines-4 | `tiny` 236-259 | D `second-1` 200-249, `second-2` 0-47 | |
| 9 cheaper-safety-1 | go on with `small-1` 4-163, then `small-1` 224-249 | **C** `alone-second-1` 144-166, `alone-second-2` 0-23 | D `alone-second-2` 100-115 |
| 10 quick-bot-1 | **stop at once** if it is at `learned-2`, then `alone-small-1` 0-31 | **C** `alone-second-2` 24-71 | D `alone-second-2` 116-131 |
| 11 shared-tree-lines-2 | go on with `alone-small-1` 32-79, stop there | D `second-2` 148-249 | |
| 12 big-pots-1 | go on with `alone-small-1` 100-135, then `small-2` 0-3 | **C** `alone-second-1` 96-143 | D `alone-second-2` 80-99 |
| 13 week-bot-1 | go on with `small-2` 4-123, stop there | D `alone-second-1` 0-35 | |
| 14 pluribus-yardstick-1 | go on with `alone-small-2` 0-27, then `alone-small-1` 80-99 | **C** `alone-second-2` 72-119 | D `alone-second-2` 132-147 |
| 15 people-kind-1 | go on with `alone-small-2` 28-63, stop there | **C** `alone-second-2` 120-166 | D `alone-second-2` 148-166 |
| 16 exam-thinker-lines-6 | `small-1` 164-223, then `alone-small-2` 64-79 | D `second-2` 48-147 | |
| next-tree-lines-2 | `tiny` 260-283 | D `alone-second-1` 36-79 | |
| next-tree-lines-4 | `alone-small-1` 136-166, then `alone-small-2` 80-95 | D `alone-second-1` 80-119 | |
| shared-tree-1 (from 20:30) | nothing | D `alone-second-1` 120-155 | |

**Machine 7 can stop at once.** `alone-copies-1` and `copies-2`, all it had left, are whole from other machines and are on the first page already. So is `learned-2`, which machine 10 would play again.

## Commands

**1. First of all, now, on every machine: the bigger stranger's card tables.** They need no file. Where they are there already the line only checks them. On a machine that plays, beside it:

```text
cd ~/thinker-judge-D && EXAM=D W=~/thinker-judge-D-rows CARDS=second nice -n 19 bash docs/research/runs/exam/thinker/kit/kit.sh
```

**2. A piece of `D`**, in the folder and with the words of the machine's own start (commit b0fd914f9; `next-tree-lines-2`, `next-tree-lines-4` and `shared-tree-1` as for their pieces this afternoon):

```text
cd ~/thinker-judge-D && EXAM=D W=~/thinker-judge-D-rows SHARE=120-143 PART=tiny setsid nohup bash docs/research/runs/exam/thinker/kit/kit.sh > ~/piece.txt 2>&1 < /dev/null &
```

**3. A piece of `C`**, in `C`'s own checkout (commit 0a654b59c, nothing pulled), **without** `EXAM=` (and without `W=`, unless `C`'s exam had one there):

```text
cd ~/thinker-exam-code && env -u EXAM -u W SHARE=0-166 PART=second-1 setsid nohup bash docs/research/runs/exam/thinker/kit/kit.sh > ~/piece-C.txt 2>&1 < /dev/null &
```

**4. When the bigger stranger's file comes:** fetch it under another name and move it to `~/bots/second/strategy.bps` when it is whole. Then his sha256, in every checkout that plays him (`~/thinker-judge-D`, and `~/thinker-exam-code` on the nine):

```text
git fetch origin claude/exam-thinker-1 && git checkout origin/claude/exam-thinker-1 -- docs/research/runs/exam/thinker/kit/small_forms.json
```

If the kit says "is another file", the sha256 isn't on this branch yet or the file isn't whole: wait a minute, the same again.

- **"Go on with X, stop there":** let the program run until its log names the first session after X, then stop it. What is whole stays. Nothing is lost by a machine that is past its mark: what is played twice counts once and has to come out the same.
- **Two pieces in a row** can stand in one line: `SHARE=... PART=... bash KIT && SHARE=... PART=... bash KIT`.
- **Not the machine's own start line any more.** It would play again what others have now.
- **Push after every round,** `kit.py pack` first, as always: `EXAM=D W=... python3 docs/research/runs/exam/thinker/kit/kit.py pack` into the branch's `kit/rows-D/`, and `C`'s without `EXAM=` into `kit/rows/`. Headline: "LAST PAGES, machine N: ROUND 1 DONE, unread", for the nine after round 2 "LAST PAGES, machine N: C's PIECE DONE, unread".

## After that

1. **`C`'s last page first:** gathered from the branches, counted with `kit.py times`, read once with `kit.py` of 0a654b59c.
2. **`C`'s answer goes into `D`'s settings** (`"against"`, one line, one commit), with the hole finder's line for `D` and `D`'s test with the patch, before `D`'s last page is read. `D.md` names the commit that reads.
3. **`D`'s last page,** once, when every row is there.
