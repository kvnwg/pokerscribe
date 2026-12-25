# The fourth exam: is the next council better than today's, on the same file?

**Written on 25 December 2026, before any code of this kit and before any judging hand. $0 so far.** The manager launches it, only after the next council has passed its own tests (`../../council/next_version/PLAN.md`) and the owner has said yes.

**The question.** Our best bot is the file `big-tree` with today's council on top ("V0": the frozen page `../outside/council-pays-first.json`, option for option). Is the same file with the next council ("V1") better? To beat the plain file isn't
enough: V0 does that by 12.77 ± 0.53 at the weak tables. So **V1's "today's best" is the bot with V0**, in the same seat, on the same cards, in the same sessions, at every table.

| Who | What it is | What it does here |
| --- | --- | --- |
| `new-council` (V1) | `big-tree` with the next council | The only version that gets a verdict |
| `big-tree-council` (V0) | `big-tree` with today's council | Today's best. It sits in V1's seat at every table of V1 |
| `big-tree` | The plain file | Sits beside them, so that V1 can be read against R+ in two steps. It gets no verdict |
| `r-plus` | The fixed file, as in every exam | The second limit, and what the attackers are read against |
| Strong files | `big-tree`, the small stranger, our second stranger, the outside bot | Five of each at a table. Both seatings |
| Weak tables | `formula`, `amateur`, `learned` | New players every session |
| Attackers | fcpa6 100,000 deals, wide-T 22,000 | Against V1. What they can say about it: below |
| Known bad files | `thinker`, `big-pot`, `likeliest`, `cut`, and `twin` | The exam's checks on itself, as before |

## The rules are the exam's rules

All of them are in `tools/exam/read.py`. None gets softer.

| | |
| --- | --- |
| A clear win | V1 minus V0 is at least 2.5 standard errors above 0 in test 1, and again in test 2 on fresh cards: among strong files, or over the three weak kinds together |
| Strong files, and strangers alone | Not shown to lose more than 0.75 bb/100, error included, against V0 and against R+ |
| Each weak kind | Not shown to lose more than 2, error included, against V0 and against R+ |
| The other seating | One strong file among five of V1 may not win more than 0.75 more than among five of V0, or of R+, error included |
| Attackers | At most 10 (fcpa6) and 20 (wide-T) more than from R+, error included |
| BR6 | Doesn't run on a council (the owner's rule). It still checks the exam itself on `likeliest` and `cut` |
| The exam itself | The known reading comes out the same, the bad files are refused, `twin` reads exactly 0, nobody makes an illegal move |

**How V1 is read.** Against V0 in one step, from their own shared sessions. Against R+ in two steps, as in the third exam: V1 minus the plain file on the few sessions, and the plain file minus R+ on its many.

**What the code assumed until now, and what has to change:**

| Where | What it assumed | The change |
| --- | --- | --- |
| `read.py`, `measured` | A council's "today's best" also sits at the plain file's own tables | If it doesn't, that figure is read in one step. R+ stays in two |
| `job.py`, `check_config` | The row it is read through has the same "today's best" | A row that gets no verdict may have its own, if V1's sits in V1's own sessions |
| `make_config.py` | Today's best is a plain file | A config of its own for two councils. `BEST` stays the plain file for new files |
| `b0.py` and the pages | Nothing. They take the name from the config | Only a test |

The configs of the finished exams stay the same to the last byte.

## Three points for the manager

**M1. One rule doesn't fit two councils: "full size".** A question counts as measured in full when its error is 0.22 or less in each test. At the weak tables two councils would need about 10,000 sessions a kind for that, almost 3 hours of the machine. So
with less, "no clear win" can't become "don't adopt" by itself; the reader says "not yet".
**My proposal, the stricter reading:** the sizes on this page are the full size of this exam. Once all of it is played, **every answer but "adopt" is a no.** V0 stays, nobody plays more cards, and nobody tries again on other seeds. `prepare.py result`
says so. The reader's own words stay as they are, and nothing can pass that wouldn't pass before.

