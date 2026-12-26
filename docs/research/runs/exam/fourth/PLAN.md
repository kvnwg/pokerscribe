# The fourth exam: is the next council better than today's, on the same file?

**Written on 25 December 2026, before any code of this kit and before any judging hand. $0 so far.** The manager launches it, only after the next council has passed its own tests (`../../council/next_version/PLAN.md`) and the owner has said yes.

**READY FOR THE PR: 63e43901f** (25 December 2026, 14:37 UTC; this line and one sentence in `LAUNCH.md` came after it). Main up to #396 is in it. All tests of the exam and the council pass, also with the settings page filled in for V1 and for V1b, with and without the sealed people. The settings page says "no" and stays so until council-1 has said GO ON. Then one small pull request is left
(`LAUNCH.md`, "The last small pull request"). If council-1 says STOP, there is no exam, and this kit is parked for the version after.

**NOT BOUGHT** (the manager, 25 December 2026, 23:27 UTC). V1 stood at -2.1 ± 2.1 at the amateurs and would have passed that limit about one time in four. V2 was behind there by 4.4 ± 1.3. The council with two files got a chance of 0.10 in this exam (`../../council/next_version/council_3/README.md`, "PARKED"). The kit waits for a version that passes the lab. The last code proof is made then.

**THE NEXT LAUNCH: `five` ALONE, AND `five` WITH TODAY'S COUNCIL (26 December 2026).** The kit runs for a new file now, without a next council. What this page says about V1 doesn't sit there. What counts for it: "A new file of ours in the same exam", "Three steps" and "The small whole run with a new file and no next council", all below. The table of what really runs is on top of `LAUNCH.md`: `one-tree-....bps` with 200 / 200 / 200 card groups, read with `tiny-first` as `big-tree`, judging seeds 1,316,722 to 1,316,724, cap $4.50.

**THE OWNER'S YES TO THE THREE STEPS: 26 December 2026, 19:30 UTC, "yes to all three", given in the manager's chat.** No judging hand had been played, and `five` was still in its training.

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

**Answered on 25 December 2026, 10:45 UTC, before any judging hand: yes to all three, as proposed here.** M1: the sizes on this page are the exam's full size, every answer but "adopt" is a no, and there is no second try on other seeds. M2: the attackers play V1 in full. M3: the limit of 2 at each weak kind stays, against V0 and against R+.

**M1. One rule doesn't fit two councils: "full size".** A question counts as measured in full when its error is 0.22 or less in each test. At the weak tables two councils would need about 12,400 sessions a kind for that, more than 3 hours of the machine for these tables alone. So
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
loses more than 2 to V0 at one kind, the exam refuses it, however much it wins on average. I leave that rule as it is. The council's own rented test sees it before we pay. **The manager's bigger look says that this is what V1 is up against** ("The launch's rule", below).

## What this exam can't see, and what each card says

These sentences stand on V1's card whatever the verdict. The figures in them come from the settings page.

1. **The two attackers are strangers to the council in every hand.** Its notes are empty, so nearly always the file underneath plays. "Passed the attackers" is a sentence about `big-tree`, not about V1.
2. **Who holds our file, knows the council's rule and fakes weakness didn't sit here.** That was played before this exam, by another session, on the real file: what the two attackers win a hand from five open councils, what an open hand costs a faker, and the best trick over a session with its upper bound.
3. **An attacker who plans ahead for the council played nowhere.** What he could win is unknown.
4. **No real people sat here.** Tables of single real people are the council's own test, with its own figures.
5. **V1 and V0 never sat at one table.** They took the same seat, one after the other.
6. **One of V1's models comes from the same maker as each weak kind here.** A lead that lives from that shows here and not against real people.

**Point 3 is being worked out now,** by another session on a lab file, $0 (`../../council/planner/` on `claude/outside-base-1`, first parts at about 16:00 UTC). Its bar: what five councils cost beyond five plain files over a session of 300 hands has its upper bound under 5. The line for either answer, written before any of its figures (X the win, E its error, U the upper bound):

| What it finds | Point 3 then says |
| --- | --- |
| It holds | An attacker who plans a whole session ahead didn't sit here. Before this exam, on a lab file and not on this one, the best plan won X ± E bb/100 more from five of these councils than the best attacker wins from five plain files. Its upper bound U is under the 5 that was asked |
| A hole | **An attacker who knows our file, the council and its account, and plans a whole session ahead, wins X ± E bb/100 more from five of these councils than the best attacker wins from five plain files (on a lab file). 5 was the most allowed. So V1 doesn't become our best bot at this price, whatever this exam says** |
| Not finished yet | As it stands above |

- **"It holds" counts only at the price it was played with, or a higher one.** A booked blind buys 1 / (5 x price) open hands: 1.3 at a price of 0.15, but 2.2 at 0.09. The study plays V1 and V1b at 0.15 and V1b at its own lab price. Council-1 works out the price that sits here, on the real file. If that one is lower, the study has to be worked out again at it before this line may be used.
- **The scorecard prints point 3 from the code** (`new_council_beside` in `tools/exam/make_config.py`), and no field of the settings page changes it. Until that is changed, the card says "played nowhere" whatever the study finds, and the right line has to stand in `RESULTS.md` beside it.

## V1's name and words

They come last, on one page, `settings.json` in this folder. `prepare.py fill` writes most of it from the results of the council's own rented job (`LAUNCH.md`):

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
| `sealed people first`, `word on them` | "no" and empty. The manager may turn it on at the launch: "The sealed people first", below |

**While one field but the last is empty, the kit makes no config and says which one it is.** **The council's words stand in one place only, `options`.** To let another council sit is a change of this page and of nothing else. It takes only the words that an agent's name may hold (`agree`, `bluffs`, `folds`, `calls`, `weak`, and a fifth or sixth letter in `kinds`), and refuses them while this checkout's engine doesn't know them: V1's code comes to main first. `bluffs=agree`, extra bluffs only if all four kinds agree, is allowed too, and main's engine knows it since 13:43 UTC. **V1 is the average without extra bluffs, `agree=off&bluffs=off`** (`../../council/next_version/PLAN.md`), and V1b is the same with the bluffs that all four kinds agree on. Until council-1 has chosen, a stand-in plays in the tests and in the small whole run: V1 with a made-up price, `pays=0.15`.

