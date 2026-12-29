# Manager state

The manager session's working notes: who does what, the standing rules, and what is open. A
new manager session starts here instead of from the old session's history. Keep it short:
history belongs in `experiments.md`, not here. Updated 29 Dec 2026, 15:20 UTC.

## Standing rules (Kevin)

- The manager starts, verifies and merges the work of the other sessions. Sessions open PRs and
  don't merge them. Small decisions are the manager's; crucial ones are Kevin's: money beyond what
  he approved, changing B0 beyond bug fixes, gates or rules in `README.md`, rule 4, anything that
  can't be undone.
- Sessions are titled "Phase X - N". Model Opus 5.6 (Kevin, 22 Dec 2026), never
  Fable. Effort (28 Nov 2026): xhigh
  for solver and engine code and experiment design, high for normal coding, medium for write-ups,
  docs and routine checks.
- **Before approving any paid launch** (Kevin, 1 Dec 2026, after Phase 8's G4): check the four
  quality safeguards in `CLAUDE.md` (trade-offs listed with costs, free check against the
  tuning tables and off-menu bets done, coverage stated, independent review for more than $10).
  Anything missing: no launch. Anything over the 2 bb/100 line or of unknown cost: ask Kevin.
- **No idle waits on the manager** (Kevin, 14 Dec 2026, "every day is valuable"). On 12 Dec two
  crossover runners stopped at a pre-registered step to ask the manager, who watched only PRs, and
  the test lost about a day. So: (1) every check-in lists the manager's child sessions
  (`list_sessions` with `children`) and answers anything in `needs_action` or `need_input`,
  not only the PRs; (2) every brief says that a step already in the written plan needs no OK,
  and that workers stop only for something outside the plan or anything paid; (3) a worker
  that finishes a step and is idle gets its next step the same day.
- **Watchers, not memory** (Kevin, 15 Dec 2026). On 14 Dec six finished design B parts sat green
  for about 14 hours because the manager's turn ended with nothing set to wake it. So the
  manager never ends a turn without a background PR watcher running: a script that polls open
  PRs every 5 minutes and exits (which wakes the manager) as soon as one turns CI green and
  mergeable, conflicts or fails. On waking, the manager acts on it, then relaunches the watcher
  before ending the turn. An hourly scheduled check-in into the manager session, when allowed,
  backs it up: it lists child sessions and answers anything waiting.
- **Keep a working container awake** (added 23 Dec 2026). A cloud session's container is suspended
  minutes after its turn ends if no background task of the session is open, and everything it was
  running stops, detached scripts too. A scheduled message does not count. It cost the limp review 6
  hours and S0.3 (#292) 8 h 40 min in one day. So every brief for a long job says: keep one
  background wait open until the job ends or fails, re-armed each time it runs out (2 hours at most).
  The manager checks this in the last events of every quiet worker at each heartbeat, not only
  whether the worker asked something.
- **Act on the recommendation; don't ask for free work** (Kevin, 18 Dec 2026: "why are u
  asking me instead of just doing what u reccomend"). Free work ($0) that changes no gate, rule,
  B0 or money is started on the manager's recommendation without asking Kevin first, and
  reported after. Kevin is still asked before any spending beyond the pre-authorized small runs,
  any change to a gate, rule or B0, rule 4, and anything that can't be undone. Put the go-ahead
  in each new worker's first brief: workers may not start new work on a manager message alone.
- **Three projects at a time, one session a task** (Kevin, 23 Dec 2026, decision 4 of the audit). A
  session hands over by a one-page file in its pull request and is closed; a new step gets a fresh
  session that starts from that file, not an old one woken up. The test most likely to end an idea
  runs first. Free lab runs that would hold up other work for over 4 hours are rented instead,
  inside the plan's limits.
- Cloud commands (launch, stop, cleanup) run on Kevin's Mac. Settings stay in
  `~/.config/pokerscribe/cloud.env`, never in the repo (this repo is public).
- **Keep the Mac awake by itself, not through a job** (added 25 Dec 2026). `recover` ran under `caffeinate`, so
  the Mac fell asleep in the very minute the job was done, and the next job could not be launched. When
  jobs follow one another while nobody is there: first `caffeinate -i -t 36000` in the background, on its
  own (ten hours), then `launch` and `recover`. The Mac has to be plugged in and its lid open.
- **The Mac's disk is nearly full, and Git can fill it in a minute** (26 Dec 2026, 15:06 UTC). A script of ours fetched without the two switches
  below. Git began its own tidying, twice at once, wrote 0.7 GB each time and stopped with the disk full; after that no command could start on the
  Mac until a little room came back. Every Git command there that fetches, pulls, merges or commits, **also inside a script**, starts with
  `git -c gc.auto=0 -c maintenance.auto=false`; `tools/full_size/tests/test_one_tree.py` checks the pages and the script. What such a stop leaves
  behind are files named `tmp_pack_*` in `.git/objects/pack`; they are of no use, and `lsof` shows whether anything still writes them.

- **Follow every branch, not a list of them** (added 25 Dec 2026). A helper finished on a new branch whose name ended in -2, and the watcher
  looked only at the ones named to it: an hour lost. The watcher now asks for all branches under `claude/` and wakes for a new one too.
- **The waiting list rings, a sentence doesn't** (Kevin, 25 Dec 2026: "stop missing things like this"). This page said all day that the searcher's next
  runs "wait for the new base file". The file passed its exam at 09:12 UTC, and nobody came back to the sentence until Kevin asked at 22:36.
  Three causes: the condition stood in prose, a January date from the old plan was taken for a start date, and a day full of small free studies hid that the
  biggest gap had nobody on it. So now: (1) `tools/waiting.py` and `docs/research/waiting.json`; both watchers print it at every wake, and the merger asks which event
  came true. A check on every pull request fails if something ready has nobody on it. (2) Every 12 hours the watchers also ask for a goal check: which three gaps to the
  best bot in the world are the biggest, by the pages' figures, and who is on each right now? (A scheduled task into the manager's session was refused:
  it is tied to the owner's computer.) (3) Every four days, and after every new best bot, a fresh session that knows only the goal and the repo
  looks for what is being missed.
- **Branches that carry the same code drift apart** (added 25 Dec 2026). Two helpers' branches had taken a new rule of the council before its last
  repair, and played an older variant for half a day (3 of 20 sessions differ). So whoever starts a counted run says which commit it
  was built from, and the manager's message about a change in `engine/` goes to everybody who plays it.

- **What the manager needs lies in the repository** (added 26 Dec 2026). At 11:19 UTC its container was replaced in the middle of a turn, and everything outside the
  repository was gone: watchers, merger, notes, a finished edit that waited for a merge, and 20 minutes of a test. The helpers' machines went on. So the watchers and the merger
  are in `tools/manager/` now, an edit is pushed as soon as it is made, and a test that plays here writes its rows to the branch like everybody's.

## Using tokens well

- Sessions message the manager when they finish; the check-in (every 4 hours) is a safety net.
  Don't read other sessions' event logs unless one looks stuck.
- Results go into files in the repo (`docs/research/runs/...`), not pasted between sessions.
- Briefs are narrow: one task, the files to read, what done looks like. Long jobs run in the
  background with no polling. CI runs the full suite; run it locally only for risky changes.
- When a phase ends, the manager updates this file and Kevin can start a fresh manager session
  from it.

## The plan in force (audit of 23 Dec 2026, approved by Kevin the same day)

`runs/audit_2026_12_23/`: `REPORT.md` section E, step by step in `APPENDIX.md` section 13. `OUTSIDE_REVIEW.md`
overrules both where they differ. 23 January is the best case, early to mid February more likely.

| Phase | Lane | Seeds | State on 25 Dec, 10:00 UTC |
| --- | --- | --- | --- |
| 0. Tidy | Two bug fixes (#320). Parked pages: L3 (#317), N1 (#305), spot bank (#292) | | Done |
| 1. Faster trainer | `claude/fast-trainer-1` (#323, merged), `-2` (#325, merged: today's trainer is 1.7 times faster too), `-3` (#326, merged: the full-size run's kit) | 1,316,501 to 600 | **Missed its mark at full size** ($0.63, `runs/fast_trainer/full_size/RESULTS.md`): 1.6 behind R+ at 6.8 times less computing, 0.5 behind at 4.2 times. Lab only for now. Full-size files use today's trainer with the speed-ups: about $0.60 for one like R+, $2.30 for one like R4 (estimated) |
| 1b. Repairing it, $0 | `runs/trainer_average/` (#345) | 1,317,361 to 400 | Read: an average that every hand adds to gains nothing. Counting late rounds more wins matches, but fcpa6 wins 5.71 ± 0.83 more from it. Neither is built. Discounts for 27% of a run instead of 7% are free and gain a little: used from now on |
| 1c. A handful of hands per deal, $0 | `claude/trainer-average-1`, `runs/trainer_hands/` | 1,317,401 to 600 | **In the trainer since #380, off unless a spec asks for it.** 128 hands from the same dealt cards: +8.63 after 40 minutes, today's trainer +1.27, and the lead lasts. On today's tree a full-size file would gain only about 0.5 over R4: not proposed. **On the bigger tree six pairs of trainings say yes** (part B, 21:42 UTC): +1.85 ± 0.30 at the exam's weak kinds, +0.11 ± 0.07 among strangers, fcpa6 wins 2.84 ± 0.50 less. The older rules (part A) hold as written. With the safer council on both files (part C, 22:29 UTC) it is still ahead: +3.03 ± 0.45. **Its full-size training started on 25 December and stopped itself after 12 minutes** ($0.84, `full_size/RESULTS.md`): 37,329 rounds a second on 64 cores, 155,000 were planned. The threads waited for each other at the busiest rows. **Repaired (#386, `runs/many_cores/`):** each thread keeps copies of those rows and merges them. That costs strength in very short runs and at most about 0.02 in the full-size one (estimated). Next, each only if the one before passes: a speed test on the real machine (cap $1.50), the training (cap $6.15), its exam (cap $4) |
| 1a. Its speed test again, $0 | `runs/trainer_repeat/RESULTS.md` | 1,317,101 to 110 | **It repeats:** 22.9 times (22.6 to 23.5) |
| 2. New exam | `tools/exam`, all parts merged | 1,316,601 to 900 | **In force** since its trial ($1.00). **First exam** ($1.94, `runs/exam/first/RESULTS.md`): R4 adopted, L4096 refused by fcpa6. **Second exam** ($2.95, `runs/exam/outside/RESULTS.md`): the outside bot's file with the safer council passes, +9.57 ± 0.32 at the weak tables and +0.85 ± 0.15 among strong files. R4 with river search doesn't: no clear win. **Third exam** ($2.09, `runs/exam/next/RESULTS.md`): our bigger tree's file passes alone (+0.51 ± 0.10 and +2.44 ± 0.13) and with the council (+0.56 ± 0.12 and **+15.21 ± 0.54**). BR6 in its own tree didn't play, on a bug of ours that is repaired. **The owner chose ours on 25 Dec, 10:00 UTC, "Make ours the best bot": `BEST` is `big-tree` now.** Seeds 1,316,722 to 724 are free for the next version. The kit for the council on R4 (#359) is on hold |
| 2a. The outside bot | Poker Sharingan's smallest file (B), `runs/outside_bot/` | 1,316,901 to 950 | Both our full-size files are behind it, R4 by 1.41 ± 0.15 ($1.09). It sits in every version's exam. Our own reader plays its file (#365). Alone it is a little worse than R4 at weak tables, and search on the river fails on it. **With the safer council it passed the exam**, and the best trick against that wins 1.3 ± 1.1 (5 allowed, `council_on_b/FAKER.md`). It is public and has 28 GB. **The same file in 4.22 GB is proven:** none of 2.4 billion entries differs (`claude/outside-small-1`). **Training on from a file alone** works in the lab: three players 80 to 98%, six players 78% of what the real numbers give; the reading on four fresh trainings comes on 25 December (`claude/trainer-average-1`). For B itself it would take a machine with 512 GB, about $9 (cap $12), for perhaps +0.2 to +0.75 over B: not before our own bigger tree. Their biggest file (SHARINGAN-2) can be made small, too, for about $5 (cap $10): `runs/outside_bot/BIGGEST.md` |
| 3a. Search against strangers | X32, seven free machines | outside the block | **Passed:** +4.3 ± 1.7 (lab), `runs/audit_2026_12_23/programs/x32/` |
| 3b. The council at full size | `claude/council-full-size` (#318), cap $5, about $2.70 | 1,316,951 to 1,317,000 | **Passed**, about $2.50: `runs/council_full_size/RESULTS.md` |
| 4. Choose the tree, train once | Chosen: **MWI**, `runs/tree_choice/RESULTS.md`. The whole limp review ends there too: `runs/s1b/limp_review/README.md` | 1,317,001 to 100; the training 1,317,441 to 460 | The training with today's trainer (6 hours, cap $12) is dropped: its free check said stop (#343). The same tree with the new trainer is row 1c |
| 5. Council in the real code | `engine/crates/council`, `runs/council/` | 1,317,111 to 200 | Without memory it is out: attackers win too much. With memory it is frozen in two versions. The first wins more (+16.4 ± 0.5 at the weak kinds), but somebody who knows it can fool it. **The safer one, "pays first"** (`FROZEN_PAYS.md`), acts only against players who have given chips away in shown hands: three quarters of the gain, and the best of 21 tricks wins 1.6 ± 1.0 (5 allowed). It passed the second exam on the outside bot's file, and both free tests on the bigger tree (#385). **A new trick is at its limit:** fcpa6 that folds, checks and calls on the flop and turn and bets again on the river (`trap6`) wins 0.29 ± 0.08 big blinds a hand from five open councils, and opening them costs 0.30 for each such hand. More sessions decide. Council and river search in one bot: not shown to help (`claude/council-river-1`, kept). **Built for offline play** (decision 3): a table in our own program to play against the bots (#383). **What is left at weak tables** (`claude/council-room-1`): somebody who knew the players would win 259 ± 5 more than the file, the safer council wins 12 ± 2. If its four kinds of model vote by their average instead of all agreeing, it wins 11.2 ± 1.6 more on fresh cards. **But that version fails its safety test:** the two tricks win 0.48 ± 0.12 and 0.92 ± 0.13 there (`claude/outside-base-1`). Next: what a safe price leaves of the gain. **A fresh kind of weak player** to judge the next version, made of single real people (`engine/crates/folk`): it foretells people it never saw clearly better than the exam's 12 types (1.418 bits a hand against 1.503), and its sealed people haven't been played. B0 wins 45.7 ± 2.2 there. Still running: models fitted to the player (`claude/better-reading-1`) |
| 6 and 7 | Search, `runs/search_next/HANDOVER.md` | 1,317,281 to 340 | River search passed on our lab files (#371) and failed on the outside bot's. In the second exam it won 3.34 among five of R4, but nothing clear among strangers. **Why:** it guesses the others' hands as if they played its own file, and that costs 0.6 to 5.2 at every table (`river/truth/RESULTS.md`). **A better guess:** all three candidates failed by far (`river/better/RESULTS.md`), so river search stays off. Search in big pots stays banned until `river/BAN.md` is met. The flop's match on ten machines is ready and on hold |

**Paused**, each with a PARKED page: L3, the neural ladder, growing the spot bank, new limp studies. The limp
review's runs that are already going are finished and read (#297 to #300, #302), nothing new is added. **The first is read (#297, 24 Dec):** the version with only a
few limps was not judged too early. With eight times the training it stays about 1.1 ahead of no limps (+1.09 ± 0.37) and doesn't grow. Limps from every seat do
grow (+2.59 ± 0.31), and what fcpa6 wins from them in pots of three or more (+7.47 ± 0.12, against +2.60 ± 0.35 for the few) doesn't go away with training.

## Kevin's decisions of 23 Dec 2026

"Yes to all ten" (the report's section J). Then he passed on an outside review, and four things changed, all
towards more care:

- Number 6 (one confirming test instead of two) is **not carried out**. 2.5 standard errors, twice, on fresh deals.
- **$170 is the hard total** for the whole plan. $75 a week and $25 a job are limits inside it.
- The trainer's speed test is repeated before anybody relies on it.
- The match with the outside bot moves to the front of phase 2.

In force since then (`CLAUDE.md`): the new exam replaces S1b's gate (it passed its own trial on 24 December); BR6 is a pass
or fail check for plain files (at most 5 more than from R+); recorded hands may be used offline; the searcher
check's next two paid runs wait for the new base file. Of the four gate proposals of 22 Dec, varied opponents,
both seatings and one fixed reference file are part of the new exam; fcpa6 keeps its veto.

## Where the bot stands

- **Our best bot stands on the new file `five` since 27 December 2026, with its own mend** (the owner's "ya" at 13:52 UTC, to "Should I make the new bot, with its shield on, your best bot?"; `runs/exam/thinker/FROZEN_FIVE.md`, the full name). The council and the thinking are those of the bot before it: +1.22 ± 0.18 over it among strong files, about level at the weak tables. The mend wasn't in that exam and costs 0.71 ± 0.16 at the weak tables; a cheaper one failed on 27 December (somebody who opens to 4.9 wins 17.3 ± 2.7 more from it). Its file is on the free machines and locked in the owner's private storage, not yet on his Mac; so does its mend, since 13:59 UTC on 27 December.
- **The whole new bot on `four-flopturn` is level with our best bot and isn't taken** (read on 29 December, 15:08 UTC, `runs/exam/thinker/RESULTS_FOUR.md`): -0.01 ± 0.19 among strong files, +0.36 ± 0.22 among strangers, -0.02 ± 0.35 at the weak tables. The file's lead without thinking (+1.25 ± 0.12) goes, because the thinking adds 0.8 less to it. **So no full-size training is proposed on a plain file's lead alone any more:** a small free pair has to win with the thinking on first. The owner knows (29 December, 10:15 am his time). What came before it:
- **The next file, `four-flopturn`, passed its rented exam** (read on 28 December, 10:44 UTC, `runs/exam/fifth/RESULTS.md`, $4.20): over `five` +1.25 ± 0.12 among strong files, all strangers to it, twice on fresh cards, +0.17 ± 0.13 at the weak tables, with the council +1.09 ± 0.17 and +0.43 ± 0.32, and it fails nothing. **Its check for holes, read once at 19:43 UTC on 28 December: A HOLE, by a hair** (`runs/next_tree/long_training/holes/RESULTS.md`, $4.04): BR6 wins 5.06 more from it than from R+, 5 are allowed. No second try. By the rule it doesn't become ours without the owner's word, and with this line failed the page of the whole new bot's exam will say "don't adopt" whatever the tables show (`runs/exam/thinker/FOUR.md`), so an adoption would be his exception. **He said "Start all three runs" on 28 December, 22:12 UTC, the near miss included ($18.50 at the most together):** that exam (launch commit b0f8a024f; the rented machine played from 22:27 to 04:49 UTC and stopped at its cap, $9.64; the manager's machine plays the amateur sessions that are missing, then one reading), whether still finer cards win (`runs/shared_tree/finer_still/`, commit 2af392593, running since 22:17 UTC, cap $4.00), and the rematch with our copy of Pluribus's recipe (`runs/pluribus_yardstick/again/`, 04:59 to 07:39 UTC, $4.01; the slowest table goes on for free, read once on 29 December at 18:00 UTC). **Step X says no to the resting rule**, so the candidate's word is `G`. Its own mend for very big raises is learned meanwhile (`runs/preflop_search/README.md`, part 11). **The exam of the whole new bot** (this file, today's council, the thinking, the council's guess on the last card, and the resting rule if step X says yes) is being prepared by `claude/exam-thinker-1` for this evening, on the rented 64-core machine by the lab job (`runs/lab_machine/`), about 6 hours, cap $10. The owner approved it with everything else: "everythings approved, all runs less than 100 dollars for the next 12 hours" (28 December, 12:00 UTC; the manager said: under $100 in total, until midnight UTC). Our best bot stays as it is until that check, that exam and the owner's word. (Trained in the run `long-tree-1`, about $14.56 of $17.00): `five`'s tree, four times as long, with finer card groups, because the lab said yes to that and no to practice alone (`runs/shared_tree/LONG.md`, `runs/next_tree/long_training/PLAN.md`). The independent review is answered, the direct test says yes (chance 0.66 in the exam), and in the lab BR6 wins 3.26 ± 0.31 less from the finer file (five whole sets), wide-T no more than before. The check for holes goes seat by seat (`runs/next_tree/long_training/holes/PLAN.md`; the independent reader found nothing that stops it). **BR6's practice:** what R+ and `five` got for each number, 14.3 billion rounds; the exam's own formula says 37.3, and that would be worth 2.3 to 3.7 bb/100 to BR6. The owner said yes to 14.3 on 28 December, 02:31 UTC.
- **The best bot before it thinks on every street after the flop (`D`), 26 to 27 December 2026** (its exam was read at 22:05 UTC, the owner's yes is of 12:53 UTC: if it passes its exam). It is `big-tree` with the safer council and two mends, and where the council is silent it works the hand out on the flop, the turn
  and the river before it moves (`runs/exam/thinker/FROZEN_EVERY_STREET.md`, the full name). **Over the bot that doesn't think +4.06 ± 0.15 bb/100 among four kinds of strong files, three of them strangers, and +1.33 ± 0.33 at the weak tables,** both attackers win less from it, and a perfect opponent finds no hole. Mostly half a second to a second a move after the flop, 4.4 at the longest, up to 1.9 GB of memory, four cores.
- **The next file, `five`, passed its rented exam** (read on 27 December, 02:16 UTC, `runs/exam/fourth/RESULTS.md`), alone and with the council, and fails nothing: over `big-tree` +1.56 ± 0.13 among strong files, +1.59 ± 0.15 at the three strangers, +0.64 ± 0.14 at the weak tables. As a plain file it is level with the outside bot (-0.30 ± 0.30).
  **The exam of the whole new bot (`five`, council, thinking) is read since 13:14 UTC on 27 December and passed** (`runs/exam/thinker/RESULTS_FIVE.md`): +1.22 ± 0.18 over today's best among strong files, +0.42 ± 0.35 at the weak tables. BR6 found no hole in its tree (4.37 more than from R+, 5 allowed), the hole finder none on the river and the turn, and fooled notes win nothing more. Neither side had its mend for very big raises.
- **The bot that thinks on the river alone (`C`) passed the same evening** (21:30 UTC, `FROZEN_RIVER.md`): +2.04 ± 0.15 among strong files, +1.74 ± 0.17 at the three strangers alone, +0.33 ± 0.19 at the weak tables. `D` was held against it.
- **What it is built on: `big-tree` with the safer council** (the owner's word, 25 December): our own bigger tree's file, +15.21 ± 0.54 over R4 at the weak tables and +0.56 ± 0.12 among strong files (third exam). The outside bot's file with the
  council passed too (second exam, +9.57 ± 0.32 and +0.85 ± 0.15) and stays a stranger at the exam's tables. The council brings +12.8 and +10.1 of the first figures.
- **Two mends are in it since 26 December, both with the owner's yes.** `tiny-first` (10:54 UTC, `runs/council/FROZEN_TINY_FIRST.md`): it no longer folds to a bet far smaller than any it learned. `big-raises.patch` (`runs/council/FROZEN_BIG_RAISES.md`, passed at 13:10 UTC):
  learned answers to raises before the flop of 1.6 times our largest size and more, a small file beside the strategy file. With both, a learner of a million hands and any size wins 11 ± 11 from five of the file instead of 488 ± 9. Both files' mends lie locked in the owner's private storage since 13:59 UTC on 27 December, by his own word to the helper; both open right.
- **`five` is the file our new ones are compared with** since 27 December (`BEST` in `tools/exam/make_config.py`); until then it was `big-tree`. BR6 finds no hole in `five`: 4.37 more than from R+, 5 allowed (27 December; `big-tree` stood at 0.48, `runs/exam/after/RESULTS.md`). Head to head `big-tree` is 1.23 ± 0.10 behind the outside bot, and all of that is bet sizes it never learned to answer, most of them before the flop: where nobody bets one, ours is 1.75 ahead (`runs/exam/after2/RESULTS.md`).
- **Its small form has 0.99 GB instead of 16.5,** with not one number changed (`runs/small_own_file/`, made on the rented machine on 25 December).
- **R4** (Mark 3's 4,096M) was today's best from 24 to 25 December (first real exam): +1.11 ± 0.11 over R+ among strong files, +0.75 ± 0.11 at the
  weak tables, no attacker wins clearly more from it. It is 0.51 ± 0.20 behind R+ at the tables learned from recorded hands. R+ (1,024M) stays the
  exam's fixed file. **L4096** (Route L's tree with limps) is refused: fcpa6 wins 8.04 ± 1.51 more from it. It is far better against weaker players
  (+4.09 ± 0.15 over R+) and a little worse than R4 among strong ones (-0.25 ± 0.12).
- **The way to the thinking:** the plain file with full search was +2.25 ± 0.47 bb/100 ahead among five of the outside bot (09:00 UTC, `runs/search_road/`), but with the council on top it lost 3.47 ± 1.03 at the hand-written amateurs. **The cure is a thinker that never makes a move which the file makes under 1% of the time**
  (`runs/anchored/`, `runs/one_bot/`, `runs/council_river/`).
- **Search on older files.** S_off on R+: +4.82 ± 0.75 at the seven tuning tables, +8.04 ± 2.00 among five copies of R+
  (`runs/s1b/searcher_check/RESULTS_RPLUS.md`). The setting judged on 13 December is faulty in pots of three or more and must not launch.
- **Council** on R4 (paid lab test): +7 to +42 at all 12 kinds of weaker tables (average +22.3 ± 0.8), nothing lost at strong opponents.
  In the real code, frozen: +16.4 ± 0.5 at the exam's three weak kinds, +32.3 ± 2.8 at a kind it had never seen. It can be fooled: somebody who holds our file and limps on
  purpose for five hands wins 18.4 ± 4.3 more from five of it, about 1 from one alone. The safer version, "pays first", holds (1.6 ± 1.0) and keeps three quarters of the gain. Neither is fielded.
- **B0** no longer leads at the exam's weak kinds: it is 12.6 ± 1.7, 6.0 ± 2.1 and 5.9 ± 2.0 behind our best bot. The file alone is still behind it (-6.5 ± 1.5 at `amateur`). At 1,000 tables of single real people the two can't be told apart: our best bot +41.8 ± 2.2, B0 +45.7 ± 2.2, on the same cards -3.8 ± 2.3.
- **Limps.** From every seat, with a pot-size raise in pots of three or more and raises that grow with the limpers
  (MWI): chosen for the next full-size file, on lab files (`runs/tree_choice/RESULTS.md`).
- **Against a strong outside bot** (`runs/outside_bot/full_size/RESULTS.md`), search off on both sides: R4 is **1.41 ± 0.15** behind, R+ 2.16 ±
  0.16. Ours loses it in hands that reach the turn (-0.96) and the river (-1.85), and wins 1.30 back before the flop. That is where search takes over from
  the file in pots of two, so with search on both the lead may shrink: not measured. In the exam L4096 did about 1.4 worse than R4 among five of it.
  Its files are openly licensed. Building on them is a choice for the owner.

## Approved and waiting

**The owner's yes of 26 December, about 10:50 UTC ("also i approve all the runs, including the big one").** As the manager told him, and he read it: the free tests, and the next full-size training with its exam and its check for holes after it, about $9 to $13 in all. It starts only when one of the two new trees, `five` or `wide`, has clearly won by the rules as written (about 14:40 UTC), the kit is closed and his Mac is there. Anything beyond that is asked for by itself.

**The owner's yes of 26 December, 08:46 UTC ("lets do it"):** (1) the exam for a bot that thinks, on free machines at $0, with its nine rule lines: **played on ten machines from 10:42 to 13:28 UTC** (kit closed at 0a654b59c); the first page says "ready to adopt, strangers missing", and the verdict needs our two older strangers' tables. Whether the winner becomes the best bot
stays his own decision; (2) locked copies of the exam's two older strangers in his private repository, about 75 cents to fetch: **waits for his Mac**, awake for half an hour. The exam's last word waits for them.

**"its ok and yes" (27 December, about 21:05 UTC),** his answer to "Can I run all four on rented Google computers, for at most $34, once your Mac is on?": the direct test ($2.00, played), the longer training with finer cards ($17.00), its exam ($4.50), and the check for holes ($10.50) only if it passes the exam and an independent reader has checked that step. He was told: the training doesn't start if the free hole test in the small copy finds a hole; the chance is about 2 in 3 for the exam and about 1 in 2 for both; and a player who plans a whole session ahead isn't tested. **The exam's limit is $5.00 instead of $4.50** (the fourth took 163 minutes, and $4.50 stops a machine after 162): his "ye" of 28 December, 00:30 UTC. The four limits come to $32.92.

**"Launch the exam" (26 December, 23:05 UTC) and "Download and check" (27 December, 02:16 UTC)**, his answers to two questions: the rented exam of `five` at $4.50 at the most (used up), and the download of its results with the hole check BR6 at $5.00 at the most if `five` passed (it plays).

**His yes of 09:28 UTC to the tiny-bet fix** is carried out: in our best bot since 10:54 UTC (#424).

**His two answers of 26 December, 12:53 UTC ("allow rverything approve it whatever u reccomend") and 13:01 UTC ("i go sleep, i approve everything except for deletion of key parts of the project, only parts that arent needed anymore").** As the manager told him: (1) locked copies of the big-raise mend and of the next big strategy in his private repository; (2) the mend goes into his best bot if its last check passes: **it passed at 13:10 UTC and is in**; (3) the bot that thinks becomes his best bot if it passes its exam; and everything he was told about before. Not taken as a yes to: money beyond the caps he was told, changed rules or gates, B0, rule 4. Deleted is only what isn't needed any more.
**"approve wverything" (26 December, about 14:01 UTC), his answer to the question about the two older strangers' files.** The smaller one is in his private storage since 14:05 UTC and opens right; its tables play. **Two things wait for him in person:** the bigger one's sending puts up a card on his phone, which closed untapped at 14:35 UTC, so it is asked again when he says that he is there; and the helper who holds the mend's file sends it only on his own word in its chat.

**The owner's word of 25 December, 10:23 UTC: paid runs that need to run in the next ten hours may start without asking, $40 estimated for all of them together.** As the manager told him: until 20:20 UTC, only what is really worth it, each one after its practice run and its free checks. Two runs used it ($3.40 together). The four quality safeguards, the review above $10, a short plan for each,
the spend log and the audit's total of $170 stay. After 20:20 UTC every paid run is asked for again. The yes of 03:29 UTC ("Start all three") is used up.

**Only one 64-core machine can run at a time** (Google's limit), so the machine is the bottleneck. Nothing is rented now. The order, as of 19:55 UTC, each only if the one before says yes, and each on the owner's word:

| When | Job | Kit | Cap | State, or starts only if |
| --- | --- | --- | --- | --- |
| 25 Dec, 11:56 | **after-1:** our best bot at tables of single real people, and BR6 against `big-tree` in its own tree | #393 | $5 | **Done, $1.22.** No hole. Level with B0 at real people |
| 25 Dec, 12:52 | **after-2:** the file in a small form, where the outside bot's lead comes from, longer training | #394 | $4 | **Done, $2.18.** All three answers read (`runs/exam/after2/RESULTS.md`): longer training doesn't pay any more |
| Not bought | One full-size training of a file that practised with weak players | #408, parked | | "Two files" failed its lab rule at 23:22 UTC (below) |
| Not bought | The council's job with two files, on the real files | council-3 (`runs/council/next_version/council_3/README.md`), parked | | The same. The next version can use the kit |
| After the next training | **The fourth exam,** for the next trained file (the bots that think sit theirs on free machines) | #398, and `runs/exam/thinker/` | $5 | Needs a chance by its own simulation of one half or more. **The exam's money ($18 in all) reaches for one more exam** |
| Not bought | The council's job and an exam for V2 alone | council-2 | | The exam would refuse it (below) |
| 26 Dec, **DONE at 21:48 UTC,** about $3.46 | **One full-size training of the next tree, `five`** | `runs/next_tree/one_tree/` | $6.50 | The owner said yes on 26 December. **All six conditions hold (14:34 UTC, the last word 14:45):** as good as `wide` at half the places, +1.36 ± 0.13 over today's tree among strangers, a lead that lasts with finer cards (+0.97 ± 0.16 for `wide`), a chance of 0.95 in the exam. The dry run with finer cards has passed (14:30). Finer cards for `five` itself won with much practice and lost with little (`runs/shared_tree/FINER_FIVE.md`, 16:49), so it keeps 200 card groups. `check`, `leftovers` and the dry launch passed on the Mac at 16:53; its auto mode wanted one word of the owner's more before the machine was rented (asked 16:56, given 19:30, launched 19:37). First figures as expected: 157,291 rounds a second, the first file at 204,250,000 rounds |

**Read as a no on 25 December, $0 each:**

- **The next tree with more bet sizes** (`runs/next_tree/`): at equal training time 0.40 ± 0.15 behind among strong files and 0.34 ± 0.18 at weak tables. Two files where the nearer one answers: 1.10 ± 0.13 and 2.03 ± 0.17 behind. It wins only from the opponent whose sizes it learned. The bigger tree was still catching up; the look with four times the training is planned for the night (below).
- **Weak players at the practice table** as our base file, with and without a free opponent beside them (`claude/weak-seats-1`): 11.9 more at weak tables it never met, but fcpa6 wins 7.5 more (4 allowed), and with the free opponent it loses 2 among strong files.
- **A trembling hand** in training (`runs/trainer_hands/tremble/`): more from weak players, but both attackers win about 3 more.
- **A fifth kind of model made of single real people** in the council: +1.8 ± 1.2 on 680 fresh sessions, 2.5 errors asked. With models fitted to each player as well: +3.4 ± 1.5 on the same cards, 2.3 errors, so a no by a little (`claude/people-kind-1`). The fitting alone gets one clean test on fresh cards. A sixth with wrong goals, and a say for the kinds that foretold best, are out too (`claude/better-reading-1`).
- **A correction for huge bets:** the models are right about people with it, but in chips it is 7.5 ± 2.8 behind at one kind of table. The council believes that every such bet wins about 11 blinds; it is 11.5 at formula players and -3.2 at amateurs, so one number can't mend it (`claude/better-reading-1`).
- **A repair for bets that are read as all in** (`claude/outside-base-1`): it takes 4% off the loss of those 14 spots, half was asked. Today it happens in 0 to 0.2 of 1,000 hands at strong tables and 0.8 to 1.8 at weak ones.
- **River search on the outside bot's file**, and borrowing its play for bets that ours never learned.
- **Four more hours of training for `big-tree`:** about $8.70, and an exam would pass the longer file with a chance of about 3 in 100.

**V2, the council's next version, was put together at 17:52 UTC at $0** (`runs/council/planner/ACCOUNT.md` on `claude/outside-base-1`): the plain average of the four kinds of model, extra bluffs only where all four agree, and a starting credit of 5 blinds at a price of 0.19. That price holds against somebody who knows everything and plans a whole session. **Today's council is less safe:** such a player already wins about 47 bb/100 from five plain files, and today's council hands them about 6 more, 11 at most (5 are allowed for V2).
On the lab's tables, relatives sitting out, V2 is 7.9 ± 2.0 ahead of today's council over five kinds, all of it from the two kinds that no model was made from, and 5.9 ± 2.2 behind at the learned players.

- **Its one test on fresh cards** (`V2_TEST.md` there, three machines): passed at 18:19 UTC. +7.7 ± 1.4 over today's council in the mean of five kinds with the relatives sitting out, but only from the two kinds that no model was made from (gut +31 ± 5, folk +10 ± 3); at the exam's three kinds it is level (-1.2 ± 1.2 in both tests together). The bound against a planner is +4.6 (5 allowed), today's council has +10.9.
- **What the exam would see of it** (`runs/council/next_version/EXAM_KINDS_2.md`, three machines): read at 18:53 UTC. In the exam's own seating V2 is +2.9 ± 0.9 over today's council, but 4.4 ± 1.3 behind at the amateurs, and the exam lets no kind fall behind by 2. Its chance to pass is 0.00. **So V2 alone gets neither the council's job nor the exam.** What it brings, safety and players whom nobody modelled, the exam as it stands can't see.

**"Two files": read once at 23:22 UTC on 25 December, NO** (`runs/council/two_files/` on `claude/better-reading-1`; six machines, $0). The council keeps playing from our strong file and takes a file that practised with weak players for a hand only when everybody still in is surely unlike us and has paid a small price for it.

- **It works, a little:** with today's rule and the file practised with formula players and amateurs (`T:gr10`) it wins 3.4 ± 1.2 more than today's bot at the three tables it never practised with, and is as safe against somebody who knows everything and plans a session.
- **But not where the exam looks:** at the exam's three kinds +2.6, +1.6 and -1.0, among strong strangers -0.5 ± 0.2, so its chance there is 0.10 where one half was asked. On V2 the second file wins nothing (+1.1 ± 1.5 and -2.5 ± 1.4).
- **V2 at today's bot's safety, 180 to 300 fresh sessions a kind:** formula +4.7 ± 2.3, amateur **-7.0 ± 2.2**, learned -2.4 ± 1.0, folk +5.2 ± 2.7, gut +26.1 ± 2.9. The amateurs alone keep it out of the exam, also with real people as a fourth kind, so the owner isn't asked for that.
- **So the council's line rests until thinking ahead stands on `big-tree`.** Nothing was spent: about $12 for a training, a job and an exam stay in the pocket.

**A lab on the big machine (ready at 23:01 UTC, pull request 410):** one general job that runs any lab test on the rented 64-core machine, on the full-size files, in about half an hour for about a dollar. Built from the proven pieces, with a dry run. Every use is asked for by itself.

**Three more free studies, started 25 December, about 20:00 UTC:**

- **A cheaper way to stay safe** (`claude/cheaper-safety-1`): **read at 23:05 UTC, no.** The best rule, giving back what was charged too early, is as safe and was ahead by +1.4 ± 1.3 on fresh cards, where 2.5 errors were asked (+3.1 ± 1.1 on paper). The one other rule that the plan's own condition still let through was read at 00:04 UTC: +3.0 ± 1.6, 1.9 errors, no as well. The flat price stays.
- **Models fitted to each player, alone** (`runs/council/fitting/`): **read at 02:03 UTC on 26 December, yes by a little.** +1.9 ± 0.75 over five kinds of weak player on fresh cards (2.59 errors, 2.5 asked), most of it at one kind, +0.8 ± 0.7 at the exam's three. The council's version after the next one starts from it. It doesn't mend V2 at the amateurs, so nothing is bought.
- **For the night: the next tree with four times the training** beside today's tree (`runs/next_tree/longer/PLAN.md` on `claude/next-tree-1`), once the machines of "two files" are free. Both trees get 36 card groups, so that each group gets about seven tenths of the training it gets at full size. Machine 3 has started, the others follow after the test above. It says whether a file that knows more bet sizes is ahead where training no longer limits it. If not, the question is closed for good.

**The biggest gap to the goal has six people on it since the evening of 25 December, $0 each** (the owner, 22:36 UTC: "I asked for the best in the world"). Who is on what stands in `waiting.json`:

- **Thinking ahead on every street, on `big-tree`** (`claude/search-road-1`), with a reviewer from the first hour (on `claude/weak-seats-1`), a count of what an hour of the big machine buys (on `claude/many-cores-1`) and an exam that can judge such a bot (`claude/exam-thinker-1`). First hint: the values at the end of the look ahead can be worked out on the spot, without the paid tables of 330 GB.
- **Bet sizes that ours never learned,** the outside bot's whole lead: from the training side with one tree after the flop shared by many lines before it (`claude/shared-tree-1`, design B of 10 December), and at the table, by search or a patch before the flop (on `claude/trainer-average-1`). First page of the shared tree, 23:49 UTC: what stood in the way (limped hands) is solved and tested, and a tree with two more re-raises and two more flop bets needs 5.44 billion places instead of today's 8.25. Whether it plays better is trained and played through the night.

**The real best bot on free machines (the owner's yes, "Upload locked copy", 25 December, 23:51 UTC).** `big-tree`'s small form (0.99 GB, sha256 `05a2ae68...`, all numbers the same) lies locked in a private place of the owner's. The way to it and the key come from the manager by message only and stand nowhere in this repository; the file itself never goes into one. So since 00:10 UTC on 26 December the tests that decide put `big-tree` itself in the seat, not a lab file: full search, the bet sizes it never learned, the one-week bot, and the river's truth test.

**A bot by Pluribus's published recipe, for ours to beat (since 01:06 UTC on 26 December, `claude/pluribus-yardstick-1`, $0).** The owner asked whether the finished bot will be stronger than Pluribus, and by how much. Pluribus was never released, so a helper builds its documented method on our own file. The manager's estimate until then, told to the owner: about 10 bb/100 more against weaker players, because ours learns their mistakes and Pluribus didn't adapt; about level, from 2 behind to 3 ahead, among the best; without thinking ahead ours is behind there today. **Answered on 26 December (`runs/pluribus_yardstick/README.md`):** among strangers `D` is 3.34 ± 1.16 ahead of that bot, face to face 1.40 ± 0.57 behind (30,100 hands). Not our caution, most likely the guess of the others' hands. The estimate against the real one stays: about 12 more at weak tables (8 to 16), about level among the best.

**The night of 26 December (UTC), who plays what, $0 each:**

- **The deciding test of thinking ahead** (`runs/search_road/PLAN.md`, reviewed before the first counted hand): five of the outside bot on three machines (`claude/exam-four-1`, `claude/better-reading-1`, `claude/search-road-1`), a stranger of our own (`claude/search-road-lines-1`), attackers against five thinking seats (`claude/search-road-lines-2`), the weak kinds here, finer settings on `claude/many-cores-1`. Read once by its rule, at 09:00 UTC at the latest, with `runs/search_road/programs/verdict.py`: it was written at 03:06 UTC, before anybody had opened a counted row, applies the plan's five points by itself and opens nothing before its time. Decided at 03:12 UTC, with nothing opened yet: `outside` will be full at about 07:00 UTC, but all rows are opened at 09:00. `outside` doesn't change by waiting, and the four brakes get more hands.
- **An exam for a bot that thinks:** the plan for the owner is written (`runs/exam/thinker/PLAN.md`). It counts only the moves that thinking changes, needs 20 to 50 times fewer hands, and changes nine lines of the exam for such a bot, each with the owner's yes. **Reviewed whole by a fresh session (`claude/exam-thinker-review-1`): go, with seven changes (04:14 UTC), all of them made and confirmed at 05:31.** It judges thinking alone: the candidate and today's best have the same file, the same reading and the same council. The counting is right over 24 million hands. The gravest gap: a bot with a hidden hole passes, because BR6 can't play against one that thinks, so the page of every such exam has to say in its first lines that nobody has looked for hidden holes, and the reviewer now builds a finder for them (a perfect opponent at spots that the bot really reached). The kit has been played through from the start to the page (07:08 UTC); it needs 16.5, 11.2 or 8.6 hours on 10, 15 or 20 free machines. The owner has been asked for his yes; without it nothing of it is played.
- **Thinking in pots of three and more** (`claude/big-pots-1`): **all four points of the ban hold on `big-tree` (06:25 UTC)** when it thinks 524,288 rounds; with 32,768 the second fails. What it is worth is being counted. **Read at 09:56 UTC: no.** With the council in the seat it wins nothing at the weak tables (-0.08 ± 0.16, at least +1 was asked) for 16 times the work.
- **Players who learn our habits** (`claude/people-kind-1`, `runs/adapting/`): the owner's question of 01:42 UTC, and no test of ours had any. The learned attacker ABR6 starts from nothing against our best bot, and copies of people drift to what pays. **First page, 04:22 UTC: a hole that every test of ours had walked past.** Against five of the file alone the learner wins 247 ± 19 bb/100 after 100,000 hands and 568 ± 10 after ten million, if it may bet any size; with our own sizes it never gets ahead. It raises to 6 blinds before the flop with every second hand, and the file answers as if it were 2.5. The attackers' figures had shown it all along (wide-T wins 338 from five of it), but the gates only compare them with R+, which has the same hole. **So from now on every page about an attacker says first what he wins outright.** The whole bot with its council, five that think, and ordinary people who are told the trick are being measured; learned answers to big raises are being made (`claude/trainer-average-1`). **05:07 UTC:** from five of the whole best bot the short learner wins 30 ± 16 instead of 281, the long one 427 ± 19 instead of 588; both had learned from the file only, so this is the kind side.
- **MENDED in our best bot (10:07 UTC, the owner's yes of 09:28 UTC): `tiny-first`** (`runs/council/FROZEN_TINY_FIRST.md`). What it mended:
- **The worst flaw so far, and the simplest (05:26 UTC, `runs/adapting/`): one sentence beats our file.** Ordinary people who bet one big blind whenever they would have checked after the flop turn its +21.9 ± 0.8 bb/100 into -9.2 ± 0.7. It reads the least bet as a third of the pot and folds a quarter of the time. No test of ours had such a player: the weak kinds, the strangers and the attackers of the gates bet sizes near ours, or are compared with a file that has the same flaw. **It can be mended without training, by the way the file reads such a bet (07:09 UTC).** Of two rules one wins with everybody and one doesn't. `tiny-check` reads a tiny bet as a check where a check can be answered so: people who use the trick then lose 17.3 ± 0.8 to the file, and it wins 1.2 ± 0.2 more even from people who play as always. `small-folds`, fewer folds to every bet that is smaller than the file knows, closes the hole for a learner (-19 ± 2 instead of +257 ± 4) but costs 3.0 ± 0.3 with ordinary people, whose small bets are honest. So by the rule written before, both together (`small-bets`) are out. **The lab says the same, more sharply (07:20 UTC, `runs/adapting/small_bets_lab/`):** `small-bets` costs 0.37 ± 0.01 among strangers and 2.42 ± 0.06 at weak tables (amateurs 5.26), though wide-T wins 80.9 ± 5.7 less from it. The form that is left is `tiny-bets`: `tiny-check`, and fewer folds only against bets and raises that really are tiny. It is judged on fresh cards. Two faults were found by reading the code and mended: the hand left the tree in pots of three, and folds to tiny raises were cut twice as much as they should be. **A second easy trick (06:56 UTC): the least raise on the river instead of every fold wins 2.2 from the file.** Both rules together close both tricks there: one blind instead of every check goes from +6.5 to -3.0, the least raise from +2.2 to -3.3 (`runs/exam/thinker/holes/` on `claude/exam-thinker-review-1`); `tiny-bets` is tried against them next. The same people judge it, then the weak kinds, the strangers and the attackers, and then the owner is asked. **Four easy habits are the yardstick for every mend from now on (07:26 UTC, `runs/exam/thinker/holes/`):** somebody plays among five of the plain file as the file does, but for one habit. One blind instead of every check wins him 16.8 ± 0.7 more, the least raise instead of every fold 2.6 ± 1.4, re-raising to 5 times instead of 3 2.9 ± 0.1, opening to 6 blinds loses 2.9, and all four together win 43.5 ± 1.4. The council notices some of it after a while. **These habits belong in every exam from now on;** that is a line for the owner.
- **Learned answers to raises before the flop that ours never met** (`claude/trainer-average-1`, `runs/preflop_search/`): a yes among the outside bot at 04:16 UTC and **a no at 05:08**, by the rule written before. +0.29 ± 0.04 there, but 0.22 ± 0.06 lost at the learned weak kind and 0.14 ± 0.06 among another strong stranger, so it was mostly knowing one player. The answers to raises of 4 blinds and more are trained since 05:45 UTC. Once tiny bets are mended, these raises are all that is left of the hole (372 ± 14 of 488), so the next tree learns a first raise to 6 blinds as well. **The second patch, only for raises of 1.6 times ours and more (10:51 UTC):** a yes for the file alone (a learner 488 ± 9 to 339 ± 6, with `tiny-first` 11 ± 11; wide-T 134.5 ± 4.6 less; nothing lost at the weak tables). Under the council amateur missed its bar by 0.3 from few hands; asked again on 48,000 fresh hands it passed (13:10 UTC), and with the owner's yes it is in our best bot.
- **A better guess of the others' cards** among strong strangers (`claude/weak-seats-1`, `runs/strong_guess/`) and at weak tables (`claude/cheaper-safety-1`, `runs/council_river/`). **Nine ideas by 10:35 UTC, none carries:** twins and libraries of files don't read the outside bot, and a smaller blind share loses at learned under the council. Parked until the exam is read. The helper makes full search faster now, with the same answers (`runs/search_speed/`).
- **A surprise at 02:18 UTC:** the audit's quick thinker, kept as a bad example for the exam, wins 3.13 ± 0.37 on `big-tree` among five of the outside bot, three times what today's river search wins there. It is no candidate as it stands (it lost to weaker strangers before, and no attacker has met it on this file). `claude/anchored-1` (`runs/anchored/`) finds out where it comes from and builds a form that can be tested for safety. **06:03 UTC:** the plainest form, today's river search without the moves that the file makes under 1% of the time, wins twice what today's does on fresh cards (1.80 ± 0.12 against 0.92 ± 0.16), and is still a no by the line written before (+0.88 ± 0.10 more, +1 was asked). The line stays. **At the weak tables it helps most (06:52 UTC):** over the plain file +2.71 ± 0.36 at amateurs (today's search -0.01), +1.36 ± 0.29 at formula players (+0.21), +2.03 ± 0.21 at the learned ones (+1.61). So wherever river search plays, it plays this way. **Both attackers win less from it than from the plain file (07:20 UTC):** fcpa6 5.49 ± 1.83 less, wide-T 27.91 ± 2.58 less. If neither full search nor full search with this rule gets its yes, this one goes to the exam. On all three streets the same rule has a plan of its own (`runs/anchored/full/`) and plays the deciding test's hands.
- **More bet sizes pay after all (`runs/next_tree/longer/`, 05:37 UTC):** after 160 minutes at equal card groups the bigger tree is +1.26 ± 0.11 ahead of today's among strangers, +0.31 ± 0.12 at weak tables, and wide-T wins 29.1 ± 3.7 less from it. All four lines hold, so a full-size training may be proposed to the owner (about $6). The first look had said no because it gave the bigger tree coarser cards. **And it is harder to learn against (06:23 UTC, `runs/next_tree/learners/`):** a learner of a million hands wins 526 ± 6 from five of today's tree in the lab, 369 ± 5 from the bigger one, 207 ± 5 with the first of the two rules for tiny bets as well. **One tree after the flop for many lines (`runs/shared_tree/`, read at 06:47 UTC): a near miss.** Sharing alone costs nothing that we can see (+0.10 ± 0.13), with two more re-raises and two more flop bets it is +0.30 ± 0.14 among strangers (0.35 asked) and +0.84 ± 0.17 at weak tables; an open to 2 is worse and out. **What is trained at full size is one of two:** `wide`, the plain bigger tree that has passed its test (11.38 billion places, about $6.35), or `six`, the shared one with a first raise to 6 blinds and a re-raise of 2 pots as well (6.01 billion, about $5). Three machines train `six` for 160 minutes against `wide` on the same deals, three more ask what the raise to 6 costs at the weak tables (`DECIDE.md`, the rule written before). Read at about 11:00 UTC, then one proposal goes to the owner.
- **A finder for hidden holes (`claude/exam-thinker-review-1`, 05:49 UTC):** a perfect opponent at real spots, worked out exactly, for bots that no trained attacker can learn against. (One of our two attackers does see hidden holes in `big-tree`: fcpa6 wins 4.68 ± 0.77 more from the file without its rare moves, read at 07:13 UTC, so his closer line of 5 in the thinker's exam refuses it.) It passed its own test on the river and the turn, and on `big-tree` it finds a hole made on purpose with 17 errors (+2.49 ± 0.15, 06:38 UTC). **`big-tree` itself on the river (400,000 deals, 06:56 UTC):** somebody who knows its play and plays the river perfectly wins 36 a hundred more than the file would in his place with our own sizes, 52 with any. Now the turn, then the thinkers, with and without unpractised moves, unread until the deciding test is out. It looks at the exam's bot since 09:51 UTC; the answer is due about 11:50.
- **The council and full search in one bot** (`claude/one-bot-1`, `runs/one_bot/`): the exam's reviewer says rightly that only this bot can be adopted, because today's best has the council. It is measured at the three weak kinds tonight: `formula` there, `amateur` and `learned` on machines of their own (`claude/one-bot-lines-amateur`, `claude/one-bot-lines-learned`). Read at 09:00 UTC (-3.47 ± 1.03 at the amateurs), cured since: "With the council on top" above.
- **What the one-week bot does better** (`claude/quick-bot-1`, `runs/quick_bot/`): a fresh AI session wrote it alone in a few hours, it learned for 90 minutes on 4 cores, and it is level with `big-tree` head to head. At the learned weak table it wins 49.59 ± 2.32 bb/100, our best bot 43.74 ± 1.91. The helper finds out why, what an attacker wins from it, and what more training gives. If it stays hard to attack, a full-size training of its recipe is a paid question for the owner. **05:59 UTC, after rake:** over four weak kinds our best bot is 6.4 ± 1.3 ahead of it (clearly at two, it at one), and it is far easier to attack at ordinary sizes (102.3 ± 1.4 against 40.3 ± 1.3 on the same deals); with any size no difference is seen on the same deals (332.4 ± 6.2 against 324.1 ± 5.4, 07:06 UTC), so practising with stretched bet sizes doesn't close that hole. **Why it leads at `formula`:** our council folds hands there that bring 13.8 ± 3.1 per 100 when our own bot plays them, because it imagines us playing on by four simple plans; our own file as a fifth plan is being built (`claude/cheaper-safety-1`). **08:58 UTC:** its habit of dropping rare moves stays out of our file: +0.56 ± 0.19 at the weak tables, but fcpa6 wins 10.93 ± 1.50 more.
- **More out of a training round** (`runs/trainer_more/`, 06:53 UTC): no. Five boards for whoever is all in are worth about 10% more training at 200 card groups and cost 12% more time. The next training doesn't wait for a better trainer.
- **The exam's own check** (`claude/exam-thinker-lines-5` and `-6`): done. The counting holds over 24 million quick hands, and the bad bot is refused.

**Machines at once.** At 02:56 UTC on 26 December a new session was refused with "Too many tasks at once" (30 helpers were running beside the manager). Such a session stays and keeps its first message. Archive a finished helper whose work is pushed, then send the new session one message: it starts. So the next machines come from those that finish first, not from new sessions.

**The river's truth test on `big-tree` (26 December, 01:09 UTC, `runs/search_next/river/truth/BIG_TREE_RESULTS.md`):** **yes** (last table read at 01:48 UTC). Today's river search wins 1.0 to 2.3 bb/100 more than the plain file at all five tables, 1.04 ± 0.26 among five of the outside bot. With the others' true hands it would be 2.5 to 6.3, so the wrong guess is the bigger half; hands from the council's models are being tried (`claude/cheaper-safety-1`).

**The first sweep for parked things (25 December, 23:12 UTC)** read every page for what waits and for what. It found 25; all are in `waiting.json`, each with what wakes it. Eight waited for something that had already happened. Design B is one of them: its first test L1 passed on 16 December, the second was too dear for the old trainer, and nobody looked again when the trainer became 4 to 23 times faster. The next sweep is due after four days, or after a new best bot.

## Spend

**About $137.5** of the $2,000 since 2 Dec 2026, the search test's $8.0 included. **The audit's plan: about $70.6 of
$170 so far.** Every paid run gets a line here: what, cap, actual cost.

| Run | Cap | Cost |
| --- | --- | --- |
| Search on R+ (23 Dec, before the plan) | $15 | about $8.0 |
| The council at full size (23 Dec, step 3b) | $5 | about $2.5 |
| The faster trainer at full size (24 Dec, steps 1.3 and 1.4): missed its mark | $5 | $0.63 |
| The exam's own trial (24 Dec, step 2.5): passed | $4 | $1.00 |
| The outside bot's match, two starts (24 Dec, step 2.6): both our files behind | $5 | $1.09 |
| Our own second stranger for the exam (24 Dec, step 2.3): it is one | $4 | $1.67 |
| The first real exam (24 Dec, step 2.7): R4 adopted, L4096 refused | $4 | $1.94 |
| The outside exam (24 Dec): the outside bot's file with the safer council passes, R4 with river search doesn't | $5 | $2.95 |
| The bigger tree's training, first start (25 Dec): stopped itself, a quarter of the planned speed on 64 cores | $7 | $0.84 |
| The trainer's speed test on 64 cores, two runs (25 Dec): passed, six times faster than before, no update missing | $1.50 | $0.54 |
| The bigger tree's training, second start (25 Dec): done, 0.64 ± 0.14 ahead of R4 beside it | $6.15 | about $4.2 |
| The third exam (25 Dec): our bigger tree's file passes, alone and with the safer council | $4 | $2.09 |
| after-1 (25 Dec): BR6 finds no hole in our best bot's file; at single real people it is level with B0 | $5 | $1.22 |
| after-2 (25 Dec): the file in 0.99 GB, the outside bot's lead is bet sizes, borrowing its play is closed, longer training doesn't pay | $4 | $2.18 |
| The small form of `big-tree`, fetched once for the locked copy (26 Dec) | | about $0.12 |
| Our second stranger's file, 5.9 GB, sent out of the storage once (26 Dec, for the thinkers' exam) | $1 | about $0.71 |
| **The full-size training of `five`** (26 Dec, `runs/next_tree/one_tree/`): whole, nothing broken | $6.50 | about $3.46 |
| The small form of `five`, 0.75 GB, sent out of the storage once for the locked copy (26 Dec) | | about $0.09 |
| **The fourth exam** (26 Dec, 23:06 UTC): `five` passes, alone and with the council | $4.50 | about $4 |
| BR6 in `five`'s own tree (27 Dec, 02:22 to 03:45 UTC): no hole | $5 | about $2.43 |
| The direct test (27 Dec, 21:12 to 21:29 UTC): `five`'s last doubling was worth +0.10 ± 0.02 among strangers | $2 | $0.42 |
| The longer training with finer cards, `four-flopturn` (27 and 28 Dec) | $17 | about $14.56 |
| The fifth exam, `four-flopturn` against `five` (28 Dec): passed | $5 | $4.20 |
| The check for holes of `four-flopturn` (28 Dec): 5.06 of 5 allowed | $10.50 | $4.04 |
| The exam of the whole new bot, its rented part (28 Dec, 22:27 UTC, to 29 Dec, 04:49 UTC): stopped at its cap, the rest is played for free | $10 | $9.64 |
| The rematch with the yardstick, its rented part (29 Dec, 04:59 to 07:39 UTC): the slowest table goes on for free | $4.50 | $4.01 |
| Do still finer cards win? (since 28 Dec, 22:17 UTC, 8 cores) | $4 | runs |

## Deadlines and loose ends

- R+'s leaf tables (119 GB) are deleted from the bucket on 12 Jan 2027, as agreed.
- Route L's two checkpoints (88 GB): keep or delete, by 16 Jan 2027 (Kevin).
- #302 changes engine sources that the searcher check's later configurations pin: they are made again when
  their file is known.
- `cargo test` without `--release` stops at a debug check in `engine/crates/folknet/src/spot.rs:172` (35 numbers written, 40 expected; five inputs are always 0,
  as the trained nets know them). Harmless; CI runs with `--release`. Left as it is.
- Weekly usage: checked at every heartbeat. If it gets near the limit, the trainer and the exam go first.

## Older notes

`git show f9d61e1b:docs/research/MANAGER.md` has everything this file held up to 23 Dec 2026 (the notes of 2 to 18
December: approvals, costs a run, workers). What was decided and measured is in `experiments.md`, `ROADMAP.md` and
the runs' own folders.