**M2. The attackers stay in for V1.** Leaving them out isn't free: the rule says that a version whose attackers are missing is never adopted. So we would need a softer rule first, and I propose none.

| Choice | Minutes | What it brings |
| --- | --- | --- |
| **They play V1 in full, as in every exam (my recommendation)** | About 1 to 2, $0.04 | No rule changes. It shows that V1 with empty notes still plays the file, so a mistake in its new code would show |
| A short reading | It is one already | The attackers stop at the first look that settles it. In the third exam a quarter of the deals was enough |
| Left out for V1 | Saves 1 to 2 | Nobody could be adopted, or the rule gets softer |

`likeliest`, `cut` and R+ meet the attackers anyway (about 5 minutes), because the exam checks itself on them. The plain `big-tree` doesn't meet them again: the third exam read it.

**M3. The limit at each weak kind is against V0 now, and it can stop a good version.** The lab saw "no extra bluffs" 24 ahead at `formula`, 12 behind at `amateur` and 2 behind at `learned` (80 sessions a kind, not significant, `../../council/room_safety/README.md`). If V1 truly
loses more than 2 to V0 at one kind, the exam refuses it, however much it wins on average. I leave that rule as it is. The council's own rented test sees it before we pay.

## What this exam can't see, and what each card says

These sentences stand on V1's card whatever the verdict. The figures in them come from the settings page.

1. **The two attackers are strangers to the council in every hand.** Its notes are empty, so nearly always the file underneath plays. "Passed the attackers" is a sentence about `big-tree`, not about V1.
2. **Who holds our file, knows the council's rule and fakes weakness didn't sit here.** That was played before this exam, by another session, on the real file: what the two attackers win a hand from five open councils, what an open hand costs a faker, and the best trick over a session with its upper bound.
3. **An attacker who plans ahead for the council played nowhere.** What he could win is unknown.
4. **No real people sat here.** Tables of single real people are the council's own test, with its own figures.
5. **V1 and V0 never sat at one table.** They took the same seat, one after the other.
6. **One of V1's models comes from the same maker as each weak kind here.** A lead that lives from that shows here and not against real people.

## V1's name and words

They come last, from the session that builds V1, on one page, `settings.json` in this folder:

| Field | What goes in |
| --- | --- |
| `council` | "yes" once V1 may sit. On "no" the kit makes no config |
| `options` | V1's whole name, all options with its price |
| `frozen in` | The commit in which that was frozen |
| `council's code` | The mark of the engine's code that was seen to play V0's very hands, and V1's |
| `label` | What V1 is, in its makers' words, from before the exam |
| `strikes` | What the two attackers win a hand from five open councils of V1, and what an open hand costs |
| `fakes weakness`, `how` | The best trick over a session with its error, and what it was. Its upper bound must be under 5, or the kit refuses |
| `own tests` | Where the council's own tests are, and what they said |
| `owner on memory` | The owner's words on point 2 above |

**While one field is empty, the kit makes no config and says which one it is.** It also refuses words that the engine on main doesn't know. Until V1 is there, a stand-in plays: the average without extra bluffs, `agree=off&bluffs=off` with `pays=0.15`.

## Sizes, time and price

**These are first sizes, from the third exam's figures. A pilot on this container measures how far V1 and V0 lie apart in a session, and how long V1 thinks. Its figures replace these the same hour.**

| Sessions of 300 hands, each test, each table | `big-tree` and R+ | V1, V0, `big-tree` and R+ |
| --- | --- | --- |
| Strong files (4 tables) | 15,000 | 600 to 900 |
| Weak tables (3) | 18,000 | 1,200 to 1,500 |
| The other seating (4 tables) | 15,000 | 300 |

`c4a-highcpu-64`, Spot, $1.53 an hour. The first five rows are the third exam's, which took 82 minutes in all where its plan said 86.