## If a third form comes

**The lines are in** (25 December 2026, 17:10 UTC, the manager's order of 16:28). The page's list takes `shy=` and `debts=`, and the engine knows both. The folder `council_1` or `council_2` is taken by what the results say. The card has a sentence for each new word. **No form is filled in, so the launch still refuses.** Two things were found on the way and are repaired:
`fill` would have crashed if the best trick had put one form out, because it asked for that form's hands; and it asked the first job's reader whatever the results were. V2's own job is `../../council/next_version/council_2/`, a copy with notes of its own for such a form. What follows is the page as it was written at 15:45.

The manager asked on 25 December 2026, 15:26 UTC. Real people call huge bets less often than our models think (`../../council/big_bets/README.md`), and a form with a correction for that is being built ("V1c"). **The exam is held until it is read. What would refuse it here, and what is the smallest change?** Tried on a stand-in of the council's job, first with a made-up word and at 15:44 UTC with the real one, as it was learned: `shy=` and 24 numbers, six for each kind (`big_bets/learned.txt` on `claude/better-reading-1`). Its check isn't read yet. No code is changed yet.

| What says no today | Where | The smallest change |
| --- | --- | --- |
| "options: shy=... isn't allowed here" | `tools/exam/make_config.py` 411, `NEW_COUNCIL_MORE` | One entry: `shy`, and what it may say (six numbers with colons, for all or for each kind) |
| "the engine in this checkout doesn't know shy" | `make_config.py` 474, which reads the engine's own list (`WEIGHED`, `engine/crates/council/src/agent.rs` 729) | None here. Today `shy=` is for trials only. The form's makers put the word into that list, and their code comes to main first |
| "known.json belongs to other forms" | The council's job, `council_1/prepare.py` 72 | The job's own turn, below |
| "THE COUNCIL'S CODE IS ANOTHER ONE" | `prepare.py` 99 in this folder | None in the code. The proof again, then the new mark into `settings.json` |
| "already holds a council" | `prepare.py` 129, only if somebody has filled the page from council-1 | **Don't run `LAUNCH.md`'s command A on council-1's results now** |
| A test that knows the engine's words by heart | `tools/exam/tests/test_fourth.py` 115 | The word there too, and one more case for `fill` |

**Two more lines, which refuse nothing but would be wrong:**

- `prepare.py` 36 names the folder whose reader is asked. It has to name the new job's.
- `prepare.py` 38, `LABELS`: without an entry the card says only "Today's council with agree=off&bluffs=agree&shy=" and the 24 numbers. The entry should say in plain words that it expects fewer calls of big bets, and that this was learned from recorded hands of 2009.

**So this kit needs three lines and one test changed, and a few minutes.** With the word on the page's list and in the engine the config is made. Nothing else changes: the job, the reader, the sealed people, the chances, the sizes, the price of the exam and BR6 never look at the council's words.

**What the form's makers have to keep to, so that it stays so small:**

1. **One word, off if it isn't named.** Without it V0 and V1b play the very hands of today. If the correction went into the models themselves, today's council would be another one, and the exam would have nobody to compare with.
2. **No comma and no space in the word's value.** `shy=` has only colons, points and `_`, and passes. Any number changed afterwards makes another council, so they are frozen before its turn.
3. No clock and nothing drawn by chance: a session has to repeat to the last digit.

**The council's own job needs a turn for it** (`../../council/next_version/council_1/`). Its config is never changed once launched, so the turn is a copy of that folder under a new name:

| | |
| --- | --- |
| New | The forms in `steps.json`, the folder's name in it (five times), in `prepare.py` and in the settings example, `known.json` (one command, $0), a dry run |
| Seeds | New ones in `kit/play.py` 24 to 29, with their block in `seeds.json`. On council-1's own cards V1c would be read on tables whose answers are known |
| **One step has to change** | **`price`, `kit/play.py` 94 to 97.** It makes one set of notes for all forms with the same kinds, and takes the first new form's. With V0, V1b and V1c that is V1b. Notes hold how well each model foretold a player, and `shy=` changes what the models foretell. **So V1c's safe price would come from V1b's notes, and nothing would refuse it.** The cure: a form with `shy=` gets a set of its own (two or three lines and a test; the step then makes two sets, so it takes longer and costs a little more). With V0 and V1c alone V1c's price is right as it is, and only V0's own figure there comes from the wrong notes |
| Unchanged | The other steps and the reader. It takes any forms, by their names. The first new one is its base: **with V0, V1b and V1c in this order, V1c is chosen only if it is ahead of V1b by an error** |
| Price | About $1.70 with three forms, as council-1. About $1.40 with V0 and V1c alone (estimated), but then nobody sees V1c beside V1b |

**What the change can't bring along:**

- **The chance of 0.89 is V1b's.** V1c's comes from its own turn, through the same program (`chances.py by-kind`).
- **The study of the attacker who plans ahead played V1 and V1b.** For V1c it has to be played again, or its card says "played nowhere".
- **The proof of the code** takes about 15 minutes on four cores for V0 (`same_councils.py`, beside the small whole run that is on this session's container), and about as long for V1c, which plays four tables twice.
- **Every later merge that touches the engine makes another mark.** So V1c's code goes to main, then the proof, then the launch, and only then `claude/many-cores-1`.

## The pilot

$0, on this container, 25 December 2026, 10:48 to 11:03 UTC, before any size on this page was fixed. V1's stand-in, V0 and the plain file on a small stand-in for `big-tree` (tree `six-mwi`, ten card groups), a tuning seed that was used before (1,316,655).

| Table | Sessions | V1 minus V0, bb/100 | Spread of one session | V1 minus the file: spread | V0 minus the file: spread | The same in the second exam, full-size files |
| --- | --- | --- | --- | --- | --- | --- |
| `formula` | 40 | +11.1 ± 7.6 | 48 | 44 | 24 | 21 |
| `amateur` | 40 | +20.7 ± 7.0 | 44 | 50 | 26 | 27 |
| `learned` | 40 | +5.9 ± 5.4 | 34 | 43 | 28 | 22 |
| Five of a strong file | 24 | +0.3 ± 1.0 | 5 | 4 | 5 | 4 to 10 |
| Five of the plain file itself | 24 | 0 (they made the same moves) | 0 | 0 | 0 | |
| One strong file among five | 8 | 0.0 ± 0.1 | under 1 | under 1 | under 1 | 6 to 12 |

- **What it is for: the spreads and the time.** The leads are too noisy to say anything, and the file is a small one.
- **At the weak tables the small file is a fair stand-in:** today's council lies as far from its file there as on the full-size files.
- **Among strong files, in both seatings, these few sessions are too few for a good spread:** the council rarely leaves its file there, and then it counts. On the real file V0 lies about 5 from it in a session (the third exam: ± 0.06 after 7,200 sessions). I take 7 for two councils that leave it each in its own places, and 9 for the other seating, where the second exam had 6 to 12 against the file. One row below shows what happens if both are 1.4 times as large.
- **V1 thinks as long as V0** (0.96 to 1.04 of its core seconds). A council thought 5.1, 5.6 and 27 core seconds a session here among strong files, at the weak tables and in the other seating; the plan below reckons with the third exam's 4.6, 5.2 and 26.7. Nobody made an illegal move.

## Sizes, time and price

| Sessions of 300 hands, each test, each table | `big-tree` and R+ | V1, V0, `big-tree` and R+ |
| --- | --- | --- |
| Strong files (4 tables) | 15,000 | 600 |
| Weak tables (3) | 18,000 | 1,800 |
| The other seating (4 tables) | 15,000 | 450 |

`c4a-highcpu-64`, Spot, $1.53 an hour. The first rows are the third exam's, which took 82 minutes in all where its plan said 86.

| Part, in this order | Minutes | If the councils think 1.3 times as long |
| --- | --- | --- |
| Start, build, the known reading, the files (the outside bot's 28 GB too) | 15 | 15 |
| The plain file's tables, and the exam's checks on itself | 9 | 9 |
| The attackers | 5 | 5 |
| BR6 against R+, `likeliest` and `cut` | 26 | 26 |
| The two councils' tables | 91 | 118 |
| **The whole run** | **146, $3.72** | **173, $4.41** |

**The cap: $4.50**, about 176 minutes, so the run ends under it in both columns. The error at the weak tables is about 0.57 in each test. The council's own page asks for 0.75 or less.

## The chances

By simulation with the exam's own reader and V1's real row (`chances.py`), with the pilot's spreads among strong files and 42 bb/100 a session at each weak kind (the manager's 1,200 sessions, below; the pilot's 120 said 48, 44 and 34).

| True lead at each weak kind | 2 | 2.4 | 3 | 4 | 5 | 7 |
| --- | --- | --- | --- | --- | --- | --- |
| A clear win at the weak tables | 0.72 | 0.91 | 0.99 | 1.00 | 1.00 | 1.00 |
| **Adopted** | **0.70** | **0.88** | **0.98** | **0.97** | **0.97** | **0.98** |
| Adopted, if the two lie 1.4 times as far apart among strong files | 0.61 | 0.78 | 0.83 | 0.84 | 0.85 | 0.84 |

| True loss among strong files, with a lead of 5 at the weak tables | 0 | 0.25 | 0.5 |
| --- | --- | --- | --- |
| **Not adopted** | **0.02** | **0.23** | **0.87** |

- **In plain words: if V1 truly wins 4 more than V0 at each of the three weak kinds, this exam sees it and adopts it in 97 of 100 cases,** or in 84 of 100 if the two councils lie further apart among strong files than the pilot says. If it truly wins 2 more, about two times in three.
- **Nobody knows V1's true lead at these three kinds on the real file yet.** What the lab says, kind by kind, stands in the next section. The council's own rented job measures it before this exam is bought.
- **Why 1,800 and 450 sessions:** 1,200 a weak kind and 300 in the other seating would cost $0.70 less, but a true lead of 2.4 would then be adopted with a chance of about 0.6, or 0.47 if the spreads are the larger ones.
- **What can still stop a good version is the other seating,** if the spreads are the larger ones: its limit is 0.75 with the error in it. More sessions there are the dearest of all, because five councils think at that table.

## The launch's rule: the chance by kind

**The manager looked at the exam's three weak kinds** (25 December 2026, 1,200 sessions, both councils with all four kinds of model on a lab file, tuning seed 1,316,680; `../../council/next_version/EXAM_KINDS.md`):

| | `formula` | `amateur` | `learned` | Mean |
| --- | --- | --- | --- | --- |
| V1 minus V0 | +8.8 ± 2.1 | **-2.1 ± 2.1** | +11.6 ± 2.1 | +6.1 ± 1.2 |

**So the mean isn't what is in doubt. The limit at one kind is.** The exam refuses V1 if it isn't shown to be less than 2 behind V0 at `amateur`, and that limit stays (M3).

| The true lead at `amateur`, with +8.8 at `formula` and +11.6 at `learned` | Adopted | What stops it |
| --- | --- | --- |
| +2 | 0.97 | turned 0.02, wide-t 0.01 |
| +1 | 0.96 | wide-t 0.02, weak 0.01, turned 0.01 |
| 0 | 0.79 | weak 0.18, wide-t 0.02 |
| -0.5 | 0.57 | weak 0.42, wide-t 0.01 |
| -1 | 0.28 | weak 0.72, wide-t 0.02, turned 0.01 |
| -1.5 | 0.10 | weak 0.89, wide-t 0.02 |
| -2 | 0.03 | weak 0.97, wide-t 0.02 |
| -3 | 0.00 | weak 1.00, wide-t 0.02 |

**The rule (the manager, 25 December 2026, 11:42 UTC): the exam is bought only if its chance to adopt V1 is one half or more, worked out from the council's own rented job, kind by kind, with the errors of those figures in it.** The mean alone doesn't decide it. With the lab's figures above that chance is **0.26**, so with these the exam would not be bought. One command says it:

```bash
python3 docs/research/runs/exam/fourth/chances.py by-kind formula=+8.8±2.1 amateur=-2.1±2.1 learned=+11.6±2.1
```

**News from the manager, 12:28 UTC, no change of any rule: another form will probably sit here.** "V1b" keeps the extra bluffs that all four kinds of model agree on (`agree=off&bluffs=agree`). On 320 fresh sessions of the lab file it was ahead of V0 by +16.1 ± 4.1 at `formula` and +13.1 ± 2.7 at `learned`, and by about +2.4 ± 2.1
at `amateur` with the earlier look counted in. With these the chance is **0.89**. The council's rented job decides between V0, V1 and V1b on the real file, by its own rule. Wherever this page says V1, it means the form that job chooses.

**A question for the manager, not a change: more sessions at `amateur` alone?** The other sizes stay as they are.

| Sessions at `amateur`, each test | Adopted with a true 0 there | With a true -1 | With a true -2 | With the lab's figures and their errors | More minutes | More dollars |
| --- | --- | --- | --- | --- | --- | --- |
| 1,800 (this page) | 0.79 | 0.29 | 0.03 | 0.24 | 0 | $0.00 |
| 2,700 | 0.91 | 0.40 | 0.03 | 0.27 | 5 | $0.12 |
| 3,600 | 0.96 | 0.51 | 0.02 | 0.28 | 10 | $0.25 |
| 5,400 | 0.97 | 0.68 | 0.02 | 0.32 | 20 | $0.50 |
| 7,200 | 0.98 | 0.79 | 0.02 | 0.36 | 29 | $0.75 |

- **3,600 is the best buy:** a true 0 passes with 0.96 instead of 0.79, for $0.25. A true -2 passes no more often than before, so nothing gets softer.
- **It doesn't rescue the lab's figures.** They stay near 0.3 whatever is bought, because the doubt is in the lead itself, not in the exam.
- To take it is one number in one place: `TWO_COUNCILS` in `tools/exam/make_config.py` gets `"amateur": 3600`. The job, the reader and B0's part take a size of its own for one table already (checked). **It has to be decided before the first judging hand.** With the sealed people first the run would then take 166 minutes and $4.23.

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

After the exam, B0 plays the first 1,000 sessions of the same weak tables on a free container (`tools/exam/b0.py`), $0, about 20 minutes. The page sets it beside V1. The command is in `LAUNCH.md`, step 9. That it works with two councils is checked in the small whole run.

## Seeds

- **Judging seeds, never used: 1,316,722 (test 1), 1,316,723 (test 2), 1,316,724 (attackers and BR6).** Nobody touches them before the exam.
- **The second exam's kit could still ask for the same three seeds** (its version `fifth`, `../outside/LAUNCH.md`). It was never used, and after this exam it must not be.
- **The pilot and the small whole run: tuning seeds that were used before**, 1,316,654 to 1,316,657. The figures from them say nothing about any full-size file.
- **The folk's sealed people:** only seed 1,317,861, only once, and only by the manager's word ("The sealed people first", below). The others (to 1,317,880) and the held-out tables stay shut. The small whole run takes the folk's open seed 1,317,850 in their place.

## The small whole run

The whole job from start to end on a free container, with small files, the step before the exam included (12 tables of open people, and a bar that lets anything through). It is stopped twice and started again: once among the people, once among the councils' tables. **A stand-in has to be made like the real thing**, which the third exam learned the hard way: the one for `big-tree` is in the tree `six-mwi` with merged limps, 128 hands a deal,
lean storage, ten card groups.

**Passed: 25 December 2026, 12:14 to 13:28 UTC, $0.** On the branch's commit 58596e811 with the engine that had V1's words then (`claude/outside-base-1`, 45ca81c06).

| What was asked | What came out |
| --- | --- |
| The job from start to end | Exit 0, every step, the scorecards and the answer in words. 74 minutes by the clock |
| Stops | **Three, not two:** in the second block of people, in the councils' tables of test 1, and once by accident in the councils' tables of test 2 (my session's own time limit). Each ended with exit 75. Nothing finished was played again, and the run went on from its files |
| The people first | Three blocks of four open tables, read once, then the exam started by itself |
| The exam's checks on itself | "It is sound": the known reading came out the same (-2.95 ± 5.15), `thinker`, `big-pot`, `likeliest` and `cut` were refused, each by its own check, `twin` read exactly 0, no illegal move |
| Arms | Both councils, `big-tree` and R+ in the same sessions at every table of V1. Over V0 in one step, over R+ in two |
| The answer by the plan's rule | "isn't shown to be better, though everything was played", which is a no (M1). Right for so few sessions |
| B0 with two councils | `b0.py` played the council's six weak tables in 36 seconds, and its lines stand on V1's card. The command is step 9 of `LAUNCH.md` |

**The spreads of one session, for the chances above.** The stand-ins are small files, so no lead here says anything about the real ones.

| Table | Sessions | V1 minus V0 | One session's spread | Used above |
| --- | --- | --- | --- | --- |
| The three weak kinds | 96 each | +6.5 ± 2.7 | 44 to 45 | 42 |
| Five of a strong file: `big-tree`, the small stranger, the outside bot | 64, 64, 16 | -0.5 ± 0.6 | 0, 13, 4, together about 7.5 | 7 |
| One strong file among five: the same three | 16 each | -1.3 ± 1.3 | 0, 10, 12, together about 9 | 9 |

`amateur` was the one kind where V1 stood behind again (-4.0 ± 4.5, one error). That fits the manager's look.

## The small whole run with a new file and no next council

The exam that comes first has no next council: `settings.json` says "no", and only the new file sits, alone and with today's council. That is another job than the one that passed above: nobody opens people first, `big-tree` alone is the best file, and the answer is another text. `dry_run.py file FILES OUT.json NEW` makes it small.

- **The stand-in for the new file is in a tree of the candidates, not in `big-tree`'s.** The next file is `five` or `wide` (`../../next_tree/one_tree/README.md`). `five` shares copies between lines after the flop, so its file has another format, and its menu is written out as text. No exam has met either.
- One stop in the middle, among the councils' tables. Then B0, and the page with its answer.

**Passed: 26 December 2026, 11:58 to 13:26 UTC, $0,** on commit cf745cdff, with the reading of tiny bets as the exam will have it.

| What was asked | What came out |
| --- | --- |
| The job from start to end | Exit 0, every step, the scorecards and the answer in words. 89 minutes by the clock, on a file with shared copies (`five`, ten card groups, 4 million rounds) |
| The stop | One, 25 seconds into the tables where the councils meet one strong file. Exit 75, 117 finished files kept, and it went on from them. Nothing finished was played again |
| The exam's checks on itself | "It is sound": the known reading came out the same (-2.95 ± 5.15), `likeliest`, `cut`, `thinker` and `big-pot` were refused, each by its own check, `twin` read exactly 0. No illegal move at any of the 66 tables |
| Who sits | The new file, `big-tree` and R+ in the same sessions. The new file with today's council, our best bot, the new file alone and R+ in the same sessions |
| The answer by the plan's rule | "isn't shown to be a better file", and with today's council "not shown to beat our best bot". Right for so few sessions |
| What the card says about wide-T | The new sentence is there, and it was needed: wide-T won 204 ± 83 less from the stand-in than from the small R+, far under the limit |
| B0 | Played the six weak tables of each of the two rows in 79 seconds. Its lines stand on both cards |

No lead in it says anything about a real file: the stand-ins are small.

**Two short checks after it (13:28 to 13:46 UTC, $0):**

- **Main's newer engine (5abbccaf2, #428) plays the same.** It has faster search and other trainer code than cf745cdff. `big-pot` at its strong table (120 sessions), `thinker` at `amateur` (1,000 sessions) and wide-T's last 50 deals against the new file came out as in the run: every figure of the tables to the last digit, and every deal. Only clock times differ, and one sum for the record in its 17th digit. Not played again: the councils, whose own code didn't change.
- **A small file in the tree `wide` sits too:** seven pieces of a few hands each, alone, with today's council, in both seatings, beside the outside bot, and against both attackers. No error, no illegal move. The tree has since been chosen: it is `five`.

## Who reads tiny bets how (looked through on 26 December 2026)

Our best bot reads with `tiny-first` since 26 December (`../../council/FROZEN_TINY_FIRST.md`). `big-tree` and the new file get that word here, alone and under the council. R+, R4 and the strangers keep the old reading.

| Part of the kit | What it does with a file's reading |
| --- | --- |
| `prepare.py`, `b0.py` | Nothing to change. The first takes everything from the config. B0 has no file |
| The options of today's council | The same ones. The word belongs to the file under it |
| The mark of the council's code | Out of date since 25 December, and not asked while no next council sits. Before one sits: the proof again (`same_councils.py`), then the new mark. The build of 97198bb2 doesn't know the word, so the proof compares with one from dca0ab2f6 or later |
| fcpa6 | No difference: it never bets so small |
| **wide-T** | **The limit says little for the new file.** R+ doesn't have the word, and the word alone was worth 57.9 ± 3.3 on `big-tree`, which stood 1.2 ± 4.2 over R+ before. So `big-tree` is about 57 under R+ now, and a file up to about 70 worse than it would still pass. The rule stays as it is. The new file's card says this, so its figure is read beside -57 |
| `version()` in `make_config.py` | Still the old reading for `big-tree` and a new file. This exam doesn't use it |
| `../after/prepare.py`, the check for holes | The old reading too. Its attacker only bets what the tree knows, so the word shouldn't speak there (not tested) |

**Room for the new file on the machine:** the table under "Card tables of its own, if it has any", in F's part below.

## The code to be launched plays the councils' very hands

**Read on 25 December 2026, 13:30 to 14:29 UTC, $0.** The small whole run was played by the code that V1 had at noon. Council-1 (pull request #395) then changed the council's code: V1b came in. So main's engine played the councils again, each alone in the seat, at the small whole run's own tables on the same cards (`same_councils.py`; 14 tables a council, 448 sessions of
300 hands; the outside bot's tables are left out).

| Council | Played by | Against | What came out |
| --- | --- | --- | --- |
| V0, today's | The version it was frozen in (97198bb2) | The small whole run | The same to the last digit at all 14 tables |
| V0, today's | Main's engine | The small whole run | The same to the last digit at all 14 tables |
| V1 | Main's engine | The small whole run | The same to the last digit at all 14 tables |
| V1b | Main's engine | Itself, once with 4 and once with 3 threads, at four of the tables (176 sessions) | The same both times, no illegal move. Other hands than V1 in 133 sessions, than V0 in 168 |

- **V1b has no older version to be compared with.** It was written in this very code, and council-1 plays it with this very code. What stands here is that it is legal, that it repeats, and that it is a third council and not V1 or V0 under another name.
- The mark of that code was `6fb7f69f4c616221`.

**Read again later that day, 17:06 to 19:23 UTC, for the code that holds the next version's words** (`debts=`, `shy=`, a fifth kind of model), all off unless they are named. The whole proof is on `../../council/next_version/JOINED.md`.

| Council | Played by | Against | What came out |
| --- | --- | --- | --- |
| V0, today's | The joined code | The small whole run | The same to the last digit at all 14 tables |
| V1b | The joined code | Main's code, at seven of the tables (224 sessions) | The same to the last digit |
| V0 and V1b | The same code with the outside bot's new measuring switch from main (#403) | Main's code, 8 sessions at the seven tables | The same to the last digit at all 7 tables |
| V0 and V1b | The same once more with main's new trainer (#404) | Main's code from before all of it, 8 sessions at the seven tables | The same to the last digit at all 7 tables (19:58 UTC) |

- **The mark of this code is `37a69baa593ba117`.** It stands in `settings.json` as `council's code`. If somebody changes the council or anything it is built from, step 2 of the launch refuses.
- **It isn't the last one, so don't launch with it** (the manager, 19:36 UTC). Three more changes to the folders that it covers are on their way to main: the next tree's study (#406), the second file's kit, and perhaps the switch of two files. **When all of them are in, there is one more proof (`same_councils.py`) and one new mark,** just before council-3 or this exam. Until then step 2 of the launch refuses by itself.
- **25 December 2026, 23:35 UTC: the code has changed again, and the mark in `settings.json` is out of date on purpose.** The second file's kit (#408) and the council's bundle (a second file, `counts=now`, a diary; all off unless they are named) are in. The council's own tests
  hold that old names play the same hands on the test file, and 40 rows on the lab file say the same, but **that isn't this proof.** Before this exam or council-3 is launched, `same_councils.py` has to be run on the code as it then is, whatever the tests allow, and only then does `prepare.py code` give the new mark.

## The sealed people first, off

The council's own plan (`../../council/next_version/PLAN.md`, step 4) says that V1 must first win at 1,000 tables of real people whom nobody has met, read once. A machine of its own for that costs 17 minutes of start and end. So this run can play them first, on the same machine.

| | |
| --- | --- |
| The switch | `sealed people first` in `settings.json`, "no" today. On "yes" it needs the manager's `word on them`: who, when, and the commit V1 was frozen in. **Without it no config is made, and the machine refuses too** |
| What plays | The ten blocks of 100 tables from `tools/council/sealed.py`, with its own commands: V0 first, then V1, then plain `big-tree`, in the same seat on the same cards. B0 isn't played there |
| The reading | `sealed.py`'s own, once, when all ten blocks are there. V1 has to win more than V0 by 2.5 errors |
| **V1 doesn't win** | **The exam doesn't start.** No judging seed is touched, the run writes that line and ends well, and the machine goes away. V0 stays |
| V1 wins | The exam starts right after |
| A stop in the middle | Each block goes to storage when it is whole. None is played twice, and the answer is made once |
| Time and price | About 10 minutes more (8 core seconds a council and table, measured here on open people): **156 minutes, $3.97 in all.** If the councils think 1.3 times as long, 185 minutes and $4.72 |
| The cap | $5.00 instead of $4.50 while the switch is on, the most the manager allowed. If the councils are the slow ones, the exam's last tables would run into it, and the finished ones stay |

**It is a small program of its own, `tools/exam/people_first.py`, and not a part of the exam's job.** The exam's job and reader don't have a line about it: what decides on a version stays the code that three exams have used. With the switch off, the config is the same as without this program. When it is on, step 2 of the launch says so in capitals,
and stops if the settings file would start the exam without the people.

It asks about V1 only. A "no" there would stop a new file's exam too, so the kit refuses the switch while a new file sits.

## The clock on launch day

**With the sealed people first, about 161 minutes from the first command to the last table,** or 190 if the councils think 1.3 times as long. Launched at 20:19 UTC, the last table ends at about 22:55, or 23:25.

| In this order | Minutes | Together |
| --- | --- | --- |
| Steps 1 to 4 of `LAUNCH.md`, by hand (my guess, nobody has timed them) | 5 | 5 |
| Start, build, the known reading, the files | 15 | 20 |
| The sealed people | 10 | 30 |
| The plain file's tables, and the exam's checks on itself | 9 | 39 |
| The attackers | 5 | 44 |
| BR6 | 26 | 70 |
| The two councils' tables. Before the last one there is no answer about V1 | 91 | 161 |

**Before the first command** the settings page has to be on main: commands A to C, about 5 minutes, then the checks of the pull request, about 18 minutes in each of the last four, then the merge. That is about 35 minutes with steps 1 to 4. **So council-1's GO ON is needed by about 19:35 UTC for a launch before 20:20, with ten minutes to spare,** and council-1 (about 70 minutes) has to start by about 18:25.
If Google takes the Spot machine back after 20:20, step 6 starts it again. That is the same run, begun in time, but whoever launches should know it.

**If only 60 minutes are left until 20:20, nothing has to be left out.** Only the launch has to come before that hour, and it is ready after about 35.

**If the machine itself had only 60 minutes, there would be no answer.** What could go, and what goes with it (nothing here is changed, and the sizes are fixed before the first judging hand):

| Left out | Minutes saved | Price saved | What is lost |
| --- | --- | --- | --- |
| The sealed people first | 10 | $0.26 | No rule of the exam. But the council's own plan asks for them before any switch. Later, on a machine of their own, they cost about 27 minutes and $0.69, and the exam's judging seeds are used up even if V1 then fails there |
| The other seating with 300 sessions instead of 450 | 17 | $0.43 | V1b's chance falls from 0.89 to 0.84 (lab figures with their errors) |
| That, and 1,200 sessions instead of 1,800 at each weak kind | 26 | $0.67 | V1b's chance falls to 0.82. If it is truly level with V0 at `amateur`: 0.59 instead of 0.79 |
| That, and 200 in the other seating | 38 | $0.96 | V1b's chance falls to 0.72 |
| BR6 | 26 | $0.66 | The exam's check on itself. Without it the reader says "it can't be trusted yet", and nobody is adopted |
| The attackers | 5 | $0.13 | The same: a version whose attackers are missing is never adopted |
| Start, and the plain file's tables | none | none | They can't go. V1 is read against R+ through them |

- **Start, the plain file's tables and the attackers take 29 minutes.** That leaves 31 of 60 for the councils, with the people and BR6 both out: about 300, 900 and 100 sessions, a chance of 0.42 for V1b, and still no answer before BR6 is played. The launch's rule asks for one half.
- **What fits into 60 minutes is the sealed people alone:** about 27 minutes, $0.69, with the council's own reader (`tools/council/sealed.py`). This kit has no switch for them alone, because after a win its exam starts by itself.
- **If time is short, my order is:** first the other seating with 300, then 1,200 at the weak kinds. The people, BR6 and the attackers stay.

## A new file of ours in the same exam ("F"): `five` in the next launch, off until its page is filled

**The manager has said that these two comparisons are the right ones** (25 December 2026, 10:45 UTC). F with V1 needs his word first.

A second switch with a page of its own, `new_file.json` (`sits`: "no"). While it is off, nothing above changes. With it on, F sits twice:

| Row | What it is | Measured against | What a win says |
| --- | --- | --- | --- |
| F alone | The plain file | Plain `big-tree`, and R+ | **Only this row can say that F is the better file.** Then new files are compared with F |
| F with today's council | F with V0 on it, option for option | Today's best bot (`big-tree` with V0) in three steps ("Three steps", below), and R+ in two steps through F's own row | The pair beats our best bot. Both have the same council, so the council can't win it for F |

- **The best bot changes only if** F with today's council is adopted, F alone breaks no limit, BR6 was read in F's own tree, and the owner says yes. BR6 there takes 50 minutes, so it is a job of its own, as it is for `big-tree`.
- **The kit refuses** to measure a bot with a council against a plain file (`job.py`, `check_config`), so nobody can set F's council against plain `big-tree` by mistake.
- **F with V1 isn't there.** That pair was never played together. If V1 and F are both adopted, the page says that nobody knows which is better, and the manager asks the owner.
- V1's own page may say "no" while F sits.
- **How the others' bets are read (added on 26 December 2026, 11:14 UTC, before any new file existed):** our best bot reads with `tiny-first` since that day (`../../council/FROZEN_TINY_FIRST.md`), so `big-tree` does here too, alone and under the council, and F as well (`READ_NOW` in `tools/exam/make_config.py`). R+, R4 and the strangers read as in every exam before. Nothing else changes: the limits against the attackers stay the ones over R+.
- **The patch against big raises isn't in this exam.** It is made for one file. If the owner takes it into our best bot, F is judged here without it against `big-tree` without it, and **F can take the place only with a patch of its own** (about three hours on a free machine) that has passed the same checks (`../../preflop_search/README.md`, part 7).

| | Minutes | Price | Sessions with a council: strong, weak, other seating | V1 with a true lead of 2.4, 3 or 4 is adopted with a chance of | F with today's council, with the first three leads of the table below |
| --- | --- | --- | --- | --- | --- |
| V1 alone (this page) | 146 | $3.72 | 600, 1,800, 450 | 0.88, 0.97, 0.97 | |
| F, without V1 | 154 to 157 | $3.92 to $4.00 | 600, 1,800, 450 | | 0.80, 0.86, 0.92 |
| V1 and F | 160 to 163 | $4.07 to $4.15 | 600, 1,200, 300 | 0.62, 0.86, 0.92 | 0.59, 0.63, 0.74 |

**With both, V1 pays for F with its chance,** because a third council sits at every table and the cap stays. If V1's lead is small, F should have an exam of its own.

**The second figure in F's rows** is new since 26 December, 16:15 UTC: up to three minutes to fetch F's 11 GB from the bucket, at 75 MB a second, the slowest that was ever seen here. The page had left that out. F without V1 keeps its quarter of an hour of room under the cap also then. V1 and F would have 13 minutes.

### Card tables of its own, if it has any

**`five` has none: 200 / 200 / 200 card groups, `k200`, as `big-tree`** (the manager, 26 December 2026, 16:55 UTC; an hour before it was 1,000 / 550 / 200). So `new_file.json` has no line `cards`, and nothing in this part is in use tonight. The kit can do it, and it has been tested for a file after this one:

- **Nothing has to be typed.** The training's kit writes the folder's name into `new_file.json` (`cards`), and from there the config, the settings and the upload get it. The folder has to lie on the Mac, as for the training.
- **Looked at, command by command** (`test_every_seat_of_a_file_with_card_tables_of_its_own_plays_with_them`): F comes with its own tables wherever it sits. Alone, under the council, with one strong file among five of it, and against fcpa6 and wide-T. The council's models play with the tables of the file
  under them, because a council's name has one file and one folder. `big-tree` keeps `k200` in all its seats, the extra one too.
- **A mix-up can't stay hidden.** A strategy file holds the checksums of its tables, and the engine refuses to open it with others. The job compares every table on the machine with its sha256 before the first hand.
- **`big-tree` would be a stranger to F then,** because it sorts hands in another way, and "strangers alone" would say the same as "all strong files". No bar and no limit changes, and the chances below stay the same.
- **It costs nearly no time.** The council asks the file hand by hand, so it doesn't matter how many groups there are (read in the code). Only the file is larger: 16 GB with 1,000 / 550 / 200.
- **One thing to remember for a later council:** its players of kind W keep a card group in one byte, so their own small files can't have more than 256 groups (`engine/crates/council/src/wrong.rs`). Today's council (kinds G, T, D and R) has no such player, and those files aren't F.
- **Played small, 16:13 to 16:34 UTC, $0:** a stand-in with 1,000 / 550 / 200 groups, in a tree of its own with shared copies. It sat a few sessions at each of the 28 tables without the outside bot, alone and with today's council, and met both attackers for 34 deals each. No error, no illegal move. Our best bot and the
  small R+ beside it played the same sessions as in noon's run, to the last digit.

**Room on the machine** (worked out, not measured at full size):

| | Without F | With `five`, 11 GB | With a file of 16 GB | There is |
| --- | --- | --- | --- | --- |
| Files on the disk, and BR6's three answers | 93 GB | 104 GB | 109 GB | 140 GB |
| Files in memory, shared by all programs | 74 GB | 85 GB | 90 GB | 137 GB |
| The programs' own memory, five at a time | up to 18 GB | up to 18 GB | up to 18 GB | |
| **In memory together** | **92 GB** | **103 GB** | **108 GB** | **137 GB** |

A program with the councils took 3.5 GB of its own here, on small files in the trees of `five` and `big-tree`. How much that is hangs on the tree, not on the card groups.

### Three steps: F with today's council against today's best bot

**Written on 26 December 2026, 15:42 UTC, before any judging hand of this exam and before `five` came out of its training. The owner said yes on 26 December 2026, 19:30 UTC ("yes to all three", given in the manager's chat).** The author of the thinker's exam found the gap (`../thinker/RENTED_FIVE.md` on the branch claude/exam-thinker-1), and the manager ordered this mend at 15:33 UTC. The cell for F in the table above
was empty until then.

**In plain words.** Only F with today's council can change our best bot. The first kit held it against our best bot in one step, over the few sessions that a council can play. Two councils on the **same** file make nearly the same moves, so for V1 that is enough. Two different
**files** lie 35 to 49 bb/100 apart in a single session, and all that luck came in with 600 sessions. So a clearly better file would have failed nearly always. Now the exam adds three steps, on the same cards:

    F with the council  -  big-tree with the council  =   (F with the council - F)                    the council's few sessions
                                                        + (F - big-tree)                              the files' many sessions
                                                        - (big-tree with the council - big-tree)      the council's few sessions

- **Plain `big-tree` has one more seat in the council's sessions,** strong, weak and turned, read as our best bot reads. It costs under a cent (19,200 sessions of a plain file, seconds on 64 cores).
- **Over many exams the average is the same one.** In a single exam the figure is another one than in one step, because far more hands stand behind it. The error comes from the single sessions, with everything that the steps have in common (`in_three` in `tools/exam/read.py`).
- **No bar, no limit and no number of hands changes.** F alone is read as before, and so is V1. R+ stays in two steps.
- The kit refuses a config that asks for three steps without that seat. A config from before is read as before, and the pages of the four exams already read come out the same to the last byte (`tools/exam/tests/test_three_steps.py`).

| True lead of the file: strong files, weak tables | F alone is adopted | With today's council, in one step (the kit before) | **In three steps** | What stops it then |
| --- | --- | --- | --- | --- |
| +0.8, +0.6 | 1.00 | 0.00 | **0.80** | A weak kind's limit stays open 0.14, no clear win 0.07 |
| +1.0, +0.6 (about what the lab promises) | 1.00 | 0.01 | **0.86** | A weak kind's limit 0.14, no clear win 0.01 |
| +1.4, +0.8 | 1.00 | 0.03 | **0.92** | A weak kind's limit 0.08 |
| No better | 0.00 | 0.00 | 0.00 | No clear win |
| 1.0 worse | 0.00 | 0.00 | 0.00 | The limits |

`chances.py file`: 4,000 made-up readings a cell, the exam's own judge and the row of the real config. The spreads are the third exam's own (`chances.py rows`): two files lie 35 apart in a session among strong files and 39 to 49 at the weak kinds, a council lies 4 and 27 to 31 from its own file.
The thinker's author has another program and the same picture (0.75, 0.86, 0.92).

What it takes for granted: the council adds as much to F as to `big-tree`, what it adds to the one is luck of its own beside the other, `five` lies as far from `big-tree` as R4 does, and both attackers pass.

**What it can't mend, and what that would cost (the manager's question, nothing is built):** the limit at each weak kind stays open in 14 of 100 exams.

| Sessions at each weak kind, each test | Adopted at +0.8, +0.6 | At +1.0, +0.6 | At +1.4, +0.8 | A weak kind's limit stays open (second lead) | More minutes | More dollars |
| --- | --- | --- | --- | --- | --- | --- |
| **1,800 (the kit)** | 0.80 | **0.86** | 0.92 | 0.14 | | |
| 2,700 | 0.90 | **0.97** | 0.99 | 0.03 | 15 | $0.37 |
| 3,600 | 0.92 | 0.99 | 1.00 | 0.01 | 29 | $0.75 |

With 2,700 the run would be 169 to 172 minutes and $4.29 to $4.38. That is under the cap of $4.50, but with less than the quarter of an hour of room that the kit asks for, so the cap would have to be $5.00.

**Played whole on a small stand-in: 26 December 2026, 19:18 to 20:15 UTC, $0, on commit e3e231c6b.** The stand-in is noon's: a small file in the tree `five` with ten card groups, on the same card tables as `big-tree`'s stand-in, as it will be tonight. All 18 tables of the councils were played anew, with the extra seat, the outside bot's three among them. What the change doesn't touch (the files' own tables, the attackers, BR6,
the bad files) was taken from noon's run, piece by piece, after a check that seed, sessions and seats are the same.

| What was asked | What came out |
| --- | --- |
| The job from start to end | Exit 0, the scorecards and the answer in words. 54 minutes by the clock |
| The stop | One, in the councils' tables. Exit 75, 117 finished files kept, and it went on from them |
| Who sat there before | The other four of each session (the new file with the council, the new file, our best bot, the fixed file) played the same hands as at noon, to the last digit, at all 18 tables. No illegal move |
| The exam's checks on itself | "It is sound", as at noon. The card of the new file alone is the same, letter by letter |
| B0 | Played the six weak tables of both rows. Its lines stand on both cards |

**The same sessions read both ways,** the new file with the council over our best bot, both tests together (small files, so no lead says anything):

| | In one step, as at noon | In three steps |
| --- | --- | --- |
| All strong files | +0.86 ± 5.07 | -0.02 ± 1.78 |
| All weak tables | -5.84 ± 3.14 | -0.34 ± 2.19 |
| One strong file among five of it | -8.38 ± 7.30 | +0.89 ± 2.03 |

After it only words were changed, on the cards and in the notes, and tests.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| The attackers meet V1 with empty notes | **Unknown to this exam** | The strikes and the best trick on the real file, before it |
| Two councils play few sessions | Nothing to play. A true lead under about 2 is seen less often than not | The table above. A miss keeps V0, so it costs a version and no strength |
| It passes the weak tables with a true loss of up to about 1 at one kind | That much at that kind | The limit of 2 with the error in it |
| It passes among strong files with a true loss of up to about 0.4 | That much | The limit of 0.75 with the error in it |
| The outside bot answers through our own reader | None: the same bot to the last digit | `../outside/PLAN.md` |

**Coverage.** Four strong files with other menus or other cards, weak players of three kinds, two attackers with bets off the menu. No real people, and no attacker who knows the council: both are tested before this exam.

## Times

| What | Hoped for | Now |
| --- | --- | --- |
| This page | 11:00 UTC | 10:43, the pilot's sizes 11:05 |
| Config, reader and tests | 12:30 UTC | 10:55, the second switch (F) 11:17 |
| The sealed people first | | 11:40 UTC |
| The small whole run passed | 13:30 UTC | 13:28 UTC |
| The councils' very hands on main's code, and ready for the pull request | 14:20 UTC | 14:29 UTC |
