# Manager state

The manager session's working notes: who does what, the standing rules, and what is open. A
new manager session starts here instead of from the old session's history. Keep it short:
history belongs in `experiments.md`, not here. Updated 24 Dec 2026, 20:00 UTC.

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

| Phase | Lane | Seeds | State on 24 Dec, 20:00 UTC |
| --- | --- | --- | --- |
| 0. Tidy | Two bug fixes (#320). Parked pages: L3 (#317), N1 (#305), spot bank (#292) | | Done |
| 1. Faster trainer | `claude/fast-trainer-1` (#323, merged), `-2` (#325, merged: today's trainer is 1.7 times faster too), `-3` (#326, merged: the full-size run's kit) | 1,316,501 to 600 | **Missed its mark at full size** ($0.63, `runs/fast_trainer/full_size/RESULTS.md`): 1.6 behind R+ at 6.8 times less computing, 0.5 behind at 4.2 times. Lab only for now. Full-size files use today's trainer with the speed-ups: about $0.60 for one like R+, $2.30 for one like R4 (estimated) |
| 1b. Repairing it, $0 | `claude/trainer-average-1`: an average that every hand adds to, tested at full size on a free machine | 1,317,361 to 400 | **Read at 18M rounds: every hand added gains nothing** (-0.03 ± 0.01), so that isn't what holds it back. Counting late rounds more wins matches (+1.01 ± 0.06 against a stranger), but fcpa6 wins 5.71 ± 0.83 more from it. **Neither is built** (#345, merged). Discounts for 27% of a run instead of 7% gave +0.27 ± 0.06 against a stranger, for free: the bigger tree's plan uses 27% |
| 1c. A handful of hands per deal, $0 | `claude/trainer-average-1`, `runs/trainer_hands/` there | 1,317,401 to 600 | 128 hands from the same dealt cards, in place of one or all. **The lead over today's trainer lasts on a long training** (24 Dec, 17:37 UTC): +3.83 ± 0.05 at three players after 90 minutes, for more than 4 times less computing; each doubling leaves about two thirds of it. A full-size file on today's tree would gain about 0.5 over R4: not worth a paid run. **On the bigger tree it may be.** Six pairs of trainings on six free machines say so or not (`trainer_hands/pairs/README.md`, rules first, read once). A paid training (about $5, cap $7, not approved) needs three things: that, the older rules on #302's files, and that with the safer council on top the bigger tree is still ahead at the weak kinds. Its plan had an independent review (`claude/trainer-review-1`), and its rehearsal found a fault that would have stopped the paid run after 12 minutes |
| 1a. Its speed test again, $0 | `runs/trainer_repeat/RESULTS.md` | 1,317,101 to 110 | **It repeats:** 22.9 times (22.6 to 23.5) |
| 2. New exam | Parts 1 to 3 merged (#319, #322, #324). Part 4 (#329): its own trial, cap $4 | 1,316,601 to 900 | **The trial passed on 24 Dec** ($1.00, `runs/exam/trial/RESULTS.md`): in force. It adopts nobody before two full-size strangers sit in it: the outside bot (#342, merged) and our own, trained on 24 Dec: **it is one** ($1.67, `runs/exam/strangers/second/RESULTS.md`). Parts 5 and 6 merged (#341): both seatings, the old tables, B0. **The first real exam is read (24 Dec, $1.94, `runs/exam/first/RESULTS.md`): R4 is adopted, L4096 is refused** by fcpa6. B0 beside it: still 6.3 ± 0.8 ahead of R4 at the weak tables. **The next exams' settings are in (#355):** R4 is the file to beat, and BR6 trains 1,800M iterations (the known bad file `cut` slipped through about 1 time in 6 before). **The second exam runs since 19:59 UTC** (#362, #372, #374; `runs/exam/outside/`; the owner's yes at 19:30 UTC, cap $5, about $3.25 and 2 hours 8 minutes; the run is `exam-outside-1`, `recover` runs on his Mac). Two versions sit it: the outside bot's file with the safer council, and R4 with search on the river. Steps 7 to 10 of `LAUNCH.md` there are next. Nothing is switched without the owner's word. The kit for the council on R4 (#359) is on hold |
| 2a. The outside bot | Poker Sharingan's smallest file, merged (#321). The match with our full-size files: #330 | 1,316,901 to 950 | **Read on 24 Dec: both our files are behind it**, R4 by 1.41 ± 0.15, R+ by 2.16 ± 0.16 ($1.09, `runs/outside_bot/full_size/RESULTS.md`). It sits in every version's exam from now on. Why it is ahead, and what building on its file would take: `runs/outside_bot/WHY_AND_WHAT_NOW.md`. **As our base (24 Dec, $0, `claude/outside-weak-1`):** at the exam's three weak kinds it is 0.68 ± 0.32 behind R4 (learned players -1.45 ± 0.58, the tight spot). **Our own reader of its file works** (#365): the same answers as its server on 2.1 million decisions, 36,000 sessions in 2.4 minutes. **Attackers, a first look** (`runs/outside_bot/ATTACKERS.md`, not the exam's figure): fcpa6 wins 2.46 ± 1.61 more from it than from a lab file of ours, and 5.67 ± 1.72 more with its own play before the flop (the exam's limit is 10 more than from R+, error included, and it will play 300,000 deals there). wide-T wins about 120 less than from R+. **The council on it: +14.3 ± 0.9** at the three weak kinds (#357), **the safer one +10.6 ± 0.8.** That one holds everywhere: the best trick wins 1.3 ± 1.1 from it (5 allowed), and among five of our lab file it loses nothing (+0.28 ± 0.28). **Search on the river failed on it:** +3.6 ± 0.6 among its copies, but -1.3 ± 0.6 among five of our lab file and -1.6 ± 0.4 at the learned players (`claude/outside-river-1`). Alone it would probably be refused for the weak tables. Its file is public: anybody can practise against it |
| 3a. Search against strangers | X32, seven free machines | outside the block | **Passed:** +4.3 ± 1.7 (lab), `runs/audit_2026_12_23/programs/x32/` |
| 3b. The council at full size | `claude/council-full-size` (#318), cap $5, about $2.70 | 1,316,951 to 1,317,000 | **Passed**, about $2.50: `runs/council_full_size/RESULTS.md` |
| 4. Choose the tree, train once | Chosen: **MWI**, `runs/tree_choice/RESULTS.md`, $0. Then one full-size training (up to $25): a fresh session writes its plan and kit, `claude/big-tree-1` and `-2` | 1,317,001 to 100; the training 1,317,201 to 260 | MWI is level with today's tree among strangers and +3.7 at weaker tables (+1.4 where they are learned from recorded hands). The training is planned again with today's trainer (about 6 hours, cap $12). **The file to beat is now R4.** By its own table of chances it is probably adopted, and then only by the weak tables. The independent review (#354) found the job sound, and the money buys wins against weaker players, not strength among strong ones. Its re-check: launch after one setting and six rules, being built in. **Its free check says stop (#343, `runs/big_tree/free_check/README.md`), so nothing was trained:** 2.44 ± 0.13 behind today's tree of the same time over ten weaker tables. The check itself was too short to be sure: in the lab limps pay only from about 256M iterations. Left, $0: the same tables with #302's files at 256M, by four rules fixed beforehand (`free_check/AT_256M.md`) |
| 5. Council in the real code | Part 1 (#328, merged): the prototype move for move. Then a fixed strategy with 12 models of each kind (#331), the attackers (#333), a time limit (#334) | 1,317,111 to 200 | **Merged (#351).** #331, #333 and #334 are in it. **Neither version is safe against somebody who knows it:** without memory fcpa6 wins 14.9 ± 2.7 more (10 allowed), and with memory somebody who acts weak for 10 hands and then strikes wins 6.5 ± 1.8 (the line is 5). The first cure, a cap on what one hand may say, fails against somebody who knows it (+16.0 ± 4.3). **A heavier hedge doesn't cure it** (24 Dec, $0): without memory fcpa6 still wins 12.5 ± 2.6 more at the weight 0.6 and 11.4 ± 2.5 at 0.9, the line is 5. So its exam didn't start. *Without* is out for good: the exam would refuse it for a second reason too (one strong player wins 8.2 ± 1.6 more from five of them on small files, 0.75 allowed). **Left, and frozen on 24 Dec (`runs/council/FROZEN.md`, no adoption): *with memory* at 0.3.** +16.4 ± 0.5 at the three weak kinds (1,500 sessions), +0.4 ± 0.3 among strong strangers. **The blind check holds:** +32.3 ± 2.8 at a fourth kind of weak player that nobody on its side had seen (`engine/crates/gut`), the bar was 7.5. About 3 from each weak player, against about 3.7 to each faker who holds our file and knows the rule. **A safer version, "pays first"** (#363, #369, `pays=0.06&credit=7.5`, off by default): it acts only against players who have given chips away in shown hands. **All its bars hold:** it keeps 73.4 ± 2.0% of the gain (+12.2 against +16.6), loses nothing among strong strangers, and the best of 21 tricks wins 1.6 ± 1.0 from five of it (5 allowed). It sits in today's exam on the outside bot's file. **The council and river search in one bot** is built (`claude/council-river-1`): **not shown** (24 Dec, 19:20 UTC). Among strangers it has river search's whole gain, but a loss of 1 at `amateur` isn't ruled out |
| 6 and 7 | Search on the new base (stays on, X32 passed), the full exam. Made ready at $0: #358, merged | 1,317,281 to 340 | The page that judges a searcher works. More work on rivers with three players passes its bar. No repair of the guess at the others' cards does, so none is kept. The lab match about big pots isn't run (ten machines, and "not clear" was the likely answer): the plain file keeps them. **By street, on paper** (`runs/search_next/streets/PAPER.md`): flop +4.1 ± 0.9, turn +1.9 ± 0.3, river +3.6 ± 0.4; about half of a paper gain has reached the chips so far. The river alone needs no leaf tables and one core second in 100 hands. **River search passed its match on our lab files** (#371): +1.8 ± 0.3 among strangers, +2.2 ± 0.5 among five of the outside bot, behind at no weaker table. In big pots too it wins 20 more at the stations, but that setting stays banned until `runs/search_next/river/BAN.md` is met. On the outside bot's own file the same search lost. **Why (24 Dec, 19:17 UTC, `river/truth/RESULTS.md` on `claude/river-truth-1`):** the wrong guess of the others' hands costs it 0.6 to 5.2 at every table. With the real hands known it would win only 0.2 to 1.3 on the outside bot's file, but 1.1 to 6.0 on our lab file. **Next, $0: a better guess**, three candidates on the same rivers (`claude/outside-river-2`). R4 has 200 groups like the outside bot's file, so less is expected from it in today's exam. The flop's match on ten machines is ready and on hold |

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

- **The base file is R4** (Mark 3's 4,096M), adopted by the first real exam on 24 December: +1.11 ± 0.11 over R+ among strong files, +0.75 ± 0.11 at the
  weak tables, no attacker wins clearly more from it. It is 0.51 ± 0.20 behind R+ at the tables learned from recorded hands. R+ (1,024M) stays the
  exam's fixed file. **L4096** (Route L's tree with limps) is refused: fcpa6 wins 8.04 ± 1.51 more from it. It is far better against weaker players
  (+4.09 ± 0.15 over R+) and a little worse than R4 among strong ones (-0.25 ± 0.12).
- **Search.** S_off gains on R+: +4.82 ± 0.75 at the seven tuning tables, +8.04 ± 2.00 among five copies of R+
  (`runs/s1b/searcher_check/RESULTS_RPLUS.md`). In the lab it also beats strangers, +4.33 ± 1.69 (X32). The setting
  judged on 13 December is faulty in pots of three or more and must not launch.
- **Council** on R4 (paid lab test): +7 to +42 at all 12 kinds of weaker tables (average +22.3 ± 0.8), nothing lost at strong opponents.
  In the real code, frozen: +16.4 ± 0.5 at the exam's three weak kinds, +32.3 ± 2.8 at a kind it had never seen. It can be fooled: somebody who holds our file and limps on
  purpose for five hands wins 18.4 ± 4.3 more from five of it, about 1 from one alone. The safer version, "pays first", holds (1.6 ± 1.0) and keeps three quarters of the gain. Neither is fielded.
- **B0** still leads our files at weak tables: by 6.3 ± 0.8 over R4 at the exam's three kinds, by 9.81 ± 1.29 over S_off on R+ at the bot tables.
- **Limps.** From every seat, with a pot-size raise in pots of three or more and raises that grow with the limpers
  (MWI): chosen for the next full-size file, on lab files (`runs/tree_choice/RESULTS.md`).
- **Against a strong outside bot** (`runs/outside_bot/full_size/RESULTS.md`), search off on both sides: R4 is **1.41 ± 0.15** behind, R+ 2.16 ±
  0.16. Ours loses it in hands that reach the turn (-0.96) and the river (-1.85), and wins 1.30 back before the flop. That is where search takes over from
  the file in pots of two, so with search on both the lead may shrink: not measured. In the exam L4096 did about 1.4 worse than R4 among five of it.
  Its files are openly licensed. Building on them is a choice for the owner.

## Approved and waiting

Nothing paid is approved. Both approvals of 24 Dec, 09:09 UTC ("Start both if they pass") are used up: the council's free test and the bigger
tree's free check both failed, so neither run started.

## Spend

**About $75.7** of the $2,000 since 2 Dec 2026, the search test's $8.0 included. **The audit's plan: about $8.8 of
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

## Deadlines and loose ends

- R+'s leaf tables (119 GB) are deleted from the bucket on 12 Jan 2027, as agreed.
- Route L's two checkpoints (88 GB): keep or delete, by 16 Jan 2027 (Kevin).
- #302 changes engine sources that the searcher check's later configurations pin: they are made again when
  their file is known.
- Weekly usage: checked at every heartbeat. If it gets near the limit, the trainer and the exam go first.

## Older notes

`git show f9d61e1b:docs/research/MANAGER.md` has everything this file held up to 23 Dec 2026 (the notes of 2 to 18
December: approvals, costs a run, workers). What was decided and measured is in `experiments.md`, `ROADMAP.md` and
the runs' own folders.