| Part, in this order | Minutes |
| --- | --- |
| Start, build, the known reading, the files | 15 |
| The plain file's tables, and the exam's checks on itself | 9 |
| The attackers | 5 |
| BR6 against R+, `likeliest` and `cut` | 26 |
| The two councils' tables | 64 to 75 |
| **The whole run** | **about 120 to 130, $3.05 to $3.30** |

## The chances

**First figures**, for 1,200 sessions a weak kind, if V1 and V0 lie 35 to 45 bb/100 apart in one session at the weak kinds, 7 among strong files and 9 in the other seating. The pilot's figures replace these.

| True lead of V1 over V0 at the weak tables, the same at each kind | 2 | 3 | 4 | 5 | 7 |
| --- | --- | --- | --- | --- | --- |
| Adopted | 0.50 | 0.90 | 0.94 | 0.94 | 0.94 |

| True loss of V1 to V0 among strong files, with a lead of 5 at the weak tables | 0 | 0.25 | 0.5 |
| --- | --- | --- | --- |
| Not adopted | 0.06 | 0.38 | 0.87 |

## What the answer means, fixed now

| The page says | What we then have |
| --- | --- |
| adopt | V1 clearly beats V0, twice on fresh cards, and breaks no limit. **Our best bot becomes `big-tree` with V1**, once the owner says yes. New files are still compared with the plain `big-tree` |
| don't adopt | It breaks a limit, or it has no clear win. V0 stays |
| not yet, and everything was played | Read as a no (M1). V0 stays |
| not yet, and something is missing | No answer. The page says what is missing. V0 stays until it is there |
| (the exam itself is at fault) | No answer about anybody. The owner hears it first |

No second try on other seeds. A win over V0 at the weak tables is a win over weak players, never "stronger among strong players".

## B0's part

After the exam, B0 plays the first 1,000 sessions of the same weak tables on a free container (`tools/exam/b0.py`), $0, about 20 minutes. The page sets it beside V1. The command will be in `LAUNCH.md`. That it works with two councils is checked in the small whole run.

## Seeds

- **Judging seeds, never used: 1,316,722 (test 1), 1,316,723 (test 2), 1,316,724 (attackers and BR6).** Nobody touches them before the exam.
- **The pilot and the small whole run: tuning seeds that were used before**, 1,316,654 to 1,316,657. The figures from them say nothing about any full-size file.
- The folk's sealed people (1,317,861 to 1,317,880) and the held-out tables stay shut.

## The small whole run

The whole job from start to end on a free container, with small files, stopped once in the middle and started again. **A stand-in has to be made like the real thing**, which the third exam learned the hard way: the one for `big-tree` is in the tree `six-mwi` with merged limps, 128 hands a deal,
lean storage, ten card groups. Its result goes here.

## A new file of ours in the same exam ("F"), off

A second switch, off by default, only once everything above is done. The rule for it, fixed now:

- **F alone** is measured against plain `big-tree`. Only that row can say that F is better.
- **F with a council** carries V0, the very council of today's best bot, and is measured against today's best bot. So the only difference is the file, and the council can't win for it.
- F with V1 is a pair that was never played together. It needs the manager's word first.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| The attackers meet V1 with empty notes | **Unknown to this exam** | The strikes and the best trick on the real file, before it |
| Two councils play few sessions | Nothing to play. A true lead under about 2 is seen less often than not | The table above. A miss keeps V0, so it costs a version and no strength |
| It passes the weak tables with a true loss of up to about 1 at one kind | That much at that kind | The limit of 2 with the error in it |
| It passes among strong files with a true loss of up to about 0.5 | That much | The limit of 0.75 with the error in it |
| The outside bot answers through our own reader | None: the same bot to the last digit | `../outside/PLAN.md` |

**Coverage.** Four strong files with other menus or other cards, weak players of three kinds, two attackers with bets off the menu. No real people, and no attacker who knows the council: both are tested before this exam.

## Times

| What | Hoped for | Now |
| --- | --- | --- |
| This page | 11:00 UTC | |
| Config, reader and tests | 12:30 UTC | |
| The small whole run passed | 13:30 UTC | |
